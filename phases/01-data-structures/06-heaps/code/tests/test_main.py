"""Tests for the heap implementation."""

import unittest

from main import BinaryHeap, PriorityQueue


class TestBinaryHeap(unittest.TestCase):
    def test_build_min_heap_peek_is_minimum(self) -> None:
        heap = BinaryHeap[int]().build([20, 8, 3, 15, 10, 1, 12])
        self.assertEqual(heap.peek(), 1)

    def test_build_max_heap_peek_is_maximum(self) -> None:
        heap = BinaryHeap[int](max_heap=True).build([20, 8, 3, 15, 10, 1, 12])
        self.assertEqual(heap.peek(), 20)

    def test_extract_returns_root_and_maintains_heap(self) -> None:
        heap = BinaryHeap[int]().build([5, 3, 8, 1, 4])
        self.assertEqual(heap.extract(), 1)
        self.assertEqual(heap.peek(), 3)
        self.assertEqual(heap.extract(), 3)
        self.assertEqual(heap.peek(), 4)

    def test_insert_maintains_min_heap_property(self) -> None:
        heap = BinaryHeap[int]()
        for value in (9, 4, 7, 1):
            heap.insert(value)
        self.assertEqual(heap.peek(), 1)
        self.assertEqual(len(heap), 4)

    def test_heap_sort_ascending_with_min_heap(self) -> None:
        values = [9, 4, 7, 1, 3, 8, 5]
        result = BinaryHeap[int]().heap_sort(values)
        self.assertEqual(result, sorted(values))

    def test_heap_sort_descending_with_max_heap(self) -> None:
        values = [9, 4, 7, 1, 3, 8, 5]
        result = BinaryHeap[int](max_heap=True).heap_sort(values)
        self.assertEqual(result, sorted(values, reverse=True))

    def test_extract_from_empty_heap_raises(self) -> None:
        heap = BinaryHeap[int]()
        with self.assertRaises(IndexError):
            heap.extract()

    def test_peek_from_empty_heap_raises(self) -> None:
        heap = BinaryHeap[int]()
        with self.assertRaises(IndexError):
            heap.peek()

    def test_heap_sort_empty_list(self) -> None:
        self.assertEqual(BinaryHeap[int]().heap_sort([]), [])

    def test_single_element_heap(self) -> None:
        heap = BinaryHeap[int]().build([42])
        self.assertEqual(heap.peek(), 42)
        self.assertEqual(heap.extract(), 42)
        self.assertEqual(len(heap), 0)


class TestPriorityQueue(unittest.TestCase):
    def test_priority_queue_extracts_by_lowest_priority_number(self) -> None:
        pq: PriorityQueue[str] = PriorityQueue()
        pq.insert(2, "email").insert(1, "alert").insert(3, "backup")
        self.assertEqual(pq.extract(), (1, "alert"))
        self.assertEqual(pq.extract(), (2, "email"))
        self.assertEqual(pq.extract(), (3, "backup"))

    def test_priority_queue_equal_priorities_are_fifo(self) -> None:
        pq: PriorityQueue[str] = PriorityQueue()
        pq.insert(1, "first").insert(1, "second").insert(1, "third")
        self.assertEqual(pq.extract()[1], "first")
        self.assertEqual(pq.extract()[1], "second")
        self.assertEqual(pq.extract()[1], "third")

    def test_priority_queue_peek_does_not_remove(self) -> None:
        pq: PriorityQueue[str] = PriorityQueue()
        pq.insert(5, "task")
        self.assertEqual(pq.peek(), (5, "task"))
        self.assertEqual(len(pq), 1)

    def test_priority_queue_extract_from_empty_raises(self) -> None:
        pq: PriorityQueue[str] = PriorityQueue()
        with self.assertRaises(IndexError):
            pq.extract()


if __name__ == "__main__":
    unittest.main()
