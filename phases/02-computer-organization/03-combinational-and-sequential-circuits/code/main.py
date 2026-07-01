"""
Combinational and Sequential Circuits — logic-gate primitives, adders,
multiplexers, decoders, D flip-flops, registers, and a simple FSM.

Lesson docs: phases/02-computer-organization/03-combinational-and-sequential-circuits/docs/en.md
"""

from __future__ import annotations

from typing import Iterable


class BitError(ValueError):
    """Raised when a value is not a valid logic bit (0 or 1)."""


def _bit(x: int) -> int:
    """Validate and return a logic bit."""
    if x not in (0, 1):
        raise BitError(f"expected 0 or 1, got {x!r}")
    return x


def and_gate(a: int, b: int) -> int:
    return _bit(a) & _bit(b)


def or_gate(a: int, b: int) -> int:
    return _bit(a) | _bit(b)


def not_gate(a: int) -> int:
    return 1 - _bit(a)


def xor_gate(a: int, b: int) -> int:
    return _bit(a) ^ _bit(b)


# ---------------------------------------------------------------------------
# Combinational building blocks
# ---------------------------------------------------------------------------

def half_adder(a: int, b: int) -> tuple[int, int]:
    """Return (sum, carry_out) for a 1-bit half adder."""
    a, b = _bit(a), _bit(b)
    return xor_gate(a, b), and_gate(a, b)


def full_adder(a: int, b: int, cin: int) -> tuple[int, int]:
    """Return (sum, carry_out) for a 1-bit full adder."""
    a, b, cin = _bit(a), _bit(b), _bit(cin)
    sum_ = a ^ b ^ cin
    cout = (a & b) | (cin & (a ^ b))
    return sum_, cout


def ripple_carry_adder(a: Iterable[int], b: Iterable[int]) -> tuple[list[int], int]:
    """Add two little-endian bit vectors and return (sum_bits, final_carry).

    Index 0 is the least-significant bit.  The returned sum has the same
    width as the longer operand; the final carry is exposed separately.
    """
    a_bits = [_bit(x) for x in a]
    b_bits = [_bit(x) for x in b]
    n = max(len(a_bits), len(b_bits))
    a_bits += [0] * (n - len(a_bits))
    b_bits += [0] * (n - len(b_bits))

    carry = 0
    sums: list[int] = []
    for i in range(n):
        s, carry = full_adder(a_bits[i], b_bits[i], carry)
        sums.append(s)
    return sums, carry


def mux2to1(s: int, d0: int, d1: int) -> int:
    """2-to-1 multiplexer: select d0 when s==0, d1 when s==1."""
    s, d0, d1 = _bit(s), _bit(d0), _bit(d1)
    return d0 if s == 0 else d1


def decoder2to4(s1: int, s0: int) -> list[int]:
    """2-to-4 decoder with one-hot output [y0, y1, y2, y3]."""
    s1, s0 = _bit(s1), _bit(s0)
    index = (s1 << 1) | s0
    return [1 if i == index else 0 for i in range(4)]


# ---------------------------------------------------------------------------
# Sequential building blocks
# ---------------------------------------------------------------------------

class DFlipFlop:
    """Positive-edge-triggered D flip-flop implemented as a stateful unit.

    The ``clock`` method captures the input and updates the stored Q value.
    In real hardware the capture happens on a clock edge; here we model one
    edge per call.
    """

    def __init__(self, initial: int = 0) -> None:
        self._q = _bit(initial)

    @property
    def q(self) -> int:
        return self._q

    def reset(self) -> None:
        self._q = 0

    def clock(self, d: int) -> int:
        self._q = _bit(d)
        return self._q

    def __repr__(self) -> str:
        return f"DFlipFlop(Q={self._q})"


