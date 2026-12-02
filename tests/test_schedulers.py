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


def make_processes(rows):
    return [
        Process(
            pid=pid,
            arrival_time=arrival_time,
            burst_time=burst_time,
            priority=priority,
        )
        for pid, arrival_time, burst_time, priority in rows
    ]


def run_schedule(scheduler, rows, quantum=4):
    processes = make_processes(rows)
    if scheduler is schedule_round_robin:
        return scheduler(processes, quantum)
    return scheduler(processes)


class TestFCFS:
    def test_fcfs_basic(self):
        result = run_schedule(schedule_fcfs, [(1, 0, 5, 1), (2, 1, 3, 1)])
        assert result.results[1].completion_time == 5
        assert result.results[2].completion_time == 8
        assert result.results[1].waiting_time == 0
        assert result.results[2].waiting_time == 4
        assert result.results[1].turnaround_time == 5
        assert result.results[2].turnaround_time == 7

    def test_fcfs_empty(self):
        result = schedule_fcfs([])
        assert result.gantt_log == []
        assert result.results == {}

    def test_fcfs_single(self):
        result = run_schedule(schedule_fcfs, [(1, 0, 5, 1)])
        assert result.results[1].completion_time == 5
        assert result.results[1].waiting_time == 0


class TestSJF:
    def test_sjf_basic(self):
        result = run_schedule(schedule_sjf, [(1, 0, 5, 1), (2, 0, 3, 1)])
        assert result.results[2].completion_time == 3
        assert result.results[1].completion_time == 8
        assert result.results[1].waiting_time == 3
        assert result.results[2].waiting_time == 0

    def test_sjf_breaks_equal_burst_ties_by_arrival_then_pid(self):
        result = run_schedule(
            schedule_sjf,
            [(9, 2, 2, 1), (4, 0, 2, 1), (2, 0, 2, 1), (1, 0, 4, 1)],
        )

        assert [
            (segment.pid, segment.start_time, segment.end_time)
            for segment in result.gantt_log
        ] == [(2, 0, 2), (4, 2, 4), (9, 4, 6), (1, 6, 10)]

    def test_sjf_empty(self):
        result = schedule_sjf([])
        assert result.gantt_log == []
        assert result.results == {}


class TestSRTF:
    def test_srtf_preemption(self):
        result = run_schedule(schedule_srtf, [(1, 0, 5, 1), (2, 1, 2, 1)])
        assert result.results[2].completion_time == 3
        assert result.results[1].completion_time == 7

    def test_srtf_keeps_earlier_arrival_when_remaining_times_tie(self):
        result = run_schedule(schedule_srtf, [(9, 0, 4, 1), (4, 1, 3, 1)])

        assert [
            (segment.pid, segment.start_time, segment.end_time)
            for segment in result.gantt_log
        ] == [(9, 0, 4), (4, 4, 7)]

    def test_srtf_empty(self):
        result = schedule_srtf([])
        assert result.gantt_log == []
        assert result.results == {}


class TestRoundRobin:
    def test_rr_quantum_four(self):
        result = run_schedule(schedule_round_robin, [(1, 0, 4, 1)], quantum=4)
        assert result.results[1].completion_time == 4

    def test_rr_multiple_processes(self):
        result = run_schedule(
            schedule_round_robin,
            [(1, 0, 8, 1), (2, 0, 8, 1)],
            quantum=4,
        )
        assert result.results[1].completion_time == 12
        assert result.results[2].completion_time == 16

    def test_rr_empty(self):
        result = schedule_round_robin([], 4)
        assert result.gantt_log == []
        assert result.results == {}

    def test_rr_quantum_one(self):
        result = run_schedule(schedule_round_robin, [(1, 0, 4, 1)], quantum=1)
        assert result.results[1].completion_time == 4


class TestPriority:
    def test_priority_basic(self):
        result = run_schedule(
            schedule_priority,
            [(1, 0, 3, 2), (2, 0, 3, 1)],
        )
        assert result.results[2].completion_time == 3
        assert result.results[1].completion_time == 6

    def test_priority_breaks_equal_priority_ties_by_arrival_then_pid(self):
        result = run_schedule(
            schedule_priority,
            [(9, 2, 2, 1), (4, 0, 2, 1), (2, 0, 1, 1)],
        )

        assert [
            (segment.pid, segment.start_time, segment.end_time)
            for segment in result.gantt_log
        ] == [(2, 0, 1), (4, 1, 3), (9, 3, 5)]

    def test_priority_empty(self):
        result = schedule_priority([])
        assert result.gantt_log == []
        assert result.results == {}


class TestPreemptivePriority:
    def test_preemptive_priority_basic(self):
        result = run_schedule(
            schedule_preemptive_priority,
            [(1, 0, 3, 1), (2, 1, 2, 2)],
        )
        assert result.results[1].completion_time == 3
        assert result.results[2].completion_time == 5

    def test_preemptive_priority_keeps_earlier_arrival_on_priority_tie(self):
        result = run_schedule(
            schedule_preemptive_priority,
            [(9, 0, 4, 2), (4, 1, 2, 2)],
        )

        assert [
            (segment.pid, segment.start_time, segment.end_time)
            for segment in result.gantt_log
        ] == [(9, 0, 4), (4, 4, 6)]

    def test_preemptive_priority_empty(self):
        result = schedule_preemptive_priority([])
        assert result.gantt_log == []
        assert result.results == {}


class TestMLFQ:
    def test_mlfq_single_process(self):
        result = run_schedule(schedule_mlfq, [(1, 0, 5, 1)])
        assert result.results[1].completion_time == 5

    def test_mlfq_multiple_processes(self):
        result = run_schedule(schedule_mlfq, [(1, 0, 3, 1), (2, 1, 2, 1)])
        assert result.results[1].completion_time == 5
        assert result.results[2].completion_time == 4

    def test_mlfq_preempts_lower_queue_for_new_top_level_process(self):
        result = run_schedule(schedule_mlfq, [(1, 0, 6, 1), (2, 3, 1, 1)])
        assert [
            (segment.pid, segment.start_time, segment.end_time)
            for segment in result.gantt_log
        ] == [(1, 0, 3), (2, 3, 4), (1, 4, 7)]

    def test_mlfq_empty(self):
        result = schedule_mlfq([])
        assert result.gantt_log == []
        assert result.results == {}


class TestMetrics:
    def test_metrics_calculation(self):
        processes = make_processes([(1, 0, 5, 1), (2, 0, 3, 1)])
        result = schedule_fcfs(processes)
        metrics = calculate_metrics(processes, result)
        assert metrics['average_turnaround_time'] == 6.5
        assert metrics['average_waiting_time'] == 2.5
        assert metrics['cpu_utilization'] == 100.0
        assert metrics['throughput'] == 0.25

    def test_metrics_empty(self):
        metrics = calculate_metrics([], schedule_fcfs([]))
        assert metrics['average_waiting_time'] == 0
        assert metrics['average_turnaround_time'] == 0
        assert metrics['cpu_utilization'] == 0
        assert metrics['throughput'] == 0

    def test_metrics_single(self):
        processes = make_processes([(1, 0, 5, 1)])
        metrics = calculate_metrics(processes, schedule_fcfs(processes))
        assert metrics['average_turnaround_time'] == 5.0
        assert metrics['average_waiting_time'] == 0.0
