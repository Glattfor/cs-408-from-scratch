"""Tests for combinational and sequential circuit simulations."""

import unittest

from main import (
    BitError,
    DFlipFlop,
    Register,
    SequenceDetector,
    and_gate,
    decoder2to4,
    full_adder,
    half_adder,
    mux2to1,
    not_gate,
    or_gate,
    ripple_carry_adder,
    xor_gate,
)


class TestLogicGates(unittest.TestCase):
    def test_and_gate_truth_table(self) -> None:
        self.assertEqual(and_gate(0, 0), 0)
        self.assertEqual(and_gate(0, 1), 0)
        self.assertEqual(and_gate(1, 0), 0)
        self.assertEqual(and_gate(1, 1), 1)

    def test_or_not_xor_gates(self) -> None:
        self.assertEqual(or_gate(0, 1), 1)
        self.assertEqual(or_gate(0, 0), 0)
        self.assertEqual(not_gate(0), 1)
        self.assertEqual(not_gate(1), 0)
        self.assertEqual(xor_gate(1, 1), 0)
        self.assertEqual(xor_gate(1, 0), 1)

    def test_invalid_bits_raise(self) -> None:
        for gate in (and_gate, or_gate, xor_gate):
            with self.subTest(gate=gate.__name__):
                with self.assertRaises(BitError):
                    gate(0, 2)
        with self.assertRaises(BitError):
            not_gate(-1)


class TestAdders(unittest.TestCase):
    def test_half_adder(self) -> None:
        cases = [
            ((0, 0), (0, 0)),
            ((0, 1), (1, 0)),
            ((1, 0), (1, 0)),
            ((1, 1), (0, 1)),
        ]
        for inputs, expected in cases:
            self.assertEqual(half_adder(*inputs), expected)

    def test_full_adder(self) -> None:
        # (a, b, cin) -> (sum, cout)
        cases = {
            (0, 0, 0): (0, 0),
            (0, 0, 1): (1, 0),
            (0, 1, 0): (1, 0),
            (0, 1, 1): (0, 1),
            (1, 0, 0): (1, 0),
            (1, 0, 1): (0, 1),
            (1, 1, 0): (0, 1),
            (1, 1, 1): (1, 1),
        }
        for inputs, expected in cases.items():
            self.assertEqual(full_adder(*inputs), expected)

    def test_ripple_carry_adder(self) -> None:
        # Add two 4-bit numbers; verify against Python integers.
        for a_val in range(16):
            for b_val in range(16):
                a_bits = [(a_val >> i) & 1 for i in range(4)]
                b_bits = [(b_val >> i) & 1 for i in range(4)]
                sums, cout = ripple_carry_adder(a_bits, b_bits)
                result = sum(bit << i for i, bit in enumerate(sums)) | (cout << 4)
                self.assertEqual(result, a_val + b_val, f"{a_val}+{b_val}")

    def test_ripple_carry_adder_pads_shorter_operand(self) -> None:
        sums, cout = ripple_carry_adder([1], [1, 1])  # 1 + 3 = 4
        self.assertEqual(sums, [0, 0])  # width matches longer operand
        self.assertEqual(cout, 1)


class TestMuxDecoder(unittest.TestCase):
    def test_mux2to1(self) -> None:
        self.assertEqual(mux2to1(0, 0, 1), 0)
        self.assertEqual(mux2to1(0, 1, 0), 1)
        self.assertEqual(mux2to1(1, 0, 1), 1)
        self.assertEqual(mux2to1(1, 1, 0), 0)

    def test_decoder2to4(self) -> None:
        self.assertEqual(decoder2to4(0, 0), [1, 0, 0, 0])
        self.assertEqual(decoder2to4(0, 1), [0, 1, 0, 0])
        self.assertEqual(decoder2to4(1, 0), [0, 0, 1, 0])
        self.assertEqual(decoder2to4(1, 1), [0, 0, 0, 1])


class TestSequential(unittest.TestCase):
    def test_d_flip_flop(self) -> None:
        ff = DFlipFlop(0)
        self.assertEqual(ff.q, 0)
        ff.clock(1)
        self.assertEqual(ff.q, 1)
        ff.clock(0)
        self.assertEqual(ff.q, 0)
        ff.reset()
        self.assertEqual(ff.q, 0)

    def test_register_load_and_hold(self) -> None:
        reg = Register(4)
        reg.clock([1, 0, 1, 0])
        self.assertEqual(reg.value, [1, 0, 1, 0])
        reg.clock([1, 1, 1, 1], load=0)
        self.assertEqual(reg.value, [1, 0, 1, 0])
        reg.clock([0, 0, 1, 1])
        self.assertEqual(reg.value, [0, 0, 1, 1])

    def test_register_width_mismatch(self) -> None:
        reg = Register(3)
        with self.assertRaises(ValueError):
            reg.clock([1, 0])

    def test_register_zero_width(self) -> None:
        with self.assertRaises(ValueError):
            Register(0)

    def test_sequence_detector(self) -> None:
        fsm = SequenceDetector()
        stream = [0, 1, 1, 0, 1, 1, 1, 0]
        expected = [0, 0, 1, 0, 0, 1, 1, 0]
        outputs = [fsm.tick(bit) for bit in stream]
        self.assertEqual(outputs, expected)
        fsm.reset()
        self.assertEqual(fsm.state, 0)


if __name__ == "__main__":
    unittest.main()
