"""Tests for graph traversal implementations."""

import unittest

from main import (
    Graph,
    bfs,
    connected_components,
    dfs_iterative,
    dfs_recursive,
    has_cycle_undirected,
)


class TestGraphTraversal(unittest.TestCase):
    def test_dfs_recursive_visits_all_reachable_nodes(self) -> None:
        graph: Graph[int] = {
            0: [1, 2],
            1: [0, 3],
            2: [0],
            3: [1],
        }
        order = dfs_recursive(graph, 0)
        self.assertEqual(set(order), {0, 1, 2, 3})
        self.assertEqual(order[0], 0)

    def test_dfs_iterative_matches_recursive_on_tree(self) -> None:
        graph: Graph[int] = {
            0: [1, 2],
            1: [0, 3, 4],
            2: [0],
            3: [1],
            4: [1],
        }
        recursive_order = dfs_recursive(graph, 0)
        iterative_order = dfs_iterative(graph, 0)
        self.assertEqual(recursive_order, iterative_order)

    def test_bfs_visits_in_level_order(self) -> None:
        graph: Graph[int] = {
            0: [1, 2],
            1: [0, 3, 4],
            2: [0, 5],
            3: [1],
            4: [1],
            5: [2],
        }
        order = bfs(graph, 0)
        self.assertEqual(order[0], 0)
        self.assertEqual(set(order[1:3]), {1, 2})
        self.assertEqual(set(order[3:]), {3, 4, 5})

    def test_connected_components_finds_disconnected_groups(self) -> None:
        graph: Graph[int] = {
            0: [1],
            1: [0],
            2: [3],
            3: [2],
            4: [],
        }
        components = connected_components(graph)
        component_sets = [set(c) for c in components]
        self.assertEqual(len(components), 3)
        self.assertIn({0, 1}, component_sets)
        self.assertIn({2, 3}, component_sets)
        self.assertIn({4}, component_sets)

    def test_connected_components_on_empty_graph(self) -> None:
        graph: Graph[int] = {}
        self.assertEqual(connected_components(graph), [])

    def test_has_cycle_undirected_detects_triangle(self) -> None:
        cyclic: Graph[int] = {
            0: [1, 2],
            1: [0, 2],
            2: [0, 1],
        }
        self.assertTrue(has_cycle_undirected(cyclic))

    def test_has_cycle_undirected_false_on_tree(self) -> None:
        tree: Graph[int] = {
            0: [1, 2],
            1: [0, 3],
            2: [0],
            3: [1],
        }
        self.assertFalse(has_cycle_undirected(tree))

    def test_has_cycle_undirected_false_on_single_node(self) -> None:
        graph: Graph[int] = {0: []}
        self.assertFalse(has_cycle_undirected(graph))

    def test_dfs_recursive_on_single_node(self) -> None:
        graph: Graph[int] = {0: []}
        self.assertEqual(dfs_recursive(graph, 0), [0])

    def test_bfs_on_single_node(self) -> None:
        graph: Graph[int] = {0: []}
        self.assertEqual(bfs(graph, 0), [0])


if __name__ == "__main__":
    unittest.main()
