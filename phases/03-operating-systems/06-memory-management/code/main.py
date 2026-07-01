"""
Memory Management — contiguous allocation, segmentation, paging, and TLB simulation.

Lesson docs: phases/03-operating-systems/06-memory-management/docs/en.md
"""

from __future__ import annotations

from collections import OrderedDict
from typing import Any


class MemoryExhaustedError(Exception):
    """Raised when a request cannot be satisfied by the remaining free memory."""


class SegmentationFault(Exception):
    """Raised when a segmented offset is outside the segment limit."""


class PageFault(Exception):
    """Raised when a logical page has no backing frame in memory."""


class ContiguousAllocator:
    """Contiguous memory allocator with first/best/worst-fit placement."""

    def __init__(self, size: int) -> None:
        if size <= 0:
            raise ValueError("memory size must be positive")
        self._size = size
        self._blocks: list[dict[str, Any]] = [
            {"start": 0, "size": size, "free": True, "name": None}
        ]

    @property
    def size(self) -> int:
        return self._size

    def allocated_blocks(self) -> list[dict[str, Any]]:
        return [b for b in self._blocks if not b["free"]]

    def free_holes(self) -> list[dict[str, Any]]:
        return [b for b in self._blocks if b["free"]]

    def allocate(self, name: str, size: int, strategy: str = "first_fit") -> int:
        if size <= 0:
            raise ValueError("allocation size must be positive")
        if any(not b["free"] and b["name"] == name for b in self._blocks):
            raise ValueError(f"process {name!r} already has an allocation")

        candidates = [(i, b) for i, b in enumerate(self._blocks) if b["free"] and b["size"] >= size]
        if not candidates:
            raise MemoryExhaustedError(f"cannot allocate {size} bytes")

        if strategy == "first_fit":
            chosen_idx, chosen = candidates[0]
        elif strategy == "best_fit":
            chosen_idx, chosen = min(candidates, key=lambda x: x[1]["size"])
        elif strategy == "worst_fit":
            chosen_idx, chosen = max(candidates, key=lambda x: x[1]["size"])
        else:
            raise ValueError(f"unknown strategy {strategy!r}")

        base = chosen["start"]
        if chosen["size"] == size:
            chosen["free"] = False
            chosen["name"] = name
        else:
            allocated = {"start": base, "size": size, "free": False, "name": name}
            remaining = {
                "start": base + size,
                "size": chosen["size"] - size,
                "free": True,
                "name": None,
            }
            self._blocks[chosen_idx] = allocated
            self._blocks.insert(chosen_idx + 1, remaining)
        return base

    def deallocate(self, name: str) -> None:
        for i, block in enumerate(self._blocks):
            if not block["free"] and block["name"] == name:
                block["free"] = True
                block["name"] = None
                self._coalesce(i)
                return
        raise KeyError(f"no allocated block named {name!r}")

    def _coalesce(self, index: int) -> None:
        # Merge with previous block if it is free.
        if index > 0 and self._blocks[index - 1]["free"]:
            prev = self._blocks[index - 1]
            curr = self._blocks[index]
            prev["size"] += curr["size"]
            del self._blocks[index]
            index -= 1
        # Merge with next block if it is free.
        if index + 1 < len(self._blocks) and self._blocks[index + 1]["free"]:
            curr = self._blocks[index]
            nxt = self._blocks[index + 1]
            curr["size"] += nxt["size"]
            del self._blocks[index + 1]


class SegmentationMMU:
    """Segmented memory manager: each segment has a base and a limit."""

    def __init__(self, physical_size: int) -> None:
        if physical_size <= 0:
            raise ValueError("physical size must be positive")
        self._physical_size = physical_size
        self._segments: dict[str, tuple[int, int]] = {}

    def add_segment(self, name: str, base: int, limit: int) -> None:
        if limit <= 0:
            raise ValueError("segment limit must be positive")
        if base < 0 or base + limit > self._physical_size:
            raise ValueError("segment does not fit in physical memory")
        self._segments[name] = (base, limit)

    def translate(self, segment: str, offset: int) -> int:
        if segment not in self._segments:
            raise KeyError(f"unknown segment {segment!r}")
        base, limit = self._segments[segment]
        if offset < 0 or offset >= limit:
            raise SegmentationFault(
                f"offset {offset} out of bounds for segment {segment!r} (limit {limit})"
            )
        return base + offset


