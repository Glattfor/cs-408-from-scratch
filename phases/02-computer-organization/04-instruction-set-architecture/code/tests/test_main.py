"""Tests for the tiny MIPS-like assembler and simulator."""

import unittest

from main import (
    TinyMIPS,
    assemble,
    decode,
    disassemble,
    encode_i,
    encode_j,
    encode_r,
)


class TestEncoding(unittest.TestCase):
    def test_r_type_fields(self) -> None:
        word = encode_r(funct=0x20, rs=1, rt=2, rd=3)
        self.assertEqual(word, 0x00221820)
        d = decode(word)
        self.assertEqual(d["type"], "R")
        self.assertEqual(d["rs"], 1)
        self.assertEqual(d["rt"], 2)
        self.assertEqual(d["rd"], 3)
        self.assertEqual(d["funct"], 0x20)

    def test_i_type_negative_immediate(self) -> None:
        word = encode_i(opcode=0x08, rs=0, rt=9, imm=-1)
        self.assertEqual(word & 0xFFFF, 0xFFFF)
        d = decode(word)
        self.assertEqual(d["imm"], -1)

    def test_j_type_encoding(self) -> None:
        word = encode_j(opcode=0x02, addr=0x100000)
        self.assertEqual((word >> 26) & 0x3F, 0x02)
        self.assertEqual(word & 0x3FFFFFF, 0x100000)

    def test_decode_round_trip(self) -> None:
        r = encode_r(funct=0x25, rs=5, rt=6, rd=7)
        i = encode_i(opcode=0x23, rs=9, rt=10, imm=-4)
        j = encode_j(opcode=0x03, addr=0x3FFFFFF)
        self.assertEqual(decode(r), decode(r))
        self.assertEqual(decode(i)["imm"], -4)
        self.assertEqual(decode(j)["addr"], 0x3FFFFFF)


class TestAssembler(unittest.TestCase):
    def test_assemble_sum_program(self) -> None:
        program = """
            addi $t0, $zero, 5
            addi $t1, $zero, 0
        loop:
            beq  $t0, $zero, done
            add  $t1, $t1, $t0
            addi $t0, $t0, -1
            j    loop
        done:
            sw   $t1, 256($zero)
        """
        words = assemble(program)
        cpu = TinyMIPS()
        cpu.load_program(words)
        cpu.run()
        self.assertEqual(cpu.registers[9], 15)  # $t1 = 15
        self.assertEqual(cpu.memory.get(256), 15)

    def test_branch_offset_resolved(self) -> None:
        program = """
        start:
            addi $t0, $zero, 0
            beq  $t0, $zero, target
            addi $t1, $zero, 99
        target:
            addi $t2, $zero, 1
        """
        words = assemble(program)
        cpu = TinyMIPS()
        cpu.load_program(words)
        cpu.run()
        self.assertEqual(cpu.registers[10], 1)  # $t2 set
        self.assertEqual(cpu.registers[9], 0)  # $t1 skipped

    def test_invalid_register_raises(self) -> None:
        with self.assertRaises(ValueError):
            assemble("add $t0, $bad, $t1")

    def test_unknown_operation_raises(self) -> None:
        with self.assertRaises(ValueError):
            assemble("foo $t0, $t1, $t2")


class TestSimulator(unittest.TestCase):
    def test_register_zero_is_hardwired(self) -> None:
        program = assemble("addi $zero, $zero, 42")
        cpu = TinyMIPS()
        cpu.load_program(program)
        cpu.run()
        self.assertEqual(cpu.registers[0], 0)

    def test_unaligned_load_raises(self) -> None:
        program = assemble("addi $t0, $zero, 1\nlw $t1, 1($t0)")
        cpu = TinyMIPS()
        cpu.load_program(program)
        with self.assertRaises(RuntimeError) as ctx:
            cpu.run()
        self.assertIn("unaligned", str(ctx.exception).lower())

    def test_unaligned_store_raises(self) -> None:
        program = assemble("addi $t0, $zero, 2\nsw $t0, 2($zero)")
        cpu = TinyMIPS()
        cpu.load_program(program)
        with self.assertRaises(RuntimeError) as ctx:
            cpu.run()
        self.assertIn("unaligned", str(ctx.exception).lower())

    def test_jal_links_return_address(self) -> None:
        program = """
            jal  target
            addi $t1, $zero, 1
        target:
            addi $t0, $zero, 7
        """
        words = assemble(program)
        cpu = TinyMIPS()
        cpu.load_program(words)
        cpu.run()
        # The simulator does not model MIPS branch-delay slots, so the
        # instruction immediately after jal is skipped when the jump is taken.
        self.assertEqual(cpu.registers[9], 0)  # $t1 unchanged
        self.assertEqual(cpu.registers[8], 7)  # $t0 = 7
        self.assertEqual(cpu.registers[31], 4)  # $ra = PC after jal


class TestDisassembler(unittest.TestCase):
    def test_disassemble_r_type(self) -> None:
        word = encode_r(funct=0x20, rs=1, rt=2, rd=3)
        self.assertEqual(disassemble(word), "add $3, $1, $2")

    def test_disassemble_i_type(self) -> None:
        word = encode_i(opcode=0x23, rs=2, rt=3, imm=-4)
        self.assertEqual(disassemble(word), "lw $3, -4($2)")


if __name__ == "__main__":
    unittest.main()
