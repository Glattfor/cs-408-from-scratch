# File Systems

> How an operating system turns a raw disk into named files you can open, read, and write.

**Type:** Build
**Languages:** Python
**Prerequisites:** 06-memory-management, 07-virtual-memory
**Time:** ~70 minutes

## Learning Objectives

- Explain the role of the file control block (FCB) and directory entry.
- Compare contiguous, linked, indexed, and FAT file allocation strategies.
- Implement a simulated FAT file system and inode-based file system in Python.
- Trace how a free-space bitmap records available disk blocks.
- Identify 408 exam patterns involving file size, block pointers, and disk capacity.

## The Problem

A disk is just a flat array of blocks.  The operating system must answer three questions for every file:

1. **Where** are its blocks on disk?
2. **How big** is it, and what are its metadata?
3. **How** does a user find it by name?

The structures that answer these questions — the file control block, the directory, and the allocation method — are the core of any file system.  Different designs trade off sequential performance, random access, external fragmentation, and reliability.

## Concept

### File Control Block and Directory Entry

A **file control block (FCB)** is the in-memory or on-disk structure that stores everything the OS knows about a file: size, permissions, owner, timestamps, and pointers to its data blocks.  A **directory entry** maps a human-readable name to an FCB (or to an inode number, or to a starting block).  Directories are themselves files, so the same machinery stores them.

```mermaid
flowchart LR
    DE["Directory entry: name.txt → inode 5"] --> INODE["FCB / inode 5: size, permissions, block pointers"]
    INODE --> B0["data block 12"]
    INODE --> B1["data block 7"]
    INODE --> B2["data block 33"]
```

### Allocation Strategies

| Strategy | How blocks are tracked | Pros | Cons |
|---|---|---|---|
| Contiguous | Start block + length | Fast sequential and random access | External fragmentation, hard to grow |
| Linked list | Each block points to next | No external fragmentation | Poor random access, pointer space overhead |
| FAT | Central table of next-block pointers | Easy traversal, less per-block overhead | Entire FAT must be in memory |
| Indexed (inode) | Per-file index block(s) | Fast random access, no chain chasing | Index block size limits max file size |

### FAT: File Allocation Table

In a FAT file system, a single table — the FAT — lives at a known disk location.  Each entry corresponds to one data block and contains either the next block number, an end-of-file marker, or a free/bad-block marker.  Directory entries only store the start block and file size.

```mermaid
flowchart LR
    subgraph "Directory"
        D["report.txt → start 2, size 24"]
    end
    subgraph "FAT"
        F0["0: free"] --- F1["1: EOF"] --- F2["2 → 4"] --- F3["3: free"] --- F4["4 → 1"] --- F5["5: free"]
    end
    subgraph "Data blocks"
        B2["block 2"] --> B4["block 4"] --> B1["block 1"]
    end
    D --> F2
```

Because every access follows the chain, random access is slow: reading byte *n* may require chasing `n / block_size` pointers.  But the table is small and easy to cache.

### Inodes: Indexed Allocation

An **inode** stores a fixed number of direct block pointers.  When a file grows beyond that, one pointer is replaced by a pointer to an **indirect block**, which is itself a disk block filled with more data-block pointers.  Larger systems add double- and triple-indirect blocks.

```mermaid
flowchart LR
    INODE["inode"]
    D0["direct 0"] --> B0["block A"]
    D1["direct 1"] --> B1["block B"]
    D5["direct 5"] --> B5["block F"]
    IND["indirect"] --> IB["indirect block"]
    IB --> B6["block G"]
    IB --> B7["block H"]
    INODE --> D0
    INODE --> D1
    INODE --> D5
    INODE --> IND
```

With inodes, random access is fast: translate the byte offset to a logical block index, then follow at most one indirect pointer.

### Free-Space Management

A **bitmap** uses one bit per disk block.  A `0` means free and a `1` means allocated.  It is compact and easy to update when files are created or deleted.  Alternatives include linked lists of free blocks and grouping schemes, but bitmaps are the most common answer on 408 exams.

## Build It

Open `code/main.py`.  It contains three from-scratch pieces:

- `Bitmap`: a free-space bitmap with `set_used`, `set_free`, and `find_free`.
- `FATFileSystem`: a FAT-style file system with directory entries, a FAT table, and chained data blocks.
- `InodeFileSystem`: an inode-based file system with direct blocks and one single-indirect block.

Key implementation details to study:

- **Bitmap arithmetic:** converting a block number to a byte and bit index, then masking.
- **FAT chaining:** `allocate_chain` builds a linked list in the FAT and rolls back if space runs out.
- **Inode levels:** direct pointers cover small files; the indirect block extends capacity without making every inode large.
- **Consistency:** deleting a file walks every pointer and returns each block to the bitmap, and inode numbers are recycled from a free list.

## Use It

Run the demo:

```bash
cd phases/03-operating-systems/08-file-systems/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Experiment with the simulation:

- Create a file exactly the size of one block, then one byte larger, and watch the FAT chain or inode direct pointer count change.
- Delete a file and verify that `Bitmap.free_count()` returns the same value it had before the write.
- Write a file larger than the direct-block limit in `InodeFileSystem` and inspect the indirect block contents.

## Complexity Analysis

| Operation | FAT | Inode (direct) | Inode (single-indirect) |
|---|---|---|---|
| Sequential read | O(blocks) | O(blocks) | O(blocks) |
| Random access (byte n) | O(n / block_size) | O(1) | O(1) |
| Create file | O(blocks) | O(blocks) | O(blocks) |
| Delete file | O(blocks) | O(blocks) | O(blocks) |
| Metadata size | Directory: small; FAT: O(disk_blocks) | Per-inode: fixed | Per-inode: fixed + indirect block |

The dominant cost is usually disk I/O, not CPU.  FAT wins on simplicity and small metadata; inodes win when random access matters.

## Exam Notes

- **FCB vs directory entry:** The directory maps names to numbers; the FCB/inode stores metadata and block pointers.  A 408 question may ask which structure contains the file size — it is the FCB/inode, not the directory name.
- **FAT traversal:** To find block *k* of a file, start at the directory's start block and follow the FAT *k* times.  The directory entry alone is not enough.
- **Inode address translation:** For an inode with `D` direct pointers and a block size of `B` bytes, a file of size `D * B + 1` needs the indirect block.  Watch for off-by-one errors.
- **Capacity limits:** An inode with 10 direct pointers, one single-indirect pointer, and 4-byte pointers in a 4 KB block can address `10 + 1024` data blocks.  Compute total file size from the pointer width, not from the number of direct pointers alone.
- **Bitmap space:** A disk with `N` blocks needs `N / 8` bytes of bitmap.  Questions often give total disk size and block size; compute `N = disk_size / block_size` first.
- **External fragmentation:** Contiguous allocation suffers from it; linked, FAT, and indexed allocation do not.
