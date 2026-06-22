# Stacks and Queues Cheat Sheet

## Core Idea

Restrict operations to get predictable behavior.

- **Stack:** LIFO — last item in is first out.
- **Queue:** FIFO — first item in is first out.
- **Deque:** O(1) at both ends.

## Complexity

| Structure | Insert | Delete | Peek | Space |
|---|---|---|---|---|
| Stack (array) | O(1)* | O(1) | O(1) | O(n) |
| Stack (linked) | O(1) | O(1) | O(1) | O(n) |
| Queue (linked) | O(1) | O(1) | O(1) | O(n) |
| Circular queue | O(1) | O(1) | O(1) | O(capacity) |
| Deque | O(1) | O(1) | O(1) | O(n) |

\* Array push is amortized O(1) because of resizing.

## When to Use What

- **Stack:** undo/redo, DFS, bracket matching, expression evaluation.
- **Queue:** BFS, print/job scheduling, FIFO caches.
- **Deque:** sliding windows, palindromes, double-ended BFS.

## Key Implementation Details

- **Linked stack:** insert and delete at the head.
- **Linked queue:** keep both `front` and `rear` pointers.
- **Circular queue:** wrap indices with `% capacity`; track `size` or leave one slot empty to distinguish full from empty.
- **Deque:** doubly-linked list with `prev` and `next` pointers.

## Common Exam Traps

- Tracing mixed `push`/`pop`/`enqueue`/`dequeue` sequences.
- Confusing full vs empty in circular queues.
- Assuming array-based queues are O(1) if the front shifts every element forward.
- Forgetting that a deque front deletion is O(1), unlike a plain array.
