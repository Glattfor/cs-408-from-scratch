# Number Systems and Representation Cheat Sheet

## Base conversions

| From | To | Method |
|------|-----|--------|
| Decimal | Binary/hex | Repeated division by base, collect remainders (least significant first). |
| Binary/hex | Decimal | Sum each digit $d_i \cdot b^i$. |
| Binary | Hex | Group bits by four, pad leading zeros. |
| Hex | Binary | Expand each hex digit to four bits. |

## Two's complement

Range for $n$ bits: $[-2^{n-1},\ 2^{n-1}-1]$

Encode negative $x$: $2^n + x$ (drop carry past $n$ bits).

Negate: invert all bits, add one.

Sign extension: copy the sign bit into new high bits.

```text
+5  8-bit = 00000101
-5  8-bit = 11111011
-5 16-bit = 1111111111111011
```

## IEEE-754 single precision (32-bit)

Layout: `1 sign | 8 exponent | 23 fraction`

- Exponent bias: **127**
- Normalized value: $(-1)^s \times 1.m \times 2^{E-127}$
- Denormalized ($E=0$): $(-1)^s \times 0.m \times 2^{-126}$
- Specials:
  - $E=0,\ m=0$: signed zero
  - $E=255,\ m=0$: infinity
  - $E=255,\ m \neq 0$: NaN

## Endianness

For multi-byte value `0x12345678`:

| Address | Big-endian | Little-endian |
|---------|------------|---------------|
| +0      | 0x12       | 0x78          |
| +1      | 0x34       | 0x56          |
| +2      | 0x56       | 0x34          |
| +3      | 0x78       | 0x12          |

- x86-64 / most ARM: **little-endian**
- Network protocols: **big-endian**

## 408 exam traps

- Forgetting that hex ↔ binary is 4 bits per digit, not 3.
- Two's complement overflow: the range is asymmetric (one extra negative value).
- IEEE-754 has a hidden leading `1` for normalized numbers; add it before computing the value.
- Endianness is byte order, not bit order within a byte.
- `0.1` has no exact finite binary float representation; expect rounding.
- Sign-extend before widening, do not zero-extend a signed value.
