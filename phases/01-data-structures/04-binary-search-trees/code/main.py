"""
Binary Search Trees — insert, search, delete, and inorder traversal.

Lesson docs: phases/01-data-structures/04-binary-search-trees/docs/en.md
"""

from __future__ import annotations

from typing import Iterable, List, Optional


class Node:
    """A single node in a binary search tree."""

    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Optional[Node] = None
        self.right: Optional[Node] = None

    def __repr__(self) -> str:
        return f"Node({self.key})"


class BST:
    """A binary search tree with the invariant left < parent < right."""

    def __init__(self) -> None:
        self.root: Optional[Node] = None
        self._size: int = 0

    def insert(self, key: int) -> bool:
        """Insert key into the tree. Return False if it already exists."""
        if self.root is None:
            self.root = Node(key)
            self._size += 1
            return True

        current = self.root
        while True:
            if key == current.key:
                return False
            if key < current.key:
                if current.left is None:
                    current.left = Node(key)
                    self._size += 1
                    return True
                current = current.left
            else:
                if current.right is None:
                    current.right = Node(key)
                    self._size += 1
                    return True
                current = current.right

    def search(self, key: int) -> bool:
        """Return True if key is present in the tree."""
        current = self.root
        while current is not None:
            if key == current.key:
                return True
            if key < current.key:
                current = current.left
            else:
                current = current.right
        return False

    def delete(self, key: int) -> bool:
        """Delete key from the tree. Return True if it existed."""
        self.root, removed = self._delete_node(self.root, key)
        if removed:
            self._size -= 1
        return removed

    def _delete_node(self, node: Optional[Node], key: int) -> tuple[Optional[Node], bool]:
        """Return the new subtree root and whether a deletion occurred."""
        if node is None:
            return None, False

        if key < node.key:
            node.left, removed = self._delete_node(node.left, key)
            return node, removed
        if key > node.key:
            node.right, removed = self._delete_node(node.right, key)
            return node, removed

        # key == node.key: this is the node to delete.
        if node.left is None:
            return node.right, True
        if node.right is None:
            return node.left, True

        # Two children: replace with the inorder successor (min of right subtree).
        successor = self._find_min(node.right)
        node.key = successor.key
        node.right, _ = self._delete_node(node.right, successor.key)
        return node, True

    @staticmethod
    def _find_min(node: Node) -> Node:
        while node.left is not None:
            node = node.left
        return node

    def inorder(self) -> List[int]:
        """Return keys in ascending order."""
        result: List[int] = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node: Optional[Node], result: List[int]) -> None:
        if node is None:
            return
        self._inorder(node.left, result)
        result.append(node.key)
        self._inorder(node.right, result)

    def size(self) -> int:
        """Return the number of nodes in the tree."""
        return self._size

    @classmethod
    def from_keys(cls, keys: Iterable[int]) -> BST:
        """Build a BST from an iterable of keys."""
        tree = cls()
        for key in keys:
            tree.insert(key)
        return tree


def demo() -> None:
    """Self-terminating demo of BST operations."""
    keys = [8, 3, 10, 1, 6, 4, 7]
    tree = BST.from_keys(keys)

    print("Initial keys:", keys)
    print("Inorder (sorted):", tree.inorder())
    print("Size:", tree.size())

    for target in (6, 12):
        print(f"Search {target}: {'found' if tree.search(target) else 'not found'}")

    # Delete a leaf (7).
    print("\nDelete leaf 7 -> removed:", tree.delete(7))
    print("Inorder after deleting 7:", tree.inorder())

    # Delete a node with one child (10).
    print("\nDelete one-child node 10 -> removed:", tree.delete(10))
    print("Inorder after deleting 10:", tree.inorder())

    # Delete a node with two children (3).
    print("\nDelete two-child node 3 -> removed:", tree.delete(3))
    print("Inorder after deleting 3:", tree.inorder())

    print("\nFinal size:", tree.size())


def main() -> None:
    demo()


if __name__ == "__main__":
    main()
