"""Tests for the single-cycle CPU datapath and control unit."""

import unittest

from main import (
    ALU,
    ControlUnit,
    SingleCycleCPU,
    make_add,
    make_addi,
    make_and,
    make_beq,
    make_bne,
    make_j,
    make_lw,
    make_or,
    make_slt,
    make_sub,
    make_sw,
)


class TestALU(unittest.TestCase):
    def test_add(self) -> None:
        alu = ALU()
        result, zero = alu.operate("add", 3, 5)
        self.assertEqual(result, 8)
        self.assertFalse(zero)

    def test_sub_and_zero_flag(self) -> None:
        alu = ALU()
        result, zero = alu.operate("sub", 7, 7)
        self.assertEqual(result, 0)
        self.assertTrue(zero)

    def test_logical_operations(self) -> None:
        alu = ALU()
        self.assertEqual(alu.operate("and", 0b1100, 0b1010)[0], 0b1000)
        self.assertEqual(alu.operate("or", 0b1100, 0b1010)[0], 0b1110)

    def test_set_less_than_signed(self) -> None:
        alu = ALU()
        self.assertEqual(alu.operate("slt", 2, 5)[0], 1)
        self.assertEqual(alu.operate("slt", 5, 2)[0], 0)
        # Negative value in two's complement: -1 as unsigned is 0xFFFFFFFF.
        self.assertEqual(alu.operate("slt", 0xFFFFFFFF, 0)[0], 1)


class TestControlUnit(unittest.TestCase):
    def setUp(self) -> None:
        self.ctrl = ControlUnit()

    def test_r_type_control(self) -> None:
        sig = self.ctrl.signals(0x00)
        self.assertEqual(sig["RegDst"], 1)
        self.assertEqual(sig["RegWrite"], 1)
        self.assertEqual(sig["ALUSrc"], 0)
        self.assertEqual(sig["MemRead"], 0)
        self.assertEqual(sig["MemWrite"], 0)
        self.assertEqual(sig["MemToReg"], 0)
        self.assertEqual(sig["ALUOp"], "funct")

    def test_lw_control(self) -> None:
        sig = self.ctrl.signals(0x23)
        self.assertEqual(sig["RegDst"], 0)
        self.assertEqual(sig["RegWrite"], 1)
        self.assertEqual(sig["ALUSrc"], 1)
        self.assertEqual(sig["MemRead"], 1)
        self.assertEqual(sig["MemToReg"], 1)
        self.assertEqual(sig["ALUOp"], "add")

    def test_sw_control(self) -> None:
        sig = self.ctrl.signals(0x2B)
        self.assertEqual(sig["RegWrite"], 0)
        self.assertEqual(sig["ALUSrc"], 1)
        self.assertEqual(sig["MemWrite"], 1)

    def test_beq_control(self) -> None:
        sig = self.ctrl.signals(0x04)
        self.assertEqual(sig["Branch"], 1)
        self.assertEqual(sig["ALUOp"], "sub")

    def test_jump_control(self) -> None:
        sig = self.ctrl.signals(0x02)
        self.assertEqual(sig["Jump"], 1)
        self.assertEqual(sig["RegWrite"], 0)


class TestSingleCycleCPU(unittest.TestCase):
    def test_register_zero_is_read_only(self) -> None:
        cpu = SingleCycleCPU()
        cpu.load_program([make_addi(0, 0, 42)])
        cpu.step()
        self.assertEqual(cpu.registers[0], 0)

    def test_r_type_add(self) -> None:
        cpu = SingleCycleCPU()
        cpu.load_program([
            make_addi(8, 0, 5),
            make_addi(9, 0, 7),
            make_add(10, 8, 9),
        ])
        cpu.run()
        self.assertEqual(cpu.registers[10], 12)

    def test_sub_and_or(self) -> None:
        cpu = SingleCycleCPU()
        cpu.load_program([
            make_addi(8, 0, 10),
            make_addi(9, 0, 3),
            make_sub(10, 8, 9),
            make_or(11, 8, 9),
        ])
        cpu.run()
        self.assertEqual(cpu.registers[10], 7)
        self.assertEqual(cpu.registers[11], 11)

    def test_set_less_than(self) -> None:
        cpu = SingleCycleCPU()
        cpu.load_program([
            make_addi(8, 0, 2),
            make_addi(9, 0, 5),
            make_slt(10, 8, 9),
            make_slt(11, 9, 8),
        ])
        cpu.run()
        self.assertEqual(cpu.registers[10], 1)
        self.assertEqual(cpu.registers[11], 0)

    def test_load_and_store(self) -> None:
        cpu = SingleCycleCPU()
        cpu.dmem[100] = 12345
        cpu.load_program([
            make_lw(8, 100, 0),
            make_addi(9, 8, 1),
            make_sw(9, 200, 0),
        ])
        cpu.run()
        self.assertEqual(cpu.registers[8], 12345)
        self.assertEqual(cpu.registers[9], 12346)
        self.assertEqual(cpu.dmem[200], 12346)

    def test_beq_taken(self) -> None:
        cpu = SingleCycleCPU()
        # beq $8, $9, +2  then addi $8, 1  then addi $9, 1 (skipped if branch taken)
        cpu.load_program([
            make_addi(8, 0, 7),
            make_addi(9, 0, 7),
            make_beq(8, 9, 2),
            make_addi(8, 8, 1),
            make_addi(9, 9, 1),
            make_addi(10, 0, 99),
        ])
        cpu.run()
        self.assertEqual(cpu.registers[8], 7)  # skipped
        self.assertEqual(cpu.registers[9], 7)  # skipped
        self.assertEqual(cpu.registers[10], 99)

    def test_bne_taken(self) -> None:
        cpu = SingleCycleCPU()
        cpu.load_program([
            make_addi(8, 0, 5),
            make_addi(9, 0, 7),
            make_bne(8, 9, 1),
            make_addi(8, 8, 1),
            make_addi(10, 0, 99),
        ])
        cpu.run()
        self.assertEqual(cpu.registers[8], 5)  # skipped
        self.assertEqual(cpu.registers[10], 99)

    def test_jump(self) -> None:
        cpu = SingleCycleCPU()
        cpu.load_program([
            make_j(2),
            make_addi(8, 0, 1),
            make_addi(9, 0, 2),
            make_addi(10, 0, 3),
        ])
        cpu.run()
        self.assertEqual(cpu.registers[8], 0)  # skipped
        self.assertEqual(cpu.registers[9], 2)
        self.assertEqual(cpu.registers[10], 3)

    def test_loop_program(self) -> None:
        # Compute 1 + 2 + 3 and store at DMEM[256].
        cpu = SingleCycleCPU()
        program = [
            make_addi(8, 0, 3),   # counter = 3
            make_addi(9, 0, 0),   # sum = 0
            make_addi(10, 0, 1),  # one = 1
            # loop:
            make_beq(8, 0, 3),    # if counter == 0, branch to done
            make_add(9, 9, 8),    # sum += counter
            make_sub(8, 8, 10),   # counter -= 1
            make_j(3),            # jump to loop
            # done:
            make_sw(9, 256, 0),   # mem[256] = sum
        ]
        cpu.load_program(program)
        cpu.run()
        self.assertEqual(cpu.dmem[256], 6)


if __name__ == "__main__":
    unittest.main()
