# Physical and Data Link Layer

> How bits become frames: capacity limits, framing, error detection and correction, and flow control across an unreliable link.

**Type:** Build
**Languages:** Python
**Prerequisites:** 01-network-models
**Time:** ~75 minutes

## Learning Objectives

- Calculate maximum data rates using the Nyquist and Shannon theorems.
- Implement bit stuffing and unstuffing to keep frame delimiters unambiguous.
- Compute CRC remainders and verify codewords with polynomial division over GF(2).
- Encode and decode Hamming codes that correct a single-bit error.
- Contrast stop-and-wait, Go-Back-N, and Selective-Repeat flow control.

## The Problem

You have a raw copper wire, fiber, or radio channel between two machines.  Before you can ship IP packets, you must solve three independent problems:

1. **How fast can this channel carry bits?**  Noise and bandwidth put a hard upper bound on the bit rate.
2. **Where does one frame end and the next begin?**  A receiver staring at a stream of 0s and 1s needs delimiters.
3. **What if bits flip in transit?**  Some errors must be detected; others must be corrected on the fly.
4. **How do we avoid overwhelming a slow receiver?**  The sender needs a flow-control rule.

The first problem belongs to the **physical layer**; the other three belong to the **data link layer**.

## Concept

### Channel capacity

**Nyquist** gives the maximum noiseless rate when we use `V` discrete signal levels:

```text
max data rate = 2 * B * log2(V)  bps
```

`B` is the channel bandwidth in Hz.  With binary signaling (`V = 2`) this simplifies to `2B` bps.

**Shannon** gives the theoretical limit for a noisy channel with signal-to-noise ratio `S/N`:

```text
channel capacity = B * log2(1 + S/N)  bps
```

Exam questions usually give SNR in decibels: `SNR_dB = 10 * log10(S/N)`, so convert before plugging into Shannon.

### Framing

A frame needs recognizable boundaries.  **Bit stuffing** (used by HDLC) picks a flag pattern `01111110` and guarantees it never appears inside the payload by inserting a `0` after every five consecutive `1`s in the data.  The receiver deletes those inserted zeros.

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    S->>R: flag + stuffed payload + flag
    Note over S: insert 0 after 11111
    Note over R: remove 0 after 11111
```

### Error detection: CRC

Cyclic Redundancy Check treats the data bits as a polynomial and divides them by a generator polynomial.  The remainder is appended to the data; the receiver divides again and expects a zero remainder.

All arithmetic is modulo 2: addition and subtraction are both XOR.

### Error correction: Hamming code

Hamming codes place parity bits at power-of-two positions (1, 2, 4, 8, ...) and data bits everywhere else.  Each parity bit covers all positions whose index has that power-of-two bit set.  The receiver recomputes the parity bits to form a **syndrome**; if the syndrome is non-zero, it points directly at the bit to flip.

```mermaid
flowchart LR
    subgraph "(7,4) Hamming codeword"
        P1["1: p1"]
        P2["2: p2"]
        D1["3: d1"]
        P3["4: p4"]
        D2["5: d2"]
        D3["6: d3"]
        D4["7: d4"]
    end
    P1 --> D1
    P1 --> D2
    P1 --> D4
    P2 --> D1
    P2 --> D3
    P2 --> D4
    P3 --> D2
    P3 --> D3
    P3 --> D4
```

### Flow control

- **Stop-and-wait:** send one frame, wait for its ACK, then send the next.  Simple but inefficient on high-delay links.
- **Go-Back-N:** sender keeps a window of up to `N` unacked frames and uses cumulative ACKs.  A timeout forces retransmission of the entire current window.
- **Selective Repeat:** sender keeps a window but each frame is acknowledged individually.  A timeout retransmits only that single frame, and out-of-order frames are buffered.

```mermaid
sequenceDiagram
    participant A as Sender
    participant B as Receiver
    Note over A: Go-Back-N window [0..3]
    A->>B: frame 0
    A->>B: frame 1
    A->>B: frame 2
    B-->>A: ACK 2
    Note over A: window slides to [2..5]
```

## Build It

Open `code/main.py`.  It implements the layer from the bottom up:

- `nyquist_rate(bandwidth_hz, levels)` and `shannon_capacity(bandwidth_hz, snr_db)` for physical-layer capacity.
- `bit_stuff` / `bit_unstuff` for HDLC-style framing.
- `crc_remainder`, `crc_encode`, and `crc_check` using GF(2) polynomial division.
- `hamming_encode` and `hamming_decode` for single-error correction.
- `GoBackNSender` and `SelectiveRepeatSender` classes that simulate sender-window behavior deterministically.

Study these details:

- **CRC division:** the helper `_mod2_divide` walks the dividend once and XORs the generator whenever the current leading bit is `1`.  This is exactly the hardware shift-register algorithm.
- **Hamming parity:** each parity position `2^i` covers all positions whose 1-based index has bit `i` set.  The syndrome is the bitwise OR of parity positions that fail.
- **GBN vs SR:** both classes expose `send`, `receive_ack`, and `timeout`, but GBN uses cumulative ACKs and retransmits the whole window, while SR tracks individual ACKs and retransmits one frame.

## Use It

Run the demo:

```bash
cd phases/04-computer-networks/02-physical-and-data-link/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try modifying the demo with 408-style questions:

- A 4 kHz telephone channel with 30 dB SNR: what is the Shannon capacity?
- Given generator `10011`, what CRC is appended to `1101011011`?
- A Hamming codeword of length 15 arrives with bit 7 flipped: what syndrome do you expect?
- With a GBN window of 4 and frames 0-3 sent, what happens after ACK 2 followed by a timeout?

## Complexity Analysis

| Operation                  | Time            | Notes                                                |
|----------------------------|-----------------|------------------------------------------------------|
| Nyquist / Shannon          | O(1)            | Constant arithmetic.                                 |
| Bit stuff / unstuff        | O(n)            | One pass over the payload.                           |
| CRC encode / check         | O(n * k)        | `n` data bits, `k` generator degree; usually O(n).   |
| Hamming encode / decode    | O(n log n)      | `r` parity bits each scan O(n) positions; `r ≈ log n`.|
| GBN/SR window step         | O(1)            | Bookkeeping over a fixed-size window.                |

The physical-layer limits are theoretical; real protocols run below them to leave margin for coding, framing, and protocol overhead.

## Exam Notes

- **Nyquist vs Shannon:** Nyquist assumes no noise and asks "how many levels can we distinguish?"; Shannon assumes noise and gives the absolute ceiling.  If both apply, the smaller value is the practical limit.
- **SNR conversion:** `S/N = 10^(SNR_dB / 10)`.  Do not plug decibels directly into Shannon.
- **Bit stuffing:** the inserted `0` prevents the flag `01111110` from appearing in user data.  Count five consecutive `1`s, not six.
- **CRC remainder length:** a generator of degree `k` produces a `k`-bit remainder.
- **Hamming syndrome:** if the syndrome is zero, assume no error (Hamming cannot detect two-bit errors without an extra parity bit).  If non-zero, the syndrome value is the 1-based index of the flipped bit.
- **GBN vs SR window size:** in practice the sequence-number space must be at least `2N` for GBN and at least `2N` for SR to avoid ambiguity between new and retransmitted frames.
