# Transport Layer: TCP

> TCP turns an unreliable packet stream into a reliable, in-order byte pipe by negotiating connections, acknowledging data, and backing off when the network congests.

**Type:** Build
**Languages:** Python
**Prerequisites:** Network Models, Physical and Data Link, Network Layer: IP
**Time:** ~75 minutes

## Learning Objectives

- Identify the fields of a TCP segment and explain how sequence and acknowledgement numbers make delivery reliable.
- Trace the three-way handshake and four-way close state transitions on both client and server.
- Implement sliding-window flow control and compare it with a stop-and-wait protocol.
- Simulate slow start and congestion avoidance (AIMD) and explain how TCP responds to packet loss.
- Connect every mechanism back to common 408 exam question patterns.

## The Problem

IP gives you a "best-effort" datagram service: packets can be lost, duplicated, reordered, or delivered faster than the receiver can consume them. Applications such as file transfer, email, and the web need a byte stream that arrives exactly once, in order, without overflowing the receiver or collapsing under congestion.

TCP solves this by adding four responsibilities on top of IP:

1. **Connection management** — set up and tear down state explicitly.
2. **Reliable delivery** — number every byte, acknowledge what arrived, and retransmit what did not.
3. **Flow control** — pace the sender to the receiver's buffer size.
4. **Congestion control** — pace the sender to the network's capacity.

A 408 question often mixes these four responsibilities. The first step is to decide which one is being tested.

## Concept

### TCP segment structure

A TCP segment carries a header plus an optional payload. The header stores the numbers and flags that drive every other mechanism.

```mermaid
block-beta
    columns 12
    block:header
        src["Source port"]
        dst["Destination port"]
        seq["Sequence number"]
        ack["Acknowledgement number"]
        hlen["H.Len"]
        flags["Flags: SYN ACK FIN ..."]
        window["Window size"]
        cksum["Checksum"]
        urg["Urgent"]
    end
    payload["Payload bytes"]
    style payload fill:#f9f,stroke:#333
```

The fields we simulate in this lesson are:

- **Sequence number** — the byte-offset of the first payload byte in the segment.
- **Acknowledgement number** — the next sequence number the receiver expects.
- **Flags** — `SYN` and `FIN` each consume one sequence number; `ACK` confirms receipt.
- **Window** — the number of bytes the receiver is currently willing to accept.

### Three-way handshake

Before data flows, the two peers synchronize initial sequence numbers (ISNs).

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: SYN, seq=1000
    S->>C: SYN-ACK, seq=5000, ack=1001
    C->>S: ACK, seq=1001, ack=5001
    Note over C,S: Both enter ESTABLISHED
```

Why three packets and not two? A two-packet exchange would leave the server uncertain whether its `SYN-ACK` reached the client, so the final `ACK` prevents stale half-open connections.

### Four-way close

Closing is asymmetric. Each direction of the byte stream is shut down independently with a `FIN` and its corresponding `ACK`.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: FIN, seq=x
    S->>C: ACK, ack=x+1
    Note over S: CLOSE_WAIT
    Note over C: FIN_WAIT_2
    S->>C: FIN, seq=y
    C->>S: ACK, ack=y+1
    Note over C: TIME_WAIT
    Note over S: CLOSED
```

`TIME_WAIT` exists so that a delayed segment from the old connection cannot be accepted by a new connection using the same four-tuple.

### Sliding-window flow control

Instead of waiting for an `ACK` after every segment, the sender keeps a "window" of unacknowledged segments in flight. The window is limited by the smaller of:

- the receiver's advertised window (`rcv_wnd`), and
- the sender's congestion window (`cwnd`).

```mermaid
flowchart LR
    subgraph "Sender buffer"
        A[ACKed] --- B[In-flight / unACKed] --- C[Usable window] --- D[Buffered, not yet sent]
    end
```

The sender can transmit the next segment as long as `bytes_in_flight < min(rcv_wnd, cwnd)`.

### Congestion control: slow start and AIMD

TCP probes for available bandwidth with two phases:

- **Slow start:** `cwnd` starts at 1 MSS and doubles on every ACK, so growth is exponential until `cwnd` reaches `ssthresh`.
- **Congestion avoidance:** above `ssthresh`, `cwnd` grows linearly (roughly +1 MSS per RTT).

