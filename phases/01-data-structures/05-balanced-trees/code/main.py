"""
Balanced Trees — AVL tree implementation from scratch.

Lesson docs: phases/01-data-structures/05-balanced-trees/docs/en.md
"""

from __future__ import annotations

from typing import Iterator


class AVLNode:
    """One node of an AVL tree."""

    __slots__ = ("key", "value", "left", "right", "height")

    def __init__(self, key: int, value: int | None = None) -> None:
        self.key = key
        self.value = value
        self.left: AVLNode | None = None
        self.right: AVLNode | None = None
        self.height = 1

    def __repr__(self) -> str:
        return f"AVLNode({self.key})"


class AVLTree:
    """Self-balancing binary search tree.

    The balance factor is defined as height(right) - height(left).
    Every node keeps |balance factor| <= 1.
    """

    def __init__(self) -> None:
        self.root: AVLNode | None = None
        self._size = 0

    # ------------------------------------------------------------------
    # Public read-only helpers
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self.root is None

    def height(self) -> int:
        """Return the height of the tree; 0 for an empty tree."""
        return self._node_height(self.root)

    # ------------------------------------------------------------------
    # Core BST operations
    # ------------------------------------------------------------------
    def insert(self, key: int, value: int | None = None) -> None:
        """Insert key/value into the tree, rebalancing on the way up."""
        self.root = self._insert(self.root, key, value)

    def delete(self, key: int) -> bool:
        """Remove key from the tree. Return True iff the key existed."""
        found = [False]
        self.root = self._delete(self.root, key, found)
        return found[0]

    def search(self, key: int) -> AVLNode | None:
        """Return the node with key, or None."""
        node = self.root
        while node is not None:
            if key == node.key:
                return node
            node = node.left if key < node.key else node.right
        return None

    def contains(self, key: int) -> bool:
        return self.search(key) is not None

    def inorder(self) -> Iterator[int]:
        """Yield keys in sorted order."""
        yield from self._inorder(self.root)

    # ------------------------------------------------------------------
    # Internal mechanics
    # ------------------------------------------------------------------
    @staticmethod
    def _node_height(node: AVLNode | None) -> int:
        return node.height if node is not None else 0

    def _balance_factor(self, node: AVLNode | None) -> int:
        if node is None:
            return 0
        return self._node_height(node.right) - self._node_height(node.left)

    @staticmethod
    def _update_height(node: AVLNode) -> None:
        node.height = 1 + max(
            AVLTree._node_height(node.left),
            AVLTree._node_height(node.right),
        )

    def _rotate_right(self, y: AVLNode) -> AVLNode:
        """Rotate right around y; x becomes the new subtree root."""
        x = y.left  # type: AVLNode
        t2 = x.right

        x.right = y
        y.left = t2

        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x: AVLNode) -> AVLNode:
        """Rotate left around x; y becomes the new subtree root."""
        y = x.right  # type: AVLNode
        t2 = y.left

        y.left = x
        x.right = t2

        self._update_height(x)
        self._update_height(y)
        return y

    def _rebalance(self, node: AVLNode) -> AVLNode:
        """Restore AVL invariant at node after a local change."""
        self._update_height(node)
        bf = self._balance_factor(node)

        # Right-heavy
        if bf > 1:
            if self._balance_factor(node.right) < 0:
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        # Left-heavy
        if bf < -1:
            if self._balance_factor(node.left) > 0:
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        return node

    def _insert(self, node: AVLNode | None, key: int, value: int | None) -> AVLNode:
        if node is None:
            self._size += 1
            return AVLNode(key, value)

        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif key > node.key:
            node.right = self._insert(node.right, key, value)
        else:
            node.value = value  # update existing key

        return self._rebalance(node)

    def _delete(self, node: AVLNode | None, key: int, found: list[bool]) -> AVLNode | None:
        if node is None:
            return None

        if key < node.key:
            node.left = self._delete(node.left, key, found)
        elif key > node.key:
            node.right = self._delete(node.right, key, found)
        else:
            found[0] = True
            self._size -= 1
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # Two children: replace with inorder successor.
            successor = self._min_node(node.right)
            node.key = successor.key
            node.value = successor.value
            node.right = self._delete(node.right, successor.key, [True])
            self._size += 1  # compensate: successor delete decrements size

        return self._rebalance(node)

    @staticmethod
    def _min_node(node: AVLNode) -> AVLNode:
        while node.left is not None:
            node = node.left
        return node

    def _inorder(self, node: AVLNode | None) -> Iterator[int]:
        if node is None:
            return
        yield from self._inorder(node.left)
        yield node.key
        yield from self._inorder(node.right)

    # ------------------------------------------------------------------
    # Diagnostics used by tests and demo
    # ------------------------------------------------------------------
    def is_avl_satisfied(self) -> bool:
        """Return True iff every node satisfies the AVL balance invariant."""
        return self._is_avl_satisfied(self.root)

    def _is_avl_satisfied(self, node: AVLNode | None) -> bool:
        if node is None:
            return True
        if abs(self._balance_factor(node)) > 1:
            return False
        return (
            self._is_avl_satisfied(node.left)
            and self._is_avl_satisfied(node.right)
        )

    def bfs_keys(self) -> list[int | None]:
        """Return keys level by level, padding missing children with None."""
        if self.root is None:
            return []
        result: list[int | None] = []
        queue: list[AVLNode | None] = [self.root]
        while queue:
            node = queue.pop(0)
            if node is None:
                result.append(None)
                continue
            result.append(node.key)
            queue.append(node.left)
            queue.append(node.right)
        # Trim trailing Nones for a cleaner display.
        while result and result[-1] is None:
            result.pop()
        return result


def demo() -> None:
    """Self-terminating demo: insert a degenerate sequence and watch it rebalance."""
    tree = AVLTree()

    keys = [10, 20, 30, 40, 50, 25]
    for key in keys:
        tree.insert(key)
        print(f"Inserted {key}: level-order = {tree.bfs_keys()}")

    print(f"\nFinal height: {tree.height()}")
    print(f"Final size:   {len(tree)}")
    print(f"Inorder:      {list(tree.inorder())}")
    print(f"AVL invariant satisfied: {tree.is_avl_satisfied()}")

    # Demonstrate deletion of a node with two children.
    tree.delete(20)
    print(f"\nAfter deleting 20: level-order = {tree.bfs_keys()}")
    print(f"AVL invariant satisfied: {tree.is_avl_satisfied()}")
    print(f"Contains 20: {tree.contains(20)}")


def main() -> None:
    demo()


if __name__ == "__main__":
    main()
