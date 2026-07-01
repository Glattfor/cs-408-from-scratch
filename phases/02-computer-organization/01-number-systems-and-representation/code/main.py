"""Number Systems and Representation — binary/hex/decimal, two's complement,
IEEE-754 floating point, and endianness.

Lesson docs: phases/02-computer-organization/01-number-systems-and-representation/docs/en.md
"""

from __future__ import annotations

import math
from typing import Literal


# ---------------------------------------------------------------------------
# Positional base conversions
# ---------------------------------------------------------------------------


def int_to_base(n: int, base: Literal[2, 16], width: int | None = None) -> str:
    """Convert a non-negative integer to a binary or hexadecimal string."""
    if base not in (2, 16):
        raise ValueError("base must be 2 or 16")
    if n < 0:
        raise ValueError("use two's complement for negative values")
    if n == 0:
        result = "0"
    else:
        digits = []
        while n > 0:
            rem = n % base
            digits.append(str(rem) if base == 2 else format(rem, "x"))
            n //= base
        result = "".join(reversed(digits))
    if width is not None:
        result = result.zfill(width)
    return result


def base_to_int(s: str, base: Literal[2, 16]) -> int:
    """Convert a binary or hexadecimal string to a non-negative integer."""
    if base not in (2, 16):
        raise ValueError("base must be 2 or 16")
    s = s.strip().replace("_", "")
    if not s:
        raise ValueError("empty number string")
    value = 0
    for ch in s:
        if base == 2 and ch not in "01":
            raise ValueError(f"invalid binary digit: {ch!r}")
        if base == 16 and ch not in "0123456789abcdefABCDEF":
            raise ValueError(f"invalid hexadecimal digit: {ch!r}")
        digit = int(ch, 16) if base == 16 else int(ch)
        value = value * base + digit
    return value


# ---------------------------------------------------------------------------
# Two's complement signed integers
# ---------------------------------------------------------------------------


def to_twos_complement(n: int, bits: int) -> str:
    """Encode a signed integer as a two's complement bit string."""
    if bits <= 0:
        raise ValueError("bits must be positive")
    lower = -(1 << (bits - 1))
    upper = (1 << (bits - 1)) - 1
    if not lower <= n <= upper:
        raise ValueError(f"{n} out of range for {bits}-bit two's complement [{lower}, {upper}]")
    if n >= 0:
        return int_to_base(n, 2, bits)
    return int_to_base((1 << bits) + n, 2, bits)


def from_twos_complement(s: str) -> int:
    """Decode a two's complement bit string to a signed integer."""
    if not s:
        raise ValueError("empty bit string")
    if not all(ch in "01" for ch in s):
        raise ValueError("bit string must contain only 0 or 1")
    bits = len(s)
    value = base_to_int(s, 2)
    if s[0] == "1":
        value -= 1 << bits
    return value


def sign_extend(s: str, new_bits: int) -> str:
    """Widen a two's complement bit string to a larger width."""
    if new_bits <= len(s):
        raise ValueError("new width must be greater than current width")
    sign_bit = s[0] if s else "0"
    return sign_bit * (new_bits - len(s)) + s


# ---------------------------------------------------------------------------
# IEEE-754 single-precision floating point
# ---------------------------------------------------------------------------


def ieee754_encode(value: float) -> str:
    """Encode a Python float as a 32-bit IEEE-754 binary string."""
    if value == 0.0:
        return "0" * 32

    sign = 0 if math.copysign(1.0, value) > 0 else 1
    value = abs(value)

    if math.isinf(value):
        return f"{sign}{'1' * 8}{'0' * 23}"
    if math.isnan(value):
        return f"{sign}{'1' * 8}{'1' * 23}"

    exponent = math.floor(math.log2(value))
    mantissa = value / (2.0 ** exponent) - 1.0
    mantissa_int = round(mantissa * (1 << 23))

    # Rounding may push the mantissa past its 23-bit width.
    if mantissa_int == 1 << 23:
        mantissa_int = 0
        exponent += 1

    biased_exp = exponent + 127
    if biased_exp >= 255:
        return f"{sign}{'1' * 8}{'0' * 23}"

    if biased_exp < 1:
        # Denormalized number.
        mantissa_int = round(value / (2.0 ** (-126)) * (1 << 23))
        biased_exp = 0

    return f"{sign}{biased_exp:08b}{mantissa_int:023b}"


