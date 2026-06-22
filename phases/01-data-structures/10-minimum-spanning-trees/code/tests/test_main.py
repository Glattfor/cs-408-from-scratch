"""Tests for minimum-spanning-tree implementations."""

import unittest

from main import UnionFind, kruskal, prim, total_weight


class TestUnionFind(unittest.TestCase):
    def test_singletons_are_separate(self) -> None:
        uf = UnionFind(range(4))
        self.assertEqual(uf.count_sets(), 4)
        for i in range(4):
            self.assertEqual(uf.find(i), i)

    def test_union_merges_sets(self) -> None:
        uf = UnionFind(range(4))
        self.assertTrue(uf.union(0, 1))
        self.assertTrue(uf.connected(0, 1))
        self.assertEqual(uf.count_sets(), 3)

    def test_union_of_same_set_returns_false(self) -> None:
        uf = UnionFind(range(3))
        uf.union(0, 1)
        uf.union(1, 2)
        self.assertFalse(uf.union(2, 0))
        self.assertEqual(uf.count_sets(), 1)

    def test_path_compression_flattens_structure(self) -> None:
        uf = UnionFind(range(5))
        for i in range(1, 5):
            uf.union(0, i)
        root = uf.find(4)
        self.assertEqual(root, uf.find(0))
        # After path compression, 4 should point directly to the root.
        self.assertEqual(uf._parent[4], root)

    def test_find_raises_for_unknown_element(self) -> None:
        uf = UnionFind(range(3))
        with self.assertRaises(KeyError):
            uf.find(99)


class TestKruskal(unittest.TestCase):
    def test_simple_mst(self) -> None:
        edges = [
            (2.0, 0, 1),
            (3.0, 0, 3),
            (6.0, 1, 2),
            (5.0, 1, 3),
            (1.0, 1, 4),
            (4.0, 2, 4),
            (7.0, 3, 4),
        ]
        mst = kruskal(5, edges)
        self.assertEqual(len(mst), 4)
        self.assertEqual(total_weight(mst), 10.0)

    def test_single_vertex(self) -> None:
        mst = kruskal(1, [])
        self.assertEqual(mst, [])
        self.assertEqual(total_weight(mst), 0.0)

    def test_disconnected_graph_returns_forest(self) -> None:
        edges = [(1.0, 0, 1), (2.0, 2, 3)]
        mst = kruskal(4, edges)
        self.assertEqual(len(mst), 2)
        self.assertEqual(total_weight(mst), 3.0)

    def test_duplicate_edges(self) -> None:
        edges = [
            (1.0, 0, 1),
            (2.0, 0, 1),
            (3.0, 1, 2),
        ]
        mst = kruskal(3, edges)
        self.assertEqual(len(mst), 2)
        self.assertEqual(total_weight(mst), 4.0)


class TestPrim(unittest.TestCase):
    def test_simple_mst(self) -> None:
        graph = {
            0: [(1, 2.0), (3, 3.0)],
            1: [(0, 2.0), (2, 6.0), (3, 5.0), (4, 1.0)],
            2: [(1, 6.0), (4, 4.0)],
            3: [(0, 3.0), (1, 5.0), (4, 7.0)],
            4: [(1, 1.0), (2, 4.0), (3, 7.0)],
        }
        mst = prim(graph, start=0)
        self.assertEqual(len(mst), 4)
        self.assertEqual(total_weight(mst), 10.0)

    def test_single_vertex(self) -> None:
        graph = {0: []}
        mst = prim(graph, start=0)
        self.assertEqual(mst, [])

    def test_invalid_start_raises(self) -> None:
        graph = {0: [(1, 1.0)], 1: [(0, 1.0)]}
        with self.assertRaises(KeyError):
            prim(graph, start=99)

    def test_disconnected_component_only_spans_reachable(self) -> None:
        graph = {
            0: [(1, 1.0)],
            1: [(0, 1.0)],
            2: [(3, 2.0)],
            3: [(2, 2.0)],
        }
        mst = prim(graph, start=0)
        self.assertEqual(len(mst), 1)
        self.assertEqual(total_weight(mst), 1.0)

    def test_prim_and_kruskal_agree(self) -> None:
        edges = [
            (2.0, 0, 1),
            (3.0, 0, 3),
            (6.0, 1, 2),
            (5.0, 1, 3),
            (1.0, 1, 4),
            (4.0, 2, 4),
            (7.0, 3, 4),
        ]
        graph = {v: [] for v in range(5)}
        for weight, u, v in edges:
            graph[u].append((v, weight))
            graph[v].append((u, weight))

        kruskal_total = total_weight(kruskal(5, edges))
        prim_total = total_weight(prim(graph, start=0))
        self.assertEqual(kruskal_total, prim_total)


if __name__ == "__main__":
    unittest.main()
