# Binary Tree Traversals — Cheat Sheet

## Node definition

```python
class TreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None
```

## Recursive patterns

| Traversal | Order | Skeleton |
|-----------|-------|----------|
| Preorder  | root, left, right | `visit(root); dfs(left); dfs(right)` |
| Inorder   | left, root, right | `dfs(left); visit(root); dfs(right)` |
| Postorder | left, right, root | `dfs(left); dfs(right); visit(root)` |

## Iterative signatures

```python
from collections import deque

# Preorder (root-left-right)
stack = [root]
while stack:
    node = stack.pop()
    visit(node)
    if node.right: stack.append(node.right)
    if node.left:  stack.append(node.left)

# Inorder (left-root-right)
stack = []
current = root
while current or stack:
    while current:
        stack.append(current)
        current = current.left
    current = stack.pop()
    visit(current)
    current = current.right

# Postorder (left-right-root) — two-stack trick
s1, s2 = [root], []
while s1:
    node = s1.pop()
    s2.append(node)
    if node.left:  s1.append(node.left)
    if node.right: s1.append(node.right)
while s2:
    visit(s2.pop())

# Level-order (BFS)
queue = deque([root])
while queue:
    node = queue.popleft()
    visit(node)
    if node.left:  queue.append(node.left)
    if node.right: queue.append(node.right)
```

## Complexity

| Traversal | Time | Space |
|-----------|------|-------|
| DFS (recursive) | O(n) | O(h) |
| DFS (iterative) | O(n) | O(h) |
| Level-order | O(n) | O(w) |

- *n* = number of nodes
- *h* = height of tree (worst O(n), balanced O(log n))
- *w* = maximum width of tree

## Exam tricks

- Inorder of a BST yields sorted values.
- Rebuild unique tree from: preorder + inorder, or postorder + inorder.
- Preorder + postorder is **not** unique unless the tree is full.
- Mirror/symmetric tree problems usually compare left and right subtrees in mirrored order.
