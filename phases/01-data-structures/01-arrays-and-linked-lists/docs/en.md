# Arrays and Linked Lists

> The two foundational ways to store a sequence: one keeps elements shoulder-to-shoulder in memory, the other stitches them together with pointers.

**Type:** Build
**Languages:** Python
**Prerequisites:** None
**Time:** ~60 minutes

## Learning Objectives

- Contrast contiguous and linked memory layouts for sequential data.
- Implement a dynamic array that grows and shrinks manually while preserving amortized O(1) appends.
- Implement singly and doubly linked lists with correct pointer updates.
- Analyze the time complexity of insertion, deletion, and access for each layout.
- Recognize which structure a 408 exam problem is hinting at from its operation mix.

## The Problem

Imagine you are building the list that backs a text editor's undo history.  Three operations dominate:

1. Append the latest action to the end.
2. Insert an action at an arbitrary position.
3. Remove an action given its position.

A fixed-size array makes appends fast but fails when the buffer fills.  A naive "create a bigger array and copy everything" strategy on every append is O(n) per insertion.  Meanwhile, inserting in the middle of a contiguous array forces you to slide half the elements.  A linked layout avoids sliding but makes random access expensive.  The right structure depends on the workload.

## Concept

### Contiguous arrays

Elements live next to each other in memory.  This gives O(1) random access because the address of element `i` is `base + i * element_size`.  The trade-off is that insertions and deletions in the middle require shifting elements, and the capacity must be managed explicitly.

A **dynamic array** starts with a small fixed buffer.  When it fills, it allocates a buffer twice as large and copies the old elements over.  Although an individual append may trigger an O(n) copy, the *amortized* cost over many appends is O(1).

### Linked lists

Each element is wrapped in a **node** that stores at least one pointer to the next node.  A **singly linked list** has one `next` pointer; a **doubly linked list** adds a `prev` pointer and usually maintains both `head` and `tail` pointers.

Linked lists excel at insertion and deletion *once you have a pointer to the relevant node*, because only nearby pointers change.  They do not require shifting or resizing.  Random access, however, requires walking from the head, so it is O(n).

```mermaid
flowchart LR
    subgraph "Dynamic array"
        A0[0] --- A1[1] --- A2[2] --- A3[3] --- A4[_] --- A5[_]
    end
    subgraph "Singly linked list"
        N0["1 | next"] --> N1["3 | next"] --> N2["5 | null"]
    end
    subgraph "Doubly linked list"
        D0["prev | 1 | next"] <--> D1["prev | 3 | next"] <--> D2["prev | 5 | next=null"]
    end
```

## Build It

Open `code/main.py`.  It contains three from-scratch implementations:

- `DynamicArray`: manually tracks `size`, `capacity`, and a raw buffer.  Implements `append`, `insert`, `pop`, `get`, and `set`.
- `SinglyLinkedList`: head-only list with `prepend`, `append`, `insert`, `pop`, and `find`.
- `DoublyLinkedList`: head-and-tail list with `prepend`, `append`, `insert`, and `pop`.

Key implementation details to study:

- **Growth policy:** `DynamicArray` doubles capacity on overflow and halves it when usage drops below one quarter.
- **Pointer surgery:** every linked-list insertion and deletion redraws exactly the pointers that change; drawing the boxes before and after is the fastest way to debug them.
- **Edge cases:** empty list, single-node list, head insertion, tail insertion, and out-of-range indices are all handled explicitly.

## Use It

Run the demo:

```bash
cd phases/01-data-structures/01-arrays-and-linked-lists/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try extending the demo with a workload that favors each structure:

- Mostly appends and random lookups → dynamic array.
- Many head insertions and deletions → linked list.
- Frequent middle insertions with an iterator → doubly linked list.

## Complexity Analysis

| Operation         | Dynamic array | Singly linked list | Doubly linked list |
|-------------------|---------------|--------------------|--------------------|
| Access by index   | O(1)          | O(n)               | O(n)               |
| Search by value   | O(n)          | O(n)               | O(n)               |
| Append at end     | O(1) amortized| O(1) with tail     | O(1)               |
| Prepend at head   | O(n)          | O(1)               | O(1)               |
| Insert at index i | O(n)          | O(n)               | O(n)               |
| Delete at index i | O(n)          | O(n)               | O(n)               |
| Extra memory      | O(capacity)   | O(n) pointers      | O(n) pointers      |

The O(n) cost for linked-list indexed insert/delete is dominated by the walk to the position.  If you already hold the node reference, those operations become O(1).

## Exam Notes

- 408 questions often present a sequence of operations and ask which data structure gives the best worst-case or amortized behavior.  Identify the dominant operation first.
- Dynamic-array amortized analysis: doubling the capacity means the total copy cost over n appends is at most `1 + 2 + 4 + ... + n < 2n`, so the average append cost is O(1).
- Linked-list questions frequently test pointer-update order.  When deleting a node, always save the answer (the data or the pointer you will return) before rewiring pointers.
- For a singly linked list, deletion without a predecessor pointer requires special handling of the head or a dummy-node trick.
- Doubly linked lists use more memory per node but make tail operations and arbitrary-node deletion straightforward.
