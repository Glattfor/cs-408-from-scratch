"""
Heaps — binary min/max heap, heapify, heap sort, and priority queue.

Lesson docs: phases/01-data-structures/06-heaps/docs/en.md
"""

from __future__ import annotations

from typing import Any, Generic, TypeVar

T = TypeVar("T")


class BinaryHeap(Generic[T]):
    """Array-based binary heap.

    By default this is a min-heap. Pass ``max_heap=True`` to obtain a
    max-heap. The underlying list is kept as a complete binary tree:

        parent(i) = (i - 1) // 2
        left(i)   = 2 * i + 1
        right(i)  = 2 * i + 2
    """

    def __init__(self, max_heap: bool = False) -> None:
        self._data: list[T] = []
        self._max_heap = max_heap

    @property
    def data(self) -> list[T]:
        """Return a shallow copy of the internal array."""
        return self._data.copy()

    def __len__(self) -> int:
        return len(self._data)

    def _better(self, a: T, b: T) -> bool:
        """Return True when a should be closer to the root than b."""
        if self._max_heap:
            return a >= b
        return a <= b

    def _swap(self, i: int, j: int) -> None:
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def _parent(self, i: int) -> int:
        return (i - 1) // 2

    def _left(self, i: int) -> int:
        return 2 * i + 1

    def _right(self, i: int) -> int:
        return 2 * i + 2

    def _heapify_up(self, i: int) -> None:
        """Restore the heap property by moving index i toward the root."""
        while i > 0:
            p = self._parent(i)
            if self._better(self._data[i], self._data[p]):
                self._swap(i, p)
                i = p
            else:
                break

    def _heapify_down(self, i: int) -> None:
        """Restore the heap property by moving index i toward the leaves."""
        n = len(self._data)
        while True:
            best = i
            left = self._left(i)
            right = self._right(i)
            if left < n and self._better(self._data[left], self._data[best]):
                best = left
            if right < n and self._better(self._data[right], self._data[best]):
                best = right
            if best == i:
                break
            self._swap(i, best)
            i = best

    def build(self, items: list[T]) -> "BinaryHeap[T]":
        """Build a heap from ``items`` in O(n) time."""
        self._data = list(items)
        n = len(self._data)
        # The last parent is at index (n // 2) - 1.
        for i in range(n // 2 - 1, -1, -1):
            self._heapify_down(i)
        return self

    def insert(self, key: T) -> "BinaryHeap[T]":
        """Insert ``key`` into the heap in O(log n) time."""
        self._data.append(key)
        self._heapify_up(len(self._data) - 1)
        return self

    def peek(self) -> T:
        """Return the root without removing it."""
        if not self._data:
            raise IndexError("peek from an empty heap")
        return self._data[0]

    def extract(self) -> T:
        """Remove and return the root in O(log n) time."""
        if not self._data:
            raise IndexError("extract from an empty heap")
        root = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._heapify_down(0)
        return root

    def heap_sort(self, items: list[T]) -> list[T]:
        """Sort ``items`` using heap sort in O(n log n) time.

        For a min-heap the result is ascending; for a max-heap it is
        descending. The internal heap is reset before sorting.
        """
        self.build(items)
        sorted_items: list[T] = []
        while self._data:
            sorted_items.append(self.extract())
        return sorted_items


class PriorityQueue(Generic[T]):
    """Priority queue backed by a binary min-heap.

    Items are stored as ``(priority, value)`` tuples. Lower priority
    numbers are extracted first. Values are not compared, so they can
    be any Python object.
    """

    def __init__(self) -> None:
        self._heap: BinaryHeap[tuple[int, T]] = BinaryHeap(max_heap=False)
        self._counter = 0

    def insert(self, priority: int, value: T) -> "PriorityQueue[T]":
        """Insert ``value`` with the given ``priority``."""
        # A tie-breaker counter makes equal priorities stable and avoids
        # comparing arbitrary value types.
        self._heap.insert((priority, self._counter, value))
        self._counter += 1
        return self

    def peek(self) -> tuple[int, T]:
        """Return (priority, value) of the highest-priority item."""
        p, _, v = self._heap.peek()
        return p, v

    def extract(self) -> tuple[int, T]:
        """Remove and return (priority, value) of the highest-priority item."""
        p, _, v = self._heap.extract()
        return p, v

    def __len__(self) -> int:
        return len(self._heap)


def demo() -> None:
    """Run a self-terminating demo of heap operations."""
    print("=== Min-heap demo ===")
    values = [20, 8, 3, 15, 10, 1, 12]
    heap = BinaryHeap[int]().build(values)
    print(f"Input:           {values}")
    print(f"Heap array:      {heap.data}")
    print(f"Peek min:        {heap.peek()}")
    print(f"Extract min:     {heap.extract()}")
    print(f"After extract:   {heap.data}")

    print("\n=== Max-heap demo ===")
    max_heap = BinaryHeap[int](max_heap=True).build(values)
    print(f"Input:           {values}")
    print(f"Heap array:      {max_heap.data}")
    print(f"Extract max:     {max_heap.extract()}")

    print("\n=== Heap sort demo ===")
    unsorted = [9, 4, 7, 1, 3, 8, 5]
    sorted_asc = BinaryHeap[int]().heap_sort(unsorted)
    sorted_desc = BinaryHeap[int](max_heap=True).heap_sort(unsorted)
    print(f"Unsorted:        {unsorted}")
    print(f"Ascending:       {sorted_asc}")
    print(f"Descending:      {sorted_desc}")

    print("\n=== Priority queue demo ===")
    pq: PriorityQueue[str] = PriorityQueue()
    pq.insert(2, "email").insert(1, "alert").insert(3, "backup")
    print("Priority queue processing order:")
    while pq:
        priority, task = pq.extract()
        print(f"  priority {priority}: {task}")


if __name__ == "__main__":
    demo()
