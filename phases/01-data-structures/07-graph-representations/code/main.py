"""
Graph Representations — adjacency matrix, adjacency list, edge list.

Lesson docs: phases/01-data-structures/07-graph-representations/docs/en.md
Implements directed/undirected and weighted/unweighted variants from scratch.
"""

from __future__ import annotations

from typing import Optional


# Sentinel used by the matrix to mean "no edge".
_NO_EDGE: object = object()


def _default_weight(weighted: bool) -> int | None:
    """Return the default edge cost for unweighted graphs."""
    return 1 if not weighted else None


class AdjacencyMatrixGraph:
    """Graph stored as a V × V matrix.

    ``matrix[i][j]`` is the weight of edge i → j, or ``_NO_EDGE`` if no edge
    exists. Supports both directed and undirected graphs, weighted or not.
    """

    def __init__(self, weighted: bool = False, directed: bool = True) -> None:
        self.weighted = weighted
        self.directed = directed
        self._matrix: list[list[int | None | object]] = []
        self._vertex_count = 0

    def add_vertex(self) -> int:
        """Add a new vertex and return its index."""
        index = self._vertex_count
        # Extend every existing row with one new column.
        for row in self._matrix:
            row.append(_NO_EDGE)
        # Add a new row of size V + 1.
        self._matrix.append([_NO_EDGE] * (self._vertex_count + 1))
        self._vertex_count += 1
        return index

    def add_edge(self, u: int, v: int, weight: Optional[int] = None) -> None:
        """Add an edge from u to v with optional weight."""
        if u < 0 or u >= self._vertex_count or v < 0 or v >= self._vertex_count:
            raise IndexError("vertex index out of range")
        w = weight if self.weighted and weight is not None else _default_weight(self.weighted)
        self._matrix[u][v] = w
        if not self.directed:
            self._matrix[v][u] = w

    def has_edge(self, u: int, v: int) -> bool:
        """Return True if there is an edge from u to v."""
        if u < 0 or u >= self._vertex_count or v < 0 or v >= self._vertex_count:
            return False
        return self._matrix[u][v] is not _NO_EDGE

    def neighbors(self, u: int) -> list[tuple[int, int | None]]:
        """Return (neighbor, weight) pairs for all outgoing edges from u."""
        if u < 0 or u >= self._vertex_count:
            raise IndexError("vertex index out of range")
        return [
            (v, self._matrix[u][v])  # type: ignore[arg-type]
            for v in range(self._vertex_count)
            if self._matrix[u][v] is not _NO_EDGE
        ]

    def edge_weight(self, u: int, v: int) -> int | None:
        """Return the weight of edge u → v, or None if no edge exists."""
        if u < 0 or u >= self._vertex_count or v < 0 or v >= self._vertex_count:
            return None
        value = self._matrix[u][v]
        return None if value is _NO_EDGE else value  # type: ignore[return-value]

    def to_matrix(self) -> list[list[int | None]]:
        """Return a copy of the internal matrix with _NO_EDGE replaced by None."""
        return [
            [None if cell is _NO_EDGE else cell for cell in row]  # type: ignore[misc]
            for row in self._matrix
        ]

    def vertex_count(self) -> int:
        return self._vertex_count


class AdjacencyListGraph:
    """Graph stored as a dictionary mapping vertices to neighbor lists."""

    def __init__(self, weighted: bool = False, directed: bool = True) -> None:
        self.weighted = weighted
        self.directed = directed
        self._adj: dict[int, list[tuple[int, int | None]]] = {}
        self._next_index = 0

    def add_vertex(self) -> int:
        """Add a new vertex and return its index."""
        index = self._next_index
        self._adj[index] = []
        self._next_index += 1
        return index

    def add_edge(self, u: int, v: int, weight: Optional[int] = None) -> None:
        """Add an edge from u to v with optional weight."""
        if u not in self._adj or v not in self._adj:
            raise IndexError("vertex index out of range")
        w = weight if self.weighted and weight is not None else _default_weight(self.weighted)
        self._adj[u].append((v, w))
        if not self.directed:
            self._adj[v].append((u, w))

    def has_edge(self, u: int, v: int) -> bool:
        """Return True if there is an edge from u to v."""
        if u not in self._adj:
            return False
        return any(neighbor == v for neighbor, _ in self._adj[u])

    def neighbors(self, u: int) -> list[tuple[int, int | None]]:
        """Return a copy of the neighbor list for u."""
        if u not in self._adj:
            raise IndexError("vertex index out of range")
        return list(self._adj[u])

    def edge_weight(self, u: int, v: int) -> int | None:
        """Return the weight of edge u → v, or None if no edge exists."""
        if u not in self._adj:
            return None
        for neighbor, weight in self._adj[u]:
            if neighbor == v:
                return weight
        return None

    def to_adjacency_dict(self) -> dict[int, list[tuple[int, int | None]]]:
        """Return a copy of the internal adjacency dictionary."""
        return {v: list(edges) for v, edges in self._adj.items()}

    def vertex_count(self) -> int:
        return self._next_index


