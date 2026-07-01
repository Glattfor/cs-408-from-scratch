# Memory Hierarchy Cheat Sheet

## The pyramid (fast → slow, small → large, expensive → cheap)

| Level | Typical access time | Typical capacity | Managed by |
|-------|--------------------|------------------|------------|
| Registers | 1 cycle | < 1 KB | Compiler / programmer |
| L1 cache | 2–4 cycles | 32–64 KB | Hardware |
| L2 cache | 10–20 cycles | 256 KB–1 MB | Hardware |
| L3 cache | 30–50 cycles | 4–64 MB | Hardware |
| RAM | 100–300 cycles | 8–128 GB | OS + hardware |
| Disk/SSD | 10⁵–10⁷ cycles | 256 GB–several TB | OS / user |

## Key definitions

- **Hit:** requested data is found in the current level.
- **Miss:** requested data is not found; search continues downward.
- **Hit rate:** `hits / accesses`.
- **Miss rate:** `1 - hit_rate` = `misses / accesses`.

## AMAT

Recursive form for a cache backed by a slower memory:

```text
AMAT = T_hit + miss_rate * T_miss
```

For a two-level cache system:

```text
AMAT = T_L1 + (1 - h_1) * (T_L2 + (1 - h_2) * T_RAM)
```

For `n` levels, keep nesting the term for the level below.

## Locality

| Type | Pattern | Example |
|------|---------|---------|
| Temporal | Same address reused soon | Loop counter, reused variable |
| Spatial | Nearby addresses accessed soon | Sequential array traversal |

## Miss types

| Type | Cause | Fix / note |
|------|-------|------------|
| Compulsory | First access to a block | Prefetching can help |
| Capacity | Working set > cache size | Larger cache or smaller working set |
| Conflict | Two blocks map to same set | Higher associativity (next lesson) |

## 408 exam traps

- Hit rates are **conditional** at lower levels: `h_2` is measured among requests that missed L1.
- Do not add RAM time twice. AMAT already includes the final backing-store term.
- Convert all times to the same unit before adding.
- A cache moves **blocks**, not individual bytes. Spatial locality within a block is free.
- Registers are above L1 in the pyramid: fastest, smallest, not a cache in the usual sense.
