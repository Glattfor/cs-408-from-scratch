# Operating System Overview

> The operating system is the trusted intermediary that turns raw hardware into a safe, usable, and efficient machine for user programs.

**Type:** Build
**Languages:** Python
**Prerequisites:** None
**Time:** ~45 minutes

## Learning Objectives

- Explain why an OS needs kernel mode and user mode and how mode switches protect the system.
- Trace the lifecycle of a system call from a user instruction through the trap to the kernel handler and back.
- Distinguish interrupts, traps, and exceptions by their source and synchrony.
- Identify the core OS services (process, memory, file, I/O, protection) and common kernel structures.
- Build a minimal simulator that demonstrates dual-mode operation, system calls, interrupts, and memory protection.

## The Problem

Imagine a single computer that must run a text editor, a compiler, and a web browser at the same time. Each program wants to use the CPU, the disk, the network, and the display. If programs ran directly on the hardware with no supervisor, one buggy program could overwrite another program's memory, monopolize the CPU forever, or issue destructive commands to the disk controller.

The OS solves this by:

1. **Virtualizing** resources so each program believes it owns the machine.
2. **Protecting** the kernel and other programs from misbehaving code.
3. **Mediating** access to hardware through controlled gateways.

The mechanisms that make this possible are dual-mode operation, system calls, and interrupts.

## Concept

### Kernel mode vs user mode

The CPU has a **mode bit** that divides execution into two levels:

- **Kernel mode** (privileged): can execute any instruction, access any memory, and manipulate hardware devices.
- **User mode** (restricted): can only execute a safe subset of instructions and touch memory the OS has granted to it.

A program in user mode that needs a privileged service must ask the kernel through a **system call**. Attempting a privileged operation in user mode triggers a protection fault.

```mermaid
flowchart TD
    A[User program] -->|executes SYSCALL| B[Trap to kernel mode]
    B --> C[System-call handler]
    C --> D[Return to user mode]
    D --> A
```

### System calls

A system call is a deliberate, synchronous trap from user mode to kernel mode. The typical sequence is:

1. The user program places arguments in registers or on the stack and executes a special trap instruction.
2. The CPU switches to kernel mode, saves the user context, and dispatches a handler through a system-call table.
3. The kernel performs the requested service.
4. The kernel restores the user context and returns to user mode.

Each crossing of the mode boundary is a **mode switch** and has real overhead: registers and the program counter must be saved.

### Interrupts, traps, and exceptions

Not every transfer to the kernel is a system call. The CPU can enter kernel mode for three broad reasons:

- **Interrupt** — asynchronous, caused by external hardware (timer tick, disk completion, keyboard press).
- **Trap** — synchronous and intentional, caused by a system-call instruction.
- **Exception / fault** — synchronous error caused by the running program (divide by zero, illegal memory access, page fault).

```mermaid
flowchart TD
    subgraph "Asynchronous"
        A1[Timer tick]
        A2[Disk I/O completion]
        A3[Network packet arrived]
    end
    subgraph "Synchronous"
        S1[System call]
        S2[Divide by zero]
        S3[Illegal memory access]
    end
    A1 --> K[Kernel handler]
    A2 --> K
    A3 --> K
    S1 --> K
    S2 --> K
    S3 --> K
```

### OS services and structures

The OS provides services grouped roughly as:

- **Process management** — creation, scheduling, termination, synchronization.
- **Memory management** — allocation, virtual memory, protection.
- **File-system management** — naming, directories, persistence.
- **I/O system** — device drivers, buffering, caching.
- **Protection and security** — authentication, authorization, isolation.

Common kernel structures include:

| Structure | Idea | Trade-off |
|-----------|------|-----------|
| Monolithic | Most services inside the kernel | Fast, but a bug in any service can crash the kernel |
| Microkernel | Only scheduling, IPC, and memory live in the kernel; services run as user processes | Small trusted base, but more mode switches |
| Layered / modular | Kernel organized as cooperating modules | Easier to maintain, but module boundaries add complexity |
| Hybrid | Mix of monolithic and microkernel ideas | Balances performance and modularity (e.g., Linux, Windows) |

## Build It

Open [`code/main.py`](../code/main.py). It builds a tiny OS simulator called `SimpleOS` from scratch using only the Python standard library.

Key components to study:

- `Mode` — an enum representing kernel vs user mode.
- `Process` — a process with a program counter, state, and list of instructions.
- `Kernel` — tracks the current process, mode, system-call count, interrupt count, and mode switches.
- `SimpleOS` — loads a process and runs it until it terminates or runs out of instructions.

The simulator supports three instruction types:

- `("COMPUTE",)` or `("COMPUTE", address)` — a normal user instruction. If an address above `KERNEL_MEMORY_BASE` is given in user mode, a `ProtectionFault` is raised.
- `("SYSCALL", name, ...args)` — triggers a trap to kernel mode, dispatches a handler, and returns to user mode.
- `("TRAP",)` — simulates a synchronous software fault such as divide-by-zero.

The kernel also exposes `timer_interrupt()` to demonstrate an asynchronous hardware interrupt.

## Use It

Run the demo:

```bash
cd phases/03-operating-systems/01-os-overview/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try extending the simulator to match 408-style questions:

- Add a `fork` system call that creates a new process with a unique PID.
- Add a `sleep` system call that moves the process to a `WAITING` state.
- Issue several `timer_interrupt()` calls and verify that each one causes two mode switches.

On a real Linux system you can watch system calls in action with `strace`:

```bash
strace -e trace=write,read,exit_group echo "hello"
```

That output shows the exact boundary crossings a real OS performs for you.

## Complexity Analysis

The simulator is meant to illustrate mechanisms, not production scheduling, but we can still count the major operations:

| Event | Mode switches | Kernel work |
|-------|---------------|-------------|
| One user instruction (`COMPUTE`) | 0 | O(1) address check |
| One system call | 2 (user → kernel → user) | O(1) table dispatch and handler |
| One hardware/timer interrupt | 2 (user → kernel → user) | O(1) handler invocation |
| Running a program of `n` user instructions and `s` syscalls | 2s + dispatch overhead | O(n + s) total |

The real cost of a system call or interrupt is dominated by saving and restoring the CPU context, which is why minimizing unnecessary kernel crossings is a classic OS performance goal.

## Exam Notes

- 408 often asks you to classify an event as **interrupt**, **trap**, or **exception**. Remember: interrupts are asynchronous and external; traps are synchronous and intentional (system calls); exceptions are synchronous errors.
- A **mode switch** is not free. The hardware must save the program counter and registers, switch the mode bit, and later restore the context. A system call always involves at least two mode switches (in and out).
- The only safe way for a user program to enter the kernel is through a controlled trap or exception vector. Jumping directly into kernel code from user mode is prevented by the mode bit.
- **Monolithic vs microkernel** questions usually focus on the trade-off between performance (fewer mode switches in monolithic) and reliability/security (smaller trusted base in microkernel).
- When a question describes "the OS saving the state of the running program and loading another," it is describing a **context switch**, not just a mode switch. Context switches happen inside the kernel after a mode switch has already occurred.
