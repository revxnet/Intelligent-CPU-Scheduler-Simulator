# Intelligent CPU Scheduler Simulator

---

## Problem Statement

Develop a simulator for CPU scheduling algorithms (FCFS, SJF, Round Robin, Priority Scheduling) with real-time visualizations. The simulator should allow users to input processes with arrival times, burst times, and priorities and visualize Gantt charts and performance metrics like average waiting time and turnaround time.

---

## Project Modules

| # | Module | Files and technology | Responsibility |
|---|--------|---------------------|----------------|
| M1 | **User Interface** | `index.html` (HTML, CSS, JavaScript) | Collects process data, sends API requests, and displays schedules and metrics. |
| M2 | **Flask API** | `app.py` (Python, Flask) | Validates requests, routes scheduling operations, and returns JSON results. |
| M3 | **Scheduling Engine** | `schedulers.py` (Python) | Implements the scheduling functions, builds Gantt segments, and calculates metrics. |

---

## Scheduling Algorithms

| Algorithm | Type | Selection rule |
|-----------|------|----------------|
| FCFS | Non-preemptive | Runs ready processes in arrival order. |
| SJF | Non-preemptive | Chooses the ready process with the shortest burst time. |
| SRTF | Preemptive | Chooses the ready process with the shortest remaining time. |
| Round Robin | Preemptive | Gives each ready process a time slice set by the quantum. |
| Priority | Non-preemptive | Chooses the ready process with the highest priority. A smaller number means higher priority. |
| Preemptive Priority | Preemptive | A newly arrived higher-priority process can preempt the running process. |
| MLFQ | Preemptive | Uses three feedback queues with fixed time quanta. |

When a policy needs to break a tie, it prefers the earlier arrival time and
then the lower process ID. The Gantt log records idle intervals when no
process has arrived. In Round Robin, processes that arrive during a time
slice join the ready queue before the unfinished process is re-queued.

MLFQ uses queue quantums of 2, 4, and 8 time units. New processes enter the
highest-priority queue. A process moves down after using its full quantum.
A new process entering the highest-priority queue can preempt work in a
lower queue; the interrupted process keeps its unused quantum and returns to
the front of its queue.

---

## Setup and Run

The project is pinned to Python 3.12 in `.python-version`.

### Install dependencies
```bash
pip install -r requirements.txt
```

### Start the application
```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser. The frontend uses the Flask API, so it should be served by the app rather than opened directly as a file.

### Run tests
```bash
pytest -q
```

The API accepts workloads of up to 100 processes.

---

## API Reference

### `POST /api/schedule`

Runs one scheduling algorithm. The request contains an `algorithm` string,
a non-empty `processes` list, and a `quantum` for Round Robin. Each process
uses the fields `pid`, `arrival_time`, `burst_time`, and `priority`.

```json
{
  "algorithm": "fcfs",
  "processes": [
    {"pid": 1, "arrival_time": 0, "burst_time": 6, "priority": 3}
  ],
  "quantum": 2
}
```

The response contains:

- `gantt_log`: execution segments with `pid`, `start_time`, and `end_time`.
  A `null` `pid` represents an idle interval.
- `results`: completion, turnaround, and waiting times for each process.
- `metrics`: average waiting time, average turnaround time, CPU utilization,
  throughput, and context switches.

### `POST /api/compare`

Runs all seven algorithms for the same workload. The response includes the
selected algorithm result and a `gantt_log` and `metrics` object for each
algorithm.

### `GET /api/algorithms` and `GET /api/health`

The first route returns the supported algorithm IDs and types. The second
returns a simple service health status.

### Validation

The API rejects invalid JSON, unknown algorithms, empty process lists,
missing or non-integer process fields, negative arrival times, burst times
below 1, duplicate process IDs, and requests with more than 100 processes.
Round Robin requires an integer quantum of at least 1. Invalid requests
return HTTP 400 with an error message.

## Features

- Enter, edit, and remove process workloads in the browser.
- Run FCFS, SJF, SRTF, Round Robin, Priority, Preemptive Priority, and MLFQ.
- View a Gantt chart with idle intervals, zoom, and playback controls.
- Review per-process completion, turnaround, and waiting times.
- Compare all seven algorithms; the measured recommendation uses average waiting time and then average turnaround time as its tie-break.
- Save and restore simulation history in browser local storage.
- Load built-in sample workloads for comparison.

## Project Structure

```text
Intelligent-CPU-Scheduler-Simulator/
|-- .gitignore
|-- .python-version
|-- README.md
|-- app.py
|-- index.html
|-- pytest.ini
|-- requirements.txt
|-- schedulers.py
`-- tests/
    |-- test_api.py
    `-- test_schedulers.py
```

This project is an educational simulator. It does not schedule real
operating-system processes or control CPU hardware.


