# Number Systems and Representation

> How a computer turns voltage levels into numbers: positional bases, signed integers, floating point, and the order of bytes.

**Type:** Build
**Languages:** Python
**Prerequisites:** None
**Time:** ~60 minutes

## Learning Objectives

- Convert freely between decimal, binary, and hexadecimal using positional expansion.
- Encode and decode signed integers with two's complement representation.
- Break a 32-bit IEEE-754 float into sign, exponent, and significand fields.
- Explain the difference between big-endian and little-endian byte ordering and convert between them.
- Spot common 408 traps in base conversion, sign extension, and floating-point precision.

## The Problem

A processor only sees bit patterns.  The same 32 bits `0xC1480000` can mean:

- the unsigned integer `3,243,671,552`;
- the two's-complement signed integer `-1,050,057,216`; or
- the IEEE-754 single-precision float `-12.5`.

The meaning is not in the bits themselves but in the **representation contract** agreed upon by hardware and software.  On a 408 exam you must be able to read a bit pattern in any of these contracts, convert between them, and explain why a program produces a particular value.  Endianness adds another layer: the bytes that make up that 32-bit word may be stored in opposite orders on different machines.

## Concept

### Positional bases

A number written in base $b$ is a polynomial in powers of $b$:

$$
(d_n d_{n-1} \ldots d_1 d_0)_b = \sum_{i=0}^{n} d_i \cdot b^i
$$

Binary uses $b=2$, hexadecimal uses $b=16$.  Hex is convenient because one hex digit maps cleanly to four bits, so `0x3F` is `0011 1111`.

```mermaid
flowchart LR
    subgraph "Decimal 156"
        D["1·10² + 5·10¹ + 6·10⁰"]
    end
    subgraph "Binary 0b10011100"
        B["1·2⁷ + 0·2⁶ + 0·2⁵ + 1·2⁴ + 1·2³ + 1·2² + 0·2¹ + 0·2⁰"]
    end
    D --> B
```

### Two's complement signed integers

In an $n$-bit two's-complement system, the most significant bit has negative weight:

$$
\text{value} = -d_{n-1} \cdot 2^{n-1} + \sum_{i=0}^{n-2} d_i \cdot 2^i
$$

The range is $[-2^{n-1}, 2^{n-1}-1]$.  To negate a number, invert every bit and add one.

```mermaid
flowchart LR
    subgraph "8-bit two's complement"
        P["+5 = 00000101"]
        N["-5 = 11111011"]
    end
    P -->|"invert + 1"| N
```

### IEEE-754 single-precision floating point

A 32-bit float has three fields:

- **sign**: 1 bit;
- **biased exponent**: 8 bits, stored as $E = e + 127$;
- **fraction / significand**: 23 bits, with an implicit leading $1$ for normalized numbers.

$$
\text{value} = (-1)^s \times 1.m \times 2^{e}
$$

Special exponent values:

- $E = 0$, fraction $= 0$: zero (signed).
- $E = 0$, fraction $\neq 0$: denormalized number.
- $E = 255$, fraction $= 0$: infinity.
- $E = 255$, fraction $\neq 0$: NaN.

```mermaid
flowchart LR
    B["0 10000010 01000000000000000000000"]
    S["sign\n1 bit"]
    E["exponent\n8 bits"]
    F["fraction\n23 bits"]
    B --> S
    B --> E
    B --> F
```

### Endianness

Endianness is the order in which bytes of a multi-byte word are laid out in memory.

- **Big-endian**: most significant byte at the lowest address.
- **Little-endian**: least significant byte at the lowest address.

```mermaid
flowchart LR
    subgraph "Big-endian: 0x12345678"
        BE["addr+0: 0x12<br>addr+1: 0x34<br>addr+2: 0x56<br>addr+3: 0x78"]
    end
    subgraph "Little-endian: 0x12345678"
        LE["addr+0: 0x78<br>addr+1: 0x56<br>addr+2: 0x34<br>addr+3: 0x12"]
    end
```

x86-64 and most ARM systems default to little-endian; many network protocols use big-endian.

## Build It

Open `code/main.py`.  It implements four primitive tools from scratch:

- `int_to_base` and `base_to_int`: convert between decimal and binary or hexadecimal.
- `to_twos_complement` and `from_twos_complement`: encode and decode signed integers.
- `ieee754_encode` and `ieee754_decode`: pack and unpack 32-bit IEEE-754 floats.
- `to_endian` and `from_endian`: split an integer into bytes and rebuild it in either byte order.

Key details to study:

- The two's-complement range check: a positive number too large for $n-1$ bits overflows into the sign bit.
- IEEE-754 normalization: find the power of two that puts the value in $[1, 2)$, then store the fractional part.
- Endianness only affects byte order, not bit order within a byte.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/01-number-systems-and-representation/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try these 408-style drills:

- Convert `0xDEADBEEF` to binary and decimal.
- Represent `-128` and `+127` in 8-bit two's complement.
- Decode `0xC1480000` as an IEEE-754 float by hand, then verify with the code.
- Write the bytes of `0x12345678` in both little-endian and big-endian order.

## Complexity Analysis

| Operation | Time | Space |
|-----------|------|-------|
| Base conversion | $O(\log_b n)$ | $O(\log_b n)$ |
| Two's complement encode/decode | $O(\text{bits})$ | $O(\text{bits})$ |
| IEEE-754 encode/decode | $O(1)$ | $O(1)$ |
| Endianness conversion | $O(\text{bytes})$ | $O(\text{bytes})$ |

The dominant work is iterating over digits or bits; every operation is linear in the width of the representation.

## Exam Notes

- **Hex ↔ binary**: each hex digit is exactly four bits.  Write the binary in groups of four to avoid off-by-one errors.
- **Two's complement negation**: invert all bits, then add one.  The same circuit performs addition and subtraction.
- **Sign extension**: widening an $n$-bit signed value to $m$ bits copies the sign bit into the new high bits, preserving the value.
- **IEEE-754 bias**: single precision uses exponent bias $127$, double precision uses $1023$.
- **Hidden bit**: normalized floats store $23$ fraction bits but have an implicit leading $1$, giving $24$ bits of precision.
- **Endianness traps**: exam questions often show a memory dump and ask for the value.  Read the bytes in the correct order *before* interpreting the bits.
- **Floating-point gaps**: not every decimal has an exact binary float; `0.1` is a classic example and a common source of "why is the answer slightly wrong?" questions.
