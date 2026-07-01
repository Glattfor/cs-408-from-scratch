"""
Instruction Set Architecture — a tiny MIPS-like assembler and simulator.

Implements R/I/J instruction formats, common addressing modes, and a
fetch-decode-execute cycle from scratch.

Lesson docs: phases/02-computer-organization/04-instruction-set-architecture/docs/en.md
"""

from __future__ import annotations

import re
import sys
from typing import Any

# ---------------------------------------------------------------------------
# Register map
# ---------------------------------------------------------------------------

REGISTER_NAMES: dict[str, int] = {
    "$zero": 0,
    "$at": 1,
    "$v0": 2,
    "$v1": 3,
    "$a0": 4,
    "$a1": 5,
    "$a2": 6,
    "$a3": 7,
    "$t0": 8,
    "$t1": 9,
    "$t2": 10,
    "$t3": 11,
    "$t4": 12,
    "$t5": 13,
    "$t6": 14,
    "$t7": 15,
    "$s0": 16,
    "$s1": 17,
    "$s2": 18,
    "$s3": 19,
    "$s4": 20,
    "$s5": 21,
    "$s6": 22,
    "$s7": 23,
    "$t8": 24,
    "$t9": 25,
    "$k0": 26,
    "$k1": 27,
    "$gp": 28,
    "$sp": 29,
    "$fp": 30,
    "$ra": 31,
}

# Allow "$0" ... "$31" as aliases.
for _i in range(32):
    REGISTER_NAMES[f"${_i}"] = _i


# ---------------------------------------------------------------------------
# ISA tables
# ---------------------------------------------------------------------------

_R_FUNCT: dict[str, int] = {
    "add": 0x20,
    "sub": 0x22,
    "and": 0x24,
    "or": 0x25,
    "sll": 0x00,
}

_I_OPCODE: dict[str, int] = {
    "addi": 0x08,
    "lw": 0x23,
    "sw": 0x2B,
    "beq": 0x04,
    "bne": 0x05,
}

_J_OPCODE: dict[str, int] = {
    "j": 0x02,
    "jal": 0x03,
}

_FUNCT_NAME: dict[int, str] = {v: k for k, v in _R_FUNCT.items()}
_OPCODE_NAME: dict[int, str] = {v: k for k, v in {**_I_OPCODE, **_J_OPCODE}.items()}


# ---------------------------------------------------------------------------
# Bit-field helpers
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


# ---------------------------------------------------------------------------
# Encoding / decoding
# ---------------------------------------------------------------------------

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

    if opcode == 0:
        kind = "R"
    elif opcode in (0x02, 0x03):
        kind = "J"
    else:
        kind = "I"

    return {
        "type": kind,
        "opcode": opcode,
        "rs": rs,
        "rt": rt,
        "rd": rd,
        "shamt": shamt,
        "funct": funct,
        "imm": imm,
        "addr": addr,
    }


def disassemble(word: int) -> str:
    """Return a human-readable assembly string for a machine word."""
    d = decode(word)
    kind = d["type"]

    if kind == "R":
        name = _FUNCT_NAME.get(d["funct"], f"funct_0x{d['funct']:02x}")
        if name == "sll":
            return f"{name} ${d['rd']}, ${d['rt']}, {d['shamt']}"
        return f"{name} ${d['rd']}, ${d['rs']}, ${d['rt']}"

    if kind == "I":
        name = _OPCODE_NAME.get(d["opcode"], f"op_0x{d['opcode']:02x}")
        if name in ("lw", "sw"):
            return f"{name} ${d['rt']}, {d['imm']}(${d['rs']})"
        if name in ("beq", "bne"):
            return f"{name} ${d['rs']}, ${d['rt']}, {d['imm']}"
        return f"{name} ${d['rt']}, ${d['rs']}, {d['imm']}"

    # J-type
    name = _OPCODE_NAME.get(d["opcode"], f"op_0x{d['opcode']:02x}")
    return f"{name} 0x{d['addr']:08x}"


# ---------------------------------------------------------------------------
# Assembler
# ---------------------------------------------------------------------------

def _register(name: str) -> int:
    if name not in REGISTER_NAMES:
        raise ValueError(f"unknown register: {name}")
    return REGISTER_NAMES[name]


