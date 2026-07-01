"""Tests for the 5-stage pipeline simulator."""

import unittest

from main import (
    ADD,
    BEQ,
    HALT,
    LW,
    SUB,
    SW,
    Instruction,
    PipelineSimulator,
)


class TestPipelineSimulator(unittest.TestCase):
    def test_simple_alu_program(self) -> None:
        program = [
            ADD(2, 1, 0),  # R2 = R1 + R0
            ADD(3, 1, 2),  # R3 = R1 + R2
            HALT(),
        ]
        cpu = PipelineSimulator(program)
        cpu.load_register(1, 10)
        cpu.run()

        self.assertEqual(cpu.regs[1], 10)
        self.assertEqual(cpu.regs[2], 10)
        self.assertEqual(cpu.regs[3], 20)
        self.assertTrue(cpu.halted)

    def test_forwarding_eliminates_raw_stall(self) -> None:
        # ADD writes R1; SUB immediately reads R1. Forwarding supplies the value
        # without a stall, so the result is visible even though it has not yet
        # been written back to the register file.
        program = [
            ADD(1, 1, 0),  # R1 = R1 + R0 = 7
            SUB(2, 1, 0),  # R2 = R1 - R0 = 7 (uses forwarded result)
            HALT(),
        ]
        cpu = PipelineSimulator(program)
        cpu.load_register(1, 7)
        cpu.run()

        self.assertEqual(cpu.regs[2], 7)
        self.assertEqual(cpu.stalls, 0)

    def test_load_use_stall(self) -> None:
        # ADD immediately consumes the value loaded by LW.
        program = [
            LW(1, 0, 0),
            ADD(2, 1, 0),
            HALT(),
        ]
        memory = [42]
        cpu = PipelineSimulator(program, memory=memory)
        cpu.run()

        self.assertEqual(cpu.regs[1], 42)
        self.assertEqual(cpu.regs[2], 42)
        self.assertGreaterEqual(cpu.stalls, 1)

    def test_taken_branch_flush(self) -> None:
        program = [
            BEQ(1, 1, 2),  # taken: skip next two instructions
            ADD(2, 0, 0),  # flushed
            ADD(3, 0, 0),  # flushed
            SUB(4, 1, 0),  # branch target
            HALT(),
        ]
        cpu = PipelineSimulator(program)
        cpu.load_register(1, 5)
        cpu.run()

        self.assertEqual(cpu.regs[4], 5)
        self.assertEqual(cpu.regs[2], 0)
        self.assertEqual(cpu.regs[3], 0)
        self.assertGreaterEqual(cpu.flushes, 1)

    def test_not_taken_branch_no_flush(self) -> None:
        program = [
            BEQ(1, 0, 2),  # not taken: R1 != R0
            ADD(2, 1, 0),
            ADD(3, 1, 0),
            HALT(),
        ]
        cpu = PipelineSimulator(program)
        cpu.load_register(1, 5)
        cpu.run()

        self.assertEqual(cpu.regs[2], 5)
        self.assertEqual(cpu.regs[3], 5)
        self.assertEqual(cpu.flushes, 0)

    def test_store_and_load(self) -> None:
        program = [
            SW(1, 0, 0),
            LW(2, 0, 0),
            HALT(),
        ]
        cpu = PipelineSimulator(program, memory=[0])
        cpu.load_register(1, 99)
        cpu.run()

        self.assertEqual(cpu.memory[0], 99)
        self.assertEqual(cpu.regs[2], 99)

    def test_memory_out_of_bounds(self) -> None:
        program = [
            LW(1, 100, 0),
            HALT(),
        ]
        cpu = PipelineSimulator(program, memory=[0] * 4)
        with self.assertRaises(IndexError):
            cpu.run()

    def test_empty_program_only_halt(self) -> None:
        program = [HALT()]
        cpu = PipelineSimulator(program)
        cpu.run()

        self.assertTrue(cpu.halted)
        self.assertGreaterEqual(cpu.cycles, 5)
        self.assertEqual(cpu.completed, 1)

    def test_r0_is_always_zero(self) -> None:
        program = [
            ADD(0, 0, 0),
            ADD(1, 0, 0),
            HALT(),
        ]
        cpu = PipelineSimulator(program)
        cpu.load_register(0, 123)
        cpu.run()

        self.assertEqual(cpu.regs[0], 0)


if __name__ == "__main__":
    unittest.main()
