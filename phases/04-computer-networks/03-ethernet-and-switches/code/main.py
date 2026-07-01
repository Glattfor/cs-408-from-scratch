"""
Ethernet and Switches — MAC addresses, Ethernet II frames, learning switch, CSMA/CD.

Lesson docs: phases/04-computer-networks/03-ethernet-and-switches/docs/en.md
"""

from __future__ import annotations

import random
import zlib
from dataclasses import dataclass, field
from typing import Iterable


class MacAddress:
    """A 48-bit Ethernet MAC address."""

    BROADCAST_INT = 0xFFFFFFFFFFFF
    _IG_BIT = 1 << 40  # Individual/Group bit is the LSB of the first octet.

    __slots__ = ("_addr",)

    def __init__(self, value: int | str) -> None:
        if isinstance(value, str):
            self._addr = self._parse(value)
        elif isinstance(value, int):
            if not 0 <= value <= self.BROADCAST_INT:
                raise ValueError("MAC address must fit in 48 bits")
            self._addr = value
        else:
            raise TypeError("MAC address must be int or str")

    @staticmethod
    def _parse(text: str) -> int:
        cleaned = text.replace(":", "").replace("-", "").replace(".", "")
        if len(cleaned) != 12:
            raise ValueError("MAC address must contain exactly 12 hex digits")
        try:
            return int(cleaned, 16)
        except ValueError as exc:
            raise ValueError("MAC address must be hexadecimal") from exc

    def __int__(self) -> int:
        return self._addr

    def __hash__(self) -> int:
        return hash(self._addr)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, MacAddress):
            return NotImplemented
        return self._addr == other._addr

    def __str__(self) -> str:
        # Build from high-order octet to low-order octet.
        return ":".join(f"{(self._addr >> (8 * i)) & 0xFF:02x}" for i in range(5, -1, -1))

    def __repr__(self) -> str:
        return f"MacAddress('{str(self)}')"

    @property
    def is_broadcast(self) -> bool:
        return self._addr == self.BROADCAST_INT

    @property
    def is_multicast(self) -> bool:
        return bool(self._addr & self._IG_BIT)


# Common well-known EtherType values used in the demo/tests.
ETHERTYPE_IPV4 = 0x0800
ETHERTYPE_ARP = 0x0806


@dataclass(frozen=True)
class EthernetFrame:
    """An Ethernet II frame without preamble/SFD."""

    dst: MacAddress
    src: MacAddress
    ethertype: int
    payload: bytes

    MIN_PAYLOAD = 46
    MAX_PAYLOAD = 1500

    def __post_init__(self) -> None:
        if not 0 <= self.ethertype <= 0xFFFF:
            raise ValueError("EtherType must fit in 16 bits")
        if not 0 <= len(self.payload) <= self.MAX_PAYLOAD:
            raise ValueError(f"payload must be 0-{self.MAX_PAYLOAD} bytes")

    @property
    def fcs(self) -> int:
        """CRC-32 Frame Check Sequence over header + payload."""
        return zlib.crc32(self._header_bytes() + self.payload) & 0xFFFFFFFF

    def _header_bytes(self) -> bytes:
        return (
            int(self.dst).to_bytes(6, "big")
            + int(self.src).to_bytes(6, "big")
            + self.ethertype.to_bytes(2, "big")
        )

    def build(self, corrupt_fcs: bool = False) -> bytes:
        """Serialize the frame to bytes, optionally corrupting the FCS."""
        fcs = self.fcs
        if corrupt_fcs:
            fcs ^= 0xFFFFFFFF
        # Real Ethernet pads short payloads to 46 bytes; this simulation keeps
        # the original payload length so round-tripping is exact.
        return self._header_bytes() + self.payload + fcs.to_bytes(4, "big")

    @classmethod
    def parse(cls, data: bytes) -> "EthernetFrame":
        """Parse raw bytes into an EthernetFrame and verify the FCS."""
        if len(data) < 18:  # 6 + 6 + 2 + 0 + 4
            raise ValueError("frame too short")
        dst = MacAddress(int.from_bytes(data[0:6], "big"))
        src = MacAddress(int.from_bytes(data[6:12], "big"))
        ethertype = int.from_bytes(data[12:14], "big")
        fcs_received = int.from_bytes(data[-4:], "big")
        payload = data[14:-4]
        frame = cls(dst=dst, src=src, ethertype=ethertype, payload=payload)
        if fcs_received != frame.fcs:
            raise ValueError("FCS mismatch")
        return frame


