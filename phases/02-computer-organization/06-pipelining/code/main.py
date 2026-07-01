"""
Pipelining — 5-stage RISC pipeline simulator with forwarding, stalls, and flushes.

Lesson docs: phases/02-computer-organization/06-pipelining/docs/en.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Instruction:
    """A tiny MIPS-like instruction."""

    op: str
    rd: int = 0
    rs: int = 0
    rt: int = 0
    imm: int = 0


def ADD(rd: int, rs: int, rt: int) -> Instruction:
    return Instruction("add", rd=rd, rs=rs, rt=rt)


def SUB(rd: int, rs: int, rt: int) -> Instruction:
    return Instruction("sub", rd=rd, rs=rs, rt=rt)


def LW(rt: int, offset: int, rs: int) -> Instruction:
    return Instruction("lw", rt=rt, rs=rs, imm=offset)


def SW(rt: int, offset: int, rs: int) -> Instruction:
    return Instruction("sw", rt=rt, rs=rs, imm=offset)


def BEQ(rs: int, rt: int, offset: int) -> Instruction:
    return Instruction("beq", rs=rs, rt=rt, imm=offset)


def HALT() -> Instruction:
    return Instruction("halt")


def _empty_register() -> dict[str, Any]:
    return {
        "valid": False,
        "bubble": False,
        "pc": 0,
        "op": "nop",
        "rd": 0,
        "rs": 0,
        "rt": 0,
        "imm": 0,
        "reg_a": 0,
        "reg_b": 0,
        "alu_result": 0,
        "mem_data": 0,
        "branch_taken": False,
        "branch_target": 0,
    }


def _dest_reg(instr: dict[str, Any]) -> int | None:
    """Return the register written by an instruction, or None."""
    op = instr["op"]
    if op in ("add", "sub"):
        return instr["rd"]
    if op == "lw":
        return instr["rt"]
    return None


class PipelineSimulator:
    """Cycle-accurate model of a 5-stage RISC pipeline.

    Stages: IF -> ID -> EX -> MEM -> WB
    The simulator detects RAW data hazards, forwards available results in the
    EX stage, stalls on load-use hazards, and flushes speculative instructions
    after a taken branch.
    """

    def __init__(
        self,
        program: list[Instruction],
        memory: list[int] | None = None,
        num_regs: int = 8,
    ) -> None:
        self.program = list(program)
        self.memory = list(memory) if memory is not None else [0] * 16
        self.regs = [0] * num_regs
        self.pc = 0
        self.cycles = 0
        self.completed = 0
        self.stalls = 0
        self.flushes = 0
        self.halted = False

        self.if_id = _empty_register()
        self.id_ex = _empty_register()
        self.ex_mem = _empty_register()
        self.mem_wb = _empty_register()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def load_register(self, reg: int, value: int) -> None:
        """Set a register value before running (R0 is always zero)."""
        if reg != 0:
            self.regs[reg] = value

    def run(self, max_cycles: int = 1000) -> None:
        """Run until the program halts and the pipeline drains."""
        while not self._done() and self.cycles < max_cycles:
            self.cycle()
        if self.cycles >= max_cycles:
            raise RuntimeError("Simulation exceeded maximum cycle limit")

    def cycle(self) -> None:
        """Advance the pipeline by one clock cycle."""
        fetch_pc = self.pc

        # Compute next-cycle values for every stage.
        wb_action = self._writeback_stage()
        next_mem_wb = self._memory_stage()
        next_ex_mem = self._execute_stage()
        next_id_ex, stall = self._decode_stage()

        branch_taken = next_ex_mem.get("branch_taken", False)

        if stall:
            # Hold the instruction in IF/ID and insert a bubble into ID/EX.
            # Do not advance the program counter this cycle.
            next_if_id = self._copy_register(self.if_id)
            next_id_ex = _empty_register()
            next_id_ex["bubble"] = True
            self.stalls += 1
        elif branch_taken:
            # Flush the two speculatively fetched instructions and redirect PC.
            next_if_id = _empty_register()
            next_if_id["bubble"] = True
            next_id_ex = _empty_register()
            next_id_ex["bubble"] = True
            self.pc = next_ex_mem["branch_target"]
            self.flushes += 2
        else:
            # Normal sequential fetch.
            next_if_id = self._fetch_stage(fetch_pc)
            self.pc = fetch_pc + 1

        # Commit write-back.
        if wb_action is not None:
            if wb_action.get("halt"):
                self.halted = True
            else:
                rd = wb_action.get("write_reg")
                if rd is not None and rd != 0:
                    self.regs[rd] = wb_action["value"]
            self.completed += 1

        # Advance pipeline registers.
        self.mem_wb = next_mem_wb
        self.ex_mem = next_ex_mem
        self.id_ex = next_id_ex
        self.if_id = next_if_id
        self.cycles += 1

    def pipeline_summary(self) -> str:
        return (
            f"cycles={self.cycles}, completed={self.completed}, "
            f"stalls={self.stalls}, flushes={self.flushes}, halted={self.halted}"
        )

    # ------------------------------------------------------------------
    # Stage implementations
    # ------------------------------------------------------------------
    def _fetch_stage(self, pc: int) -> dict[str, Any]:
        if self.halted or pc >= len(self.program):
            return _empty_register()

        instr = self.program[pc]
        reg = _empty_register()
        reg["valid"] = True
        reg["pc"] = pc
        reg["op"] = instr.op
        reg["rd"] = instr.rd
        reg["rs"] = instr.rs
        reg["rt"] = instr.rt
        reg["imm"] = instr.imm
        return reg

    def _decode_stage(self) -> tuple[dict[str, Any], bool]:
        if not self.if_id["valid"]:
            return _empty_register(), False

        instr = self.if_id
        op = instr["op"]

        # Read source registers from the register file.  Forwarding is applied
        # in the EX stage where the produced values are actually available.
        reg_a = self.regs[instr["rs"]]
        reg_b = self.regs[instr["rt"]]

        # Load-use hazard: the instruction currently in EX is a LW whose
        # destination is a source of the instruction we are decoding.
        stall = False
        if self.id_ex["valid"] and self.id_ex["op"] == "lw":
            lw_dest = _dest_reg(self.id_ex)
            if lw_dest is not None and (
                instr["rs"] == lw_dest or instr["rt"] == lw_dest
            ):
                stall = True

        out = _empty_register()
        out["valid"] = True
        out["pc"] = instr["pc"]
        out["op"] = op
        out["rd"] = instr["rd"]
        out["rs"] = instr["rs"]
        out["rt"] = instr["rt"]
        out["imm"] = instr["imm"]
        out["reg_a"] = reg_a
        out["reg_b"] = reg_b
        return out, stall

    def _execute_stage(self) -> dict[str, Any]:
        if not self.id_ex["valid"]:
            return _empty_register()

        instr = self.id_ex
        op = instr["op"]

        # Apply forwarding to the source operands.
        val_a = self._forward_value(instr["rs"], instr["reg_a"])
        val_b = self._forward_value(instr["rt"], instr["reg_b"])

        out = _empty_register()
        out["valid"] = True
        out["pc"] = instr["pc"]
        out["op"] = op
        out["rd"] = instr["rd"]
        out["rt"] = instr["rt"]
        out["rs"] = instr["rs"]
        out["reg_b"] = val_b  # for SW, value to store

        if op == "add":
            out["alu_result"] = val_a + val_b
        elif op == "sub":
            out["alu_result"] = val_a - val_b
        elif op in ("lw", "sw"):
            out["alu_result"] = val_a + instr["imm"]
        elif op == "beq":
            out["branch_taken"] = val_a == val_b
            out["branch_target"] = instr["pc"] + 1 + instr["imm"]
        elif op == "halt":
            out["alu_result"] = 0
        else:
            raise ValueError(f"unknown operation: {op}")

        return out

    def _memory_stage(self) -> dict[str, Any]:
        if not self.ex_mem["valid"]:
            return _empty_register()

        instr = self.ex_mem
        op = instr["op"]
        out = _empty_register()
        out["valid"] = True
        out["pc"] = instr["pc"]
        out["op"] = op
        out["rd"] = instr["rd"]
        out["rt"] = instr["rt"]
        out["alu_result"] = instr["alu_result"]

        if op == "lw":
            addr = instr["alu_result"]
            self._check_address(addr)
            out["mem_data"] = self.memory[addr]
        elif op == "sw":
            addr = instr["alu_result"]
            self._check_address(addr)
            self.memory[addr] = instr["reg_b"]
            out["mem_data"] = instr["reg_b"]
        else:
            # ALU and BEQ results pass through.
            out["mem_data"] = instr["alu_result"]

        return out

    def _writeback_stage(self) -> dict[str, Any] | None:
        if not self.mem_wb["valid"]:
            return None

        instr = self.mem_wb
        op = instr["op"]

        if op == "halt":
            return {"halt": True}

        if op in ("add", "sub"):
            return {"write_reg": instr["rd"], "value": instr["mem_data"]}
        if op == "lw":
            return {"write_reg": instr["rt"], "value": instr["mem_data"]}

        return None

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _forward_value(self, reg_num: int, default: int) -> int:
        """Return the most recent value for a register, using forwarding paths."""
        if reg_num == 0:
            return 0

        # Forward ALU result from the instruction currently in EX/MEM.
        if self.ex_mem["valid"] and self.ex_mem["op"] in ("add", "sub"):
            if self.ex_mem["rd"] == reg_num:
                return self.ex_mem["alu_result"]
            # LW data is not yet available in EX/MEM.

        # Forward result from the instruction currently in MEM/WB.
        if self.mem_wb["valid"]:
            if self.mem_wb["op"] in ("add", "sub") and self.mem_wb["rd"] == reg_num:
                return self.mem_wb["mem_data"]
            if self.mem_wb["op"] == "lw" and self.mem_wb["rt"] == reg_num:
                return self.mem_wb["mem_data"]

        return default

    def _check_address(self, addr: int) -> None:
        if not (0 <= addr < len(self.memory)):
            raise IndexError(f"memory address {addr} out of bounds")

    def _done(self) -> bool:
        if not self.halted:
            return False
        return not any(
            r["valid"] for r in (self.if_id, self.id_ex, self.ex_mem, self.mem_wb)
        )

    @staticmethod
    def _copy_register(reg: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in reg.items()}


# ----------------------------------------------------------------------
# Demo program
# ----------------------------------------------------------------------
DEMO_PROGRAM = [
    LW(1, 0, 0),     # R1 = Mem[0]
    LW(2, 1, 0),     # R2 = Mem[1]
    ADD(3, 1, 2),    # R3 = R1 + R2  (forwarding from EX/MEM and MEM/WB)
    SUB(4, 3, 1),    # R4 = R3 - R1  (forwarding from EX/MEM)
    SW(4, 2, 0),     # Mem[2] = R4
    LW(5, 2, 0),     # R5 = Mem[2]
    ADD(6, 5, 2),    # R6 = R5 + R2  (load-use stall: R5 not ready in time)
    SUB(6, 6, 2),    # R6 = R6 - R2
    BEQ(6, 2, 1),    # if R6 == R2, skip the next instruction
    ADD(7, 1, 2),    # flushed when the branch is taken
    SUB(7, 6, 2),    # branch target
    HALT(),
]


def _demo() -> None:
    print("=== 5-Stage Pipeline Demo ===\n")
    memory = [5, 3, 0, 0, 0, 0, 0, 0]
    cpu = PipelineSimulator(DEMO_PROGRAM, memory=memory)
    cpu.run()

    print(f"Final registers: {cpu.regs}")
    print(f"Final memory:    {cpu.memory}")
    print(f"Pipeline stats:  {cpu.pipeline_summary()}")
    print()
    print("Expected highlights:")
    print("  - ADD R3 uses forwarded values from both LW instructions.")
    print("  - ADD R6 stalls one cycle because LW R5 is a load-use hazard.")
    print("  - BEQ is taken, so ADD R7 (sequential) is flushed.")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
