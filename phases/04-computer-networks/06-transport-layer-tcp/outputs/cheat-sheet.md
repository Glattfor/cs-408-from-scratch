# TCP Cheat Sheet

## Segment header (simplified)

| Field | Purpose |
|---|---|
| Source/Destination port | Identify the application socket |
| Sequence number | Byte offset of first payload byte |
| Acknowledgement number | Next expected byte from peer |
| Flags | `SYN`, `ACK`, `FIN`, `RST`, `PSH`, `URG` |
| Window | Receiver-advertised flow-control limit |
| Checksum | Integrity over header + payload + pseudo-header |

## Connection management

### Three-way handshake

```text
Client: CLOSED -> SYN_SENT -> ESTABLISHED
Server: CLOSED -> LISTEN -> SYN_RECEIVED -> ESTABLISHED

1. C -> S: SYN, seq=ISN_C
2. S -> C: SYN-ACK, seq=ISN_S, ack=ISN_C + 1
3. C -> S: ACK, seq=ISN_C + 1, ack=ISN_S + 1
```

### Four-way close

```text
Active closer: ESTABLISHED -> FIN_WAIT_1 -> FIN_WAIT_2 -> TIME_WAIT -> CLOSED
Passive closer: ESTABLISHED -> CLOSE_WAIT -> LAST_ACK -> CLOSED

1. A -> B: FIN, seq=x
2. B -> A: ACK, ack=x + 1
3. B -> A: FIN, seq=y
4. A -> B: ACK, ack=y + 1
```

## Sequence-number rules

- `SYN` and `FIN` each consume **one** sequence number.
- ACK value = next expected sequence number.
- Data segment `seq` = first byte offset; `seq + len(payload)` = next byte offset.

## Flow control vs congestion control

| Mechanism | Driven by | Limit |
|---|---|---|
| Flow control | Receiver's buffer | `rcv_wnd` |
| Congestion control | Sender's estimate of network | `cwnd` and `ssthresh` |

Effective sender window = `min(rcv_wnd, cwnd) - bytes_in_flight`.

## Congestion-control algorithms

### Slow start

```text
if cwnd < ssthresh:
    cwnd += MSS per ACK     # doubles every RTT
```

### Congestion avoidance (AIMD)

```text
if cwnd >= ssthresh:
    cwnd += MSS * MSS / cwnd per ACK     # ~+1 MSS per RTT
```

### Timeout reaction

```text
ssthresh = max(cwnd / 2, 1 MSS)
cwnd = 1 MSS
retransmit oldest unACKed segment
```

## 408 exam traps

- **ACK is next expected byte**, not the last byte received.
- **Handshake is 3 packets, close is 4 packets.** Do not collapse the middle two.
- **SYN/FIN consume sequence numbers** even though they carry no data.
- **Flow control ≠ congestion control.** Exam wording about the receiver's buffer points to `rcv_wnd`; wording about dropped packets or network overload points to `cwnd`/`ssthresh`.
- **After timeout, cwnd resets to 1 MSS.** After triple duplicate ACK (fast retransmit), cwnd is typically `ssthresh + 3 MSS` — not the same rule.
- **TIME_WAIT** prevents delayed segments from a closed connection from being accepted by a new incarnation of the same connection.
