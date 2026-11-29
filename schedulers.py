"""Scheduling rules:

Lower priority numbers mean higher priority. When a rule leaves a choice
between ready processes, choose the earlier arrival time, then the lower pid.
Record idle time whenever the CPU has no arrived process. In Round Robin,
arrivals during a time slice enter the ready queue before the unfinished
process is re-queued.

MLFQ uses three queues with quantums 2, 4, and 8. New processes enter the
highest-priority queue. A process moves down one queue only after using its
whole quantum; it stays in the last queue after that. A new process entering
the highest-priority queue preempts work in a lower queue. The interrupted
process keeps its unused quantum and returns to the front of its queue.
"""

from collections import deque
from dataclasses import dataclass


MLFQ_QUEUE_COUNT = 3
MLFQ_QUANTUM_BY_LEVEL = (2, 4, 8)


@dataclass(frozen=True)
class Process:
    pid: int
    arrival_time: int
    burst_time: int
    priority: int


@dataclass
class GanttSegment:
    pid: int | None
    start_time: int
    end_time: int


@dataclass(frozen=True)
class ProcessMetrics:
    completion_time: int
    turnaround_time: int
    waiting_time: int


@dataclass
class ScheduleResult:
    gantt_log: list[GanttSegment]
    results: dict[int, ProcessMetrics]


def _append_segment(
    gantt_log: list[GanttSegment],
    pid: int | None,
    start_time: int,
    end_time: int,
) -> None:
    if start_time == end_time:
        return
    if (
        gantt_log
        and gantt_log[-1].pid == pid
        and gantt_log[-1].end_time == start_time
    ):
        gantt_log[-1].end_time = end_time
        return
    gantt_log.append(GanttSegment(pid, start_time, end_time))


def _build_result(
    processes: list[Process],
    gantt_log: list[GanttSegment],
    completion_times: dict[int, int],
) -> ScheduleResult:
    results = {}
    for process in processes:
        completion_time = completion_times[process.pid]
        turnaround_time = completion_time - process.arrival_time
        results[process.pid] = ProcessMetrics(
            completion_time=completion_time,
            turnaround_time=turnaround_time,
            waiting_time=turnaround_time - process.burst_time,
        )
    return ScheduleResult(gantt_log, results)


def schedule_fcfs(processes: list[Process]) -> ScheduleResult:
    gantt_log = []
    completion_times = {}
    current_time = 0

    for process in sorted(processes, key=lambda item: (item.arrival_time, item.pid)):
        if current_time < process.arrival_time:
            _append_segment(gantt_log, None, current_time, process.arrival_time)
            current_time = process.arrival_time
        start_time = current_time
        current_time += process.burst_time
        _append_segment(gantt_log, process.pid, start_time, current_time)
        completion_times[process.pid] = current_time

    return _build_result(processes, gantt_log, completion_times)


def schedule_sjf(processes: list[Process]) -> ScheduleResult:
    gantt_log = []
    completion_times = {}
    completed_pids = set()
    current_time = 0

    while len(completed_pids) < len(processes):
        ready_processes = [
            process for process in processes
            if process.pid not in completed_pids
            and process.arrival_time <= current_time
        ]
        if not ready_processes:
            next_arrival = min(
                process.arrival_time for process in processes
                if process.pid not in completed_pids
            )
            _append_segment(gantt_log, None, current_time, next_arrival)
            current_time = next_arrival
            continue

        process = min(
            ready_processes,
            key=lambda item: (item.burst_time, item.arrival_time, item.pid),
        )
        start_time = current_time
        current_time += process.burst_time
        _append_segment(gantt_log, process.pid, start_time, current_time)
        completion_times[process.pid] = current_time
        completed_pids.add(process.pid)

    return _build_result(processes, gantt_log, completion_times)


def _ready_processes(
    processes: list[Process],
    remaining_times: dict[int, int],
    current_time: int,
) -> list[Process]:
    return [
        process for process in processes
        if process.arrival_time <= current_time
        and remaining_times[process.pid] > 0
    ]


def _next_arrival_time(
    processes: list[Process],
    remaining_times: dict[int, int],
    current_time: int,
) -> int | None:
    return min(
        (
            process.arrival_time for process in processes
            if process.arrival_time > current_time
            and remaining_times[process.pid] > 0
        ),
        default=None,
    )


def schedule_srtf(processes: list[Process]) -> ScheduleResult:
    gantt_log = []
    completion_times = {}
    remaining_times = {
        process.pid: process.burst_time for process in processes
    }
    current_time = 0

    while len(completion_times) < len(processes):
        ready_processes = _ready_processes(
            processes, remaining_times, current_time
        )
        if not ready_processes:
            next_arrival = _next_arrival_time(
                processes, remaining_times, current_time
            )
            if next_arrival is None:
                raise RuntimeError('No ready or future process can run.')
            _append_segment(gantt_log, None, current_time, next_arrival)
            current_time = next_arrival
            continue

        process = min(ready_processes, key=lambda item: _srtf_key(item, remaining_times))
        next_event = _next_arrival_time(
            processes, remaining_times, current_time
        )
        run_time = remaining_times[process.pid]
        if next_event is not None:
            run_time = min(run_time, next_event - current_time)

        start_time = current_time
        current_time += run_time
        remaining_times[process.pid] -= run_time
        _append_segment(gantt_log, process.pid, start_time, current_time)
        if remaining_times[process.pid] == 0:
            completion_times[process.pid] = current_time

    return _build_result(processes, gantt_log, completion_times)