class EdgeListGraph:
    """Graph stored as a list of (u, v, weight) tuples."""

    def __init__(self, weighted: bool = False, directed: bool = True) -> None:
        self.weighted = weighted
        self.directed = directed
        self._edges: list[tuple[int, int, int | None]] = []
        self._vertices: set[int] = set()

    def add_vertex(self) -> int:
        """Add a new vertex and return its index."""
        index = len(self._vertices)
        # Keep indices contiguous starting from 0.
        while index in self._vertices:
            index += 1
        self._vertices.add(index)
        return index

    def add_edge(self, u: int, v: int, weight: Optional[int] = None) -> None:
        """Add an edge from u to v with optional weight."""
        if u not in self._vertices or v not in self._vertices:
            raise IndexError("vertex index out of range")
        w = weight if self.weighted and weight is not None else _default_weight(self.weighted)
        self._edges.append((u, v, w))
        if not self.directed:
            self._edges.append((v, u, w))

    def has_edge(self, u: int, v: int) -> bool:
        """Return True if there is an edge from u to v."""
        return any(e[0] == u and e[1] == v for e in self._edges)

    def neighbors(self, u: int) -> list[tuple[int, int | None]]:
        """Return (neighbor, weight) pairs for all outgoing edges from u."""
        if u not in self._vertices:
            raise IndexError("vertex index out of range")
        return [(e[1], e[2]) for e in self._edges if e[0] == u]

    def edge_weight(self, u: int, v: int) -> int | None:
        """Return the weight of edge u → v, or None if no edge exists."""
        for e in self._edges:
            if e[0] == u and e[1] == v:
                return e[2]
        return None

    def to_edge_list(self) -> list[tuple[int, int, int | None]]:
        """Return a copy of the internal edge list."""
        return list(self._edges)

    def vertex_count(self) -> int:
        return len(self._vertices)


# ---------------------------------------------------------------------------
# Conversion helpers
# ---------------------------------------------------------------------------


def matrix_to_adjacency_list(matrix_graph: AdjacencyMatrixGraph) -> AdjacencyListGraph:
    """Convert an AdjacencyMatrixGraph to an AdjacencyListGraph."""
    graph = AdjacencyListGraph(weighted=matrix_graph.weighted, directed=matrix_graph.directed)
    for _ in range(matrix_graph.vertex_count()):
        graph.add_vertex()
    matrix = matrix_graph.to_matrix()
    for u, row in enumerate(matrix):
        for v, weight in enumerate(row):
            if weight is not None:
                graph.add_edge(u, v, weight)
    return graph


def adjacency_list_to_matrix(list_graph: AdjacencyListGraph) -> AdjacencyMatrixGraph:
    """Convert an AdjacencyListGraph to an AdjacencyMatrixGraph."""
    graph = AdjacencyMatrixGraph(weighted=list_graph.weighted, directed=list_graph.directed)
    for _ in range(list_graph.vertex_count()):
        graph.add_vertex()
    for u, edges in list_graph.to_adjacency_dict().items():
        for v, weight in edges:
            graph.add_edge(u, v, weight)
    return graph


def adjacency_list_to_edge_list(list_graph: AdjacencyListGraph) -> EdgeListGraph:
    """Convert an AdjacencyListGraph to an EdgeListGraph."""
    graph = EdgeListGraph(weighted=list_graph.weighted, directed=list_graph.directed)
    for _ in range(list_graph.vertex_count()):
        graph.add_vertex()
    for u, edges in list_graph.to_adjacency_dict().items():
        for v, weight in edges:
            graph.add_edge(u, v, weight)
    return graph


def edge_list_to_adjacency_list(edge_graph: EdgeListGraph) -> AdjacencyListGraph:
    """Convert an EdgeListGraph to an AdjacencyListGraph."""
    graph = AdjacencyListGraph(weighted=edge_graph.weighted, directed=edge_graph.directed)
    for _ in range(edge_graph.vertex_count()):
        graph.add_vertex()
    for u, v, weight in edge_graph.to_edge_list():
        graph.add_edge(u, v, weight)
    return graph


def matrix_to_edge_list(matrix_graph: AdjacencyMatrixGraph) -> EdgeListGraph:
    """Convert an AdjacencyMatrixGraph to an EdgeListGraph."""
    return adjacency_list_to_edge_list(matrix_to_adjacency_list(matrix_graph))


def edge_list_to_matrix(edge_graph: EdgeListGraph) -> AdjacencyMatrixGraph:
    """Convert an EdgeListGraph to an AdjacencyMatrixGraph."""
    return adjacency_list_to_matrix(edge_list_to_adjacency_list(edge_graph))


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------


def _demo() -> None:
    """Build the same graph three ways and print equivalent outputs."""
    print("=== Directed weighted graph ===")
    matrix = AdjacencyMatrixGraph(weighted=True, directed=True)
    for _ in range(3):
        matrix.add_vertex()
    matrix.add_edge(0, 1, weight=4)
    matrix.add_edge(0, 2, weight=1)
    matrix.add_edge(1, 2, weight=2)

    print("Matrix:")
    for row in matrix.to_matrix():
        print(row)

    as_list = matrix_to_adjacency_list(matrix)
    print("Adjacency list:", as_list.to_adjacency_dict())

    as_edges = matrix_to_edge_list(matrix)
    print("Edge list:", as_edges.to_edge_list())

    print("\n=== Undirected unweighted graph ===")
    elist = EdgeListGraph(weighted=False, directed=False)
    for _ in range(4):
        elist.add_vertex()
    elist.add_edge(0, 1)
    elist.add_edge(1, 2)
    elist.add_edge(2, 3)

    as_matrix = edge_list_to_matrix(elist)
    print("Matrix:")
    for row in as_matrix.to_matrix():
        print(row)
    print("Neighbors of 1:", as_matrix.neighbors(1))

    print("\n=== Complexity reminder ===")
    print("has_edge(u,v): matrix O(1), list O(deg(u)), edge list O(E)")
    print("neighbors(u):  matrix O(V), list O(deg(u)), edge list O(E)")
    print("space:         matrix O(V²), list O(V+E), edge list O(E)")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
