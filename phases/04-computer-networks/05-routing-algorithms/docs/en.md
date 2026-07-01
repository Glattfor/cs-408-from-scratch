# Routing Algorithms

> Routers must agree on loop-free paths without a global map; distance-vector and link-state protocols solve the same problem with different messages and trade-offs.

**Type:** Build
**Languages:** Python
**Prerequisites:** [Network Layer IP](../../04-network-layer-ip/)
**Time:** ~60 minutes

## Learning Objectives

- Contrast distance-vector and link-state routing at the message and computation level.
- Implement Dijkstra's link-state algorithm from scratch using a priority queue.
- Implement the Bellman-Ford distance-vector algorithm from scratch and detect negative cycles.
- Reconstruct shortest paths from predecessor maps.
- Map protocol names to algorithmic families: RIP ↔ distance-vector, OSPF ↔ link-state, BGP ↔ inter-AS path-vector.

## The Problem

Every router in a network needs a forwarding table that says "to reach destination X, send the packet to next-hop Y." Building that table requires solving two sub-problems:

1. **Discover the topology and costs.** Some routers know only what their immediate neighbors tell them; others flood a complete map.
2. **Compute shortest paths.** Once a router has enough information, it runs an algorithm to turn costs into next-hops.

Distance-vector protocols keep the computation local but propagate information slowly and are prone to routing loops. Link-state protocols flood the whole topology and compute shortest paths independently, trading memory and messaging for faster convergence.

## Concept

### Distance-vector routing (RIP family)

Each router maintains a table of destinations, current shortest cost, and next hop. Periodically it sends its vector to direct neighbors. When a neighbor's vector improves a known cost, the router updates its own table.

Mathematically, each node applies the Bellman-Ford relaxation:

```text
dist[v] = min(dist[v], dist[u] + cost(u, v))
```

A classic problem is the **count-to-infinity** loop: if a link fails, nodes may incrementally increase their distance estimates through each other until they hit infinity.

```mermaid
flowchart LR
    A((A)) -- "cost 1" --> B((B))
    B -- "cost 1" --> C((C))
    A -- "cost 5" --> C
```

In the graph above, A's vector to C starts as "direct, cost 5." After hearing B's vector, A learns "via B, cost 3" and updates its table.

### Link-state routing (OSPF family)

Each router floods a **link-state advertisement (LSA)** describing its local links. Every router ends up with the same complete graph and runs Dijkstra's algorithm locally to build a shortest-path tree rooted at itself.

```mermaid
flowchart LR
    A((A)) -- 1 --> B((B))
    A -- 4 --> C((C))
    B -- 2 --> C
    B -- 5 --> D((D))
    C -- 1 --> D
```

From A's perspective, Dijkstra explores A → B (cost 1), then A → B → C (cost 3), then A → B → C → D (cost 4). The resulting tree is A → B → C → D.

### Hierarchical routing

Real networks are too large for a single routing protocol instance. Routers are grouped into **autonomous systems (ASes)**:

- **Intra-AS routing** runs inside an AS (OSPF, RIP).
- **Inter-AS routing** exchanges reachability between ASes (BGP).

BGP is a **path-vector** protocol: it advertises not just costs but the full AS path, which prevents inter-AS loops.

```mermaid
flowchart LR
    subgraph AS1
        R1((R1)) --- R2((R2))
    end
    subgraph AS2
        R3((R3)) --- R4((R4))
    end
    subgraph AS3
        R5((R5))
    end
    R2 -- eBGP --> R3
    R3 -- eBGP --> R5
    R2 -. "learns AS-path AS2-AS3" .-> R5
```

## Build It

Open `code/main.py`. It contains three from-scratch pieces:

- `dijkstra(graph, source)`: link-state shortest paths using a binary-heap priority queue.
- `bellman_ford(graph, source)`: distance-vector shortest paths with negative-cycle detection.
- `reconstruct_path(predecessors, target)`: traces predecessors back to the source.

Key implementation details to study:

- **Dijkstra's invariant:** once a node is popped from the priority queue, its shortest distance is final. This only holds for non-negative edge weights.
- **Bellman-Ford relaxation:** repeat `|V| - 1` passes over all edges; a final pass that still improves any distance proves a negative cycle.
- **Disconnected nodes:** keep their distance as `inf` and leave their predecessor `None`.

## Use It

Run the demo:

```bash
cd phases/04-computer-networks/05-routing-algorithms/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Experiment with your own topology by editing the `graph` dict in `_demo()`:

- Add a node with no outgoing edges to see `inf` distances.
- Give an edge a negative weight and confirm Bellman-Ford still works while Dijkstra refuses.
- Create a negative cycle and watch Bellman-Ford raise `ValueError`.

To inspect real routing state on your machine:

```bash
# Linux
ip route

# macOS
netstat -rn

# Windows
route print
```

## Complexity Analysis

| Algorithm       | Messages per node       | Local computation | Convergence issues           | Protocol example |
|-----------------|-------------------------|-------------------|------------------------------|------------------|
| Distance-vector | One vector per neighbor | O(VE) Bellman-Ford| Count-to-infinity, loops     | RIP              |
| Link-state      | Flood LSAs to all       | O(E + V log V)    | Large link-state database    | OSPF             |
| Path-vector     | Full AS-path to peers   | Policy + path check| Policy can cause instability | BGP              |

For Dijkstra with a binary heap:

- Each node is extracted once: O(V log V).
- Each edge causes at most one heap decrease-key (implemented here as a new heap push): O(E log V).
- Total: **O(E log V)**.

For Bellman-Ford:

- `|V| - 1` passes over `|E|` edges: **O(VE)**.
- Detects negative-weight cycles in one extra pass.

## Exam Notes

- **RIP** is a distance-vector protocol with hop count as the metric; maximum usable hop count is 15 (16 means unreachable).
- **OSPF** is a link-state protocol; it uses Dijkstra and areas to limit LSA flooding scope.
- **BGP** is an inter-AS path-vector protocol; route selection can depend on local preference, AS-path length, and policy, not purely on cost.
- **Count-to-infinity** is the classic distance-vector failure mode; split horizon and poison reverse mitigate but do not eliminate it.
- When asked "which algorithm does OSPF use?" answer Dijkstra (link-state). When asked "which algorithm does RIP use?" answer Bellman-Ford/distance-vector.
- A 408 graph question may ask you to run Dijkstra by hand: maintain a `dist` array and a set of finalized nodes, repeatedly picking the minimum tentative node.
