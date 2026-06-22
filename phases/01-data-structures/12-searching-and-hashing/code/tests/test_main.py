"""Tests for searching and hashing implementations."""

import unittest

from main import (
    HashTableChaining,
    HashTableOpenAddressing,
    binary_search_iterative,
    binary_search_recursive,
    linear_search,
)


class TestLinearSearch(unittest.TestCase):
    def test_finds_first_occurrence(self) -> None:
        self.assertEqual(linear_search([3, 1, 4, 1, 5], 1), 1)

    def test_returns_minus_one_when_missing(self) -> None:
        self.assertEqual(linear_search([3, 1, 4, 1, 5], 9), -1)

    def test_empty_sequence(self) -> None:
        self.assertEqual(linear_search([], 7), -1)

    def test_works_on_tuple(self) -> None:
        self.assertEqual(linear_search((10, 20, 30), 20), 1)


class TestBinarySearch(unittest.TestCase):
    def test_finds_element(self) -> None:
        data = [1, 3, 5, 7, 9]
        self.assertEqual(binary_search_iterative(data, 5), 2)
        self.assertEqual(binary_search_recursive(data, 5), 2)

    def test_missing_element(self) -> None:
        data = [1, 3, 5, 7, 9]
        self.assertEqual(binary_search_iterative(data, 4), -1)
        self.assertEqual(binary_search_recursive(data, 4), -1)

    def test_empty_sequence(self) -> None:
        self.assertEqual(binary_search_iterative([], 1), -1)
        self.assertEqual(binary_search_recursive([], 1), -1)

    def test_single_element(self) -> None:
        self.assertEqual(binary_search_iterative([42], 42), 0)
        self.assertEqual(binary_search_recursive([42], 42), 0)

    def test_iterative_and_recursive_agree(self) -> None:
        data = [2, 4, 6, 8, 10, 12, 14]
        for target in [1, 2, 7, 14, 15]:
            self.assertEqual(
                binary_search_iterative(data, target),
                binary_search_recursive(data, target),
            )


class _CollidingKey:
    """Keys that always hash to the same value but remain unequal."""

    def __init__(self, value: int) -> None:
        self.value = value

    def __hash__(self) -> int:
        return 42

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, _CollidingKey):
            return NotImplemented
        return self.value == other.value

    def __repr__(self) -> str:  # pragma: no cover
        return f"_CollidingKey({self.value})"


class TestHashTableChaining(unittest.TestCase):
    def test_basic_insert_and_get(self) -> None:
        table: HashTableChaining[str, int] = HashTableChaining()
        table["a"] = 1
        table["b"] = 2
        self.assertEqual(table["a"], 1)
        self.assertEqual(table["b"], 2)

    def test_update_existing_key(self) -> None:
        table: HashTableChaining[str, int] = HashTableChaining()
        table["a"] = 1
        table["a"] = 10
        self.assertEqual(table["a"], 10)
        self.assertEqual(len(table), 1)

    def test_delete_and_contains(self) -> None:
        table: HashTableChaining[str, int] = HashTableChaining()
        table["x"] = 1
        table["y"] = 2
        self.assertIn("x", table)
        del table["x"]
        self.assertNotIn("x", table)
        self.assertIn("y", table)
        self.assertEqual(len(table), 1)

    def test_missing_key_raises_keyerror(self) -> None:
        table: HashTableChaining[str, int] = HashTableChaining()
        with self.assertRaises(KeyError):
            _ = table["missing"]
        with self.assertRaises(KeyError):
            del table["missing"]

    def test_collisions_stored_separately(self) -> None:
        table: HashTableChaining[_CollidingKey, int] = HashTableChaining(initial_capacity=4)
        keys = [_CollidingKey(i) for i in range(8)]
        for i, key in enumerate(keys):
            table[key] = i * 10
        for i, key in enumerate(keys):
            self.assertEqual(table[key], i * 10)
        self.assertEqual(len(table), 8)

    def test_unhashable_key_raises_typeerror(self) -> None:
        table: HashTableChaining[object, int] = HashTableChaining()
        with self.assertRaises(TypeError):
            table[{1: 2}] = 3  # type: ignore[index]

    def test_keys_and_items_iterators(self) -> None:
        table: HashTableChaining[str, int] = HashTableChaining()
        table["one"] = 1
        table["two"] = 2
        self.assertEqual(set(table.keys()), {"one", "two"})
        self.assertEqual(set(table.items()), {("one", 1), ("two", 2)})


class TestHashTableOpenAddressing(unittest.TestCase):
    def test_basic_insert_and_get(self) -> None:
        table: HashTableOpenAddressing[str, int] = HashTableOpenAddressing()
        table["a"] = 1
        table["b"] = 2
        self.assertEqual(table["a"], 1)
        self.assertEqual(table["b"], 2)

    def test_update_existing_key(self) -> None:
        table: HashTableOpenAddressing[str, int] = HashTableOpenAddressing()
        table["a"] = 1
        table["a"] = 10
        self.assertEqual(table["a"], 10)
        self.assertEqual(len(table), 1)

    def test_delete_preserves_other_keys(self) -> None:
        table: HashTableOpenAddressing[str, int] = HashTableOpenAddressing()
        table["x"] = 1
        table["y"] = 2
        table["z"] = 3
        del table["y"]
        self.assertNotIn("y", table)
        self.assertEqual(table["x"], 1)
        self.assertEqual(table["z"], 3)
        self.assertEqual(len(table), 2)

    def test_collisions_resolved_by_linear_probing(self) -> None:
        table: HashTableOpenAddressing[_CollidingKey, int] = HashTableOpenAddressing(initial_capacity=4)
        keys = [_CollidingKey(i) for i in range(6)]
        for i, key in enumerate(keys):
            table[key] = i * 10
        for i, key in enumerate(keys):
            self.assertEqual(table[key], i * 10)
        self.assertEqual(len(table), 6)

    def test_resize_maintains_data(self) -> None:
        table: HashTableOpenAddressing[int, int] = HashTableOpenAddressing(initial_capacity=4)
        for i in range(20):
            table[i] = i * i
        for i in range(20):
            self.assertEqual(table[i], i * i)
        self.assertGreater(len(list(table.keys())), 0)

    def test_missing_key_raises_keyerror(self) -> None:
        table: HashTableOpenAddressing[str, int] = HashTableOpenAddressing()
        with self.assertRaises(KeyError):
            _ = table["missing"]
        with self.assertRaises(KeyError):
            del table["missing"]

    def test_invalid_initial_capacity(self) -> None:
        with self.assertRaises(ValueError):
            HashTableOpenAddressing(initial_capacity=0)

    def test_tombstone_rehash_keeps_lookups_correct(self) -> None:
        table: HashTableOpenAddressing[str, int] = HashTableOpenAddressing(initial_capacity=8)
        for key in "abcdefgh":
            table[key] = ord(key)
        for key in "abcd":
            del table[key]
        # Trigger enough churn to force a rehash.
        table["i"] = ord("i")
        table["j"] = ord("j")
        for key in "efghij":
            self.assertEqual(table[key], ord(key))


if __name__ == "__main__":
    unittest.main()
