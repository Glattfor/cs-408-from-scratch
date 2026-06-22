# Binary Search Trees

> A binary search tree turns a sorted view into fast lookup by keeping every left child smaller and every right child larger than its parent.

**Type:** Build
**Languages:** Python
**Prerequisites:** Binary Trees
**Time:** ~45 minutes

## Learning Objectives

- Define the BST invariant and explain why it enables ordered search.
- Implement `insert`, `search`, `delete`, and `inorder` traversal from scratch.
- Handle all three deletion cases: leaf, one child, and two children.
- Analyze the best-case, average-case, and worst-case time complexity of BST operations.
- Connect BST properties to common CS 408 exam question patterns.

## The Problem

You need a container that supports fast lookup, insertion, and deletion while keeping the elements sorted. A plain linked list gives `O(n)` lookup, and a sorted array gives `O(log n)` lookup but `O(n)` insertion. A binary search tree promises `O(h)` operations where `h` is the height, which is `O(log n)` when the tree stays balanced.

## Concept

A **binary search tree** is a binary tree where, for every node `n`:

- every key in the left subtree is strictly smaller than `n.key`
- every key in the right subtree is strictly greater than `n.key`

This ordering means an **inorder traversal** (left, node, right) visits keys in ascending order.

```mermaid
graph TD
    R[8] --> L[3]
    R --> RR[10]
    L --> LL[1]
    L --> LR[6]
    LR --> LRL[4]
    LR --> LRR[7]
```

Searching is just a binary decision at each node. Insertion follows the same path until it finds an empty child slot. Deletion is the interesting case:

1. **Leaf node:** remove it directly.
2. **One child:** replace the node with its child.
3. **Two children:** replace the node with the minimum key from its right subtree (or the maximum from its left subtree), then delete that successor.

## Build It

Open `code/main.py`. The implementation defines a `Node` and a `BST` class with `insert`, `search`, `delete`, and `inorder`. The delete routine is split into helpers so each case is readable on its own.

Run the implementation:

```bash
cd phases/01-data-structures/04-binary-search-trees/code
python3 main.py
```

The demo builds the tree shown in the diagram, prints its inorder traversal, searches for a few keys, deletes keys from each deletion category, and reports the resulting trees.

## Use It

In CS 408, BST questions usually test one of these patterns:

- **Construct a BST** from an insertion sequence. Draw the tree step by step; the first element becomes the root.
- **Count comparisons** for a successful or unsuccessful search. Each comparison is one edge traversal from the root.
- **Delete a node** and state the resulting tree. Remember the successor choice when the node has two children.
- **State the inorder sequence** of a BST. It is always sorted ascending.

The `outputs/cheat-sheet.md` file summarizes these patterns and the complexity table.

## Complexity Analysis

Let `n` be the number of nodes and `h` the height of the tree.

| Operation | Best/Average | Worst (skewed) |
|-----------|--------------|----------------|
| Search    | `O(h) = O(log n)` | `O(n)` |
| Insert    | `O(h) = O(log n)` | `O(n)` |
| Delete    | `O(h) = O(log n)` | `O(n)` |
| Inorder   | `O(n)`            | `O(n)` |

The worst case happens when keys are inserted in sorted order, producing a chain. Balanced trees (AVL, red-black) fix this by guaranteeing `h = O(log n)`.

## Exam Notes

- The BST invariant is about keys, not values. Duplicates are typically placed in the right subtree or rejected; this lesson rejects duplicates.
- Deleting with two children: the inorder successor is the leftmost node in the right subtree.
- Average-case height for random insertions is `O(log n)`; do not confuse this with the guaranteed `O(log n)` of balanced trees.
- Time complexity answers in exam settings often assume an "average" or "balanced" BST unless the problem explicitly gives a sorted insertion sequence.
