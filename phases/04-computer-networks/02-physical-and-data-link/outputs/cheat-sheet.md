# Physical & Data Link Layer Cheat Sheet

## Channel capacity

```text
Nyquist:  max rate = 2 * B * log2(V)      (noiseless, V = signal levels)
Shannon:  capacity = B * log2(1 + S/N)     (noisy channel ceiling)
SNR_dB = 10 * log10(S/N)   =>   S/N = 10^(SNR_dB / 10)
```

Use the **smaller** of the two limits if both apply.

## Framing

- HDLC flag: `01111110`
- **Bit stuffing:** insert `0` after every five consecutive `1`s in the payload.
- **Bit unstuffing:** delete the `0` that follows five consecutive `1`s.
- Trap: stuff after `11111`, not after the full flag.

## CRC

- Append `k` zero bits (`k` = generator degree) to the data.
- Divide by generator polynomial using XOR over GF(2).
- Remainder becomes the CRC; receiver expects remainder `0` on re-division.
- A generator of degree `k` produces a `k`-bit remainder.

## Hamming code

- Parity bits at positions `1, 2, 4, 8, ...` (powers of two).
- Parity bit at position `2^i` covers all positions whose index has bit `i` set.
- Syndrome = bitwise OR of failed parity positions.
- Non-zero syndrome = 1-based index of the flipped bit.
- Minimum parity bits: smallest `r` with `2^r >= m + r + 1` for `m` data bits.

## Flow control

| Mechanism       | Window size | ACK type    | Timeout action           | Efficiency on long links |
|-----------------|-------------|-------------|--------------------------|--------------------------|
| Stop-and-wait   | 1           | Per frame   | Retransmit that frame    | Low                      |
| Go-Back-N       | N           | Cumulative  | Retransmit whole window  | Medium                   |
| Selective Repeat| N           | Individual  | Retransmit one frame     | High                     |

- Sequence-number space ≥ `2N` for both GBN and SR to avoid ambiguity.
- GBN receiver **discards** out-of-order frames; SR receiver **buffers** them.

## 408 traps

- Plugging `SNR_dB` directly into Shannon instead of converting to linear `S/N`.
- Confusing CRC remainder length with generator length; remainder = degree = `len(poly) - 1`.
- Forgetting that Hamming syndrome is **1-based**, not 0-based.
- Assuming GBN retransmits one frame; it retransmits the entire window from `base`.
- Mixing up cumulative ACKs (GBN) with individual ACKs (SR).
