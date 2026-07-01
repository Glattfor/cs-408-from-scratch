# UDP Cheat Sheet

## UDP header (8 bytes)

```text
 0      7 8     15 16    23 24    31
+--------+--------+--------+--------+
|  Src Port     |  Dest Port      |
+--------+--------+--------+--------+
|  Length       |  Checksum       |
+--------+--------+--------+--------+
|              Payload               |
```

| Field | Size | Meaning |
|---|---|---|
| Source Port | 16 bits | Sender's port (optional, may be 0) |
| Destination Port | 16 bits | Receiving process on destination host |
| Length | 16 bits | Header + payload in bytes; minimum 8 |
| Checksum | 16 bits | One's-complement over pseudo-header + UDP + payload; 0 = disabled in IPv4 |

## Pseudo-header (IPv4)

```text
+--------+--------+--------+--------+
|          Source IP Address          |
+--------+--------+--------+--------+
|          Destination IP Address     |
+--------+--------+--------+--------+
|  Zero  |Protocol|      UDP Length   |
+--------+--------+--------+--------+
```

- Protocol = 17 for UDP.
- Pseudo-header is **not** transmitted; it only protects the checksum against misrouting.

## Checksum algorithm

```python
def udp_checksum(pseudo_header, header_with_checksum_zero, payload):
    if len(payload) % 2 == 1:
        payload += b"\x00"          # pad odd byte
    total = sum_16bit_words(pseudo_header + header_with_checksum_zero + payload)
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)  # end-around carry
    return (~total) & 0xFFFF        # one's complement
```

Verification: recompute the sum **including** the checksum field; result must be `0xFFFF`.

## UDP vs TCP

| Aspect | UDP | TCP |
|---|---|---|
| Connection | Connectionless | Connection-oriented (3-way handshake) |
| Header | 8 bytes | 20+ bytes |
| Reliability | Best effort | Acknowledgments + retransmission |
| Ordering | No guarantee | In-order delivery |
| Flow control | None | Sliding window |
| Congestion control | None | Slow start, AIMD |
| Checksum | Optional (IPv4), mandatory (IPv6) | Mandatory |

## Common ports

| Port | Protocol |
|---|---|
| 53 | DNS |
| 67/68 | DHCP |
| 69 | TFTP |
| 161 | SNMP |
| 500/4500 | IPSec/IKE/Nat-T |

## 408 exam traps

- **Payload length** = UDP length − 8 (do not forget the 8-byte header).
- A UDP checksum of `0x0000` in IPv4 means the sender skipped the checksum.
- UDP provides **no** reliability, sequencing, flow control, or congestion control.
- Destination port, not source port, selects the receiving process (demultiplexing).
- An arriving UDP datagram for a closed port usually triggers an ICMP "port unreachable" reply.
