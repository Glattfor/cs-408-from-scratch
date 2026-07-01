"""
CPU Datapath and Control — single-cycle MIPS-like CPU from scratch.

Implements an ALU, a control unit, and a single-cycle datapath that
executes one instruction per clock cycle.

Lesson docs: phases/02-computer-organization/05-cpu-datapath-and-control/docs/en.md
"""

from __future__ import annotations

from typing import Any


# ---------------------------------------------------------------------------
# Instruction encoding helpers (MIPS-like, matches lesson 04 conventions)
# ---------------------------------------------------------------------------

def _u(value: int, bits: int) -> int:
    """Validate and return an unsigned integer that fits in ``bits`` bits."""
    if not (0 <= value < (1 << bits)):
        raise ValueError(f"value {value} does not fit in {bits} unsigned bits")
    return value


def _s(value: int, bits: int) -> int:
    """Validate a signed integer and return its two's-complement bit pattern."""
    limit = 1 << (bits - 1)
    if not (-limit <= value < limit):
        raise ValueError(f"value {value} does not fit in {bits} signed bits")
    return value & ((1 << bits) - 1)


def sign_extend(value: int, bits: int) -> int:
    """Sign-extend a ``bits``-wide two's-complement value to 32 bits."""
    mask = 1 << (bits - 1)
    return (value ^ mask) - mask


def encode_r(funct: int, rs: int = 0, rt: int = 0, rd: int = 0, shamt: int = 0) -> int:
    """Pack an R-type instruction into a 32-bit word."""
    return (
        (_u(rs, 5) << 21)
        | (_u(rt, 5) << 16)
        | (_u(rd, 5) << 11)
        | (_u(shamt, 5) << 6)
        | _u(funct, 6)
    )


def encode_i(opcode: int, rs: int = 0, rt: int = 0, imm: int = 0) -> int:
    """Pack an I-type instruction into a 32-bit word."""
    return (
        (_u(opcode, 6) << 26)
        | (_u(rs, 5) << 21)
        | (_u(rt, 5) << 16)
        | _s(imm, 16)
    )


def encode_j(opcode: int, addr: int) -> int:
    """Pack a J-type instruction into a 32-bit word."""
    return (_u(opcode, 6) << 26) | _u(addr, 26)


def decode(word: int) -> dict[str, Any]:
    """Split a 32-bit word into MIPS-like instruction fields."""
    word &= 0xFFFFFFFF
    opcode = (word >> 26) & 0x3F
    rs = (word >> 21) & 0x1F
    rt = (word >> 16) & 0x1F
    rd = (word >> 11) & 0x1F
    shamt = (word >> 6) & 0x1F
    funct = word & 0x3F
    imm_unsigned = word & 0xFFFF
    imm = sign_extend(imm_unsigned, 16)
    addr = word & 0x3FFFFFF
    return {
        "opcode": opcode,
        "rs": rs,
        "rt": rt,
        "rd": rd,
        "shamt": shamt,
        "funct": funct,
        "imm": imm,
        "addr": addr,
    }


# ---------------------------------------------------------------------------
# Opcodes / function codes used by the control unit
# ---------------------------------------------------------------------------

_R_TYPE = 0x00
_OP_ADDI = 0x08
_OP_LW = 0x23
_OP_SW = 0x2B
_OP_BEQ = 0x04
_OP_BNE = 0x05
_OP_J = 0x02
_OP_JAL = 0x03

_FUNCT_ADD = 0x20
_FUNCT_SUB = 0x22
_FUNCT_AND = 0x24
_FUNCT_OR = 0x25
_FUNCT_SLT = 0x2A


# ---------------------------------------------------------------------------
# ALU
# ---------------------------------------------------------------------------