def _resolve_branch_offset(label_or_imm: str, pc: int, labels: dict[str, int]) -> int:
    if label_or_imm in labels:
        return (labels[label_or_imm] - (pc + 4)) // 4
    return int(label_or_imm)


def _resolve_jump_addr(label_or_addr: str, pc: int, labels: dict[str, int]) -> int:
    if label_or_addr in labels:
        target = labels[label_or_addr]
        if (target & 0xF0000000) != ((pc + 4) & 0xF0000000):
            raise ValueError(
                f"jump target 0x{target:08x} is outside the current 256 MB region"
            )
        return (target >> 2) & 0x3FFFFFF
    return int(label_or_addr)


def _parse_mem_operand(text: str) -> tuple[int, int]:
    m = re.match(r"^\s*(-?\d+)\s*\(\s*(\$\w+)\s*\)\s*$", text)
    if not m:
        raise ValueError(f"invalid memory operand: {text!r}")
    return int(m.group(1)), _register(m.group(2))


def _encode_line(line: str, pc: int, labels: dict[str, int]) -> int:
    parts = [p.strip(",") for p in line.replace(",", " ").split()]
    if not parts:
        raise ValueError("empty instruction")

    op = parts[0]
    args = parts[1:]

    if op in _R_FUNCT:
        funct = _R_FUNCT[op]
        if op == "sll":
            if len(args) != 3:
                raise ValueError(f"{op} expects rd, rt, shamt")
            rd, rt, shamt = args
            return encode_r(funct, 0, _register(rt), _register(rd), int(shamt))
        if len(args) != 3:
            raise ValueError(f"{op} expects rd, rs, rt")
        rd, rs, rt = args
        return encode_r(funct, _register(rs), _register(rt), _register(rd))

    if op == "addi":
        if len(args) != 3:
            raise ValueError("addi expects rt, rs, imm")
        rt, rs, imm = args
        return encode_i(
            _I_OPCODE[op], _register(rs), _register(rt), int(imm)
        )

    if op in ("lw", "sw"):
        if len(args) != 2:
            raise ValueError(f"{op} expects rt, offset(rs)")
        rt, mem = args
        offset, base = _parse_mem_operand(mem)
        return encode_i(_I_OPCODE[op], base, _register(rt), offset)

    if op in ("beq", "bne"):
        if len(args) != 3:
            raise ValueError(f"{op} expects rs, rt, label")
        rs, rt, label = args
        offset = _resolve_branch_offset(label, pc, labels)
        return encode_i(_I_OPCODE[op], _register(rs), _register(rt), offset)

    if op in ("j", "jal"):
        if len(args) != 1:
            raise ValueError(f"{op} expects target")
        addr = _resolve_jump_addr(args[0], pc, labels)
        return encode_j(_J_OPCODE[op], addr)

    raise ValueError(f"unknown operation: {op}")


def assemble(source: str) -> list[int]:
    """Two-pass assembler for the tiny MIPS-like ISA.

    Supports labels, register names, and ``#`` comments.
    """
    raw_lines = source.splitlines()
    cleaned: list[str] = []
    for line in raw_lines:
        line = line.split("#", 1)[0].strip()
        if line:
            cleaned.append(line)

    # First pass: record labels and collect instruction lines.
    labels: dict[str, int] = {}
    instr_lines: list[tuple[int, str]] = []
    pc = 0
    label_re = re.compile(r"^(\w+)\s*:\s*(.*)$")

    for line in cleaned:
        match = label_re.match(line)
        if match:
            labels[match.group(1)] = pc
            rest = match.group(2).strip()
            if rest:
                instr_lines.append((pc, rest))
                pc += 4
        else:
            instr_lines.append((pc, line))
            pc += 4

    # Second pass: encode.
    return [_encode_line(line, pc, labels) for pc, line in instr_lines]


# ---------------------------------------------------------------------------
# Simulator
# ---------------------------------------------------------------------------

