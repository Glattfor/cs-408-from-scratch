"""
Physical and Data Link Layer — channel capacity, framing, CRC, Hamming codes, flow control.

Lesson docs: phases/04-computer-networks/02-physical-and-data-link/docs/en.md
"""

from __future__ import annotations

import math
from typing import List, Tuple


# --------------------------------------------------------------------------- #
# Physical layer: channel capacity
# --------------------------------------------------------------------------- #

def nyquist_rate(bandwidth_hz: float, levels: int) -> float:
    """Maximum noiseless data rate: 2 * B * log2(V) bits per second."""
    if bandwidth_hz < 0:
        raise ValueError("bandwidth must be non-negative")
    if levels < 2:
        raise ValueError("signal levels must be at least 2")
    return 2 * bandwidth_hz * math.log2(levels)


def shannon_capacity(bandwidth_hz: float, snr_db: float) -> float:
    """Noisy channel capacity: B * log2(1 + S/N) bits per second."""
    if bandwidth_hz < 0:
        raise ValueError("bandwidth must be non-negative")
    snr_linear = 10 ** (snr_db / 10.0)
    return bandwidth_hz * math.log2(1 + snr_linear)


# --------------------------------------------------------------------------- #
# Data link layer: framing (bit stuffing)
# --------------------------------------------------------------------------- #

HDLC_FLAG = "01111110"


def bit_stuff(payload_bits: str) -> str:
    """Insert a 0 after every five consecutive 1s so the flag cannot appear inside the payload."""
    if not payload_bits:
        return ""
    if any(c not in "01" for c in payload_bits):
        raise ValueError("payload must be a bit string")
    out: List[str] = []
    ones = 0
    for bit in payload_bits:
        out.append(bit)
        if bit == "1":
            ones += 1
            if ones == 5:
                out.append("0")
                ones = 0
        else:
            ones = 0
    return "".join(out)


def bit_unstuff(stuffed_bits: str) -> str:
    """Remove the stuffed 0 after every five consecutive 1s."""
    if not stuffed_bits:
        return ""
    if any(c not in "01" for c in stuffed_bits):
        raise ValueError("input must be a bit string")
    out: List[str] = []
    ones = 0
    i = 0
    while i < len(stuffed_bits):
        bit = stuffed_bits[i]
        out.append(bit)
        if bit == "1":
            ones += 1
            if ones == 5:
                if i + 1 >= len(stuffed_bits) or stuffed_bits[i + 1] != "0":
                    raise ValueError("invalid stuffed sequence: missing stuffed 0")
                i += 1  # skip the stuffed 0
                ones = 0
        else:
            ones = 0
        i += 1
    return "".join(out)


# --------------------------------------------------------------------------- #
# Data link layer: error detection (CRC)
# --------------------------------------------------------------------------- #

def _mod2_divide(dividend: str, divisor: str) -> str:
    """Polynomial long division over GF(2); returns the remainder bits."""
    n = len(divisor)
    remainder = list(dividend)
    for i in range(len(dividend) - n + 1):
        if remainder[i] == "1":
            for j in range(n):
                remainder[i + j] = "1" if remainder[i + j] != divisor[j] else "0"
    return "".join(remainder[-(n - 1):]) if n > 1 else ""


def crc_remainder(data_bits: str, poly_bits: str) -> str:
    """Compute the CRC remainder for data_bits using the generator polynomial."""
    if not data_bits or any(c not in "01" for c in data_bits):
        raise ValueError("data_bits must be a non-empty bit string")
    if len(poly_bits) < 2 or poly_bits[0] != "1" or any(c not in "01" for c in poly_bits):
        raise ValueError("poly_bits must be a polynomial of degree >= 1 with leading 1")
    shift = len(poly_bits) - 1
    return _mod2_divide(data_bits + "0" * shift, poly_bits)


def crc_encode(data_bits: str, poly_bits: str) -> str:
    """Append the CRC remainder to data_bits to form the transmitted codeword."""
    return data_bits + crc_remainder(data_bits, poly_bits)


