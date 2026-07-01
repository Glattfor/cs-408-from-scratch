# File Systems Cheat Sheet

## Core structures

| Structure | Stores | Exam tip |
|---|---|---|
| Directory entry | Name → FCB/inode number | Does **not** contain file size |
| FCB / inode | Size, permissions, block pointers | Does **not** contain the file name |
| FAT | One next-block pointer per disk block | Central table; easy to traverse |
| Bitmap | One bit per disk block | `N` blocks need `N / 8` bytes |

## Allocation strategies

| Strategy | Random access | Fragmentation | Metadata |
|---|---|---|---|
| Contiguous | O(1) | External | Start + length |
| Linked list | O(n / B) | None | Pointer per block |
| FAT | O(n / B) | None | FAT table of size O(N_blocks) |
| Indexed (inode) | O(1)–O(3) | None | Direct + indirect pointers |

`B` = block size; `n` = byte offset; `N_blocks` = total disk blocks.

## Inode capacity formula

For an inode with `D` direct pointers and one single-indirect pointer, with `B`-byte blocks and `P`-byte pointers:

```text
max_direct_size  = D * B
pointers_per_block = B / P
max_indirect_size = pointers_per_block * B
max_file_size = D * B + (B / P) * B
```

Watch for the **+1 byte** trap: a file of size `D * B + 1` already needs the indirect block.

## FAT traversal

To read byte `n` of a file starting at block `s` with block size `B`:

1. Logical block index = `n // B`.
2. Follow `FAT[s]` `index` times.
3. Byte inside block = `n % B`.

The directory entry only gives `s` and total size; you cannot jump directly.

## Bitmap size

```text
blocks_on_disk = disk_size / block_size
bitmap_bytes   = blocks_on_disk / 8
```

Round up both divisions in real systems.

## 408 traps

- **Inode vs directory:** Names live in directories; sizes and pointers live in inodes/FCBs.
- **Off-by-one:** `D * B` bytes fit in direct blocks; `D * B + 1` needs indirect.
- **Pointer width matters:** A 4-byte pointer in a 1 KB block gives 256 indirect pointers, not 1024.
- **Free-space method:** A bitmap uses `N / 8` bytes, not `N` bytes.
- **FAT memory:** The whole FAT is typically loaded into memory, so its size is proportional to disk blocks, not file count.
