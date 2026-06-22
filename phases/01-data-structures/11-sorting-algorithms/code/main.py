"""
Sorting Algorithms — insertion, merge, quick, and heap sort.

Lesson docs: phases/01-data-structures/11-sorting-algorithms/docs/en.md
"""

from __future__ import annotations

from typing import Callable


def _key(value, key: Callable | None) -> object:
    """Apply an optional key function; identity when none is given."""
    return key(value) if key is not None else value


def insertion_sort(items: list, key: Callable | None = None) -> list:
    """Return a new list containing the elements of `items` in ascending order.

    Time: O(n²) worst/average, O(n) best. Space: O(1) auxiliary. Stable.
    """
    result = list(items)
    for i in range(1, len(result)):
        current = result[i]
        current_key = _key(current, key)
        j = i - 1
        while j >= 0 and _key(result[j], key) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def merge_sort(items: list, key: Callable | None = None) -> list:
    """Return a new list containing the elements of `items` in ascending order.

    Time: O(n log n). Space: O(n). Stable.
    """
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left: list, right: list, key: Callable | None) -> list:
    """Merge two sorted lists into one sorted list."""
    merged: list = []
    i = j = 0
    while i < len(left) and j < len(right):
        if _key(left[i], key) <= _key(right[j], key):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(items: list, key: Callable | None = None) -> list:
    """Return a new list containing the elements of `items` in ascending order.

    Time: O(n log n) average, O(n²) worst. Space: O(log n) stack. Unstable.
    """
    result = list(items)
    _quick_sort(result, 0, len(result) - 1, key)
    return result


def _quick_sort(a: list, lo: int, hi: int, key: Callable | None) -> None:
    if lo < hi:
        pivot_index = _partition(a, lo, hi, key)
        _quick_sort(a, lo, pivot_index - 1, key)
        _quick_sort(a, pivot_index + 1, hi, key)


def _partition(a: list, lo: int, hi: int, key: Callable | None) -> int:
    """Lomuto partition using the last element as pivot."""
    pivot_key = _key(a[hi], key)
    i = lo
    for j in range(lo, hi):
        if _key(a[j], key) <= pivot_key:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]
    return i


def heap_sort(items: list, key: Callable | None = None) -> list:
    """Return a new list containing the elements of `items` in ascending order.

    Time: O(n log n). Space: O(1) auxiliary. Unstable.
    """
    result = list(items)
    n = len(result)

    # Build a max-heap from the bottom up.
    for i in range(n // 2 - 1, -1, -1):
        _sift_down(result, i, n, key)

    # Repeatedly extract the maximum and restore the heap.
    for end in range(n - 1, 0, -1):
        result[0], result[end] = result[end], result[0]
        _sift_down(result, 0, end, key)

    return result


def _sift_down(a: list, root: int, end: int, key: Callable | None) -> None:
    """Restore the max-heap property for the subtree rooted at `root`."""
    largest = root
    largest_key = _key(a[largest], key)
    left = 2 * root + 1
    right = 2 * root + 2

    if left < end:
        left_key = _key(a[left], key)
        if left_key > largest_key:
            largest = left
            largest_key = left_key
    if right < end:
        right_key = _key(a[right], key)
        if right_key > largest_key:
            largest = right

    if largest != root:
        a[root], a[largest] = a[largest], a[root]
        _sift_down(a, largest, end, key)


def _describe_stability(pairs: list[tuple]) -> str:
    """Return a short string showing the tag order of equal keys."""
    return f"tag order of equal keys: {[tag for _, tag in pairs]}"


def main() -> None:
    sample = [64, 34, 25, 12, 22, 11, 90]
    print("Original:", sample)
    print("Insertion sort:", insertion_sort(sample))
    print("Merge sort:    ", merge_sort(sample))
    print("Quick sort:    ", quick_sort(sample))
    print("Heap sort:     ", heap_sort(sample))
    print()

    pairs = [(3, "a"), (1, "b"), (3, "c"), (2, "d"), (1, "e")]
    print("Stability demo (sorted by first element):")
    print("Original pairs:", pairs)
    print(
        "Insertion sort:",
        insertion_sort(pairs, key=lambda x: x[0]),
        "--",
        _describe_stability(insertion_sort(pairs, key=lambda x: x[0])),
    )
    print(
        "Merge sort:    ",
        merge_sort(pairs, key=lambda x: x[0]),
        "--",
        _describe_stability(merge_sort(pairs, key=lambda x: x[0])),
    )
    print(
        "Quick sort:    ",
        quick_sort(pairs, key=lambda x: x[0]),
        "--",
        _describe_stability(quick_sort(pairs, key=lambda x: x[0])),
    )
    print(
        "Heap sort:     ",
        heap_sort(pairs, key=lambda x: x[0]),
        "--",
        _describe_stability(heap_sort(pairs, key=lambda x: x[0])),
    )


if __name__ == "__main__":
    main()
