"""Tests for binary tree node and traversals."""

import unittest

from main import (
    TreeNode,
    build_tree,
    inorder_iterative,
    inorder_recursive,
    level_order,
    postorder_iterative,
    postorder_recursive,
    preorder_iterative,
    preorder_recursive,
)


class TestBinaryTreeTraversals(unittest.TestCase):
    def test_empty_tree_returns_empty_lists(self) -> None:
        self.assertEqual(inorder_recursive(None), [])
        self.assertEqual(preorder_recursive(None), [])
        self.assertEqual(postorder_recursive(None), [])
        self.assertEqual(inorder_iterative(None), [])
        self.assertEqual(preorder_iterative(None), [])
        self.assertEqual(postorder_iterative(None), [])
        self.assertEqual(level_order(None), [])

    def test_single_node(self) -> None:
        root = TreeNode(42)
        self.assertEqual(inorder_recursive(root), [42])
        self.assertEqual(preorder_recursive(root), [42])
        self.assertEqual(postorder_recursive(root), [42])
        self.assertEqual(level_order(root), [42])

    def test_full_sample_tree(self) -> None:
        # Tree:
        #       1
        #      / \
        #     2   3
        #    / \
        #   4   5
        root = TreeNode(1)
        root.left = TreeNode(2)
        root.right = TreeNode(3)
        root.left.left = TreeNode(4)
        root.left.right = TreeNode(5)

        self.assertEqual(preorder_recursive(root), [1, 2, 4, 5, 3])
        self.assertEqual(inorder_recursive(root), [4, 2, 5, 1, 3])
        self.assertEqual(postorder_recursive(root), [4, 5, 2, 3, 1])
        self.assertEqual(level_order(root), [1, 2, 3, 4, 5])

    def test_iterative_matches_recursive(self) -> None:
        root = build_tree([1, 2, 3, 4, 5, None, 6])
        self.assertEqual(preorder_iterative(root), preorder_recursive(root))
        self.assertEqual(inorder_iterative(root), inorder_recursive(root))
        self.assertEqual(postorder_iterative(root), postorder_recursive(root))

    def test_build_tree_from_level_order(self) -> None:
        root = build_tree([1, 2, 3, 4, 5, None, 6])
        self.assertEqual(level_order(root), [1, 2, 3, 4, 5, 6])
        self.assertEqual(inorder_recursive(root), [4, 2, 5, 1, 3, 6])

    def test_build_tree_with_all_none_children(self) -> None:
        root = build_tree([1, None, None])
        self.assertEqual(level_order(root), [1])
        self.assertIsNone(root.left)
        self.assertIsNone(root.right)

    def test_left_skewed_tree(self) -> None:
        root = build_tree([1, 2, None, 3, None])
        self.assertEqual(inorder_recursive(root), [3, 2, 1])
        self.assertEqual(preorder_recursive(root), [1, 2, 3])
        self.assertEqual(postorder_recursive(root), [3, 2, 1])
        self.assertEqual(level_order(root), [1, 2, 3])

    def test_build_tree_rejects_empty_input(self) -> None:
        self.assertIsNone(build_tree([]))


if __name__ == "__main__":
    unittest.main()
