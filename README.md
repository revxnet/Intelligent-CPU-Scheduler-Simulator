# ⚙ Intelligent CPU Scheduler Simulator

---

## 📌 Problem Statement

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

## 🛠 Setup & Run

### Prerequisites
```bash
Python 3.10+
pip install -r requirements.txt
```

### Run Backend
```bash
python app.py
# API available at http://127.0.0.1:5000
```

Open `http://127.0.0.1:5000` in your browser. The frontend uses the Flask API, so it should be served by the app rather than opened directly as a file.

### Run Tests
```bash
pytest -q
```

The API accepts workloads of up to 100 processes to keep scheduling and chart responses within a predictable size.

### Deploy to Vercel

Import this repository as a Vercel project and deploy it from the repository root. Vercel detects the Flask application in `app.py`; `.python-version` selects Python 3.12 for the deployment runtime. No separate frontend deployment or custom server command is needed.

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

- 🎨 **Designer-Grade Studio Interface**: Deep obsidian dark theme with radial glow lighting, refined typography (`Plus Jakarta Sans`, `Inter`, `JetBrains Mono`), and arctic light mode.
- ⚡ **7 Production Scheduling Algorithms**: FCFS, SJF, SRTF, Round Robin (time-shared), Priority, Preemptive Priority, and MLFQ (Adaptive 3-Queue).
- 📊 **Multi-Track Gantt Timeline**: Unified CPU core track and individual per-process lanes with millisecond precision, interactive playhead crosshair scrubber, zoom controls (80% to 250%), and standalone vector SVG export.
- 🖥️ **Hardware Cockpit & Simulator**: Visual CPU Core 0 silicon socket, live FIFO/Priority Ready Queue pipeline, Terminated thread pool, execution lanes, and real-time kernel event console ticker.
- 📈 **Metrics dashboard**: Average Waiting Time, Turnaround Time, Response Time, CPU Utilization, and Throughput, with a per-process turnaround and waiting-time chart.
- 🏆 **Multi-Algorithm Benchmark**: Simultaneous parallel execution of all 7 algorithms with vertically stacked mini-Gantt charts and gold/silver/bronze podium rank cards.
- 🧠 **System Analysis & Diagnostics**: Automatic convoy effect detection, starvation vulnerability alerts, and dynamic algorithmic recommendations with 1-click engine application.
- ⌨️ **Command Palette (`Ctrl+K` / `⌘K`)**: Raycast-style instant search modal to jump to any algorithm, load workload presets, toggle themes, or export data.
- 🔊 **Web Audio Synthesizer**: Subtle synthesized sound effects and simulation chimes with instant mute toggle.
- 💾 **Session History & Workload Presets**: Persistent local storage run log with 1-click workload restoration, plus standard, convoy trap, starvation test, and burst mix presets.
- 🧪 **Unit Tested Backend**: Pytest tests cover scheduler behavior and API validation.

---

## 📄 License & Documentation
IntelliSched Pro is an educational CPU Scheduling Simulator designed for computer science instruction, operating systems analysis, and algorithmic performance benchmarking.