class Switch:
    """A learning Ethernet switch."""

    def __init__(self, ports: int) -> None:
        if ports <= 0:
            raise ValueError("switch must have at least one port")
        self.ports = ports
        self.table: dict[MacAddress, int] = {}
        self.log: list[str] = []

    def receive(self, in_port: int, frame: EthernetFrame) -> list[tuple[int, EthernetFrame]]:
        """Process an incoming frame and return (out_port, frame) pairs."""
        if not 0 <= in_port < self.ports:
            raise ValueError("invalid input port")

        # Learn the source address.
        learned = frame.src not in self.table or self.table[frame.src] != in_port
        self.table[frame.src] = in_port
        if learned:
            self.log.append(f"learned {frame.src} on port {in_port}")

        # Decide how to handle the destination address.
        if frame.dst.is_broadcast or frame.dst.is_multicast or frame.dst not in self.table:
            out_ports = [p for p in range(self.ports) if p != in_port]
            self.log.append(f"flood to ports {out_ports}")
            return [(p, frame) for p in out_ports]

        dst_port = self.table[frame.dst]
        if dst_port == in_port:
            self.log.append("drop (destination on same port)")
            return []

        self.log.append(f"forward to port {dst_port}")
        return [(dst_port, frame)]

    def reset(self) -> None:
        self.table.clear()
        self.log.clear()


def csma_cd_transmit(
    station_id: int,
    attempts: int,
    medium_busy: bool,
    other_transmitters: Iterable[int],
    rng: random.Random | None = None,
) -> tuple[str, int]:
    """
    Decide what a single CSMA/CD station does on one transmission attempt.

    Returns a tuple of (action, backoff_slots).
    action is one of: "defer", "success", "collision".
    backoff_slots is meaningful only when action is "collision".
    """
    rng = rng or random.Random()
    if medium_busy:
        return "defer", 0
    others = set(other_transmitters)
    if station_id in others:
        others.remove(station_id)
    if others:
        k = min(attempts, 10)
        backoff = rng.randint(0, (1 << k) - 1)
        return "collision", backoff
    return "success", 0


def _demo() -> None:
    print("=== MAC address demo ===")
    a = MacAddress("00:1A:2B:3C:4D:5E")
    b = MacAddress("FF-FF-FF-FF-FF-FF")
    c = MacAddress("01:00:5E:00:00:01")  # IPv4 multicast MAC
    print(f"a = {a}, broadcast? {a.is_broadcast}, multicast? {a.is_multicast}")
    print(f"b = {b}, broadcast? {b.is_broadcast}, multicast? {b.is_multicast}")
    print(f"c = {c}, broadcast? {c.is_broadcast}, multicast? {c.is_multicast}")

    print("\n=== Ethernet frame demo ===")
    frame = EthernetFrame(
        dst=MacAddress("00:11:22:33:44:55"),
        src=MacAddress("00:AA:BB:CC:DD:EE"),
        ethertype=ETHERTYPE_IPV4,
        payload=b"Hello, 408!",
    )
    raw = frame.build()
    print(f"raw frame length: {len(raw)} bytes")
    parsed = EthernetFrame.parse(raw)
    print(f"parsed payload: {parsed.payload!r}")

    print("\n=== Switch demo ===")
    switch = Switch(ports=4)
    h1 = MacAddress("00:00:00:00:00:01")
    h2 = MacAddress("00:00:00:00:00:02")
    h3 = MacAddress("00:00:00:00:00:03")

    f1 = EthernetFrame(dst=h2, src=h1, ethertype=ETHERTYPE_IPV4, payload=b"from h1 to h2")
    print("h1 -> h2 on port 0 (unknown dst, should flood and learn h1)")
    print(switch.receive(0, f1))

    f2 = EthernetFrame(dst=h1, src=h2, ethertype=ETHERTYPE_IPV4, payload=b"reply h2 to h1")
    print("\nh2 -> h1 on port 1 (should forward to port 0 and learn h2)")
    print(switch.receive(1, f2))

    f3 = EthernetFrame(dst=MacAddress("FF:FF:FF:FF:FF:FF"), src=h3, ethertype=ETHERTYPE_ARP, payload=b"ARP request")
    print("\nh3 ARP broadcast on port 2 (should flood and learn h3)")
    print(switch.receive(2, f3))

    print("\nSwitch table:")
    for mac, port in switch.table.items():
        print(f"  {mac} -> port {port}")

    print("\n=== CSMA/CD demo ===")
    rng = random.Random(408)
    for attempt in range(1, 6):
        action, backoff = csma_cd_transmit(
            station_id=1,
            attempts=attempt,
            medium_busy=False,
            other_transmitters=[2],
            rng=rng,
        )
        print(f"attempt {attempt}: {action}, backoff={backoff} slots")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