class TLB:
    """Small cache of (pid, page) -> frame translations."""

    def __init__(self, capacity: int, policy: str = "fifo") -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if policy not in {"fifo", "lru"}:
            raise ValueError("policy must be 'fifo' or 'lru'")
        self._capacity = capacity
        self._policy = policy
        self._entries: OrderedDict[tuple[int, int], int] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def lookup(self, pid: int, page: int) -> int | None:
        key = (pid, page)
        if key in self._entries:
            self.hits += 1
            if self._policy == "lru":
                self._entries.move_to_end(key)
            return self._entries[key]
        self.misses += 1
        return None

    def insert(self, pid: int, page: int, frame: int) -> None:
        key = (pid, page)
        self._entries[key] = frame
        self._entries.move_to_end(key)
        if len(self._entries) > self._capacity:
            self._entries.popitem(last=False)

    def flush(self) -> None:
        self._entries.clear()
        self.hits = 0
        self.misses = 0


class PagingMMU:
    """Paging MMU with per-process page tables and a shared TLB."""

    def __init__(self, page_size: int, num_frames: int, tlb_capacity: int = 4) -> None:
        if page_size <= 0 or (page_size & (page_size - 1)) != 0:
            raise ValueError("page_size must be a positive power of two")
        if num_frames <= 0:
            raise ValueError("num_frames must be positive")
        self._page_size = page_size
        self._page_shift = page_size.bit_length() - 1
        self._frames = list(range(num_frames))
        self._page_tables: dict[int, dict[int, int]] = {}
        self.tlb = TLB(tlb_capacity, policy="lru")

    @property
    def page_size(self) -> int:
        return self._page_size

    def allocate_pages(self, pid: int, num_pages: int) -> None:
        if pid in self._page_tables:
            raise ValueError(f"page table for pid {pid} already exists")
        if num_pages > len(self._frames):
            raise MemoryExhaustedError(f"not enough free frames for {num_pages} pages")
        table: dict[int, int] = {}
        for page in range(num_pages):
            table[page] = self._frames.pop(0)
        self._page_tables[pid] = table

    def free_pages(self, pid: int) -> None:
        if pid not in self._page_tables:
            raise KeyError(f"no page table for pid {pid}")
        table = self._page_tables.pop(pid)
        for frame in table.values():
            self._frames.append(frame)
        # Remove this pid's entries from the TLB.
        for key in list(self.tlb._entries.keys()):
            if key[0] == pid:
                del self.tlb._entries[key]

    def translate(self, pid: int, logical_address: int) -> int:
        if logical_address < 0:
            raise ValueError("logical address cannot be negative")
        page = logical_address >> self._page_shift
        offset = logical_address & (self._page_size - 1)

        frame = self.tlb.lookup(pid, page)
        if frame is None:
            table = self._page_tables.get(pid)
            if table is None:
                raise PageFault(f"no page table for pid {pid}")
            if page not in table:
                raise PageFault(f"page {page} not resident for pid {pid}")
            frame = table[page]
            self.tlb.insert(pid, page, frame)
        return frame * self._page_size + offset


def _demo_contiguous() -> None:
    print("=== Contiguous allocation demo ===")
    allocator = ContiguousAllocator(size=1000)
    a = allocator.allocate("A", 200, "first_fit")
    b = allocator.allocate("B", 150, "first_fit")
    print(f"Allocated A at {a}, B at {b}")
    allocator.deallocate("A")
    print(f"After A exits, holes: {allocator.free_holes()}")
    c = allocator.allocate("C", 120, "first_fit")
    print(f"First-fit allocates C at {c}")
    d = allocator.allocate("D", 80, "best_fit")
    print(f"Best-fit allocates D at {d}")
    print(f"Remaining holes: {allocator.free_holes()}")


def _demo_segmentation() -> None:
    print("\n=== Segmentation demo ===")
    mmu = SegmentationMMU(physical_size=1024)
    mmu.add_segment("code", base=0, limit=128)
    mmu.add_segment("data", base=256, limit=256)
    mmu.add_segment("stack", base=768, limit=128)
    print("code[10] ->", mmu.translate("code", 10))
    print("data[20] ->", mmu.translate("data", 20))
    print("stack[0] ->", mmu.translate("stack", 0))
    try:
        mmu.translate("data", 300)
    except SegmentationFault as exc:
        print("Segmentation fault caught:", exc)


def _demo_paging() -> None:
    print("\n=== Paging + TLB demo ===")
    mmu = PagingMMU(page_size=16, num_frames=8, tlb_capacity=2)
    mmu.allocate_pages(pid=1, num_pages=3)
    print(f"Page size = {mmu.page_size}, frames for pid 1 = {mmu._page_tables[1]}")

    addresses = [0, 5, 16, 20, 32, 16, 0]
    for addr in addresses:
        physical = mmu.translate(pid=1, logical_address=addr)
        print(f"logical {addr:3d} -> physical {physical:3d} (TLB hits={mmu.tlb.hits}, misses={mmu.tlb.misses})")

    try:
        mmu.translate(pid=1, logical_address=80)
    except PageFault as exc:
        print("Page fault caught:", exc)


def main() -> None:
    _demo_contiguous()
    _demo_segmentation()
    _demo_paging()


if __name__ == "__main__":
    main()
