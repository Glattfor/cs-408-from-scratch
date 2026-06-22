# Minimum Spanning Trees Cheat Sheet

## Definitions

- **Spanning tree**: Connected, acyclic subgraph containing all vertices.
- **MST**: Spanning tree with minimum possible total edge weight.
- **Cut property**: The minimum-weight edge crossing any vertex partition is in some MST.

## Kruskal's Algorithm

1. Sort all edges by weight.
2. Use union-find to add the cheapest edge that does not form a cycle.
3. Stop after `n - 1` edges.

**Complexity:** `O(E log E)` time, `O(V + E)` space.

**Best for:** Sparse graphs, edge lists.

## Prim's Algorithm

1. Start from any vertex.
2. Use a min-heap of edges crossing the current tree.
3. Repeatedly add the cheapest crossing edge and its new vertex.

**Complexity:** `O(E log V)` time with a binary heap, `O(V²)` with an array.

**Best for:** Dense graphs, adjacency lists.

## Union-Find Optimizations

- **Path compression**: point each visited node directly to the root during `find`.
- **Union by rank**: attach the shorter tree under the taller tree.
- **Per-operation cost:** `O(α(V))` amortized, effectively constant.

## 408 Quick Facts

- A spanning tree on `n` vertices has exactly `n - 1` edges.
- Adding a constant to every edge weight does **not** change the MST.
- Distinct edge weights imply a unique MST.
- In a disconnected graph, the algorithms produce a minimum spanning forest.
