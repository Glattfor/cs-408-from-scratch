"""
Transport Layer: UDP — datagram format, checksum, and port demultiplexing.

Lesson docs: phases/04-computer-networks/07-transport-layer-udp/docs/en.md
"""

from __future__ import annotations

import struct
from dataclasses import dataclass
from typing import Dict, List, Tuple


Address = Tuple[str, int]


class UDPPortUnreachable(Exception):
    """Raised when a datagram arrives for a port with no registered socket."""


@dataclass
class UDPDatagram:
    """An RFC 768-style UDP datagram.

    Fields follow the header order: source port, destination port, length,
    checksum, then the payload.  The ``length`` property is derived from the
    8-byte header plus payload length, matching the wire format.
    """

    source_port: int
    dest_port: int
    payload: bytes
    checksum: int = 0

    _HEADER_LEN = 8

    def __post_init__(self) -> None:
        if not (0 <= self.source_port <= 65535):
            raise ValueError("source port out of range")
        if not (0 <= self.dest_port <= 65535):
            raise ValueError("destination port out of range")
        if not (0 <= self.checksum <= 65535):
            raise ValueError("checksum out of range")

    @property
    def length(self) -> int:
        return self._HEADER_LEN + len(self.payload)

    def to_bytes(self) -> bytes:
        return struct.pack(
            "!HHHH",
            self.source_port,
            self.dest_port,
            self.length,
            self.checksum,
        ) + self.payload

    @classmethod
    def from_bytes(cls, data: bytes) -> "UDPDatagram":
        if len(data) < cls._HEADER_LEN:
            raise ValueError("datagram shorter than UDP header")
        src, dst, length, checksum = struct.unpack("!HHHH", data[: cls._HEADER_LEN])
        if length < cls._HEADER_LEN:
            raise ValueError("length field smaller than UDP header")
        if len(data) < length:
            raise ValueError("datagram shorter than length field indicates")
        payload = data[cls._HEADER_LEN : length]
        return cls(src, dst, payload, checksum)


def _ipv4_to_bytes(addr: str) -> bytes:
    """Convert a dotted IPv4 address to its 4-byte representation."""
    octets = addr.split(".")
    if len(octets) != 4:
        raise ValueError("IPv4 address must have four octets")
    return bytes(int(octet) for octet in octets)


def _ones_complement_sum(data: bytes) -> int:
    """Sum 16-bit words using one's-complement addition."""
    total = 0
    # Sum complete 16-bit words.
    for i in range(0, len(data) - 1, 2):
        total += (data[i] << 8) | data[i + 1]
    # Pad a trailing odd byte with zero.
    if len(data) % 2 == 1:
        total += data[-1] << 8
    # Fold carry back into the low 16 bits.
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return total & 0xFFFF


def udp_checksum(
    datagram: UDPDatagram,
    src_ip: str,
    dst_ip: str,
    protocol: int = 17,
) -> int:
    """Compute the UDP checksum from scratch.

    The checksum covers the IPv4 pseudo-header, the UDP header with the
    checksum field cleared, and the payload padded to an even byte count.
    """
    pseudo_header = (
        _ipv4_to_bytes(src_ip)
        + _ipv4_to_bytes(dst_ip)
        + bytes([0, protocol])
        + struct.pack("!H", datagram.length)
    )
    header = struct.pack(
        "!HHHH",
        datagram.source_port,
        datagram.dest_port,
        datagram.length,
        0,  # checksum field is zero during calculation
    )
    body = datagram.payload
    if len(body) % 2 == 1:
        body = body + b"\x00"
    total = _ones_complement_sum(pseudo_header + header + body)
    return (~total) & 0xFFFF


