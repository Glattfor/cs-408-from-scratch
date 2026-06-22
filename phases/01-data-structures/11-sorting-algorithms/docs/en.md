# Sorting Algorithms

> Order is the foundation of search, selection, and efficient data processing.

**Type:** Build
**Languages:** Python
**Prerequisites:** 10-minimum-spanning-trees
**Time:** ~50 minutes

## Learning Objectives
- Implement insertion sort, merge sort, quick sort, and heap sort from scratch.
- Compare comparison-based sorts by time complexity, space complexity, and stability.
- Identify when an unstable sort changes the relative order of equal keys.
- Explain why comparison sorts have a worst-case lower bound of Ω(n log n).
- Recognize bubble sort, selection sort, counting sort, and radix sort by their use cases.

## The Problem

A sorted sequence is easier to search, merge, and summarize. CS 408 frequently tests:

- The steps of a specific sort on a small array.
- Stability: does the sort preserve the original order of equal keys?
- Complexity trade-offs between best, average, and worst cases.
- Choosing the right algorithm for a constraint (memory limit, nearly sorted input, small integer range).

Memorizing pseudocode is fragile. Building the algorithms by hand makes the invariants obvious.

## Concept

A sorting algorithm rearranges a sequence so that every element is less than or equal to the next. The four algorithms in this lesson illustrate the major design families:

```mermaid
flowchart LR
    IS["Insertion Sort<br/>incremental"] --> MS["Merge Sort<br/>divide & conquer"]
    MS --> QS["Quick Sort<br/>partition & conquer"]
    QS --> HS["Heap Sort<br/>tree-based selection"]
```

- **Insertion sort** builds the sorted prefix one element at a time. Excellent for small or nearly sorted inputs.
- **Merge sort** splits the list in half, recursively sorts each half, and merges them. Always O(n log n) and stable.
- **Quick sort** partitions around a pivot and recurses on each side. Fast in practice but Ω(n log n) average, O(n²) worst.
- **Heap sort** uses a binary max-heap to repeatedly extract the largest element. In-place but unstable.

**Stability** matters when each element carries satellite data tied to its original position. Stable sorts keep equal keys in input order; unstable sorts may not.

## Build It

Open `code/main.py`. Each function is implemented with Python's standard library only:

- `insertion_sort(items)` — shift larger elements right and insert the current item.
- `merge_sort(items)` — recursively split and merge.
- `quick_sort(items)` — in-place Lomuto-style partition with recursion.
- `heap_sort(items)` — bottom-up heap construction followed by root extraction.

Run the file directly to see all four algorithms on the same input and a stability comparison:

```bash
python3 main.py
```

## Use It

The demo shows that insertion sort and merge sort preserve the original order of equal keys, while quick sort and heap sort may rearrange them. This is the practical definition of stability.

You can import the functions into your own scripts:

```python
from main import insertion_sort, merge_sort, quick_sort, heap_sort

data = [3, 1, 4, 1, 5, 9, 2, 6]
print(merge_sort(data))  # [1, 1, 2, 3, 4, 5, 6, 9]
```

## Complexity Analysis

| Algorithm      | Best       | Average    | Worst      | Space   | Stable |
|----------------|------------|------------|------------|---------|--------|
| Insertion sort | O(n)       | O(n²)      | O(n²)      | O(1)    | Yes    |
| Merge sort     | O(n log n) | O(n log n) | O(n log n) | O(n)    | Yes    |
| Quick sort     | O(n log n) | O(n log n) | O(n²)      | O(log n)| No     |
| Heap sort      | O(n log n) | O(n log n) | O(n log n) | O(1)    | No     |

Any comparison-based sort that uses only key comparisons requires Ω(n log n) comparisons in the worst case. Non-comparison sorts such as counting sort and radix sort beat this bound when keys are restricted integers.

## Exam Notes

- **Insertion sort** is the natural choice for small n or nearly sorted data; its best case is linear.
- **Merge sort** is predictable and stable, but uses O(n) extra space.
- **Quick sort** is usually the fastest comparison sort in practice; median-of-three or random pivots reduce the chance of O(n²).
- **Heap sort** is in-place and guarantees O(n log n), making it useful when memory is tight.
- **Bubble sort** and **selection sort** are mainly exam historical artifacts; both are O(n²) and unstable (selection) or stable but slow (bubble).
- **Counting sort** and **radix sort** run in linear time for bounded integers or fixed-length strings; they are stable when implemented carefully.

When a question asks "which sort is stable?", remember the simple rule: insertion and merge are stable; quick and heap are not.
