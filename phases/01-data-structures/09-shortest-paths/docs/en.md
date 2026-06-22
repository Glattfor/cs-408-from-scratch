# Shortest Paths

> Find the cheapest route through a weighted graph — the algorithm you choose depends on the edge weights.

**Type:** Build
**Languages:** Python
**Prerequisites:** 08-graph-traversal
**Time:** ~60 minutes

## Learning Objectives
- Implement Dijkstra's algorithm with a binary min-heap for non-negative weights.
- Implement Bellman-Ford to handle negative weights and detect negative cycles.
- Implement Floyd-Warshall to compute all-pairs shortest paths.
- Compare time complexities and select the right algorithm for a given problem.
- Reconstruct shortest paths from predecessor or next-vertex information.

## The Problem

A road network, packet-routing topology, or task dependency graph assigns a cost to every connection. We need to know:

- The minimum cost from one start vertex to every other vertex.
- The minimum cost between every pair of vertices.
- Whether a cheaper-and-cheaper loop exists (a negative cycle).

These three needs map directly to three classic algorithms.

## Concept

All three algorithms are built on **relaxation**: if we can reach `v` more cheaply through `u`, update `dist[v]`.

```python
if dist[u] + weight(u, v) < dist[v]:
    dist[v] = dist[u] + weight(u, v)
```

The algorithms differ in how many times they relax and in what order:

```mermaid
flowchart LR
    A["Graph has<br/>only non-negative weights?"] -->|Yes| B["Dijkstra<br/>O(E log V)"]
    A -->|No| C["Need all-pairs?"]
    C -->|Yes| D["Floyd-Warshall<br/>O(V³)"]
    C -->|No| E["Bellman-Ford<br/>O(V·E)"]
```

A **negative cycle** makes the shortest-path problem undefined: each loop around the cycle lowers the cost forever.

## Build It

`code/main.py` provides three independent implementations using only the Python standard library.

### Dijkstra (single-source, non-negative weights)

- Distance map, predecessor map, and a min-heap keyed by current best distance.
- Repeatedly extract the closest unvisited vertex and relax its outgoing edges.
- Raises `ValueError` if a negative weight is encountered.

### Bellman-Ford (single-source, negative weights allowed)

- Relax every edge up to `V - 1` times.
- One extra pass detects negative cycles reachable from the source.

### Floyd-Warshall (all-pairs)

- Dynamic programming over intermediate vertices `k`.
- Maintains both a distance matrix and a next-vertex matrix for path reconstruction.
- Raises `ValueError` if any vertex has a negative distance to itself after the loops.

## Use It

Run the demo from the lesson directory:

```bash
cd phases/01-data-structures/09-shortest-paths/code
python3 main.py
```

Expected output:

```text
=== Dijkstra (source=0) ===
  dist[0] = 0.0, prev[0] = None
  dist[1] = 3.0, prev[1] = 2
  dist[2] = 1.0, prev[2] = 0
  dist[3] = 4.0, prev[3] = 1
  shortest path 0 -> 3: [0, 2, 1, 3]

=== Bellman-Ford (negative edge, no cycle) ===
  dist[0] = 0.0, prev[0] = None
  dist[1] = 4.0, prev[1] = 0
  dist[2] = 2.0, prev[2] = 1
  dist[3] = 3.0, prev[3] = 2

=== Floyd-Warshall (all-pairs) ===
  distance matrix:
    [0.0, 3.0, 1.0, 4.0]
    ['INF', 0.0, 'INF', 1.0]
    ['INF', 2.0, 0.0, 3.0]
    ['INF', 'INF', 'INF', 0.0]
  shortest path 0 -> 3: [0, 2, 1, 3]
```

Run the tests with:

```bash
python3 -m unittest discover tests -v
```

## Complexity Analysis

| Algorithm | Input restrictions | Time | Space | Output |
|---|---|---|---|---|
| Dijkstra (binary heap) | non-negative weights | `O(E log V)` | `O(V)` | single-source distances + paths |
| Bellman-Ford | no negative cycles | `O(V · E)` | `O(V)` | single-source distances + paths |
| Floyd-Warshall | no negative cycles | `O(V³)` | `O(V²)` | all-pairs distances + paths |

Dense graphs with `E ≈ V²` make Floyd-Warshall competitive even for single-source problems when negative weights are present.

## Exam Notes

- **Dijkstra is greedy** and only works when edge weights are non-negative. A single negative edge can break correctness.
- **Bellman-Ford's V-1 relaxation rounds** come from the fact that a shortest simple path contains at most V-1 edges.
- **Floyd-Warshall's recurrence** is `D[k][i][j] = min(D[k-1][i][j], D[k-1][i][k] + D[k-1][k][j])`; the in-place version updates `dist[i][j]` directly.
- For the 408 exam, know how to trace one relaxation pass by hand and how to spot negative cycles (Bellman-Ford: extra pass still relaxes; Floyd-Warshall: negative diagonal entry).

Keep the artifact in `outputs/cheat-sheet.md` for quick review.
