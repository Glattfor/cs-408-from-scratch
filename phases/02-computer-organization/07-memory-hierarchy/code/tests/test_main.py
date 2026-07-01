"""Tests for the memory hierarchy simulation."""

import unittest

from main import MemoryHierarchy, MemoryLevel, build_toy_hierarchy


class TestMemoryLevel(unittest.TestCase):
    def test_hit_and_miss_counting(self) -> None:
        level = MemoryLevel("test", capacity=2, access_time=1)
        level.load(0)
        level.record_hit(0)
        level.record_miss()
        self.assertEqual(level.hits, 1)
        self.assertEqual(level.misses, 1)
        self.assertAlmostEqual(level.hit_rate, 0.5)

    def test_lru_eviction(self) -> None:
        level = MemoryLevel("test", capacity=2, access_time=1)
        level.load(1)
        level.load(2)
        level.load(3)  # Evicts 1 because 2 was loaded more recently.
        self.assertFalse(level.contains(1))
        self.assertTrue(level.contains(2))
        self.assertTrue(level.contains(3))

    def test_lru_refresh_on_access(self) -> None:
        level = MemoryLevel("test", capacity=2, access_time=1)
        level.load(1)
        level.load(2)
        level.load(1)  # Refresh 1.
        level.load(3)  # Evicts 2.
        self.assertTrue(level.contains(1))
        self.assertFalse(level.contains(2))
        self.assertTrue(level.contains(3))


class TestMemoryHierarchy(unittest.TestCase):
    def test_temporal_locality_creates_l1_hits(self) -> None:
        mem = build_toy_hierarchy()
        addr = 8
        mem.access(addr)
        mem.access(addr)
        time, supplier = mem.access(addr)
        self.assertEqual(supplier, "L1 cache")
        self.assertEqual(mem.levels[0].hits, 2)
        self.assertEqual(mem.levels[0].misses, 1)

    def test_spatial_locality_within_block(self) -> None:
        mem = build_toy_hierarchy()
        base = 20
        # First access misses L1 and loads the whole block.
        mem.access(base)
        # Second access in the same block should hit L1.
        time, supplier = mem.access(base + 1)
        self.assertEqual(supplier, "L1 cache")
        self.assertEqual(mem.levels[0].hits, 1)
        self.assertEqual(mem.levels[0].misses, 1)

    def test_all_levels_miss_before_ram(self) -> None:
        mem = build_toy_hierarchy()
        time, supplier = mem.access(1000)
        self.assertEqual(supplier, "RAM")
        self.assertEqual(time, 1 + 4 + 100)
        for level in mem.levels:
            self.assertEqual(level.misses, 1)

    def test_amat_with_single_cache(self) -> None:
        levels = [MemoryLevel("L1", capacity=10, access_time=2)]
        mem = MemoryHierarchy(levels, ram_time=100, disk_time=1_000_000, block_size=4)
        # Access the same address twice: first misses, second hits.
        mem.access(0)
        mem.access(0)
        self.assertEqual(mem.levels[0].hit_rate, 0.5)
        self.assertAlmostEqual(mem.amat(), 2 + 0.5 * 100)

    def test_capacity_miss_evicts_oldest_block(self) -> None:
        mem = build_toy_hierarchy()
        # Fill L1 beyond capacity with distinct blocks.
        for i in range(mem.levels[0].capacity + 2):
            mem.access(i * mem.block_size)
        # The first loaded block should have been evicted from L1.
        time, supplier = mem.access(0)
        self.assertNotEqual(supplier, "L1 cache")
        # But it should still be in L2.
        self.assertTrue(mem.levels[1].contains(mem.block_id(0)))

    def test_locality_report_returns_expected_keys(self) -> None:
        mem = build_toy_hierarchy()
        report = mem.locality_report([0, 0, 4, 4, 8, 8])
        self.assertIn("total_accesses", report)
        self.assertIn("unique_blocks", report)
        self.assertIn("repeated_addresses", report)
        self.assertIn("l1_hit_rate", report)
        self.assertIn("amat", report)
        self.assertEqual(report["total_accesses"], 6)
        self.assertEqual(report["repeated_addresses"], 3)


if __name__ == "__main__":
    unittest.main()
