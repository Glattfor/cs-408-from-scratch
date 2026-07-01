# CPU Datapath and Control Cheat Sheet

## The single-cycle datapath

```mermaid
flowchart LR
    PC[PC register] -->|address| IMEM[Instruction memory]
    IMEM -->|instruction| CTRL[Control unit]
    IMEM -->|rs/rt/rd/imm| REG[Register file]
    REG -->|Read data 1| ALU
    REG -->|Read data 2| MUX1[MUX]
    IMEM -->|immediate| SIGN[Sign extend]
    SIGN --> MUX1
    MUX1 -->|ALU input B| ALU
    CTRL -->|ALUOp| ALU
    ALU -->|result| DMEM
    ALU -->|zero| AND[AND gate]
    CTRL -->|Branch| AND
    AND -->|PCSrc| MUX2[MUX]
    PC -->|PC+4| ADD1[Add PC+4]
    IMEM -->|offset| ADD2[Add branch target]
    ADD1 --> ADD2
    ADD2 --> MUX2
    ADD1 --> MUX2
    MUX2 -->|next PC| MUX3[MUX]
    IMEM -->|jump address| MUX3
    CTRL -->|Jump| MUX3
    MUX3 --> PC
    DMEM -->|read data| MUX4[MUX]
    ALU -->|result| MUX4
    CTRL -->|MemToReg| MUX4
    MUX4 -->|write data| REG
```

## Control signals by instruction

| Instruction | RegDst | RegWrite | ALUSrc | MemRead | MemWrite | MemToReg | Branch | Jump | ALUOp |
|-------------|--------|----------|--------|---------|----------|----------|--------|------|-------|
| `add` (R-type) | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | funct |
| `addi` | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | add |
| `lw` | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | add |
| `sw` | x | 0 | 1 | 0 | 1 | x | 0 | 0 | add |
| `beq` | x | 0 | 0 | 0 | 0 | x | 1 | 0 | sub |
| `bne` | x | 0 | 0 | 0 | 0 | x | 1 | 0 | sub |
| `j` | x | 0 | x | 0 | 0 | x | 0 | 1 | x |

## Datapath stage actions

| Stage | What happens |
|-------|--------------|
| Fetch | `PC` → instruction memory; compute `PC + 4`. |
| Decode | Read `rs`, `rt`; control unit asserts signals. |
| Execute | ALU operates on register data and/or sign-extended immediate. |
| Memory | Read or write data memory for `lw`/`sw`. |
| Writeback | Choose ALU result or memory data; write register if `RegWrite`. |
| Update PC | `PC + 4`, branch target, or jump target. |

## Key formulas

- Branch target: `PC + 4 + (sign_extended_offset × 4)`
- Jump target: replace lower 28 bits of `PC + 4` with `address × 4`
- Register `$0` is hard-wired to zero; writes are ignored.

## 408 exam traps

- `RegDst` = 1 for R-type (rd), 0 for I-type loads/immediates (rt).
- `MemToReg` = 1 only for `lw`; otherwise the ALU result is written back.
- `Branch` alone does not change the PC; the ALU `zero` output is also required.
- Single-cycle CPI = 1, but the clock period is set by the slowest instruction (`lw`).
- Pipelining is introduced to shorten the clock period, not to reduce CPI below 1.