def _srtf_key(
    process: Process,
    remaining_times: dict[int, int],
) -> tuple[int, int, int]:
    return (
        remaining_times[process.pid],
        process.arrival_time,
        process.pid,
    )


def schedule_priority(processes: list[Process]) -> ScheduleResult:
    gantt_log = []
    completion_times = {}
    completed_pids = set()
    current_time = 0

    while len(completed_pids) < len(processes):
        ready_processes = [
            process for process in processes
            if process.pid not in completed_pids
            and process.arrival_time <= current_time
        ]
        if not ready_processes:
            next_arrival = min(
                process.arrival_time for process in processes
                if process.pid not in completed_pids
            )
            _append_segment(gantt_log, None, current_time, next_arrival)
            current_time = next_arrival
            continue

        process = min(
            ready_processes,
            key=lambda item: (item.priority, item.arrival_time, item.pid),
        )
        start_time = current_time
        current_time += process.burst_time
        _append_segment(gantt_log, process.pid, start_time, current_time)
        completion_times[process.pid] = current_time
        completed_pids.add(process.pid)

    return _build_result(processes, gantt_log, completion_times)


def schedule_preemptive_priority(processes: list[Process]) -> ScheduleResult:
    gantt_log = []
    completion_times = {}
    remaining_times = {
        process.pid: process.burst_time for process in processes
    }
    current_time = 0

    while len(completion_times) < len(processes):
        ready_processes = _ready_processes(
            processes, remaining_times, current_time
        )
        if not ready_processes:
            next_arrival = _next_arrival_time(
                processes, remaining_times, current_time
            )
            if next_arrival is None:
                raise RuntimeError('No ready or future process can run.')
            _append_segment(gantt_log, None, current_time, next_arrival)
            current_time = next_arrival
            continue

        process = min(ready_processes, key=lambda item: (
            item.priority, item.arrival_time, item.pid
        ))
        next_event = _next_arrival_time(processes, remaining_times, current_time)
        run_time = remaining_times[process.pid]
        if next_event is not None:
            run_time = min(run_time, next_event - current_time)

        start_time = current_time
        current_time += run_time
        remaining_times[process.pid] -= run_time
        _append_segment(gantt_log, process.pid, start_time, current_time)
        if remaining_times[process.pid] == 0:
            completion_times[process.pid] = current_time

    return _build_result(processes, gantt_log, completion_times)


def _enqueue_arrivals(
    ordered_processes: list[Process],
    next_process_index: int,
    current_time: int,
    ready_queue: deque[Process],
) -> int:
    while (
        next_process_index < len(ordered_processes)
        and ordered_processes[next_process_index].arrival_time <= current_time
    ):
        ready_queue.append(ordered_processes[next_process_index])
        next_process_index += 1
    return next_process_index


def _run_round_robin_slice(
    process: Process,
    quantum: int,
    current_time: int,
    remaining_times: dict[int, int],
    gantt_log: list[GanttSegment],
) -> int:
    run_time = min(quantum, remaining_times[process.pid])
    end_time = current_time + run_time
    remaining_times[process.pid] -= run_time
    _append_segment(gantt_log, process.pid, current_time, end_time)
    return end_time


def schedule_round_robin(
    processes: list[Process],
    quantum: int,
) -> ScheduleResult:
    ordered_processes = sorted(
        processes, key=lambda item: (item.arrival_time, item.pid)
    )
    ready_queue = deque()
    gantt_log = []
    completion_times = {}
    remaining_times = {process.pid: process.burst_time for process in processes}
    next_process_index = 0
    current_time = 0

    while len(completion_times) < len(processes):
        next_process_index = _enqueue_arrivals(
            ordered_processes, next_process_index, current_time, ready_queue
        )
        if not ready_queue:
            next_arrival = ordered_processes[next_process_index].arrival_time
            _append_segment(gantt_log, None, current_time, next_arrival)
            current_time = next_arrival
            continue

        process = ready_queue.popleft()
        current_time = _run_round_robin_slice(
            process, quantum, current_time, remaining_times, gantt_log
        )
        next_process_index = _enqueue_arrivals(
            ordered_processes, next_process_index, current_time, ready_queue
        )

        if remaining_times[process.pid] > 0:
            ready_queue.append(process)
        else:
            completion_times[process.pid] = current_time

    return _build_result(processes, gantt_log, completion_times)


def _enqueue_mlfq_arrivals(
    ordered_processes: list[Process],
    next_process_index: int,
    current_time: int,
    queues: list[deque[tuple[Process, int]]],
) -> int:
    while (
        next_process_index < len(ordered_processes)
        and ordered_processes[next_process_index].arrival_time <= current_time
    ):
        process = ordered_processes[next_process_index]
        queues[0].append((process, MLFQ_QUANTUM_BY_LEVEL[0]))
        next_process_index += 1
    return next_process_index


