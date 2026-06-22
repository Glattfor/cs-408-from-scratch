# Balanced Trees

> An unbalanced binary search tree degrades to a linked list; an AVL tree uses rotation to guarantee $O(\log n)$ height after every insert and delete.

**Type:** Build
**Languages:** Python
**Prerequisites:** Binary search trees
**Time:** ~50 minutes

## Learning Objectives
- Compute balance factors and recognize the four imbalance cases in an AVL tree.
- Implement single and double rotations to restore the AVL property bottom-up.
- Insert and delete keys while keeping every subtree height-balanced.
- Compare AVL trees with ordinary BSTs and explain when balancing matters on exams.

## The Problem

A binary search tree (BST) gives $O(\log n)$ search time only when it stays bushy. If keys arrive in sorted order, every insert appends to the right and the tree collapses into a linked list:

```mermaid
flowchart LR
    A[1] --> B[2]
    B --> C[3]
    C --> D[4]
    D --> E[5]
```

Search becomes $O(n)$. We need a structure that repairs itself after each update.

## Concept

An **AVL tree** is a BST with one extra invariant: for every node, the heights of its left and right subtrees differ by at most 1.

```
balance_factor(node) = height(node.right) - height(node.left)
```

Allowed values are `-1`, `0`, and `1`. If a node drifts to `-2` or `+2`, we rotate.

### The four imbalance cases

| Balance factor | Child direction | Case            | Fix                    |
|----------------|-----------------|-----------------|------------------------|
| `+2`           | right-right     | RR (left-heavy) | single left rotation   |
| `+2`           | right-left      | RL              | right then left        |
| `-2`           | left-left       | LL (right-heavy)| single right rotation  |
| `-2`           | left-right      | LR              | left then right        |

The child direction is the one that leads to the deeper subtree. A double rotation is just two single rotations: first rotate the child, then rotate the unbalanced node.

```mermaid
flowchart TD
    Z[imbalance detected] --> BF{balance factor?}
    BF -->|+2| RC{right child bf?}
    BF -->|-2| LC{left child bf?}
    RC -->|>= 0| R1["left_rotate(z)"]
    RC -->|< 0| R2["right_rotate(y)<br/>left_rotate(z)"]
    LC -->|<= 0| L1["right_rotate(z)"]
    LC -->|> 0| L2["left_rotate(y)<br/>right_rotate(z)"]
```

Rotations preserve the BST order and recompute heights from the leaves upward. Because every insertion or deletion may trigger at most one double rotation on the path to the root, the amortized update cost stays $O(\log n)$.

## Build It

Open `code/main.py` and walk through the implementation:

1. `height` and `balance_factor` read stored heights.
2. `_update_height` refreshes a node after its children change.
3. `_rotate_left` and `_rotate_right` lift a child while preserving order.
4. `_rebalance` applies the correct rotation(s) based on the two balance checks.
5. `insert` and `delete` recurse down, then rebalance every ancestor on the way back up.

## Use It

Run the demo to watch a worst-case sequence become a balanced tree:

```bash
cd phases/01-data-structures/05-balanced-trees/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

## Complexity Analysis

| Operation | Worst case | Reason                              |
|-----------|------------|-------------------------------------|
| Search    | $O(\log n)$| height is bounded by $\approx 1.44 \log_2(n+2)$ |
| Insert    | $O(\log n)$| one path down + at most one rebalance path up |
| Delete    | $O(\log n)$| same argument as insert             |
| Space     | $O(n)$     | one node per key, one height int each |

## Exam Notes

- AVL trees are strictly height-balanced, so lookup is always logarithmic.
- A single insertion can cause $O(\log n)$ rotations in the worst case, but only one node on the path needs a double rotation; the rest become balanced automatically.
- Red-black trees relax the balance rule (height $\le 2 \log_2(n+1)$), so they rotate less often and are often preferred when updates dominate.
- For exam traces, always recalculate heights bottom-up and stop as soon as every ancestor satisfies $|\text{balance factor}| \le 1$.
