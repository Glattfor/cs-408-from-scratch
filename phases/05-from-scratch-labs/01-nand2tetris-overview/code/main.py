"""
Nand2Tetris Overview — simulate NAND-based logic gates and print setup guide.

Lesson docs: phases/05-from-scratch-labs/01-nand2tetris-overview/docs/en.md
Official lab: https://www.nand2tetris.org/
"""

from __future__ import annotations


def _as_bit(value: int) -> int:
    """Validate that ``value`` is a Boolean bit (0 or 1)."""
    if value not in (0, 1):
        raise ValueError(f"logic gate inputs must be 0 or 1, got {value!r}")
    return value


def NAND(a: int, b: int) -> int:
    """Universal primitive: NAND(a, b) = NOT(a AND b)."""
    return 0 if (_as_bit(a) and _as_bit(b)) else 1


def NOT(a: int) -> int:
    """NOT built from NAND: NOT(a) = NAND(a, a)."""
    return NAND(a, a)


def AND(a: int, b: int) -> int:
    """AND built from NAND: AND(a, b) = NOT(NAND(a, b))."""
    return NOT(NAND(a, b))


def OR(a: int, b: int) -> int:
    """OR built from NAND: OR(a, b) = NAND(NOT(a), NOT(b))."""
    return NAND(NOT(a), NOT(b))


def XOR(a: int, b: int) -> int:
    """XOR built from NAND-only primitives.

    XOR(a, b) = (a NAND (a NAND b)) NAND (b NAND (a NAND b))
    """
    nab = NAND(a, b)
    left = NAND(a, nab)
    right = NAND(b, nab)
    return NAND(left, right)


class HalfAdder:
    """Add two single bits, producing a sum bit and a carry bit.

    This is the first multi-output chip in the Nand2Tetris Project 1 path.
    """

    @staticmethod
    def add(a: int, b: int) -> tuple[int, int]:
        """Return (sum, carry) for a + b."""
        return XOR(a, b), AND(a, b)


def truth_table(gate: str) -> list[tuple[int, int, int]]:
    """Return the four-row truth table for a 2-input gate by name."""
    ops = {"NAND": NAND, "AND": AND, "OR": OR, "XOR": XOR}
    if gate not in ops:
        raise ValueError(f"unknown gate {gate!r}; choose from {list(ops)}")
    op = ops[gate]
    return [(a, b, op(a, b)) for a in (0, 1) for b in (0, 1)]


def print_setup_guide() -> None:
    """Print instructions for obtaining and running the official Nand2Tetris lab."""
    guide = """
=== Nand2Tetris official lab setup guide ===

1. Visit https://www.nand2tetris.org/ and download the
   "Nand2Tetris Software Suite" for your platform.

2. Extract the archive. You should see folders such as:
      nand2tetris/
        tools/           <- Hardware Simulator
        projects/01/     <- Project 1: elementary logic gates

3. Run the hardware simulator:
      Linux/Mac:   sh tools/HardwareSimulator.sh
      Windows:     tools\HardwareSimulator.bat

4. In the simulator, open a chip from projects/01/, e.g.:
      File -> Load Chip -> And.hdl
      File -> Load Script -> And.tst
      then run the test script.

5. Implement each missing chip listed in projects/01/README.
   Start with Not, And, Or, Xor, Mux, and DMux.
   Every chip except the built-in NAND must be built from previously
   defined chips, just as this Python file builds gates from NAND.

6. When all Project 1 tests pass, move on to Project 2 (arithmetic logic)
   and beyond. The full course builds an entire general-purpose computer.

Note: this Python simulation is a learning aid. The official lab uses
HDL (Hardware Description Language) and a hardware simulator, which are
the skills the Nand2Tetris course is designed to teach.
"""
    print(guide.strip())


def _demo() -> None:
    print("=== NAND is universal (Python simulation) ===\n")

    for gate in ("NAND", "NOT", "AND", "OR", "XOR"):
        if gate == "NOT":
            print(f"{gate} gate:")
            for a in (0, 1):
                print(f"  {gate}({a}) = {NOT(a)}")
        else:
            print(f"{gate} gate truth table:")
            for a, b, out in truth_table(gate):  # type: ignore[arg-type]
                print(f"  {gate}({a}, {b}) = {out}")
        print()

    print("=== HalfAdder ===")
    for a in (0, 1):
        for b in (0, 1):
            s, c = HalfAdder.add(a, b)
            print(f"  {a} + {b}: sum={s}, carry={c}")
    print()

    print_setup_guide()


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
