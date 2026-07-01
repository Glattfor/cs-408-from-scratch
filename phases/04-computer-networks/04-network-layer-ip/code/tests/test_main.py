"""Tests for the network layer IP implementation."""

import unittest

from main import (
    ARPTable,
    DHCPServer,
    ICMPPacket,
    IPv4Address,
    IPv4Header,
    IPv4Network,
    NATTable,
)


class TestIPv4Address(unittest.TestCase):
    def test_dotted_to_int(self) -> None:
        self.assertEqual(IPv4Address("192.168.1.1").value, 0xC0A80101)

    def test_int_to_dotted(self) -> None:
        self.assertEqual(str(IPv4Address(0xFFFFFFFF)), "255.255.255.255")

    def test_edge_addresses(self) -> None:
        self.assertEqual(str(IPv4Address("0.0.0.0")), "0.0.0.0")
        self.assertEqual(str(IPv4Address("255.255.255.255")), "255.255.255.255")

    def test_invalid_formats(self) -> None:
        with self.assertRaises(ValueError):
            IPv4Address("192.168.1")
        with self.assertRaises(ValueError):
            IPv4Address("192.168.1.256")
        with self.assertRaises(ValueError):
            IPv4Address("192.168.1.a")


class TestIPv4Header(unittest.TestCase):
    def test_pack_parse_roundtrip(self) -> None:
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
        self.assertEqual(len(packed), IPv4Header.SIZE)
        parsed = IPv4Header.parse(packed)
        self.assertEqual(parsed.src, IPv4Address("10.0.0.1"))
        self.assertEqual(parsed.dst, IPv4Address("10.0.0.2"))
        self.assertEqual(parsed.ttl, 64)
        self.assertEqual(parsed.protocol, 6)

    def test_checksum_detects_corruption(self) -> None:
        hdr = IPv4Header(
            total_length=40,
            identification=0x1234,
            flags=0,
            fragment_offset=0,
            ttl=64,
            protocol=6,
            src=IPv4Address("10.0.0.1"),
            dst=IPv4Address("10.0.0.2"),
        )
        packed = bytearray(hdr.pack())
        packed[8] ^= 0xFF  # corrupt TTL
        with self.assertRaises(ValueError):
            IPv4Header.parse(bytes(packed))

    def test_header_too_short(self) -> None:
        with self.assertRaises(ValueError):
            IPv4Header.parse(b"\x45" * 10)


class TestIPv4Network(unittest.TestCase):
    def test_class_c_subnet(self) -> None:
        net = IPv4Network("192.168.1.0", 24)
        self.assertEqual(net.network_address, IPv4Address("192.168.1.0"))
        self.assertEqual(net.netmask, IPv4Address("255.255.255.0"))
        self.assertEqual(net.broadcast(), IPv4Address("192.168.1.255"))
        self.assertEqual(net.first_usable(), IPv4Address("192.168.1.1"))
        self.assertEqual(net.last_usable(), IPv4Address("192.168.1.254"))
        self.assertEqual(net.host_count(), 254)

    def test_contains(self) -> None:
        net = IPv4Network("10.0.0.0", 8)
        self.assertIn(IPv4Address("10.1.2.3"), net)
        self.assertIn("10.255.255.255", net)
        self.assertNotIn(IPv4Address("11.0.0.1"), net)

    def test_subnets(self) -> None:
        net = IPv4Network("192.168.0.0", 24)
        halves = net.subnets(25)
        self.assertEqual(len(halves), 2)
        self.assertEqual(halves[0].network_address, IPv4Address("192.168.0.0"))
        self.assertEqual(halves[1].network_address, IPv4Address("192.168.0.128"))
        self.assertEqual(halves[0].host_count(), 126)

    def test_allocate_for_hosts(self) -> None:
        net = IPv4Network("172.16.0.0", 16)
        block = net.allocate_for_hosts(60)
        self.assertEqual(block.prefix_length, 26)
        self.assertEqual(block.host_count(), 62)

    def test_slash_thirty_one_no_usable_hosts(self) -> None:
        net = IPv4Network("192.168.1.0", 31)
        with self.assertRaises(ValueError):
            net.first_usable()


class TestARPTable(unittest.TestCase):
    def test_learn_and_resolve(self) -> None:
        table = ARPTable()
        table.learn("192.168.1.1", "aa:bb:cc:dd:ee:01")
        self.assertEqual(table.resolve("192.168.1.1"), "aa:bb:cc:dd:ee:01")
        self.assertIsNone(table.resolve("192.168.1.2"))


class TestDHCPServer(unittest.TestCase):
    def test_lease_and_release(self) -> None:
        server = DHCPServer(IPv4Network("192.168.1.0", 30))
        lease = server.request_lease("client-a")
        self.assertIn(str(lease), server.leased_addresses())
        server.release(lease)
        self.assertNotIn(str(lease), server.leased_addresses())

    def test_pool_exhaustion(self) -> None:
        server = DHCPServer(IPv4Network("192.168.1.0", 30))
        # /30 has 2 usable hosts.
        server.request_lease("client-a")
        server.request_lease("client-b")
        with self.assertRaises(RuntimeError):
            server.request_lease("client-c")


class TestNATTable(unittest.TestCase):
    def test_outbound_translation(self) -> None:
        nat = NATTable("203.0.113.1")
        pub = nat.translate_outbound("192.168.1.10", 54321)
        self.assertEqual(pub[0], IPv4Address("203.0.113.1"))
        self.assertGreaterEqual(pub[1], 1024)

    def test_same_inside_tuple_same_outside_port(self) -> None:
        nat = NATTable("203.0.113.1")
        pub1 = nat.translate_outbound("192.168.1.10", 54321)
        pub2 = nat.translate_outbound("192.168.1.10", 54321)
        self.assertEqual(pub1, pub2)

    def test_inbound_reverse(self) -> None:
        nat = NATTable("203.0.113.1")
        _, outside_port = nat.translate_outbound("192.168.1.10", 54321)
        inside = nat.translate_inbound(outside_port)
        self.assertEqual(inside, (IPv4Address("192.168.1.10"), 54321))

    def test_inbound_missing_raises(self) -> None:
        nat = NATTable("203.0.113.1")
        with self.assertRaises(KeyError):
            nat.translate_inbound(9999)


class TestICMPPacket(unittest.TestCase):
    def test_echo_request_reply(self) -> None:
        echo = ICMPPacket(8, 0, 0xABCD, 1, b"ping")
        reply = echo.reply()
        self.assertEqual(reply.type_, 0)
        self.assertEqual(reply.code, 0)
        self.assertEqual(reply.identifier, echo.identifier)
        self.assertEqual(reply.payload, echo.payload)

    def test_pack_parse_roundtrip(self) -> None:
        echo = ICMPPacket(8, 0, 0x1234, 5, b"hello")
        parsed = ICMPPacket.parse(echo.pack())
        self.assertEqual(parsed.type_, echo.type_)
        self.assertEqual(parsed.code, echo.code)
        self.assertEqual(parsed.identifier, echo.identifier)
        self.assertEqual(parsed.sequence, echo.sequence)
        self.assertEqual(parsed.payload, echo.payload)

    def test_checksum_mismatch(self) -> None:
        echo = ICMPPacket(8, 0, 0x1234, 5, b"hello")
        data = bytearray(echo.pack())
        data[2] ^= 0xFF
        with self.assertRaises(ValueError):
            ICMPPacket.parse(bytes(data))


if __name__ == "__main__":
    unittest.main()
