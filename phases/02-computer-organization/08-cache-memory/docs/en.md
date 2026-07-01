# Cache Memory

> Cache is the bridge between a fast CPU and a slow main memory; the art is deciding which blocks to keep close and how to find them quickly.

**Type:** Build
**Languages:** Python
**Prerequisites:** 07-memory-hierarchy
**Time:** ~55 minutes

## Learning Objectives

- Explain temporal and spatial locality and why caches exploit both.
- Split a memory address into tag, index, and offset for a given cache organization.
- Contrast direct-mapped, fully associative, and set-associative caches.
- Simulate read and write operations with write-back and write-through policies.
- Calculate hit rate, miss rate, and Average Memory Access Time (AMAT).
- Recognize common 408 cache exam patterns and traps.

## The Problem

A modern CPU runs at gigahertz, but DRAM access times are measured in tens or hundreds of nanoseconds. If the processor had to wait for main memory on every load or store, most of its cycles would be wasted. The solution is to insert a small, fast memory between the CPU and main memory that holds the data most likely to be reused.

The key question is not whether to cache, but how to organize the cache so that lookups are fast, misses are rare, and updates stay consistent.

## Concept

### Locality

Programs tend to access memory in predictable patterns:

- **Temporal locality:** an address accessed once is likely to be accessed again soon.
- **Spatial locality:** an address accessed once is likely to be near other soon-to-be-accessed addresses.

Caches exploit temporal locality by keeping recently used blocks, and spatial locality by fetching entire blocks (not single bytes) from memory.

### Address breakdown

A physical address is divided into three fields:

```text
| tag | index | block offset |
```

- **Block offset:** selects the byte within a cache block. If blocks are $B$ bytes, the offset uses $\log_2 B$ bits.
- **Index:** selects which cache set (or line) to check. If there are $S$ sets, the index uses $\log_2 S$ bits.
- **Tag:** the remaining high-order bits identify which memory block is currently stored.

### Mapping strategies

| Strategy | How it works | Trade-off |
|----------|--------------|-----------|
| Direct mapped | Each memory block maps to exactly one cache line. | Fast lookup, but conflict misses when two blocks alias. |
| Fully associative | A block can go anywhere in the cache. | No conflict misses, but expensive parallel tag search. |
| Set associative | Each block maps to one set but can occupy any line within that set. | Balances lookup cost and conflict behavior. |

In a **$k$-way set-associative** cache with $N$ total blocks, there are $N / k$ sets.

```mermaid
flowchart LR
    subgraph "Direct mapped"
        D0["index 0"] --> L0["line 0"]
        D1["index 1"] --> L1["line 1"]
    end
    subgraph "Fully associative"
        FA["any block"] --> A0["line 0"]
        FA --> A1["line 1"]
        FA --> A2["line 2"]
    end
    subgraph "2-way set associative"
        S0["set 0"] --> B0["line 0"]
        S0 --> B1["line 1"]
        S1["set 1"] --> B2["line 2"]
        S1 --> B3["line 3"]
    end
```

### Write policies

- **Write-through:** every write updates both cache and main memory. Simple but slow.
- **Write-back:** writes update only the cache; main memory is updated when the block is replaced. Each line needs a **dirty bit**.

On a write miss, the cache may use **write-allocate** (load the block into cache) or **no-write-allocate** (write directly to memory).

### Performance

```text
AMAT = hit_time + miss_rate × miss_penalty
```

A small change in miss rate can dominate performance because miss penalty is much larger than hit time.

## Build It

Open `code/main.py`. It implements three cache simulators from scratch:

- `DirectMappedCache`: one line per set, indexed directly by address.
- `FullyAssociativeCache`: a single set containing every line.
- `SetAssociativeCache`: $k$ lines per set with LRU replacement.

Each simulator supports `read(address)` and `write(address, value)` and tracks hits, misses, and (for write-back) dirty writebacks.

Key implementation details to study:

- `CacheLine` stores tag, data, valid bit, and dirty bit.
- `_split_address` extracts tag, index, and offset using bit masks.
- LRU is tracked with an integer counter; the line with the smallest "last used" value is evicted.
- Writes use write-back with write-allocate by default.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/08-cache-memory/code
python3 main.py
```

The demo runs the same address sequence through direct-mapped, fully associative, and 2-way set-associative caches so you can compare hit rates.

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try changing the block size, cache capacity, or associativity and observe how the hit rate changes. A loop that repeatedly accesses the same small array will show the power of temporal locality.

## Complexity Analysis

For a cache with $N$ blocks organized as $k$-way set associative:

- Number of sets: $N / k$
- Tag/index/offset split: $\log_2 B$ bits for offset, $\log_2(N/k)$ bits for index, the rest for tag.
- Lookup: $O(k)$ tag comparisons (or $O(1)$ in hardware with parallel comparators).
- Hit time is roughly independent of associativity in hardware; in the simulator it grows linearly with $k$.

## Exam Notes

- Direct-mapped conflict misses disappear when the cache is fully associative or when the conflicting addresses fall into different sets.
- Capacity misses occur even in fully associative caches when the working set exceeds the cache size.
- Compulsory misses happen on the first access to a block; prefetching can reduce them.
- AMAT questions often give you hit time, miss rate, and miss penalty; watch whether the penalty includes the cost of writing back a dirty block.
- In a write-back cache, replacing a dirty block costs an extra memory write.
- 408 diagrams may ask you to fill in tag, index, and offset bit widths; compute from block size and number of sets.
