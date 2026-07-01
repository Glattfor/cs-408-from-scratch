# Network Models

> The internet works because every device agrees on the same layered language: where bits end and messages begin.

**Type:** Learn
**Languages:** Python
**Prerequisites:** None
**Time:** ~45 minutes

## Learning Objectives

- Compare the OSI seven-layer model with the TCP/IP five-layer model.
- Identify the PDU, typical protocols, and device examples at each layer.
- Trace how a message is encapsulated going down a stack and decapsulated going up.
- Explain why layering helps interoperability and troubleshooting.
- Map 408 exam questions to the correct layer from protocol or device clues.

## The Problem

You send an HTTP request. Before it leaves your laptop it becomes a TCP segment, then an IP packet, then an Ethernet frame, then a stream of bits. At the receiver the process runs in reverse. If you cannot name the layer, its PDU, and the order of headers, a 408 networking question can strip away half the points before you even see the numbers.

## Concept

### Why layers?

A network protocol stack divides communication into layers. Each layer:

- Provides a service to the layer above.
- Hides implementation details from layers above and below.
- Adds (or removes) its own control information when data moves down (or up).

This separation makes it possible to swap one layer's technology without redesigning the whole stack. You can replace Ethernet with Wi-Fi at the data-link layer while TCP and HTTP stay unchanged.

### OSI vs TCP/IP

The OSI reference model has seven layers. The TCP/IP five-layer model used in most textbooks collapses OSI's top three application-oriented layers into one application layer.

```mermaid
flowchart LR
    subgraph "OSI 7 layers"
        O1[7 Application]
        O2[6 Presentation]
        O3[5 Session]
        O4[4 Transport]
        O5[3 Network]
        O6[2 Data Link]
        O7[1 Physical]
    end
    subgraph "TCP/IP 5 layers"
        T1[Application]
        T2[Transport]
        T3[Network]
        T4[Data Link]
        T5[Physical]
    end
    O1 --> T1
    O2 --> T1
    O3 --> T1
    O4 --> T2
    O5 --> T3
    O6 --> T4
    O7 --> T5
```

### Encapsulation and PDUs

As data moves down, each layer wraps the payload with a header. The wrapped unit has a different name at each layer:

| Layer | PDU | Example protocol | Typical device |
|---|---|---|---|
| Application | message | HTTP, DNS, SMTP | host |
| Transport | segment/datagram | TCP, UDP | host / firewall |
| Network | packet | IP, ICMP, OSPF | router |
| Data Link | frame | Ethernet, PPP | switch / bridge |
| Physical | bits | USB, fiber, radio | hub / NIC |

The physical layer transmits raw bits; every layer above reinterprets those bits as its own PDU by stripping the header added by its peer layer.

## Build It

Open `code/main.py`. It defines a `Layer` and a `NetworkStack` class. The stack stores layers from application to physical and implements:

- `encapsulate(payload)` — walks down the stack, prepending a header at each layer and recording the PDU name.
- `decapsulate(pdu)` — walks back up, stripping headers and returning the original payload.
- `trace(payload)` — prints the PDU at every layer.

Key implementation details to study:

- The OSI seven-layer list includes Presentation and Session between Application and Transport.
- The TCP/IP five-layer list collapses those two into Application.
- Each header records the layer name, its PDU, and one representative protocol, so the encapsulation string is human-readable.

## Use It

Run the demo:

```bash
cd phases/04-computer-networks/01-network-models/code
python3 main.py
```

The script prints a side-by-side OSI/TCP/IP map, traces an HTTP message through every layer, and then decapsulates it back to the original payload.

Try changing the payload and protocol choices in `main()` to see how the header chain changes.

## Complexity Analysis

Modeling each layer as a constant-time wrapping operation, encapsulating through `k` layers costs O(k) time and O(k) extra space for the headers. Since `k` is a small constant (5 or 7), the practical cost is O(1) per message.

## Exam Notes

- Learn the layer numbers for OSI: 7 Application, 6 Presentation, 5 Session, 4 Transport, 3 Network, 2 Data Link, 1 Physical.
- On the exam, a protocol name is usually enough to identify the layer: HTTP/DNS/SMTP → Application; TCP/UDP → Transport; IP/ICMP/OSPF → Network; Ethernet/PPP/ARP → Data Link; bits/radio/fiber → Physical.
- Devices map to layers: hosts operate up to Application, routers up to Network, switches up to Data Link, hubs/repeaters at Physical.
- Encapsulation order is top-down; decapsulation is bottom-up. A transport-layer segment becomes a network-layer packet, not the reverse.
- The PDU names matter: do not call an Ethernet packet a "frame" at the network layer or a "segment" at the data-link layer.
