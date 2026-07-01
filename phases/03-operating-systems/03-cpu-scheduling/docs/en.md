# CPU Scheduling

> The OS cannot make the CPU faster, but it can decide which ready process runs next — and that decision determines response time, throughput, and fairness.

**Type:** Build
**Languages:** Python
**Prerequisites:** Processes and Threads
**Time:** ~60 minutes

## Learning Objectives

- Contrast preemptive and non-preemptive scheduling policies.
- Simulate FCFS, SJF, SRTF, Round Robin, priority, and multilevel queue schedulers from scratch.
- Compute turnaround time, waiting time, and response time from a CPU schedule.
- Identify the scheduling algorithm that matches a 408 problem from its rules and metrics.
- Explain starvation, the convoy effect, and how tie-breaking affects exam answers.

## The Problem

A single CPU can execute only one process at a time, but many processes are ready to run.  The OS scheduler must repeatedly answer: *who gets the CPU now?*  Different goals produce different policies:

- **Minimize average waiting time** → favor short jobs.
- **Guarantee fairness** → give everyone a turn.
- **Meet deadlines or importance** → favor high-priority work.
- **Avoid starvation** → ensure low-priority jobs eventually run.

A bad scheduling decision can create a **convoy effect** (one long job blocks many short jobs) or **starvation** (a low-priority job is never picked).  408 questions usually give arrival times, burst times, and maybe priorities, then ask for the schedule and its average turnaround or waiting time.

## Concept

### Key metrics

For every process, three numbers matter:

- **Turnaround time** = completion time − arrival time.
- **Waiting time** = turnaround time − burst time.
- **Response time** = first time the process gets the CPU − arrival time.

Average values are computed across all processes.  The correct schedule depends on the algorithm and on the tie-breaking rule; on the exam, always apply the rule stated in the question.

### First-Come, First-Served (FCFS)

The simplest non-preemptive policy: ready processes are placed in a FIFO queue, and the CPU runs each job to completion.  It is easy to implement but suffers from the **convoy effect** — a long early job delays every short job behind it.

```mermaid
flowchart LR
    READY[Ready queue FIFO] -->|dispatch| CPU
    CPU -->|complete| DONE[Done]
```

### Shortest-Job-First (SJF)

Non-preemptive SJF picks the ready process with the smallest burst time.  It minimizes average waiting time when all jobs are available at the same time, but it can starve long jobs if short jobs keep arriving.

### Shortest-Remaining-Time-First (SRTF)

The preemptive version of SJF.  When a new process arrives, compare its burst time with the remaining time of the currently running process.  If the new job is shorter, preempt the current one.

```mermaid
flowchart LR
    NEW[New arrival] -->|remaining < current| PREEMPT[Preempt running job]
    PREEMPT --> READY[Return old job to ready queue]
    READY --> CPU
```

### Round Robin (RR)

Every ready process gets a small time slice called a **quantum**.  When the quantum expires, the running process is moved to the tail of the ready queue.  RR is fair and gives predictable response times, but a quantum that is too small causes excessive context-switch overhead.

```mermaid
flowchart LR
    READY[Ready queue] -->|dispatch| CPU
    CPU -->|quantum expires| TAIL[Append to tail]
    TAIL --> READY
    CPU -->|job completes| DONE[Done]
```

### Priority scheduling

Each process has a priority number; lower numbers usually mean higher priority.  The scheduler picks the ready process with the highest priority.  Pure priority can starve low-priority jobs, so real systems may **age** waiting jobs by increasing their priority over time.

### Multilevel queue

Ready processes are partitioned into several queues, often by process type (system, interactive, batch).  The OS picks from the highest-priority queue first and only moves to lower queues when the higher ones are empty.

```mermaid
flowchart TD
    subgraph "Multilevel queues"
        Q0[System queue q=0]
        Q1[Interactive queue q=1]
        Q2[Batch queue q=2]
    end
    CPU[CPU]
    Q0 -->|only if empty below| CPU
    Q1 -->|only if Q0 empty| CPU
    Q2 -->|only if Q0 and Q1 empty| CPU
```

## Build It

Open [`code/main.py`](../code/main.py).  It contains from-scratch schedulers and metric calculators:

- `Process` — stores `pid`, `arrival`, `burst`, `priority`, and `queue`.
- `fcfs()` — first-come, first-served.
- `sjf()` — non-preemptive shortest-job-first.
- `srtf()` — preemptive shortest-remaining-time-first.
- `round_robin()` — time-sliced scheduling.
- `priority_schedule()` — non-preemptive priority scheduling.
- `multilevel_queue()` — fixed-priority queues served top-down.
- `Metrics` and helper averages for turnaround, waiting, and response times.

Key implementation details:

- **Non-preemptive algorithms** never interrupt a running process; they simply choose the next job when the current one finishes.
- **Preemptive algorithms** re-evaluate the decision at every arrival event.
- **Tie-breaking** uses arrival time first, then pid, so schedules are deterministic.
- **Idle CPU** is handled by jumping the clock forward to the next arrival.

## Use It

Run the demo:

```bash
cd phases/03-operating-systems/03-cpu-scheduling/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try changing the arrival times, burst times, or quantum to see how the metrics change.  A classic 408 exercise is to prove that SJF gives the minimum average waiting time for a fixed set of simultaneous jobs, while RR trades some waiting time for better response time.

## Complexity Analysis

Let *n* be the number of processes.

| Algorithm | Build/run time per decision | Notes |
|-----------|----------------------------|-------|
| FCFS | O(n log n) to sort by arrival | Otherwise O(1) dispatch per job |
| SJF | O(n) per decision | Scan ready jobs for shortest burst |
| SRTF | O(n) per arrival event | Re-scan after every arrival or completion |
| Round Robin | O(1) per quantum | Ready queue is a deque |
| Priority | O(n) per decision | Scan ready jobs for highest priority |
| Multilevel queue | O(n log n) to sort into queues | Then O(1) queue selection |

The dominant real cost is usually the context switch, not the scheduling algorithm itself.

## Exam Notes

- **FCFS convoy effect:** a long CPU-bound job at the front of the queue delays all short interactive jobs behind it.
- **SJF vs SRTF:** SJF is non-preemptive; SRTF is preemptive.  If a problem says "shortest job first" without mentioning preemption, assume non-preemptive unless stated otherwise.
- **Tie-breaking matters:** when two jobs have the same burst, arrival, or priority, the order you choose changes the schedule.  Use the rule given in the problem; if none is given, use FCFS order (earlier arrival, then lower pid).
- **Starvation:** pure priority and pure SJF can starve low-priority or long jobs.  Aging is the standard fix.
- **Round Robin quantum:** a very large quantum makes RR behave like FCFS; a very small quantum increases context-switch overhead.
- **Response time vs turnaround:** optimize response time for interactive workloads; optimize turnaround for batch throughput.
- **Multilevel queue trap:** jobs do not move between queues in a plain multilevel queue; multilevel-feedback queues do allow promotion and demotion.
