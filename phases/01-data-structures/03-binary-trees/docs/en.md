# Binary Trees

> Every recursive tree problem is just a traversal in disguise.

**Type:** Build
**Languages:** Python
**Prerequisites:** 02-stacks-and-queues
**Time:** ~45 minutes

## Learning Objectives
- Implement a binary tree node and assemble trees by hand.
- Perform inorder, preorder, postorder, and level-order traversals both recursively and iteratively.
- Explain why recursion mirrors the tree structure while iteration uses an explicit stack or queue.
- Analyze the time and space complexity of each traversal.
- Connect traversal output to common CS 408 exam question patterns.

## The Problem

Tree questions on CS 408 rarely ask you to invent a new algorithm. They ask you to:

- Reconstruct a tree from its traversal sequences.
- Print the boundary, mirror image, or ancestor paths.
- Recognize that a problem is really asking for a traversal with extra bookkeeping.

If you can walk a tree in four standard orders, both recursively and iteratively, you have a universal skeleton for solving most tree problems.

## Concept

A **binary tree** is a finite set of nodes where each node has at most two children, called `left` and `right`. The topmost node is the **root**. A node with no children is a **leaf**.

```mermaid
graph TD
    A[1] --> B[2]
    A --> C[3]
    B --> D[4]
    B --> E[5]
    C --> F[6]
```

For the tree above:

- **Preorder** (root → left → right): `1 2 4 5 3 6`
- **Inorder** (left → root → right): `4 2 5 1 6 3`
- **Postorder** (left → right → root): `4 5 2 6 3 1`
- **Level-order** (breadth-first): `1 2 3 4 5 6`

Recursion is natural because a binary tree is itself a recursive structure: each child is the root of a smaller binary tree. Iteration replaces the implicit call stack with an explicit stack, which is worth practicing because interview and exam constraints sometimes favor the non-recursive form.

## Build It

Open `code/main.py`. The file defines a `TreeNode` class and every traversal in both recursive and iterative form. The iterative versions use only a list as a stack or a `collections.deque` as a queue, so the implementation stays within the standard library.

Run the demo:

```bash
cd phases/01-data-structures/03-binary-trees/code
python3 main.py
```

You should see all four traversal orders printed for the same sample tree.

## Use It

Textbook problems that look different often reduce to traversals:

- **Maximum depth** — any traversal that tracks the current level.
- **Path sum** — preorder with an accumulator carried down each path.
- **Vertical order** — level-order with column indices.
- **Serialize/deserialize** — preorder or level-order with sentinels for missing children.

When a problem gives you two traversal sequences (for example, preorder + inorder), you can rebuild the unique binary tree: the first element of preorder is the root, and its position in inorder splits the left and right subtrees.

## Complexity Analysis

Let *n* be the number of nodes and *h* be the height of the tree.

| Traversal | Time | Recursion Stack / Auxiliary Space |
|-----------|------|-----------------------------------|
| Preorder (recursive) | O(n) | O(h) |
| Inorder (recursive) | O(n) | O(h) |
| Postorder (recursive) | O(n) | O(h) |
| Preorder (iterative) | O(n) | O(h) |
| Inorder (iterative) | O(n) | O(h) |
| Postorder (iterative) | O(n) | O(h) |
| Level-order | O(n) | O(w), where *w* is the maximum width |

In the worst case (a completely skewed tree), *h* = *n*. For a balanced tree, *h* = O(log n). Level-order uses a queue that holds at most one whole level, so its space is bounded by the maximum width.

## Exam Notes

- CS 408 tree problems often test traversal *output* rather than traversal *code*. Trace the four orders by hand on small trees until the pattern is automatic.
- Know the exact order of the three recursive traversals:
  - Preorder: root, left, right.
  - Inorder: left, root, right.
  - Postorder: left, right, root.
- Given inorder + preorder, or inorder + postorder, you can reconstruct the tree uniquely. Preorder + postorder alone is **not** unique unless the tree is full.
- Iterative postorder is the trickiest non-recursive traversal. The classic two-stack version records root, right, left on one stack and then reverses it to left, right, root.
