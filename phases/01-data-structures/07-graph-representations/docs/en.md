# Graph Representations

> A graph is only useful if you can store it; the right representation turns algorithms from impossible to obvious.

**Type:** Build
**Languages:** Python
**Prerequisites:** Arrays and Linked Lists, Stacks and Queues
**Time:** ~45 minutes

## Learning Objectives
- Compare adjacency matrix, adjacency list, and edge list representations.
- Implement each representation from scratch using Python stdlib.
- Convert a graph between representations without losing directed/undirected or weighted/unweighted information.
- Choose the appropriate representation based on density and planned operations.
- Predict time and space complexity for common graph queries in each representation.

## The Problem

You need to store relationships: cities connected by roads, web pages linked by URLs, or tasks with prerequisites. Different questions favor different layouts:

- "Are A and B directly connected?" is fastest with a matrix.
- "What are all neighbors of A?" is fastest with a list.
- "What is the total weight of the minimum spanning tree?" is often easiest with an edge list.

The wrong choice can turn an O(1) check into an O(V) scan or waste O(V²) memory on a sparse graph.

## Concept

A graph G = (V, E) has vertices (nodes) and edges (relationships). Edges may be:

- **Directed** (one-way) or **undirected** (two-way).
- **Weighted** (with a cost) or **unweighted** (cost = 1).

Three classic representations:

1. **Adjacency matrix** — V × V table. `matrix[i][j]` is the weight from i to j, or a sentinel for "no edge".
2. **Adjacency list** — each vertex keeps a list of `(neighbor, weight)` pairs.
3. **Edge list** — a list of `(u, v, weight)` tuples.

```mermaid
graph LR
    A((0)) --> B((1))
    B --> C((2))
    A --> C
```

For the directed graph above:

| Representation | Shape |
|---|---|
| Adjacency matrix | `[[0, 1, 1], [0, 0, 1], [0, 0, 0]]` |
| Adjacency list | `{0: [(1,1), (2,1)], 1: [(2,1)], 2: []}` |
| Edge list | `[(0,1,1), (0,2,1), (1,2,1)]` |

## Build It

The implementation in `code/main.py` provides three classes with identical query APIs:

- `AdjacencyMatrixGraph`
- `AdjacencyListGraph`
- `EdgeListGraph`

Each supports `add_vertex`, `add_edge`, `has_edge`, `neighbors`, `edge_weight`, and `convert_to` targets. Run `python3 main.py` to see conversions and complexity notes.

## Use It

Exam problems usually state the representation implicitly. Ask yourself:

- Is the graph dense (|E| ≈ |V|²)? Use a matrix for O(1) edge tests.
- Is the graph sparse (|E| ≪ |V|²)? Use an adjacency list for O(V + E) traversal.
- Does the problem sort or iterate over edges? Use an edge list for Kruskal-style algorithms.

## Complexity Analysis

For a graph with V vertices and E edges:

| Operation | Adjacency Matrix | Adjacency List | Edge List |
|---|---|---|---|
| Space | O(V²) | O(V + E) | O(E) |
| Add vertex | O(V²) if resizing | O(1) amortized | O(1) |
| Add edge | O(1) | O(1) | O(1) |
| Check edge (u, v) | O(1) | O(degree(u)) | O(E) |
| List neighbors of u | O(V) | O(degree(u)) | O(E) |
| Iterate all edges | O(V²) | O(V + E) | O(E) |

## Exam Notes

- CS 408 often asks you to draw the adjacency matrix/list from a diagram or vice versa.
- Directed edges appear once; undirected edges appear twice in adjacency structures unless you store them once with a symmetry convention.
- Weighted graphs store the weight where unweighted graphs store a boolean or 1/0.
- The edge list is the natural input format for Kruskal and for union–find structures.
