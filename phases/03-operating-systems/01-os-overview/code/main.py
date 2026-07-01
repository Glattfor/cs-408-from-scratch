"""OS Overview — simulate kernel/user mode, system calls, interrupts, and memory protection.

Lesson docs: phases/03-operating-systems/01-os-overview/docs/en.md
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, List, Optional, Tuple


class Mode(Enum):
    USER = auto()
    KERNEL = auto()


class ProcessState(Enum):
    NEW = auto()
    READY = auto()
    RUNNING = auto()
    WAITING = auto()
    TERMINATED = auto()


class ProtectionFault(Exception):
    """Raised when user-mode code attempts to access protected kernel memory."""


class InvalidSyscall(Exception):
    """Raised when a program invokes an unimplemented system call."""


@dataclass
class Process:
    pid: int
    name: str
    program: List[Tuple[str, ...]]
    state: ProcessState = ProcessState.NEW
    pc: int = 0
    exit_code: Optional[int] = None

    def has_next(self) -> bool:
        return self.pc < len(self.program)


class Kernel:
    """A minimal kernel simulator that demonstrates dual-mode operation."""

    KERNEL_MEMORY_BASE = 0xF0000000

    def __init__(self) -> None:
        self.mode = Mode.KERNEL
        self.current: Optional[Process] = None
        self.next_pid = 1
        self.syscall_count = 0
        self.interrupt_count = 0
        self.mode_switches = 0
        self.output: List[str] = []
        self._handlers: dict[str, Any] = {
            "print": self._handle_print,
            "exit": self._handle_exit,
            "getpid": self._handle_getpid,
        }

    def load_process(self, name: str, program: List[Tuple[str, ...]]) -> Process:
        """Create a process and dispatch it (kernel -> user mode)."""
        process = Process(
            pid=self.next_pid,
            name=name,
            program=program,
            state=ProcessState.READY,
        )
        self.next_pid += 1
        self.dispatch(process)
        return process

    def dispatch(self, process: Optional[Process]) -> None:
        """Switch the CPU to a different process and enter user mode."""
        if self.current is process:
            return
        if self.current is not None and self.current.state == ProcessState.RUNNING:
            self.current.state = ProcessState.READY
        self.current = process
        if process is not None:
            process.state = ProcessState.RUNNING
        self._enter(Mode.USER)

    def step(self) -> str:
        """Execute one instruction of the current process."""
        if self.current is None:
            raise RuntimeError("no process is loaded")
        if self.current.state != ProcessState.RUNNING:
            raise RuntimeError(
                f"process {self.current.name} is not running ({self.current.state.name})"
            )
        if not self.current.has_next():
            self.current.state = ProcessState.TERMINATED
            return "terminated"

        instruction = self.current.program[self.current.pc]
        self.current.pc += 1
        opcode = instruction[0]

        if opcode == "SYSCALL":
            name = instruction[1]
            args = instruction[2:]
            return self._syscall(name, args)
        if opcode == "COMPUTE":
            address = instruction[1] if len(instruction) > 1 else None
            if address is not None:
                self._check_memory_access(address)
            return "compute"
        if opcode == "TRAP":
            # Simulates a synchronous software fault (e.g. divide-by-zero).
            self._enter(Mode.KERNEL)
            self.interrupt_count += 1
            self._enter(Mode.USER)
            return "trap"

        raise ValueError(f"unknown opcode: {opcode}")

    def timer_interrupt(self) -> str:
        """Simulate an asynchronous timer interrupt."""
        if self.current is None:
            raise RuntimeError("no process is loaded")
        self._enter(Mode.KERNEL)
        self.interrupt_count += 1
        self._enter(Mode.USER)
        return "timer"

    def _syscall(self, name: str, args: Tuple[Any, ...]) -> str:
        self._enter(Mode.KERNEL)
        self.syscall_count += 1
        if name not in self._handlers:
            raise InvalidSyscall(f"unknown syscall: {name}")
        result = self._handlers[name](*args)
        self._enter(Mode.USER)
        return f"syscall:{name}={result}"

    def _enter(self, mode: Mode) -> None:
        if self.mode != mode:
            self.mode = mode
            self.mode_switches += 1

    def _check_memory_access(self, address: int) -> None:
        if self.mode == Mode.USER and address >= self.KERNEL_MEMORY_BASE:
            raise ProtectionFault(
                f"user process accessed kernel address 0x{address:08x}"
            )

    def _handle_print(self, message: str) -> int:
        self.output.append(message)
        return 0

    def _handle_exit(self, code: int) -> int:
        if self.current is None:
            raise RuntimeError("no current process")
        self.current.exit_code = code
        self.current.state = ProcessState.TERMINATED
        return code

    def _handle_getpid(self) -> int:
        if self.current is None:
            raise RuntimeError("no current process")
        return self.current.pid


class SimpleOS:
    """A tiny operating-system simulator built from scratch."""

    def __init__(self) -> None:
        self.kernel = Kernel()
        self.trace: List[str] = []

    def load(self, name: str, program: List[Tuple[str, ...]]) -> Process:
        return self.kernel.load_process(name, program)

    def run(self) -> Optional[int]:
        """Run the current process until it terminates or has no more instructions."""
        while (
            self.kernel.current is not None
            and self.kernel.current.state == ProcessState.RUNNING
        ):
            event = self.kernel.step()
            self.trace.append(event)
            if event.startswith("syscall:exit"):
                break
        return (
            self.kernel.current.exit_code
            if self.kernel.current is not None
            else None
        )


def _demo() -> None:
    print("=== OS Overview simulator ===\n")
    os = SimpleOS()
    program: List[Tuple[str, ...]] = [
        ("COMPUTE",),
        ("SYSCALL", "print", "Hello from user mode"),
        ("COMPUTE", 0x1000),
        ("SYSCALL", "getpid"),
        ("SYSCALL", "exit", 0),
    ]
    process = os.load("init", program)
    exit_code = os.run()

    print(f"Process {process.pid} ({process.name}) trace:")
    for event in os.trace:
        print(f"  {event}")
    print(f"\nKernel output: {os.kernel.output}")
    print(f"Exit code: {exit_code}")
    print(f"Mode switches: {os.kernel.mode_switches}")
    print(f"System calls handled: {os.kernel.syscall_count}")
    print(f"Interrupts handled: {os.kernel.interrupt_count}")
    print(f"Final CPU mode: {os.kernel.mode.name}")

    print("\n--- Timer interrupt demo ---")
    os2 = SimpleOS()
    os2.load("idle", [("COMPUTE",), ("COMPUTE",)])
    before = os2.kernel.interrupt_count
    os2.kernel.timer_interrupt()
    print(
        f"Timer interrupt raised. Interrupt count: {os2.kernel.interrupt_count} "
        f"(was {before}), mode: {os2.kernel.mode.name}"
    )


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