def _run_mlfq_slice(
    process: Process,
    active_level: int,
    quantum_left: int,
    next_arrival_time: int | None,
    current_time: int,
    remaining_times: dict[int, int],
    gantt_log: list[GanttSegment],
) -> tuple[int, int]:
    run_time = min(remaining_times[process.pid], quantum_left)
    if active_level > 0 and next_arrival_time is not None:
        run_time = min(run_time, next_arrival_time - current_time)

    end_time = current_time + run_time
    remaining_times[process.pid] -= run_time
    _append_segment(gantt_log, process.pid, current_time, end_time)
    return end_time, quantum_left - run_time


def _run_mlfq_step(
    ordered_processes: list[Process],
    next_process_index: int,
    current_time: int,
    queues: list[deque[tuple[Process, int]]],
    remaining_times: dict[int, int],
    completion_times: dict[int, int],
    gantt_log: list[GanttSegment],
) -> tuple[int, int]:
    next_process_index = _enqueue_mlfq_arrivals(
        ordered_processes, next_process_index, current_time, queues
    )
    active_level = next(
        (level for level, queue in enumerate(queues) if queue),
        None,
    )
    if active_level is None:
        next_arrival = ordered_processes[next_process_index].arrival_time
        _append_segment(gantt_log, None, current_time, next_arrival)
        return next_process_index, next_arrival

    process, quantum_left = queues[active_level].popleft()
    next_arrival = (
        ordered_processes[next_process_index].arrival_time
        if next_process_index < len(ordered_processes)
        else None
    )
    return _run_mlfq_process(
        process,
        active_level,
        quantum_left,
        next_arrival,
        current_time,
        ordered_processes,
        next_process_index,
        queues,
        remaining_times,
        completion_times,
        gantt_log,
    )


def _run_mlfq_process(
    process: Process,
    active_level: int,
    quantum_left: int,
    next_arrival_time: int | None,
    current_time: int,
    ordered_processes: list[Process],
    next_process_index: int,
    queues: list[deque[tuple[Process, int]]],
    remaining_times: dict[int, int],
    completion_times: dict[int, int],
    gantt_log: list[GanttSegment],
) -> tuple[int, int]:
    current_time, quantum_left = _run_mlfq_slice(
        process, active_level, quantum_left, next_arrival_time,
        current_time, remaining_times, gantt_log
    )
    next_process_index = _enqueue_mlfq_arrivals(
        ordered_processes, next_process_index, current_time, queues
    )
    if remaining_times[process.pid] == 0:
        completion_times[process.pid] = current_time
    elif quantum_left == 0:
        next_level = min(active_level + 1, MLFQ_QUEUE_COUNT - 1)
        queues[next_level].append((process, MLFQ_QUANTUM_BY_LEVEL[next_level]))
    else:
        queues[active_level].appendleft((process, quantum_left))
    return next_process_index, current_time


def schedule_mlfq(processes: list[Process]) -> ScheduleResult:
    ordered_processes = sorted(processes, key=lambda item: (item.arrival_time, item.pid))
    queues = [deque() for _ in range(MLFQ_QUEUE_COUNT)]
    gantt_log = []
    completion_times = {}
    remaining_times = {process.pid: process.burst_time for process in processes}
    next_process_index = 0
    current_time = 0

    while len(completion_times) < len(processes):
        next_process_index, current_time = _run_mlfq_step(
            ordered_processes,
            next_process_index,
            current_time,
            queues,
            remaining_times,
            completion_times,
            gantt_log,
        )

    return _build_result(processes, gantt_log, completion_times)


def _count_context_switches(gantt_log: list[GanttSegment]) -> int:
    process_order = [
        segment.pid for segment in gantt_log if segment.pid is not None
    ]
    return sum(
        previous_pid != current_pid
        for previous_pid, current_pid in zip(process_order, process_order[1:])
    )


def calculate_metrics(
    processes: list[Process],
    schedule_result: ScheduleResult,
) -> dict[str, int | float]:
    if not processes:
        return {
            'average_waiting_time': 0,
            'average_turnaround_time': 0,
            'cpu_utilization': 0,
            'throughput': 0,
            'context_switches': 0,
        }

    process_metrics = list(schedule_result.results.values())
    end_time = max(
        (segment.end_time for segment in schedule_result.gantt_log),
        default=0,
    )
    busy_time = sum(process.burst_time for process in processes)
    return {
        'average_waiting_time': round(
            sum(item.waiting_time for item in process_metrics) / len(processes), 2
        ),
        'average_turnaround_time': round(
            sum(item.turnaround_time for item in process_metrics) / len(processes),
            2,
        ),
        'cpu_utilization': round(busy_time / end_time * 100, 1) if end_time else 0,
        'throughput': round(len(processes) / end_time, 3) if end_time else 0,
        'context_switches': _count_context_switches(schedule_result.gantt_log),
    }
