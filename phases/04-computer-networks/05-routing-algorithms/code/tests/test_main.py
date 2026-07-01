"""Tests for routing algorithm implementations."""

import unittest

from main import bellman_ford, compare_routing_approaches, dijkstra, reconstruct_path


class TestDijkstra(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = {
            "A": {"B": 1, "C": 4},
            "B": {"C": 2, "D": 5},
            "C": {"D": 1},
            "D": {},
        }

    def test_shortest_paths(self) -> None:
        dist, pred = dijkstra(self.graph, "A")
        self.assertEqual(dist["A"], 0)
        self.assertEqual(dist["B"], 1)
        self.assertEqual(dist["C"], 3)
        self.assertEqual(dist["D"], 4)
        self.assertEqual(reconstruct_path(pred, "D"), ["A", "B", "C", "D"])

    def test_unreachable_node(self) -> None:
        graph = {"A": {"B": 1}, "B": {}, "C": {}}
        dist, _ = dijkstra(graph, "A")
        self.assertEqual(dist["C"], float("inf"))

    def test_negative_weight_rejected(self) -> None:
        graph = {"A": {"B": -1}, "B": {}}
        with self.assertRaises(ValueError):
            dijkstra(graph, "A")

    def test_invalid_source(self) -> None:
        with self.assertRaises(KeyError):
            dijkstra(self.graph, "Z")


class TestBellmanFord(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = {
            "A": {"B": 1, "C": 4},
            "B": {"C": 2, "D": 5},
            "C": {"D": 1},
            "D": {},
        }

    def test_shortest_paths(self) -> None:
        dist, pred = bellman_ford(self.graph, "A")
        self.assertEqual(dist["A"], 0)
        self.assertEqual(dist["B"], 1)
        self.assertEqual(dist["C"], 3)
        self.assertEqual(dist["D"], 4)
        self.assertEqual(reconstruct_path(pred, "D"), ["A", "B", "C", "D"])

    def test_negative_weights(self) -> None:
        graph = {
            "S": {"A": 4, "B": 3},
            "A": {"C": -2},
            "B": {"A": -3, "C": 2},
            "C": {},
        }
        dist, _ = bellman_ford(graph, "S")
        self.assertEqual(dist["C"], -2)  # S -> B (3) -> A (-3=0) -> C (-2=-2)

    def test_negative_cycle_detection(self) -> None:
        graph = {
            "A": {"B": 1},
            "B": {"C": -3},
            "C": {"A": 1},
        }
        with self.assertRaises(ValueError):
            bellman_ford(graph, "A")

    def test_disconnected_node(self) -> None:
        graph = {"A": {"B": 2}, "B": {}, "C": {}}
        dist, _ = bellman_ford(graph, "A")
        self.assertEqual(dist["C"], float("inf"))


class TestReconstructPath(unittest.TestCase):
    def test_path_reconstruction(self) -> None:
        predecessors = {"A": None, "B": "A", "C": "B", "D": "C"}
        self.assertEqual(reconstruct_path(predecessors, "D"), ["A", "B", "C", "D"])

    def test_target_not_in_map(self) -> None:
        with self.assertRaises(KeyError):
            reconstruct_path({"A": None}, "Z")


class TestComparison(unittest.TestCase):
    def test_agreement_on_positive_graph(self) -> None:
        graph = {
            "A": {"B": 1, "C": 4},
            "B": {"C": 2, "D": 5},
            "C": {"D": 1},
            "D": {},
        }
        result = compare_routing_approaches(graph, "A")
        self.assertEqual(
            result["link_state"]["distances"],
            result["distance_vector"]["distances"],
        )


if __name__ == "__main__":
    unittest.main()
