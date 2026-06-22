# Searching & Hashing Cheat Sheet

## Search algorithms

| Algorithm | Input | Time | Space | Notes |
|-----------|-------|------|-------|-------|
| Linear search | unsorted | `O(n)` | `O(1)` | returns first match index or `-1` |
| Binary search (iterative) | sorted | `O(log n)` | `O(1)` | invariant: target ∈ `[low, high)` |
| Binary search (recursive) | sorted | `O(log n)` | `O(log n)` | call-stack depth |

### Binary-search template (iterative)

```python
low, high = 0, len(a)
while low < high:
    mid = (low + high) // 2
    if a[mid] == target:
        return mid
    if a[mid] < target:
        low = mid + 1
    else:
        high = mid
return -1
```

## Hash tables

### Separate chaining

- Each bucket is a list of `(key, value)` pairs.
- Collisions extend the bucket list.
- Load factor `α = n / m` can exceed 1; resize when `α` crosses a threshold such as 0.75.

### Open addressing (linear probing)

- Probe sequence: `(hash(key) + i) % m` for `i = 0, 1, 2, ...`
- Deletion must use a **tombstone** so later probes are not cut short.
- Keep load factor below ~0.7 to maintain `O(1)` average performance.

## Exam quick facts

- A hash function must be **deterministic**, **fast**, and spread keys **uniformly**.
- Worst-case hashing is `O(n)` when every key collides.
- Binary search needs sorted input; linear search does not.
- Open addressing is cache-friendly; chaining is simpler for high load factors.
