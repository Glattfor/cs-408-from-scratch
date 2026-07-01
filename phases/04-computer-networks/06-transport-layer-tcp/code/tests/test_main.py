"""Tests for the from-scratch TCP simulation."""

import unittest

from main import ACK, FIN, SYN, Segment, TcpPeer


class TestSegment(unittest.TestCase):
    def test_repr_and_flags(self) -> None:
        seg = Segment(seq=10, ack=20, flags={SYN, ACK}, window=100, payload=b"hi")
        self.assertTrue(seg.has(SYN))
        self.assertTrue(seg.has(ACK))
        self.assertFalse(seg.has(FIN))
        self.assertIn("SYN", repr(seg))
        self.assertIn("payload=2", repr(seg))


class TestHandshake(unittest.TestCase):
    def test_three_way_handshake(self) -> None:
        client = TcpPeer("Client", iss=100)
        server = TcpPeer("Server", iss=500)
        server.listen()

        syn = client.open()
        self.assertEqual(client.state, "SYN_SENT")
        self.assertEqual(syn.seq, 100)
        self.assertTrue(syn.has(SYN))

        synack = server.process(syn)
        self.assertEqual(server.state, "SYN_RECEIVED")
        self.assertEqual(len(synack), 1)
        self.assertTrue(synack[0].has(SYN) and synack[0].has(ACK))
        self.assertEqual(synack[0].ack, 101)

        ack = client.process(synack[0])
        self.assertEqual(client.state, "ESTABLISHED")
        self.assertEqual(len(ack), 1)
        self.assertTrue(ack[0].has(ACK))
        self.assertEqual(ack[0].ack, 501)

        server.process(ack[0])
        self.assertEqual(server.state, "ESTABLISHED")


class TestDataTransfer(unittest.TestCase):
    def test_flow_control_window_limits_sends(self) -> None:
        client = TcpPeer("Client", iss=1000, mss=50, recv_window=75)
        server = TcpPeer("Server", iss=5000, mss=50, recv_window=75)
        server.listen()
        client.open()
        server.process(Segment(seq=1000, flags={SYN}))
        client.process(Segment(seq=5000, ack=1001, flags={SYN, ACK}, window=75))
        server.process(Segment(seq=1001, ack=5001, flags={ACK}))

        client.send(b"A" * 200)
        ack = Segment(seq=5000, ack=client.snd_una, flags={ACK}, window=server.rcv_wnd)
        batch = client.process(ack)
        # Window is 75 bytes, MSS is 50 -> only one segment fits (50 <= 75 < 100).
        self.assertEqual(len(batch), 1)
        self.assertEqual(len(batch[0].payload), 50)

    def test_data_is_delivered_in_order(self) -> None:
        client = TcpPeer("Client", iss=1000, mss=100)
        server = TcpPeer("Server", iss=5000, mss=100)
        self._connect(client, server)

        data = b"Hello, TCP!"
        client.send(data)
        ack = Segment(seq=server.snd_iss, ack=client.snd_una, flags={ACK}, window=server.rcv_wnd)
        segs = client.process(ack)
        self.assertTrue(segs)

        for seg in segs:
            server.process(seg)
        self.assertEqual(server.received_data, data)

    def _connect(self, client: TcpPeer, server: TcpPeer) -> None:
        server.listen()
        syn = client.open()
        synack = server.process(syn)[0]
        ack = client.process(synack)[0]
        server.process(ack)


