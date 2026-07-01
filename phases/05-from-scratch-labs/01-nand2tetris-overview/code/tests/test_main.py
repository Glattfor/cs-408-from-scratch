"""Tests for the Nand2Tetris gate simulation."""

import unittest

from main import AND, NAND, NOT, OR, XOR, HalfAdder, truth_table


class TestNandPrimitive(unittest.TestCase):
    def test_nand_truth_table(self) -> None:
        expected = [(0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
        self.assertEqual(truth_table("NAND"), expected)

    def test_nand_rejects_non_bits(self) -> None:
        with self.assertRaises(ValueError):
            NAND(0, 2)
        with self.assertRaises(ValueError):
            NAND(-1, 0)


class TestDerivedGates(unittest.TestCase):
    def test_not_from_nand(self) -> None:
        self.assertEqual(NOT(0), 1)
        self.assertEqual(NOT(1), 0)

    def test_and_from_nand(self) -> None:
        expected = [(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1)]
        self.assertEqual(truth_table("AND"), expected)

    def test_or_from_nand(self) -> None:
        expected = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)]
        self.assertEqual(truth_table("OR"), expected)

    def test_xor_from_nand(self) -> None:
        expected = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
        self.assertEqual(truth_table("XOR"), expected)

    def test_derived_gates_reject_non_bits(self) -> None:
        for gate in (NOT, AND, OR, XOR):
            with self.subTest(gate=gate.__name__):
                with self.assertRaises(ValueError):
                    if gate is NOT:
                        gate("bad")
                    else:
                        gate(1, "bad")


class TestHalfAdder(unittest.TestCase):
    def test_half_adder_all_cases(self) -> None:
        cases = [
            (0, 0, 0, 0),
            (0, 1, 1, 0),
            (1, 0, 1, 0),
            (1, 1, 0, 1),
        ]
        for a, b, expected_sum, expected_carry in cases:
            with self.subTest(a=a, b=b):
                s, c = HalfAdder.add(a, b)
                self.assertEqual(s, expected_sum)
                self.assertEqual(c, expected_carry)

    def test_half_adder_rejects_non_bits(self) -> None:
        with self.assertRaises(ValueError):
            HalfAdder.add(0, 2)


class TestUtilities(unittest.TestCase):
    def test_truth_table_unknown_gate(self) -> None:
        with self.assertRaises(ValueError):
            truth_table("NOR")


if __name__ == "__main__":
    unittest.main()