def crc_check(codeword: str, poly_bits: str) -> bool:
    """Return True if the codeword is divisible by the generator polynomial."""
    if not codeword or any(c not in "01" for c in codeword):
        raise ValueError("codeword must be a non-empty bit string")
    if len(poly_bits) < 2 or poly_bits[0] != "1" or any(c not in "01" for c in poly_bits):
        raise ValueError("poly_bits must be a polynomial of degree >= 1 with leading 1")
    expected_zeros = "0" * (len(poly_bits) - 1)
    return _mod2_divide(codeword, poly_bits) == expected_zeros


# --------------------------------------------------------------------------- #
# Data link layer: error correction (Hamming code)
# --------------------------------------------------------------------------- #

def _hamming_parity_count(data_len: int) -> int:
    """Minimum number of parity bits for a (2^r - 1, 2^r - r - 1) Hamming code."""
    r = 0
    while (1 << r) < data_len + r + 1:
        r += 1
    return r


def hamming_encode(data_bits: str) -> str:
    """Encode data_bits with even-parity Hamming bits placed at power-of-two positions."""
    if not data_bits or any(c not in "01" for c in data_bits):
        raise ValueError("data_bits must be a non-empty bit string")
    m = len(data_bits)
    r = _hamming_parity_count(m)
    n = m + r
    codeword = ["0"] * n

    # Place data bits in non-power-of-two positions (1-indexed).
    data_idx = 0
    for pos in range(1, n + 1):
        if pos & (pos - 1):  # not a power of two
            codeword[pos - 1] = data_bits[data_idx]
            data_idx += 1

    # Compute parity bits; each parity position covers positions with that bit set.
    for i in range(r):
        ppos = 1 << i
        parity = 0
        for pos in range(1, n + 1):
            if pos & ppos:
                parity ^= int(codeword[pos - 1])
        codeword[ppos - 1] = str(parity)

    return "".join(codeword)


def hamming_decode(codeword: str) -> Tuple[str, int]:
    """Decode a Hamming codeword, correct a single-bit error, and return (data, syndrome)."""
    if not codeword or any(c not in "01" for c in codeword):
        raise ValueError("codeword must be a non-empty bit string")
    n = len(codeword)
    # r is the smallest integer with 2^r >= n + 1, i.e. enough parity bits to cover n positions.
    r = n.bit_length()
    if n < 3 or (1 << r) < n + 1:
        raise ValueError("codeword length is too short for Hamming decoding")

    syndrome = 0
    for i in range(r):
        ppos = 1 << i
        parity = 0
        for pos in range(1, n + 1):
            if pos & ppos:
                parity ^= int(codeword[pos - 1])
        if parity:
            syndrome |= ppos

    bits = list(codeword)
    if syndrome:
        bits[syndrome - 1] = "1" if bits[syndrome - 1] == "0" else "0"

    data = [bits[pos - 1] for pos in range(1, n + 1) if pos & (pos - 1)]
    return "".join(data), syndrome


# --------------------------------------------------------------------------- #
# Data link layer: flow control
# --------------------------------------------------------------------------- #

class GoBackNSender:
    """Deterministic Go-Back-N sender window simulator."""

    def __init__(self, total_frames: int, window_size: int):
        if total_frames <= 0:
            raise ValueError("total_frames must be positive")
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        self.total = total_frames
        self.window_size = window_size
        self.base = 0
        self.next_seq = 0

    def in_window(self) -> List[int]:
        """Sequence numbers currently in the sender window."""
        return list(range(self.base, min(self.next_seq, self.total)))

    def can_send(self) -> bool:
        return self.next_seq < self.total and self.next_seq < self.base + self.window_size

    def send(self) -> int | None:
        """Transmit the next new frame if the window is not full."""
        if not self.can_send():
            return None
        seq = self.next_seq
        self.next_seq += 1
        return seq

    def receive_ack(self, ack: int) -> None:
        """Process a cumulative ACK: all frames before ack are acknowledged."""
        if ack < 0 or ack > self.total:
            raise ValueError("ack out of range")
        if ack > self.base:
            self.base = ack

    def timeout(self) -> List[int]:
        """Retransmit all frames currently in the window."""
        self.next_seq = self.base
        return list(range(self.base, min(self.base + self.window_size, self.total)))


