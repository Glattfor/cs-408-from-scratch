"""
Network Layer: IP — IPv4 addressing, header parsing, subnetting, ARP, DHCP, NAT, ICMP.

Lesson docs: phases/04-computer-networks/04-network-layer-ip/docs/en.md
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from typing import Iterator


class IPv4Address:
    """A 32-bit IPv4 address with dotted-decimal conversion."""

    def __init__(self, address: str | int) -> None:
        if isinstance(address, str):
            self._value = self._parse_dotted(address)
        elif isinstance(address, int):
            if not 0 <= address <= 0xFFFFFFFF:
                raise ValueError("IPv4 integer out of range")
            self._value = address
        else:
            raise TypeError("address must be str or int")

    @staticmethod
    def _parse_dotted(address: str) -> int:
        parts = address.split(".")
        if len(parts) != 4:
            raise ValueError("IPv4 address must have four octets")
        value = 0
        for part in parts:
            if not part.isdigit():
                raise ValueError(f"invalid octet: {part!r}")
            octet = int(part)
            if not 0 <= octet <= 255:
                raise ValueError(f"octet out of range: {octet}")
            value = (value << 8) | octet
        return value

    @property
    def value(self) -> int:
        return self._value

    def __str__(self) -> str:
        return ".".join(str((self._value >> (8 * i)) & 0xFF) for i in range(3, -1, -1))

    def __repr__(self) -> str:
        return f"IPv4Address('{self}')"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, IPv4Address) and self._value == other._value

    def __hash__(self) -> int:
        return hash(self._value)


class IPv4Header:
    """A simplified 20-byte IPv4 header."""

    _FORMAT = ">BBHHHBBHII"
    SIZE = 20

    def __init__(
        self,
        total_length: int,
        identification: int,
        flags: int,
        fragment_offset: int,
        ttl: int,
        protocol: int,
        src: IPv4Address,
        dst: IPv4Address,
    ) -> None:
        self.version = 4
        self.ihl = 5  # 20 bytes, no options
        self.tos = 0
        self.total_length = total_length
        self.identification = identification
        self.flags = flags & 0x7
        self.fragment_offset = fragment_offset & 0x1FFF
        self.ttl = ttl
        self.protocol = protocol
        self.checksum = 0
        self.src = src
        self.dst = dst

    def pack(self) -> bytes:
        first_byte = (self.version << 4) | self.ihl
        flags_frag = (self.flags << 13) | self.fragment_offset
        raw = struct.pack(
            self._FORMAT,
            first_byte,
            self.tos,
            self.total_length,
            self.identification,
            flags_frag,
            self.ttl,
            self.protocol,
            0,  # checksum placeholder
            self.src.value,
            self.dst.value,
        )
        self.checksum = self._checksum(raw)
        return raw[:10] + struct.pack(">H", self.checksum) + raw[12:]

    @classmethod
    def parse(cls, data: bytes) -> "IPv4Header":
        if len(data) < cls.SIZE:
            raise ValueError("IPv4 header too short")
        (
            first_byte,
            tos,
            total_length,
            identification,
            flags_frag,
            ttl,
            protocol,
            checksum,
            src_int,
            dst_int,
        ) = struct.unpack(cls._FORMAT, data[: cls.SIZE])
        hdr = cls(
            total_length=total_length,
            identification=identification,
            flags=(flags_frag >> 13) & 0x7,
            fragment_offset=flags_frag & 0x1FFF,
            ttl=ttl,
            protocol=protocol,
            src=IPv4Address(src_int),
            dst=IPv4Address(dst_int),
        )
        hdr.tos = tos
        hdr.checksum = checksum
        expected = cls._checksum(data[: cls.SIZE])
        if checksum != expected:
            raise ValueError("IPv4 header checksum mismatch")
        return hdr

    @staticmethod
    def _checksum(data: bytes) -> int:
        if len(data) % 2 == 1:
            data = data + b"\x00"
        total = 0
        for i in range(0, len(data), 2):
            word = (data[i] << 8) + data[i + 1]
            total += word
        while total >> 16:
            total = (total & 0xFFFF) + (total >> 16)
        return ~total & 0xFFFF


class IPv4Network:
    """CIDR subnet calculations."""

    def __init__(self, network_address: IPv4Address | str, prefix_length: int) -> None:
        if not 0 <= prefix_length <= 32:
            raise ValueError("prefix length must be 0..32")
        self.prefix_length = prefix_length
        mask = (0xFFFFFFFF << (32 - prefix_length)) & 0xFFFFFFFF
        addr_int = IPv4Address(network_address).value if isinstance(network_address, (str, int)) else network_address.value
        net_int = addr_int & mask
        self.network_address = IPv4Address(net_int)
        self.netmask = IPv4Address(mask)
        host_bits = 32 - prefix_length
        self._broadcast = IPv4Address(net_int | ((1 << host_bits) - 1))
        self._host_count = (1 << host_bits) - 2 if host_bits >= 1 else 0

    def __contains__(self, address: IPv4Address | str) -> bool:
        if isinstance(address, str):
            addr = IPv4Address(address)
        else:
            addr = address
        mask = self.netmask.value
        return (addr.value & mask) == self.network_address.value

    def broadcast(self) -> IPv4Address:
        return self._broadcast

    def host_count(self) -> int:
        return self._host_count

    def first_usable(self) -> IPv4Address:
        if self.prefix_length >= 31:
            raise ValueError("no usable hosts for /31 or /32")
        return IPv4Address(self.network_address.value + 1)

    def last_usable(self) -> IPv4Address:
        if self.prefix_length >= 31:
            raise ValueError("no usable hosts for /31 or /32")
        return IPv4Address(self._broadcast.value - 1)

    def hosts(self) -> Iterator[IPv4Address]:
        if self._host_count <= 0:
            return
        for i in range(1, self._host_count + 1):
            yield IPv4Address(self.network_address.value + i)

    def subnets(self, new_prefix: int) -> list["IPv4Network"]:
        if not self.prefix_length < new_prefix <= 32:
            raise ValueError("new prefix must be longer than current prefix")
        count = 1 << (new_prefix - self.prefix_length)
        step = 1 << (32 - new_prefix)
        base = self.network_address.value
        return [
            IPv4Network(IPv4Address(base + i * step), new_prefix)
            for i in range(count)
        ]

    def allocate_for_hosts(self, needed_hosts: int) -> "IPv4Network":
        """Allocate the smallest subnet from this network that fits needed_hosts."""
        if needed_hosts < 0:
            raise ValueError("needed_hosts must be non-negative")
        if needed_hosts == 0:
            return IPv4Network(self.network_address, 32)
        required = needed_hosts + 2  # network and broadcast
        host_bits = 0
        while (1 << host_bits) < required:
            host_bits += 1
        new_prefix = 32 - host_bits
        if new_prefix < self.prefix_length:
            raise ValueError("parent network too small for requested hosts")
        return IPv4Network(self.network_address, new_prefix)

    def __repr__(self) -> str:
        return f"IPv4Network('{self.network_address}/{self.prefix_length}')"


class ARPTable:
    """A simple IP-to-MAC address resolution cache."""

    def __init__(self) -> None:
        self._entries: dict[IPv4Address, str] = {}

    def learn(self, ip: IPv4Address | str, mac: str) -> None:
        self._entries[IPv4Address(ip) if isinstance(ip, str) else ip] = mac

    def resolve(self, ip: IPv4Address | str) -> str | None:
        return self._entries.get(IPv4Address(ip) if isinstance(ip, str) else ip)

    def entries(self) -> dict[str, str]:
        return {str(ip): mac for ip, mac in self._entries.items()}


class DHCPServer:
    """A minimal DHCP lease allocator."""

    def __init__(self, network: IPv4Network) -> None:
        self.network = network
        self._leased: dict[IPv4Address, str | None] = {}
        self._pool = list(network.hosts())

    def request_lease(self, client_id: str | None = None) -> IPv4Address:
        for ip in self._pool:
            if ip not in self._leased:
                self._leased[ip] = client_id
                return ip
        raise RuntimeError("DHCP address pool exhausted")

    def release(self, ip: IPv4Address | str) -> None:
        addr = IPv4Address(ip) if isinstance(ip, str) else ip
        if addr in self._leased:
            del self._leased[addr]

    def leased_addresses(self) -> set[str]:
        return {str(ip) for ip in self._leased}


class NATTable:
    """Inside-to-outside NAT translation table."""

    def __init__(self, public_ip: IPv4Address | str) -> None:
        self.public_ip = IPv4Address(public_ip) if isinstance(public_ip, str) else public_ip
        self._inside_to_outside: dict[tuple[IPv4Address, int], int] = {}
        self._outside_to_inside: dict[int, tuple[IPv4Address, int]] = {}
        self._next_port = 1024

    def translate_outbound(
        self, inside_ip: IPv4Address | str, inside_port: int
    ) -> tuple[IPv4Address, int]:
        addr = IPv4Address(inside_ip) if isinstance(inside_ip, str) else inside_ip
        key = (addr, inside_port)
        if key not in self._inside_to_outside:
            outside_port = self._next_port
            self._next_port += 1
            self._inside_to_outside[key] = outside_port
            self._outside_to_inside[outside_port] = key
        outside_port = self._inside_to_outside[key]
        return (self.public_ip, outside_port)

    def translate_inbound(self, outside_port: int) -> tuple[IPv4Address, int]:
        if outside_port not in self._outside_to_inside:
            raise KeyError("no NAT entry for outside port")
        return self._outside_to_inside[outside_port]

    def mappings(self) -> dict[str, tuple[str, int]]:
        return {
            f"{inside_ip}:{inside_port}": (str(self.public_ip), outside_port)
            for (inside_ip, inside_port), outside_port in self._inside_to_outside.items()
        }


@dataclass
class ICMPPacket:
    """A simplified ICMP echo request/reply packet."""

    type_: int  # 8 = echo request, 0 = echo reply
    code: int
    identifier: int
    sequence: int
    payload: bytes = field(default_factory=bytes)

    def pack(self) -> bytes:
        header = struct.pack(">BBHHH", self.type_, self.code, 0, self.identifier, self.sequence)
        checksum = IPv4Header._checksum(header + self.payload)
        return struct.pack(">BBHHH", self.type_, self.code, checksum, self.identifier, self.sequence) + self.payload

    @classmethod
    def parse(cls, data: bytes) -> "ICMPPacket":
        if len(data) < 8:
            raise ValueError("ICMP packet too short")
        type_, code, checksum, ident, seq = struct.unpack(">BBHHH", data[:8])
        expected = IPv4Header._checksum(data[:2] + b"\x00\x00" + data[4:])
        if checksum != expected:
            raise ValueError("ICMP checksum mismatch")
        return cls(type_, code, ident, seq, data[8:])

    def reply(self) -> "ICMPPacket":
        if self.type_ != 8:
            raise ValueError("only echo requests can be replied to")
        return ICMPPacket(0, 0, self.identifier, self.sequence, self.payload)


def _demo() -> None:
    print("=== IPv4 address conversion ===")
    addr = IPv4Address("192.168.1.10")
    print(f"{addr} as integer: {addr.value}")
    print(f"integer {addr.value} as address: {addr}")

    print("\n=== IPv4 header pack/parse ===")
    hdr = IPv4Header(
        total_length=40,
        identification=0x1234,
        flags=0b010,
        fragment_offset=0,
        ttl=64,
        protocol=6,
        src=IPv4Address("10.0.0.1"),
        dst=IPv4Address("10.0.0.2"),
    )
    packed = hdr.pack()
    print(f"packed header bytes: {packed.hex()}")
    parsed = IPv4Header.parse(packed)
    print(f"parsed header: src={parsed.src}, dst={parsed.dst}, ttl={parsed.ttl}, checksum={parsed.checksum:#06x}")

    print("\n=== Subnet calculation ===")
    net = IPv4Network("192.168.1.0", 24)
    print(f"network: {net.network_address}/{net.prefix_length}")
    print(f"netmask: {net.netmask}")
    print(f"broadcast: {net.broadcast()}")
    print(f"first usable: {net.first_usable()}")
    print(f"last usable: {net.last_usable()}")
    print(f"usable hosts: {net.host_count()}")
    print(f"192.168.1.50 in network? {IPv4Address('192.168.1.50') in net}")

    print("\n=== VLSM allocation ===")
    parent = IPv4Network("172.16.0.0", 16)
    subnets = [
        ("Engineering", 120),
        ("Sales", 60),
        ("HR", 30),
        ("Guest", 14),
    ]
    cursor = parent.network_address.value
    for name, hosts in subnets:
        # Find the smallest block that fits the requested hosts.
        temp = IPv4Network(IPv4Address(cursor), 32).allocate_for_hosts(hosts)
        block_size = 1 << (32 - temp.prefix_length)
        # Align cursor to the block boundary for VLSM correctness.
        cursor = ((cursor + block_size - 1) // block_size) * block_size
        block = IPv4Network(IPv4Address(cursor), temp.prefix_length)
        print(f"{name}: {block} hosts={block.host_count()} size={block_size}")
        cursor += block_size

    print("\n=== ARP ===")
    arp = ARPTable()
    arp.learn("192.168.1.1", "aa:bb:cc:dd:ee:01")
    arp.learn("192.168.1.2", "aa:bb:cc:dd:ee:02")
    print(f"resolve 192.168.1.2: {arp.resolve('192.168.1.2')}")
    print(f"resolve 192.168.1.99: {arp.resolve('192.168.1.99')}")

    print("\n=== DHCP ===")
    dhcp = DHCPServer(IPv4Network("10.0.0.0", 29))
    leases = [dhcp.request_lease(f"client-{i}") for i in range(5)]
    print(f"leased: {[str(ip) for ip in leases]}")
    print(f"available left: {dhcp.network.host_count() - len(dhcp.leased_addresses())}")
    dhcp.release(leases[2])
    print(f"after release: {sorted(dhcp.leased_addresses())}")

    print("\n=== NAT ===")
    nat = NATTable("203.0.113.1")
    pub1 = nat.translate_outbound("192.168.1.10", 54321)
    pub2 = nat.translate_outbound("192.168.1.11", 54321)
    print(f"192.168.1.10:54321 -> {pub1[0]}:{pub1[1]}")
    print(f"192.168.1.11:54321 -> {pub2[0]}:{pub2[1]}")
    inside = nat.translate_inbound(pub1[1])
    print(f"reverse {pub2[1]} -> {inside[0]}:{inside[1]}")

    print("\n=== ICMP ping ===")
    echo = ICMPPacket(8, 0, 0xABCD, 1, b"hello")
    reply = echo.reply()
    print(f"echo type={echo.type_}, reply type={reply.type_}, ident={reply.identifier:#06x}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
