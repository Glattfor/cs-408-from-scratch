# Heaps

> Turn an unordered array into a self-organizing priority machine using nothing but a binary tree packed into a list.

**Type:** Build
**Languages:** Python
**Prerequisites:** Binary trees, arrays and linked lists, stacks and queues
**Time:** ~60 minutes

## Learning Objectives
- Implement a binary min-heap and max-heap from scratch using an array representation.
- Build a heap from an arbitrary array in O(n) time using bottom-up heapify.
- Sort an array in-place with heap sort in O(n log n) time.
- Use a heap as the engine for a priority queue with insert, peek, and extract operations.
- Compare heap-based operations to linear alternatives in the CS 408 exam context.

## The Problem

You need a container that always gives you the most urgent item first: the smallest key in a scheduler, the largest value in a load balancer, or the next event in a discrete simulation. A sorted list works, but inserting or deleting the front element costs O(n) because every other item has to slide over.

A heap stores the data in a partially ordered binary tree where the root is always the minimum (min-heap) or maximum (max-heap). The tree is packed into an array, so there are no explicit child pointers. Insertion and extraction take O(log n), and a heap can be built from an unsorted array in O(n) time.

## Concept

A binary heap is a complete binary tree satisfying the **heap property**:

- **Max-heap:** every parent is greater than or equal to its children.
- **Min-heap:** every parent is less than or equal to its children.

Because the tree is complete, we store it level by level in an array:

```text
index:  0  1  2  3  4  5  6
value: 10 15 20 17 25  -- parent(i) = (i - 1) // 2
        |  |  |        -- left(i)  = 2*i + 1
        |  |           -- right(i) = 2*i + 2
        |  └── children of 10
        └───── children of 15
```

The heap property is local: a parent only needs to dominate its immediate children. This relaxed ordering is exactly why heap operations are fast.

```mermaid
flowchart TD
    A[Heap operations] --> B[heapify-down: restore root after extraction]
    A --> C[heapify-up: restore leaf after insertion]
    A --> D[build-heap: heapify-down from last parent to root]
    A --> E[heap-sort: extract root n times]
    A --> F[priority queue: insert + extract-min]
```

## Build It

The implementation in `code/main.py` defines a single `BinaryHeap` class. Pass `max_heap=True` for a max-heap; the default is a min-heap. The class exposes:

- `build(items)`: build a heap from a list in O(n).
- `insert(key)`: insert a key in O(log n).
- `peek()`: return the root without removing it.
- `extract()`: remove and return the root in O(log n).
- `heap_sort(items)`: return the items sorted ascending (or descending for max-heap).

The priority queue `PriorityQueue` class wraps `BinaryHeap` with task tuples `(priority, value)` so equal priorities do not crash on comparison.

## Use It

Run the demo to see a min-heap built from an unsorted array, then sorted with heap sort, and a priority queue processing jobs by priority:

```bash
cd phases/01-data-structures/06-heaps/code
python3 main.py
```

In Python production code the standard library module `heapq` provides the same primitives for min-heaps. The goal of this lesson is to understand the array layout and the `heapify` mechanics that make `heapq` possible.

## Complexity Analysis

| Operation | Binary Heap | Sorted List | Unsorted List |
|-----------|------------|-------------|---------------|
| Insert    | O(log n)   | O(n)        | O(1)          |
| Peek min/max | O(1)    | O(1)        | O(n)          |
| Extract min/max | O(log n) | O(1)     | O(n)          |
| Build heap | O(n)      | O(n log n)  | O(1)          |
| Heap sort  | O(n log n) | O(n log n) | O(n log n)   |

Heap sort is in-place and guaranteed O(n log n), but it is not stable: equal keys may change relative order.

## Exam Notes

- CS 408 often asks for the array representation after one insertion, one deletion, or one `build-heap` pass. Trace the parent/child indices, not a pointer diagram.
- A heap with n elements has at most ⌈n / 2^(h+1)⌉ nodes of height h. Summing the heapify-down costs gives the O(n) build bound.
- Heap sort has the same asymptotic bound as merge sort and quick sort, but it is not stable.
- For a priority queue, extract-min and insert are both O(log n), making a binary heap the canonical choice when you need many interleaved insertions and extractions.
