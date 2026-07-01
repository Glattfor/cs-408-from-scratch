"""Tests for the memory-management simulators."""

import unittest

from main import (
    ContiguousAllocator,
    MemoryExhaustedError,
    PageFault,
    PagingMMU,
    SegmentationFault,
    SegmentationMMU,
    TLB,
)


class TestContiguousAllocator(unittest.TestCase):
    def test_first_fit_basic(self) -> None:
        alloc = ContiguousAllocator(100)
        self.assertEqual(alloc.allocate("A", 30), 0)
        self.assertEqual(alloc.allocate("B", 20), 30)
        alloc.deallocate("A")
        self.assertEqual(alloc.allocate("C", 10), 0)

    def test_best_fit_chooses_smallest_adequate_hole(self) -> None:
        alloc = ContiguousAllocator(100)
        alloc.allocate("A", 40)
        alloc.allocate("B", 60)
        alloc.deallocate("A")
        # Now one hole of size 40.
        alloc.allocate("C", 30, "best_fit")
        # Should leave a 10-byte remainder in the only hole.
        holes = alloc.free_holes()
        self.assertEqual(len(holes), 1)
        self.assertEqual(holes[0]["size"], 10)

    def test_worst_fit_chooses_largest_hole(self) -> None:
        alloc = ContiguousAllocator(200)
        alloc.allocate("A", 50)
        alloc.allocate("B", 80)
        alloc.deallocate("A")
        # Hole sizes: 50 before B, 70 after B (200-50-80=70).
        alloc.allocate("C", 40, "worst_fit")
        # Worst-fit picks the largest hole (70 after B), leaving 30 there.
        holes = alloc.free_holes()
        sizes = {h["size"] for h in holes}
        self.assertIn(30, sizes)

    def test_coalescing_adjacent_holes(self) -> None:
        alloc = ContiguousAllocator(100)
        alloc.allocate("A", 30)
        alloc.allocate("B", 30)
        alloc.allocate("C", 40)
        alloc.deallocate("A")
        alloc.deallocate("B")
        holes = alloc.free_holes()
        self.assertEqual(len(holes), 1)
        self.assertEqual(holes[0]["size"], 60)

    def test_allocate_too_large_raises(self) -> None:
        alloc = ContiguousAllocator(10)
        with self.assertRaises(MemoryExhaustedError):
            alloc.allocate("A", 20)

    def test_duplicate_name_rejected(self) -> None:
        alloc = ContiguousAllocator(100)
        alloc.allocate("A", 10)
        with self.assertRaises(ValueError):
            alloc.allocate("A", 10)

    def test_deallocate_unknown_raises(self) -> None:
        alloc = ContiguousAllocator(100)
        with self.assertRaises(KeyError):
            alloc.deallocate("A")


class TestSegmentationMMU(unittest.TestCase):
    def test_valid_translation(self) -> None:
        mmu = SegmentationMMU(1024)
        mmu.add_segment("code", 100, 50)
        self.assertEqual(mmu.translate("code", 0), 100)
        self.assertEqual(mmu.translate("code", 49), 149)

    def test_offset_equal_to_limit_is_fault(self) -> None:
        mmu = SegmentationMMU(1024)
        mmu.add_segment("data", 200, 64)
        with self.assertRaises(SegmentationFault):
            mmu.translate("data", 64)

    def test_negative_offset_fault(self) -> None:
        mmu = SegmentationMMU(1024)
        mmu.add_segment("stack", 800, 128)
        with self.assertRaises(SegmentationFault):
            mmu.translate("stack", -1)

    def test_unknown_segment(self) -> None:
        mmu = SegmentationMMU(1024)
        with self.assertRaises(KeyError):
            mmu.translate("heap", 0)


class TestTLB(unittest.TestCase):
    def test_fifo_evicts_oldest(self) -> None:
        tlb = TLB(capacity=2, policy="fifo")
        tlb.insert(1, 0, 10)
        tlb.insert(1, 1, 11)
        tlb.insert(1, 2, 12)
        self.assertIsNone(tlb.lookup(1, 0))
        self.assertEqual(tlb.lookup(1, 1), 11)
        self.assertEqual(tlb.lookup(1, 2), 12)

    def test_lru_evicts_least_recently_used(self) -> None:
        tlb = TLB(capacity=2, policy="lru")
        tlb.insert(1, 0, 10)
        tlb.insert(1, 1, 11)
        tlb.lookup(1, 0)  # page 0 becomes most recently used.
        tlb.insert(1, 2, 12)
        self.assertEqual(tlb.lookup(1, 0), 10)
        self.assertIsNone(tlb.lookup(1, 1))
        self.assertEqual(tlb.lookup(1, 2), 12)


class TestPagingMMU(unittest.TestCase):
    def test_translation_and_offsets(self) -> None:
        mmu = PagingMMU(page_size=16, num_frames=4)
        mmu.allocate_pages(pid=1, num_pages=2)
        physical = mmu.translate(pid=1, logical_address=5)
        self.assertEqual(physical % 16, 5)
        physical = mmu.translate(pid=1, logical_address=21)
        self.assertEqual(physical % 16, 5)

    def test_tlb_hit_after_first_access(self) -> None:
        mmu = PagingMMU(page_size=16, num_frames=4, tlb_capacity=2)
        mmu.allocate_pages(pid=1, num_pages=2)
        mmu.translate(pid=1, logical_address=0)
        self.assertEqual(mmu.tlb.misses, 1)
        self.assertEqual(mmu.tlb.hits, 0)
        mmu.translate(pid=1, logical_address=1)
        self.assertEqual(mmu.tlb.misses, 1)
        self.assertEqual(mmu.tlb.hits, 1)

    def test_invalid_page_raises_page_fault(self) -> None:
        mmu = PagingMMU(page_size=16, num_frames=4)
        mmu.allocate_pages(pid=1, num_pages=1)
        with self.assertRaises(PageFault):
            mmu.translate(pid=1, logical_address=32)

    def test_unknown_pid_raises_page_fault(self) -> None:
        mmu = PagingMMU(page_size=16, num_frames=4)
        with self.assertRaises(PageFault):
            mmu.translate(pid=99, logical_address=0)

    def test_free_pages_returns_frames(self) -> None:
        mmu = PagingMMU(page_size=16, num_frames=4)
        mmu.allocate_pages(pid=1, num_pages=4)
        mmu.free_pages(pid=1)
        self.assertEqual(len(mmu._frames), 4)
        with self.assertRaises(KeyError):
            mmu.free_pages(pid=1)


if __name__ == "__main__":
    unittest.main()
