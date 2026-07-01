# Processes and Threads

> The OS turns a static program into a living process, and threads let a process do many things at once without giving each activity its own address space.

**Type:** Build
**Languages:** Python
**Prerequisites:** OS Overview
**Time:** ~60 minutes

## Learning Objectives

- Contrast a program, a process, and a thread in terms of memory and execution state.
- Identify the fields stored in a Process Control Block (PCB) and a Thread Control Block (TCB).
- Trace process state transitions and explain what triggers each transition.
- Simulate a context switch by saving and restoring CPU registers, the program counter, and the stack pointer.
- Compare user-level threads, kernel-level threads, and the many-to-one, one-to-one, and many-to-many multithreading models.
- Recognize 408-style wording that distinguishes per-process from per-thread state.

## The Problem

A program sitting on disk is just bytes.  When the OS loads it, allocates resources, and starts an execution stream, it becomes a **process**.  Early systems ran one process at a time; modern systems run hundreds, and each process may run several execution streams called **threads**.

The OS must therefore keep track of:

1. **Who** the process is (PID, owner, parent).
2. **Where** it is in execution (program counter, registers, stack pointer).
3. **What** resources it owns (memory regions, open files, devices).
4. **How** it shares those resources among its threads.

When the OS pauses one process or thread to run another, it must save enough state to resume later — that operation is a **context switch**, and its cost is a central concern in OS design.

## Concept

### Program vs process vs thread

| Entity | What it is | Key state |
|--------|------------|-----------|
| **Program** | Static code and data on disk | None while dormant |
| **Process** | Program in execution with its own address space | PCB: PID, PC, registers, memory limits, open files |
| **Thread** | A single flow of control inside a process | TCB: TID, PC, registers, stack pointer; shares code/data/heap with peers |

A process is the unit of **resource ownership**; a thread is the unit of **CPU scheduling**.

### Process states

A process moves through a small state machine during its lifetime:

```mermaid
flowchart LR
    NEW -->|admitted| READY
    READY -->|dispatch| RUNNING
    RUNNING -->|interrupt or yield| READY
    RUNNING -->|I/O request or wait| WAITING
    WAITING -->|I/O completion| READY
    RUNNING -->|exit| TERMINATED
```

- **New:** the process is being created but not yet admitted to the ready queue.
- **Ready:** waiting for the CPU.
- **Running:** executing on the CPU.
- **Waiting / Blocked:** waiting for an event such as I/O completion.
- **Terminated:** finished; resources are being reclaimed.

### The Process Control Block (PCB)

The PCB is the kernel data structure that describes a process.  A typical 408 PCB contains:

- Process ID (PID) and parent PID.
- Process state.
- Program counter (PC) and CPU registers.
- Memory-management information (base/limit or page tables).
- Accounting information (CPU time used, start time).
- I/O status information (open files, devices).

When the OS context-switches between processes, it saves the old values into the old PCB and loads the new values from the new PCB.

### Threads and the TCB

A thread is a lightweight execution context.  Threads in the same process share:

- Code section
- Data section
- Heap
- Open files and other resources

Each thread has its own:

- Thread ID (TID)
- Program counter
- Register set
- Stack pointer and stack
- State

Because threads share so much, switching between threads in the same process is cheaper than switching between processes — the memory-management context usually stays the same.

### User-level vs kernel-level threads

Threads can be implemented in user space or managed by the kernel:

- **User-level threads:** the thread library in user space manages TCBs and schedules threads.  The kernel sees only one process.  Fast to create and switch, but a blocking system call blocks every thread in the process.
- **Kernel-level threads:** the kernel maintains TCBs.  Blocking one thread does not block others, but thread operations require kernel mode and are slower.

### Multithreading models

