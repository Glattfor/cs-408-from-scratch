"""Tests for direct-mapped, fully-associative, and set-associative caches."""

import unittest

from main import (
    DirectMappedCache,
    FullyAssociativeCache,
    SetAssociativeCache,
    amat,
)


class TestDirectMappedCache(unittest.TestCase):
    def test_hit_after_initial_load(self) -> None:
        cache = DirectMappedCache(capacity=16, block_size=4)
        cache.read(0)
        cache.read(0)
        self.assertEqual(cache.hits, 1)
        self.assertEqual(cache.misses, 1)

    def test_conflict_miss(self) -> None:
        # Two addresses map to the same line in a tiny direct-mapped cache.
        cache = DirectMappedCache(capacity=8, block_size=8)
        cache.read(0)
        cache.read(8)
        cache.read(0)
        self.assertEqual(cache.misses, 3)
        self.assertEqual(cache.hits, 0)

    def test_write_back_dirty_block(self) -> None:
        cache = DirectMappedCache(capacity=8, block_size=8)
        cache.write(0, 123)
        cache.write(8, 456)  # Evicts the dirty block at line 0.
        self.assertEqual(cache.dirty_writebacks, 1)
        self.assertEqual(cache.main_memory[0], 123)


class TestFullyAssociativeCache(unittest.TestCase):
    def test_no_conflict_misses(self) -> None:
        cache = FullyAssociativeCache(capacity=32, block_size=8)
        cache.read(0)
        cache.read(8)
        cache.read(0)
        cache.read(8)
        self.assertEqual(cache.hits, 2)
        self.assertEqual(cache.misses, 2)

    def test_capacity_miss(self) -> None:
        # 2 blocks fit; the third access evicts one and causes a miss on reuse.
        cache = FullyAssociativeCache(capacity=16, block_size=8)
        cache.read(0)
        cache.read(16)
        cache.read(32)
        cache.read(0)
        self.assertEqual(cache.misses, 4)

    def test_lru_eviction(self) -> None:
        cache = FullyAssociativeCache(capacity=16, block_size=8)
        cache.read(0)
        cache.read(16)
        cache.read(0)  # Make block 0 most recently used.
        cache.read(32)  # Should evict block 16.
        cache.read(16)  # Must reload block 16.
        self.assertEqual(cache.misses, 4)


class TestSetAssociativeCache(unittest.TestCase):
    def test_hit_in_same_set(self) -> None:
        cache = SetAssociativeCache(capacity=16, block_size=4, ways=2)
        cache.read(0)
        cache.read(4)  # Same set as 0 in a 4-block 2-way cache.
        cache.read(0)
        cache.read(4)
        self.assertEqual(cache.hits, 2)
        self.assertEqual(cache.misses, 2)

    def test_set_conflict_reduced_by_associativity(self) -> None:
        # 4 addresses map to the same set in a direct-mapped cache but fit in 2-way.
        cache = SetAssociativeCache(capacity=16, block_size=4, ways=2)
        for addr in (0, 16, 0, 16):
            cache.read(addr)
        self.assertEqual(cache.hits, 2)

    def test_lru_within_set(self) -> None:
        cache = SetAssociativeCache(capacity=16, block_size=4, ways=2)
        cache.read(0)
        cache.read(16)
        cache.read(32)  # Evicts 0 (LRU in the set).
        cache.read(0)  # Must reload.
        self.assertEqual(cache.misses, 4)


class TestAMAT(unittest.TestCase):
    def test_zero_miss_rate(self) -> None:
        self.assertEqual(amat(2, 0.0, 100), 2)

    def test_typical_values(self) -> None:
        self.assertAlmostEqual(amat(1, 0.1, 50), 6.0)


if __name__ == "__main__":
    unittest.main()
