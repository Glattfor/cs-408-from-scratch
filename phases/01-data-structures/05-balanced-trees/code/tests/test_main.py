"""Tests for the AVL tree implementation."""

import unittest

from main import AVLTree


class TestAVLTree(unittest.TestCase):
    def test_insert_and_search_basic(self) -> None:
        tree = AVLTree()
        for key in [30, 10, 50]:
            tree.insert(key)
        self.assertTrue(tree.contains(10))
        self.assertTrue(tree.contains(30))
        self.assertTrue(tree.contains(50))
        self.assertFalse(tree.contains(99))

    def test_inorder_sorted_after_insertions(self) -> None:
        tree = AVLTree()
        keys = [20, 10, 30, 25, 5, 15]
        for key in keys:
            tree.insert(key)
        self.assertEqual(list(tree.inorder()), sorted(keys))

    def test_avl_invariant_after_degenerate_insert(self) -> None:
        """A sorted sequence must not collapse into a linked list."""
        tree = AVLTree()
        for key in range(1, 16):
            tree.insert(key)
        self.assertTrue(tree.is_avl_satisfied())
        self.assertLess(tree.height(), 5)  # log2(15) is < 4
        self.assertEqual(len(tree), 15)

    def test_left_heavy_rebalance(self) -> None:
        """Right rotation triggered by left-left imbalance."""
        tree = AVLTree()
        for key in [30, 20, 10]:
            tree.insert(key)
        self.assertTrue(tree.is_avl_satisfied())
        self.assertEqual(tree.root.key, 20)

    def test_right_left_double_rotation(self) -> None:
        """Right-left case requires a double rotation."""
        tree = AVLTree()
        for key in [30, 10, 20]:
            tree.insert(key)
        self.assertTrue(tree.is_avl_satisfied())
        self.assertEqual(tree.root.key, 20)
        self.assertEqual(list(tree.inorder()), [10, 20, 30])

    def test_delete_leaf_and_root_rebalance(self) -> None:
        tree = AVLTree()
        for key in [10, 5, 20, 30]:
            tree.insert(key)
        self.assertTrue(tree.delete(30))
        self.assertFalse(tree.contains(30))
        self.assertTrue(tree.is_avl_satisfied())
        self.assertEqual(len(tree), 3)

    def test_delete_nonexistent_key(self) -> None:
        tree = AVLTree()
        tree.insert(10)
        self.assertFalse(tree.delete(99))
        self.assertTrue(tree.contains(10))
        self.assertEqual(len(tree), 1)

    def test_delete_node_with_two_children(self) -> None:
        tree = AVLTree()
        for key in [20, 10, 30, 25, 35]:
            tree.insert(key)
        self.assertTrue(tree.delete(20))
        self.assertFalse(tree.contains(20))
        self.assertTrue(tree.is_avl_satisfied())
        self.assertEqual(list(tree.inorder()), [10, 25, 30, 35])

    def test_empty_tree(self) -> None:
        tree = AVLTree()
        self.assertTrue(tree.is_empty())
        self.assertEqual(tree.height(), 0)
        self.assertEqual(list(tree.inorder()), [])
        self.assertFalse(tree.delete(1))

    def test_insert_duplicate_updates_value(self) -> None:
        tree = AVLTree()
        tree.insert(10, 100)
        tree.insert(10, 200)
        node = tree.search(10)
        self.assertIsNotNone(node)
        self.assertEqual(node.value, 200)
        self.assertEqual(len(tree), 1)


if __name__ == "__main__":
    unittest.main()
