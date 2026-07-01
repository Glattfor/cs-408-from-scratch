# CPU Datapath and Control

> A processor is just a clocked loop: fetch an instruction, decode it, set the control wires, and let the datapath compute the next state.

**Type:** Build
**Languages:** Python
**Prerequisites:** 02-boolean-algebra-and-logic-gates, 03-combinational-and-sequential-circuits, 04-instruction-set-architecture
**Time:** ~60 minutes

## Learning Objectives

- Trace the fetch-decode-execute cycle through a single-cycle datapath.
- Derive control signals (RegDst, RegWrite, ALUSrc, MemRead, MemWrite, MemToReg, Branch, Jump, ALUOp) from an instruction opcode.
- Implement a register file, ALU, instruction memory, and data memory in Python.
- Explain why every instruction completes in exactly one clock cycle in this model.
- Identify datapath/control questions common on the 408 exam.

## The Problem

You have already seen gates, adders, multiplexers, and flip-flops.  Now you need to wire them together into something that can *run a program*.  A real CPU does three things in a loop:

1. **Fetch** the next instruction from memory using the program counter (PC).
2. **Decode** the instruction to decide which registers and immediate values it uses.
3. **Execute** by routing values through the ALU and memory and writing the result back.

The datapath is the hardware that moves data; the control unit is the combinational logic that tells each multiplexer and register when to move it.  In a **single-cycle** design, every instruction completes in one clock cycle, so the clock must be long enough for the slowest path.

## Concept

### The single-cycle datapath

A minimal MIPS-like datapath contains five components:

- **PC register:** holds the address of the current instruction.
- **Instruction memory (IMEM):** read-only memory indexed by PC.
- **Register file:** stores 32 general-purpose registers; has two read ports and one write port.
- **ALU:** performs arithmetic/logic operations.
- **Data memory (DMEM):** read/write memory used by load and store instructions.

```mermaid
flowchart LR
    PC[PC register] -->|address| IMEM[Instruction memory]
    IMEM -->|instruction| DEC[Control unit]
    IMEM -->|rs/rt/rd/imm| REG[Register file]
    REG -->|Read data 1| ALU
    REG -->|Read data 2| MUX1[MUX]
    IMEM -->|immediate| SIGN[Sign extend]
    SIGN --> MUX1
    MUX1 -->|ALU input B| ALU
    DEC -->|ALUOp| ALU
    ALU -->|result| DMEM
    ALU -->|zero| AND[AND gate]
    DEC -->|Branch| AND
    AND -->|PCSrc| MUX2[MUX]
    PC -->|PC+4| ADD1[Add PC+4]
    IMEM -->|offset| ADD2[Add branch target]
    ADD1 --> ADD2
    ADD2 --> MUX2
    ADD1 --> MUX2
    MUX2 -->|next PC| MUX3[MUX]
    IMEM -->|jump address| MUX3
    DEC -->|Jump| MUX3
    MUX3 --> PC
    DMEM -->|read data| MUX4[MUX]
    ALU -->|result| MUX4
    DEC -->|MemToReg| MUX4
    MUX4 -->|write data| REG
```

### Control signals

The control unit looks only at the opcode (the top 6 bits) and asserts the following signals:

| Instruction | RegDst | RegWrite | ALUSrc | MemRead | MemWrite | MemToReg | Branch | Jump | ALUOp |
|-------------|--------|----------|--------|---------|----------|----------|--------|------|-------|
| `add` (R-type) | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | `add` |
| `addi` | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | `add` |
| `lw` | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | `add` |
| `sw` | x | 0 | 1 | 0 | 1 | x | 0 | 0 | `add` |
| `beq` | x | 0 | 0 | 0 | 0 | x | 1 | 0 | `sub` |
| `j` | x | 0 | x | 0 | 0 | x | 0 | 1 | x |

The `RegDst` multiplexer chooses whether the write register is `rt` (I-type) or `rd` (R-type).  `ALUSrc` chooses whether the ALU's second input comes from the register file or the sign-extended immediate.  `MemToReg` chooses whether the value written back to the register file is the ALU result or the value loaded from data memory.

### Why single cycle?

In this simplified model, each instruction takes exactly one clock cycle.  The clock period is determined by the longest possible path through the datapath, typically a load instruction: IMEM read → register read → ALU → DMEM read → register write.  This is why real processors use pipelining and multi-cycle designs, which you will meet in the next lesson.

## Build It

Open `code/main.py`.  It implements a single-cycle MIPS-like CPU from scratch with three parts:

- `ALU`: performs `add`, `sub`, `and`, `or`, `slt` and sets a `zero` flag.
- `SingleCycleCPU`: contains the PC, register file, instruction memory, and data memory.
- `ControlUnit`: maps an opcode to the control signals in the table above.

The simulator executes one instruction per call to `step()`.  Each step performs fetch, decode, execute, memory access, and writeback in order, updating the PC at the end.

Key implementation details to study:

- Register `0` is hard-wired to zero; writes to it are ignored.
- Branch targets are computed as `PC + 4 + (sign_extended_offset * 4)`.
- Jump targets replace the lower 28 bits of `(PC + 4)`.
- The `ControlUnit` returns the signals as a plain dictionary so you can print and audit them.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/05-cpu-datapath-and-control/code
python3 main.py
```

The demo loads a small program that computes `1 + 2 + 3 + 4` in a loop and stores the result in data memory, then prints every cycle.

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try modifying the program in `main.py` to compute the factorial of 5 or to copy a block of memory from one address to another.  Watch how the control signals change for each instruction type.

## Complexity Analysis

For a single-cycle CPU, every instruction takes exactly one clock cycle, so CPI (cycles per instruction) is 1.  The total execution time for a program with `n` instructions is:

```text
T = n × clock_period
```

The clock period is bounded by the critical path through the datapath.  This makes single-cycle designs simple to reason about but inefficient in area and power: every component must be replicated or available for the worst-case instruction, and fast instructions still take the slow clock period.

## Exam Notes

- On the 408 exam, a common question shows a datapath diagram with one wire missing and asks which control signal or data value belongs there.  Trace the instruction type from left to right: PC → IMEM → register file → ALU → DMEM → register file.
- If an instruction writes to a register, `RegWrite` must be 1 and `RegDst`/`MemToReg` must be set correctly.  `add` uses `rd` and ALU result; `lw` uses `rt` and memory data; `addi` uses `rt` and ALU result.
- For `beq`, the ALU performs subtraction; the `zero` output is ANDed with `Branch` to select the branch target.
- For `j`, the jump address field is shifted left by 2 (multiplying by 4) and concatenated with the upper 4 bits of `PC + 4`.
- Single-cycle designs have CPI = 1 but a long clock period; pipelined designs have a shorter clock period but CPI ≥ 1 due to hazards.