class ALU:
    """Arithmetic/Logic Unit supporting the operations needed by the datapath."""

    def operate(self, op: str, a: int, b: int) -> tuple[int, bool]:
        """Return (32-bit result, zero_flag)."""
        a &= 0xFFFFFFFF
        b &= 0xFFFFFFFF
        match op:
            case "add":
                result = (a + b) & 0xFFFFFFFF
            case "sub":
                result = (a - b) & 0xFFFFFFFF
            case "and":
                result = a & b
            case "or":
                result = a | b
            case "slt":
                # Signed comparison on 32-bit two's-complement values.
                sa = a if a < 0x80000000 else a - 0x100000000
                sb = b if b < 0x80000000 else b - 0x100000000
                result = 1 if sa < sb else 0
            case _:
                raise ValueError(f"unsupported ALU operation: {op!r}")
        return result, result == 0


# ---------------------------------------------------------------------------
# Control unit
# ---------------------------------------------------------------------------

class ControlUnit:
    """Combinational logic that maps an opcode to the datapath control signals."""

    # Mapping used by the ALU controller: main ALU operation for each instruction.
    _ALU_OPS: dict[int, str] = {
        _R_TYPE: "sub",  # R-type uses funct, default to sub for beq-like check
        _OP_ADDI: "add",
        _OP_LW: "add",
        _OP_SW: "add",
        _OP_BEQ: "sub",
        _OP_BNE: "sub",
    }

    def signals(self, opcode: int) -> dict[str, int | str]:
        """Return control signals for the given opcode.

        Signals:
          RegDst   (0=rt, 1=rd)
          RegWrite (0/1)
          ALUSrc   (0=register, 1=immediate)
          MemRead  (0/1)
          MemWrite (0/1)
          MemToReg (0=ALU, 1=memory)
          Branch   (0/1)
          Jump     (0/1)
          ALUOp    operation name passed to the ALU
        """
        sig = {
            "RegDst": 0,
            "RegWrite": 0,
            "ALUSrc": 0,
            "MemRead": 0,
            "MemWrite": 0,
            "MemToReg": 0,
            "Branch": 0,
            "Jump": 0,
            "ALUOp": self._ALU_OPS.get(opcode, "add"),
        }

        if opcode == _R_TYPE:
            sig["RegDst"] = 1
            sig["RegWrite"] = 1
            sig["ALUOp"] = "funct"  # ALU operation comes from funct field
        elif opcode == _OP_ADDI:
            sig["RegWrite"] = 1
            sig["ALUSrc"] = 1
            sig["ALUOp"] = "add"
        elif opcode == _OP_LW:
            sig["RegWrite"] = 1
            sig["ALUSrc"] = 1
            sig["MemRead"] = 1
            sig["MemToReg"] = 1
            sig["ALUOp"] = "add"
        elif opcode == _OP_SW:
            sig["ALUSrc"] = 1
            sig["MemWrite"] = 1
            sig["ALUOp"] = "add"
        elif opcode == _OP_BEQ:
            sig["Branch"] = 1
            sig["ALUOp"] = "sub"
        elif opcode == _OP_BNE:
            sig["Branch"] = 1
            sig["ALUOp"] = "sub"
        elif opcode == _OP_J:
            sig["Jump"] = 1
        elif opcode == _OP_JAL:
            sig["Jump"] = 1
            sig["RegWrite"] = 1
            sig["RegDst"] = 1  # write return address to $ra (rd=31)
            sig["MemToReg"] = 2  # special: write PC+4

        return sig


# ---------------------------------------------------------------------------
# Single-cycle CPU
# ---------------------------------------------------------------------------

