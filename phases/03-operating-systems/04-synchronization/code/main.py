"""
Synchronization — mutex, semaphore, producer-consumer, reader-writer.

Lesson docs: phases/03-operating-systems/04-synchronization/docs/en.md
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Callable


class Mutex:
    """Mutual-exclusion lock implemented as a state machine.

    ``acquire`` returns ``True`` when the caller now owns the lock and
    ``False`` when the caller must wait.  ``release`` wakes the next
    waiter if one exists, transferring ownership while keeping the lock
    locked.
    """

    def __init__(self) -> None:
        self.locked = False
        self.owner: int | None = None
        self.wait_queue: deque[int] = deque()

    def acquire(self, tid: int) -> bool:
        if self.locked:
            self.wait_queue.append(tid)
            return False
        self.locked = True
        self.owner = tid
        return True

    def release(self, tid: int) -> None:
        if not self.locked:
            raise RuntimeError("release of unlocked mutex")
        if self.owner != tid:
            raise RuntimeError("mutex released by non-owner")
        if self.wait_queue:
            self.owner = self.wait_queue.popleft()
            # Lock remains locked; ownership is handed off.
        else:
            self.locked = False
            self.owner = None


class Semaphore:
    """Counting semaphore with FIFO wait queue."""

    def __init__(self, value: int) -> None:
        if value < 0:
            raise ValueError("semaphore value cannot be negative")
        self.value = value
        self.wait_queue: deque[int] = deque()

    def wait(self, tid: int) -> bool:
        """P / down operation."""
        if self.value > 0:
            self.value -= 1
            return True
        self.wait_queue.append(tid)
        return False

    def signal(self) -> None:
        """V / up operation."""
        if self.wait_queue:
            self.wait_queue.popleft()
            # The slot is consumed by the awakened waiter; value stays 0.
        else:
            self.value += 1


class ReaderWriterLock:
    """Reader-writer lock with writer preference.

    Multiple readers may hold the lock at the same time, but a writer
    requires exclusive access.  Waiting writers block new readers to
    avoid writer starvation.
    """

    def __init__(self) -> None:
        self.readers = 0
        self.writer = False
        self.owner_writer: int | None = None
        self.waiting_readers: deque[int] = deque()
        self.waiting_writers: deque[int] = deque()

    def acquire_read(self, tid: int) -> bool:
        if self.writer or self.waiting_writers:
            self.waiting_readers.append(tid)
            return False
        self.readers += 1
        return True

    def release_read(self, tid: int) -> None:
        if self.readers <= 0:
            raise RuntimeError("no active reader")
        self.readers -= 1
        if self.readers == 0 and self.waiting_writers:
            self.owner_writer = self.waiting_writers.popleft()
            self.writer = True

    def acquire_write(self, tid: int) -> bool:
        if self.readers > 0 or self.writer:
            self.waiting_writers.append(tid)
            return False
        self.writer = True
        self.owner_writer = tid
        return True

    def release_write(self, tid: int) -> None:
        if not self.writer or self.owner_writer != tid:
            raise RuntimeError("invalid write release")
        self.writer = False
        self.owner_writer = None
        if self.waiting_writers:
            self.owner_writer = self.waiting_writers.popleft()
            self.writer = True
        elif self.waiting_readers:
            self.readers = len(self.waiting_readers)
            self.waiting_readers.clear()


State = tuple[int, int, int, int | None]
# (shared_counter, register0, register1, lock_holder)


def _load(state: State, tid: int) -> State | None:
    counter, r0, r1, lock = state
    if lock is not None and lock != tid:
        return None
    if tid == 0:
        return (counter, counter, r1, lock)
    return (counter, r0, counter, lock)


def _inc(state: State, tid: int) -> State | None:
    counter, r0, r1, lock = state
    if lock is not None and lock != tid:
        return None
    if tid == 0:
        return (counter, r0 + 1, r1, lock)
    return (counter, r0, r1 + 1, lock)


def _store(state: State, tid: int) -> State | None:
    counter, r0, r1, lock = state
    if lock is not None and lock != tid:
        return None
    if tid == 0:
        return (r0, r0, r1, lock)
    return (r1, r0, r1, lock)


def _acquire(state: State, tid: int) -> State | None:
    counter, r0, r1, lock = state
    if lock is not None:
        return None
    return (counter, r0, r1, tid)


def _release(state: State, tid: int) -> State | None:
    counter, r0, r1, lock = state
    if lock != tid:
        return None
    return (counter, r0, r1, None)


@dataclass
class RaceTraceSimulator:
    """Deterministically enumerate every interleaving of two threads.

    Each thread is a sequence of operations on a shared counter.  The
    simulator returns the set of reachable final counter values and the
    number of distinct interleavings.
    """

    ops: dict[str, Callable[[State, int], State | None]] = field(
        default_factory=lambda: {
            "load": _load,
            "inc": _inc,
            "store": _store,
            "acquire": _acquire,
            "release": _release,
        }
    )

    def __post_init__(self) -> None:
        self.results: set[int] = set()
        self.traces: list[list[str]] = []

    def simulate(
        self,
        thread0: list[str],
        thread1: list[str],
    ) -> tuple[set[int], int]:
        self.results.clear()
        self.traces.clear()
        self._run(thread0, thread1, (0, 0, 0, None), [])
        return self.results, len(self.traces)

    def _run(
        self,
        a: list[str],
        b: list[str],
        state: State,
        trace: list[str],
    ) -> None:
        if not a and not b:
            self.results.add(state[0])
            self.traces.append(trace.copy())
            return
        for tid, seq, name in ((0, a, "T0"), (1, b, "T1")):
            if not seq:
                continue
            op = self.ops[seq[0]]
            new_state = op(state, tid)
            if new_state is None:
                # Thread is blocked; skip this branch.
                continue
            new_a = a[1:] if tid == 0 else a
            new_b = b[1:] if tid == 1 else b
            self._run(new_a, new_b, new_state, trace + [f"{name}:{seq[0]}"])


def _demo_race_condition() -> None:
    print("=== Race condition: lost update ===")
    sim = RaceTraceSimulator()
    unsafe_ops = ["load", "inc", "store"]
    results, count = sim.simulate(unsafe_ops, unsafe_ops)
    print(f"Without synchronization: {count} interleavings, final counters {sorted(results)}")

    safe_ops = ["acquire", "load", "inc", "store", "release"]
    results, count = sim.simulate(safe_ops, safe_ops)
    print(f"With mutex:              {count} interleavings, final counters {sorted(results)}")
    print()


def _demo_mutex() -> None:
    print("=== Mutex handoff ===")
    lock = Mutex()
    print(f"T0 acquire -> {lock.acquire(0)}, owner={lock.owner}")
    print(f"T1 acquire -> {lock.acquire(1)}, wait_queue={list(lock.wait_queue)}")
    print(f"T2 acquire -> {lock.acquire(2)}, wait_queue={list(lock.wait_queue)}")
    print(f"T0 release -> owner={lock.owner}, wait_queue={list(lock.wait_queue)}")
    lock.release(0)
    print(f"T1 release -> owner={lock.owner}, wait_queue={list(lock.wait_queue)}")
    lock.release(1)
    print(f"T2 release -> locked={lock.locked}")
    lock.release(2)
    print()


def _demo_semaphore() -> None:
    print("=== Counting semaphore ===")
    sem = Semaphore(2)
    print(f"initial value={sem.value}")
    print(f"T0 wait -> {sem.wait(0)}, value={sem.value}")
    print(f"T1 wait -> {sem.wait(1)}, value={sem.value}")
    print(f"T2 wait -> {sem.wait(2)}, wait_queue={list(sem.wait_queue)}")
    sem.signal()
    print(f"signal -> value={sem.value}, wait_queue={list(sem.wait_queue)}")
    sem.signal()
    print(f"signal -> value={sem.value}")
    print()


def _demo_producer_consumer() -> None:
    print("=== Producer-consumer (buffer size 1) ===")
    mutex = Mutex()
    empty = Semaphore(1)
    full = Semaphore(0)
    buffer: list[str] = []

    def producer_step(tid: int, item: str) -> None:
        print(f"  P{tid} wait(empty) -> {empty.wait(tid)}, empty={empty.value}")
        print(f"  P{tid} acquire(mutex) -> {mutex.acquire(tid)}, owner={mutex.owner}")
        buffer.append(item)
        print(f"  P{tid} produced '{item}', buffer={buffer}")
        mutex.release(tid)
        print(f"  P{tid} release(mutex) -> owner={mutex.owner}")
        full.signal()
        print(f"  P{tid} signal(full) -> full={full.value}, wait={list(full.wait_queue)}")

    def consumer_step(tid: int) -> None:
        print(f"  C{tid} wait(full) -> {full.wait(tid)}, full={full.value}")
        print(f"  C{tid} acquire(mutex) -> {mutex.acquire(tid)}, owner={mutex.owner}")
        item = buffer.pop(0)
        print(f"  C{tid} consumed '{item}', buffer={buffer}")
        mutex.release(tid)
        print(f"  C{tid} release(mutex) -> owner={mutex.owner}")
        empty.signal()
        print(f"  C{tid} signal(empty) -> empty={empty.value}, wait={list(empty.wait_queue)}")

    producer_step(0, "A")
    consumer_step(0)
    producer_step(1, "B")
    consumer_step(1)
    print()


def _demo_reader_writer() -> None:
    print("=== Reader-writer lock ===")
    rw = ReaderWriterLock()
    print(f"T0 acquire_read -> {rw.acquire_read(0)}, readers={rw.readers}")
    print(f"T1 acquire_read -> {rw.acquire_read(1)}, readers={rw.readers}")
    print(f"T2 acquire_write -> {rw.acquire_write(2)}, waiting_writers={list(rw.waiting_writers)}")
    print(f"T3 acquire_read -> {rw.acquire_read(3)}, waiting_readers={list(rw.waiting_readers)}")
    rw.release_read(0)
    print(f"T0 release_read -> readers={rw.readers}, writer={rw.writer}, owner={rw.owner_writer}")
    rw.release_read(1)
    print(f"T1 release_read -> readers={rw.readers}, writer={rw.writer}, owner={rw.owner_writer}")
    rw.release_write(2)
    print(f"T2 release_write -> readers={rw.readers}, writer={rw.writer}")
    print()


def main() -> None:
    _demo_race_condition()
    _demo_mutex()
    _demo_semaphore()
    _demo_producer_consumer()
    _demo_reader_writer()


if __name__ == "__main__":
    main()
