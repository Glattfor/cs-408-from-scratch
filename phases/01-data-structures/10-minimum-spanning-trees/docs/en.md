# Minimum Spanning Trees

> Connect every vertex in a weighted graph at the lowest possible total edge cost using Prim and Kruskal algorithms.

**Type:** Build
**Languages:** Python
**Prerequisites:** 07-graph-representations
**Time:** ~45 minutes

## Learning Objectives
- Define a minimum spanning tree (MST) and explain why greedy strategies are safe for finding it.
- Implement Kruskal's algorithm with a union-find (disjoint-set) data structure using path compression and union by rank.
- Implement Prim's algorithm with a priority queue and compare it to Kruskal's.
- Analyze the time and space complexity of both algorithms.
- Recognize 408-style exam questions involving MST edge selection and cut properties.

## The Problem

Imagine you are wiring a campus with fiber optic cable. Buildings are vertices, possible cable runs are edges, and each run has a cost. You need every building reachable from every other building, but you want to pay the smallest total cost. You are allowed to leave some possible cable runs unused, but you must not create cycles — because any cycle contains a redundant edge you could remove and still keep everyone connected.

This cheapest connected, acyclic subgraph is called a **minimum spanning tree**.

## Concept

A **spanning tree** of a connected, undirected graph is a subgraph that:

1. Contains all vertices.
2. Is connected.
3. Contains no cycles (it is a tree).

If the graph has `n` vertices, every spanning tree has exactly `n - 1` edges.

A **minimum spanning tree** is a spanning tree whose total edge weight is as small as possible. MSTs are not always unique — a graph can contain multiple spanning trees with the same minimum weight.

Two classic greedy algorithms find an MST:

- **Kruskal's algorithm** grows a forest by adding the cheapest edge that does not form a cycle.
- **Prim's algorithm** grows a single tree from a starting vertex by adding the cheapest edge that connects the tree to a new vertex.

Both rely on the **cut property**: for any partition of vertices into two sets, the minimum-weight edge crossing the partition belongs to some MST.

```mermaid
graph LR
    A((A)) ---|4| B((B))
    A ---|2| C((C))
    B ---|1| C
    B ---|5| D((D))
    C ---|3| D
```

For the graph above, the MST contains edges `B-C (1)`, `A-C (2)`, and `C-D (3)` with total weight `6`.

## Build It

### Union-Find (Disjoint Set)

Kruskal needs an efficient way to detect whether adding an edge would form a cycle. The **union-find** data structure maintains a partition of vertices into disjoint sets. Two vertices are in the same set if and only if they are already connected.

Two optimizations make union-find nearly constant time per operation:

- **Path compression**: flatten the tree during every `find` so future lookups are faster.
- **Union by rank**: attach the shorter tree under the taller tree to keep depth small.

With both optimizations, the amortized time per operation is `α(n)`, the inverse Ackermann function, which is effectively a small constant.

### Kruskal's Algorithm

1. Sort all edges by weight.
2. Initialize each vertex in its own set.
3. For each edge in ascending order, add it to the MST if its endpoints are in different sets, then union those sets.
4. Stop when `n - 1` edges have been selected.

### Prim's Algorithm

1. Start from an arbitrary vertex.
2. Maintain a priority queue of edges crossing the boundary between the tree and the rest of the graph.
3. Repeatedly extract the cheapest crossing edge that leads to a vertex not yet in the tree.
4. Add that vertex and edge, then push its outgoing edges into the queue.

A standard min-heap gives `O(E log V)` time for Prim when implemented with an adjacency list.

## Use It

Run the demo to see both algorithms produce the same MST total weight:

```bash
cd phases/01-data-structures/10-minimum-spanning-trees/code
python3 main.py
```

Then verify the implementation:

```bash
python3 -m unittest discover tests -v
```

408 exam questions often test:

- Which edge is guaranteed or not guaranteed to be in the MST.
- The number of edges in an MST of a graph with `n` vertices.
- Whether Kruskal or Prim is more appropriate for a sparse or dense graph.
- The effect of adding a constant to every edge weight on the MST.

## Complexity Analysis

| Algorithm | Time | Space |
|-----------|------|-------|
| Kruskal (sort + union-find) | `O(E log E)` or `O(E log V)` | `O(V + E)` |
| Prim (binary heap) | `O(E log V)` | `O(V + E)` |
| Union-find per operation | `O(α(V))` amortized | `O(V)` |

For dense graphs where `E ≈ V²`, Prim with an adjacency matrix and a simple array can be implemented in `O(V²)` time, which can be better than the heap version.

## Exam Notes

- An MST exists only when the input graph is connected. If the graph is disconnected, the algorithms in this lesson return a minimum spanning forest — one MST for each connected component.
- If edge weights are unique, the MST is unique.
- Adding the same constant to every edge weight does **not** change which spanning tree is minimum, because every spanning tree has exactly `n - 1` edges and the added total is the same for all of them.
- For a graph with `n` vertices, any spanning tree has exactly `n - 1` edges. This is a favorite quick-check fact.
