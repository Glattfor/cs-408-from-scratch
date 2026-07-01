# Pipelining Cheat Sheet

## 5-stage RISC pipeline

```mermaid
flowchart LR
    IF["IF: fetch"] --> ID["ID: decode / read regs"]
    ID --> EX["EX: ALU / branch"]
    EX --> MEM["MEM: data memory"]
    MEM --> WB["WB: write reg"]
```

- Each stage takes one clock cycle in the simple model.
- Pipeline registers (`IF/ID`, `ID/EX`, `EX/MEM`, `MEM/WB`) hold intermediate results.

## Hazards and fixes

| Hazard | When it happens | Fix |
|--------|-----------------|-----|
| Structural | Two stages need the same hardware | Add resources (e.g., split caches) or stall |
| Data RAW | Consumer reads before producer writes | Forwarding; stall for load-use |
| Control | Branch direction unknown at fetch | Flush, predict, or delay slot |

## Forwarding sources

| Producer stage | Available for | Forward to |
|----------------|---------------|------------|
| EX/MEM (after EX) | ALU result | EX input of next instruction |
| MEM/WB (after MEM) | ALU result, LW data | EX input of next instruction |

- `LW` data is **not** available for forwarding from EX/MEM.
- `R0` is hard-wired to zero; never forward or write it.

## Load-use penalty

```text
LW  R1, 0(R0)
ADD R2, R1, R0   # must stall one cycle
```

The `ADD` needs `R1` at the start of its EX stage, but `LW` only produces `R1` at the end of its MEM stage.  Insert one bubble.

## Branch penalty

In a pipeline where `BEQ` resolves in EX:

- Taken branch: flush the next two instructions (in IF/ID and being fetched).
- Penalty = 2 cycles.
- Earlier branch resolution or prediction reduces the penalty.

## CPI formula

```text
CPI = total cycles / completed instructions
```

Ideal pipelined CPI ≈ 1.  Each stall or flush raises it.

## 408 exam traps

- Forwarding removes RAW stalls for ALU-ALU dependencies, **not** for load-use.
- A taken branch flushes instructions that entered the pipeline **after** the branch, not before.
- Structural hazards are solved with hardware, not code reordering.
- CPI questions: count instructions, stalls, and flushes explicitly from the trace.