def verify_checksum(
    datagram: UDPDatagram,
    src_ip: str,
    dst_ip: str,
    protocol: int = 17,
) -> bool:
    """Return True if the datagram's checksum is valid (or disabled)."""
    if datagram.checksum == 0:
        # A zero checksum means the sender disabled the check in IPv4.
        return True
    pseudo_header = (
        _ipv4_to_bytes(src_ip)
        + _ipv4_to_bytes(dst_ip)
        + bytes([0, protocol])
        + struct.pack("!H", datagram.length)
    )
    header = struct.pack(
        "!HHHH",
        datagram.source_port,
        datagram.dest_port,
        datagram.length,
        datagram.checksum,
    )
    body = datagram.payload
    if len(body) % 2 == 1:
        body = body + b"\x00"
    total = _ones_complement_sum(pseudo_header + header + body)
    # Including the checksum itself should yield all ones in one's complement.
    return total == 0xFFFF


class UDPTransport:
    """A minimal in-process UDP multiplexer/demultiplexer.

    Sockets are identified by (host, port).  ``send`` delivers a payload to
    the destination queue if a socket is bound there; otherwise it raises
    ``UDPPortUnreachable``.
    """

    def __init__(self) -> None:
        self._queues: Dict[Address, List[UDPDatagram]] = {}

    def bind(self, host: str, port: int) -> None:
        """Register a local endpoint so it can send and receive datagrams."""
        addr: Address = (host, port)
        if addr in self._queues:
            raise ValueError("address already in use")
        self._queues[addr] = []

    def send(self, payload: bytes, src: Address, dst: Address) -> None:
        """Deliver a payload from ``src`` to ``dst``."""
        if src not in self._queues:
            raise ValueError("source address not bound")
        if dst not in self._queues:
            raise UDPPortUnreachable(f"no socket bound to {dst}")
        datagram = UDPDatagram(src[1], dst[1], payload)
        self._queues[dst].append(datagram)

    def recv(self, addr: Address) -> UDPDatagram:
        """Return the oldest datagram waiting at ``addr``."""
        if addr not in self._queues:
            raise ValueError("address not bound")
        if not self._queues[addr]:
            raise IndexError("no datagram available")
        return self._queues[addr].pop(0)


def _demo() -> None:
    print("=== UDP datagram packing ===")
    dg = UDPDatagram(12345, 53, b"hello")
    raw = dg.to_bytes()
    print(f"raw bytes: {raw.hex()}")
    parsed = UDPDatagram.from_bytes(raw)
    print(
        f"src={parsed.source_port} dst={parsed.dest_port} "
        f"len={parsed.length} payload={parsed.payload}"
    )

    print("\n=== UDP checksum ===")
    src_ip = "192.168.1.10"
    dst_ip = "8.8.8.8"
    payload = b"DNS query"
    dg = UDPDatagram(5000, 53, payload)
    dg.checksum = udp_checksum(dg, src_ip, dst_ip)
    print(f"checksum = 0x{dg.checksum:04x}")
    print(f"verify original: {verify_checksum(dg, src_ip, dst_ip)}")

    corrupted_payload = bytearray(payload)
    corrupted_payload[0] ^= 0x01
    corrupted = UDPDatagram(5000, 53, bytes(corrupted_payload), dg.checksum)
    print(f"verify corrupted: {verify_checksum(corrupted, src_ip, dst_ip)}")

    zero_checksum = UDPDatagram(5000, 53, payload, 0)
    print(f"disabled checksum accepted: {verify_checksum(zero_checksum, src_ip, dst_ip)}")

    print("\n=== UDP demultiplexing ===")
    transport = UDPTransport()
    transport.bind("192.168.1.10", 53)
    transport.bind("192.168.1.10", 67)
    transport.send(b"dns request", ("192.168.1.10", 67), ("192.168.1.10", 53))
    transport.send(b"dhcp discover", ("192.168.1.10", 67), ("192.168.1.10", 67))
    received_dns = transport.recv(("192.168.1.10", 53))
    received_dhcp = transport.recv(("192.168.1.10", 67))
    print(f"port 53 received: {received_dns.payload}")
    print(f"port 67 received: {received_dhcp.payload}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
