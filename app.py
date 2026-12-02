import os
from dataclasses import asdict

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

from schedulers import (
    Process,
    calculate_metrics,
    schedule_fcfs,
    schedule_mlfq,
    schedule_preemptive_priority,
    schedule_priority,
    schedule_round_robin,
    schedule_sjf,
    schedule_srtf,
)

app = Flask(__name__)
CORS(app)

MAX_PROCESS_COUNT = 100

SCHEDULERS = {
    'fcfs': schedule_fcfs,
    'sjf': schedule_sjf,
    'srtf': schedule_srtf,
    'rr': schedule_round_robin,
    'priority': schedule_priority,
    'pp': schedule_preemptive_priority,
    'mlfq': schedule_mlfq,
}


def _integer_field_error(process_data, field, process_number):
    if field not in process_data:
        return f'Process {process_number} is missing required field "{field}".'
    value = process_data[field]
    if isinstance(value, bool) or not isinstance(value, int):
        return f'Process {process_number} field "{field}" must be an integer.'
    return None


def _validate_processes(process_data_list):
    if not isinstance(process_data_list, list) or not process_data_list:
        return None, "The processes field must be a non-empty list."
    if len(process_data_list) > MAX_PROCESS_COUNT:
        return None, f"The process list cannot contain more than {MAX_PROCESS_COUNT} processes."

    processes = []
    seen_pids = set()
    for process_number, process_data in enumerate(process_data_list, start=1):
        if not isinstance(process_data, dict):
            return None, f"Process {process_number} must be an object."

        for field in ("pid", "arrival_time", "burst_time", "priority"):
            error = _integer_field_error(process_data, field, process_number)
            if error:
                return None, error

        if process_data["arrival_time"] < 0:
            return None, f"Process {process_number} arrival_time cannot be negative."
        if process_data["burst_time"] < 1:
            return None, f"Process {process_number} burst_time must be at least 1."
        if process_data["pid"] in seen_pids:
            return None, f'Process id {process_data["pid"]} is duplicated.'

        seen_pids.add(process_data["pid"])
        processes.append(Process(**process_data))

    return processes, None


def _run_scheduler(algorithm, processes, quantum):
    if algorithm == 'rr':
        return schedule_round_robin(processes, quantum)
    return SCHEDULERS[algorithm](processes)


def _serialize_gantt_log(schedule_result):
    return [asdict(segment) for segment in schedule_result.gantt_log]


@app.route('/')
def index():
    return send_file(os.path.join(os.path.dirname(__file__), 'index.html'))


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


@app.route('/api/algorithms', methods=['GET'])
def algorithms():
    return jsonify({
        'algorithms': [
            {'id': 'fcfs', 'name': 'First Come First Serve', 'type': 'non-preemptive'},
            {'id': 'sjf', 'name': 'Shortest Job First', 'type': 'non-preemptive'},
            {'id': 'srtf', 'name': 'Shortest Remaining Time First', 'type': 'preemptive'},
            {'id': 'rr', 'name': 'Round Robin', 'type': 'preemptive'},
            {'id': 'priority', 'name': 'Priority Scheduling', 'type': 'non-preemptive'},
            {'id': 'pp', 'name': 'Preemptive Priority', 'type': 'preemptive'},
            {'id': 'mlfq', 'name': 'Multi-Level Feedback Queue', 'type': 'preemptive'},
        ]
    })


@app.route('/api/schedule', methods=['POST'])
def schedule():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'error': 'Request body must be a valid JSON object.'}), 400

    algorithm = data.get('algorithm')
    if not isinstance(algorithm, str) or algorithm not in SCHEDULERS:
        return jsonify({'error': 'Unknown or missing scheduling algorithm.'}), 400

    processes, error = _validate_processes(data.get('processes'))
    if error:
        return jsonify({'error': error}), 400

    quantum = data.get('quantum', 4)

    if algorithm == 'rr':
        if 'quantum' not in data:
            return jsonify({'error': 'The quantum field is required for Round Robin.'}), 400
        if isinstance(quantum, bool) or not isinstance(quantum, int) or quantum < 1:
            return jsonify({'error': 'Quantum must be an integer of at least 1.'}), 400
    schedule_result = _run_scheduler(algorithm, processes, quantum)

    metrics = calculate_metrics(processes, schedule_result)
    return jsonify({
        'gantt_log': _serialize_gantt_log(schedule_result),
        'results': {
            pid: asdict(process_result)
            for pid, process_result in schedule_result.results.items()
        },
        'metrics': metrics,
    })


@app.route('/api/compare', methods=['POST'])
def compare():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'error': 'Request body must be a valid JSON object.'}), 400

    selected_algorithm = data.get('algorithm')
    if not isinstance(selected_algorithm, str) or selected_algorithm not in SCHEDULERS:
        return jsonify({'error': 'Unknown or missing scheduling algorithm.'}), 400

    processes, error = _validate_processes(data.get('processes'))
    if error:
        return jsonify({'error': error}), 400

    quantum = data.get('quantum', 4)
    if isinstance(quantum, bool) or not isinstance(quantum, int) or quantum < 1:
        return jsonify({'error': 'Quantum must be an integer of at least 1.'}), 400

    algorithms = {}
    selected_schedule = None
    for algorithm in SCHEDULERS:
        schedule_result = _run_scheduler(algorithm, processes, quantum)
        metrics = calculate_metrics(processes, schedule_result)
        gantt_log = _serialize_gantt_log(schedule_result)
        algorithms[algorithm] = {
            'gantt_log': gantt_log,
            'metrics': metrics,
        }
        if algorithm == selected_algorithm:
            selected_schedule = {
                'gantt_log': gantt_log,
                'results': {
                    pid: asdict(process_result)
                    for pid, process_result in schedule_result.results.items()
                },
                'metrics': metrics,
            }

    return jsonify({
        'selected': selected_schedule,
        'algorithms': algorithms,
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
