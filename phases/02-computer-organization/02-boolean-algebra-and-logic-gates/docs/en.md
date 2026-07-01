# Boolean Algebra and Logic Gates

> Every digital circuit is built from switches that obey a handful of simple rules; master the rules and the switches stop being magic.

**Type:** Build
**Languages:** Python
**Prerequisites:** Number Systems and Representation
**Time:** ~50 minutes

## Learning Objectives

- Construct truth tables for AND, OR, NOT, XOR, NAND, and NOR gates.
- Apply Boolean algebra laws (identity, null, idempotent, complement, commutative, associative, distributive, absorption, De Morgan) to simplify expressions.
- Evaluate and compare Boolean expressions with a from-scratch parser.
- Recognize how basic gates combine into a half-adder.
- Spot common 408 traps involving De Morgan's laws and operator precedence.

## The Problem

A CPU contains billions of transistors, yet each transistor at any moment is essentially an on/off switch.  We need a compact notation to describe what a collection of switches should produce for every possible combination of inputs, and a set of laws to rewrite those descriptions into cheaper, faster circuits.  Boolean algebra and logic gates give us that notation.

## Concept

### Logic gates

A logic gate takes one or more binary inputs (0/1) and produces a binary output.  The six gates in the 408 core are:

| Gate | Symbol | Expression | Output is 1 when... |
|---|---|---|---|
| NOT | `¬A` or `!A` | `NOT(A)` | input is 0 |
| AND | `A · B` or `A & B` | `A AND B` | both inputs are 1 |
| OR | `A + B` or `A \| B` | `A OR B` | at least one input is 1 |
| XOR | `A ⊕ B` or `A ^ B` | `A XOR B` | inputs differ |
| NAND | `A ↑ B` | `NOT(A AND B)` | at least one input is 0 |
| NOR | `A ↓ B` | `NOT(A OR B)` | both inputs are 0 |

```mermaid
flowchart LR
    subgraph "Two-input gates"
        A[A] --> AND[AND]
        B[B] --> AND
        AND --> Y1[Y]
        A --> OR[OR]
        B --> OR
        OR --> Y2[Y]
        A --> XOR[XOR]
        B --> XOR
        XOR --> Y3[Y]
        A --> NAND[NAND]
        B --> NAND
        NAND --> Y4[Y]
        A --> NOR[NOR]
        B --> NOR
        NOR --> Y5[Y]
    end
    subgraph "NOT"
        C[A] --> NOT[NOT]
        NOT --> Y6[¬A]
    end
```

### Truth tables

A truth table lists every input combination and the resulting output.  For two inputs there are 2² = 4 rows; for n inputs there are 2ⁿ rows.

### Boolean laws

- **Identity:** `A + 0 = A`, `A · 1 = A`
- **Null:** `A + 1 = 1`, `A · 0 = 0`
- **Idempotent:** `A + A = A`, `A · A = A`
- **Complement:** `A + ¬A = 1`, `A · ¬A = 0`
- **Commutative, associative, distributive** (same shape as ordinary algebra)
- **Absorption:** `A + A·B = A`, `A · (A + B) = A`
- **De Morgan:** `¬(A + B) = ¬A · ¬B`, `¬(A · B) = ¬A + ¬B`

### From gates to a half-adder

A half-adder adds two single bits.  Its sum is `A XOR B` and its carry is `A AND B`.

```mermaid
flowchart LR
    A[A] --> XOR[XOR]
    B[B] --> XOR
    XOR --> S[Sum]
    A --> AND2[AND]
    B --> AND2
    AND2 --> C[Carry]
```

## Build It

Open `code/main.py`.  The core pieces are:

- Primitive gate functions for NOT, AND, OR, XOR, NAND, NOR.
- A `BooleanExpression` parser/evaluator that accepts variables, the operators `! & | ^`, and function-style calls `nand(a,b)` / `nor(a,b)`.
- A truth-table generator that enumerates all input combinations.
- A half-adder built from XOR and AND.
- A verifier that checks two expressions are equivalent by comparing truth tables.

Study the parser to see how operator precedence (`!` > `&` > `^` > `|`) matches the standard Boolean hierarchy.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/02-boolean-algebra-and-logic-gates/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try these 408-style questions with the expression engine:

1. Is `!(a | b)` equivalent to `!a & !b`? (De Morgan)
2. Is `a ^ b` equivalent to `(a | b) & !(a & b)`?
3. Build a truth table for the carry output of a full adder: `(a & b) | (b & c) | (a & c)`.

## Complexity Analysis

| Task | Cost |
|---|---|
| Evaluating a Boolean expression | O(length of expression) |
| Generating a truth table for n variables | O(2ⁿ · length) |
| Comparing two expressions for equivalence | O(2ⁿ · (L₁ + L₂)) |

The exponential cost is inherent: a function of n Boolean variables has 2ⁿ rows.

## Exam Notes

- NAND and NOR are **universal** gates: any Boolean function can be built from NAND-only or NOR-only circuits.
- De Morgan's laws swap AND/OR and invert each input plus the whole expression.  A common 408 trap is forgetting the final outer negation or leaving one input un-inverted.
- Operator precedence in Boolean algebra: NOT highest, then AND, then OR (XOR usually has the same precedence as OR unless stated otherwise).  Always parenthesize mixed expressions on the exam.
- In truth-table questions, enumerate inputs in binary counting order (00, 01, 10, 11) so you do not miss a row.
- A half-adder has no carry input; a full adder does.  The 408 exam may ask you to derive the sum/carry Boolean expressions from a given truth table.
