"""Tests for the from-scratch UDP implementation."""

import unittest

from main import (
    UDPPortUnreachable,
    UDPDatagram,
    UDPTransport,
    udp_checksum,
    verify_checksum,
)


class TestUDPDatagram(unittest.TestCase):
    def test_pack_and_unpack(self) -> None:
        payload = b"hello"
        dg = UDPDatagram(12345, 53, payload, 0xBEEF)
        raw = dg.to_bytes()
        parsed = UDPDatagram.from_bytes(raw)
        self.assertEqual(parsed.source_port, 12345)
        self.assertEqual(parsed.dest_port, 53)
        self.assertEqual(parsed.length, 8 + len(payload))
        self.assertEqual(parsed.checksum, 0xBEEF)
        self.assertEqual(parsed.payload, payload)

    def test_parse_too_short(self) -> None:
        with self.assertRaises(ValueError):
            UDPDatagram.from_bytes(b"\x00\x00")

    def test_parse_length_mismatch(self) -> None:
        # Length field says 20 but only 8 bytes are present.
        raw = b"\x00\x00\x00\x35\x00\x14\x00\x00"
        with self.assertRaises(ValueError):
            UDPDatagram.from_bytes(raw)

    def test_port_validation(self) -> None:
        with self.assertRaises(ValueError):
            UDPDatagram(-1, 53, b"")
        with self.assertRaises(ValueError):
            UDPDatagram(0, 65536, b"")

    def test_empty_payload(self) -> None:
        dg = UDPDatagram(0, 0, b"")
        self.assertEqual(dg.length, 8)
        parsed = UDPDatagram.from_bytes(dg.to_bytes())
        self.assertEqual(parsed.payload, b"")


class TestUDPChecksum(unittest.TestCase):
    def test_checksum_verifies(self) -> None:
        payload = b"DNS query"
        dg = UDPDatagram(5000, 53, payload)
        dg.checksum = udp_checksum(dg, "192.168.1.10", "8.8.8.8")
        self.assertTrue(verify_checksum(dg, "192.168.1.10", "8.8.8.8"))

    def test_checksum_detects_corruption(self) -> None:
        payload = b"DNS query"
        dg = UDPDatagram(5000, 53, payload)
        dg.checksum = udp_checksum(dg, "192.168.1.10", "8.8.8.8")
        corrupted = UDPDatagram(5000, 53, b"DNS quirY", dg.checksum)
        self.assertFalse(verify_checksum(corrupted, "192.168.1.10", "8.8.8.8"))

    def test_zero_checksum_disabled(self) -> None:
        dg = UDPDatagram(5000, 53, b"anything", 0)
        self.assertTrue(verify_checksum(dg, "192.168.1.10", "8.8.8.8"))

    def test_odd_length_payload(self) -> None:
        payload = b"odd"
        dg = UDPDatagram(5000, 53, payload)
        dg.checksum = udp_checksum(dg, "192.168.1.10", "8.8.8.8")
        self.assertTrue(verify_checksum(dg, "192.168.1.10", "8.8.8.8"))

    def test_different_addresses_change_checksum(self) -> None:
        payload = b"x"
        dg = UDPDatagram(5000, 53, payload)
        c1 = udp_checksum(dg, "192.168.1.10", "8.8.8.8")
        c2 = udp_checksum(dg, "10.0.0.1", "8.8.8.8")
        self.assertNotEqual(c1, c2)


class TestUDPTransport(unittest.TestCase):
    def test_send_and_receive(self) -> None:
        transport = UDPTransport()
        transport.bind("host", 1000)
        transport.bind("host", 2000)
        transport.send(b"ping", ("host", 1000), ("host", 2000))
        received = transport.recv(("host", 2000))
        self.assertEqual(received.payload, b"ping")
        self.assertEqual(received.source_port, 1000)
        self.assertEqual(received.dest_port, 2000)

    def test_demultiplexing(self) -> None:
        transport = UDPTransport()
        transport.bind("host", 53)
        transport.bind("host", 67)
        transport.send(b"dns", ("host", 67), ("host", 53))
        transport.send(b"dhcp", ("host", 53), ("host", 67))
        self.assertEqual(transport.recv(("host", 53)).payload, b"dns")
        self.assertEqual(transport.recv(("host", 67)).payload, b"dhcp")

    def test_port_unreachable(self) -> None:
        transport = UDPTransport()
        transport.bind("host", 1000)
        with self.assertRaises(UDPPortUnreachable):
            transport.send(b"ping", ("host", 1000), ("host", 9999))

    def test_bind_same_address_fails(self) -> None:
        transport = UDPTransport()
        transport.bind("host", 1000)
        with self.assertRaises(ValueError):
            transport.bind("host", 1000)

    def test_recv_empty_queue(self) -> None:
        transport = UDPTransport()
        transport.bind("host", 1000)
        with self.assertRaises(IndexError):
            transport.recv(("host", 1000))


if __name__ == "__main__":
    unittest.main()
