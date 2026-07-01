"""Tests for I/O and bus simulation."""

import unittest

from main import (
    BusCommand,
    BusTransaction,
    CPU,
    DMAController,
    IODevice,
    SimpleMemory,
    simulate_dma,
    simulate_interrupts,
    simulate_polling,
)


class TestSimpleMemory(unittest.TestCase):
    def test_read_write(self) -> None:
        mem = SimpleMemory(256)
        mem.write(10, 0xAB)
        self.assertEqual(mem.read(10), 0xAB)

    def test_block_transfer(self) -> None:
        mem = SimpleMemory(256)
        mem.write_block(20, b"hello")
        self.assertEqual(mem.read_block(20, 5), b"hello")

    def test_out_of_range_write(self) -> None:
        mem = SimpleMemory(4)
        with self.assertRaises(ValueError):
            mem.write(10, 0)

    def test_value_out_of_range(self) -> None:
        mem = SimpleMemory(4)
        with self.assertRaises(ValueError):
            mem.write(0, 256)


class TestIODevice(unittest.TestCase):
    def test_ready_then_busy_then_data(self) -> None:
        device = IODevice("uart", b"X", latency=2)
        self.assertEqual(device.status, IODevice.STATUS_READY)
        device.start_next()
        self.assertEqual(device.status, IODevice.STATUS_BUSY)
        device.tick()
        self.assertEqual(device.status, IODevice.STATUS_BUSY)
        device.tick()
        self.assertEqual(device.status, IODevice.STATUS_READY)
        self.assertTrue(device.interrupt_line)
        self.assertEqual(device.read_data(), ord("X"))

    def test_read_without_data_raises(self) -> None:
        device = IODevice("uart", b"", latency=1)
        with self.assertRaises(RuntimeError):
            device.read_data()

    def test_start_when_busy_raises(self) -> None:
        device = IODevice("uart", b"XY", latency=2)
        device.start_next()
        with self.assertRaises(RuntimeError):
            device.start_next()

    def test_acknowledge_interrupt(self) -> None:
        device = IODevice("uart", b"A", latency=1)
        device.start_next()
        device.tick()
        self.assertTrue(device.interrupt_line)
        device.acknowledge_interrupt()
        self.assertFalse(device.interrupt_line)


class TestPolling(unittest.TestCase):
    def test_transfers_complete_payload(self) -> None:
        payload = b"Hello"
        mem = SimpleMemory(256)
        device = IODevice("disk", payload, latency=3)
        metrics = simulate_polling(device, mem, 0x10)
        self.assertEqual(metrics.bytes_transferred, len(payload))
        self.assertEqual(mem.read_block(0x10, len(payload)), payload)
        self.assertGreater(metrics.cycles, 0)


class TestInterrupts(unittest.TestCase):
    def test_transfers_complete_payload(self) -> None:
        payload = b"World"
        mem = SimpleMemory(256)
        device = IODevice("disk", payload, latency=2)
        metrics = simulate_interrupts(device, mem, 0x20)
        self.assertEqual(metrics.bytes_transferred, len(payload))
        self.assertEqual(mem.read_block(0x20, len(payload)), payload)
        self.assertGreater(metrics.cycles, 0)


class TestDMA(unittest.TestCase):
    def test_transfers_complete_payload(self) -> None:
        payload = b"DMA!!"
        mem = SimpleMemory(256)
        device = IODevice("disk", payload, latency=2)
        metrics = simulate_dma(device, mem, 0x30)
        self.assertEqual(metrics.bytes_transferred, len(payload))
        self.assertEqual(mem.read_block(0x30, len(payload)), payload)
        self.assertEqual(metrics.cpu_cycles_during_transfer, 1)

    def test_dma_zero_count(self) -> None:
        mem = SimpleMemory(256)
        dma = DMAController(mem)
        device = IODevice("disk", b"ignored", latency=1)
        dma.configure(device, 0x40, 0)
        self.assertFalse(dma.interrupt_line)
        self.assertFalse(dma._active)

    def test_dma_negative_count_raises(self) -> None:
        mem = SimpleMemory(256)
        dma = DMAController(mem)
        device = IODevice("disk", b"x", latency=1)
        with self.assertRaises(ValueError):
            dma.configure(device, 0, -1)


class TestCPU(unittest.TestCase):
    def test_cpu_without_dma_raises(self) -> None:
        cpu = CPU(SimpleMemory(16))
        device = IODevice("disk", b"x", latency=1)
        with self.assertRaises(RuntimeError):
            cpu.start_dma(device, 0, 1)


class TestBusTransaction(unittest.TestCase):
    def test_transaction_repr_values(self) -> None:
        tx = BusTransaction(BusCommand.READ, 0x100, data=0xAB, master="CPU")
        self.assertEqual(tx.command, BusCommand.READ)
        self.assertEqual(tx.address, 0x100)
        self.assertEqual(tx.data, 0xAB)
        self.assertEqual(tx.master, "CPU")


if __name__ == "__main__":
    unittest.main()
