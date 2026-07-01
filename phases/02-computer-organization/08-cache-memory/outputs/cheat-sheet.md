# Cache Memory Cheat Sheet

## Address breakdown

```text
|        tag        |    index    |   offset   |
```

- `offset_bits = log2(block_size)`
- `index_bits = log2(number_of_sets)`
- `tag_bits = address_bits - index_bits - offset_bits`

## Mapping strategies

| Strategy | Placement | Lookup cost | Conflict misses |
|----------|-----------|-------------|-----------------|
| Direct mapped | One fixed line | One tag compare | Highest |
| Fully associative | Any line | All tags in parallel | None |
| k-way set associative | Any line in one set | k compares | Reduced |

For a cache with `B` bytes per block and `N` total blocks:

- Direct mapped: `sets = N`
- k-way set associative: `sets = N / k`
- Fully associative: `sets = 1`

## Locality

- **Temporal locality:** reuse of the same address soon.
- **Spatial locality:** use of nearby addresses soon.
- Caches load whole blocks to exploit spatial locality and keep recently used blocks to exploit temporal locality.

## Miss types

| Type | Cause | Fix |
|------|-------|-----|
| Compulsory | First access to a block | Prefetching, larger blocks |
| Capacity | Working set exceeds cache size | Larger cache |
| Conflict | Multiple blocks map to the same set | Higher associativity |

## Write policies

- **Write-through:** update cache and memory on every write. Memory is always consistent but bandwidth is high.
- **Write-back:** update only cache; write to memory on eviction if dirty. Needs a dirty bit per line.
- **Write-allocate:** load block into cache on write miss.
- **No-write-allocate:** write directly to memory on write miss.

## Performance

```text
AMAT = hit_time + miss_rate × miss_penalty
```

Miss penalty includes the time to fetch the block from the next level; for write-back caches it may also include writing back a dirty block.

## 408 exam traps

- Doubling associativity does not halve the miss rate; it only removes conflict misses.
- A fully associative cache still has capacity and compulsory misses.
- `index_bits` depends on the number of sets, not the total cache size.
- In a write-back cache, evicting a dirty block costs an extra write to memory.
- AMAT is dominated by `miss_rate × miss_penalty`; small reductions in miss rate matter more than tiny hit-time changes.
- Tag, index, and offset are computed from byte addresses, not word addresses.
