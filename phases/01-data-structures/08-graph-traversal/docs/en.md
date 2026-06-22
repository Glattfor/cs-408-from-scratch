# Graph Traversal

> Learn to walk a graph systematically: depth-first, breadth-first, and the classic problems they solve.

**Type:** Build
**Languages:** Python
**Prerequisites:** Graph Representations
**Time:** ~45 minutes

## Learning Objectives
- Implement depth-first search using both recursion and an explicit stack.
- Implement breadth-first search using a queue.
- Count connected components in an undirected graph.
- Detect cycles in undirected graphs using DFS parent tracking.
- Compare the time and space complexity of DFS and BFS.

## The Problem

You have a graph of friends, routers, or course prerequisites. You need to:

- Visit every reachable node from a starting point.
- Find all separate groups (connected components).
- Detect whether the graph contains a cycle.

A random walk is not enough. You need a systematic traversal that guarantees every node is visited exactly once and that records useful metadata along the way.

## Concept

A graph traversal explores vertices and edges in a disciplined order. Two strategies dominate:

- **Depth-First Search (DFS)** plunges as far as possible along each branch before backtracking. It naturally uses a stack: either the call stack (recursive) or an explicit list/queue (iterative).
- **Breadth-First Search (BFS)** explores all neighbors at the present depth before moving to the next level. It uses a queue.

```mermaid
graph LR
    A --> B
    A --> C
    B --> D
    C --> E
```

Starting from `A`, DFS might visit `A → B → D → C → E`, while BFS visits `A → B → C → D → E`.

Both algorithms need a `visited` set to avoid revisiting nodes and looping forever in cyclic graphs.

## Build It

We build an undirected-graph traversal toolkit from scratch using only the Python standard library.

The core idea is an adjacency-list representation:

```python
graph = {
    0: [1, 2],
    1: [0, 3],
    2: [0],
    3: [1],
}
```

DFS recursive uses the function call stack. DFS iterative replaces the call stack with an explicit stack list. BFS uses a `collections.deque` as a queue.

Connected components are found by launching a fresh traversal from every unvisited vertex. Cycle detection in an undirected graph tracks the parent of each visited node; if we ever reach a neighbor that is already visited and is not our parent, a cycle exists.

## Use It

Graph traversal appears everywhere in CS 408-style problems:

- **Reachability**: Can node `u` reach node `v`?
- **Topological sorting**: DFS on a directed acyclic graph yields a topological order (covered in later lessons).
- **Bipartite checking**: BFS with two colors can test whether a graph is bipartite.
- **Maze solving**: DFS explores paths; BFS finds the shortest path in unweighted grids.

Run the demo with `python3 main.py` to see traversal orders, components, and cycle detection on a sample graph.

## Complexity Analysis

Let `V` be the number of vertices and `E` the number of edges.

| Algorithm | Time | Space |
|-----------|------|-------|
| DFS (recursive) | `O(V + E)` | `O(V)` call stack plus `O(V)` visited set |
| DFS (iterative) | `O(V + E)` | `O(V)` explicit stack plus `O(V)` visited set |
| BFS | `O(V + E)` | `O(V)` queue plus `O(V)` visited set |
| Connected components | `O(V + E)` | `O(V)` |
| Cycle detection (undirected) | `O(V + E)` | `O(V)` |

For an adjacency list, every vertex and every edge is processed at most once. With an adjacency matrix, traversal costs `O(V²)` because scanning a row takes `O(V)` for each vertex.

## Exam Notes

- **DFS vs BFS output order**: DFS is not unique; it depends on adjacency order. BFS level order is also not unique, but all nodes at distance `k` appear before nodes at distance `k + 1`.
- **Cycle detection in undirected graphs**: A back edge to an already-visited node that is not the parent implies a cycle.
- **Cycle detection in directed graphs**: Requires tracking the current recursion stack; a back edge to a node on the stack implies a cycle. The undirected trick of ignoring the parent is not enough.
- **Connected components**: Each component is discovered by one complete traversal. The number of launches equals the number of components.
- **Space complexity trap**: Recursive DFS can overflow the call stack on deep graphs; iterative DFS or BFS is safer in practice.
