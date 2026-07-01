"""Tests for the network-models stack simulation."""

import unittest

from main import Layer, NetworkStack, OSI_LAYERS, Pdu


class TestLayer(unittest.TestCase):
    def test_header_format(self) -> None:
        layer = Layer("Transport", 4, "Transport", "segment", ("TCP", "UDP"))
        self.assertEqual(layer.header("TCP"), "Transport:segment:TCP")


class TestNetworkStack(unittest.TestCase):
    def test_encapsulate_preserves_payload(self) -> None:
        stack = NetworkStack()
        outer = stack.encapsulate("hello")
        self.assertEqual(outer.top_payload, "hello")

    def test_encapsulate_decapsulate_roundtrip(self) -> None:
        stack = NetworkStack()
        payload = "GET /"
        protocols = {"Transport": "TCP", "Network": "IP"}
        outer = stack.encapsulate(payload, protocols)
        self.assertEqual(stack.decapsulate(outer), payload)

    def test_layer_counts(self) -> None:
        self.assertEqual(len(OSI_LAYERS), 7)
        tcpip_layers = [layer for layer in OSI_LAYERS if layer.tcpip_name is not None]
        self.assertEqual(len(tcpip_layers), 5)

    def test_protocol_override(self) -> None:
        stack = NetworkStack()
        outer = stack.encapsulate("x", {"Transport": "UDP"})
        current: Pdu | str = outer
        found = False
        while isinstance(current, Pdu):
            if current.layer.name == "Transport":
                self.assertEqual(current.protocol, "UDP")
                found = True
                break
            current = current.payload
        self.assertTrue(found, "Transport layer not found in encapsulated payload")

    def test_default_protocols(self) -> None:
        outer = NetworkStack().encapsulate("ping")
        current: Pdu | str = outer
        while isinstance(current, Pdu):
            if current.layer.name == "Application":
                self.assertEqual(current.protocol, "HTTP")
                break
            current = current.payload
        else:
            self.fail("Application layer not found")

    def test_decapsulate_rejects_string(self) -> None:
        stack = NetworkStack()
        with self.assertRaises(TypeError):
            stack.decapsulate("raw bits")

    def test_pdu_string_contains_all_layers(self) -> None:
        outer = NetworkStack().encapsulate(
            "hi",
            {"Application": "HTTP", "Transport": "TCP"},
        )
        s = str(outer)
        self.assertIn("Physical", s)
        self.assertIn("HTTP", s)
        self.assertIn("hi", s)

    def test_empty_payload_roundtrip(self) -> None:
        stack = NetworkStack()
        self.assertEqual(stack.decapsulate(stack.encapsulate("")), "")


if __name__ == "__main__":
    unittest.main()
