"""Tests for Boolean algebra and logic gates implementation."""

import unittest

from main import (
    BooleanExpression,
    and_gate,
    half_adder,
    nand_gate,
    nor_gate,
    not_gate,
    or_gate,
    xor_gate,
)


class TestPrimitiveGates(unittest.TestCase):
    def test_not_gate(self) -> None:
        self.assertEqual(not_gate(0), 1)
        self.assertEqual(not_gate(1), 0)

    def test_and_gate(self) -> None:
        self.assertEqual(and_gate(0, 0), 0)
        self.assertEqual(and_gate(0, 1), 0)
        self.assertEqual(and_gate(1, 0), 0)
        self.assertEqual(and_gate(1, 1), 1)

    def test_or_gate(self) -> None:
        self.assertEqual(or_gate(0, 0), 0)
        self.assertEqual(or_gate(0, 1), 1)
        self.assertEqual(or_gate(1, 0), 1)
        self.assertEqual(or_gate(1, 1), 1)

    def test_xor_gate(self) -> None:
        self.assertEqual(xor_gate(0, 0), 0)
        self.assertEqual(xor_gate(0, 1), 1)
        self.assertEqual(xor_gate(1, 0), 1)
        self.assertEqual(xor_gate(1, 1), 0)

    def test_nand_and_nor_gates(self) -> None:
        self.assertEqual(nand_gate(1, 1), 0)
        self.assertEqual(nand_gate(0, 0), 1)
        self.assertEqual(nor_gate(0, 0), 1)
        self.assertEqual(nor_gate(1, 0), 0)

    def test_gate_input_validation(self) -> None:
        with self.assertRaises(ValueError):
            and_gate(2, 0)
        with self.assertRaises(ValueError):
            not_gate(-1)


class TestBooleanExpression(unittest.TestCase):
    def test_basic_and_or_not(self) -> None:
        expr = BooleanExpression("a & b")
        self.assertEqual(expr.evaluate({"a": 1, "b": 1}), 1)
        self.assertEqual(expr.evaluate({"a": 1, "b": 0}), 0)

    def test_not_operator(self) -> None:
        expr = BooleanExpression("!a")
        self.assertEqual(expr.evaluate({"a": 0}), 1)
        self.assertEqual(expr.evaluate({"a": 1}), 0)

    def test_xor_operator(self) -> None:
        expr = BooleanExpression("a ^ b")
        self.assertEqual(expr.evaluate({"a": 1, "b": 1}), 0)
        self.assertEqual(expr.evaluate({"a": 1, "b": 0}), 1)

    def test_nand_nor_functions(self) -> None:
        nand = BooleanExpression("nand(a,b)")
        self.assertEqual(nand.evaluate({"a": 1, "b": 1}), 0)
        self.assertEqual(nand.evaluate({"a": 0, "b": 0}), 1)
        nor = BooleanExpression("nor(a,b)")
        self.assertEqual(nor.evaluate({"a": 0, "b": 0}), 1)
        self.assertEqual(nor.evaluate({"a": 1, "b": 0}), 0)

    def test_operator_precedence(self) -> None:
        # AND binds tighter than OR: 1 | (0 & 0) == 1
        expr = BooleanExpression("1 | 0 & 0")
        self.assertEqual(expr.evaluate({}), 1)

    def test_parentheses_override_precedence(self) -> None:
        expr = BooleanExpression("(1 | 0) & 0")
        self.assertEqual(expr.evaluate({}), 0)

    def test_truth_table(self) -> None:
        expr = BooleanExpression("a | b")
        table = expr.truth_table()
        self.assertEqual(len(table), 4)
        outputs = [row["_out"] for row in table]
        self.assertEqual(outputs, [0, 1, 1, 1])

    def test_equivalence_de_morgan(self) -> None:
        left = BooleanExpression("!(a | b)")
        right = BooleanExpression("!a & !b")
        self.assertTrue(left.equivalent(right))

    def test_non_equivalence(self) -> None:
        left = BooleanExpression("a & b")
        right = BooleanExpression("a | b")
        self.assertFalse(left.equivalent(right))

    def test_undefined_variable_raises(self) -> None:
        expr = BooleanExpression("a & b")
        with self.assertRaises(NameError):
            expr.evaluate({"a": 1})

    def test_invalid_character_raises(self) -> None:
        with self.assertRaises(ValueError):
            BooleanExpression("a $ b")

    def test_mismatched_parentheses_raises(self) -> None:
        with self.assertRaises(ValueError):
            BooleanExpression("(a & b")


class TestHalfAdder(unittest.TestCase):
    def test_all_combinations(self) -> None:
        self.assertEqual(half_adder(0, 0), (0, 0))
        self.assertEqual(half_adder(0, 1), (1, 0))
        self.assertEqual(half_adder(1, 0), (1, 0))
        self.assertEqual(half_adder(1, 1), (0, 1))

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            half_adder(1, 2)


if __name__ == "__main__":
    unittest.main()
