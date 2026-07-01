"""
File Systems — FAT and inode-based file system simulations.

Lesson docs: phases/03-operating-systems/08-file-systems/docs/en.md
"""

from __future__ import annotations

from typing import Any


# FAT entry constants
FREE = -1
EOF = -2
BAD = -3


class Bitmap:
    """A simple free-space bitmap: one bit per disk block."""

    def __init__(self, num_blocks: int) -> None:
        self.num_blocks = num_blocks
        self.bits = bytearray((num_blocks + 7) // 8)

    def is_free(self, block: int) -> bool:
        byte, bit = divmod(block, 8)
        return not (self.bits[byte] >> bit) & 1

    def set_used(self, block: int) -> None:
        byte, bit = divmod(block, 8)
        self.bits[byte] |= 1 << bit

    def set_free(self, block: int) -> None:
        byte, bit = divmod(block, 8)
        self.bits[byte] &= ~(1 << bit)

    def find_free(self) -> int | None:
        for i in range(self.num_blocks):
            if self.is_free(i):
                return i
        return None

    def free_count(self) -> int:
        return sum(1 for i in range(self.num_blocks) if self.is_free(i))


class FATFileSystem:
    """A simulated FAT-style file system.

    Each file is described by a directory entry (start block + byte size).
    The FAT table chains the data blocks together.
    """

    def __init__(self, num_blocks: int, block_size: int = 8) -> None:
        self.block_size = block_size
        self.data: list[bytes | None] = [None] * num_blocks
        self.fat: list[int] = [FREE] * num_blocks
        self.bitmap = Bitmap(num_blocks)
        self.dir: dict[str, tuple[int, int]] = {}  # name -> (start_block, size)

    def _allocate_chain(self, n: int) -> list[int]:
        """Allocate n contiguous-in-FAT data blocks, returning the chain."""
        blocks: list[int] = []
        for _ in range(n):
            b = self.bitmap.find_free()
            if b is None:
                # Rollback so the file system stays consistent.
                for allocated in blocks:
                    self.bitmap.set_free(allocated)
                    self.fat[allocated] = FREE
                raise MemoryError("no free blocks")
            self.bitmap.set_used(b)
            self.fat[b] = EOF
            if blocks:
                self.fat[blocks[-1]] = b
            blocks.append(b)
        return blocks

    def write(self, name: str, data: bytes) -> None:
        if name in self.dir:
            self.delete(name)
        if not data:
            self.dir[name] = (-1, 0)
            return
        nblocks = (len(data) + self.block_size - 1) // self.block_size
        blocks = self._allocate_chain(nblocks)
        for i, b in enumerate(blocks):
            start = i * self.block_size
            end = min(start + self.block_size, len(data))
            self.data[b] = data[start:end]
        self.dir[name] = (blocks[0], len(data))

    def read(self, name: str) -> bytes:
        if name not in self.dir:
            raise FileNotFoundError(name)
        start_block, size = self.dir[name]
        if size == 0:
            return b""
        result = bytearray()
        remaining = size
        b = start_block
        while b != EOF:
            chunk = self.data[b]
            if chunk is None:
                raise RuntimeError("corrupt FAT chain")
            take = min(len(chunk), remaining)
            result.extend(chunk[:take])
            remaining -= take
            b = self.fat[b]
        return bytes(result)

    def delete(self, name: str) -> None:
        if name not in self.dir:
            raise FileNotFoundError(name)
        start_block, _ = self.dir[name]
        del self.dir[name]
        if start_block == -1:
            return
        b = start_block
        while b != EOF:
            next_b = self.fat[b]
            self.data[b] = None
            self.fat[b] = FREE
            self.bitmap.set_free(b)
            b = next_b

    def listdir(self) -> dict[str, tuple[int, int]]:
        return dict(self.dir)


class Inode:
    """A tiny inode with direct blocks and one single-indirect block.

    Block pointers are stored as single bytes, so this demo only supports
    256 disk blocks.  The indirect block is itself a data block filled with
    one-byte pointers to further data blocks.
    """

    DIRECT_BLOCKS = 6
    INDIRECT_INDEX = DIRECT_BLOCKS  # index 6 is the indirect pointer
    POINTER_COUNT = DIRECT_BLOCKS + 1

    def __init__(self) -> None:
        self.size = 0
        self.blocks: list[int | None] = [None] * self.POINTER_COUNT

    def _block_for_offset(self, fs: InodeFileSystem, offset: int) -> int | None:
        """Return the data block number holding logical block `offset`."""
        if offset < self.DIRECT_BLOCKS:
            return self.blocks[offset]
        indirect = self.blocks[self.INDIRECT_INDEX]
        if indirect is None:
            return None
        pos = offset - self.DIRECT_BLOCKS
        block_data = fs.data[indirect]
        if block_data is None or pos >= len(block_data):
            return None
        return block_data[pos]

    def _set_block(self, fs: InodeFileSystem, offset: int, block: int) -> None:
        if offset < self.DIRECT_BLOCKS:
            self.blocks[offset] = block
            return
        indirect = self.blocks[self.INDIRECT_INDEX]
        if indirect is None:
            raise RuntimeError("indirect block not allocated")
        pos = offset - self.DIRECT_BLOCKS
        data = bytearray(fs.data[indirect] or bytes(fs.block_size))
        data[pos] = block
        fs.data[indirect] = bytes(data)

    def data_block_indices(self, fs: InodeFileSystem) -> list[int | None]:
        nblocks = (self.size + fs.block_size - 1) // fs.block_size
        return [self._block_for_offset(fs, i) for i in range(nblocks)]


class InodeFileSystem:
    """A simulated inode-based file system with direct + single-indirect blocks."""

    def __init__(self, num_blocks: int, block_size: int = 8) -> None:
        self.block_size = block_size
        self.data: list[bytes | None] = [None] * num_blocks
        self.bitmap = Bitmap(num_blocks)
        self.inodes: list[Inode | None] = []
        self.free_inodes: list[int] = []
        self.dir: dict[str, int] = {}  # name -> inode number

    def _alloc_block(self) -> int:
        b = self.bitmap.find_free()
        if b is None:
            raise MemoryError("no free blocks")
        self.bitmap.set_used(b)
        self.data[b] = bytes(self.block_size)
        return b

    def _free_block(self, b: int) -> None:
        self.data[b] = None
        self.bitmap.set_free(b)

    def _alloc_inode(self) -> int:
        if self.free_inodes:
            n = self.free_inodes.pop()
            self.inodes[n] = Inode()
            return n
        n = len(self.inodes)
        self.inodes.append(Inode())
        return n

    def _free_inode(self, n: int) -> None:
        self.inodes[n] = None
        self.free_inodes.append(n)

    def write(self, name: str, data: bytes) -> None:
        if name in self.dir:
            self.delete(name)
        inode_n = self._alloc_inode()
        inode = self.inodes[inode_n]
        assert inode is not None
        inode.size = len(data)
        if not data:
            self.dir[name] = inode_n
            return
        nblocks = (len(data) + self.block_size - 1) // self.block_size
        max_indirect = self.block_size
        max_blocks = Inode.DIRECT_BLOCKS + max_indirect
        if nblocks > max_blocks:
            raise MemoryError("file too large for this inode")
        if nblocks > Inode.DIRECT_BLOCKS:
            inode.blocks[Inode.INDIRECT_INDEX] = self._alloc_block()
        for i in range(nblocks):
            b = self._alloc_block()
            start = i * self.block_size
            end = min(start + self.block_size, len(data))
            self.data[b] = data[start:end]
            inode._set_block(self, i, b)
        self.dir[name] = inode_n

    def read(self, name: str) -> bytes:
        if name not in self.dir:
            raise FileNotFoundError(name)
        inode = self.inodes[self.dir[name]]
        assert inode is not None
        if inode.size == 0:
            return b""
        result = bytearray()
        for offset in range((inode.size + self.block_size - 1) // self.block_size):
            b = inode._block_for_offset(self, offset)
            if b is None:
                raise RuntimeError("corrupt inode")
            chunk = self.data[b]
            if chunk is None:
                raise RuntimeError("corrupt inode data")
            take = min(len(chunk), inode.size - len(result))
            result.extend(chunk[:take])
        return bytes(result)

    def delete(self, name: str) -> None:
        if name not in self.dir:
            raise FileNotFoundError(name)
        inode_n = self.dir.pop(name)
        inode = self.inodes[inode_n]
        assert inode is not None
        for b in inode.data_block_indices(self):
            if b is not None:
                self._free_block(b)
        indirect = inode.blocks[Inode.INDIRECT_INDEX]
        if indirect is not None:
            self._free_block(indirect)
        self._free_inode(inode_n)

    def listdir(self) -> dict[str, int]:
        return dict(self.dir)


def _demo() -> None:
    print("=== FAT file system demo ===")
    fat_fs = FATFileSystem(num_blocks=16, block_size=8)
    fat_fs.write("hello.txt", b"Hello, 408!")
    fat_fs.write("long.txt", b"This file spans multiple blocks on a FAT disk.")
    print(f"directory: {fat_fs.listdir()}")
    print(f"hello.txt -> {fat_fs.read('hello.txt')!r}")
    print(f"long.txt  -> {fat_fs.read('long.txt')!r}")
    print(f"FAT state: {fat_fs.fat}")
    print(f"free blocks: {fat_fs.bitmap.free_count()}")
    fat_fs.delete("hello.txt")
    print(f"after delete hello.txt, free blocks: {fat_fs.bitmap.free_count()}")

    print("\n=== inode file system demo ===")
    inode_fs = InodeFileSystem(num_blocks=32, block_size=8)
    # Write a file small enough for direct blocks.
    inode_fs.write("small.txt", b"tiny")
    # Write a file that needs the indirect block.
    inode_fs.write("big.txt", b"A" * 60)
    print(f"directory: {inode_fs.listdir()}")
    print(f"small.txt -> {inode_fs.read('small.txt')!r}")
    print(f"big.txt length -> {len(inode_fs.read('big.txt'))}")
    big_inode = inode_fs.inodes[inode_fs.dir["big.txt"]]
    assert big_inode is not None
    print(f"big.txt direct blocks: {big_inode.blocks[:Inode.DIRECT_BLOCKS]}")
    print(f"big.txt indirect block: {big_inode.blocks[Inode.INDIRECT_INDEX]}")
    print(f"free blocks: {inode_fs.bitmap.free_count()}")

    print("\n=== Comparison ===")
    print("FAT keeps all block pointers in one central table; directory entries")
    print("only store the start block and file size.  Inodes keep per-file")
    print("pointers, so random access does not need to chase a linked chain.")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
