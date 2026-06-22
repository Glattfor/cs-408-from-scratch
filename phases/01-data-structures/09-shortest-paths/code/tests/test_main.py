"""Unit tests for the shortest-path algorithms in main.py."""

from __future__ import annotations

import math
import unittest

from main import bellman_ford, dijkstra, floyd_path, floyd_warshall, reconstruct_path

INF = math.inf


class TestDijkstra(unittest.TestCase):
    def test_simple_directed_graph(self):
        graph = {
            0: [(1, 4.0), (2, 1.0)],
            1: [(3, 1.0)],
            2: [(1, 2.0), (3, 5.0)],
            3: [],
        }
        dist, prev = dijkstra(graph, 0)
        self.assertAlmostEqual(dist[0], 0.0)
        self.assertAlmostEqual(dist[1], 3.0)  # 0 -> 2 -> 1
        self.assertAlmostEqual(dist[2], 1.0)
        self.assertAlmostEqual(dist[3], 4.0)  # 0 -> 2 -> 1 -> 3
        self.assertEqual(reconstruct_path(prev, 0, 3), [0, 2, 1, 3])

    def test_unreachable_vertex(self):
        graph = {
            0: [(1, 2.0)],
            1: [],
            2: [],
        }
        dist, prev = dijkstra(graph, 0)
        self.assertAlmostEqual(dist[2], INF)
        self.assertEqual(reconstruct_path(prev, 0, 2), [])

    def test_negative_weight_raises(self):
        graph = {
            0: [(1, -1.0)],
            1: [],
        }
        with self.assertRaises(ValueError):
            dijkstra(graph, 0)

    def test_missing_source_raises(self):
        graph = {0: [(1, 1.0)], 1: []}
        with self.assertRaises(KeyError):
            dijkstra(graph, 99)


class TestBellmanFord(unittest.TestCase):
    def test_negative_edge_without_cycle(self):
        edges = [(0, 1, 4.0), (0, 2, 3.0), (1, 2, -2.0), (2, 3, 1.0)]
        dist, prev = bellman_ford(4, edges, 0)
        self.assertAlmostEqual(dist[0], 0.0)
        self.assertAlmostEqual(dist[1], 4.0)
        self.assertAlmostEqual(dist[2], 2.0)
        self.assertAlmostEqual(dist[3], 3.0)
        self.assertEqual(prev[3], 2)

    def test_negative_cycle_detection(self):
        edges = [(0, 1, 1.0), (1, 2, -3.0), (2, 0, 1.0)]
        with self.assertRaises(ValueError):
            bellman_ford(3, edges, 0)

    def test_source_out_of_range(self):
        with self.assertRaises(IndexError):
            bellman_ford(2, [(0, 1, 1.0)], 5)


class TestFloydWarshall(unittest.TestCase):
    def test_all_pairs_shortest_paths(self):
        matrix = [
            [0.0, 4.0, 1.0, INF],
            [INF, 0.0, INF, 1.0],
            [INF, 2.0, 0.0, 5.0],
            [INF, INF, INF, 0.0],
        ]
        dist, nxt = floyd_warshall(matrix)
        self.assertAlmostEqual(dist[0][3], 4.0)
        self.assertAlmostEqual(dist[2][3], 3.0)
        self.assertEqual(floyd_path(nxt, 0, 3), [0, 2, 1, 3])

    def test_negative_cycle_detection(self):
        matrix = [
            [0.0, 1.0, INF],
            [INF, 0.0, -3.0],
            [1.0, INF, 0.0],
        ]
        with self.assertRaises(ValueError):
            floyd_warshall(matrix)

    def test_no_path(self):
        matrix = [
            [0.0, INF],
            [INF, 0.0],
        ]
        dist, nxt = floyd_warshall(matrix)
        self.assertEqual(dist[0][1], INF)
        self.assertEqual(floyd_path(nxt, 0, 1), [])


if __name__ == "__main__":
    unittest.main()
