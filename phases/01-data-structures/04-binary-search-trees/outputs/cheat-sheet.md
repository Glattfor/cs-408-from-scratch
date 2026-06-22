# Binary Search Trees — Cheat Sheet

## Invariant

For every node `n`:

- `left.key < n.key`
- `right.key > n.key`

Duplicates are typically rejected or placed consistently in one subtree.

## Operations

| Operation | Idea | Average | Worst |
|-----------|------|---------|-------|
| Search | walk left/right from root | `O(log n)` | `O(n)` |
| Insert | search, then attach new leaf | `O(log n)` | `O(n)` |
| Delete | three cases (leaf / one child / two children) | `O(log n)` | `O(n)` |
| Inorder | left, node, right | `O(n)` | `O(n)` |

Worst case = sorted insertion produces a chain.

## Deletion cases

1. **Leaf:** remove it.
2. **One child:** replace node with that child.
3. **Two children:** replace node with inorder successor (minimum of right subtree), then delete the successor.

## Traversal

```python
# Inorder yields sorted ascending keys
def inorder(node):
    if node:
        inorder(node.left)
        print(node.key)
        inorder(node.right)
```

## Exam patterns

- Build the tree from an insertion sequence step by step.
- Inorder traversal of a BST is always sorted.
- Count comparisons for search: one per level on the search path.
- After deleting a two-child node, the successor is the leftmost node of the right subtree.
- Distinguish between "average BST" (`O(log n)`) and balanced BST guarantees (`O(log n)` always).
