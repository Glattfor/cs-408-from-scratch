# Memory Management Cheat Sheet

## Address translation

| Scheme      | Logical address                 | Physical address                     | Check / split                              |
|-------------|---------------------------------|--------------------------------------|--------------------------------------------|
| Contiguous  | offset inside allocated block   | `base + offset`                      | offset < block size                        |
| Segmentation| `(segment, offset)`             | `segment_base + offset`              | `0 <= offset < limit`                      |
| Paging      | `(page number, offset)`         | `frame * page_size + offset`         | `page = addr // page_size`, `offset = addr % page_size` |

## Paging bit split

For page size `2^k` and logical address space `2^m`:

- Offset bits = `k`
- Page-number bits = `m - k`
- Number of page-table entries = `2^(m-k)`

## Placement policies for contiguous allocation

| Policy      | Scan rule                         | Fragmentation tendency                          |
|-------------|-----------------------------------|-------------------------------------------------|
| First-fit   | first hole `>=` request           | fast; small holes accumulate near start         |
| Best-fit    | smallest hole `>=` request        | preserves large holes; creates tiny leftovers   |
| Worst-fit   | largest hole                      | leaves bigger remainders; fragments largest hole|

## TLB vs page fault

- **TLB hit:** translation in cache → fast, no extra memory read.
- **TLB miss:** read page table in memory, then retry; update TLB.
- **Page fault:** page not resident → OS interrupt + disk I/O.

A TLB miss can still be followed by a page fault if the page table entry shows the page is not in memory.

## Fragmentation

- **External fragmentation:** free memory is scattered in non-contiguous holes. Suffered by contiguous allocation and segmentation.
- **Internal fragmentation:** allocated block is larger than requested; unused bytes are inside the allocation. Suffered by paging (last page).

## 408 exam traps

- Offset `== limit` in segmentation is **out of bounds** (use strict `<`).
- Page size must be a power of two in textbook formulations so bit masks work.
- `TLB miss != page fault`; misses add a memory reference, faults add disk latency.
- Best-fit does **not** necessarily produce the least fragmentation overall; it often creates unusably small holes.
- A page table for `m` logical bits and page size `2^k` has `2^(m-k)` entries, independent of physical memory size.
