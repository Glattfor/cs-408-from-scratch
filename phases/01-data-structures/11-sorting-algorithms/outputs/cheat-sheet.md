# Sorting Algorithms Cheat Sheet

## Comparison Sorts

| Algorithm      | Best       | Average    | Worst      | Space   | Stable | Notes |
|----------------|------------|------------|------------|---------|--------|-------|
| Insertion sort | O(n)       | O(n²)      | O(n²)      | O(1)    | Yes    | Great for small or nearly sorted data. |
| Merge sort     | O(n log n) | O(n log n) | O(n log n) | O(n)    | Yes    | Predictable; needs extra memory. |
| Quick sort     | O(n log n) | O(n log n) | O(n²)      | O(log n)| No     | Fastest in practice; watch pivot choice. |
| Heap sort      | O(n log n) | O(n log n) | O(n log n) | O(1)    | No     | In-place guaranteed O(n log n). |

## Quick Stability Rules

- **Stable:** insertion sort, merge sort, counting sort, radix sort (careful implementation), bubble sort.
- **Unstable:** quick sort, heap sort, selection sort.

## Non-Comparison Sorts

| Algorithm     | Time   | Space  | Stable | Notes |
|---------------|--------|--------|--------|-------|
| Counting sort | O(n+k) | O(k)   | Yes    | Keys are integers in range [0, k]. |
| Radix sort    | O(d(n+k))| O(n+k)| Yes   | d digits, k digit values. |

## Exam Patterns

- Already sorted → insertion sort is O(n).
- Memory constrained → heap sort.
- Stable required + log time → merge sort.
- Worst case must be avoided → randomize quick sort or use merge/heap sort.
