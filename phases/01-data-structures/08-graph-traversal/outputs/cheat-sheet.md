# Graph Traversal Cheat Sheet

## Adjacency list (undirected)

```python
graph = {
    0: [1, 2],
    1: [0, 3],
    2: [0],
    3: [1],
}
```

## Depth-First Search (DFS)

Recursive:

```python
def dfs_recursive(graph, start, visited=None):
    if visited is None:
        visited = set()
    visited.add(start)
    print(start)
    for neighbor in graph.get(start, []):
        if neighbor not in visited:
            dfs_recursive(graph, neighbor, visited)
    return visited
```

Iterative:

```python
def dfs_iterative(graph, start):
    visited, stack = set(), [start]
    while stack:
        v = stack.pop()
        if v in visited:
            continue
        visited.add(v)
        print(v)
        for n in reversed(graph.get(v, [])):
            if n not in visited:
                stack.append(n)
    return visited
```

## Breadth-First Search (BFS)

```python
from collections import deque

def bfs(graph, start):
    visited = {start}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        print(v)
        for n in graph.get(v, []):
            if n not in visited:
                visited.add(n)
                queue.append(n)
    return visited
```

## Connected components

```python
def connected_components(graph):
    visited = set()
    components = []
    for v in graph:
        if v not in visited:
            comp = []
            stack = [v]
            while stack:
                node = stack.pop()
                if node in visited:
                    continue
                visited.add(node)
                comp.append(node)
                stack.extend(graph.get(node, []))
            components.append(comp)
    return components
```

## Cycle detection (undirected)

```python
def has_cycle(graph):
    visited = set()
    def dfs(v, parent):
        visited.add(v)
        for n in graph.get(v, []):
            if n not in visited:
                if dfs(n, v):
                    return True
            elif n != parent:
                return True
        return False
    for v in graph:
        if v not in visited and dfs(v, None):
            return True
    return False
```

## Complexity

| Algorithm | Time (adjacency list) | Space |
|-----------|----------------------|-------|
| DFS | `O(V + E)` | `O(V)` |
| BFS | `O(V + E)` | `O(V)` |
| Components | `O(V + E)` | `O(V)` |
| Cycle check | `O(V + E)` | `O(V)` |

## 408 exam tips

- DFS uses a stack; BFS uses a queue.
- DFS order is not unique, but all valid DFS orders respect depth-first backtracking.
- BFS gives shortest path in unweighted graphs.
- For undirected cycle detection, always compare against the parent.
- Number of DFS launches from unvisited vertices equals the number of connected components.