class TestCongestionControl(unittest.TestCase):
    def test_slow_start_grows_cwnd(self) -> None:
        client = TcpPeer("Client", iss=1000, mss=100, recv_window=500)
        server = TcpPeer("Server", iss=5000, mss=100, recv_window=500)
        server.listen()
        syn = client.open()
        server.process(syn)
        client.process(Segment(seq=5000, ack=1001, flags={SYN, ACK}, window=500))

        self.assertEqual(client.cwnd, 100)
        client.send(b"A" * 100)
        ack = Segment(seq=5000, ack=1001, flags={ACK}, window=500)
        segs = client.process(ack)
        self.assertEqual(len(segs), 1)

        # Server ACKs the segment.
        ack2 = Segment(seq=5000, ack=segs[0].seq + len(segs[0].payload), flags={ACK}, window=500)
        client.process(ack2)
        self.assertEqual(client.cwnd, 200)  # slow start: +1 MSS

    def test_timeout_halves_ssthresh_and_resets_cwnd(self) -> None:
        client = TcpPeer("Client", iss=1000, mss=100, recv_window=500, rto=2)
        server = TcpPeer("Server", iss=5000, mss=100, recv_window=500)
        server.listen()
        syn = client.open()
        server.process(syn)
        client.process(Segment(seq=5000, ack=1001, flags={SYN, ACK}, window=500))

        # Grow cwnd through slow start, then lose the next batch.
        client.send(b"A" * 300)
        segs = client.process(Segment(seq=5000, ack=1001, flags={ACK}, window=500))
        self.assertEqual(len(segs), 1)
        ack = Segment(seq=5000, ack=segs[0].seq + len(segs[0].payload), flags={ACK}, window=500)
        segs2 = client.process(ack)
        self.assertEqual(len(segs2), 2)
        self.assertEqual(client.cwnd, 200)

        # Force a timeout without any ACK for the second batch.
        retrans = []
        for _ in range(client.rto):
            retrans = client.tick()
            if retrans:
                break
        self.assertTrue(retrans)
        self.assertEqual(client.cwnd, 100)
        self.assertEqual(client.ssthresh, 100)  # 200 // 2, clamped to at least 1 MSS


class TestTeardown(unittest.TestCase):
    def test_four_way_close(self) -> None:
        client = TcpPeer("Client", iss=1000)
        server = TcpPeer("Server", iss=5000)
        server.listen()
        syn = client.open()
        synack = server.process(syn)[0]
        ack = client.process(synack)[0]
        server.process(ack)

        client.close()
        fin1 = client.process(Segment(seq=5000, ack=client.snd_una, flags={ACK}, window=500))
        self.assertTrue(fin1[0].has(FIN))
        self.assertEqual(client.state, "FIN_WAIT_1")

        ack1 = server.process(fin1[0])
        self.assertTrue(ack1[0].has(ACK))
        self.assertEqual(server.state, "CLOSE_WAIT")
        client.process(ack1[0])
        self.assertEqual(client.state, "FIN_WAIT_2")

        server.close()
        fin2 = server.process(Segment(seq=1000, ack=server.snd_una, flags={ACK}, window=500))
        self.assertTrue(fin2[0].has(FIN))
        self.assertEqual(server.state, "LAST_ACK")

        ack2 = client.process(fin2[0])
        self.assertTrue(ack2[0].has(ACK))
        self.assertEqual(client.state, "TIME_WAIT")
        server.process(ack2[0])
        self.assertEqual(server.state, "CLOSED")


class TestErrorsAndEdgeCases(unittest.TestCase):
    def test_double_open_raises(self) -> None:
        client = TcpPeer("Client")
        client.open()
        with self.assertRaises(RuntimeError):
            client.open()

    def test_listen_after_open_raises(self) -> None:
        client = TcpPeer("Client")
        client.open()
        with self.assertRaises(RuntimeError):
            client.listen()

    def test_out_of_order_segment_is_ignored(self) -> None:
        client = TcpPeer("Client", iss=1000, mss=100)
        server = TcpPeer("Server", iss=5000, mss=100)
        server.listen()
        syn = client.open()
        server.process(syn)
        client.process(Segment(seq=5000, ack=1001, flags={SYN, ACK}, window=500))

        # Server expects seq=1001, but we send seq=9999.
        server.process(Segment(seq=9999, ack=5001, flags={ACK}, window=500, payload=b"x"))
        self.assertEqual(server.received_data, b"")
        self.assertEqual(server.rcv_nxt, 1001)

    def test_cwnd_never_drops_below_mss(self) -> None:
        peer = TcpPeer("Client", mss=100, ssthresh=1)
        peer.cwnd = 100
        peer.in_flight.append(Segment(seq=0, payload=b"A" * 100))
        peer.send_times[0] = peer.ticks
        for _ in range(peer.rto):
            peer.tick()
        self.assertEqual(peer.cwnd, 100)
        self.assertEqual(peer.ssthresh, 100)


if __name__ == "__main__":
    unittest.main()
