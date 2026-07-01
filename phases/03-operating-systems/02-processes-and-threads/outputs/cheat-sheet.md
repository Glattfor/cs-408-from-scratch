# Processes and Threads Cheat Sheet

## Program vs process vs thread

| Entity | Unit of resource ownership | Unit of CPU scheduling | Address space |
|--------|---------------------------|------------------------|---------------|
| Program | — | — | On disk only |
| Process | Yes | Yes | Private |
| Thread | No | Yes | Shares process address space |

## Process states

```mermaid
flowchart LR
    NEW -->|admit| READY
    READY -->|dispatch| RUNNING
    RUNNING -->|interrupt/yield| READY
    RUNNING -->|I/O or wait| WAITING
    WAITING -->|I/O complete| READY
    RUNNING -->|exit| TERMINATED
```

## PCB vs TCB

### PCB (Process Control Block)

- PID, parent PID, process state
- Program counter (PC) and CPU registers
- Memory base / limit (or page tables)
- Open files / I/O status
- Accounting info (CPU time, start time)

### TCB (Thread Control Block)

- TID, owner PID, thread state
- PC, registers, stack pointer
- Does **not** contain address-space info (shared via PCB)

## Context switch steps

1. Save outgoing state into PCB/TCB (PC, registers, stack pointer).
2. Select next process/thread.
3. Load incoming state from PCB/TCB.
4. Resume execution.

A **context switch** often follows a **mode switch** but is not the same thing.

## Thread sharing rules

Shared by all threads in a process:

- Code section
- Data section / heap
- Open files and devices
- Signal handlers

Private to each thread:

- Thread ID (TID)
- Program counter
- Register set
- Stack pointer and stack

## Multithreading models

| Model | User threads | Kernel threads | Blocking impact |
|-------|--------------|----------------|-----------------|
| Many-to-one | Many | 1 | One block stalls all |
| One-to-one | 1 each | Many | One block stalls only itself |
| Many-to-many | Many | Fewer | Blocks users on same kernel thread |

## 408 exam traps

- **Program ≠ process ≠ thread.** A program is static; a process is an execution instance with resources; a thread is a flow of control inside a process.
- **Context switch vs mode switch:** a mode switch changes privilege level; a context switch saves/restores process or thread state and may happen afterward.
- **I/O request → Waiting state**, not Ready.
- **Offset < limit** in segmentation-style bounds checks; offset equal to limit is out of bounds.
- In **many-to-one**, the kernel sees only one schedulable entity, so blocking any user thread blocks the whole process.
- Threads share code/data/heap/open files; they do **not** share PC, registers, or stack.
- A process switch is more expensive than a thread switch because the address-space context usually changes.