class SingleCycleCPU:
    """A single-cycle MIPS-like CPU datapath.

    Each call to ``step()`` performs fetch, decode, execute, memory, and
    writeback for one instruction.  The clock period is conceptually long
    enough for the slowest instruction (a load).
    """

    def __init__(self) -> None:
        self.pc = 0
        self.registers: list[int] = [0] * 32
        self.imem: dict[int, int] = {}
        self.dmem: dict[int, int] = {}
        self.control = ControlUnit()
        self.alu = ALU()
        self.instructions_executed = 0
        self.halted = False

    def load_program(self, words: list[int], start: int = 0) -> None:
        """Load a list of 32-bit words into instruction memory."""
        for i, word in enumerate(words):
            self.imem[start + i * 4] = word & 0xFFFFFFFF
        self.pc = start

    def _read_register(self, index: int) -> int:
        return 0 if index == 0 else self.registers[index] & 0xFFFFFFFF

    def _write_register(self, index: int, value: int) -> None:
        if index != 0:
            self.registers[index] = value & 0xFFFFFFFF

    def _alu_op_from_funct(self, funct: int) -> str:
        return {
            _FUNCT_ADD: "add",
            _FUNCT_SUB: "sub",
            _FUNCT_AND: "and",
            _FUNCT_OR: "or",
            _FUNCT_SLT: "slt",
        }.get(funct, "add")

    def step(self) -> dict[str, Any]:
        """Execute one instruction and return a trace of the cycle."""
        if self.halted:
            raise RuntimeError("CPU is halted")

        if self.pc & 0b11:
            raise RuntimeError(f"unaligned PC: 0x{self.pc:08x}")

        # ------------------------------------------------------------------
        # Fetch
        # ------------------------------------------------------------------
        instruction = self.imem.get(self.pc, 0)
        pc_plus_4 = self.pc + 4

        # ------------------------------------------------------------------
        # Decode
        # ------------------------------------------------------------------
        inst = decode(instruction)
        opcode = inst["opcode"]
        rs, rt, rd = inst["rs"], inst["rt"], inst["rd"]
        funct = inst["funct"]
        imm = inst["imm"]
        addr = inst["addr"]

        sig = self.control.signals(opcode)

        # ------------------------------------------------------------------
        # Execute
        # ------------------------------------------------------------------
        read_data_1 = self._read_register(rs)
        read_data_2 = self._read_register(rt)

        alu_input_b = imm if sig["ALUSrc"] else read_data_2
        alu_op = (
            self._alu_op_from_funct(funct)
            if sig["ALUOp"] == "funct"
            else str(sig["ALUOp"])
        )
        alu_result, zero = self.alu.operate(alu_op, read_data_1, alu_input_b)

        # Branch target = PC + 4 + (sign_extended_offset * 4)
        branch_target = pc_plus_4 + (imm << 2)
        take_branch = sig["Branch"] and (
            (opcode == _OP_BEQ and zero) or (opcode == _OP_BNE and not zero)
        )

        # Jump target replaces lower 28 bits of PC+4.
        jump_target = (pc_plus_4 & 0xF0000000) | (addr << 2)

        # ------------------------------------------------------------------
        # Memory
        # ------------------------------------------------------------------
        mem_read_data = 0
        if sig["MemRead"]:
            mem_read_data = self.dmem.get(alu_result, 0)
        if sig["MemWrite"]:
            self.dmem[alu_result] = read_data_2

        # ------------------------------------------------------------------
        # Writeback
        # ------------------------------------------------------------------
        if sig["MemToReg"] == 1:
            write_data = mem_read_data
        elif sig["MemToReg"] == 2:
            write_data = pc_plus_4
        else:
            write_data = alu_result

        if sig["RegWrite"]:
            write_reg = rd if sig["RegDst"] else rt
            self._write_register(write_reg, write_data)

        # ------------------------------------------------------------------
        # Update PC
        # ------------------------------------------------------------------
        if sig["Jump"]:
            self.pc = jump_target
        elif take_branch:
            self.pc = branch_target
        else:
            self.pc = pc_plus_4

        self.instructions_executed += 1

        return {
            "pc": self.pc,
            "instruction": instruction,
            "opcode": opcode,
            "rs": rs,
            "rt": rt,
            "rd": rd,
            "imm": imm,
            "control": sig,
            "alu_result": alu_result,
            "zero": zero,
            "mem_read_data": mem_read_data,
        }

    def run(self, max_steps: int = 10_000) -> None:
        """Run until the PC leaves loaded instruction memory or max_steps."""
        for _ in range(max_steps):
            if self.pc not in self.imem:
                break
            self.step()
        else:
            raise RuntimeError(f"execution exceeded {max_steps} steps")


