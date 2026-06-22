# Shortest Paths Cheat Sheet

## Pick the right algorithm

| Situation | Use |
|---|---|
| Non-negative weights, single source | **Dijkstra** with binary heap |
| Negative weights possible, single source | **Bellman-Ford** |
| All-pairs shortest paths | **Floyd-Warshall** |
| Negative cycle suspected | **Bellman-Ford** or **Floyd-Warshall** |

## Dijkstra

```text
init dist[v] = INF, prev[v] = NIL, dist[source] = 0
push (0, source) into min-heap
while heap not empty:
    (d, u) = pop
    if d > dist[u]: continue
    for (v, w) in adj[u]:
        if dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
            prev[v] = u
            push (dist[v], v)
```

- Time: `O(E log V)`
- Space: `O(V)`
- **Only valid for non-negative weights.**

## Bellman-Ford

```text
dist[source] = 0; others = INF
repeat V - 1 times:
    for each edge (u, v, w):
        if dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
            prev[v] = u
for each edge (u, v, w):
    if dist[u] + w < dist[v]:
        raise negative cycle
```

- Time: `O(V · E)`
- Space: `O(V)`
- Detects negative cycles reachable from the source.

## Floyd-Warshall

```text
for k in 0..V-1:
    for i in 0..V-1:
        for j in 0..V-1:
            dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
```

- Time: `O(V³)`
- Space: `O(V²)`
- Negative diagonal `dist[i][i] < 0` signals a negative cycle.

## Reconstructing paths

- **Dijkstra / Bellman-Ford**: walk backwards through `prev` from target to source, then reverse.
- **Floyd-Warshall**: keep a `next[i][j]` matrix; follow `i -> next[i][j] -> next[next[i][j]][j] ...` until reaching `j`.
