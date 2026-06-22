"""
Graph Traversal — DFS, BFS, connected components, and cycle detection.

Lesson docs: phases/01-data-structures/08-graph-traversal/docs/en.md
"""

from __future__ import annotations

from collections import deque
from typing import TypeVar

T = TypeVar("T")

Graph = dict[T, list[T]]


def dfs_recursive(graph: Graph[T], start: T, visited: set[T] | None = None) -> list[T]:
    """Return vertices in the order they are first visited by recursive DFS."""
    if visited is None:
        visited = set()

    order: list[T] = []

    def _dfs(vertex: T) -> None:
        if vertex in visited:
            return
        visited.add(vertex)
        order.append(vertex)
        for neighbor in graph.get(vertex, []):
            _dfs(neighbor)

    _dfs(start)
    return order


def dfs_iterative(graph: Graph[T], start: T) -> list[T]:
    """Return vertices in the order they are first visited by iterative DFS."""
    visited: set[T] = set()
    order: list[T] = []
    stack = [start]

    while stack:
        vertex = stack.pop()
        if vertex in visited:
            continue
        visited.add(vertex)
        order.append(vertex)
        # Push neighbors so that the first neighbor is popped first.
        for neighbor in reversed(graph.get(vertex, [])):
            if neighbor not in visited:
                stack.append(neighbor)

    return order


def bfs(graph: Graph[T], start: T) -> list[T]:
    """Return vertices in the order they are first visited by BFS."""
    visited: set[T] = {start}
    order: list[T] = [start]
    queue: deque[T] = deque([start])

    while queue:
        vertex = queue.popleft()
        for neighbor in graph.get(vertex, []):
            if neighbor not in visited:
                visited.add(neighbor)
                order.append(neighbor)
                queue.append(neighbor)

    return order


def connected_components(graph: Graph[T]) -> list[list[T]]:
    """Return all connected components of an undirected graph."""
    visited: set[T] = set()
    components: list[list[T]] = []

    for vertex in graph:
        if vertex not in visited:
            component = dfs_recursive(graph, vertex, visited)
            components.append(component)

    return components


def has_cycle_undirected(graph: Graph[T]) -> bool:
    """Return True if the undirected graph contains at least one cycle."""
    visited: set[T] = set()

    def _dfs(vertex: T, parent: T | None) -> bool:
        visited.add(vertex)
        for neighbor in graph.get(vertex, []):
            if neighbor not in visited:
                if _dfs(neighbor, vertex):
                    return True
            elif neighbor != parent:
                return True
        return False

    for vertex in graph:
        if vertex not in visited:
            if _dfs(vertex, None):
                return True

    return False


def _demo() -> None:
    """Run a self-terminating demonstration of the traversal functions."""
    sample: Graph[int] = {
        0: [1, 2],
        1: [0, 3, 4],
        2: [0],
        3: [1],
        4: [1, 5],
        5: [4],
    }

    print("Sample graph (adjacency list):")
    for vertex, neighbors in sample.items():
        print(f"  {vertex} -> {neighbors}")

    print(f"\nDFS recursive from 0: {dfs_recursive(sample, 0)}")
    print(f"DFS iterative from 0: {dfs_iterative(sample, 0)}")
    print(f"BFS from 0:           {bfs(sample, 0)}")

    disconnected: Graph[int] = {
        0: [1],
        1: [0],
        2: [3],
        3: [2],
        4: [],
    }
    print(f"\nConnected components: {connected_components(disconnected)}")

    cyclic: Graph[int] = {
        0: [1, 2],
        1: [0, 2],
        2: [0, 1],
    }
    acyclic: Graph[int] = {
        0: [1, 2],
        1: [0],
        2: [0],
    }
    print(f"\nCyclic graph has cycle:   {has_cycle_undirected(cyclic)}")
    print(f"Acyclic graph has cycle:  {has_cycle_undirected(acyclic)}")


if __name__ == "__main__":
    _demo()
