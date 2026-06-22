# Graph Representations Cheat Sheet

## Pick the right representation

| Situation | Best choice |
|---|---|
| Dense graph or frequent `has_edge(u, v)` | Adjacency matrix |
| Sparse graph or traversal-heavy code | Adjacency list |
| Edge sorting / Kruskal / union–find | Edge list |

## Shape of each representation

### Adjacency matrix

```text
     0   1   2
   +---+---+---+
 0 | 0 | W | W |
   +---+---+---+
 1 | 0 | 0 | W |
   +---+---+---+
 2 | 0 | 0 | 0 |
   +---+---+---+
```

- `M[i][j] = weight` if edge i → j exists; `None` or `0` otherwise.
- Undirected graphs have symmetric matrices.

### Adjacency list

```python
{0: [(1, w), (2, w)], 1: [(2, w)], 2: []}
```

- Each vertex maps to a list of `(neighbor, weight)` pairs.
- Undirected graphs store each edge twice.

### Edge list

```python
[(0, 1, w), (0, 2, w), (1, 2, w)]
```

- Simple list of `(u, v, weight)` tuples.
- Undirected graphs often store both `(u, v)` and `(v, u)` for symmetry.

## Complexity

| Operation | Matrix | List | Edge list |
|---|---|---|---|
| Space | O(V²) | O(V + E) | O(E) |
| Add vertex | O(V²) | O(1) | O(1) |
| Add edge | O(1) | O(1) | O(1) |
| Check edge | O(1) | O(deg(u)) | O(E) |
| List neighbors | O(V) | O(deg(u)) | O(E) |
| Iterate all edges | O(V²) | O(V + E) | O(E) |

## Exam traps

- Counting edges in an undirected adjacency list: every edge appears twice.
- Converting matrix → list: scan the whole matrix (O(V²)).
- Weighted graphs store the weight; unweighted graphs store `1` or `True`.
