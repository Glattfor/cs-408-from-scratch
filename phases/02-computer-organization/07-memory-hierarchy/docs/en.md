# Memory Hierarchy

> CPUs are fast, memory is slow, and disk is glacial: the hierarchy hides latency by keeping the hottest data closest to the processor.

**Type:** Build
**Languages:** Python
**Prerequisites:** None
**Time:** ~55 minutes

## Learning Objectives

- Explain why computer systems organize storage as a speed/capacity/cost pyramid.
- Distinguish temporal locality from spatial locality and map each to code patterns.
- Compute hit rate, miss rate, and Average Memory Access Time (AMAT).
- Simulate a multi-level cache hierarchy and interpret its hit/miss behaviour.
- Recognize 408-style AMAT and locality questions and solve them without a calculator.

## The Problem

A modern CPU can execute an instruction in less than a nanosecond, but fetching a single value from main memory can take hundreds of cycles. If every memory access went straight to RAM, the processor would spend almost all of its time waiting.

The solution is to insert several faster, smaller, more expensive memories between the CPU and the slow, large, cheap backing store:

1. **Registers** hold the values the CPU is using right now.
2. **Caches** (L1, L2, often L3) hold recently used blocks.
3. **RAM** holds the working set of running programs.
4. **Disk/SSD** holds everything else.

The challenge is deciding what lives where. The answer comes from **locality**: programs tend to reuse the same data (temporal locality) and access nearby data (spatial locality) in bursts.

## Concept

### The memory pyramid

Higher levels are smaller, faster, and more expensive per byte. Lower levels are larger, slower, and cheaper.

```mermaid
flowchart BT
    subgraph "Fast, small, expensive"
        R[Registers]
    end
    subgraph "Cache levels"
        L1[L1 cache]
        L2[L2 cache]
        L3[L3 cache]
    end
    RAM[Main memory RAM]
    DISK[Disk / SSD]

    R --> L1 --> L2 --> L3 --> RAM --> DISK
```

On a memory request the hardware starts at the top. A **hit** means the data is found at the current level. A **miss** means the search continues downward, paying the access time of every level inspected plus the eventual transfer time.

### Locality

**Temporal locality:** if a location is accessed once, it is likely to be accessed again soon. Example: a loop counter or the head of a linked list walked repeatedly.

**Spatial locality:** if a location is accessed, nearby locations are likely to be accessed soon. Example: iterating through an array sequentially.

```mermaid
flowchart LR
    subgraph "Temporal locality"
        T1[addr X] --> T2[addr X] --> T3[addr X]
    end
    subgraph "Spatial locality"
        S1[addr X] --> S2[addr X+1] --> S3[addr X+2]
    end
```

### Hit rate, miss rate, and AMAT

For a single cache level:

```text
hit rate  = hits / accesses
miss rate = 1 - hit rate = misses / accesses
```

The **Average Memory Access Time** for a two-level cache system is:

```text
AMAT = T_L1 + (1 - h_1) * (T_L2 + (1 - h_2) * T_RAM)
```

where `T_x` is the access time of level `x` and `h_x` is the hit rate at that level conditional on the request reaching it. The pattern extends recursively for deeper hierarchies.

### Capacity misses

A **capacity miss** occurs when the working set is larger than the cache. Even with perfect locality, blocks must be evicted to make room. A common eviction policy is **LRU** (least recently used): the block that has gone longest without an access is replaced first.

## Build It

Open `code/main.py`. It implements:

- `MemoryLevel`: a single level with fixed capacity, access time, LRU eviction, and hit/miss counters.
- `MemoryHierarchy`: a stack of cache levels plus backing-store access times for RAM and disk.
- `access(address)`: walks the hierarchy top-down, counts hits and misses, promotes a found block into faster levels, and returns total access time.
- `amat()`: recursively applies the textbook AMAT formula to the observed hit rates.
- `locality_report(addresses)`: runs a sequence of accesses and reports total accesses, unique blocks, repeated addresses, L1 hit rate, and AMAT.

Key details to study:

- Blocks, not individual bytes, are moved between levels. The simulation uses a configurable `block_size`; sequential byte addresses in the same block exploit spatial locality.
- A hit refreshes the block's position in the LRU order, so recently used data survives longer.
- When a block is found at level `i`, it is loaded into every faster level so future accesses can hit closer to the CPU.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/07-memory-hierarchy/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try these 408-style experiments:

1. **Temporal locality:** access the same address many times and watch the L1 hit rate approach 100%.
2. **Spatial locality:** access `0, 1, 2, 3` with `block_size=4` and observe that only the first access misses.
3. **Capacity miss:** create a loop whose working set is larger than the L1 cache and watch misses rise even though the loop is perfectly sequential.
4. **AMAT estimation:** given `T_L1=1`, `T_L2=10`, `T_RAM=100`, `h_1=0.9`, `h_2=0.8`, compute AMAT by hand and compare with the simulator.

## Complexity Analysis

For the simulator itself, an access touches at most one block per hierarchy level:

| Operation        | Time        | Space       |
|------------------|-------------|-------------|
| Single access    | O(number of levels) | O(total capacity of all levels) |
| AMAT calculation | O(number of levels) | O(1) extra |
| Locality report  | O(number of accesses × levels) | O(total capacity) |

The real hardware cost is measured in nanoseconds and transistor budget, not asymptotic complexity, but the simulation shows why a small, fast cache can make a huge difference.

## Exam Notes

- **AMAT is recursive.** For a two-level cache, always expand the inner cache first: `T_L1 + (1 - h_1) * T_below_L1`, where `T_below_L1 = T_L2 + (1 - h_2) * T_RAM`.
- **Hit rates are conditional.** `h_2` is the fraction of requests that hit L2 *given that they missed L1*.
- **Locality is the key justification.** Caches work because real programs exhibit temporal and spatial locality. Without locality, caches would be useless.
- **Watch the units.** A question may give cycle counts for caches and nanoseconds for RAM; convert everything to the same unit before adding.
- **Do not double-count RAM.** AMAT includes the time to access the level that ultimately supplies the data plus the miss penalties along the way. The slowest level's access time is the final term, not an extra add-on.
- **Capacity vs compulsory misses.** The very first access to a block always misses (compulsory miss). Repeated misses after that are often capacity or conflict misses; the next lesson covers conflict misses in detail.
