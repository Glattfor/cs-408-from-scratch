"""Tests for graph representation implementations."""

import unittest

from main import (
    AdjacencyListGraph,
    AdjacencyMatrixGraph,
    EdgeListGraph,
    adjacency_list_to_edge_list,
    adjacency_list_to_matrix,
    edge_list_to_adjacency_list,
    edge_list_to_matrix,
    matrix_to_adjacency_list,
    matrix_to_edge_list,
)


class TestAdjacencyMatrixGraph(unittest.TestCase):
    def test_directed_weighted_edges(self) -> None:
        g = AdjacencyMatrixGraph(weighted=True, directed=True)
        for _ in range(3):
            g.add_vertex()
        g.add_edge(0, 1, weight=5)
        g.add_edge(1, 2, weight=7)

        self.assertTrue(g.has_edge(0, 1))
        self.assertFalse(g.has_edge(1, 0))
        self.assertEqual(g.edge_weight(0, 1), 5)
        self.assertEqual(g.edge_weight(1, 2), 7)
        self.assertEqual(g.neighbors(0), [(1, 5)])

    def test_undirected_unweighted_edges(self) -> None:
        g = AdjacencyMatrixGraph(weighted=False, directed=False)
        for _ in range(3):
            g.add_vertex()
        g.add_edge(0, 1)

        self.assertTrue(g.has_edge(0, 1))
        self.assertTrue(g.has_edge(1, 0))
        self.assertEqual(g.edge_weight(0, 1), 1)
        self.assertEqual(g.edge_weight(1, 0), 1)

    def test_out_of_range_raises(self) -> None:
        g = AdjacencyMatrixGraph()
        g.add_vertex()
        with self.assertRaises(IndexError):
            g.add_edge(0, 1)
        with self.assertRaises(IndexError):
            g.neighbors(2)


class TestAdjacencyListGraph(unittest.TestCase):
    def test_neighbors_and_weight(self) -> None:
        g = AdjacencyListGraph(weighted=True, directed=True)
        for _ in range(3):
            g.add_vertex()
        g.add_edge(0, 1, weight=3)
        g.add_edge(0, 2, weight=4)

        self.assertCountEqual(g.neighbors(0), [(1, 3), (2, 4)])
        self.assertEqual(g.edge_weight(0, 2), 4)
        self.assertIsNone(g.edge_weight(1, 0))

    def test_undirected_counts_both_directions(self) -> None:
        g = AdjacencyListGraph(weighted=False, directed=False)
        for _ in range(2):
            g.add_vertex()
        g.add_edge(0, 1)

        self.assertTrue(g.has_edge(0, 1))
        self.assertTrue(g.has_edge(1, 0))


class TestEdgeListGraph(unittest.TestCase):
    def test_edge_storage(self) -> None:
        g = EdgeListGraph(weighted=True, directed=True)
        for _ in range(3):
            g.add_vertex()
        g.add_edge(0, 1, weight=2)
        g.add_edge(0, 2, weight=3)

        self.assertCountEqual(g.to_edge_list(), [(0, 1, 2), (0, 2, 3)])
        self.assertCountEqual(g.neighbors(0), [(1, 2), (2, 3)])

    def test_undirected_adds_reverse_edge(self) -> None:
        g = EdgeListGraph(weighted=False, directed=False)
        for _ in range(2):
            g.add_vertex()
        g.add_edge(0, 1)

        self.assertTrue(g.has_edge(0, 1))
        self.assertTrue(g.has_edge(1, 0))


class TestConversions(unittest.TestCase):
    def test_matrix_roundtrip_through_list(self) -> None:
        original = AdjacencyMatrixGraph(weighted=True, directed=True)
        for _ in range(3):
            original.add_vertex()
        original.add_edge(0, 1, weight=10)
        original.add_edge(1, 2, weight=20)

        via_list = matrix_to_adjacency_list(original)
        back = adjacency_list_to_matrix(via_list)

        self.assertEqual(original.to_matrix(), back.to_matrix())

    def test_edge_list_roundtrip_through_list(self) -> None:
        original = EdgeListGraph(weighted=True, directed=False)
        for _ in range(3):
            original.add_vertex()
        original.add_edge(0, 1, weight=5)
        original.add_edge(1, 2, weight=6)

        via_list = edge_list_to_adjacency_list(original)
        back = adjacency_list_to_edge_list(via_list)

        # Edge directions are duplicated for undirected; order may differ.
        self.assertEqual(set(original.to_edge_list()), set(back.to_edge_list()))

    def test_matrix_to_edge_list_preserves_weights(self) -> None:
        matrix = AdjacencyMatrixGraph(weighted=True, directed=True)
        for _ in range(3):
            matrix.add_vertex()
        matrix.add_edge(0, 1, weight=9)
        matrix.add_edge(0, 2, weight=8)

        edges = matrix_to_edge_list(matrix).to_edge_list()
        self.assertCountEqual(edges, [(0, 1, 9), (0, 2, 8)])

    def test_edge_list_to_matrix_preserves_symmetry(self) -> None:
        edge_graph = EdgeListGraph(weighted=False, directed=False)
        for _ in range(3):
            edge_graph.add_vertex()
        edge_graph.add_edge(0, 1)

        matrix = edge_list_to_matrix(edge_graph).to_matrix()
        self.assertIsNotNone(matrix[0][1])
        self.assertIsNotNone(matrix[1][0])
        self.assertIsNone(matrix[0][2])


if __name__ == "__main__":
    unittest.main()