class SelectiveRepeatSender:
    """Deterministic Selective-Repeat sender window simulator."""

    def __init__(self, total_frames: int, window_size: int):
        if total_frames <= 0:
            raise ValueError("total_frames must be positive")
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        self.total = total_frames
        self.window_size = window_size
        self.base = 0
        self.next_seq = 0
        self.acked: set[int] = set()

    def in_window(self) -> List[int]:
        """Sequence numbers that have been sent but not yet individually acknowledged."""
        return [s for s in range(self.base, min(self.next_seq, self.total)) if s not in self.acked]

    def can_send(self) -> bool:
        return self.next_seq < self.total and self.next_seq < self.base + self.window_size

    def send(self) -> int | None:
        if not self.can_send():
            return None
        seq = self.next_seq
        self.next_seq += 1
        return seq

    def receive_ack(self, seq: int) -> None:
        """Process an individual ACK for sequence number seq."""
        if seq < 0 or seq >= self.total:
            raise ValueError("seq out of range")
        if seq < self.base or seq >= self.base + self.window_size:
            return
        self.acked.add(seq)
        while self.base in self.acked:
            self.acked.remove(self.base)
            self.base += 1

    def timeout(self, seq: int) -> int | None:
        """Retransmit a single frame on timeout."""
        if seq < 0 or seq >= self.total:
            raise ValueError("seq out of range")
        if self.base <= seq < min(self.base + self.window_size, self.total):
            return seq
        return None


# --------------------------------------------------------------------------- #
# Demo
# --------------------------------------------------------------------------- #

def _demo() -> None:
    print("=== Physical layer capacity ===")
    bw = 3000.0
    print(f"Nyquist max for B={bw} Hz, V=2: {nyquist_rate(bw, 2):.2f} bps")
    print(f"Nyquist max for B={bw} Hz, V=8: {nyquist_rate(bw, 8):.2f} bps")
    print(f"Shannon cap for B={bw} Hz, SNR=30 dB: {shannon_capacity(bw, 30):.2f} bps")

    print("\n=== Framing (bit stuffing) ===")
    payload = "011111101111110"
    stuffed = bit_stuff(payload)
    unstuffed = bit_unstuff(stuffed)
    print(f"payload:  {payload}")
    print(f"stuffed:  {stuffed}")
    print(f"unstuffed:{unstuffed}")

    print("\n=== CRC (CRC-3 with generator 1001) ===")
    data = "1101011011"
    poly = "1001"
    codeword = crc_encode(data, poly)
    print(f"data:      {data}")
    print(f"CRC:       {crc_remainder(data, poly)}")
    print(f"codeword:  {codeword}")
    print(f"check ok:  {crc_check(codeword, poly)}")
    corrupted = codeword[:3] + ("0" if codeword[3] == "1" else "1") + codeword[4:]
    print(f"corrupted: {corrupted}, check ok: {crc_check(corrupted, poly)}")

    print("\n=== Hamming (7,4) code ===")
    data4 = "1011"
    hamming = hamming_encode(data4)
    print(f"data:     {data4}")
    print(f"codeword: {hamming}")
    decoded, syn = hamming_decode(hamming)
    print(f"decoded:  {decoded}, syndrome: {syn}")
    corrupted = hamming[:4] + ("0" if hamming[4] == "1" else "1") + hamming[5:]
    fixed, syn = hamming_decode(corrupted)
    print(f"corrupted:{corrupted}, fixed: {fixed}, syndrome: {syn}")

    print("\n=== Flow control: Go-Back-N ===")
    gbn = GoBackNSender(total_frames=8, window_size=4)
    sent = []
    while gbn.can_send():
        sent.append(gbn.send())
    print(f"sent frames: {sent}, window: {gbn.in_window()}")
    gbn.receive_ack(2)
    print(f"after ACK 2, window: {gbn.in_window()}, can_send: {gbn.can_send()}")
    while gbn.can_send():
        gbn.send()
    print(f"after sending more, window: {gbn.in_window()}")
    retrans = gbn.timeout()
    print(f"timeout retransmissions: {retrans}")

    print("\n=== Flow control: Selective Repeat ===")
    sr = SelectiveRepeatSender(total_frames=8, window_size=4)
    for _ in range(4):
        sr.send()
    print(f"window: {sr.in_window()}")
    sr.receive_ack(1)
    print(f"after ACK 1, window: {sr.in_window()}, base: {sr.base}")
    single = sr.timeout(2)
    print(f"timeout retransmit frame: {single}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
