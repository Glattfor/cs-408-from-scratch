"""Tests for the CPU scheduling implementations."""

import unittest

from main import (
    Process,
    average_turnaround,
    average_waiting,
    fcfs,
    multilevel_queue,
    priority_schedule,
    round_robin,
    sjf,
    srtf,
)


class TestFcfs(unittest.TestCase):
    def test_fcfs_metrics(self) -> None:
        procs = [
            Process("P1", arrival=0, burst=7),
            Process("P2", arrival=2, burst=4),
            Process("P3", arrival=4, burst=1),
            Process("P4", arrival=5, burst=4),
        ]
        schedule, metrics = fcfs(procs)
        self.assertEqual(schedule, [
            ("P1", 0, 7),
            ("P2", 7, 11),
            ("P3", 11, 12),
            ("P4", 12, 16),
        ])
        tat = [m.turnaround for m in metrics]
        wait = [m.waiting for m in metrics]
        self.assertEqual(tat, [7, 9, 8, 11])
        self.assertEqual(wait, [0, 5, 7, 7])
        self.assertAlmostEqual(average_turnaround(metrics), 35 / 4)
        self.assertAlmostEqual(average_waiting(metrics), 19 / 4)


class TestSjf(unittest.TestCase):
    def test_sjf_chooses_shortest_burst(self) -> None:
        procs = [
            Process("P1", arrival=0, burst=6),
            Process("P2", arrival=0, burst=8),
            Process("P3", arrival=0, burst=7),
            Process("P4", arrival=0, burst=3),
        ]
        schedule, metrics = sjf(procs)
        order = [pid for pid, _, _ in schedule]
        self.assertEqual(order, ["P4", "P1", "P3", "P2"])
        waiting_by_pid = {m.pid: m.waiting for m in metrics}
        self.assertEqual(
            waiting_by_pid,
            {"P1": 3, "P2": 16, "P3": 9, "P4": 0},
        )


class TestSrtf(unittest.TestCase):
    def test_srtf_preempts(self) -> None:
        procs = [
            Process("P1", arrival=0, burst=8),
            Process("P2", arrival=1, burst=4),
            Process("P3", arrival=2, burst=9),
            Process("P4", arrival=3, burst=5),
        ]
        schedule, metrics = srtf(procs)
        completions = {m.pid: m.completion for m in metrics}
        self.assertEqual(completions, {"P1": 17, "P2": 5, "P3": 26, "P4": 10})
        self.assertAlmostEqual(average_waiting(metrics), 26 / 4)
        self.assertAlmostEqual(average_turnaround(metrics), 52 / 4)


class TestRoundRobin(unittest.TestCase):
    def test_rr_quantum_three(self) -> None:
        procs = [
            Process("P1", arrival=0, burst=4),
            Process("P2", arrival=0, burst=3),
            Process("P3", arrival=0, burst=5),
        ]
        schedule, metrics = round_robin(procs, quantum=3)
        completions = {m.pid: m.completion for m in metrics}
        self.assertEqual(completions, {"P1": 10, "P2": 6, "P3": 12})
        self.assertAlmostEqual(average_turnaround(metrics), 28 / 3)
        self.assertAlmostEqual(average_waiting(metrics), 16 / 3)

    def test_rr_invalid_quantum(self) -> None:
        with self.assertRaises(ValueError):
            round_robin([Process("P1", arrival=0, burst=2)], quantum=0)


class TestPriority(unittest.TestCase):
    def test_priority_order(self) -> None:
        procs = [
            Process("P1", arrival=0, burst=10, priority=3),
            Process("P2", arrival=0, burst=1, priority=1),
            Process("P3", arrival=0, burst=2, priority=4),
            Process("P4", arrival=0, burst=1, priority=2),
        ]
        schedule, metrics = priority_schedule(procs)
        order = [pid for pid, _, _ in schedule]
        self.assertEqual(order, ["P2", "P4", "P1", "P3"])
        self.assertAlmostEqual(average_waiting(metrics), 15 / 4)


class TestMultilevelQueue(unittest.TestCase):
    def test_queues_served_in_priority_order(self) -> None:
        procs = [
            Process("P1", arrival=0, burst=4, queue=0),
            Process("P2", arrival=0, burst=3, queue=1),
            Process("P3", arrival=0, burst=2, queue=0),
        ]
        schedule, metrics = multilevel_queue(procs)
        order = [pid for pid, _, _ in schedule]
        self.assertEqual(order, ["P1", "P3", "P2"])
        self.assertEqual([m.completion for m in metrics], [4, 9, 6])


class TestEdgeCases(unittest.TestCase):
    def test_empty_input(self) -> None:
        schedule, metrics = fcfs([])
        self.assertEqual(schedule, [])
        self.assertEqual(metrics, [])
        self.assertEqual(average_turnaround(metrics), 0.0)

    def test_negative_burst_rejected(self) -> None:
        with self.assertRaises(ValueError):
            fcfs([Process("P1", arrival=0, burst=-1)])

    def test_idle_cpu_gaps(self) -> None:
        procs = [
            Process("P1", arrival=0, burst=2),
            Process("P2", arrival=5, burst=2),
        ]
        schedule, metrics = fcfs(procs)
        self.assertEqual(schedule, [("P1", 0, 2), ("P2", 5, 7)])
        self.assertEqual([m.waiting for m in metrics], [0, 0])


if __name__ == "__main__":
    unittest.main()