When a timeout occurs, TCP assumes severe congestion:

```text
ssthresh = max(cwnd / 2, 1 MSS)
cwnd = 1 MSS
```

then retransmits the oldest unacknowledged segment and re-enters slow start.

```mermaid
xychart-beta
    title "Congestion window over time (simplified)"
    x-axis [1, 2, 3, 4, 5, 6, 7, 8]
    y-axis "cwnd (MSS)"
    line [1, 2, 4, 8, 9, 10, 5, 1]
    annotation ["slow start", "congestion avoidance", "loss -> ssthresh/2"]
```

## Build It

Open `code/main.py`. It contains a from-scratch TCP peer simulator with three core classes:

- `Segment` — a simplified TCP segment with `seq`, `ack`, `flags`, `window`, and `payload`.
- `TcpPeer` — one side of a connection, tracking the state machine, sequence numbers, flow-control window, and congestion-control state.
- `_demo` and `main()` — a scripted walkthrough of handshake, data transfer with a lost packet, and teardown.

Key implementation details to study:

- **Sequence-number bookkeeping.** `snd_iss` is the initial send sequence number; `snd_una` is the oldest unacknowledged byte; `snd_nxt` is the next byte to send. `rcv_nxt` is the next byte expected from the peer.
- **State transitions.** Every branch in `TcpPeer.process` corresponds to one state in the connection state machine. Read it alongside the handshake and close diagrams.
- **Window arithmetic.** `_transmit_pending` chunks data into MSS-sized segments but only emits them while `available_window >= mss`.
- **Loss response.** `_retransmit_on_timeout` halves `ssthresh` and resets `cwnd` to one MSS, modeling the classic timeout reaction.

## Use It

Run the demo:

```bash
cd phases/04-computer-networks/06-transport-layer-tcp/code
python3 main.py
```

The script prints:

1. The three-way handshake.
2. A data transfer round that demonstrates slow-start growth, then drops a segment and shows the timeout retransmission plus `cwnd`/`ssthresh` reset.
3. The four-way close.

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try these 408-style experiments:

- Change `recv_window` to a value smaller than `mss` and watch the sender stall.
- Set `rto=1` and observe the faster retransmission, but also the earlier congestion response.
- Send a segment with `seg.seq != rcv_nxt` and confirm the receiver buffers nothing.

## Complexity Analysis

For a transfer of `n` bytes with MSS `M`:

- **Header space per segment:** O(1) for the fixed-size header we model.
- **Bytes in flight:** up to `min(rcv_wnd, cwnd)` = O(W) where W is the maximum window size in bytes.
- **ACK-driven window advance:** each successful ACK advances `snd_una` by up to W bytes, so the total number of segments sent is O(n / M) in the absence of loss.
- **Retransmission timeout:** a single segment retransmission costs O(M) payload bytes and O(1) header processing.

In the real protocol, the per-segment checksum, options parsing, and fast-retransmit logic add small constant factors but do not change the asymptotic picture.

## Exam Notes

- **Handshake:** three packets, not two. The `SYN` consumes one sequence number; the first data byte uses `ISN + 1`. Exam questions love asking for the `ack` field of the second or third packet.
- **Close:** four packets, not three. A `FIN` also consumes one sequence number. The side that sends the first `FIN` enters `FIN_WAIT_1` → `FIN_WAIT_2` → `TIME_WAIT`.
- **ACK meaning:** an ACK number is the *next expected* sequence number, not the last received one. If bytes 1000–1099 arrive, the ACK is 1100.
- **Flow vs congestion control:** flow control is receiver-driven (`rcv_wnd`); congestion control is sender-driven (`cwnd`, `ssthresh`). A question about "the receiver's buffer" is flow control; a question about "network congestion" is congestion control.
- **Slow start vs AIMD:** below `ssthresh`, `cwnd` doubles per RTT; above `ssthresh`, it grows linearly. After timeout, `ssthresh = cwnd / 2` and `cwnd = 1 MSS`.
- **Common trap:** a duplicate ACK does not necessarily mean congestion in the same way as a timeout. Fast retransmit reacts to triple dupACKs without resetting `cwnd` to 1 MSS; our simulator focuses on the timeout path for clarity.
