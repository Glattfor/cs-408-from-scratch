"""Tests for the binary search tree implementation."""

import unittest

from main import BST


class TestBST(unittest.TestCase):
    def test_insert_and_search_basic(self) -> None:
        tree = BST()
        tree.insert(5)
        tree.insert(3)
        tree.insert(7)
        self.assertTrue(tree.search(5))
        self.assertTrue(tree.search(3))
        self.assertTrue(tree.search(7))
        self.assertFalse(tree.search(1))
        self.assertFalse(tree.search(9))

    def test_inorder_is_sorted(self) -> None:
        tree = BST.from_keys([8, 3, 10, 1, 6, 4, 7])
        self.assertEqual(tree.inorder(), [1, 3, 4, 6, 7, 8, 10])

    def test_duplicate_insert_is_rejected(self) -> None:
        tree = BST()
        self.assertTrue(tree.insert(10))
        self.assertFalse(tree.insert(10))
        self.assertEqual(tree.size(), 1)
        self.assertEqual(tree.inorder(), [10])

    def test_delete_leaf(self) -> None:
        tree = BST.from_keys([8, 3, 10, 1, 6, 4, 7])
        self.assertTrue(tree.delete(7))
        self.assertFalse(tree.search(7))
        self.assertEqual(tree.inorder(), [1, 3, 4, 6, 8, 10])

    def test_delete_one_child(self) -> None:
        tree = BST.from_keys([8, 3, 10, 1, 6, 4, 7])
        self.assertTrue(tree.delete(10))
        self.assertFalse(tree.search(10))
        self.assertEqual(tree.inorder(), [1, 3, 4, 6, 7, 8])

    def test_delete_two_children(self) -> None:
        tree = BST.from_keys([8, 3, 10, 1, 6, 4, 7])
        self.assertTrue(tree.delete(3))
        self.assertFalse(tree.search(3))
        self.assertEqual(tree.inorder(), [1, 4, 6, 7, 8, 10])

    def test_delete_root_until_empty(self) -> None:
        tree = BST.from_keys([5, 3, 7])
        self.assertTrue(tree.delete(5))
        self.assertTrue(tree.delete(3))
        self.assertTrue(tree.delete(7))
        self.assertEqual(tree.size(), 0)
        self.assertEqual(tree.inorder(), [])

    def test_delete_nonexistent(self) -> None:
        tree = BST.from_keys([8, 3, 10])
        self.assertFalse(tree.delete(99))
        self.assertEqual(tree.size(), 3)

    def test_empty_tree(self) -> None:
        tree = BST()
        self.assertEqual(tree.inorder(), [])
        self.assertFalse(tree.search(1))
        self.assertFalse(tree.delete(1))
        self.assertEqual(tree.size(), 0)

    def test_size_tracks_insertions_and_deletions(self) -> None:
        tree = BST.from_keys([5, 3, 7, 3, 9])
        self.assertEqual(tree.size(), 4)
        tree.delete(3)
        self.assertEqual(tree.size(), 3)
        tree.insert(2)
        self.assertEqual(tree.size(), 4)


if __name__ == "__main__":
    unittest.main()
