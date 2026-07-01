# Combinational and Sequential Circuits Cheat Sheet

## Core distinction

| Type | Has memory? | Output depends on | Examples |
|------|-------------|-------------------|----------|
| Combinational | No | Current inputs only | adders, mux, decoder, ALU |
| Sequential | Yes | Inputs + stored state | flip-flops, registers, counters, FSMs |

## Adders

```text
Half adder:       Full adder:
Sum  = A ⊕ B      Sum  = A ⊕ B ⊕ Cin
Carry = A · B     Cout = A·B + Cin·(A ⊕ B)
```

- Ripple-carry adder: chain n full adders, LSB to MSB.
- Critical path: carry propagates through all n stages → **O(n)** gate delay.
- A half adder is only the first stage; every other stage needs a full adder.

## Multiplexer

2-to-1 MUX equation:

```text
Y = (D0 · ~S) + (D1 · S)
```

- `S=0` selects `D0`; `S=1` selects `D1`.
- An n-bit-wide 2-to-1 MUX is just n 1-bit MUXes sharing the same select line.

## Decoder

2-to-4 decoder: one-hot output.

| S1 | S0 | Y3 | Y2 | Y1 | Y0 |
|----|----|----|----|----|----|
| 0  | 0  | 0  | 0  | 0  | 1  |
| 0  | 1  | 0  | 0  | 1  | 0  |
| 1  | 0  | 0  | 1  | 0  | 0  |
| 1  | 1  | 1  | 0  | 0  | 0  |

- A decoder generates all min-terms of its inputs.
- Combine a decoder with an OR gate to implement any combinational function.

## Flip-flops and registers

- **D flip-flop:** `Q` updates to `D` only on the active clock edge.
- **Register:** n D flip-flops in parallel; `load=1` captures input, `load=0` holds value.
- **Setup time / hold time:** input must be stable around the clock edge.

## Finite-state machines

- **States:** count them first; flip-flops needed = `ceil(log2(states))`.
- **Moore:** output depends only on state.
- **Mealy:** output depends on state and inputs.
- **Overlapping** patterns reuse suffixes as prefixes; **non-overlapping** patterns reset after a match.

## 408 traps

1. **Bit order:** index 0 may be LSB or MSB depending on the problem; re-draw before indexing.
2. **Adder delays:** ripple-carry is O(n); carry-lookahead is O(log n) but costs more gates.
3. **Decoder vs demux:** a decoder asserts one output; a demultiplexer routes one input to one of many outputs.
4. **Latch vs flip-flop:** a latch is level-sensitive; a flip-flop is edge-triggered. Exam questions usually mean flip-flops unless stated otherwise.
5. **FSM minimization:** always check whether two states produce the same outputs and transitions; merge if possible.
