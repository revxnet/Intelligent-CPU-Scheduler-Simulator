# ⚙ Intelligent CPU Scheduler Simulator

---

## 📌 Problem Statement

Develop a simulator for CPU scheduling algorithms (FCFS, SJF, Round Robin, Priority Scheduling) with real-time visualizations. The simulator should allow users to input processes with arrival times, burst times, and priorities and visualize Gantt charts and performance metrics like average waiting time and turnaround time.

---

## 🧱 Project Modules

| # | Module | Tech | Description |
|---|--------|------|-------------|
| M1 | **Scheduling Algorithm Engine** | Python | 7 algorithms implemented as OOP classes |
| M2 | **Process Manager** | JavaScript | Input, validation, state management |
| M3 | **Visualization & AI Insights** | HTML/CSS/JS | Gantt chart, metrics, AI recommendations |

---

## 🚀 Algorithms Implemented

| Algorithm | Type | Complexity |
|-----------|------|-----------|
| FCFS | Non-Preemptive | O(n log n) |
| SJF | Non-Preemptive | O(n²) |
| SRTF | Preemptive | O(n²) |
| Round Robin | Preemptive | O(n × T/q) |
| Priority | Non-Preemptive | O(n²) |
| Preemptive Priority | Preemptive | O(n²) |
| **MLFQ** | **Intelligent** | O(n log n) |

---

## 🛠 Setup & Run

### Prerequisites
```bash
Python 3.10+
pip install flask flask-cors pytest
```

### Run Backend
```bash
python app.py
# API available at http://127.0.0.1:5000
```

### Open Frontend
Open `index.html` in your browser, or access via `http://127.0.0.1:5000`

### Run Tests
```bash
pytest tests/test_schedulers.py -v
```

---

## 📡 API Reference

### POST `/api/schedule`
```json
{
  "algorithm": "fcfs",
  "processes": [
    {"pid": 1, "arrival_time": 0, "burst_time": 6, "priority": 3}
  ],
  "time_quantum": 2
}
```

### GET `/api/algorithms`
Returns list of all available algorithms.

### GET `/api/health`
Health check.

---

## 📁 Project Structure

```
intellisched/
├── app.py                    ← Flask API + all schedulers (Module 1)
├── index.html                ← Frontend UI (Module 2 & 3)
├── tests/
│   └── test_schedulers.py    ← Pytest unit tests
├── requirements.txt
└── README.md
```

---

## 📊 Features & Studio Pro Capabilities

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
- 🧪 **Unit Tested Backend**: Pytest test suite with 21 unit tests covering all edge cases (100% pass rate).

---

## 📄 License & Documentation
IntelliSched Pro is an educational CPU Scheduling Simulator designed for computer science instruction, operating systems analysis, and algorithmic performance benchmarking.


