"""
Arrays and Linked Lists — dynamic array, singly linked list, doubly linked list.

Lesson docs: phases/01-data-structures/01-arrays-and-linked-lists/docs/en.md
"""

from __future__ import annotations

from typing import Any, Iterator


class DynamicArray:
    """A contiguous, resizable array implemented from scratch.

    Backed by a plain Python list used as a fixed-capacity buffer.  The class
    itself manages size, capacity, and growth policy so the amortized
    complexity of ``append`` matches the textbook analysis.
    """

    _INITIAL_CAPACITY = 4

    def __init__(self) -> None:
        self._size = 0
        self._capacity = self._INITIAL_CAPACITY
        self._data: list[Any] = [None] * self._capacity

    def __len__(self) -> int:
        return self._size

    def __bool__(self) -> bool:
        return self._size > 0

    def __iter__(self) -> Iterator[Any]:
        for i in range(self._size):
            yield self._data[i]

    def __repr__(self) -> str:
        return f"DynamicArray({list(self)})"

    def is_empty(self) -> bool:
        return self._size == 0

    def capacity(self) -> int:
        return self._capacity

    def get(self, index: int) -> Any:
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        return self._data[index]

    def set(self, index: int, value: Any) -> None:
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        self._data[index] = value

    def append(self, value: Any) -> None:
        if self._size == self._capacity:
            self._resize(2 * self._capacity)
        self._data[self._size] = value
        self._size += 1

    def insert(self, index: int, value: Any) -> None:
        if not 0 <= index <= self._size:
            raise IndexError("index out of range")
        if self._size == self._capacity:
            self._resize(2 * self._capacity)
        for i in range(self._size, index, -1):
            self._data[i] = self._data[i - 1]
        self._data[index] = value
        self._size += 1

    def pop(self, index: int = -1) -> Any:
        if self.is_empty():
            raise IndexError("pop from empty array")
        if index < 0:
            index += self._size
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        value = self._data[index]
        for i in range(index, self._size - 1):
            self._data[i] = self._data[i + 1]
        self._size -= 1
        self._data[self._size] = None
        if 0 < self._size < self._capacity // 4 and self._capacity > self._INITIAL_CAPACITY:
            self._resize(self._capacity // 2)
        return value

    def _resize(self, new_capacity: int) -> None:
        new_data: list[Any] = [None] * new_capacity
        for i in range(self._size):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity


class _SLLNode:
    __slots__ = ("data", "next")

    def __init__(self, data: Any, next: _SLLNode | None = None) -> None:
        self.data = data
        self.next = next


class SinglyLinkedList:
    """A singly linked list with head pointer only."""

    def __init__(self) -> None:
        self._head: _SLLNode | None = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        node = self._head
        while node is not None:
            yield node.data
            node = node.next

    def __repr__(self) -> str:
        return f"SinglyLinkedList({list(self)})"

    def is_empty(self) -> bool:
        return self._head is None

    def prepend(self, value: Any) -> None:
        self._head = _SLLNode(value, self._head)
        self._size += 1

    def append(self, value: Any) -> None:
        new_node = _SLLNode(value)
        if self._head is None:
            self._head = new_node
        else:
            node = self._head
            while node.next is not None:
                node = node.next
            node.next = new_node
        self._size += 1

    def insert(self, index: int, value: Any) -> None:
        if not 0 <= index <= self._size:
            raise IndexError("index out of range")
        if index == 0:
            self.prepend(value)
            return
        node = self._head
        for _ in range(index - 1):
            node = node.next  # type: ignore[union-attr]
        node.next = _SLLNode(value, node.next)  # type: ignore[union-attr]
        self._size += 1

    def pop(self, index: int = 0) -> Any:
        if self._head is None:
            raise IndexError("pop from empty list")
        if index < 0:
            index += self._size
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        if index == 0:
            value = self._head.data
            self._head = self._head.next
            self._size -= 1
            return value
        node = self._head
        for _ in range(index - 1):
            node = node.next  # type: ignore[union-attr]
        target = node.next  # type: ignore[union-attr]
        value = target.data
        node.next = target.next
        self._size -= 1
        return value

    def find(self, value: Any) -> int:
        node = self._head
        index = 0
        while node is not None:
            if node.data == value:
                return index
            node = node.next
            index += 1
        return -1


class _DLLNode:
    __slots__ = ("data", "prev", "next")

    def __init__(
        self,
        data: Any,
        prev: _DLLNode | None = None,
        next: _DLLNode | None = None,
    ) -> None:
        self.data = data
        self.prev = prev
        self.next = next


class DoublyLinkedList:
    """A doubly linked list with explicit head and tail pointers."""

    def __init__(self) -> None:
        self._head: _DLLNode | None = None
        self._tail: _DLLNode | None = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        node = self._head
        while node is not None:
            yield node.data
            node = node.next

    def __repr__(self) -> str:
        return f"DoublyLinkedList({list(self)})"

    def is_empty(self) -> bool:
        return self._head is None

    def prepend(self, value: Any) -> None:
        new_node = _DLLNode(value, None, self._head)
        if self._head is None:
            self._head = self._tail = new_node
        else:
            self._head.prev = new_node
            self._head = new_node
        self._size += 1

    def append(self, value: Any) -> None:
        new_node = _DLLNode(value, self._tail, None)
        if self._tail is None:
            self._head = self._tail = new_node
        else:
            self._tail.next = new_node
            self._tail = new_node
        self._size += 1

    def insert(self, index: int, value: Any) -> None:
        if not 0 <= index <= self._size:
            raise IndexError("index out of range")
        if index == 0:
            self.prepend(value)
            return
        if index == self._size:
            self.append(value)
            return
        node = self._head
        for _ in range(index):
            node = node.next  # type: ignore[union-attr]
        predecessor = node.prev  # type: ignore[union-attr]
        new_node = _DLLNode(value, predecessor, node)
        predecessor.next = new_node  # type: ignore[union-attr]
        node.prev = new_node  # type: ignore[union-attr]
        self._size += 1

    def pop(self, index: int = -1) -> Any:
        if self._head is None:
            raise IndexError("pop from empty list")
        if index < 0:
            index += self._size
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        if index == 0:
            value = self._head.data
            self._head = self._head.next
            if self._head is None:
                self._tail = None
            else:
                self._head.prev = None
            self._size -= 1
            return value
        if index == self._size - 1:
            value = self._tail.data  # type: ignore[union-attr]
            self._tail = self._tail.prev  # type: ignore[union-attr]
            if self._tail is None:
                self._head = None
            else:
                self._tail.next = None
            self._size -= 1
            return value
        node = self._head
        for _ in range(index):
            node = node.next  # type: ignore[union-attr]
        value = node.data
        node.prev.next = node.next  # type: ignore[union-attr]
        node.next.prev = node.prev  # type: ignore[union-attr]
        self._size -= 1
        return value


def _demo() -> None:
    print("=== DynamicArray demo ===")
    arr = DynamicArray()
    for i in range(8):
        arr.append(i)
    print(f"array: {arr}, size: {len(arr)}, capacity: {arr.capacity()}")
    arr.insert(2, 99)
    print(f"after insert(2, 99): {arr}")
    arr.pop(2)
    print(f"after pop(2): {arr}")
    print(f"get(3): {arr.get(3)}")

    print("\n=== SinglyLinkedList demo ===")
    sll = SinglyLinkedList()
    sll.append(1)
    sll.append(2)
    sll.prepend(0)
    print(f"list: {sll}")
    sll.insert(2, 5)
    print(f"after insert(2, 5): {sll}")
    print(f"find(2): {sll.find(2)}")
    sll.pop(2)
    print(f"after pop(2): {sll}")

    print("\n=== DoublyLinkedList demo ===")
    dll = DoublyLinkedList()
    dll.append(10)
    dll.append(20)
    dll.prepend(5)
    print(f"list: {dll}")
    dll.insert(2, 15)
    print(f"after insert(2, 15): {dll}")
    dll.pop(-1)
    print(f"after pop(-1): {dll}")
    dll.pop(0)
    print(f"after pop(0): {dll}")


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
