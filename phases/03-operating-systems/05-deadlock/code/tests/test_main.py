"""Tests for deadlock simulators."""

import unittest

from main import Banker, ResourceAllocationGraph, UnsafeStateError


class TestResourceAllocationGraph(unittest.TestCase):
    def test_no_deadlock_without_cycle(self) -> None:
        rag = ResourceAllocationGraph()
        rag.add_process("P1")
        rag.add_resource("R1")
        rag.assign("P1", "R1")
        self.assertFalse(rag.is_deadlocked())
        self.assertIsNone(rag.deadlock_cycle())

    def test_two_process_two_resource_deadlock(self) -> None:
        rag = ResourceAllocationGraph()
        for p in ("P1", "P2"):
            rag.add_process(p)
        for r in ("R1", "R2"):
            rag.add_resource(r)
        rag.assign("P1", "R1")
        rag.assign("P2", "R2")
        rag.request("P1", "R2")
        rag.request("P2", "R1")
        self.assertTrue(rag.is_deadlocked())
        cycle = rag.deadlock_cycle()
        self.assertIsNotNone(cycle)
        self.assertEqual(cycle[0], cycle[-1])

    def test_release_resolves_deadlock(self) -> None:
        rag = ResourceAllocationGraph()
        for p in ("P1", "P2"):
            rag.add_process(p)
        for r in ("R1", "R2"):
            rag.add_resource(r)
        rag.assign("P1", "R1")
        rag.assign("P2", "R2")
        rag.request("P1", "R2")
        rag.request("P2", "R1")
        rag.release("P2", "R2")
        rag.assign("P1", "R2")
        self.assertFalse(rag.is_deadlocked())

    def test_chain_without_cycle_is_not_deadlocked(self) -> None:
        rag = ResourceAllocationGraph()
        for p in ("P1", "P2", "P3"):
            rag.add_process(p)
        for r in ("R1", "R2", "R3"):
            rag.add_resource(r)
        rag.assign("P1", "R1")
        rag.assign("P2", "R2")
        rag.assign("P3", "R3")
        # P1 waits for R2 held by P2; P2 waits for R3 held by P3; P3 waits for nothing.
        rag.request("P1", "R2")
        rag.request("P2", "R3")
        self.assertFalse(rag.is_deadlocked())

    def test_unknown_vertex_raises(self) -> None:
        rag = ResourceAllocationGraph()
        with self.assertRaises(KeyError):
            rag.request("P1", "R1")
        rag.add_process("P1")
        with self.assertRaises(KeyError):
            rag.request("P1", "R1")

    def test_double_assignment_rejected(self) -> None:
        rag = ResourceAllocationGraph()
        rag.add_process("P1")
        rag.add_process("P2")
        rag.add_resource("R1")
        rag.assign("P1", "R1")
        with self.assertRaises(ValueError):
            rag.assign("P2", "R1")


class TestBanker(unittest.TestCase):
    def test_initial_safe_state(self) -> None:
        available = [3, 3, 2]
        max_demand = [
            [7, 5, 3],
            [3, 2, 2],
            [9, 0, 2],
            [2, 2, 2],
            [4, 3, 3],
        ]
        allocation = [
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 2],
            [2, 1, 1],
            [0, 0, 2],
        ]
        banker = Banker(available, max_demand, allocation)
        safe, sequence = banker.is_safe()
        self.assertTrue(safe)
        self.assertEqual(sorted(sequence), list(range(5)))

    def test_grant_safe_request(self) -> None:
        available = [3, 3, 2]
        max_demand = [
            [7, 5, 3],
            [3, 2, 2],
            [9, 0, 2],
            [2, 2, 2],
            [4, 3, 3],
        ]
        allocation = [
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 2],
            [2, 1, 1],
            [0, 0, 2],
        ]
        banker = Banker(available, max_demand, allocation)
        sequence = banker.request_resources(1, [1, 0, 2])
        self.assertIn(1, sequence)
        self.assertEqual(sorted(sequence), list(range(5)))

    def test_deny_unsafe_request(self) -> None:
        available = [3, 3, 2]
        max_demand = [
            [7, 5, 3],
            [3, 2, 2],
            [9, 0, 2],
            [2, 2, 2],
            [4, 3, 3],
        ]
        allocation = [
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 2],
            [2, 1, 1],
            [0, 0, 2],
        ]
        banker = Banker(available, max_demand, allocation)
        with self.assertRaises(UnsafeStateError):
            banker.request_resources(4, [3, 3, 0])

    def test_request_exceeds_need_rejected(self) -> None:
        available = [10, 5]
        max_demand = [[5, 3]]
        allocation = [[1, 1]]
        banker = Banker(available, max_demand, allocation)
        with self.assertRaises(ValueError):
            banker.request_resources(0, [5, 3])

    def test_request_exceeds_available_rejected(self) -> None:
        available = [1, 1]
        max_demand = [[5, 3]]
        allocation = [[1, 1]]
        banker = Banker(available, max_demand, allocation)
        with self.assertRaises(ValueError):
            banker.request_resources(0, [2, 1])

    def test_invalid_constructor_dimensions(self) -> None:
        with self.assertRaises(ValueError):
            Banker([1, 2], [[1]], [[1, 2]])

    def test_allocation_cannot_exceed_max(self) -> None:
        with self.assertRaises(ValueError):
            Banker([5], [[3]], [[4]])


if __name__ == "__main__":
    unittest.main()
