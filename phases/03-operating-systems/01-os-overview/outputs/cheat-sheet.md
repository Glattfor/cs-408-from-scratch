# OS Overview Cheat Sheet

## Event taxonomy

| Event | Source | Timing | Example |
|-------|--------|--------|---------|
| **Interrupt** | External hardware | Asynchronous | Timer tick, disk completion |
| **Trap** | User program (intentional) | Synchronous | `SYSCALL` instruction |
| **Exception / fault** | CPU (error) | Synchronous | Divide by zero, illegal memory access |

## System-call flow

1. User program loads arguments and executes trap instruction.
2. CPU saves user context (PC, registers) and switches to **kernel mode**.
3. Kernel indexes the system-call table and runs the handler.
4. Handler result is placed for the user program.
5. CPU restores context and returns to **user mode**.

Each system call costs **two mode switches** (in and out).

## Dual-mode memory guard

```text
user-accessible memory  : 0x00000000 .. KERNEL_MEMORY_BASE - 1
kernel-protected memory : KERNEL_MEMORY_BASE .. 0xFFFFFFFF
```

A user-mode access at or above the kernel base raises a protection fault (exception).

## OS structures

| Structure | Services live... | Pros | Cons |
|-----------|------------------|------|------|
| **Monolithic** | Inside the kernel | Fast, simple IPC | Large trusted base |
| **Microkernel** | Mostly in user space | Small trusted base, robust | More mode switches |
| **Layered / modular** | Kernel modules | Maintainable | Boundary complexity |
| **Hybrid** | Mixed | Balanced | Harder to reason about |

## Core OS services

- **Process management** — create, schedule, terminate, synchronize.
- **Memory management** — allocate, protect, virtualize.
- **File-system management** — naming, directories, persistence.
- **I/O system** — device drivers, buffering, caching.
- **Protection & security** — authentication, authorization, isolation.

## 408 exam traps

- A **mode switch** is not the same as a **context switch**. A context switch happens inside the kernel after a mode switch has already occurred.
- Not every kernel entry is a system call. Interrupts and exceptions also enter the kernel, but they are not requested by the program.
- A monolithic kernel is usually faster than a microkernel for the same service because it avoids extra inter-process communication and mode switches.
- An illegal memory access is an **exception**, not an interrupt, because it is synchronous with the running instruction.
- The system-call interface is the only legitimate doorway from user mode to kernel mode; direct jumps are blocked by the mode bit.