```mermaid
flowchart LR
    subgraph "Many-to-one"
        M1U1[User thread] --- K1[Kernel thread]
        M1U2[User thread] --- K1
        M1U3[User thread] --- K1
    end
    subgraph "One-to-one"
        O1U1[User thread] --- O1K1[Kernel thread]
        O1U2[User thread] --- O1K2[Kernel thread]
        O1U3[User thread] --- O1K3[Kernel thread]
    end
    subgraph "Many-to-many"
        MMU1[User thread] --- MMK1[Kernel thread]
        MMU2[User thread] --- MMK1
        MMU3[User thread] --- MMK2[Kernel thread]
        MMU4[User thread] --- MMK2
    end
```

| Model | User threads | Kernel threads | Main trade-off |
|-------|--------------|----------------|----------------|
| Many-to-one | Many | One | Fast, but one blocking call blocks all |
| One-to-one | One each | Many | True parallelism, but kernel overhead |
| Many-to-many | Many | Fewer | Best of both: multiplex users over kernel threads |

## Build It

Open [`code/main.py`](../code/main.py).  It contains a from-scratch OS simulator focused on processes and threads:

- `ProcessState` and `ThreadState` enums model the lifecycle states.
- `ThreadControlBlock` stores per-thread CPU state: TID, program counter, registers, and stack pointer.
- `ProcessControlBlock` stores per-process state: PID, parent, state, program counter, memory bounds, open files, and accounting.
- `Process` bundles a PCB with its thread table and exposes `create_thread()`.
- `Scheduler` runs a round-robin policy, performs context switches, and counts how many times the CPU switches execution context.
- `ThreadingModelSimulator` demonstrates the behavior of many-to-one, one-to-one, and many-to-many models when a thread blocks.

Key implementation details to study:

- **Context switch:** `_context_switch()` saves the current PC, registers, and stack pointer into the outgoing TCB/PCB, then loads them from the incoming TCB/PCB.  This mirrors the hardware operation the OS performs.
- **State transitions:** `admit()`, `dispatch()`, `block()`, and `unblock()` are the only places the state machine changes.
- **Thread sharing:** threads in the same process reference the same PCB, so they share memory limits and open files automatically.

## Use It

Run the demo:

```bash
cd phases/03-operating-systems/02-processes-and-threads/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try extending the simulator to match 408-style questions:

- Add a `fork()` operation that creates a new process with a copied PCB and a single thread.
- Add a `join(pid)` operation that blocks the caller until the target process terminates.
- Compare the number of context switches when a process has 1 thread versus 4 threads doing short computations.

On a real Linux system you can inspect live processes and threads:

```bash
# Show process tree
pstree -p $$

# Show threads of a process
ps -L -p <pid>
```

That output shows real PIDs and kernel thread IDs (TIDs), matching the abstraction in the simulator.

## Complexity Analysis

The simulator is a model; real context-switch cost is dominated by hardware overhead.  Still, the algorithmic costs are instructive:

| Operation | Time | Notes |
|-----------|------|-------|
| Admit a process | O(1) | Append to ready queue |
| Dispatch next process | O(1) | Dequeue + load PCB |
| Context switch (process) | O(1) register save/restore | Real systems also flush TLB, cache effects |
| Context switch (thread, same process) | O(1), cheaper | No address-space change |
| Thread create within process | O(1) | Allocate TCB and stack |
| Find ready thread | O(t) | `t` = threads in the process |

In practice, a process switch is more expensive than a thread switch because the memory-management unit context and cache working set usually change.

## Exam Notes

- A **program** is not a **process**.  A program becomes a process only when it is loaded and given a PCB.
- The PCB is the data structure that makes context switching possible; without it, the OS could not resume a paused process.
- **Context switch vs mode switch:** a context switch saves/restores process state and may happen inside the kernel after a mode switch.  A mode switch alone only changes privilege level.
- Threads share code, data, heap, and open files; they do **not** share registers, program counter, or stack.
- In the **many-to-one** model, the kernel schedules only the process, so a blocking system call by any user thread blocks the entire process.
- In the **one-to-one** model, each user thread maps to a kernel thread, so blocking one thread does not block others, but creating many threads consumes kernel resources.
- A question that asks "what state does a process enter after issuing an I/O request?" expects **Waiting / Blocked**, not Ready.