class Register:
    """Parallel-load n-bit register built from D flip-flops."""

    def __init__(self, width: int) -> None:
        if width <= 0:
            raise ValueError("register width must be positive")
        self._width = width
        self._bits = [DFlipFlop(0) for _ in range(width)]

    @property
    def width(self) -> int:
        return self._width

    @property
    def value(self) -> list[int]:
        return [ff.q for ff in self._bits]

    def reset(self) -> None:
        for ff in self._bits:
            ff.reset()

    def clock(self, inputs: Iterable[int], load: int = 1) -> list[int]:
        """Capture inputs when load==1; otherwise hold current value."""
        load = _bit(load)
        ins = [_bit(x) for x in inputs]
        if len(ins) != self._width:
            raise ValueError(f"expected {self._width} input bits, got {len(ins)}")
        next_values = ins if load == 1 else self.value
        for ff, d in zip(self._bits, next_values):
            ff.clock(d)
        return self.value

    def __repr__(self) -> str:
        bits = "".join(str(q) for q in self.value)
        return f"Register({self._width}'b{bits})"


class SequenceDetector:
    """Overlapping '11' sequence detector modeled as a Moore/Mealy FSM.

    State encodes the value of the previous input bit.  Output is 1 only
    when the current input and the previous input are both 1.
    """

    def __init__(self) -> None:
        self._state = 0

    def reset(self) -> None:
        self._state = 0

    def tick(self, bit: int) -> int:
        bit = _bit(bit)
        output = bit & self._state
        self._state = bit
        return output

    @property
    def state(self) -> int:
        return self._state


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    print("=== Gate truth tables ===")
    for a in (0, 1):
        for b in (0, 1):
            print(
                f"a={a} b={b} | "
                f"AND={and_gate(a,b)} OR={or_gate(a,b)} XOR={xor_gate(a,b)}"
            )

    print("\n=== Half adder ===")
    for a in (0, 1):
        for b in (0, 1):
            s, c = half_adder(a, b)
            print(f"{a}+{b} -> sum={s}, carry={c}")

    print("\n=== Full adder ===")
    for a in (0, 1):
        for b in (0, 1):
            for cin in (0, 1):
                s, c = full_adder(a, b, cin)
                print(f"a={a} b={b} cin={cin} -> sum={s}, cout={c}")

    print("\n=== 4-bit ripple-carry adder (3 + 5) ===")
    a = [1, 1, 0, 0]  # 3 in little-endian
    b = [1, 0, 1, 0]  # 5 in little-endian
    sums, cout = ripple_carry_adder(a, b)
    total = sum(bit << i for i, bit in enumerate(sums)) + (cout << len(sums))
    print(f"a={list(reversed(a))}, b={list(reversed(b))}")
    print(f"sum={list(reversed(sums))}, carry_out={cout}, decimal={total}")

    print("\n=== 2-to-1 multiplexer ===")
    for s in (0, 1):
        for d0 in (0, 1):
            for d1 in (0, 1):
                print(f"s={s} d0={d0} d1={d1} -> y={mux2to1(s, d0, d1)}")

    print("\n=== 2-to-4 decoder ===")
    for s1 in (0, 1):
        for s0 in (0, 1):
            print(f"s1={s1} s0={s0} -> y={decoder2to4(s1, s0)}")

    print("\n=== D flip-flop sequence ===")
    ff = DFlipFlop(0)
    for d in (0, 1, 1, 0, 1):
        ff.clock(d)
        print(f"D={d} -> Q={ff.q}")

    print("\n=== 4-bit register (load on/off) ===")
    reg = Register(4)
    print(f"initial: {reg}")
    reg.clock([1, 0, 1, 0])
    print(f"load 1010: {reg}")
    reg.clock([1, 1, 1, 1], load=0)
    print(f"load disabled: {reg}")
    reg.clock([0, 0, 1, 1])
    print(f"load 0011: {reg}")

    print("\n=== FSM: overlapping '11' detector ===")
    fsm = SequenceDetector()
    stream = [0, 1, 1, 0, 1, 1, 1, 0]
    outputs = []
    for bit in stream:
        outputs.append(fsm.tick(bit))
    print(f"input:  {stream}")
    print(f"output: {outputs}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
