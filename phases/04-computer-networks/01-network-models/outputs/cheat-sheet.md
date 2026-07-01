# Network Models Cheat Sheet

## OSI 7-layer vs TCP/IP 5-layer

| OSI # | OSI layer | TCP/IP layer | PDU | Example protocols |
|---|---|---|---|---|
| 7 | Application | Application | message | HTTP, DNS, SMTP, FTP |
| 6 | Presentation | Application | message | TLS, ASCII, JPEG |
| 5 | Session | Application | message | NetBIOS, RPC |
| 4 | Transport | Transport | segment/datagram | TCP, UDP |
| 3 | Network | Network/Internet | packet | IP, ICMP, OSPF |
| 2 | Data Link | Data Link/Link | frame | Ethernet, PPP, ARP |
| 1 | Physical | Physical | bits | fiber, radio, USB |

## Encapsulation rule

Top-down: each layer adds a header; bottom-up: each peer layer removes its header.

```text
message → segment → packet → frame → bits
```

## Protocol → layer

- HTTP, DNS, SMTP, FTP → Application
- TCP, UDP → Transport
- IP, ICMP, OSPF, BGP → Network
- Ethernet, PPP, ARP → Data Link
- bits, fiber, radio → Physical

## Device → layer

- Router: Network layer (layer 3)
- Switch / bridge: Data Link layer (layer 2)
- Hub / repeater: Physical layer (layer 1)
- Host: all layers

## 408 traps

- OSI numbers: Application is 7, Transport is 4, Network is 3, Data Link is 2, Physical is 1.
- TCP/IP "Application" includes OSI Application + Presentation + Session.
- A router strips frame headers and re-encapsulates at layer 2; it does not process above layer 3.
- ARP lives at the Data Link layer even though it asks about IP addresses.
- Encapsulation is **down** the stack; decapsulation is **up** the stack.
