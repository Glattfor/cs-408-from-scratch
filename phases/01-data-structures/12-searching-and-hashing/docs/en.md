# Searching and Hashing

> Turn a pile of keys into an address book: search unordered and ordered data, then build hash tables that recover values in expected constant time.

**Type:** Build
**Languages:** Python
**Prerequisites:** 11-sorting-algorithms
**Time:** ~50 minutes

## Learning Objectives
- Implement linear search and both iterative and recursive binary search from scratch.
- Analyze worst-, average-, and best-case time complexity for each search strategy.
- Build hash tables using separate chaining and open addressing with linear probing.
- Resolve collisions by chaining and by tombstone-based deletion in open addressing.
- Connect search and hashing patterns to common 408 exam questions.

## The Problem

Imagine looking up a student record by ID. If the records are in a random pile, you have to check each one. If they are sorted, you can open the book in the middle and discard half of the remaining pages. If you have a good address system, you can walk directly to the right shelf — unless two students were assigned the same slot, in which case you need a backup plan.

Search and hashing are the two fundamental answers to the same question: *how fast can I find something?*

## Concept

Three strategies appear again and again:

1. **Linear search** scans every element. It needs no preprocessing and works on unsorted data.
2. **Binary search** repeatedly halves a sorted range. It is the canonical example of a `O(log n)` divide-and-conquer algorithm.
3. **Hashing** maps a key to an array index with a hash function. Collisions are resolved by either storing multiple items in the same bucket (**separate chaining**) or probing for the next empty slot (**open addressing**).

```mermaid
flowchart LR
    K["key"] --> H["hash(key) % capacity"]
    H --> B1["bucket 0"]
    H --> B2["bucket 1"]
    H --> B3["bucket 2"]
    B2 --> C["chain: (k1,v1) → (k2,v2)"]
```

A good hash function is deterministic, fast, and spreads keys uniformly. A poor one turns every key into the same index and degrades the table into a linked list.

## Build It

The implementation lives in `code/main.py` and contains four core pieces:

- `linear_search` returns the first index of a target or `-1`.
- `binary_search_iterative` and `binary_search_recursive` require a sorted sequence and return an index or `-1`.
- `HashTableChaining` stores `(key, value)` pairs in buckets; collisions extend the bucket list.
- `HashTableOpenAddressing` uses linear probing and tombstones so deletion does not break later lookups.

Both hash tables use Python's built-in `hash()` for the hash function and grow when the load factor becomes too high.

## Use It

- Use **linear search** for tiny or unsorted collections where setup cost matters more than query speed.
- Use **binary search** whenever the data is static and sorted; it is the backbone of index lookups and "find first/last satisfying" problems.
- Use **hash tables** for symbol tables, caches, frequency counts, and deduplication — anywhere average-case `O(1)` access wins.

## Complexity Analysis

| Structure / Algorithm | Average Case | Worst Case | Notes |
|-----------------------|--------------|------------|-------|
| Linear search | `O(n)` | `O(n)` | best case `O(1)` if the target is first |
| Binary search | `O(log n)` | `O(log n)` | requires sorted input |
| Hash table (chaining) | `O(1)` insert/lookup | `O(n)` | worst case: all keys collide |
| Hash table (open addressing) | `O(1)` insert/lookup | `O(n)` | load factor must stay below ~0.7 |

Space is `O(n)` for all structures above, plus bucket overhead for chaining or tombstone overhead for open addressing.

## Exam Notes

- **Binary-search loop invariant:** after each iteration, if the target exists, it lies inside the current `[low, high)` range. Stating this invariant is a common proof question.
- **Hash function requirements:** deterministic, fast to compute, and uniformly distributed. It does **not** need to be one-to-one; collisions are expected.
- **Separate chaining vs. open addressing:** chaining uses extra pointers but tolerates high load factors; open addressing is cache-friendly but requires careful deletion (tombstones) and a max load factor.
- **Worst-case hashing:** when every key hashes to the same index, lookup becomes linear. Good exam questions ask you to count probes under uniform and adversarial hashing assumptions.
