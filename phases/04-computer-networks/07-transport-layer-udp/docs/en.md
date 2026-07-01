# Transport Layer: UDP

> UDP delivers datagrams with minimal overhead: no handshake, no retransmission, just ports, length, and an optional checksum.

**Type:** Build
**Languages:** Python
**Prerequisites:** [Network Models](/phases/04-computer-networks/01-network-models/), [Transport Layer: TCP](/phases/04-computer-networks/06-transport-layer-tcp/)
**Time:** ~50 minutes

## Learning Objectives

- Describe the UDP datagram format and explain the purpose of each field.
- Compute a UDP checksum from scratch using the IPv4 pseudo-header and one's-complement arithmetic.
- Implement port-based demultiplexing so multiple application conversations share one host.
- Contrast UDP with TCP on connection setup, reliability, flow control, and congestion control.
- Identify 408 exam scenarios where UDP is the correct transport choice.

## The Problem

A media-streaming server wants to send live audio frames to hundreds of clients.  Using a connection-oriented protocol would mean maintaining state for every listener, retransmitting late frames that are no longer useful, and stalling the stream whenever the network jitters.  The application needs a lightweight transport that:

1. Multiplexes many conversations on one host (so the OS knows which process gets which packet).
2. Adds only a small header before payload.
3. Optionally checks for bit errors but does not delay data to recover from them.

UDP solves exactly this by adding port numbers and a checksum to IP's best-effort delivery service.

## Concept

### UDP datagram format

A UDP datagram has an 8-byte header followed by the application payload.

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|     Source Port               |     Destination Port          |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|     Length                    |     Checksum                  |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                              data                              |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

- **Source Port** (16 bits): the sender's port; often optional and set to 0 if unused.
- **Destination Port** (16 bits): the port that identifies the receiving process on the destination host.
- **Length** (16 bits): total length of the UDP datagram in bytes, header + payload, minimum 8.
- **Checksum** (16 bits): one's complement sum over the pseudo-header, UDP header, and payload; may be 0 to disable.

### Ports and demultiplexing

IP delivers a packet to a host.  UDP uses the destination port to decide which local socket receives the payload.

```mermaid
flowchart LR
    IP["IP packet arrives<br/>dst = 192.168.1.5"] --> UDP["UDP layer reads dest port"]
    UDP --> P53["Port 53 → DNS"]
    UDP --> P67["Port 67 → DHCP server"]
    UDP --> P5060["Port 5060 → SIP"]
    UDP --> P_OTHER["Other port → ICMP port unreachable"]
```

### UDP checksum

The checksum is optional in IPv4 (mandatory in IPv6).  When used, it covers:

1. A **pseudo-header** built from the IP layer: source address, destination address, zero byte, protocol byte (17), and UDP length.
2. The UDP header with the checksum field set to 0.
3. The payload, padded with one zero byte if its length is odd.

Calculation uses 16-bit **one's-complement addition**: add all 16-bit words, then add any overflow carry back into the low 16 bits.  The final checksum is the one's complement (bitwise NOT) of that sum.  A receiver recomputes the same sum including the checksum field; a result of all 1 bits means no error was detected.

```mermaid
flowchart TD
    A["Pseudo-header<br/>src IP | dst IP | 0 | 17 | UDP length"] --> B["UDP header<br/>checksum field = 0"]
    B --> C["Payload<br/>pad if odd length"]
    C --> D["Sum all 16-bit words"]
    D --> E["Add carry back"]
    E --> F["One's complement = checksum"]
```

### UDP versus TCP

| Feature | UDP | TCP |
|---|---|---|
| Connection setup | None | 3-way handshake |
| Header size | 8 bytes | 20 bytes minimum |
| Reliability | Best effort; no acks | Sequence numbers, acks, retransmission |
| Ordering | No guarantee | In-order delivery |
| Flow control | None | Sliding window |
| Congestion control | None | Slow start, AIMD |
| Use cases | DNS, VoIP, streaming, gaming | HTTP, FTP, email |

## Build It

Open `code/main.py`.  It contains a from-scratch UDP implementation with three parts:

- `UDPDatagram`: packs and parses the 8-byte UDP header, validates the length field, and exposes `source_port`, `dest_port`, `payload`, and `checksum`.
- `udp_checksum`: computes the one's-complement checksum over a pseudo-header plus the serialized datagram with checksum field cleared.
- `UDPTransport`: a tiny in-process "socket" table that registers endpoints by `(host, port)` and demultiplexes incoming datagrams to the correct receiver.

Study these details:

- **Length semantics:** the `Length` field is the total UDP length, so payload length = length − 8.  The code raises `ValueError` when the field is inconsistent.
- **Checksum field during calculation:** the checksum is temporarily set to 0 so the checksum itself does not influence the checksum.
- **Odd-byte padding:** a trailing zero byte is conceptually appended during summation but never stored in the datagram.
- **Demultiplexing:** `UDPTransport.deliver` looks up the destination endpoint and appends the payload to that endpoint's queue; unknown ports raise a `UDPPortUnreachable` exception that maps to an ICMP port-unreachable in a real stack.

## Use It

Run the demo:

```bash
cd phases/04-computer-networks/07-transport-layer-udp/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try these 408-style exercises:

- Change the payload and predict the new checksum before running the code.
- Corrupt one bit in the payload and verify that `verify_checksum` reports failure.
- Register two sockets on different ports and confirm each receives only its own datagrams.
- Explain why a live-streaming server prefers UDP even though TCP is reliable.

## Complexity Analysis

| Operation | Time | Space |
|---|---|---|
| Serialize a datagram | O(n) where n = payload bytes | O(n) for the byte string |
| Compute checksum | O(n) over header + payload + pseudo-header | O(1) extra |
| Demultiplex a datagram | O(1) dictionary lookup | O(k) for k registered sockets |
| Verify checksum | O(n) | O(1) extra |

The checksum must touch every byte of the protected region, so it is linear in datagram size.

## Exam Notes

- **UDP header is exactly 8 bytes.** Remember source port, destination port, length, checksum — two bytes each.
- **Checksum is optional in IPv4.** A value of 0 means the sender skipped checksum calculation; IPv6 makes it mandatory.
- **Pseudo-header is not transmitted.** It is built from IP fields so that a misrouted datagram fails the checksum and is discarded.
- **UDP length vs. IP total length:** IP total length includes the IP header; UDP length includes only the UDP header and payload.  Payload length = UDP length − 8.
- **No connection state.** UDP has no handshake, no sequence numbers, no flow control, and no congestion control.  If the exam asks about "connectionless transport," the answer is UDP.
- **Common UDP applications:** DNS (port 53), DHCP (ports 67/68), SNMP (port 161), RTP/VoIP, online games, and QUIC's underlying datagram layer.
- **Error handling:** when a UDP datagram arrives for a closed port, the host typically replies with an ICMP "port unreachable" message.
