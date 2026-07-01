# Boolean Algebra and Logic Gates Cheat Sheet

## Gate truth tables

| a | b | AND `a·b` | OR `a+b` | XOR `a⊕b` | NAND `↑` | NOR `↓` |
|---|---|-----------|----------|-----------|----------|---------|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 |

NOT:

| a | ¬a |
|---|----|
| 0 | 1 |
| 1 | 0 |

## Key Boolean laws

- **Identity:** `A + 0 = A`, `A · 1 = A`
- **Null:** `A + 1 = 1`, `A · 0 = 0`
- **Idempotent:** `A + A = A`, `A · A = A`
- **Complement:** `A + ¬A = 1`, `A · ¬A = 0`
- **Commutative / associative / distributive** — same shapes as ordinary algebra
- **Absorption:** `A + A·B = A`, `A · (A + B) = A`
- **De Morgan:** `¬(A + B) = ¬A · ¬B`, `¬(A · B) = ¬A + ¬B`

## Operator precedence

1. NOT (`!`, `¬`)
2. AND (`·`, `&`)
3. OR (`+`, `|`) and XOR (`⊕`, `^`) — usually same level; always parenthesize mixed expressions.

## Useful equivalences

- `A ⊕ B = (A + B) · ¬(A · B)`
- `A ⊕ B = A·¬B + ¬A·B`
- NAND is universal: `¬A = A ↑ A`, `A · B = ¬(A ↑ B)`
- NOR is universal: `¬A = A ↓ A`, `A + B = ¬(A ↓ B)`

## Half-adder

| a | b | sum | carry |
|---|---|-----|-------|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

- **sum** = `a ⊕ b`
- **carry** = `a · b`

## 408 traps

- De Morgan: invert **every** input **and** swap the operator; do not drop the outer negation.
- NAND and NOR are complements of AND and OR, respectively, not the same as NOT.
- XOR is 1 when inputs **differ**; it is not satisfied by `a + b` alone.
- Truth tables must list all 2ⁿ rows in binary counting order to avoid missing a case.
- A half-adder has no carry-in; a full adder does.
- Mixed-operator expressions on exams should be fully parenthesized to remove ambiguity.
