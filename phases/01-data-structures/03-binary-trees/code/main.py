"""
Binary tree node and traversals — recursive and iterative.

Lesson docs: phases/01-data-structures/03-binary-trees/docs/en.md
"""

from __future__ import annotations

from collections import deque
from typing import Any, Optional


class TreeNode:
    """A node in a binary tree."""

    def __init__(self, value: Any) -> None:
        self.value = value
        self.left: Optional[TreeNode] = None
        self.right: Optional[TreeNode] = None

    def __repr__(self) -> str:
        return f"TreeNode({self.value!r})"


def inorder_recursive(root: Optional[TreeNode]) -> list[Any]:
    """Return values in left-root-right order (recursive)."""
    result: list[Any] = []
    if root is None:
        return result
    result.extend(inorder_recursive(root.left))
    result.append(root.value)
    result.extend(inorder_recursive(root.right))
    return result


def preorder_recursive(root: Optional[TreeNode]) -> list[Any]:
    """Return values in root-left-right order (recursive)."""
    result: list[Any] = []
    if root is None:
        return result
    result.append(root.value)
    result.extend(preorder_recursive(root.left))
    result.extend(preorder_recursive(root.right))
    return result


def postorder_recursive(root: Optional[TreeNode]) -> list[Any]:
    """Return values in left-right-root order (recursive)."""
    result: list[Any] = []
    if root is None:
        return result
    result.extend(postorder_recursive(root.left))
    result.extend(postorder_recursive(root.right))
    result.append(root.value)
    return result


def inorder_iterative(root: Optional[TreeNode]) -> list[Any]:
    """Return values in left-root-right order (iterative)."""
    result: list[Any] = []
    stack: list[TreeNode] = []
    current = root
    while current or stack:
        while current:
            stack.append(current)
            current = current.left
        current = stack.pop()
        result.append(current.value)
        current = current.right
    return result


def preorder_iterative(root: Optional[TreeNode]) -> list[Any]:
    """Return values in root-left-right order (iterative)."""
    if root is None:
        return []
    result: list[Any] = []
    stack: list[TreeNode] = [root]
    while stack:
        node = stack.pop()
        result.append(node.value)
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return result


def postorder_iterative(root: Optional[TreeNode]) -> list[Any]:
    """Return values in left-right-root order (iterative, two-stack)."""
    if root is None:
        return []
    result: list[Any] = []
    stack1: list[TreeNode] = [root]
    stack2: list[Any] = []
    while stack1:
        node = stack1.pop()
        stack2.append(node.value)
        if node.left:
            stack1.append(node.left)
        if node.right:
            stack1.append(node.right)
    return list(reversed(stack2))


def level_order(root: Optional[TreeNode]) -> list[Any]:
    """Return values level by level, left to right (breadth-first)."""
    if root is None:
        return []
    result: list[Any] = []
    queue: deque[TreeNode] = deque([root])
    while queue:
        node = queue.popleft()
        result.append(node.value)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return result


def build_tree(values: list[Any]) -> Optional[TreeNode]:
    """Build a binary tree from a level-order list. None marks a missing child."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue: deque[TreeNode] = deque([root])
    index = 1
    while queue and index < len(values):
        node = queue.popleft()
        if index < len(values) and values[index] is not None:
            node.left = TreeNode(values[index])
            queue.append(node.left)
        index += 1
        if index < len(values) and values[index] is not None:
            node.right = TreeNode(values[index])
            queue.append(node.right)
        index += 1
    return root


def demo() -> None:
    """Run a self-terminating demo of all traversals."""
    values = [1, 2, 3, 4, 5, None, 6]
    root = build_tree(values)
    print("Binary Tree Traversals")
    print(f"Input (level-order): {values}")
    print(f"Level-order:          {level_order(root)}")
    print(f"Preorder (recursive): {preorder_recursive(root)}")
    print(f"Preorder (iterative): {preorder_iterative(root)}")
    print(f"Inorder (recursive):  {inorder_recursive(root)}")
    print(f"Inorder (iterative):  {inorder_iterative(root)}")
    print(f"Postorder (recursive):{postorder_recursive(root)}")
    print(f"Postorder (iterative):{postorder_iterative(root)}")


def main() -> None:
    demo()


if __name__ == "__main__":
    main()