class TinyMIPS:
    """A minimal MIPS-like CPU: 32 registers, word-addressed memory, PC."""

    def __init__(self, memory: dict[int, int] | None = None) -> None:
        self.registers: list[int] = [0] * 32
        self.pc = 0
        self.memory: dict[int, int] = memory if memory is not None else {}
        self.instructions_executed = 0

    def load_program(self, words: list[int], start: int = 0) -> None:
        """Load a list of 32-bit words into memory starting at ``start``."""
        for i, word in enumerate(words):
            self.memory[start + i * 4] = word & 0xFFFFFFFF
        self.pc = start

    def _write_register(self, index: int, value: int) -> None:
        """Register 0 is hard-wired to zero."""
        if index != 0:
            self.registers[index] = value & 0xFFFFFFFF

    def step(self) -> None:
        """Execute the instruction at the current PC."""
        if self.pc & 0b11:
            raise RuntimeError(f"unaligned PC: 0x{self.pc:08x}")

        word = self.memory.get(self.pc, 0)
        self.pc += 4
        self._execute(decode(word))
        self.instructions_executed += 1

    def _execute(self, inst: dict[str, Any]) -> None:
        op = inst["opcode"]
        rs, rt, rd = inst["rs"], inst["rt"], inst["rd"]
        shamt, funct = inst["shamt"], inst["funct"]
        imm, addr = inst["imm"], inst["addr"]

        if op == 0:  # R-type
            a = self.registers[rs]
            b = self.registers[rt]
            if funct == 0x20:  # add
                result = (a + b) & 0xFFFFFFFF
            elif funct == 0x22:  # sub
                result = (a - b) & 0xFFFFFFFF
            elif funct == 0x24:  # and
                result = a & b
            elif funct == 0x25:  # or
                result = a | b
            elif funct == 0x00:  # sll
                result = (self.registers[rt] << shamt) & 0xFFFFFFFF
            else:
                raise RuntimeError(f"unsupported R-type funct: 0x{funct:02x}")
            self._write_register(rd, result)

        elif op == 0x08:  # addi
            self._write_register(rt, (self.registers[rs] + imm) & 0xFFFFFFFF)

        elif op == 0x23:  # lw
            address = self.registers[rs] + imm
            if address & 0b11:
                raise RuntimeError(f"unaligned load address: 0x{address:08x}")
            self._write_register(rt, self.memory.get(address, 0))

        elif op == 0x2B:  # sw
            address = self.registers[rs] + imm
            if address & 0b11:
                raise RuntimeError(f"unaligned store address: 0x{address:08x}")
            self.memory[address] = self.registers[rt] & 0xFFFFFFFF

        elif op == 0x04:  # beq
            if self.registers[rs] == self.registers[rt]:
                self.pc = self.pc + (imm << 2)

        elif op == 0x05:  # bne
            if self.registers[rs] != self.registers[rt]:
                self.pc = self.pc + (imm << 2)

        elif op == 0x02:  # j
            self.pc = (self.pc & 0xF0000000) | (addr << 2)

        elif op == 0x03:  # jal
            self._write_register(31, self.pc)
            self.pc = (self.pc & 0xF0000000) | (addr << 2)

        else:
            raise RuntimeError(f"unsupported opcode: 0x{op:02x}")

    def run(self, max_steps: int = 10_000) -> None:
        """Run until the PC leaves loaded memory or ``max_steps`` is reached."""
        for _ in range(max_steps):
            if self.pc not in self.memory:
                break
            self.step()
        else:
            raise RuntimeError(f"execution exceeded {max_steps} steps")


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    program = """
        # Compute 1 + 2 + 3 + 4 + 5 and store the result at address 256.
        addi $t0, $zero, 5      # n = 5
        addi $t1, $zero, 0      # sum = 0
    loop:
        beq  $t0, $zero, done   # if n == 0, exit
        add  $t1, $t1, $t0      # sum += n
        addi $t0, $t0, -1       # n -= 1
        j    loop               # repeat
    done:
        sw   $t1, 256($zero)    # mem[256] = sum
    """

    print("=== Source ===")
    print(program)

    words = assemble(program)
    print("=== Machine code ===")
    for addr, word in enumerate(words):
        print(f"0x{addr * 4:04x}: 0x{word:08x}   {disassemble(word)}")

    cpu = TinyMIPS()
    cpu.load_program(words)
    cpu.run()

    print("\n=== Registers ===")
    for i in range(8, 12):
        print(f"  ${i} = {cpu.registers[i]}")
    print(f"  PC = {cpu.pc}")
    print(f"  instructions executed = {cpu.instructions_executed}")
    print(f"\nResult in memory[256] = {cpu.memory.get(256, 'missing')}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
    sys.exit(0)
