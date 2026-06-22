"""Tests for the sorting-algorithms implementation."""

import unittest

from main import heap_sort, insertion_sort, merge_sort, quick_sort


class TestSortingAlgorithms(unittest.TestCase):
    def test_unsorted_list(self) -> None:
        data = [64, 34, 25, 12, 22, 11, 90, 22]
        expected = sorted(data)
        self.assertEqual(insertion_sort(data), expected)
        self.assertEqual(merge_sort(data), expected)
        self.assertEqual(quick_sort(data), expected)
        self.assertEqual(heap_sort(data), expected)

    def test_already_sorted(self) -> None:
        data = [1, 2, 3, 4, 5]
        expected = list(data)
        self.assertEqual(insertion_sort(data), expected)
        self.assertEqual(merge_sort(data), expected)
        self.assertEqual(quick_sort(data), expected)
        self.assertEqual(heap_sort(data), expected)

    def test_reverse_sorted(self) -> None:
        data = [5, 4, 3, 2, 1]
        expected = sorted(data)
        self.assertEqual(insertion_sort(data), expected)
        self.assertEqual(merge_sort(data), expected)
        self.assertEqual(quick_sort(data), expected)
        self.assertEqual(heap_sort(data), expected)

    def test_empty_and_single(self) -> None:
        self.assertEqual(insertion_sort([]), [])
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(quick_sort([]), [])
        self.assertEqual(heap_sort([]), [])
        self.assertEqual(insertion_sort([42]), [42])
        self.assertEqual(merge_sort([42]), [42])
        self.assertEqual(quick_sort([42]), [42])
        self.assertEqual(heap_sort([42]), [42])

    def test_all_duplicates(self) -> None:
        data = [7, 7, 7, 7]
        expected = list(data)
        self.assertEqual(insertion_sort(data), expected)
        self.assertEqual(merge_sort(data), expected)
        self.assertEqual(quick_sort(data), expected)
        self.assertEqual(heap_sort(data), expected)

    def test_negative_numbers_and_floats(self) -> None:
        data = [3.5, -1, 0, 2.1, -3.7]
        expected = sorted(data)
        self.assertEqual(insertion_sort(data), expected)
        self.assertEqual(merge_sort(data), expected)
        self.assertEqual(quick_sort(data), expected)
        self.assertEqual(heap_sort(data), expected)

    def test_stable_sorts_preserve_equal_key_order(self) -> None:
        pairs = [(3, "a"), (1, "b"), (3, "c"), (2, "d"), (1, "e")]
        key = lambda x: x[0]
        expected = [(1, "b"), (1, "e"), (2, "d"), (3, "a"), (3, "c")]
        self.assertEqual(insertion_sort(pairs, key=key), expected)
        self.assertEqual(merge_sort(pairs, key=key), expected)

    def test_original_input_is_unchanged(self) -> None:
        data = [3, 1, 4, 1, 5]
        original = list(data)
        insertion_sort(data)
        merge_sort(data)
        quick_sort(data)
        heap_sort(data)
        self.assertEqual(data, original)

    def test_mixed_types_raise_type_error(self) -> None:
        data = [1, "one"]
        with self.assertRaises(TypeError):
            insertion_sort(data)
        with self.assertRaises(TypeError):
            merge_sort(data)
        with self.assertRaises(TypeError):
            quick_sort(data)
        with self.assertRaises(TypeError):
            heap_sort(data)

    def test_sort_with_key_function(self) -> None:
        # Distinct lengths so the expected order is unique even for unstable sorts.
        words = ["banana", "apple", "cat", "date"]
        expected = sorted(words, key=len)
        self.assertEqual(insertion_sort(words, key=len), expected)
        self.assertEqual(merge_sort(words, key=len), expected)
        self.assertEqual(quick_sort(words, key=len), expected)
        self.assertEqual(heap_sort(words, key=len), expected)


if __name__ == "__main__":
    unittest.main()
