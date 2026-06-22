"""
Searching and Hashing — linear search, binary search, and two hash tables.

Lesson docs: phases/01-data-structures/12-searching-and-hashing/docs/en.md
"""

from __future__ import annotations

from typing import Any, Generic, Iterator, TypeVar

K = TypeVar("K")
V = TypeVar("V")


# Sentinel object that marks a deleted slot in the open-addressing table.
_TOMBSTONE = object()


def linear_search(seq: Any, target: Any) -> int:
    """Return the first index of target in seq, or -1 if not found."""
    for i, item in enumerate(seq):
        if item == target:
            return i
    return -1


def binary_search_iterative(sorted_seq: Any, target: Any) -> int:
    """Return the index of target in a sorted sequence, or -1 if not found."""
    low = 0
    high = len(sorted_seq)
    while low < high:
        mid = (low + high) // 2
        value = sorted_seq[mid]
        if value == target:
            return mid
        if value < target:
            low = mid + 1
        else:
            high = mid
    return -1


def binary_search_recursive(
    sorted_seq: Any, target: Any, low: int = 0, high: int | None = None
) -> int:
    """Recursive binary search. Returns an index or -1."""
    if high is None:
        high = len(sorted_seq)
    if low >= high:
        return -1
    mid = (low + high) // 2
    value = sorted_seq[mid]
    if value == target:
        return mid
    if value < target:
        return binary_search_recursive(sorted_seq, target, mid + 1, high)
    return binary_search_recursive(sorted_seq, target, low, mid)


class HashTableChaining(Generic[K, V]):
    """Hash table using separate chaining for collision resolution."""

    _LOAD_FACTOR_THRESHOLD = 0.75

    def __init__(self, initial_capacity: int = 8) -> None:
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be positive")
        self._capacity = initial_capacity
        self._buckets: list[list[tuple[K, V]]] = [[] for _ in range(self._capacity)]
        self._size = 0

    def _index(self, key: K) -> int:
        return hash(key) % self._capacity

    def _maybe_grow(self) -> None:
        if self._size / self._capacity > self._LOAD_FACTOR_THRESHOLD:
            self._resize(self._capacity * 2)

    def _resize(self, new_capacity: int) -> None:
        old_buckets = self._buckets
        self._capacity = max(new_capacity, 1)
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0
        for bucket in old_buckets:
            for key, value in bucket:
                self[key] = value

    def __setitem__(self, key: K, value: V) -> None:
        self._maybe_grow()
        idx = self._index(key)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1

    def __getitem__(self, key: K) -> V:
        idx = self._index(key)
        for k, v in self._buckets[idx]:
            if k == key:
                return v
        raise KeyError(key)

    def __delitem__(self, key: K) -> None:
        idx = self._index(key)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return
        raise KeyError(key)

    def __contains__(self, key: K) -> bool:
        try:
            self[key]
            return True
        except KeyError:
            return False

    def __len__(self) -> int:
        return self._size

    def keys(self) -> Iterator[K]:
        for bucket in self._buckets:
            for key, _ in bucket:
                yield key

    def items(self) -> Iterator[tuple[K, V]]:
        for bucket in self._buckets:
            yield from bucket


class HashTableOpenAddressing(Generic[K, V]):
    """Hash table using open addressing with linear probing."""

    _LOAD_FACTOR_THRESHOLD = 0.7

    def __init__(self, initial_capacity: int = 8) -> None:
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be positive")
        self._capacity = initial_capacity
        self._table: list[tuple[K, V] | None | Any] = [None] * self._capacity
        self._size = 0
        self._tombstones = 0

    def _index(self, key: K, probe: int) -> int:
        return (hash(key) + probe) % self._capacity

    def _lookup_index(self, key: K) -> int | None:
        """Return the index of key if present, otherwise None."""
        for probe in range(self._capacity):
            idx = self._index(key, probe)
            entry = self._table[idx]
            if entry is None:
                return None
            if entry is _TOMBSTONE:
                continue
            if entry[0] == key:
                return idx
        return None

    def _insert_index(self, key: K) -> int:
        """Return the index where key should be stored (existing or first free)."""
        for probe in range(self._capacity):
            idx = self._index(key, probe)
            entry = self._table[idx]
            if entry is None or entry is _TOMBSTONE:
                return idx
            if entry[0] == key:
                return idx
        raise RuntimeError("hash table is full")

    def _maybe_grow(self) -> None:
        if self._size / self._capacity > self._LOAD_FACTOR_THRESHOLD:
            self._resize(self._capacity * 2)

    def _maybe_rehash(self) -> None:
        # Rehash in place when tombstones outlive active entries, to keep lookups fast.
        if self._tombstones > self._size and self._size > 0:
            self._resize(self._capacity)

    def _resize(self, new_capacity: int) -> None:
        items = [
            entry for entry in self._table
            if entry is not None and entry is not _TOMBSTONE
        ]
        self._capacity = max(new_capacity, len(items) + 1)
        self._table = [None] * self._capacity
        self._size = 0
        self._tombstones = 0
        for key, value in items:
            self[key] = value

    def __setitem__(self, key: K, value: V) -> None:
        self._maybe_grow()
        idx = self._insert_index(key)
        current = self._table[idx]
        if current is None or current is _TOMBSTONE:
            self._size += 1
            if current is _TOMBSTONE:
                self._tombstones -= 1
        self._table[idx] = (key, value)

    def __getitem__(self, key: K) -> V:
        idx = self._lookup_index(key)
        if idx is None:
            raise KeyError(key)
        return self._table[idx][1]

    def __delitem__(self, key: K) -> None:
        idx = self._lookup_index(key)
        if idx is None:
            raise KeyError(key)
        self._table[idx] = _TOMBSTONE
        self._size -= 1
        self._tombstones += 1
        self._maybe_rehash()

    def __contains__(self, key: K) -> bool:
        return self._lookup_index(key) is not None

    def __len__(self) -> int:
        return self._size

    def keys(self) -> Iterator[K]:
        for entry in self._table:
            if entry is not None and entry is not _TOMBSTONE:
                yield entry[0]

    def items(self) -> Iterator[tuple[K, V]]:
        for entry in self._table:
            if entry is not None and entry is not _TOMBSTONE:
                yield entry


def _demo() -> None:
    data = [3, 1, 4, 1, 5, 9, 2, 6]
    target = 5
    print(f"Data: {data}")
    print(f"Linear search for {target}: index {linear_search(data, target)}")

    sorted_data = sorted(data)
    print(f"Sorted data: {sorted_data}")
    print(f"Binary search iterative for {target}: index {binary_search_iterative(sorted_data, target)}")
    print(f"Binary search recursive for {target}: index {binary_search_recursive(sorted_data, target)}")
    print()

    print("--- Hash table with separate chaining ---")
    chain = HashTableChaining[str, int]()
    for key in ["apple", "banana", "cherry", "date"]:
        chain[key] = len(key)
    print(f"apple -> {chain['apple']}")
    print(f"contains banana? {('banana' in chain)}")
    del chain["banana"]
    print(f"after deleting banana, contains banana? {('banana' in chain)}")
    print(f"chained table size: {len(chain)}")
    print()

    print("--- Hash table with open addressing ---")
    open_table = HashTableOpenAddressing[str, int]()
    for key in ["red", "green", "blue", "yellow"]:
        open_table[key] = len(key)
    print(f"blue -> {open_table['blue']}")
    print(f"contains red? {('red' in open_table)}")
    del open_table["green"]
    print(f"after deleting green, blue -> {open_table['blue']}")
    print(f"open table size: {len(open_table)}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
