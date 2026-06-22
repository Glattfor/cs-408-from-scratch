# Stacks and Queues

> Restrict how you add and remove items and you get simple, predictable structures that power parsers, schedulers, and graph algorithms.

**Type:** Build
**Languages:** Python
**Prerequisites:** Arrays and Linked Lists
**Time:** ~45 minutes

## Learning Objectives
- Implement a stack from scratch using both an array and a linked list.
- Implement a FIFO queue, a bounded circular queue, and a double-ended queue (deque).
- Compare the time and space trade-offs of each representation.
- Identify stack and queue patterns common in CS 408 exam questions.

## The Problem

Suppose you are writing a web browser. Two features need very different access patterns:

- **Undo:** pressing Ctrl+Z should reverse the *most recent* action first.
- **Print queue:** documents should be printed in the order they were submitted.

A general-purpose list can do both, but it also allows arbitrary deletions and insertions that neither feature needs. By restricting the allowed operations, we get simpler code, clearer invariants, and tighter complexity guarantees.

## Concept

A **stack** is *Last-In-First-Out* (LIFO). Only the top element is accessible. A **queue** is *First-In-First-Out* (FIFO): elements enter at the rear and leave from the front. A **deque** (double-ended queue) generalizes both, allowing insertion and deletion at either end.

```mermaid
flowchart LR
    subgraph Stack
        direction LR
        A["push"] --> B[(top)]
        B --> C["pop"]
    end
    subgraph Queue
        direction LR
        D["enqueue"] --> E[(rear)]
        F[(front)] --> G["dequeue"]
    end
```

The representation matters:

- **Array stack:** `append` and `pop` at the end of a Python list are amortized O(1).
- **Linked stack:** insert and delete at the head are strictly O(1), with no resizing pauses.
- **Linked queue:** keep head and tail pointers so enqueue and dequeue are both O(1).
- **Circular queue:** use a fixed array and wrap `front` and `rear` with modulo arithmetic to reuse freed slots.
- **Deque:** a doubly-linked list gives O(1) access and mutation at both ends.

## Build It

Open `code/main.py`. It defines five original implementations:

1. `ArrayStack` — LIFO on a dynamic array.
2. `LinkedStack` — LIFO on a singly-linked list.
3. `Queue` — FIFO on a singly-linked list.
4. `CircularQueue` — bounded FIFO on a circular array.
5. `Deque` — double-ended queue on a doubly-linked list.

Run the file to see a self-terminating demo of every structure.

```bash
cd phases/01-data-structures/02-stacks-and-queues/code
python3 main.py
```

Then run the unit tests:

```bash
python3 -m unittest discover tests -v
```

## Use It

A stack is the right tool whenever you need to backtrack or match nested structure:

- undo/redo managers
- expression evaluation and bracket matching
- depth-first search (DFS)
- function call stacks

A queue fits scheduling and level-by-level processing:

- print spoolers and task schedulers
- breadth-first search (BFS)
- cache eviction order (FIFO pages)

A deque combines both ends:

- sliding-window maximum/minimum problems
- palindrome checking
- double-ended BFS

## Complexity Analysis

| Structure | push/enqueue | pop/dequeue | peek | space |
|---|---|---|---|---|
| Array stack | O(1)* | O(1) | O(1) | O(n) |
| Linked stack | O(1) | O(1) | O(1) | O(n) |
| Linked queue | O(1) | O(1) | O(1) | O(n) |
| Circular queue | O(1) | O(1) | O(1) | O(capacity) |
| Deque | O(1) | O(1) | O(1) | O(n) |

\* Amortized O(1) because the underlying array occasionally resizes.

## Exam Notes

- **Bracket matching** is the classic stack proof-of-understanding: push open brackets, pop and compare on close brackets.
- **BFS vs DFS** is often decided by whether the frontier is a queue or a stack.
- **Circular queue full/empty ambiguity:** in the simplest form, use a `size` counter or leave one slot unused. This implementation uses a `size` counter.
- **Deque operations:** know that `add_front`, `add_rear`, `remove_front`, and `remove_rear` are all O(1), unlike a vector where front deletions are O(n).
- Watch for questions that ask you to trace a sequence of `push`, `pop`, `enqueue`, and `dequeue` operations; the final order is the answer.