def ieee754_decode(bits: str) -> float:
    """Decode a 32-bit IEEE-754 binary string to a Python float."""
    if len(bits) != 32 or not all(ch in "01" for ch in bits):
        raise ValueError("expected 32-bit binary string")

    sign = -1 if bits[0] == "1" else 1
    exp = base_to_int(bits[1:9], 2)
    frac = base_to_int(bits[9:], 2)

    if exp == 0 and frac == 0:
        return -0.0 if sign == -1 else 0.0
    if exp == 255 and frac == 0:
        return float("-inf") if sign == -1 else float("inf")
    if exp == 255 and frac != 0:
        return float("nan")
    if exp == 0:
        value = (frac / (1 << 23)) * (2.0 ** (-126))
    else:
        value = (1 + frac / (1 << 23)) * (2.0 ** (exp - 127))
    return sign * value


# ---------------------------------------------------------------------------
# Endianness
# ---------------------------------------------------------------------------


def to_endian(value: int, byteorder: Literal["little", "big"], length: int = 4) -> list[int]:
    """Split a non-negative integer into bytes in the requested order."""
    if byteorder not in ("little", "big"):
        raise ValueError("byteorder must be 'little' or 'big'")
    if length <= 0:
        raise ValueError("length must be positive")
    if value < 0:
        raise ValueError("value must be non-negative")
    bytes_list = [(value >> (8 * i)) & 0xFF for i in range(length)]
    if byteorder == "big":
        bytes_list.reverse()
    return bytes_list


def from_endian(bytes_list: list[int], byteorder: Literal["little", "big"]) -> int:
    """Rebuild an integer from a list of bytes in the given order."""
    if byteorder not in ("little", "big"):
        raise ValueError("byteorder must be 'little' or 'big'")
    if not bytes_list:
        raise ValueError("empty byte list")
    value = 0
    if byteorder == "little":
        for i, b in enumerate(bytes_list):
            value |= (b & 0xFF) << (8 * i)
    else:
        for i, b in enumerate(reversed(bytes_list)):
            value |= (b & 0xFF) << (8 * i)
    return value


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------


def _demo() -> None:
    print("=== Positional bases ===")
    n = 156
    print(f"decimal {n} = binary 0b{int_to_base(n, 2)}")
    print(f"decimal {n} = hex 0x{int_to_base(n, 16)}")
    print(f"0xDEADBEEF = decimal {base_to_int('DEADBEEF', 16)}")

    print("\n=== Two's complement (8-bit) ===")
    for v in (5, -5, 127, -128):
        bits = to_twos_complement(v, 8)
        back = from_twos_complement(bits)
        print(f"{v:4d} -> {bits} -> {back}")

    print("\n=== Sign extension ===")
    narrow = to_twos_complement(-5, 8)
    wide = sign_extend(narrow, 16)
    print(f"-5: 8-bit {narrow} -> 16-bit {wide} = {from_twos_complement(wide)}")

    print("\n=== IEEE-754 single precision ===")
    for f in (0.0, 1.0, -1.0, 3.75, -12.5, 0.15625):
        bits = ieee754_encode(f)
        back = ieee754_decode(bits)
        hex_form = int_to_base(base_to_int(bits, 2), 16, width=8).upper()
        print(f"{f:>8g} -> {bits} (0x{hex_form}) -> {back:g}")

    print("\n=== Endianness for 0x12345678 ===")
    value = 0x12345678
    be = to_endian(value, "big")
    le = to_endian(value, "little")
    print(f"big-endian:    {[f'0x{b:02x}' for b in be]}")
    print(f"little-endian: {[f'0x{b:02x}' for b in le]}")
    print(f"big round-trip:    0x{from_endian(be, 'big'):08x}")
    print(f"little round-trip: 0x{from_endian(le, 'little'):08x}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
