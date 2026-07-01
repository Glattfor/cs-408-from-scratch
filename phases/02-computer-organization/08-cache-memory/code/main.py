"""
Cache Memory — direct-mapped, fully-associative, and set-associative cache
simulators with LRU replacement and write-back behaviour.

Lesson docs: phases/02-computer-organization/08-cache-memory/docs/en.md
"""

from __future__ import annotations

import math
from collections import OrderedDict
from typing import Any


class CacheLine:
    """One cache line (block) holding a tag, valid/dirty bits, and data."""

    def __init__(self, block_size: int) -> None:
        self.block_size = block_size
        self.valid = False
        self.dirty = False
        self.tag: int | None = None
        # Simulated block contents: addressible byte -> word value.
        self.data: dict[int, int] = {}
        self.last_used = 0

    def load(self, tag: int, main_memory: dict[int, int], block_address: int) -> None:
        """Load a block from main memory into this line."""
        self.valid = True
        self.dirty = False
        self.tag = tag
        self.data = {}
        for offset in range(self.block_size):
            self.data[offset] = main_memory.get(block_address + offset, 0)

    def read(self, offset: int) -> int:
        return self.data.get(offset, 0)

    def write(self, offset: int, value: int) -> None:
        self.data[offset] = value & 0xFFFFFFFF
        self.dirty = True

    def write_back(self, main_memory: dict[int, int], block_address: int) -> None:
        """Write the line back to main memory if it is dirty."""
        if self.valid and self.dirty:
            for offset, value in self.data.items():
                main_memory[block_address + offset] = value
            self.dirty = False

    def __repr__(self) -> str:
        return (
            f"CacheLine(tag={self.tag}, valid={self.valid}, "
            f"dirty={self.dirty}, last_used={self.last_used})"
        )


class Cache:
    """Base class for cache simulators."""

    def __init__(self, capacity: int, block_size: int) -> None:
        if capacity % block_size != 0:
            raise ValueError("capacity must be a multiple of block_size")
        self.capacity = capacity
        self.block_size = block_size
        self.num_blocks = capacity // block_size
        self.hits = 0
        self.misses = 0
        self.dirty_writebacks = 0
        self.access_counter = 0
        self.main_memory: dict[int, int] = {}

    @property
    def accesses(self) -> int:
        return self.hits + self.misses

    @property
    def hit_rate(self) -> float:
        if self.accesses == 0:
            return 0.0
        return self.hits / self.accesses

    @property
    def miss_rate(self) -> float:
        return 1.0 - self.hit_rate

    def _split_address(self, address: int) -> tuple[int, int, int]:
        """Return (tag, index, offset) for the given byte address."""
        offset_bits = int(math.log2(self.block_size))
        offset = address & (self.block_size - 1)
        block_address = address >> offset_bits
        return block_address, 0, offset

    def _touch(self, line: CacheLine) -> None:
        self.access_counter += 1
        line.last_used = self.access_counter

    def read(self, address: int) -> int:
        """Read a word from the cache, fetching from memory on miss."""
        tag, index, offset = self._split_address(address)
        line = self._find_line(tag, index)
        if line is not None:
            self.hits += 1
            self._touch(line)
            return line.read(offset)

        self.misses += 1
        line = self._allocate_line(tag, index)
        block_address = address - offset
        line.load(tag, self.main_memory, block_address)
        self._touch(line)
        return line.read(offset)

    def write(self, address: int, value: int) -> None:
        """Write a word through the cache (write-back with write-allocate)."""
        tag, index, offset = self._split_address(address)
        line = self._find_line(tag, index)
        if line is not None:
            self.hits += 1
            line.write(offset, value)
            self._touch(line)
            return

        self.misses += 1
        line = self._allocate_line(tag, index)
        block_address = address - offset
        line.load(tag, self.main_memory, block_address)
        line.write(offset, value)
        self._touch(line)

    def _find_line(self, tag: int, index: int) -> CacheLine | None:
        """Return the matching valid line, or None on miss."""
        raise NotImplementedError

    def _allocate_line(self, tag: int, index: int) -> CacheLine:
        """Choose and return a line for the requested block, evicting if needed."""
        raise NotImplementedError

    def stats(self) -> dict[str, Any]:
        return {
            "hits": self.hits,
            "misses": self.misses,
            "accesses": self.accesses,
            "hit_rate": self.hit_rate,
            "miss_rate": self.miss_rate,
            "dirty_writebacks": self.dirty_writebacks,
        }


class DirectMappedCache(Cache):
    """Direct-mapped cache: each memory block maps to exactly one line."""

    def __init__(self, capacity: int, block_size: int) -> None:
        super().__init__(capacity, block_size)
        self.lines = [CacheLine(block_size) for _ in range(self.num_blocks)]

    def _split_address(self, address: int) -> tuple[int, int, int]:
        offset_bits = int(math.log2(self.block_size))
        index_bits = int(math.log2(self.num_blocks))
        offset = address & (self.block_size - 1)
        index = (address >> offset_bits) & (self.num_blocks - 1)
        tag = address >> (offset_bits + index_bits)
        return tag, index, offset

    def _find_line(self, tag: int, index: int) -> CacheLine | None:
        line = self.lines[index]
        if line.valid and line.tag == tag:
            return line
        return None

    def _allocate_line(self, tag: int, index: int) -> CacheLine:
        line = self.lines[index]
        if line.valid and line.dirty:
            self.dirty_writebacks += 1
            self._write_back_line(line, index)
        return line

    def _write_back_line(self, line: CacheLine, index: int) -> None:
        offset_bits = int(math.log2(self.block_size))
        block_address = (line.tag << (offset_bits + int(math.log2(self.num_blocks)))) | (index << offset_bits)
        line.write_back(self.main_memory, block_address)


