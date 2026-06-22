"""
Minimum Spanning Trees — Prim and Kruskal with union-find.

Lesson docs: phases/01-data-structures/10-minimum-spanning-trees/docs/en.md
"""

from __future__ import annotations

import heapq
from collections.abc import Iterator
from typing import TypeVar

T = TypeVar("T")


class UnionFind:
    """Disjoint-set union (union-find) with path compression and union by rank."""

    def __init__(self, elements: Iterator[T] | None = None) -> None:
        self._parent: dict[T, T] = {}
        self._rank: dict[T, int] = {}
        if elements is not None:
            for element in elements:
                self.make_set(element)

    def make_set(self, element: T) -> None:
        """Create a new singleton set containing element."""
        if element not in self._parent:
            self._parent[element] = element
            self._rank[element] = 0

    def find(self, element: T) -> T:
        """Return the representative of the set containing element."""
        if element not in self._parent:
            raise KeyError(f"element {element!r} is not in the union-find structure")

        # Path compression: point every visited node directly to the root.
        root = element
        while self._parent[root] != root:
            root = self._parent[root]

        while self._parent[element] != root:
            parent = self._parent[element]
            self._parent[element] = root
            element = parent

        return root

    def union(self, a: T, b: T) -> bool:
        """Merge the sets containing a and b. Return True iff a merge happened."""
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a == root_b:
            return False

        # Union by rank: attach the shorter tree under the taller tree.
        if self._rank[root_a] < self._rank[root_b]:
            root_a, root_b = root_b, root_a
        self._parent[root_b] = root_a
        if self._rank[root_a] == self._rank[root_b]:
            self._rank[root_a] += 1
        return True

    def connected(self, a: T, b: T) -> bool:
        """Return True iff a and b are in the same set."""
        return self.find(a) == self.find(b)

    def count_sets(self) -> int:
        """Return the number of disjoint sets."""
        return len({self.find(element) for element in self._parent})


def kruskal(num_vertices: int, edges: list[tuple[float, int, int]]) -> list[tuple[int, int, float]]:
    """
    Return a minimum spanning tree using Kruskal's algorithm.

    Args:
        num_vertices: Number of vertices labeled 0 .. num_vertices - 1.
        edges: List of (weight, u, v) tuples.

    Returns:
        List of selected edges as (u, v, weight). For a disconnected graph,
        this is a minimum spanning forest containing one tree per component.
    """
    uf = UnionFind(range(num_vertices))
    sorted_edges = sorted(edges, key=lambda edge: edge[0])
    mst: list[tuple[int, int, float]] = []

    for weight, u, v in sorted_edges:
        if uf.union(u, v):
            mst.append((u, v, weight))

    return mst


def prim(graph: dict[int, list[tuple[int, float]]], start: int = 0) -> list[tuple[int, int, float]]:
    """
    Return a minimum spanning tree using Prim's algorithm.

    Args:
        graph: Adjacency list mapping vertex -> list of (neighbor, weight).
        start: Vertex to begin growing the MST.

    Returns:
        List of selected edges as (parent, child, weight). For a disconnected
        graph, only the component reachable from start is spanned.
    """
    if start not in graph:
        raise KeyError(f"start vertex {start} not in graph")

    visited: set[int] = set()
    mst: list[tuple[int, int, float]] = []
    # Heap entries are (weight, parent, vertex). parent is the vertex already in the tree.
    heap: list[tuple[float, int, int]] = [(0.0, start, start)]

    while heap:
        weight, parent, vertex = heapq.heappop(heap)
        if vertex in visited:
            continue
        visited.add(vertex)
        if vertex != parent:
            mst.append((parent, vertex, weight))

        for neighbor, edge_weight in graph.get(vertex, []):
            if neighbor not in visited:
                heapq.heappush(heap, (edge_weight, vertex, neighbor))

    return mst


def total_weight(mst: list[tuple[int, int, float]]) -> float:
    """Return the sum of edge weights in an MST edge list."""
    return sum(weight for _, _, weight in mst)


def demo() -> None:
    """Run both MST algorithms on a sample graph and compare results."""
    num_vertices = 5
    edges = [
        (2.0, 0, 1),
        (3.0, 0, 3),
        (6.0, 1, 2),
        (5.0, 1, 3),
        (1.0, 1, 4),
        (4.0, 2, 4),
        (7.0, 3, 4),
    ]

    graph: dict[int, list[tuple[int, float]]] = {v: [] for v in range(num_vertices)}
    for weight, u, v in edges:
        graph[u].append((v, weight))
        graph[v].append((u, weight))

    kruskal_mst = kruskal(num_vertices, edges)
    prim_mst = prim(graph, start=0)

    print("Sample graph edges:")
    for weight, u, v in sorted(edges):
        print(f"  {u} -- {v} : {weight}")

    print("\nKruskal MST:")
    for u, v, weight in kruskal_mst:
        print(f"  {u} -- {v} : {weight}")
    print(f"Total weight: {total_weight(kruskal_mst)}")

    print("\nPrim MST:")
    for parent, child, weight in prim_mst:
        print(f"  {parent} -- {child} : {weight}")
    print(f"Total weight: {total_weight(prim_mst)}")

    assert total_weight(kruskal_mst) == total_weight(prim_mst), "MST totals must match"
    print("\nBoth algorithms agree on the minimum total weight.")


def main() -> None:
    demo()


if __name__ == "__main__":
    main()
