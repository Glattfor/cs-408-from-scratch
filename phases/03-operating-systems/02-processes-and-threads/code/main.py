"""Processes and Threads — simulate PCBs, TCBs, context switches, and multithreading models.

Lesson docs: phases/03-operating-systems/02-processes-and-threads/docs/en.md
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Optional


class ProcessState(Enum):
    NEW = auto()
    READY = auto()
    RUNNING = auto()
    WAITING = auto()
    TERMINATED = auto()


class ThreadState(Enum):
    NEW = auto()
    READY = auto()
    RUNNING = auto()
    WAITING = auto()
    TERMINATED = auto()


@dataclass
class ThreadContext:
    """CPU state saved/restored on a thread context switch."""

    pc: int = 0
    stack_pointer: int = 0
    registers: dict[str, int] = field(default_factory=dict)


@dataclass
class ThreadControlBlock:
    """Per-thread bookkeeping."""

    tid: int
    owner_pid: int
    state: ThreadState = ThreadState.NEW
    context: ThreadContext = field(default_factory=ThreadContext)


@dataclass
class ProcessControlBlock:
    """Per-process bookkeeping — the canonical PCB."""

    pid: int
    name: str
    parent_pid: Optional[int] = None
    state: ProcessState = ProcessState.NEW
    program_counter: int = 0
    registers: dict[str, int] = field(default_factory=dict)
    memory_base: int = 0
    memory_limit: int = 0
    open_files: list[str] = field(default_factory=list)
    cpu_time: int = 0
    context_switches: int = 0


class Process:
    """A process owns resources (PCB) and contains one or more threads."""

    def __init__(
        self,
        pid: int,
        name: str,
        program: tuple[str, ...] = (),
        parent_pid: Optional[int] = None,
        memory_base: int = 0,
        memory_limit: int = 1024,
        open_files: Optional[list[str]] = None,
    ) -> None:
        self.pcb = ProcessControlBlock(
            pid=pid,
            name=name,
            parent_pid=parent_pid,
            program_counter=0,
            memory_base=memory_base,
            memory_limit=memory_limit,
            open_files=list(open_files) if open_files is not None else [],
        )
        self.program = program
        self._threads: list[ThreadControlBlock] = []
        self._next_tid = 1
        # Every process begins with at least one thread.
        self.create_thread()

    @property
    def pid(self) -> int:
        return self.pcb.pid

    @property
    def state(self) -> ProcessState:
        return self.pcb.state

    @state.setter
    def state(self, value: ProcessState) -> None:
        self.pcb.state = value

    def create_thread(self) -> ThreadControlBlock:
        """Add a new thread to this process."""
        tcb = ThreadControlBlock(tid=self._next_tid, owner_pid=self.pid)
        self._next_tid += 1
        self._threads.append(tcb)
        return tcb

    def threads(self) -> list[ThreadControlBlock]:
        """Return all threads belonging to this process."""
        return list(self._threads)

    def running_thread(self) -> Optional[ThreadControlBlock]:
        """Return the currently RUNNING thread, if any."""
        for t in self._threads:
            if t.state == ThreadState.RUNNING:
                return t
        return None

    def clone_pcb(self, new_pid: int) -> Process:
        """Create a child process with a copied PCB but a fresh thread table."""
        child = Process(
            pid=new_pid,
            name=f"{self.pcb.name}-child",
            program=self.program,
            parent_pid=self.pid,
            memory_base=self.pcb.memory_base,
            memory_limit=self.pcb.memory_limit,
            open_files=list(self.pcb.open_files),
        )
        child.pcb.registers = dict(self.pcb.registers)
        return child


class Scheduler:
    """Round-robin scheduler that switches between processes and threads."""

    def __init__(self) -> None:
        self.ready_queue: list[Process] = []
        self.current_process: Optional[Process] = None
        self.current_thread: Optional[ThreadControlBlock] = None
        self.context_switch_count = 0
        self.clock = 0

    def admit(self, process: Process) -> None:
        """Move a process from NEW to READY and enqueue it."""
        process.state = ProcessState.READY
        for t in process.threads():
            if t.state == ThreadState.NEW:
                t.state = ThreadState.READY
        self.ready_queue.append(process)

    def dispatch(self) -> Optional[Process]:
        """Run the next ready process, performing a context switch if needed."""
        if not self.ready_queue:
            return None
        next_process = self.ready_queue.pop(0)
        self._context_switch(next_process)
        return next_process

    def block_current(self) -> None:
        """Block the current process/thread (e.g., waiting for I/O)."""
        if self.current_process is None:
            raise RuntimeError("no current process to block")
        pcb = self.current_process.pcb
        if self.current_thread is not None:
            self.current_thread.context.pc = pcb.program_counter
            self.current_thread.context.registers = dict(pcb.registers)
            self.current_thread.state = ThreadState.WAITING
        self.current_process.state = ProcessState.WAITING
        self.current_process = None
        self.current_thread = None

    def unblock(self, process: Process) -> None:
        """Move a WAITING process back to READY."""
        if process.state != ProcessState.WAITING:
            raise ValueError(f"process {process.pid} is not waiting")
        process.state = ProcessState.READY
        for t in process.threads():
            if t.state == ThreadState.WAITING:
                t.state = ThreadState.READY
        self.ready_queue.append(process)

    def tick(self) -> Optional[str]:
        """Execute one time quantum on the current process/thread."""
        if self.current_process is None:
            return None
        pcb = self.current_process.pcb
        if pcb.program_counter >= len(self.current_process.program):
            pcb.state = ProcessState.TERMINATED
            if self.current_thread is not None:
                self.current_thread.state = ThreadState.TERMINATED
            self.current_process = None
            self.current_thread = None
            return "terminated"

        instruction = self.current_process.program[pcb.program_counter]
        pcb.program_counter += 1
        pcb.cpu_time += 1
        self.clock += 1

        if instruction == "COMPUTE":
            return "compute"
        if instruction == "IO":
            self.block_current()
            return "io-block"
        if instruction == "YIELD":
            # Voluntarily give up CPU; save context before clearing current.
            if self.current_process.state == ProcessState.RUNNING:
                if self.current_thread is not None:
                    self.current_thread.context.pc = pcb.program_counter
                    self.current_thread.context.registers = dict(pcb.registers)
                    self.current_thread.state = ThreadState.READY
                self.current_process.state = ProcessState.READY
                self.ready_queue.append(self.current_process)
                self.current_process = None
                self.current_thread = None
            return "yield"
        if instruction == "EXIT":
            pcb.state = ProcessState.TERMINATED
            if self.current_thread is not None:
                self.current_thread.state = ThreadState.TERMINATED
            self.current_process = None
            self.current_thread = None
            return "exit"

        raise ValueError(f"unknown instruction: {instruction!r}")

    def run_round_robin(self) -> None:
        """Run all ready processes until every one terminates."""
        while self.ready_queue or self.current_process is not None:
            if self.current_process is None:
                self.dispatch()
            if self.current_process is None:
                break
            self.tick()
            # Preempt after each quantum to give every ready process a turn.
            if (
                self.current_process is not None
                and self.current_process.state == ProcessState.RUNNING
                and self.ready_queue
            ):
                self.dispatch()

    def _context_switch(self, new_process: Process) -> None:
        """Save outgoing state and load incoming state."""
        # Save outgoing process/thread state.
        if self.current_process is not None:
            old_pcb = self.current_process.pcb
            old_pcb.program_counter = old_pcb.program_counter
            if self.current_thread is not None:
                self.current_thread.context.pc = old_pcb.program_counter
                self.current_thread.context.registers = dict(old_pcb.registers)
            if old_pcb.state == ProcessState.RUNNING:
                old_pcb.state = ProcessState.READY
            if self.current_thread is not None and self.current_thread.state == ThreadState.RUNNING:
                self.current_thread.state = ThreadState.READY
            self.ready_queue.append(self.current_process)

        # Load incoming process/thread state.
        self.current_process = new_process
        new_pcb = new_process.pcb
        new_pcb.state = ProcessState.RUNNING
        new_pcb.context_switches += 1
        self.current_thread = self._pick_thread(new_process)
        self.current_thread.state = ThreadState.RUNNING
        new_pcb.program_counter = self.current_thread.context.pc
        new_pcb.registers = dict(self.current_thread.context.registers)
        self.context_switch_count += 1

    def _pick_thread(self, process: Process) -> ThreadControlBlock:
        """Select the first READY/RUNNING thread, falling back to thread 0."""
        for t in process.threads():
            if t.state in (ThreadState.READY, ThreadState.RUNNING):
                return t
        return process.threads()[0]


class ThreadingModelSimulator:
    """Illustrate how user threads map to kernel threads in each model."""

    MODELS = {"many-to-one", "one-to-one", "many-to-many"}

    def __init__(self, model: str, num_user_threads: int) -> None:
        if model not in self.MODELS:
            raise ValueError(f"unknown threading model {model!r}")
        self.model = model
        self.user_threads = [f"U{i}" for i in range(num_user_threads)]
        self.kernel_threads: list[str] = []
        self._map_threads()

    def _map_threads(self) -> None:
        if self.model == "many-to-one":
            self.kernel_threads = ["K0"]
        elif self.model == "one-to-one":
            self.kernel_threads = [f"K{i}" for i in range(len(self.user_threads))]
        elif self.model == "many-to-many":
            # Use roughly half as many kernel threads as user threads, at least one.
            k = max(1, len(self.user_threads) // 2)
            self.kernel_threads = [f"K{i}" for i in range(k)]

    def blocking_impact(self, blocked_user_thread: str) -> list[str]:
        """Return the user threads that would also stall when one blocks."""
        if self.model == "many-to-one":
            # Only one kernel thread backs the process; any blocking call stalls all user threads.
            return [t for t in self.user_threads if t != blocked_user_thread]
        if self.model == "one-to-one":
            # Each user thread has its own kernel thread.
            return []
        # Many-to-many: only user threads multiplexed onto the same kernel thread stall.
        index = self.user_threads.index(blocked_user_thread)
        kernel_index = index % len(self.kernel_threads)
        return [
            t
            for i, t in enumerate(self.user_threads)
            if i != index and i % len(self.kernel_threads) == kernel_index
        ]

    def summary(self) -> dict[str, Any]:
        return {
            "model": self.model,
            "user_threads": len(self.user_threads),
            "kernel_threads": len(self.kernel_threads),
            "mapping": self._mapping_lines(),
        }

    def _mapping_lines(self) -> list[str]:
        lines: list[str] = []
        for i, ut in enumerate(self.user_threads):
            if self.model == "many-to-one":
                kt = self.kernel_threads[0]
            elif self.model == "one-to-one":
                kt = self.kernel_threads[i]
            else:
                kt = self.kernel_threads[i % len(self.kernel_threads)]
            lines.append(f"{ut} -> {kt}")
        return lines


def _demo_process_lifecycle() -> None:
    print("=== Process lifecycle demo ===")
    sched = Scheduler()
    p = Process(pid=1, name="editor", program=("COMPUTE", "IO", "COMPUTE", "EXIT"))
    sched.admit(p)
    print(f"After admit: {p.pcb.name} is {p.state.name}")
    sched.dispatch()
    print(f"After dispatch: {p.pcb.name} is {p.state.name}, PC={p.pcb.program_counter}")
    sched.tick()  # COMPUTE
    print(f"After compute: PC={p.pcb.program_counter}, CPU time={p.pcb.cpu_time}")
    sched.tick()  # IO -> block
    print(f"After I/O: {p.pcb.name} is {p.state.name}")
    sched.unblock(p)
    print(f"After unblock: {p.pcb.name} is {p.state.name}")


def _demo_context_switch() -> None:
    print("\n=== Context switch demo ===")
    sched = Scheduler()
    p1 = Process(pid=10, name="A", program=("COMPUTE", "YIELD", "COMPUTE", "EXIT"))
    p2 = Process(pid=11, name="B", program=("COMPUTE", "COMPUTE", "EXIT"))
    sched.admit(p1)
    sched.admit(p2)
    sched.run_round_robin()
    print(f"Process A CPU time: {p1.pcb.cpu_time}, context switches: {p1.pcb.context_switches}")
    print(f"Process B CPU time: {p2.pcb.cpu_time}, context switches: {p2.pcb.context_switches}")
    print(f"Total scheduler context switches: {sched.context_switch_count}")


def _demo_threads() -> None:
    print("\n=== Threads share process resources demo ===")
    p = Process(pid=20, name="browser", open_files=["/tmp/cookies", "/tmp/cache"])
    t1 = p.threads()[0]
    t2 = p.create_thread()
    print(f"Process {p.pid} has {len(p.threads())} threads: T{t1.tid}, T{t2.tid}")
    print(f"Both share open files: {p.pcb.open_files}")
    print(f"Both share memory limit: {p.pcb.memory_limit}")
    print(f"But each has its own PC: T{t1.tid} PC={t1.context.pc}, T{t2.tid} PC={t2.context.pc}")


def _demo_threading_models() -> None:
    print("\n=== Multithreading models demo ===")
    for model in ("many-to-one", "one-to-one", "many-to-many"):
        sim = ThreadingModelSimulator(model, num_user_threads=4)
        info = sim.summary()
        print(f"\n{info['model']}: {info['user_threads']} user threads, {info['kernel_threads']} kernel threads")
        for line in info["mapping"]:
            print(f"  {line}")
        stalled = sim.blocking_impact("U1")
        print(f"  If U1 blocks, these user threads also stall: {stalled if stalled else 'none'}")


def main() -> None:
    _demo_process_lifecycle()
    _demo_context_switch()
    _demo_threads()
    _demo_threading_models()


if __name__ == "__main__":
    main()