class FullyAssociativeCache(Cache):
    """Fully associative cache: a block may be placed in any line."""

    def __init__(self, capacity: int, block_size: int) -> None:
        super().__init__(capacity, block_size)
        self.lines = [CacheLine(block_size) for _ in range(self.num_blocks)]

    def _split_address(self, address: int) -> tuple[int, int, int]:
        offset_bits = int(math.log2(self.block_size))
        offset = address & (self.block_size - 1)
        tag = address >> offset_bits
        return tag, 0, offset

    def _find_line(self, tag: int, index: int) -> CacheLine | None:
        for line in self.lines:
            if line.valid and line.tag == tag:
                return line
        return None

    def _allocate_line(self, tag: int, index: int) -> CacheLine:
        # First look for an invalid line.
        for line in self.lines:
            if not line.valid:
                return line
        # Otherwise evict the least-recently-used valid line.
        lru = min(self.lines, key=lambda line: line.last_used)
        if lru.dirty:
            self.dirty_writebacks += 1
            self._write_back_line(lru)
        lru.valid = False
        return lru

    def _write_back_line(self, line: CacheLine) -> None:
        offset_bits = int(math.log2(self.block_size))
        block_address = line.tag << offset_bits
        line.write_back(self.main_memory, block_address)


class SetAssociativeCache(Cache):
    """k-way set-associative cache with LRU replacement within each set."""

    def __init__(self, capacity: int, block_size: int, ways: int) -> None:
        super().__init__(capacity, block_size)
        if self.num_blocks % ways != 0:
            raise ValueError("capacity must yield an integer number of sets for the given associativity")
        self.ways = ways
        self.num_sets = self.num_blocks // ways
        self.sets: list[list[CacheLine]] = [
            [CacheLine(block_size) for _ in range(ways)] for _ in range(self.num_sets)
        ]

    def _split_address(self, address: int) -> tuple[int, int, int]:
        offset_bits = int(math.log2(self.block_size))
        index_bits = int(math.log2(self.num_sets))
        offset = address & (self.block_size - 1)
        index = (address >> offset_bits) & (self.num_sets - 1)
        tag = address >> (offset_bits + index_bits)
        return tag, index, offset

    def _find_line(self, tag: int, index: int) -> CacheLine | None:
        for line in self.sets[index]:
            if line.valid and line.tag == tag:
                return line
        return None

    def _allocate_line(self, tag: int, index: int) -> CacheLine:
        lines = self.sets[index]
        for line in lines:
            if not line.valid:
                return line
        lru = min(lines, key=lambda line: line.last_used)
        if lru.dirty:
            self.dirty_writebacks += 1
            self._write_back_line(lru, index)
        lru.valid = False
        return lru

    def _write_back_line(self, line: CacheLine, index: int) -> None:
        offset_bits = int(math.log2(self.block_size))
        index_bits = int(math.log2(self.num_sets))
        block_address = (line.tag << (offset_bits + index_bits)) | (index << offset_bits)
        line.write_back(self.main_memory, block_address)


def amat(hit_time: float, miss_rate: float, miss_penalty: float) -> float:
    """Average Memory Access Time = hit_time + miss_rate * miss_penalty."""
    return hit_time + miss_rate * miss_penalty


def _demo() -> None:
    # A small address sequence that shows the difference between mapping strategies.
    # We access two arrays that alias in a direct-mapped cache but not in a 2-way cache.
    accesses = [
        ("read", 0x100),
        ("read", 0x104),
        ("read", 0x200),
        ("read", 0x204),
        ("read", 0x100),
        ("read", 0x104),
        ("read", 0x200),
        ("read", 0x204),
    ]

    configs = [
        ("Direct mapped", DirectMappedCache(capacity=32, block_size=8)),
        ("Fully associative", FullyAssociativeCache(capacity=32, block_size=8)),
        ("2-way set associative", SetAssociativeCache(capacity=32, block_size=8, ways=2)),
    ]

    print("=== Cache Memory demo ===\n")
    print(f"Address sequence: {[a[1] for a in accesses]}\n")

    for name, cache in configs:
        for op, addr in accesses:
            if op == "read":
                cache.read(addr)
            else:
                cache.write(addr, 0xDEADBEEF)
        print(f"{name:25} hits={cache.hits} misses={cache.misses} hit_rate={cache.hit_rate:.2%}")

    print("\n=== AMAT example ===")
    print(f"hit_time=1, miss_penalty=50, miss_rate=0.05 -> AMAT = {amat(1, 0.05, 50):.2f} cycles")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
