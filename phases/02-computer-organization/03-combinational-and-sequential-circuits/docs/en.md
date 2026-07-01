# Combinational and Sequential Circuits

> From raw gates to memory: build adders, multiplexers, decoders, flip-flops, registers, and a finite-state machine in Python.

**Type:** Build
**Languages:** Python
**Prerequisites:** 01-number-systems-and-representation, 02-boolean-algebra-and-logic-gates
**Time:** ~60 minutes

## Learning Objectives

- Implement half adders, full adders, and ripple-carry adders using only logic-gate primitives.
- Explain why multiplexers and decoders are universal selectors and min-term generators.
- Contrast combinational circuits (output = f(inputs)) with sequential circuits (output = f(inputs, state)).
- Simulate a D flip-flop, a parallel-load register, and a simple finite-state machine.
- Map circuit behavior to 408 exam questions involving truth tables, timing, and state diagrams.

## The Problem

A CPU is not one giant equation — it is built from small, reusable blocks. Some blocks, like adders and multiplexers, produce a result the instant their inputs settle. Others, like registers and counters, need a clock edge to remember what happened last.

If you cannot trace how a 1-bit full adder chains into a 16-bit adder, or how a D flip-flop stores a bit on a clock edge, exam questions about datapaths, control units, and hazards become memorization rather than reasoning. This lesson builds the blocks from scratch and shows how they connect.

## Concept

### Combinational vs sequential

A **combinational** circuit has no memory: its outputs are a pure function of its current inputs. A **sequential** circuit has state, and its outputs depend on both the current inputs and the stored state. State is updated on a clock edge.

```mermaid
flowchart LR
    subgraph "Combinational"
        A[Inputs] --> C[Logic gates] --> O[Outputs]
    end
    subgraph "Sequential"
        D[Inputs] --> L[Next-state logic] --> R[State register]
        R --> Q[Output logic]
        R -. clock edge .-> R
    end
```

### Half adder and full adder

A half adder adds two 1-bit inputs and produces a sum and a carry. A full adder adds three 1-bit inputs (including a carry-in) and produces a sum and a carry-out. Full adders chain together to form a ripple-carry adder.

```mermaid
flowchart LR
    A[A] --> XOR1[XOR]
    B[B] --> XOR1
    XOR1 --> S[Sum]
    A --> AND1[AND]
    B --> AND1
    AND1 --> C[Carry]
```

```mermaid
flowchart LR
    A[A] --> XOR1[XOR]
    B[B] --> XOR1
    XOR1 --> XOR2[XOR]
    Cin[Carry in] --> XOR2
    XOR2 --> S[Sum]
    A --> AND1[AND]
    B --> AND1
    XOR1 --> AND2[AND]
    Cin --> AND2
    AND1 --> OR[OR]
    AND2 --> OR
    OR --> Cout[Carry out]
```

### Multiplexer and decoder

A **2-to-1 multiplexer** routes one of two data inputs to a single output based on a select line. A **2-to-4 decoder** takes two input bits and asserts exactly one of four outputs.

```mermaid
flowchart LR
    D0[D0] --> MUX[MUX]
    D1[D1] --> MUX
    S[S] --> MUX
    MUX --> Y[Y]
```

```mermaid
flowchart LR
    S0[S0] --> DEC[Decoder]
    S1[S1] --> DEC
    DEC --> Y0[Y0]
    DEC --> Y1[Y1]
    DEC --> Y2[Y2]
    DEC --> Y3[Y3]
```

### Flip-flops, registers, and FSMs

A **D flip-flop** samples its D input on a clock edge and stores it at Q. A **register** is a row of flip-flops that loads an n-bit value in parallel. Connecting combinational next-state logic to a register creates a **finite-state machine (FSM)**.

```mermaid
flowchart LR
    D[D] --> FF[D flip-flop]
    CLK[Clock edge] --> FF
    FF --> Q[Q]
    FF --> Qn[Q']
```

```mermaid
flowchart LR
    S0["S0 (last=0)"]
    S1["S1 (last=1)"]
    S0 -->|in=1| S1
    S1 -->|in=1| S1
    S0 -->|in=0| S0
    S1 -->|in=0| S0
    S1 -.->|out=1| O["detect '11'"]
```

## Build It

Open `code/main.py`. It contains:

- **Logic gates:** `and_gate`, `or_gate`, `not_gate`, `xor_gate` with bit validation.
- **Combinational blocks:** `half_adder`, `full_adder`, `ripple_carry_adder`, `mux2to1`, `decoder2to4`.
- **Sequential blocks:** `DFlipFlop`, `Register`, `SequenceDetector`.

Key implementation details to study:

- **Ripple-carry adder:** chains full adders from least-significant bit to most-significant bit. The final carry is exposed separately.
- **Multiplexer equation:** `Y = (D0 & ~S) | (D1 & S)`.
- **Decoder equation:** output `i` is 1 exactly when the input bits encode `i`.
- **D flip-flop:** the `clock(d)` call models one positive edge; the new Q becomes the old D.
- **Register hold:** when `load=0`, the register feeds its own outputs back as the next D inputs.
- **FSM:** the sequence detector stores the previous input bit as its only state bit.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/03-combinational-and-sequential-circuits/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try these 408-style exercises:

1. **Adder sizing:** How many full adders are needed to build a 32-bit ripple-carry adder? What is the gate-delay of the critical path?
2. **Mux logic:** Write the Boolean expression for a 2-to-1 MUX and verify it against the truth table printed by the demo.
3. **Decoder expansion:** Show how to build a 3-to-8 decoder from two 2-to-4 decoders and one NOT gate.
4. **FSM design:** Modify `SequenceDetector` to detect the non-overlapping pattern `101` instead of overlapping `11`.

## Complexity Analysis

| Circuit | Area | Delay per operation |
|---------|------|---------------------|
| Half adder | 2 gates | 1 gate delay |
| Full adder | ~5 gates | 2 gate delays |
| n-bit ripple-carry adder | O(n) gates | O(n) gate delays (carry chain) |
| 2-to-1 multiplexer | 3 gates | 1–2 gate delays |
| 2-to-4 decoder | 4 ANDs + 2 NOTs | 2 gate delays |
| n-bit register | n flip-flops | 1 clock edge |
| FSM with k states | O(log k) flip-flops + next-state logic | 1 clock edge per input bit |

Sequential circuits are measured in **clock cycles**, not asymptotic time. The clock period must be longer than the longest combinational path between registers plus setup time.

## Exam Notes

- **Little-endian bit ordering:** In this lesson index 0 is the LSB. 408 problems may show MSB on the left; translate carefully before indexing.
- **Half vs full adder:** A half adder has no carry-in. Chaining only full adders avoids losing the first carry.
- **Ripple-carry delay:** The worst-case path is the carry propagating through every full adder, so an n-bit adder has roughly O(n) gate delay. Carry-lookahead adders reduce this to O(log n) at the cost of more area.
- **MUX select convention:** Always check whether `S=0` selects the top or bottom input in a diagram; the function is the same, but the labels can flip.
- **Decoder outputs:** A 2-to-4 decoder produces exactly one `1` and three `0`s. The asserted output is the min-term selected by the inputs.
- **Synchronous design:** D flip-flops update only on the clock edge. Combinational logic between registers must settle before the next edge.
- **FSM traps:**
  - Overlapping patterns reuse suffixes as prefixes; non-overlapping patterns reset after a match.
  - A Mealy machine produces output on a transition; a Moore machine produces output from the state itself.
  - The number of flip-flops needed is `ceil(log2(number of states))`, not the number of states.
