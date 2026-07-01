"""
Memory Hierarchy — simulate the register/cache/RAM/disk pyramid, locality,
hit/miss behaviour, and Average Memory Access Time (AMAT).

Lesson docs: phases/02-computer-organization/07-memory-hierarchy/docs/en.md
"""

from __future__ import annotations

from collections import OrderedDict
from typing import Any


class MemoryLevel:
    """One level in the memory hierarchy (register file, cache, RAM, disk, etc.)."""

    def __init__(self, name: str, capacity: int, access_time: int) -> None:
        self.name = name
        self.capacity = capacity
        self.access_time = access_time
        # OrderedDict used as an LRU cache: oldest at the front, newest at the back.
        self.blocks: OrderedDict[int, bool] = OrderedDict()
        self.hits = 0
        self.misses = 0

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

    def contains(self, block: int) -> bool:
        return block in self.blocks

    def record_hit(self, block: int) -> None:
        self.hits += 1
        self.blocks.move_to_end(block)

    def record_miss(self) -> None:
        self.misses += 1

    def load(self, block: int) -> None:
        """Insert or refresh a block using LRU eviction."""
        if block in self.blocks:
            self.blocks.move_to_end(block)
            return
        if len(self.blocks) >= self.capacity:
            self.blocks.popitem(last=False)
        self.blocks[block] = True
        self.blocks.move_to_end(block)

    def __repr__(self) -> str:
        return (
            f"MemoryLevel({self.name!r}, capacity={self.capacity}, "
            f"access_time={self.access_time}, hits={self.hits}, misses={self.misses})"
        )


class MemoryHierarchy:
    """A stack of memory levels from fastest (index 0) to slowest."""

    def __init__(
        self,
        levels: list[MemoryLevel],
        ram_time: int,
        disk_time: int,
        block_size: int = 4,
    ) -> None:
        self.levels = levels
        self.ram_time = ram_time
        self.disk_time = disk_time
        self.block_size = block_size

    def block_id(self, address: int) -> int:
        return address // self.block_size

    def access(self, address: int) -> tuple[int, str]:
        """Access *address* and return (total_time, level_that_supplied_data)."""
        block = self.block_id(address)
        time = 0
        for idx, level in enumerate(self.levels):
            time += level.access_time
            if level.contains(block):
                level.record_hit(block)
                # Data found at this level; promote it to every faster level.
                for faster in self.levels[:idx]:
                    faster.load(block)
                return time, level.name
            level.record_miss()
        # Not in any cache: fetch from RAM (page hit) or disk (page fault).
        # For this simulation RAM always holds the backing block.
        time += self.ram_time
        supplier = "RAM"
        for level in self.levels:
            level.load(block)
        return time, supplier

    def amat(self) -> float:
        """Compute Average Memory Access Time recursively from the fastest level."""
        return self._amat_from(0)

    def _amat_from(self, level_idx: int) -> float:
        if level_idx >= len(self.levels):
            return self.ram_time
        level = self.levels[level_idx]
        if level.accesses == 0:
            return float(level.access_time)
        hit_rate = level.hit_rate
        return level.access_time + (1 - hit_rate) * self._amat_from(level_idx + 1)

    def locality_report(self, addresses: list[int]) -> dict[str, Any]:
        """Run a sequence of accesses and report locality-related statistics."""
        for addr in addresses:
            self.access(addr)
        unique_blocks = {self.block_id(a) for a in addresses}
        repeated_addresses = len(addresses) - len(set(addresses))
        return {
            "total_accesses": len(addresses),
            "unique_blocks": len(unique_blocks),
            "repeated_addresses": repeated_addresses,
            "l1_hit_rate": self.levels[0].hit_rate,
            "amat": self.amat(),
        }


def build_toy_hierarchy() -> MemoryHierarchy:
    """A toy hierarchy matching the classic CS textbook pyramid."""
    # Only cache levels live in the levels list; RAM and disk are backing stores.
    levels = [
        MemoryLevel("L1 cache", capacity=4, access_time=1),
        MemoryLevel("L2 cache", capacity=16, access_time=4),
    ]
    return MemoryHierarchy(levels, ram_time=100, disk_time=10_000_000, block_size=4)


def demonstrate_temporal_locality() -> None:
    print("\n=== Temporal locality: same address accessed repeatedly ===")
    mem = build_toy_hierarchy()
    addr = 42
    for i in range(5):
        time, supplier = mem.access(addr)
        print(f"  access {i}: time={time}, supplier={supplier}")
    print(f"  L1 hit rate: {mem.levels[0].hit_rate:.2%}")


def demonstrate_spatial_locality() -> None:
    print("\n=== Spatial locality: sequential addresses in the same block ===")
    mem = build_toy_hierarchy()
    base = 40
    for offset in range(4):
        time, supplier = mem.access(base + offset)
        print(f"  access addr {base + offset}: time={time}, supplier={supplier}")
    print(f"  L1 hit rate: {mem.levels[0].hit_rate:.2%}")


def demonstrate_capacity_miss() -> None:
    print("\n=== Capacity miss: working set exceeds L1 size ===")
    mem = build_toy_hierarchy()
    # Access more distinct blocks than the L1 can hold, then revisit them.
    distinct = [i * mem.block_size for i in range(8)]
    for addr in distinct:
        mem.access(addr)
    for addr in distinct:
        mem.access(addr)
    print(f"  L1 hits={mem.levels[0].hits}, misses={mem.levels[0].misses}")
    print(f"  L2 hits={mem.levels[1].hits}, misses={mem.levels[1].misses}")
    print(f"  AMAT: {mem.amat():.2f} time units")


def demonstrate_amat_formula() -> None:
    print("\n=== AMAT calculation ===")
    mem = build_toy_hierarchy()
    # Generate a mix of hits and misses.
    accesses = [0, 0, 4, 8, 0, 12, 0, 4]
    for addr in accesses:
        mem.access(addr)
    print(f"  L1: {mem.levels[0].hits} hits / {mem.levels[0].accesses} accesses")
    print(f"  L2: {mem.levels[1].hits} hits / {mem.levels[1].accesses} accesses")
    print(f"  RAM always supplied the initial block")
    print(f"  AMAT = {mem.amat():.2f} time units")
    # Manual check.
    l1 = mem.levels[0]
    l2 = mem.levels[1]
    manual = l1.access_time + (1 - l1.hit_rate) * (
        l2.access_time + (1 - l2.hit_rate) * mem.ram_time
    )
    print(f"  Manual check: {manual:.2f} time units")


def _demo() -> None:
    print("=== Memory Hierarchy Demo ===")
    demonstrate_temporal_locality()
    demonstrate_spatial_locality()
    demonstrate_capacity_miss()
    demonstrate_amat_formula()


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
