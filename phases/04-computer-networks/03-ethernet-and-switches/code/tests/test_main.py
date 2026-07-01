"""Tests for MAC addresses, Ethernet frames, learning switch, and CSMA/CD."""

import random
import unittest

from main import (
    ETHERTYPE_ARP,
    ETHERTYPE_IPV4,
    EthernetFrame,
    MacAddress,
    Switch,
    csma_cd_transmit,
)


class TestMacAddress(unittest.TestCase):
    def test_parse_colon_and_hyphen(self) -> None:
        a = MacAddress("00:1A:2B:3C:4D:5E")
        b = MacAddress("00-1A-2B-3C-4D-5E")
        self.assertEqual(a, b)
        self.assertEqual(str(a), "00:1a:2b:3c:4d:5e")

    def test_broadcast_and_multicast(self) -> None:
        broadcast = MacAddress("FF:FF:FF:FF:FF:FF")
        multicast = MacAddress("01:00:5E:00:00:01")
        unicast = MacAddress("00:11:22:33:44:55")
        self.assertTrue(broadcast.is_broadcast)
        self.assertFalse(broadcast.is_multicast)
        self.assertTrue(multicast.is_multicast)
        self.assertFalse(unicast.is_broadcast)
        self.assertFalse(unicast.is_multicast)

    def test_int_roundtrip(self) -> None:
        value = 0x001122334455
        self.assertEqual(int(MacAddress(value)), value)

    def test_invalid_addresses(self) -> None:
        with self.assertRaises(ValueError):
            MacAddress("00:1A:2B:3C:4D")  # too short
        with self.assertRaises(ValueError):
            MacAddress("00:1A:2B:3C:4D:5E:60")  # too long
        with self.assertRaises(ValueError):
            MacAddress("00:1A:2B:3C:4D:ZZ")
        with self.assertRaises(ValueError):
            MacAddress(1 << 48)  # out of range


class TestEthernetFrame(unittest.TestCase):
    def test_build_parse_roundtrip(self) -> None:
        frame = EthernetFrame(
            dst=MacAddress("00:11:22:33:44:55"),
            src=MacAddress("00:AA:BB:CC:DD:EE"),
            ethertype=ETHERTYPE_IPV4,
            payload=b"payload",
        )
        raw = frame.build()
        parsed = EthernetFrame.parse(raw)
        self.assertEqual(parsed.dst, frame.dst)
        self.assertEqual(parsed.src, frame.src)
        self.assertEqual(parsed.ethertype, frame.ethertype)
        self.assertEqual(parsed.payload, frame.payload)

    def test_broadcast_frame(self) -> None:
        frame = EthernetFrame(
            dst=MacAddress("FF:FF:FF:FF:FF:FF"),
            src=MacAddress("00:00:00:00:00:01"),
            ethertype=ETHERTYPE_ARP,
            payload=b"who has 10.0.0.1?",
        )
        raw = frame.build()
        parsed = EthernetFrame.parse(raw)
        self.assertTrue(parsed.dst.is_broadcast)

    def test_fcs_detects_corruption(self) -> None:
        frame = EthernetFrame(
            dst=MacAddress("00:11:22:33:44:55"),
            src=MacAddress("00:AA:BB:CC:DD:EE"),
            ethertype=ETHERTYPE_IPV4,
            payload=b"payload",
        )
        raw = frame.build(corrupt_fcs=True)
        with self.assertRaises(ValueError):
            EthernetFrame.parse(raw)

    def test_frame_too_short(self) -> None:
        with self.assertRaises(ValueError):
            EthernetFrame.parse(b"\x00" * 10)

    def test_invalid_ethertype(self) -> None:
        with self.assertRaises(ValueError):
            EthernetFrame(
                dst=MacAddress("00:11:22:33:44:55"),
                src=MacAddress("00:AA:BB:CC:DD:EE"),
                ethertype=0x1FFFF,
                payload=b"",
            )


