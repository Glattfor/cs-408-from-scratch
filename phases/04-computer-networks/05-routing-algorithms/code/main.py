"""
Routing Algorithms — distance-vector (Bellman-Ford) and link-state (Dijkstra).

Lesson docs: phases/04-computer-networks/05-routing-algorithms/docs/en.md
"""

from __future__ import annotations

import heapq
from typing import Any


Graph = dict[Any, dict[Any, float]]


def _validate_graph(graph: Graph) -> None:
    """Ensure the graph is a non-empty mapping of nodes to neighbor-weight maps."""
    if not isinstance(graph, dict) or not graph:
        raise ValueError("graph must be a non-empty dict")
    for node, neighbors in graph.items():
        if not isinstance(neighbors, dict):
            raise ValueError(f"neighbors of {node!r} must be a dict")


def _validate_source(graph: Graph, source: Any) -> None:
    """Ensure the source node exists in the graph."""
    if source not in graph:
        raise KeyError(f"source node {source!r} not in graph")


def dijkstra(graph: Graph, source: Any) -> tuple[dict[Any, float], dict[Any, Any | None]]:
    """Link-state shortest paths from source using Dijkstra's algorithm.

    Returns (distances, predecessors).  Unreachable nodes keep distance inf
    and predecessor None.
    """
    _validate_graph(graph)
    _validate_source(graph, source)

    distances: dict[Any, float] = {node: float("inf") for node in graph}
    predecessors: dict[Any, Any | None] = {node: None for node in graph}
    visited: set[Any] = set()
    heap: list[tuple[float, Any]] = []

    distances[source] = 0.0
    heapq.heappush(heap, (0.0, source))

    while heap:
        dist, current = heapq.heappop(heap)
        if current in visited:
            continue
        visited.add(current)

        for neighbor, weight in graph[current].items():
            if weight < 0:
                raise ValueError("Dijkstra does not support negative edge weights")
            if neighbor in visited:
                continue
            new_dist = dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                predecessors[neighbor] = current
                heapq.heappush(heap, (new_dist, neighbor))

    return distances, predecessors


def bellman_ford(graph: Graph, source: Any) -> tuple[dict[Any, float], dict[Any, Any | None]]:
    """Distance-vector shortest paths from source using Bellman-Ford.

    Returns (distances, predecessors).  Detects negative-weight cycles and
    raises ValueError if one is reachable from the source.
    """
    _validate_graph(graph)
    _validate_source(graph, source)

    distances: dict[Any, float] = {node: float("inf") for node in graph}
    predecessors: dict[Any, Any | None] = {node: None for node in graph}
    distances[source] = 0.0

    nodes = list(graph.keys())
    edges: list[tuple[Any, Any, float]] = []
    for u in nodes:
        for v, w in graph[u].items():
            edges.append((u, v, w))

    for _ in range(len(nodes) - 1):
        updated = False
        for u, v, w in edges:
            if distances[u] + w < distances[v]:
                distances[v] = distances[u] + w
                predecessors[v] = u
                updated = True
        if not updated:
            break

    # Negative-cycle detection.
    for u, v, w in edges:
        if distances[u] + w < distances[v]:
            raise ValueError("graph contains a negative-weight cycle reachable from source")

    return distances, predecessors


def reconstruct_path(predecessors: dict[Any, Any | None], target: Any) -> list[Any]:
    """Return the path from source to target using the predecessor map."""
    if target not in predecessors:
        raise KeyError(f"target {target!r} not in predecessor map")

    path: list[Any] = []
    current: Any | None = target
    while current is not None:
        path.append(current)
        current = predecessors[current]
    path.reverse()
    return path


def compare_routing_approaches(graph: Graph, source: Any) -> dict[str, Any]:
    """Run both algorithms on the same graph and return a summary."""
    ls_dist, ls_pred = dijkstra(graph, source)
    dv_dist, dv_pred = bellman_ford(graph, source)
    return {
        "source": source,
        "link_state": {"distances": ls_dist, "predecessors": ls_pred},
        "distance_vector": {"distances": dv_dist, "predecessors": dv_pred},
    }


def _demo() -> None:
    graph: Graph = {
        "A": {"B": 1, "C": 4},
        "B": {"C": 2, "D": 5},
        "C": {"D": 1},
        "D": {},
        "E": {},
    }

    print("=== Link-state routing (Dijkstra) from A ===")
    dist, pred = dijkstra(graph, "A")
    for node in sorted(graph):
        path = reconstruct_path(pred, node) if dist[node] != float("inf") else []
        print(f"  A -> {node}: cost={dist[node]}, path={path}")

    print("\n=== Distance-vector routing (Bellman-Ford) from A ===")
    dist, pred = bellman_ford(graph, "A")
    for node in sorted(graph):
        path = reconstruct_path(pred, node) if dist[node] != float("inf") else []
        print(f"  A -> {node}: cost={dist[node]}, path={path}")

    print("\n=== Negative-weight example (Bellman-Ford only) ===")
    neg_graph: Graph = {
        "S": {"A": 4, "B": 3},
        "A": {"C": -2},
        "B": {"A": -3, "C": 2},
        "C": {},
    }
    dist, pred = bellman_ford(neg_graph, "S")
    for node in sorted(neg_graph):
        path = reconstruct_path(pred, node) if dist[node] != float("inf") else []
        print(f"  S -> {node}: cost={dist[node]}, path={path}")

    print("\n=== Hierarchical routing idea ===")
    print("""
In real networks, routers are grouped into autonomous systems (ASes).
- Intra-AS protocols (OSPF, RIP) run link-state or distance-vector internally.
- Inter-AS protocol (BGP) exchanges reachability between ASes.
This lesson's Python code simulates the intra-AS shortest-path computation.
To see real routing tables, run:
  Linux: ip route
  macOS: netstat -rn
  Windows: route print
""")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
