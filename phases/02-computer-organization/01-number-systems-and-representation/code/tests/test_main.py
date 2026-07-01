"""Tests for number systems and representation implementations."""

import math
import unittest

from main import (
    base_to_int,
    from_endian,
    from_twos_complement,
    ieee754_decode,
    ieee754_encode,
    int_to_base,
    sign_extend,
    to_endian,
    to_twos_complement,
)


class TestBaseConversion(unittest.TestCase):
    def test_int_to_binary(self) -> None:
        self.assertEqual(int_to_base(0, 2), "0")
        self.assertEqual(int_to_base(5, 2), "101")
        self.assertEqual(int_to_base(255, 2, width=8), "11111111")

    def test_int_to_hex(self) -> None:
        self.assertEqual(int_to_base(0, 16), "0")
        self.assertEqual(int_to_base(255, 16), "ff")
        self.assertEqual(int_to_base(0xDEADBEEF, 16), "deadbeef")

    def test_base_to_int_binary(self) -> None:
        self.assertEqual(base_to_int("0", 2), 0)
        self.assertEqual(base_to_int("101", 2), 5)
        self.assertEqual(base_to_int("11111111", 2), 255)

    def test_base_to_int_hex(self) -> None:
        self.assertEqual(base_to_int("DEADBEEF", 16), 0xDEADBEEF)
        self.assertEqual(base_to_int("dead_beef", 16), 0xDEADBEEF)

    def test_invalid_digit(self) -> None:
        with self.assertRaises(ValueError):
            base_to_int("102", 2)
        with self.assertRaises(ValueError):
            base_to_int("0xG1", 16)

    def test_negative_int_to_base_rejected(self) -> None:
        with self.assertRaises(ValueError):
            int_to_base(-1, 2)


class TestTwosComplement(unittest.TestCase):
    def test_positive_encoding(self) -> None:
        self.assertEqual(to_twos_complement(5, 8), "00000101")
        self.assertEqual(to_twos_complement(127, 8), "01111111")

    def test_negative_encoding(self) -> None:
        self.assertEqual(to_twos_complement(-5, 8), "11111011")
        self.assertEqual(to_twos_complement(-128, 8), "10000000")

    def test_round_trip(self) -> None:
        for bits in (8, 16, 32):
            lower = -(1 << (bits - 1))
            upper = (1 << (bits - 1)) - 1
            for v in (lower, lower + 1, -1, 0, 1, upper - 1, upper):
                self.assertEqual(from_twos_complement(to_twos_complement(v, bits)), v)

    def test_out_of_range(self) -> None:
        with self.assertRaises(ValueError):
            to_twos_complement(128, 8)
        with self.assertRaises(ValueError):
            to_twos_complement(-129, 8)

    def test_invalid_bit_string(self) -> None:
        with self.assertRaises(ValueError):
            from_twos_complement("")
        with self.assertRaises(ValueError):
            from_twos_complement("1201")

    def test_sign_extension(self) -> None:
        self.assertEqual(sign_extend("11111011", 16), "1111111111111011")
        self.assertEqual(from_twos_complement(sign_extend("11111011", 16)), -5)
        self.assertEqual(sign_extend("00000101", 16), "0000000000000101")
        with self.assertRaises(ValueError):
            sign_extend("11111011", 8)


class TestIEEE754(unittest.TestCase):
    def test_zero(self) -> None:
        self.assertEqual(ieee754_encode(0.0), "0" * 32)
        self.assertEqual(ieee754_decode("0" * 32), 0.0)

    def test_one_and_negative_one(self) -> None:
        one = "0" + "01111111" + "0" * 23
        self.assertEqual(ieee754_encode(1.0), one)
        self.assertAlmostEqual(ieee754_decode(one), 1.0)
        neg_one = "1" + "01111111" + "0" * 23
        self.assertEqual(ieee754_encode(-1.0), neg_one)
        self.assertAlmostEqual(ieee754_decode(neg_one), -1.0)

    def test_common_values(self) -> None:
        for f in (3.75, -12.5, 0.15625, 2.0, -0.25):
            bits = ieee754_encode(f)
            self.assertEqual(len(bits), 32)
            self.assertAlmostEqual(ieee754_decode(bits), f)

    def test_infinity_and_nan(self) -> None:
        self.assertTrue(math.isinf(ieee754_decode(ieee754_encode(float("inf")))))
        self.assertTrue(math.isnan(ieee754_decode(ieee754_encode(float("nan")))))

    def test_invalid_decode(self) -> None:
        with self.assertRaises(ValueError):
            ieee754_decode("0" * 31)
        with self.assertRaises(ValueError):
            ieee754_decode("0" * 32 + "1")
        with self.assertRaises(ValueError):
            ieee754_decode("x" * 32)


class TestEndianness(unittest.TestCase):
    def test_big_endian(self) -> None:
        self.assertEqual(to_endian(0x12345678, "big"), [0x12, 0x34, 0x56, 0x78])
        self.assertEqual(from_endian([0x12, 0x34, 0x56, 0x78], "big"), 0x12345678)

    def test_little_endian(self) -> None:
        self.assertEqual(to_endian(0x12345678, "little"), [0x78, 0x56, 0x34, 0x12])
        self.assertEqual(from_endian([0x78, 0x56, 0x34, 0x12], "little"), 0x12345678)

    def test_round_trip(self) -> None:
        value = 0xAABBCCDD
        for order in ("little", "big"):
            self.assertEqual(from_endian(to_endian(value, order, length=4), order), value)

    def test_different_lengths(self) -> None:
        self.assertEqual(to_endian(0xABCD, "big", length=2), [0xAB, 0xCD])
        self.assertEqual(to_endian(0xABCD, "little", length=2), [0xCD, 0xAB])

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            to_endian(0x1234, "middle")
        with self.assertRaises(ValueError):
            from_endian([], "big")
        with self.assertRaises(ValueError):
            to_endian(-1, "big")


if __name__ == "__main__":
    unittest.main()
