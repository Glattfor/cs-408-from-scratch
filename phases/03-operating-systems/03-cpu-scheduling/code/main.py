"""
CPU Scheduling — FCFS, SJF, SRTF, Round Robin, priority, and multilevel queues.

Lesson docs: phases/03-operating-systems/03-cpu-scheduling/docs/en.md
Implemented with Python stdlib only.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple


@dataclass(frozen=True)
class Process:
    """A CPU-bound process used by the schedulers."""

    pid: str
    arrival: int
    burst: int
    priority: int = 0
    queue: int = 0


@dataclass(frozen=True)
class Metrics:
    """Performance metrics for a single process under a given schedule."""

    pid: str
    arrival: int
    burst: int
    completion: int
    turnaround: int
    waiting: int
    response: int


Schedule = List[Tuple[str, int, int]]  # (pid, start, end)


def _validate_processes(processes: Iterable[Process]) -> List[Process]:
    """Return a list copy and reject malformed input."""
    procs = list(processes)
    for p in procs:
        if p.burst < 0:
            raise ValueError(f"Process {p.pid!r} has negative burst time")
    return procs


def _compute_metrics(processes: List[Process], schedule: Schedule) -> List[Metrics]:
    """Derive turnaround, waiting, and response times from a schedule."""
    arrival_map: Dict[str, Process] = {p.pid: p for p in processes}
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}

    for pid, start, end in schedule:
        if pid not in first_start:
            first_start[pid] = start
        completion[pid] = end

    metrics: List[Metrics] = []
    for p in processes:
        completion_time = completion[p.pid]
        turnaround = completion_time - p.arrival
        metrics.append(
            Metrics(
                pid=p.pid,
                arrival=p.arrival,
                burst=p.burst,
                completion=completion_time,
                turnaround=turnaround,
                waiting=turnaround - p.burst,
                response=first_start[p.pid] - p.arrival,
            )
        )
    return metrics


def fcfs(processes: Iterable[Process]) -> Tuple[Schedule, List[Metrics]]:
    """First-Come, First-Served (non-preemptive) scheduling."""
    procs = _validate_processes(processes)
    procs.sort(key=lambda p: (p.arrival, p.pid))

    schedule: Schedule = []
    time = 0
    for p in procs:
        if time < p.arrival:
            time = p.arrival
        start = time
        end = time + p.burst
        schedule.append((p.pid, start, end))
        time = end

    return schedule, _compute_metrics(procs, schedule)


def sjf(processes: Iterable[Process]) -> Tuple[Schedule, List[Metrics]]:
    """Shortest-Job-First (non-preemptive) scheduling.

    Tie-break order: shortest burst, then earliest arrival, then pid.
    """
    procs = _validate_processes(processes)
    remaining = list(procs)
    schedule: Schedule = []
    time = 0

    while remaining:
        available = [p for p in remaining if p.arrival <= time]
        if not available:
            time = min(p.arrival for p in remaining)
            continue

        p = min(available, key=lambda p: (p.burst, p.arrival, p.pid))
        start = time
        end = time + p.burst
        schedule.append((p.pid, start, end))
        time = end
        remaining.remove(p)

    return schedule, _compute_metrics(procs, schedule)


def srtf(processes: Iterable[Process]) -> Tuple[Schedule, List[Metrics]]:
    """Shortest-Remaining-Time-First (preemptive) scheduling."""
    procs = _validate_processes(processes)
    uncompleted = [
        {"process": p, "remaining": p.burst} for p in procs
    ]
    schedule: Schedule = []
    time = 0
    current = None
    current_start = 0

    while uncompleted:
        available = [item for item in uncompleted if item["process"].arrival <= time]
        if not available:
            time = min(item["process"].arrival for item in uncompleted)
            if current is not None:
                schedule.append((current["process"].pid, current_start, time))
                current = None
            continue

        p = min(
            available,
            key=lambda item: (
                item["remaining"],
                item["process"].arrival,
                item["process"].pid,
            ),
        )

        if current is not p:
            if current is not None:
                schedule.append((current["process"].pid, current_start, time))
            current = p
            current_start = time

        # Next possible preemption point: the next arrival of an unfinished job.
        next_arrival = min(
            (
                item["process"].arrival
                for item in uncompleted
                if item["process"].arrival > time
            ),
            default=None,
        )
        completion_time = time + p["remaining"]

        if next_arrival is not None and next_arrival < completion_time:
            p["remaining"] -= next_arrival - time
            time = next_arrival
        else:
            time = completion_time
            schedule.append((p["process"].pid, current_start, time))
            uncompleted.remove(p)
            current = None

    return schedule, _compute_metrics(procs, schedule)


def round_robin(
    processes: Iterable[Process], quantum: int
) -> Tuple[Schedule, List[Metrics]]:
    """Round-Robin scheduling with the given time quantum.

    Lower pid breaks ties when multiple processes arrive at the same time.
    """
    if quantum <= 0:
        raise ValueError("time quantum must be positive")

    procs = _validate_processes(processes)
    procs.sort(key=lambda p: (p.arrival, p.pid))

    remaining: Dict[str, int] = {p.pid: p.burst for p in procs}
    arrival_map: Dict[str, Process] = {p.pid: p for p in procs}
    schedule: Schedule = []
    ready: deque[str] = deque()
    time = 0
    arrival_idx = 0
    current_pid: str | None = None

    while remaining or current_pid is not None:
        # Admit newly arrived processes.
        while arrival_idx < len(procs) and procs[arrival_idx].arrival <= time:
            ready.append(procs[arrival_idx].pid)
            arrival_idx += 1

        # Requeue the previously preempted process if it still needs CPU time.
        if current_pid is not None and remaining.get(current_pid, 0) > 0:
            ready.append(current_pid)
            current_pid = None

        if not ready:
            if arrival_idx < len(procs):
                time = procs[arrival_idx].arrival
                continue
            break

        pid = ready.popleft()
        burst_left = remaining[pid]
        slice_len = min(quantum, burst_left)
        start = time
        end = time + slice_len
        schedule.append((pid, start, end))
        remaining[pid] -= slice_len

        if remaining[pid] == 0:
            del remaining[pid]
            current_pid = None
        else:
            current_pid = pid

        time = end

    return schedule, _compute_metrics(procs, schedule)


def priority_schedule(processes: Iterable[Process]) -> Tuple[Schedule, List[Metrics]]:
    """Non-preemptive priority scheduling.

    Smaller priority numbers indicate higher priority.
    """
    procs = _validate_processes(processes)
    remaining = list(procs)
    schedule: Schedule = []
    time = 0

    while remaining:
        available = [p for p in remaining if p.arrival <= time]
        if not available:
            time = min(p.arrival for p in remaining)
            continue

        p = min(available, key=lambda p: (p.priority, p.arrival, p.pid))
        start = time
        end = time + p.burst
        schedule.append((p.pid, start, end))
        time = end
        remaining.remove(p)

    return schedule, _compute_metrics(procs, schedule)


def multilevel_queue(processes: Iterable[Process]) -> Tuple[Schedule, List[Metrics]]:
    """Fixed-priority multilevel queue: serve queues 0, 1, 2... in order.

    Within each queue jobs run FCFS.  This is a simplified model; real
    multilevel-feedback queues can move jobs between queues.
    """
    procs = _validate_processes(processes)
    groups: Dict[int, List[Process]] = {}
    for p in procs:
        groups.setdefault(p.queue, []).append(p)

    schedule: Schedule = []
    time = 0
    for queue_idx in sorted(groups):
        queue_jobs = sorted(groups[queue_idx], key=lambda p: (p.arrival, p.pid))
        for p in queue_jobs:
            if time < p.arrival:
                time = p.arrival
            start = time
            end = time + p.burst
            schedule.append((p.pid, start, end))
            time = end

    return schedule, _compute_metrics(procs, schedule)


def average_turnaround(metrics: List[Metrics]) -> float:
    """Average turnaround time across the given metrics."""
    if not metrics:
        return 0.0
    return sum(m.turnaround for m in metrics) / len(metrics)


def average_waiting(metrics: List[Metrics]) -> float:
    """Average waiting time across the given metrics."""
    if not metrics:
        return 0.0
    return sum(m.waiting for m in metrics) / len(metrics)


def average_response(metrics: List[Metrics]) -> float:
    """Average response time across the given metrics."""
    if not metrics:
        return 0.0
    return sum(m.response for m in metrics) / len(metrics)


def format_schedule(schedule: Schedule) -> str:
    """Pretty-print a CPU schedule as a list of intervals."""
    if not schedule:
        return "(empty schedule)"
    parts = [f"{pid}[{start}-{end}]" for pid, start, end in schedule]
    return " → ".join(parts)


def format_metrics(metrics: List[Metrics]) -> str:
    """Pretty-print per-process metrics and averages."""
    if not metrics:
        return "(no metrics)"

    header = f"{'PID':>4} {'Arr':>3} {'Burst':>5} {'Comp':>4} {'TAT':>4} {'Wait':>4} {'Resp':>4}"
    lines = [header, "-" * len(header)]
    for m in metrics:
        lines.append(
            f"{m.pid:>4} {m.arrival:>3} {m.burst:>5} {m.completion:>4} "
            f"{m.turnaround:>4} {m.waiting:>4} {m.response:>4}"
        )
    lines.append("-" * len(header))
    lines.append(
        f"{'Avg':>4} {'':>3} {'':>5} {'':>4} "
        f"{average_turnaround(metrics):>4.1f} {average_waiting(metrics):>4.1f} "
        f"{average_response(metrics):>4.1f}"
    )
    return "\n".join(lines)


def _demo() -> None:
    processes = [
        Process("P1", arrival=0, burst=8, priority=2),
        Process("P2", arrival=1, burst=4, priority=1),
        Process("P3", arrival=2, burst=9, priority=3),
        Process("P4", arrival=3, burst=5, priority=2),
    ]

    algorithms = [
        ("FCFS", fcfs(processes)),
        ("SJF (non-preemptive)", sjf(processes)),
        ("SRTF (preemptive)", srtf(processes)),
        ("Round Robin (q=3)", round_robin(processes, quantum=3)),
        ("Priority (non-preemptive)", priority_schedule(processes)),
    ]

    for name, (schedule, metrics) in algorithms:
        print(f"=== {name} ===")
        print(format_schedule(schedule))
        print(format_metrics(metrics))
        print()

    # Multilevel queue uses the `queue` attribute.
    ml_procs = [
        Process("Sys", arrival=0, burst=3, priority=1, queue=0),
        Process("App1", arrival=0, burst=5, priority=2, queue=1),
        Process("App2", arrival=1, burst=2, priority=2, queue=1),
        Process("Idle", arrival=2, burst=4, priority=3, queue=2),
    ]
    schedule, metrics = multilevel_queue(ml_procs)
    print("=== Multilevel Queue (queues 0→1→2, FCFS inside each) ===")
    print(format_schedule(schedule))
    print(format_metrics(metrics))


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
