"""Tests for physical/data-link layer simulations."""

import unittest

from main import (
    GoBackNSender,
    SelectiveRepeatSender,
    bit_stuff,
    bit_unstuff,
    crc_check,
    crc_encode,
    crc_remainder,
    hamming_decode,
    hamming_encode,
    nyquist_rate,
    shannon_capacity,
)


class TestChannelCapacity(unittest.TestCase):
    def test_nyquist_binary(self) -> None:
        self.assertEqual(nyquist_rate(3000, 2), 6000.0)

    def test_nyquist_multiple_levels(self) -> None:
        self.assertEqual(nyquist_rate(3000, 8), 18000.0)

    def test_shannon_snr(self) -> None:
        # 30 dB SNR -> linear SNR = 1000, log2(1001) ~= 9.967226
        self.assertAlmostEqual(shannon_capacity(3000, 30), 29901.68, places=1)

    def test_invalid_capacity_inputs(self) -> None:
        with self.assertRaises(ValueError):
            nyquist_rate(-1, 2)
        with self.assertRaises(ValueError):
            nyquist_rate(3000, 1)
        with self.assertRaises(ValueError):
            shannon_capacity(-1, 10)


class TestBitStuffing(unittest.TestCase):
    def test_stuff_and_unstuff(self) -> None:
        payload = "011111101111110"
        stuffed = bit_stuff(payload)
        self.assertNotIn("111111", stuffed)
        self.assertEqual(bit_unstuff(stuffed), payload)

    def test_no_stuffing_needed(self) -> None:
        payload = "0101010101"
        self.assertEqual(bit_stuff(payload), payload)
        self.assertEqual(bit_unstuff(payload), payload)

    def test_invalid_input(self) -> None:
        with self.assertRaises(ValueError):
            bit_stuff("01210")
        with self.assertRaises(ValueError):
            bit_unstuff("01210")

    def test_unstuff_missing_zero(self) -> None:
        # Five 1s not followed by 0 is invalid.
        with self.assertRaises(ValueError):
            bit_unstuff("0111111")


class TestCrc(unittest.TestCase):
    def test_crc_remainder(self) -> None:
        # data 1101011011, divisor 1001 -> remainder 100.
        self.assertEqual(crc_remainder("1101011011", "1001"), "100")

    def test_crc_encode_and_check(self) -> None:
        data = "1101011011"
        poly = "1001"
        codeword = crc_encode(data, poly)
        self.assertTrue(crc_check(codeword, poly))

    def test_crc_detects_error(self) -> None:
        data = "1101011011"
        poly = "1001"
        codeword = crc_encode(data, poly)
        corrupted = codeword[:5] + ("0" if codeword[5] == "1" else "1") + codeword[6:]
        self.assertFalse(crc_check(corrupted, poly))

    def test_invalid_crc_inputs(self) -> None:
        with self.assertRaises(ValueError):
            crc_remainder("", "1001")
        with self.assertRaises(ValueError):
            crc_remainder("1010", "")
        with self.assertRaises(ValueError):
            crc_remainder("1010", "0011")


class TestHamming(unittest.TestCase):
    def test_hamming_encode_7_4(self) -> None:
        # Data 1011 -> (7,4) codeword 0110011.
        self.assertEqual(hamming_encode("1011"), "0110011")

    def test_hamming_round_trip(self) -> None:
        for data in ("1011", "0000", "1111", "00110011"):
            encoded = hamming_encode(data)
            decoded, syndrome = hamming_decode(encoded)
            self.assertEqual(decoded, data)
            self.assertEqual(syndrome, 0)

    def test_hamming_single_error_correction(self) -> None:
        encoded = hamming_encode("1011")  # 0110011
        for i in range(len(encoded)):
            flipped = list(encoded)
            flipped[i] = "1" if flipped[i] == "0" else "0"
            decoded, syndrome = hamming_decode("".join(flipped))
            self.assertEqual(decoded, "1011")
            self.assertEqual(syndrome, i + 1)

    def test_invalid_hamming_inputs(self) -> None:
        with self.assertRaises(ValueError):
            hamming_encode("")
        with self.assertRaises(ValueError):
            hamming_encode("012")
        with self.assertRaises(ValueError):
            hamming_decode("00")  # length too short for Hamming decoding


class TestFlowControl(unittest.TestCase):
    def test_gbn_window_and_timeout(self) -> None:
        gbn = GoBackNSender(total_frames=8, window_size=4)
        sent = []
        while gbn.can_send():
            sent.append(gbn.send())
        self.assertEqual(sent, [0, 1, 2, 3])
        self.assertEqual(gbn.in_window(), [0, 1, 2, 3])

        gbn.receive_ack(2)  # ACKs frames 0 and 1.
        self.assertEqual(gbn.base, 2)
        self.assertEqual(gbn.in_window(), [2, 3])

        # Window now has room for 2 more frames.
        self.assertTrue(gbn.can_send())
        gbn.send()
        gbn.send()
        self.assertEqual(gbn.in_window(), [2, 3, 4, 5])

        retrans = gbn.timeout()
        self.assertEqual(retrans, [2, 3, 4, 5])
        self.assertEqual(gbn.next_seq, 2)

    def test_gbn_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            GoBackNSender(0, 4)
        with self.assertRaises(ValueError):
            GoBackNSender(8, 0)
        gbn = GoBackNSender(8, 4)
        with self.assertRaises(ValueError):
            gbn.receive_ack(9)

    def test_sr_individual_acks(self) -> None:
        sr = SelectiveRepeatSender(total_frames=8, window_size=4)
        for _ in range(4):
            sr.send()
        self.assertEqual(sr.in_window(), [0, 1, 2, 3])

        sr.receive_ack(1)
        self.assertEqual(sr.base, 0)
        self.assertEqual(sr.in_window(), [0, 2, 3])

        sr.receive_ack(0)
        self.assertEqual(sr.base, 2)
        self.assertEqual(sr.in_window(), [2, 3])

        self.assertTrue(sr.can_send())
        sr.send()
        sr.send()
        self.assertEqual(sr.in_window(), [2, 3, 4, 5])

    def test_sr_timeout_single_frame(self) -> None:
        sr = SelectiveRepeatSender(total_frames=8, window_size=4)
        for _ in range(4):
            sr.send()
        self.assertEqual(sr.timeout(2), 2)
        self.assertIsNone(sr.timeout(7))

    def test_sr_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            SelectiveRepeatSender(0, 4)
        with self.assertRaises(ValueError):
            SelectiveRepeatSender(8, 0)
        sr = SelectiveRepeatSender(8, 4)
        with self.assertRaises(ValueError):
            sr.receive_ack(8)
        with self.assertRaises(ValueError):
            sr.timeout(-1)


if __name__ == "__main__":
    unittest.main()
