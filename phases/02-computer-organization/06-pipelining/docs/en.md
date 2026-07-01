# Pipelining

> Overlap the fetch, decode, execute, memory, and write-back of consecutive instructions to push CPI toward 1 — then clean up the hazards that overlap creates.

**Type:** Build
**Languages:** Python
**Prerequisites:** 05-cpu-datapath-and-control
**Time:** ~75 minutes

## Learning Objectives

- Trace an instruction through the classic 5-stage RISC pipeline (IF, ID, EX, MEM, WB).
- Detect and classify structural, data, and control hazards.
- Implement forwarding (bypassing) to eliminate RAW hazards when the data is already available.
- Insert pipeline stalls (bubbles) for hazards that forwarding cannot resolve, especially the load-use case.
- Flush speculative instructions after a taken branch and relate the penalty to 408-style timing questions.

## The Problem

A single-cycle CPU executes one instruction from start to finish every clock cycle.  The clock period must be long enough for the slowest path — fetch, decode, ALU, memory, and write-back combined — so most of the hardware sits idle most of the time.

Pipelining splits execution into stages and lets multiple instructions occupy different stages simultaneously.  In the ideal case throughput rises to one instruction per cycle, but the split introduces three problems:

1. **Structural hazards** — two instructions need the same hardware at the same time.
2. **Data hazards** — an instruction needs a result that a previous instruction has not yet produced.
3. **Control hazards** — the processor does not yet know whether a branch is taken, so it has already fetched the wrong next instructions.

## Concept

### The 5-stage RISC pipeline

```mermaid
flowchart LR
    IF["IF<br/>fetch instruction"] --> ID["ID<br/>decode & read regs"]
    ID --> EX["EX<br/>ALU / branch"]
    EX --> MEM["MEM<br/>data memory"]
    MEM --> WB["WB<br/>write register"]
```

At any clock edge, each stage passes its result to the next stage through a pipeline register.  With the pipeline full, five instructions are in flight at once.

### Hazards

| Type | Cause | Typical fix |
|------|-------|-------------|
| Structural | Resource conflict (e.g., one memory port) | Duplicate resources, stall one stage |
| Data (RAW) | Instruction reads a register before an earlier instruction writes it | Forwarding, stalls for load-use |
| Control | Branch direction known late in the pipeline | Flush, predict, delay slot |

**Read-After-Write (RAW)** is the data hazard that matters most in a classic in-order pipeline.  Consider:

```text
ADD R1, R2, R3
SUB R4, R1, R5
```

`SUB` reads `R1` in its decode stage, but `ADD` does not write `R1` until its write-back stage.  Without intervention `SUB` would read the stale value.

### Forwarding

The value produced by `ADD` is available earlier than write-back:

- After the EX stage, the ALU result sits in the EX/MEM pipeline register.
- After the MEM stage, the result sits in the MEM/WB pipeline register.

A **forwarding unit** routes these values directly to the EX-stage inputs of later instructions instead of waiting for the register file.

```mermaid
flowchart LR
    subgraph "ADD in pipeline"
        AID["ID"] --> AEX["EX: R1=R2+R3"]
        AEX --> AMEM["MEM"]
        AMEM --> AWB["WB: write R1"]
    end
    subgraph "SUB needs R1"
        SID["ID: read R1"] --> SEX["EX"]
    end
    AEX -->|forward| SEX
    AMEM -->|forward| SEX
```

Forwarding eliminates most RAW stalls, but it cannot eliminate the **load-use** hazard.  A `LW` instruction does not have the loaded data until the end of the MEM stage, so the instruction immediately after it cannot use that value in its own EX stage.  That case still needs a one-cycle stall.

### Control hazards and flushes

A `BEQ` instruction resolves in the EX stage.  By that time the next two sequential instructions have already been fetched.  If the branch is taken, those speculative instructions must be discarded — **flushed** — and fetching continues from the branch target.

```mermaid
flowchart LR
    B["BEQ (in EX)"] -->|taken| F["flush IF/ID & ID/EX"]
    F --> T["fetch target"]
```

A taken branch therefore costs a two-cycle penalty in this simple design.

## Build It

Open `code/main.py`.  It implements a cycle-accurate Python model of the 5-stage pipeline:

- `Instruction` and helper constructors (`ADD`, `SUB`, `LW`, `SW`, `BEQ`, `HALT`) describe a tiny MIPS-like ISA.
- `PipelineSimulator` keeps the register file, data memory, program counter, and four pipeline registers (`if_id`, `id_ex`, `ex_mem`, `mem_wb`).
- Each `cycle()` calls `_fetch_stage`, `_decode_stage`, `_execute_stage`, `_memory_stage`, and `_writeback_stage` in turn.
- `_read_reg_with_forward` checks EX/MEM and MEM/WB for a newer value before falling back to the register file.
- `_decode_stage` detects the load-use hazard and requests a stall.
- `_execute_stage` resolves `BEQ`; the main loop flushes the two speculatively fetched instructions when the branch is taken.

Study the simulator to see how forwarding paths, stalls, and flushes appear as concrete counters: `stalls`, `flushes`, and `cycles`.

## Use It

Run the built-in demo:

```bash
cd phases/02-computer-organization/06-pipelining/code
python3 main.py
```

The demo loads a program that exercises forwarding, a load-use stall, and a taken branch flush.  Inspect the printed cycle log and the final register/memory state, then connect the counters back to the formulas below.

Run the tests:

```bash
python3 -m unittest discover tests -v
```

Try modifying the demo program:

- Replace `BEQ R4, R2, +2` with `BEQ R4, R0, +2` so the branch is not taken and watch `flushes` stay at zero.
- Move `ADD R6, R5, R2` one instruction farther from `LW R5, 2(R0)` so the load-use stall disappears.
- Add two back-to-back `LW` instructions and count how many stalls appear.

## Complexity Analysis

| Metric | Ideal pipeline | With stalls/flushes |
|--------|--------------|---------------------|
| CPI | 1 | 1 + (stalls + flushes) / instructions |
| Clock period | longest stage delay | longest stage delay |
| Throughput | 1 instruction / cycle | < 1 when hazards appear |

For an `n`-instruction program on a `k`-stage pipeline, the ideal execution time is `k + n - 1` cycles.  Each stall or flush adds one cycle.

## Exam Notes

- **CPI calculation** is a favorite 408 question.  Count the number of instructions, stalls, and flushes, then compute `CPI = cycles / instructions`.
- **Load-use penalty** is exactly one stall in the classic 5-stage design because `LW` data is ready only at the end of MEM, and the dependent instruction needs it at the start of EX.
- **Branch penalty** is two cycles when the branch resolves in EX and there is no branch prediction.  Earlier resolution (ID-stage branch) or prediction reduces the penalty.
- **Forwarding does not help** when the producing instruction is `LW` and the consuming instruction is immediately after it; that case still stalls.
- A **structural hazard** is solved by adding hardware (e.g., separate instruction and data caches) or by stalling; data and control hazards are solved by forwarding, stalling, and flushing.