# ---------------------------------------------------------------------------
# Helpers to build machine code without an assembler
# ---------------------------------------------------------------------------

def make_add(rd: int, rs: int, rt: int) -> int:
    return encode_r(_FUNCT_ADD, rs, rt, rd)


def make_sub(rd: int, rs: int, rt: int) -> int:
    return encode_r(_FUNCT_SUB, rs, rt, rd)


def make_and(rd: int, rs: int, rt: int) -> int:
    return encode_r(_FUNCT_AND, rs, rt, rd)


def make_or(rd: int, rs: int, rt: int) -> int:
    return encode_r(_FUNCT_OR, rs, rt, rd)


def make_slt(rd: int, rs: int, rt: int) -> int:
    return encode_r(_FUNCT_SLT, rs, rt, rd)


def make_addi(rt: int, rs: int, imm: int) -> int:
    return encode_i(_OP_ADDI, rs, rt, imm)


def make_lw(rt: int, offset: int, rs: int) -> int:
    return encode_i(_OP_LW, rs, rt, offset)


def make_sw(rt: int, offset: int, rs: int) -> int:
    return encode_i(_OP_SW, rs, rt, offset)


def make_beq(rs: int, rt: int, offset: int) -> int:
    return encode_i(_OP_BEQ, rs, rt, offset)


def make_bne(rs: int, rt: int, offset: int) -> int:
    return encode_i(_OP_BNE, rs, rt, offset)


def make_j(addr: int) -> int:
    return encode_j(_OP_J, addr)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    # Compute 1 + 2 + 3 + 4 and store the result at data memory address 256.
    # Registers: $t0 = counter, $t1 = sum, $t2 = limit (4)
    program = [
        make_addi(8, 0, 4),     # $t0 = 4
        make_addi(9, 0, 0),     # $t1 = 0
        make_addi(10, 0, 1),    # $t2 = 1
        # loop:
        make_beq(8, 0, 3),      # if $t0 == 0, branch to done (offset 3)
        make_add(9, 9, 8),      # $t1 += $t0
        make_sub(8, 8, 10),     # $t0 -= 1
        make_j(3),              # jump to loop (word address 3 = byte 0x000C)
        # done:
        make_sw(9, 256, 0),     # mem[256] = $t1
    ]

    cpu = SingleCycleCPU()
    cpu.load_program(program)

    print("=== Single-cycle CPU demo: 1 + 2 + 3 + 4 ===\n")
    print(f"{'Cycle':>5} | {'PC':>6} | {'Opcode':>6} | Control summary")
    print("-" * 70)

    cycle = 0
    while cpu.pc in cpu.imem:
        trace = cpu.step()
        sig = trace["control"]
        ctrl_summary = (
            f"RegDst={sig['RegDst']} RegWrite={sig['RegWrite']} "
            f"ALUSrc={sig['ALUSrc']} MemRead={sig['MemRead']} "
            f"MemWrite={sig['MemWrite']} MemToReg={sig['MemToReg']} "
            f"Branch={sig['Branch']} Jump={sig['Jump']} ALUOp={sig['ALUOp']}"
        )
        print(
            f"{cycle:>5} | 0x{trace['pc']:04x} | 0x{trace['opcode']:02x}   | {ctrl_summary}"
        )
        cycle += 1

    print("\n=== Registers ===")
    for i in range(8, 11):
        print(f"  ${i} = {cpu.registers[i]}")
    print(f"  PC = 0x{cpu.pc:08x}")
    print(f"  instructions executed = {cpu.instructions_executed}")
    print(f"\nResult in data memory[256] = {cpu.dmem.get(256, 'missing')}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
