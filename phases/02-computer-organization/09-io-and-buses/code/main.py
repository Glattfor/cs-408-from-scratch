"""
I/O and Buses — polling, interrupts, DMA, and bus transactions.

Lesson docs: phases/02-computer-organization/09-io-and-buses/docs/en.md
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Callable


class BusCommand(Enum):
    """Control-line encodings for our simplified system bus."""

    READ = auto()
    WRITE = auto()
    IO_READ = auto()
    IO_WRITE = auto()
    INTERRUPT_ACK = auto()
    DMA_REQUEST = auto()
    DMA_ACK = auto()


@dataclass
class BusTransaction:
    """One address/data/control transaction on the shared bus."""

    command: BusCommand
    address: int
    data: int | None = None
    master: str = "CPU"


class SimpleMemory:
    """Byte-addressable memory used to hold DMA destinations and CPU data."""

    def __init__(self, size: int) -> None:
        self._data = bytearray(size)

    def read(self, address: int) -> int:
        if not 0 <= address < len(self._data):
            raise ValueError("memory address out of range")
        return self._data[address]

    def write(self, address: int, value: int) -> None:
        if not 0 <= address < len(self._data):
            raise ValueError("memory address out of range")
        if not 0 <= value <= 0xFF:
            raise ValueError("byte value out of range")
        self._data[address] = value

    def write_block(self, start: int, values: bytes) -> None:
        if not 0 <= start and start + len(values) <= len(self._data):
            raise ValueError("block write out of range")
        self._data[start : start + len(values)] = values

    def read_block(self, start: int, length: int) -> bytes:
        if not 0 <= start and start + length <= len(self._data):
            raise ValueError("block read out of range")
        return bytes(self._data[start : start + length])


class IODevice:
    """A generic I/O device with a status register and a bounded data buffer."""

    STATUS_READY = 0x01
    STATUS_BUSY = 0x02
    STATUS_ERROR = 0x80

    def __init__(self, name: str, chunk: bytes, latency: int) -> None:
        self.name = name
        self._chunk = chunk
        self._latency = latency
        self._status = self.STATUS_READY
        self._progress = 0
        self._data_register: int | None = None
        self._interrupt_line = False
        self._transferred = 0

    @property
    def status(self) -> int:
        return self._status

    @property
    def data_register(self) -> int | None:
        return self._data_register

    @property
    def interrupt_line(self) -> bool:
        return self._interrupt_line

    @property
    def transferred(self) -> int:
        return self._transferred

    def tick(self) -> None:
        """Advance the device by one bus/CPU cycle."""
        if self._status == self.STATUS_BUSY:
            self._progress += 1
            if self._progress >= self._latency:
                self._progress = 0
                self._status = self.STATUS_READY
                if self._transferred < len(self._chunk):
                    self._data_register = self._chunk[self._transferred]
                    self._transferred += 1
                else:
                    self._data_register = None
                self._interrupt_line = True

    def start_next(self) -> None:
        """Begin producing the next byte."""
        if self._status != self.STATUS_READY:
            raise RuntimeError("device is not ready")
        if self._transferred >= len(self._chunk):
            raise RuntimeError("no more data")
        self._status = self.STATUS_BUSY
        self._interrupt_line = False

    def acknowledge_interrupt(self) -> None:
        self._interrupt_line = False

    def read_status(self) -> int:
        return self._status

    def read_data(self) -> int:
        if self._data_register is None:
            raise RuntimeError("no data available")
        value = self._data_register
        self._data_register = None
        return value


class DMAController:
    """Direct Memory Access controller that transfers data without CPU involvement."""

    def __init__(self, memory: SimpleMemory) -> None:
        self._memory = memory
        self._source_device: IODevice | None = None
        self._dest_address = 0
        self._remaining = 0
        self._active = False
        self._interrupt_line = False

    @property
    def interrupt_line(self) -> bool:
        return self._interrupt_line

    def configure(self, device: IODevice, dest_address: int, count: int) -> None:
        if count < 0:
            raise ValueError("DMA count cannot be negative")
        self._source_device = device
        self._dest_address = dest_address
        self._remaining = count
        self._active = count > 0
        self._interrupt_line = False

    def tick(self) -> None:
        """One DMA transfer cycle: pull one byte from the device to memory."""
        if not self._active or self._source_device is None:
            return
        device = self._source_device
        if device.status == IODevice.STATUS_READY and device.data_register is not None:
            byte = device.read_data()
            self._memory.write(self._dest_address, byte)
            self._dest_address += 1
            self._remaining -= 1
            if self._remaining > 0:
                device.start_next()
            else:
                self._active = False
                self._interrupt_line = True
        else:
            device.tick()

    def acknowledge_interrupt(self) -> None:
        self._interrupt_line = False


class CPU:
    """A simplified CPU that can perform polling, interrupt handling, and DMA setup."""

    def __init__(self, memory: SimpleMemory) -> None:
        self._memory = memory
        self.cycles = 0
        self._interrupt_handler: Callable[[], None] | None = None
        self._dma: DMAController | None = None

    def attach_dma(self, dma: DMAController) -> None:
        self._dma = dma

    def _tick(self) -> None:
        self.cycles += 1

    def poll_and_read(self, device: IODevice) -> int | None:
        """Programmed I/O: busy-wait until the device is ready, then read one byte."""
        while device.status != IODevice.STATUS_READY:
            self._tick()
            device.tick()
        self._tick()
        return device.read_data()

    def set_interrupt_handler(self, handler: Callable[[], None]) -> None:
        self._interrupt_handler = handler

    def check_interrupts(self, device: IODevice) -> None:
        if device.interrupt_line and self._interrupt_handler is not None:
            self._tick()
            device.acknowledge_interrupt()
            self._interrupt_handler()

    def handle_interrupt_read(self, device: IODevice, dest_address: int) -> None:
        """ISR body: read one byte from the device and store it in memory."""
        self._tick()
        byte = device.read_data()
        self._memory.write(dest_address, byte)

    def start_dma(self, device: IODevice, dest_address: int, count: int) -> None:
        """Program the DMA controller and kick off the first device byte."""
        if self._dma is None:
            raise RuntimeError("no DMA controller attached")
        self._tick()
        self._dma.configure(device, dest_address, count)
        if count > 0:
            device.start_next()


class Metrics:
    """Collects simulation results for comparison."""

    def __init__(self) -> None:
        self.cycles = 0
        self.cpu_cycles_during_transfer = 0
        self.bytes_transferred = 0
        self.transactions: list[BusTransaction] = []


def simulate_polling(device: IODevice, memory: SimpleMemory, dest: int) -> Metrics:
    """Transfer all pending bytes using programmed I/O polling."""
    cpu = CPU(memory)
    device.start_next()
    metrics = Metrics()
    while device.transferred < len(device._chunk):
        byte = cpu.poll_and_read(device)
        if byte is None:
            break
        memory.write(dest + device.transferred - 1, byte)
        if device.transferred < len(device._chunk):
            device.start_next()
    metrics.cycles = cpu.cycles
    metrics.bytes_transferred = device.transferred
    metrics.cpu_cycles_during_transfer = cpu.cycles
    return metrics


def simulate_interrupts(device: IODevice, memory: SimpleMemory, dest: int) -> Metrics:
    """Transfer all pending bytes using interrupt-driven I/O."""
    cpu = CPU(memory)
    next_dest = dest

    def isr() -> None:
        nonlocal next_dest
        cpu.handle_interrupt_read(device, next_dest)
        next_dest += 1
        if device.transferred < len(device._chunk):
            device.start_next()

    cpu.set_interrupt_handler(isr)
    device.start_next()

    # CPU does useful foreground work (simulated as ticking) while waiting.
    while device.transferred < len(device._chunk) or device.status == IODevice.STATUS_BUSY:
        cpu._tick()
        device.tick()
        cpu.check_interrupts(device)

    metrics = Metrics()
    metrics.cycles = cpu.cycles
    metrics.bytes_transferred = device.transferred
    metrics.cpu_cycles_during_transfer = cpu.cycles
    return metrics


def simulate_dma(device: IODevice, memory: SimpleMemory, dest: int) -> Metrics:
    """Transfer all pending bytes using DMA."""
    dma = DMAController(memory)
    cpu = CPU(memory)
    cpu.attach_dma(dma)
    cpu_cycles_before = 0

    cpu.start_dma(device, dest, len(device._chunk))
    while dma.interrupt_line is False:
        # CPU is free to do other work; we just count cycles for fairness.
        cpu._tick()
        cpu_cycles_before += 1
        dma.tick()
    dma.acknowledge_interrupt()

    metrics = Metrics()
    metrics.cycles = cpu_cycles_before
    metrics.bytes_transferred = device.transferred
    metrics.cpu_cycles_during_transfer = 1  # only setup overhead
    return metrics


def _demo() -> None:
    payload = b"408!"
    dest = 0x100

    print("=== I/O and Buses demo ===\n")

    print("Device latency per byte:", 4, "cycles")
    print("Payload:", payload, "\n")

    for label, simulator in [
        ("Programmed I/O (polling)", simulate_polling),
        ("Interrupt-driven I/O", simulate_interrupts),
        ("DMA", simulate_dma),
    ]:
        device = IODevice(name="disk", chunk=payload, latency=4)
        memory = SimpleMemory(0x200)
        metrics = simulator(device, memory, dest)
        received = memory.read_block(dest, len(payload))
        print(f"{label}")
        print(f"  CPU cycles spent: {metrics.cpu_cycles_during_transfer}")
        print(f"  Total elapsed cycles: {metrics.cycles}")
        print(f"  Bytes transferred: {metrics.bytes_transferred}")
        print(f"  Memory content: {received}")
        print(f"  Correct: {received == payload}\n")

    print("=== Bus transaction walkthrough ===")
    print("A memory read transaction on a synchronous bus:")
    steps = [
        BusTransaction(BusCommand.READ, 0x100, master="CPU"),
        BusTransaction(BusCommand.READ, 0x100, data=0x34, master="Memory"),
    ]
    for tx in steps:
        data_str = f", data={tx.data:#x}" if tx.data is not None else ""
        print(f"  {tx.master}: {tx.command.name} address={tx.address:#x}{data_str}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
