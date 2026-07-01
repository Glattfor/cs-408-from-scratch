# Routing Algorithms Cheat Sheet

## Protocol → algorithm mapping

| Protocol | Family            | Core algorithm | Metric / feature        |
|----------|-------------------|----------------|-------------------------|
| RIP      | Distance-vector   | Bellman-Ford   | Hop count; max 15       |
| OSPF     | Link-state        | Dijkstra       | Cost (bandwidth-based)  |
| BGP      | Path-vector (inter-AS) | Policy + AS-path check | Local pref, AS path, next-hop |

## Distance-vector (Bellman-Ford)

```text
for i = 1 to |V| - 1:
    for each edge (u, v) with weight w:
        if dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
            pred[v] = u

# One extra pass for negative-cycle detection
for each edge (u, v) with weight w:
    if dist[u] + w < dist[v]:
        raise negative_cycle
```

- Time: **O(VE)**.
- Handles negative weights; detects negative cycles.
- Problem: count-to-infinity; mitigations: split horizon, poison reverse.

## Link-state (Dijkstra)

```text
initialize dist[source] = 0, others = inf
priority queue Q = all nodes keyed by dist
while Q not empty:
    u = extract-min(Q)
    for each neighbor v of u:
        if dist[u] + w(u,v) < dist[v]:
            dist[v] = dist[u] + w(u,v)
            pred[v] = u
            decrease-key(Q, v)
```

- Time with binary heap: **O(E log V)**.
- Requires non-negative weights.
- Each router has identical topology; computes its own shortest-path tree.

## Path reconstruction

```python
def path(pred, target):
    out = []
    while target is not None:
        out.append(target)
        target = pred[target]
    return list(reversed(out))
```

## Hierarchical routing

- **Autonomous System (AS):** a network under single administrative control.
- **Intra-AS:** OSPF / RIP inside one AS.
- **Inter-AS:** BGP between ASes; advertises full AS path.

## 408 exam traps

- Dijkstra **cannot** handle negative edges; Bellman-Ford can.
- RIP metric is hop count, not bandwidth or delay.
- OSPF uses areas to bound LSA flooding; "backbone area" is area 0.
- BGP route selection is policy-driven; shortest AS path is only one of several criteria.
- Count-to-infinity is a distance-vector problem, not a link-state problem.
- Maximum RIP distance = 15; 16 means unreachable.
