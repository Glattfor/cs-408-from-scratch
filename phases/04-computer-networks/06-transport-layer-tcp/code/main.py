"""
Transport Layer TCP — segment structure, 3-way handshake, sliding-window flow
control, congestion control (slow start / AIMD), and 4-way close.

Lesson docs: phases/04-computer-networks/06-transport-layer-tcp/docs/en.md
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


SYN = "SYN"
ACK = "ACK"
FIN = "FIN"


@dataclass
class Segment:
    """A simplified TCP segment used for simulation and teaching."""

    seq: int
    ack: int = 0
    flags: set[str] = field(default_factory=set)
    window: int = 0
    payload: bytes = b""

    def has(self, flag: str) -> bool:
        return flag in self.flags

    def __repr__(self) -> str:
        flag_str = ",".join(sorted(self.flags)) or "-"
        return (
            f"Segment(seq={self.seq}, ack={self.ack}, "
            f"flags=[{flag_str}], window={self.window}, payload={len(self.payload)})"
        )


class TcpPeer:
    """One side of a TCP connection implemented from scratch for demonstration.

    The peer models the TCP state machine, sequence/acknowledgement numbers,
    receiver flow-control window, sender congestion window, slow start,
    congestion avoidance, timeout retransmission, and connection teardown.
    """

    VALID_STATES = frozenset(
        {
            "CLOSED",
            "LISTEN",
            "SYN_SENT",
            "SYN_RECEIVED",
            "ESTABLISHED",
            "FIN_WAIT_1",
            "FIN_WAIT_2",
            "CLOSE_WAIT",
            "LAST_ACK",
            "TIME_WAIT",
        }
    )

    def __init__(
        self,
        name: str,
        iss: int = 1000,
        mss: int = 100,
        recv_window: int = 500,
        rto: int = 3,
        ssthresh: int = 8,
    ) -> None:
        self.name = name
        self.state = "CLOSED"
        self.mss = mss
        self.rto = rto

        # Sender sequence numbers.
        self.snd_iss = iss
        self.snd_una = iss
        self.snd_nxt = iss
        self.snd_wnd = 0

        # Receiver sequence numbers.
        self.rcv_irs = 0
        self.rcv_nxt = 0
        self.rcv_wnd = recv_window

        # Congestion control state in bytes.
        self.cwnd = mss  # slow start begins at 1 MSS
        self.ssthresh = ssthresh * mss

        # Buffers and tracking.
        self.pending_data: bytes = b""
        self.in_flight: list[Segment] = []
        self.received_data: bytes = b""
        self.want_close = False

        self.ticks = 0
        self.send_times: dict[int, int] = {}

    @property
    def in_flight_bytes(self) -> int:
        return sum(len(seg.payload) for seg in self.in_flight)

    @property
    def effective_window(self) -> int:
        return min(self.snd_wnd, self.cwnd)

    @property
    def available_window(self) -> int:
        return max(0, self.effective_window - self.in_flight_bytes)

    def open(self) -> Segment:
        if self.state != "CLOSED":
            raise RuntimeError(f"{self.name}: cannot open from {self.state}")
        self.state = "SYN_SENT"
        self.snd_nxt = self.snd_iss + 1
        return Segment(seq=self.snd_iss, flags={SYN})

    def listen(self) -> None:
        if self.state != "CLOSED":
            raise RuntimeError(f"{self.name}: cannot listen from {self.state}")
        self.state = "LISTEN"

    def send(self, data: bytes) -> None:
        self.pending_data += data

    def close(self) -> None:
        self.want_close = True

    def _transmit_pending(self) -> list[Segment]:
        """Chunk pending data into segments that fit the current send window."""
        segments: list[Segment] = []
        while self.pending_data and self.available_window >= self.mss:
            chunk = self.pending_data[: self.mss]
            self.pending_data = self.pending_data[self.mss :]
            seg = Segment(
                seq=self.snd_nxt,
                flags={ACK},
                window=self.rcv_wnd,
                payload=chunk,
            )
            self.snd_nxt += len(chunk)
            self.in_flight.append(seg)
            self.send_times[seg.seq] = self.ticks
            segments.append(seg)
        return segments

    def _ack_received(self, ack: int) -> None:
        """Process an ACK number: remove acknowledged segments and grow cwnd."""
        newly_acked = [seg for seg in self.in_flight if seg.seq + len(seg.payload) <= ack]
        for seg in newly_acked:
            self.in_flight.remove(seg)
            self.send_times.pop(seg.seq, None)
            if self.cwnd < self.ssthresh:
                # Slow start: exponential growth.
                self.cwnd += self.mss
            else:
                # Congestion avoidance: linear growth (approximated by +1 MSS per RTT).
                self.cwnd += max(1, self.mss * self.mss // self.cwnd)
        self.snd_una = max(self.snd_una, ack)

    def _retransmit_on_timeout(self) -> list[Segment]:
        """Retransmit the oldest in-flight segment after an RTO and reset cwnd."""
        if not self.in_flight:
            return []
        oldest = self.in_flight[0]
        sent_at = self.send_times.get(oldest.seq)
        if sent_at is None or self.ticks - sent_at < self.rto:
            return []

        # Timeout signals congestion: cut ssthresh in half and restart slow start.
        self.ssthresh = max(self.cwnd // 2, self.mss)
        self.cwnd = self.mss
        self.send_times[oldest.seq] = self.ticks
        return [Segment(seq=oldest.seq, ack=self.rcv_nxt, flags={ACK}, window=self.rcv_wnd, payload=oldest.payload)]

    def tick(self) -> list[Segment]:
        """Advance the peer one time unit and return any retransmissions."""
        self.ticks += 1
        return self._retransmit_on_timeout()

    def process(self, seg: Segment) -> list[Segment]:
        """Handle one incoming segment and return any response segments."""
        responses: list[Segment] = []

        if self.state == "LISTEN":
            if seg.has(SYN):
                self.rcv_irs = seg.seq
                self.rcv_nxt = seg.seq + 1
                self.snd_wnd = seg.window
                self.snd_nxt = self.snd_iss + 1
                self.state = "SYN_RECEIVED"
                responses.append(
                    Segment(
                        seq=self.snd_iss,
                        ack=self.rcv_nxt,
                        flags={SYN, ACK},
                        window=self.rcv_wnd,
                    )
                )
            return responses

        if self.state == "SYN_SENT":
            if seg.has(SYN) and seg.has(ACK) and seg.ack == self.snd_iss + 1:
                self.snd_una = seg.ack
                self.rcv_irs = seg.seq
                self.rcv_nxt = seg.seq + 1
                self.snd_wnd = seg.window
                self.state = "ESTABLISHED"
                responses.append(
                    Segment(
                        seq=self.snd_nxt,
                        ack=self.rcv_nxt,
                        flags={ACK},
                        window=self.rcv_wnd,
                    )
                )
            return responses

        if self.state == "SYN_RECEIVED":
            if seg.has(ACK) and seg.ack == self.snd_iss + 1:
                self.snd_una = seg.ack
                self.state = "ESTABLISHED"
            return responses

        # From here on we have an established connection context.
        if seg.has(ACK):
            self._ack_received(seg.ack)
            self.snd_wnd = seg.window

        if self.state == "ESTABLISHED":
            if seg.payload and seg.seq == self.rcv_nxt:
                self.received_data += seg.payload
                self.rcv_nxt += len(seg.payload)
                ack = Segment(
                    seq=self.snd_nxt,
                    ack=self.rcv_nxt,
                    flags={ACK},
                    window=self.rcv_wnd,
                )
                responses.append(ack)
            elif seg.has(ACK) and not seg.payload and not seg.has(FIN):
                # Pure ACK: no response needed, but we may now be able to send more.
                pass

            if seg.has(FIN):
                self.rcv_nxt += 1
                self.state = "CLOSE_WAIT"
                responses.append(
                    Segment(
                        seq=self.snd_nxt,
                        ack=self.rcv_nxt,
                        flags={ACK},
                        window=self.rcv_wnd,
                    )
                )

            if self.want_close:
                self.state = "FIN_WAIT_1"
                fin_seg = Segment(
                    seq=self.snd_nxt,
                    ack=self.rcv_nxt,
                    flags={FIN, ACK},
                    window=self.rcv_wnd,
                )
                self.snd_nxt += 1
                responses.append(fin_seg)

            # Try to send any buffered application data.
            responses.extend(self._transmit_pending())
            return responses

        if self.state == "FIN_WAIT_1":
            if seg.has(ACK) and seg.ack == self.snd_nxt:
                self.state = "FIN_WAIT_2"
            if seg.has(FIN):
                self.rcv_nxt += 1
                self.state = "TIME_WAIT"
                responses.append(
                    Segment(
                        seq=self.snd_nxt,
                        ack=self.rcv_nxt,
                        flags={ACK},
                        window=self.rcv_wnd,
                    )
                )
            return responses

        if self.state == "FIN_WAIT_2":
            if seg.has(FIN):
                self.rcv_nxt += 1
                self.state = "TIME_WAIT"
                responses.append(
                    Segment(
                        seq=self.snd_nxt,
                        ack=self.rcv_nxt,
                        flags={ACK},
                        window=self.rcv_wnd,
                    )
                )
            return responses

        if self.state == "CLOSE_WAIT":
            if self.want_close:
                self.state = "LAST_ACK"
                fin_seg = Segment(
                    seq=self.snd_nxt,
                    ack=self.rcv_nxt,
                    flags={FIN, ACK},
                    window=self.rcv_wnd,
                )
                self.snd_nxt += 1
                responses.append(fin_seg)
            return responses

        if self.state == "LAST_ACK":
            if seg.has(ACK) and seg.ack == self.snd_nxt:
                self.state = "CLOSED"
            return responses

        if self.state == "TIME_WAIT":
            # In a real stack TIME_WAIT waits 2*MSL; here we close immediately.
            self.state = "CLOSED"
            return responses

        return responses

    def summary(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "state": self.state,
            "snd_una": self.snd_una,
            "snd_nxt": self.snd_nxt,
            "rcv_nxt": self.rcv_nxt,
            "cwnd": self.cwnd,
            "ssthresh": self.ssthresh,
            "in_flight": len(self.in_flight),
            "received_bytes": len(self.received_data),
        }


def _show(label: str, segments: list[Segment]) -> None:
    print(f"\n{label}")
    for seg in segments:
        print(f"  {seg}")


def _handshake(client: TcpPeer, server: TcpPeer) -> None:
    print("=== 1. Connection Establishment (three-way handshake) ===")
    syn = client.open()
    _show("Client -> Server", [syn])

    synack = server.process(syn)
    _show("Server -> Client", synack)

    ack = client.process(synack[0])
    _show("Client -> Server", ack)

    server.process(ack[0])
    print(f"  Client state: {client.state}, Server state: {server.state}")


def _transfer_with_loss(client: TcpPeer, server: TcpPeer) -> None:
    print("\n=== 2. Data Transfer with Flow and Congestion Control ===")
    message = b"ABCDEFGHIJ" * 20  # 200 bytes, 2 MSS at MSS=100
    client.send(message)

    print(f"Initial cwnd={client.cwnd}, ssthresh={client.ssthresh}, rcv_wnd={server.rcv_wnd}")

    # Kick off sending with an ACK; the peer only sends buffered data when prompted.
    ack = Segment(seq=server.snd_iss, ack=client.snd_una, flags={ACK}, window=server.rcv_wnd)
    batch1 = client.process(ack)
    _show("Client -> Server (batch 1)", batch1)

    # Server ACKs each segment.
    acks: list[Segment] = []
    for seg in batch1:
        server.process(seg)
        acks.append(Segment(seq=server.snd_nxt, ack=seg.seq + len(seg.payload), flags={ACK}, window=server.rcv_wnd))
    _show("Server -> Client (ACKs for batch 1)", acks)

    # Client processes ACKs: window opens and cwnd grows, possibly triggering more sends.
    batch2: list[Segment] = []
    for a in acks:
        batch2.extend(client.process(a))
    _show("Client -> Server (batch 2, triggered by ACKs)", batch2)
    print(f"After batch 2: cwnd={client.cwnd}, ssthresh={client.ssthresh}")

    # Simulate loss of batch 2.
    print("\nSimulating loss of batch 2...")
    retrans: list[Segment] = []
    for _ in range(client.rto):
        retrans = client.tick()
        if retrans:
            break
    _show("Client -> Server (timeout retransmission)", retrans)
    print(f"After timeout: cwnd={client.cwnd}, ssthresh={client.ssthresh}")

    for seg in retrans:
        server.process(seg)
    if retrans:
        final_ack = Segment(
            seq=server.snd_nxt,
            ack=retrans[0].seq + len(retrans[0].payload),
            flags={ACK},
            window=server.rcv_wnd,
        )
        _show("Server -> Client (ACK after retransmission)", [final_ack])
        client.process(final_ack)


def _teardown(client: TcpPeer, server: TcpPeer) -> None:
    print("\n=== 3. Connection Termination (four-way close) ===")
    client.close()
    fin1 = client.process(Segment(seq=server.snd_iss, ack=client.snd_una, flags={ACK}, window=server.rcv_wnd))
    _show("Client -> Server (FIN)", fin1)

    ack1 = server.process(fin1[0])
    _show("Server -> Client (ACK of FIN)", ack1)
    client.process(ack1[0])
    print(f"  Client state: {client.state}, Server state: {server.state}")

    server.close()
    fin2 = server.process(Segment(seq=client.snd_iss, ack=server.snd_una, flags={ACK}, window=client.rcv_wnd))
    _show("Server -> Client (FIN)", fin2)

    ack2 = client.process(fin2[0])
    _show("Client -> Server (ACK of FIN)", ack2)
    server.process(ack2[0])
    print(f"  Final states: Client={client.state}, Server={server.state}")


def _demo() -> None:
    client = TcpPeer(name="Client", iss=1000, mss=100, recv_window=500, rto=3, ssthresh=8)
    server = TcpPeer(name="Server", iss=5000, mss=100, recv_window=500, rto=3, ssthresh=8)
    server.listen()

    _handshake(client, server)
    _transfer_with_loss(client, server)
    _teardown(client, server)

    print("\n=== Summary ===")
    print(client.summary())
    print(server.summary())


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
