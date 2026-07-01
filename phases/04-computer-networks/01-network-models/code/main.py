"""
Network Models — OSI seven-layer vs TCP/IP five-layer model, encapsulation, PDUs.

Lesson docs: phases/04-computer-networks/01-network-models/docs/en.md
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Layer:
    """One layer in a network reference model."""

    name: str
    osi_number: int
    tcpip_name: str | None
    pdu: str
    protocols: tuple[str, ...]

    def header(self, protocol: str) -> str:
        return f"{self.name}:{self.pdu}:{protocol}"


# Top-down order: application first, physical last.
OSI_LAYERS: tuple[Layer, ...] = (
    Layer("Application", 7, "Application", "message", ("HTTP", "DNS", "SMTP", "FTP")),
    Layer("Presentation", 6, None, "message", ("TLS", "ASCII", "JPEG")),
    Layer("Session", 5, None, "message", ("NetBIOS", "RPC")),
    Layer("Transport", 4, "Transport", "segment", ("TCP", "UDP")),
    Layer("Network", 3, "Network", "packet", ("IP", "ICMP", "OSPF")),
    Layer("Data Link", 2, "Data Link", "frame", ("Ethernet", "PPP", "ARP")),
    Layer("Physical", 1, "Physical", "bits", ("USB", "fiber", "radio")),
)


@dataclass
class Pdu:
    """A protocol data unit: a layer header plus the payload from above."""

    layer: Layer
    protocol: str
    payload: "Pdu | str"

    def __str__(self) -> str:
        return f"[{self.layer.header(self.protocol)}]{self.payload}"

    @property
    def top_payload(self) -> str:
        current: Pdu | str = self
        while isinstance(current, Pdu):
            current = current.payload
        return current


class NetworkStack:
    """A layered stack that encapsulates and decapsulates messages."""

    def __init__(self, layers: tuple[Layer, ...] = OSI_LAYERS) -> None:
        self.layers = layers

    def encapsulate(
        self,
        payload: str,
        protocols: dict[str, str] | None = None,
    ) -> Pdu:
        """Walk down the stack, prepending a header at every layer."""
        protocols = protocols or {}
        current: Pdu | str = payload
        for layer in self.layers:
            protocol = protocols.get(
                layer.name,
                layer.protocols[0] if layer.protocols else "",
            )
            current = Pdu(layer, protocol, current)
        return current

    def decapsulate(self, pdu: Pdu | str) -> str:
        """Walk back up the stack, returning the original payload."""
        if isinstance(pdu, str):
            raise TypeError("decapsulate expects a Pdu object; use encapsulate first")
        return pdu.top_payload

    def trace(self, payload: str, protocols: dict[str, str] | None = None) -> None:
        """Print the PDU at every layer, top down."""
        outer = self.encapsulate(payload, protocols)
        layers: list[str] = []
        current: Pdu | str = outer
        while isinstance(current, Pdu):
            layers.append(
                f"  {current.layer.name:14} PDU={current.layer.pdu:10} "
                f"proto={current.protocol}"
            )
            current = current.payload
        layers.append(f"  {'Payload':14} {current!r}")
        print("\n".join(reversed(layers)))


def _print_model_map() -> None:
    print("=== OSI 7-layer vs TCP/IP 5-layer ===")
    print(f"{'#':<3} {'OSI layer':<14} {'TCP/IP layer':<14} {'PDU':<10} Protocols")
    for layer in OSI_LAYERS:
        tcpip = layer.tcpip_name or "—"
        protos = ", ".join(layer.protocols[:3])
        print(f"{layer.osi_number:<3} {layer.name:<14} {tcpip:<14} {layer.pdu:<10} {protos}")


def _demo() -> None:
    _print_model_map()

    print("\n=== Encapsulation trace ===")
    stack = NetworkStack()
    message = "GET /index.html HTTP/1.1"
    protocols = {
        "Application": "HTTP",
        "Transport": "TCP",
        "Network": "IP",
        "Data Link": "Ethernet",
        "Physical": "fiber",
    }
    stack.trace(message, protocols)

    outer = stack.encapsulate(message, protocols)
    print("\n=== On-the-wire representation ===")
    print(outer)

    print("\n=== Decapsulation ===")
    recovered = stack.decapsulate(outer)
    print(f"Recovered payload: {recovered!r}")
    assert recovered == message

    print("\n=== 408 quick checks ===")
    print(f"PDU at Transport layer: {OSI_LAYERS[3].pdu}")
    print(f"OSI layer number for IP: {next(l.osi_number for l in OSI_LAYERS if 'IP' in l.protocols)}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
