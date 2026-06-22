"""
Shortest-path algorithms: Dijkstra, Bellman-Ford, Floyd-Warshall.

Implements the three classic shortest-path algorithms from scratch using
only the Python standard library.

Lesson docs: phases/01-data-structures/09-shortest-paths/docs/en.md
"""

from __future__ import annotations

import heapq
import math
from typing import Any

INF = math.inf


def dijkstra(graph: dict[Any, list[tuple[Any, float]]], source: Any) -> tuple[dict[Any, float], dict[Any, Any | None]]:
    """Single-source shortest paths for graphs with non-negative edge weights.

    Args:
        graph: adjacency list mapping vertex -> list of (neighbor, weight).
        source: starting vertex (must be a key in graph).

    Returns:
        (dist, prev) dictionaries keyed by every vertex reachable from source
        plus all vertices already present in graph.

    Raises:
        KeyError: if source is not in graph.
        ValueError: if a negative edge weight is encountered.
    """
    if source not in graph:
        raise KeyError(f"source vertex {source!r} not in graph")

    dist: dict[Any, float] = {v: INF for v in graph}
    prev: dict[Any, Any | None] = {v: None for v in graph}
    dist[source] = 0.0

    visited: set[Any] = set()
    heap: list[tuple[float, Any]] = [(0.0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if u in visited:
            continue
        if d > dist.get(u, INF):
            continue
        visited.add(u)

        for v, w in graph[u]:
            if w < 0:
                raise ValueError("Dijkstra does not support negative edge weights")
            if v not in dist:
                dist[v] = INF
                prev[v] = None
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))

    return dist, prev


def reconstruct_path(prev: dict[Any, Any | None], source: Any, target: Any) -> list[Any]:
    """Rebuild a shortest path from source to target using a predecessor map."""
    if target not in prev:
        return []
    path: list[Any] = []
    current: Any | None = target
    while current is not None:
        path.append(current)
        if current == source:
            break
        current = prev.get(current)
    if not path or path[-1] != source:
        return []
    return list(reversed(path))


def bellman_ford(
    num_vertices: int,
    edges: list[tuple[int, int, float]],
    source: int,
) -> tuple[list[float], list[int | None]]:
    """Single-source shortest paths for graphs that may contain negative weights.

    Args:
        num_vertices: number of vertices (labelled 0 .. num_vertices-1).
        edges: list of directed edges (u, v, weight).
        source: source vertex index.

    Returns:
        (dist, prev) arrays where dist[i] is the shortest distance from source
        to i and prev[i] is the predecessor of i on that path.

    Raises:
        IndexError: if source is out of range.
        ValueError: if a negative-weight cycle is reachable from source.
    """
    if not (0 <= source < num_vertices):
        raise IndexError(f"source {source} out of range for {num_vertices} vertices")

    dist: list[float] = [INF] * num_vertices
    prev: list[int | None] = [None] * num_vertices
    dist[source] = 0.0

    for _ in range(num_vertices - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
                updated = True
        if not updated:
            break

    for u, v, w in edges:
        if dist[u] != INF and dist[u] + w < dist[v]:
            raise ValueError("negative cycle reachable from source")

    return dist, prev


def floyd_warshall(
    weight_matrix: list[list[float]],
) -> tuple[list[list[float]], list[list[int | None]]]:
    """All-pairs shortest paths on a directed weighted graph.

    Args:
        weight_matrix: n x n matrix where weight_matrix[i][j] is the cost of
            the direct edge i -> j, or math.inf if no direct edge exists.
            The diagonal is normally 0.

    Returns:
        (dist, nxt) where dist[i][j] is the shortest distance from i to j and
        nxt[i][j] is the next vertex after i on a shortest path to j.

    Raises:
        ValueError: if a negative cycle is detected.
    """
    n = len(weight_matrix)
    dist = [row[:] for row in weight_matrix]
    nxt: list[list[int | None]] = [[None] * n for _ in range(n)]

    for i in range(n):
        for j in range(n):
            if i != j and dist[i][j] != INF:
                nxt[i][j] = j

    for k in range(n):
        for i in range(n):
            ik = dist[i][k]
            if ik == INF:
                continue
            for j in range(n):
                kj = dist[k][j]
                if kj == INF:
                    continue
                nd = ik + kj
                if nd < dist[i][j]:
                    dist[i][j] = nd
                    nxt[i][j] = nxt[i][k]

    for i in range(n):
        if dist[i][i] < 0:
            raise ValueError("negative cycle detected")

    return dist, nxt


def floyd_path(nxt: list[list[int | None]], i: int, j: int) -> list[int]:
    """Rebuild a shortest path using the next-vertex matrix from Floyd-Warshall."""
    if nxt[i][j] is None:
        return []
    path: list[int] = [i]
    current = i
    while current != j:
        current = nxt[current][j]  # type: ignore[assignment]
        path.append(current)
    return path


def _demo() -> None:
    """Self-terminating demo of all three algorithms."""
    graph = {
        0: [(1, 4.0), (2, 1.0)],
        1: [(3, 1.0)],
        2: [(1, 2.0), (3, 5.0)],
        3: [],
    }

    print("=== Dijkstra (source=0) ===")
    dist, prev = dijkstra(graph, 0)
    for v in sorted(dist):
        print(f"  dist[{v}] = {dist[v]}, prev[{v}] = {prev[v]}")
    print(f"  shortest path 0 -> 3: {reconstruct_path(prev, 0, 3)}")

    print("\n=== Bellman-Ford (negative edge, no cycle) ===")
    edges = [(0, 1, 4.0), (0, 2, 3.0), (1, 2, -2.0), (2, 3, 1.0)]
    dist_bf, prev_bf = bellman_ford(4, edges, 0)
    for v, d in enumerate(dist_bf):
        print(f"  dist[{v}] = {d}, prev[{v}] = {prev_bf[v]}")

    print("\n=== Floyd-Warshall (all-pairs) ===")
    matrix = [
        [0.0, 4.0, 1.0, INF],
        [INF, 0.0, INF, 1.0],
        [INF, 2.0, 0.0, 5.0],
        [INF, INF, INF, 0.0],
    ]
    dist_fw, nxt_fw = floyd_warshall(matrix)
    print("  distance matrix:")
    for row in dist_fw:
        print("   ", [x if x != INF else "INF" for x in row])
    print(f"  shortest path 0 -> 3: {floyd_path(nxt_fw, 0, 3)}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
