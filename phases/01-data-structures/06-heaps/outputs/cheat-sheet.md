# Heaps Cheat Sheet

## Array Layout

For a heap stored in a 0-based array:

```text
parent(i) = (i - 1) // 2
left(i)   = 2 * i + 1
right(i)  = 2 * i + 2
```

## Heap Property

- **Min-heap:** parent ≤ children.
- **Max-heap:** parent ≥ children.

## Core Operations

| Operation | What it does | Time |
|-----------|--------------|------|
| `build-heap` | Bottom-up heapify from last parent to root | O(n) |
| `insert` | Append to end, then heapify-up | O(log n) |
| `peek` | Return root | O(1) |
| `extract` | Swap root with last, pop, then heapify-down | O(log n) |
| `heap-sort` | Extract root n times | O(n log n) |

## Quick Reference

```python
from main import BinaryHeap, PriorityQueue

# Min-heap
h = BinaryHeap[int]().build([5, 2, 8, 1])
print(h.peek())      # 1
print(h.extract())   # 1

# Heap sort
sorted_list = BinaryHeap[int]().heap_sort([9, 4, 7, 1])

# Priority queue
pq = PriorityQueue[str]()
pq.insert(1, "urgent").insert(3, "later")
priority, task = pq.extract()
```

## Exam Traps

- **Stable?** Heap sort is not stable.
- **Build time:** Bottom-up build is O(n), not O(n log n).
- **Not a BST:** The heap property is partial order; inorder traversal is not sorted.
- **Complete tree:** Heaps are always complete, so they pack perfectly into an array with no gaps.
