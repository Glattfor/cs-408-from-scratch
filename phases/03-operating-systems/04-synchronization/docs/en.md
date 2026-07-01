# Synchronization

> Multiple threads sharing memory is easy; making them cooperate without corrupting that memory is what operating systems are for.

**Type:** Build
**Languages:** Python
**Prerequisites:** Processes and Threads, CPU Scheduling
**Time:** ~70 minutes

## Learning Objectives

- Identify race conditions and the critical-section problem.
- Implement mutexes and counting semaphores from their state invariants.
- Simulate the producer-consumer and reader-writer coordination patterns.
- Predict which execution traces are safe and which leave shared data inconsistent.
- Map synchronization primitives back to 408 exam questions.

## The Problem

Two threads increment a shared counter.  Each does:

1. Load `counter` into a register.
2. Add 1.
3. Store back to `counter`.

If their instructions interleave, both can load the same value, both add 1, and both store the same result.  The counter increases by 1 even though two increments ran.  This is a **race condition**, and the sequence `load–inc–store` is a **critical section**: code that accesses shared data and must appear to execute atomically with respect to other threads using the same data.

408 expects you to recognize when a trace is unsafe and which primitive fixes it.

## Concept

### Critical section and mutual exclusion

A correct solution to the critical-section problem must satisfy three properties:

- **Mutual exclusion:** only one thread may be in its critical section at a time.
- **Progress:** if no thread is in its critical section and some threads wish to enter, the selection cannot be postponed indefinitely.
- **Bounded waiting:** every thread that requests entry eventually gets in.

A **mutex** (mutual exclusion lock) provides the simplest form: acquire before the critical section, release after.  Ownership matters — the thread that acquires must release.

```mermaid
sequenceDiagram
    participant T0 as Thread 0
    participant M as Mutex
    participant T1 as Thread 1
    T0->>M: acquire
    M-->>T0: granted (owner=0)
    T0->>T0: critical section
    T1->>M: acquire
    M--xT1: blocked
    T0->>M: release
    M-->>T1: granted (owner=1)
    T1->>T1: critical section
    T1->>M: release
```

### Semaphores

A **counting semaphore** generalizes a mutex.  It stores a non-negative integer and supports two atomic operations:

- `wait(tid)` — if the value is positive, decrement it and proceed; otherwise block.
- `signal()` — if threads are waiting, wake one; otherwise increment the value.

A semaphore initialized to 1 behaves like a mutex.  A semaphore initialized to `N` allows up to `N` threads into a region at once.

### Producer-consumer

A producer deposits items into a bounded buffer; a consumer removes them.  Three synchronization objects are needed:

- `mutex` — protects the buffer itself (binary).
- `empty` — counts free slots (initialized to buffer size).
- `full` — counts filled slots (initialized to 0).

```mermaid
flowchart LR
    subgraph Producer
        P1[wait empty] --> P2[acquire mutex]
        P2 --> P3[append item]
        P3 --> P4[release mutex]
        P4 --> P5[signal full]
    end
    subgraph Consumer
        C1[wait full] --> C2[acquire mutex]
        C2 --> C3[remove item]
        C3 --> C4[release mutex]
        C4 --> C5[signal empty]
    end
```

The order matters: wait on the counting semaphore first, then acquire the mutex.  Reversing them causes deadlock under a full or empty buffer.

### Reader-writer

A **reader-writer lock** allows many readers simultaneously or one writer exclusively.  A writer-preferring variant blocks new readers when writers are waiting, preventing writer starvation.  This maps directly to file-system and database concurrency questions.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Reading: acquire_read
    Reading --> Reading: acquire_read
    Reading --> Writing: last release_read & waiting writer
    Idle --> Writing: acquire_write
    Writing --> Idle: release_write
    Writing --> Writing: waiting writer next
    Writing --> Reading: waiting readers next
```

## Build It

Open `code/main.py`.  It contains from-scratch state-machine implementations of:

- `Mutex` — tracks `locked`, `owner`, and a FIFO `wait_queue`.
- `Semaphore` — tracks a non-negative value and a FIFO wait queue.
- `ReaderWriterLock` — tracks reader count, writer flag, and separate reader/writer wait queues with writer preference.
- `RaceTraceSimulator` — enumerates every interleaving of two threads operating on a shared counter.

Key implementation details:

- **Mutex handoff:** on `release`, if waiters exist, ownership transfers directly to the next waiter.  This keeps the lock continuously locked and models FIFO wake-up.
- **Semaphore invariant:** `signal` only increments the value when no thread is waiting; otherwise it consumes the slot by awakening a waiter while leaving the value at 0.
- **Reader-writer preference:** new readers are rejected while `waiting_writers` is non-empty, so a queued writer enters before later readers.
- **Race traces:** the simulator recursively explores both threads at each step, ignoring branches where a thread is blocked by a lock.

## Use It

Run the demo:

```bash
cd phases/03-operating-systems/04-synchronization/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try extending the simulator:

- Add a third thread and watch the number of interleavings explode — this is why reasoning beats exhaustive testing for real code.
- Change the reader-writer lock to reader preference and observe how a writer can starve.
- Implement the dining-philosophers problem with semaphores and detect deadlock traces.

## Complexity Analysis

| Primitive | Operation | Time | Space |
|-----------|-----------|------|-------|
| Mutex | `acquire` / `release` | O(1) | O(w) waiters |
| Semaphore | `wait` / `signal` | O(1) | O(w) waiters |
| Reader-writer lock | acquire / release | O(1) | O(w) waiters |
| Race trace enumeration | all interleavings | O((m+n)!/(m!n!)) | O(m+n) stack |

The exponential cost of enumerating interleavings is exactly why synchronization primitives exist: they collapse the set of observable traces to the safe ones.

## Exam Notes

- **Race condition vs. deadlock:** a race condition corrupts data because ordering is unconstrained; deadlock occurs when threads wait on each other forever.  Both are concurrency bugs, but they require different fixes.
- **Mutex release rule:** on a standard mutex, only the owner may release.  POSIX enforces this; exam questions often test whether a thread can release a lock it did not acquire.
- **Producer-consumer ordering:** always `wait(empty/full)` before `acquire(mutex)`.  Doing the opposite can deadlock when the buffer is full (producer holds mutex, waits forever on `empty`) or empty (consumer holds mutex, waits forever on `full`).
- **Semaphore value interpretation:** `empty = k` means there are `k` slots available for producers to fill.  `full = k` means there are `k` items available for consumers to remove.
- **Reader-writer fairness:** 408 questions often specify whether readers or writers are preferred.  A writer-preferring lock blocks new readers behind waiting writers; a reader-preferring lock can starve writers.
- **Critical-section properties:** if a solution question asks you to verify correctness, check mutual exclusion, progress, and bounded waiting in that order.
