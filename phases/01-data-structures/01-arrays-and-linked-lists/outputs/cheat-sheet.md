# Arrays and Linked Lists Cheat Sheet

## When to choose what

| Workload                              | Best choice          | Why                              |
|---------------------------------------|----------------------|----------------------------------|
| Random access + appends               | Dynamic array        | O(1) access, O(1) amortized append |
| Frequent head insert/delete           | Linked list          | O(1) at head                     |
| Frequent middle insert/delete with iterator | Doubly linked list | O(1) once node is known          |
| Cache-friendly sequential scans       | Dynamic array        | Contiguous memory                |

## Dynamic array

- Start with capacity `c`.
- Append until size == capacity, then allocate `2c` and copy.
- Shrink capacity by half when size <= capacity / 4 (and capacity > initial).
- Amortized append: **O(1)**.

## Singly linked list

```python
class Node:
    def __init__(self, data):
        self.data = data
        self.next = None
```

- Head-only version: prepend O(1), append O(n).
- With tail pointer: prepend O(1), append O(1).
- Delete: need predecessor pointer (or handle head specially).

## Doubly linked list

```python
class Node:
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None
```

- Maintain `head` and `tail`.
- Prepend, append, head pop, tail pop: **O(1)**.
- Arbitrary-node deletion: **O(1)** when node reference is known.

## 408 exam traps

- Amortized != worst case: a single dynamic-array append can be O(n).
- Linked-list insert/delete is O(n) if you must first walk to the index.
- Always redraw pointers before and after an operation; the order of pointer updates matters.