class TestSwitch(unittest.TestCase):
    def test_learn_source_and_forward_known(self) -> None:
        switch = Switch(ports=4)
        h1 = MacAddress("00:00:00:00:00:01")
        h2 = MacAddress("00:00:00:00:00:02")

        # h1 on port 0 talks to h2 (unknown); frame is flooded.
        f1 = EthernetFrame(dst=h2, src=h1, ethertype=ETHERTYPE_IPV4, payload=b"hi")
        self.assertEqual(len(switch.receive(0, f1)), 3)
        self.assertIn(h1, switch.table)
        self.assertEqual(switch.table[h1], 0)

        # h2 replies to h1 from port 1; switch now knows both and forwards.
        f2 = EthernetFrame(dst=h1, src=h2, ethertype=ETHERTYPE_IPV4, payload=b"reply")
        out = switch.receive(1, f2)
        self.assertEqual(out, [(0, f2)])

    def test_flood_broadcast(self) -> None:
        switch = Switch(ports=3)
        h1 = MacAddress("00:00:00:00:00:01")
        broadcast = MacAddress("FF:FF:FF:FF:FF:FF")
        frame = EthernetFrame(dst=broadcast, src=h1, ethertype=ETHERTYPE_ARP, payload=b"arp")
        out = switch.receive(0, frame)
        self.assertEqual([p for p, _ in out], [1, 2])

    def test_drop_same_port(self) -> None:
        switch = Switch(ports=3)
        h1 = MacAddress("00:00:00:00:00:01")
        h2 = MacAddress("00:00:00:00:00:02")
        # Learn both on the same port.
        switch.receive(0, EthernetFrame(dst=h2, src=h1, ethertype=ETHERTYPE_IPV4, payload=b"a"))
        switch.receive(0, EthernetFrame(dst=h1, src=h2, ethertype=ETHERTYPE_IPV4, payload=b"b"))
        # h1 sends to h2, both known on port 0 -> drop.
        out = switch.receive(0, EthernetFrame(dst=h2, src=h1, ethertype=ETHERTYPE_IPV4, payload=b"c"))
        self.assertEqual(out, [])

    def test_invalid_port(self) -> None:
        switch = Switch(ports=2)
        frame = EthernetFrame(
            dst=MacAddress("FF:FF:FF:FF:FF:FF"),
            src=MacAddress("00:00:00:00:00:01"),
            ethertype=ETHERTYPE_IPV4,
            payload=b"x",
        )
        with self.assertRaises(ValueError):
            switch.receive(5, frame)

    def test_table_updates_on_port_change(self) -> None:
        switch = Switch(ports=3)
        h1 = MacAddress("00:00:00:00:00:01")
        switch.receive(0, EthernetFrame(dst=MacAddress("FF:FF:FF:FF:FF:FF"), src=h1, ethertype=ETHERTYPE_ARP, payload=b"a"))
        self.assertEqual(switch.table[h1], 0)
        switch.receive(1, EthernetFrame(dst=MacAddress("FF:FF:FF:FF:FF:FF"), src=h1, ethertype=ETHERTYPE_ARP, payload=b"b"))
        self.assertEqual(switch.table[h1], 1)


class TestCSMA_CD(unittest.TestCase):
    def test_defer_when_busy(self) -> None:
        action, backoff = csma_cd_transmit(1, attempts=1, medium_busy=True, other_transmitters=[])
        self.assertEqual(action, "defer")
        self.assertEqual(backoff, 0)

    def test_success_when_alone(self) -> None:
        action, backoff = csma_cd_transmit(1, attempts=1, medium_busy=False, other_transmitters=[])
        self.assertEqual(action, "success")
        self.assertEqual(backoff, 0)

    def test_collision_backoff_range(self) -> None:
        rng = random.Random(42)
        for attempt in range(1, 12):
            action, backoff = csma_cd_transmit(
                1,
                attempts=attempt,
                medium_busy=False,
                other_transmitters=[2, 3],
                rng=rng,
            )
            self.assertEqual(action, "collision")
            k = min(attempt, 10)
            self.assertTrue(0 <= backoff <= (1 << k) - 1)


if __name__ == "__main__":
    unittest.main()
