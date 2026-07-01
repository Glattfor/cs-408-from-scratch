# Nand2Tetris Overview

> Every digital computer is a tower of abstractions; Nand2Tetris shows that the bottom brick is just a NAND gate.

**Type:** Build
**Languages:** Python
**Prerequisites:** 02-boolean-algebra-and-logic-gates
**Time:** ~75 minutes

## Learning Objectives

- Explain why NAND is a universal gate and derive NOT, AND, and OR from it.
- Simulate basic logic gates in Python to mirror the Nand2Tetris HDL workflow.
- Read and write simple Nand2Tetris-style HDL chip definitions.
- Set up the official Nand2Tetris hardware simulator and locate Project 1.
- Map the Nand2Tetris chip hierarchy onto 408 computer-organization concepts.

## The Problem

The 408 computer-organization syllabus asks you to reason about logic gates, Boolean algebra, and the hardware/software interface.  Textbook truth tables are clear, but it is hard to believe that a processor, memory, and compiler all emerge from something as simple as a NAND gate.  Nand2Tetris closes that gap by having you build every layer yourself, starting from a single primitive.

The first milestone is Project 1: build a library of elementary logic gates using only NAND as the primitive.  Before opening the hardware simulator, we simulate the same construction in Python so the gate-level algebra is explicit and testable.

## Concept

### NAND as a universal primitive

A NAND gate outputs 0 only when both inputs are 1; otherwise it outputs 1.  Symbolically:

```text
NAND(a, b) = NOT(a AND b)
```

Because NAND can emulate NOT, AND, and OR, every combinational circuit can be built from NAND gates alone.  This is the central idea behind Nand2Tetris Project 1.

```mermaid
flowchart LR
    subgraph "NOT from NAND"
        A1[1] --> N1[NAND]
        A1 --> N1
        N1 --> O1[NOT 1 = 0]
    end
    subgraph "AND from NAND"
        A2[1] --> N2[NAND]
        B2[1] --> N2
        N2 --> N3[NAND as NOT]
        N3 --> O2[AND 1,1 = 1]
    end
    subgraph "OR from NAND"
        A3[0] --> NA[NAND as NOT]
        B3[0] --> NB[NAND as NOT]
        NA --> N4[NAND]
        NB --> N4
        N4 --> O3[OR 0,0 = 0]
    end
```

### Nand2Tetris HDL basics

Hardware Description Language (HDL) files in Nand2Tetris declare a `CHIP` name, input/output pins, and the `PARTS:` that wire them together.  A Python simulator lets us express the same wiring with function calls and assert the same truth tables.

```text
CHIP And {
    IN a, b;
    OUT out;

    PARTS:
    Nand(a=a, b=b, out=n);
    Not(in=n, out=out);
}
```

Each HDL part is a black box whose internal implementation has already been verified; the designer only cares about its interface.  This mirrors software modularity: compose small, well-tested components into larger ones.

## Build It

Open `code/main.py`.  It contains a tiny Python model of the Nand2Tetris gate library:

- `NAND` — the only primitive; validates inputs are `0` or `1`.
- `NOT`, `AND`, `OR`, `XOR` — derived from `NAND` using Boolean identities.
- `HalfAdder` — composes XOR and AND to produce `sum` and `carry`.
- A `print_setup_guide()` function that tells you how to obtain and run the official lab.

Key identities to verify while reading the code:

- `NOT(a) = NAND(a, a)`
- `AND(a, b) = NOT(NAND(a, b))`
- `OR(a, b) = NAND(NOT(a), NOT(b))`
- `XOR(a, b) = AND(NAND(a, NAND(a, b)), NAND(b, NAND(a, b)))`

## Use It

Run the local simulation:

```bash
cd phases/05-from-scratch-labs/01-nand2tetris-overview/code
python3 main.py
python3 -m unittest discover tests -v
```

Then set up the official Nand2Tetris tools:

1. Visit <https://www.nand2tetris.org/> and download the Nand2Tetris Software Suite.
2. Extract it and locate `HardwareSimulator.sh` (Linux/Mac) or `HardwareSimulator.bat` (Windows).
3. Open the `projects/01/` folder and read `README` for Project 1.
4. Implement the missing chips (`Not`, `And`, `Or`, `Xor`, `Mux`, `DMux`, etc.) in the provided `.hdl` files.
5. Test each chip by loading its `.hdl` and `.tst` files in the hardware simulator.

This Python lesson is a conceptual warm-up, not a replacement for the official HDL labs.  The simulator enforces pin-level wiring, which is the real skill Project 1 targets.

## Complexity Analysis

| Operation | Time | Space |
|-----------|------|-------|
| NAND evaluation | O(1) | O(1) |
| NOT / AND / OR / XOR | O(1) | O(1) |
| HalfAdder | O(1) | O(1) |

Every gate operates on a fixed number of bits, so there is no asymptotic scaling.  The practical cost is measured in gate count and propagation delay, not big-O.

## Exam Notes

- NAND, NOR, and NOT are universal gates; 408 may ask which gates can build any Boolean function alone.
- De Morgan's laws justify OR-from-NAND and AND-from-NOR transformations: `A OR B = NOT(NOT A AND NOT B)`.
- A half-adder has two outputs: `sum = A XOR B` and `carry = A AND B`.  A full-adder adds a third carry input.
- In HDL, internal wires are named explicitly; every output pin of every part must be connected.
- The Nand2Tetris project order mirrors the 408 CO pipeline: gates → combinational circuits → ALU → memory → CPU → assembler → VM → compiler → OS.
