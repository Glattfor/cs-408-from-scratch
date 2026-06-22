"""Tests for arrays and linked lists implementations."""

import unittest

from main import DynamicArray, SinglyLinkedList, DoublyLinkedList


class TestDynamicArray(unittest.TestCase):
    def test_append_and_get(self) -> None:
        arr = DynamicArray()
        for i in range(10):
            arr.append(i)
        self.assertEqual(len(arr), 10)
        for i in range(10):
            self.assertEqual(arr.get(i), i)

    def test_insert_and_pop(self) -> None:
        arr = DynamicArray()
        arr.append(1)
        arr.append(3)
        arr.insert(1, 2)
        self.assertEqual(list(arr), [1, 2, 3])
        self.assertEqual(arr.pop(), 3)
        self.assertEqual(arr.pop(0), 1)
        self.assertEqual(list(arr), [2])

    def test_dynamic_resizing(self) -> None:
        arr = DynamicArray()
        initial = arr.capacity()
        for i in range(initial + 1):
            arr.append(i)
        self.assertGreater(arr.capacity(), initial)
        for _ in range(len(arr)):
            arr.pop()
        self.assertEqual(arr.capacity(), initial)

    def test_out_of_range_errors(self) -> None:
        arr = DynamicArray()
        with self.assertRaises(IndexError):
            arr.get(0)
        arr.append(1)
        with self.assertRaises(IndexError):
            arr.get(1)
        with self.assertRaises(IndexError):
            arr.insert(5, 0)
        with self.assertRaises(IndexError):
            arr.pop(5)

    def test_set(self) -> None:
        arr = DynamicArray()
        arr.append(0)
        arr.set(0, 100)
        self.assertEqual(arr.get(0), 100)


class TestSinglyLinkedList(unittest.TestCase):
    def test_prepend_append(self) -> None:
        sll = SinglyLinkedList()
        sll.append(2)
        sll.append(3)
        sll.prepend(1)
        self.assertEqual(list(sll), [1, 2, 3])

    def test_insert_and_pop(self) -> None:
        sll = SinglyLinkedList()
        sll.append(1)
        sll.append(3)
        sll.insert(1, 2)
        self.assertEqual(list(sll), [1, 2, 3])
        self.assertEqual(sll.pop(1), 2)
        self.assertEqual(list(sll), [1, 3])

    def test_find(self) -> None:
        sll = SinglyLinkedList()
        sll.append(10)
        sll.append(20)
        self.assertEqual(sll.find(20), 1)
        self.assertEqual(sll.find(30), -1)

    def test_pop_empty_and_out_of_range(self) -> None:
        sll = SinglyLinkedList()
        with self.assertRaises(IndexError):
            sll.pop()
        sll.append(1)
        with self.assertRaises(IndexError):
            sll.pop(5)

    def test_insert_at_tail(self) -> None:
        sll = SinglyLinkedList()
        sll.append(1)
        sll.insert(1, 2)
        self.assertEqual(list(sll), [1, 2])


class TestDoublyLinkedList(unittest.TestCase):
    def test_prepend_append(self) -> None:
        dll = DoublyLinkedList()
        dll.append(2)
        dll.append(3)
        dll.prepend(1)
        self.assertEqual(list(dll), [1, 2, 3])

    def test_insert_and_pop(self) -> None:
        dll = DoublyLinkedList()
        dll.append(1)
        dll.append(3)
        dll.insert(1, 2)
        self.assertEqual(list(dll), [1, 2, 3])
        self.assertEqual(dll.pop(), 3)
        self.assertEqual(list(dll), [1, 2])

    def test_pop_head_and_tail(self) -> None:
        dll = DoublyLinkedList()
        dll.append(1)
        dll.append(2)
        dll.append(3)
        self.assertEqual(dll.pop(0), 1)
        self.assertEqual(dll.pop(-1), 3)
        self.assertEqual(list(dll), [2])

    def test_pop_empty_and_out_of_range(self) -> None:
        dll = DoublyLinkedList()
        with self.assertRaises(IndexError):
            dll.pop()
        dll.append(1)
        with self.assertRaises(IndexError):
            dll.pop(5)

    def test_links_maintained(self) -> None:
        dll = DoublyLinkedList()
        for i in range(5):
            dll.append(i)
        dll.pop(2)
        # Verify list still iterates correctly from both ends implicitly.
        self.assertEqual(list(dll), [0, 1, 3, 4])
        dll.pop(0)
        dll.pop(-1)
        self.assertEqual(list(dll), [1, 3])


if __name__ == "__main__":
    unittest.main()
