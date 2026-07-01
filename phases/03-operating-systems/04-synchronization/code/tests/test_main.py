"""Tests for synchronization primitives and race-trace simulator."""

import unittest

from main import Mutex, ReaderWriterLock, RaceTraceSimulator, Semaphore


class TestMutex(unittest.TestCase):
    def test_basic_acquire_release(self) -> None:
        lock = Mutex()
        self.assertTrue(lock.acquire(0))
        self.assertTrue(lock.locked)
        self.assertEqual(lock.owner, 0)
        lock.release(0)
        self.assertFalse(lock.locked)
        self.assertIsNone(lock.owner)

    def test_contention_handoff(self) -> None:
        lock = Mutex()
        lock.acquire(0)
        self.assertFalse(lock.acquire(1))
        self.assertFalse(lock.acquire(2))
        self.assertEqual(list(lock.wait_queue), [1, 2])
        lock.release(0)
        self.assertEqual(lock.owner, 1)
        self.assertTrue(lock.locked)
        self.assertEqual(list(lock.wait_queue), [2])
        lock.release(1)
        self.assertEqual(lock.owner, 2)
        lock.release(2)
        self.assertFalse(lock.locked)

    def test_release_errors(self) -> None:
        lock = Mutex()
        with self.assertRaisesRegex(RuntimeError, "unlocked"):
            lock.release(0)
        lock.acquire(0)
        with self.assertRaisesRegex(RuntimeError, "non-owner"):
            lock.release(1)


class TestSemaphore(unittest.TestCase):
    def test_basic_wait_signal(self) -> None:
        sem = Semaphore(2)
        self.assertTrue(sem.wait(0))
        self.assertEqual(sem.value, 1)
        self.assertTrue(sem.wait(1))
        self.assertEqual(sem.value, 0)
        self.assertFalse(sem.wait(2))
        self.assertEqual(list(sem.wait_queue), [2])
        sem.signal()
        self.assertEqual(sem.value, 0)
        self.assertEqual(list(sem.wait_queue), [])
        sem.signal()
        self.assertEqual(sem.value, 1)

    def test_signal_without_waiter(self) -> None:
        sem = Semaphore(0)
        sem.signal()
        self.assertEqual(sem.value, 1)

    def test_negative_initial_value(self) -> None:
        with self.assertRaisesRegex(ValueError, "negative"):
            Semaphore(-1)


class TestReaderWriterLock(unittest.TestCase):
    def test_concurrent_reads(self) -> None:
        rw = ReaderWriterLock()
        self.assertTrue(rw.acquire_read(0))
        self.assertTrue(rw.acquire_read(1))
        self.assertEqual(rw.readers, 2)
        self.assertFalse(rw.writer)

    def test_writer_exclusion(self) -> None:
        rw = ReaderWriterLock()
        rw.acquire_read(0)
        self.assertFalse(rw.acquire_write(1))
        self.assertIn(1, rw.waiting_writers)
        rw.release_read(0)
        self.assertTrue(rw.writer)
        self.assertEqual(rw.owner_writer, 1)

    def test_writer_preference(self) -> None:
        rw = ReaderWriterLock()
        rw.acquire_read(0)
        rw.acquire_write(1)  # writer waits
        self.assertFalse(rw.acquire_read(2))  # new reader must wait too
        self.assertIn(2, rw.waiting_readers)

    def test_release_errors(self) -> None:
        rw = ReaderWriterLock()
        with self.assertRaisesRegex(RuntimeError, "no active reader"):
            rw.release_read(0)
        rw.acquire_write(0)
        with self.assertRaisesRegex(RuntimeError, "invalid write release"):
            rw.release_write(1)


class TestRaceTraceSimulator(unittest.TestCase):
    def test_unsafe_counter_race(self) -> None:
        sim = RaceTraceSimulator()
        ops = ["load", "inc", "store"]
        results, count = sim.simulate(ops, ops)
        self.assertEqual(count, 20)
        self.assertIn(1, results)
        self.assertIn(2, results)

    def test_safe_counter_with_mutex(self) -> None:
        sim = RaceTraceSimulator()
        ops = ["acquire", "load", "inc", "store", "release"]
        results, count = sim.simulate(ops, ops)
        self.assertEqual(results, {2})

    def test_blocked_thread_yields_to_other(self) -> None:
        sim = RaceTraceSimulator()
        ops = ["acquire", "release"]
        results, count = sim.simulate(ops, ops)
        # Two possible orderings, both safe.
        self.assertEqual(count, 2)
        self.assertEqual(results, {0})


if __name__ == "__main__":
    unittest.main()
