"""Tests for FAT and inode-based file system simulations."""

import unittest

from main import (
    BAD,
    EOF,
    FREE,
    Bitmap,
    FATFileSystem,
    Inode,
    InodeFileSystem,
)


class TestBitmap(unittest.TestCase):
    def test_set_used_and_free(self) -> None:
        bm = Bitmap(10)
        self.assertTrue(bm.is_free(3))
        bm.set_used(3)
        self.assertFalse(bm.is_free(3))
        bm.set_free(3)
        self.assertTrue(bm.is_free(3))

    def test_find_free(self) -> None:
        bm = Bitmap(5)
        self.assertEqual(bm.find_free(), 0)
        for i in range(5):
            bm.set_used(i)
        self.assertIsNone(bm.find_free())


class TestFATFileSystem(unittest.TestCase):
    def test_write_and_read_small_file(self) -> None:
        fs = FATFileSystem(num_blocks=8, block_size=8)
        fs.write("a.txt", b"hello")
        self.assertEqual(fs.read("a.txt"), b"hello")

    def test_write_and_read_multiblock_file(self) -> None:
        fs = FATFileSystem(num_blocks=8, block_size=4)
        data = b"abcdefghij"
        fs.write("b.txt", data)
        self.assertEqual(fs.read("b.txt"), data)
        self.assertEqual(fs.fat[0], 1)
        self.assertEqual(fs.fat[1], 2)
        self.assertEqual(fs.fat[2], EOF)

    def test_overwrite_releases_old_blocks(self) -> None:
        fs = FATFileSystem(num_blocks=8, block_size=4)
        fs.write("c.txt", b"abcdefghij")
        used_before = fs.bitmap.free_count()
        fs.write("c.txt", b"x")
        used_after = fs.bitmap.free_count()
        self.assertEqual(fs.read("c.txt"), b"x")
        self.assertGreater(used_after, used_before)

    def test_delete_frees_blocks(self) -> None:
        fs = FATFileSystem(num_blocks=8, block_size=4)
        fs.write("d.txt", b"abcdefghij")
        free_before = fs.bitmap.free_count()
        fs.delete("d.txt")
        free_after = fs.bitmap.free_count()
        self.assertGreater(free_after, free_before)
        with self.assertRaises(FileNotFoundError):
            fs.read("d.txt")

    def test_empty_file(self) -> None:
        fs = FATFileSystem(num_blocks=4, block_size=4)
        fs.write("empty.txt", b"")
        self.assertEqual(fs.read("empty.txt"), b"")

    def test_read_missing_file(self) -> None:
        fs = FATFileSystem(num_blocks=4, block_size=4)
        with self.assertRaises(FileNotFoundError):
            fs.read("missing.txt")

    def test_no_space(self) -> None:
        fs = FATFileSystem(num_blocks=2, block_size=2)
        with self.assertRaises(MemoryError):
            fs.write("huge.txt", b"way too much data")


class TestInodeFileSystem(unittest.TestCase):
    def test_write_and_read_direct_blocks(self) -> None:
        fs = InodeFileSystem(num_blocks=16, block_size=8)
        fs.write("direct.txt", b"hello")
        self.assertEqual(fs.read("direct.txt"), b"hello")

    def test_write_and_read_indirect_blocks(self) -> None:
        fs = InodeFileSystem(num_blocks=32, block_size=8)
        # 60 bytes needs 8 data blocks (> 6 direct), so indirect block is used.
        data = b"A" * 60
        fs.write("indirect.txt", data)
        self.assertEqual(fs.read("indirect.txt"), data)
        inode = fs.inodes[fs.dir["indirect.txt"]]
        assert inode is not None
        self.assertIsNotNone(inode.blocks[Inode.INDIRECT_INDEX])

    def test_delete_releases_inode_and_blocks(self) -> None:
        fs = InodeFileSystem(num_blocks=16, block_size=4)
        fs.write("del.txt", b"abcdefghij")
        free_before = fs.bitmap.free_count()
        inode_n = fs.dir["del.txt"]
        fs.delete("del.txt")
        free_after = fs.bitmap.free_count()
        self.assertGreater(free_after, free_before)
        self.assertIsNone(fs.inodes[inode_n])
        with self.assertRaises(FileNotFoundError):
            fs.read("del.txt")

    def test_inode_reuse(self) -> None:
        fs = InodeFileSystem(num_blocks=8, block_size=4)
        fs.write("reuse.txt", b"data")
        inode_n = fs.dir["reuse.txt"]
        fs.delete("reuse.txt")
        fs.write("new.txt", b"more")
        self.assertEqual(inode_n, fs.dir["new.txt"])

    def test_read_missing_file(self) -> None:
        fs = InodeFileSystem(num_blocks=8, block_size=4)
        with self.assertRaises(FileNotFoundError):
            fs.read("missing.txt")

    def test_file_too_large(self) -> None:
        fs = InodeFileSystem(num_blocks=64, block_size=4)
        # Max blocks = 6 direct + 4 indirect = 10 blocks -> 40 bytes
        with self.assertRaises(MemoryError):
            fs.write("big.txt", b"X" * 100)


if __name__ == "__main__":
    unittest.main()
