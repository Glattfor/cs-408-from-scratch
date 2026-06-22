"""
Stacks and Queues — array/linked stack, queue, circular queue, deque.

Lesson docs: phases/01-data-structures/02-stacks-and-queues/docs/en.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator


@dataclass
class _Node:
    """A singly-linked list node used by LinkedStack and Queue."""

    value: Any
    next: _Node | None = None


@dataclass
class _DNode:
    """A doubly-linked list node used by Deque."""

    value: Any
    prev: _DNode | None = None
    next: _DNode | None = None


class ArrayStack:
    """LIFO stack backed by a Python list (dynamic array)."""

    def __init__(self) -> None:
        self._data: list[Any] = []

    def push(self, value: Any) -> None:
        self._data.append(value)

    def pop(self) -> Any:
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._data.pop()

    def peek(self) -> Any:
        if self.is_empty():
            raise IndexError("peek from empty stack")
        return self._data[-1]

    def is_empty(self) -> bool:
        return len(self._data) == 0

    def size(self) -> int:
        return len(self._data)

    def __iter__(self) -> Iterator[Any]:
        """Iterate from top to bottom."""
        return iter(reversed(self._data))

    def __repr__(self) -> str:
        items = list(self)
        return f"ArrayStack({items})"


class LinkedStack:
    """LIFO stack backed by a singly-linked list."""

    def __init__(self) -> None:
        self._head: _Node | None = None
        self._size: int = 0

    def push(self, value: Any) -> None:
        self._head = _Node(value, self._head)
        self._size += 1

    def pop(self) -> Any:
        if self._head is None:
            raise IndexError("pop from empty stack")
        value = self._head.value
        self._head = self._head.next
        self._size -= 1
        return value

    def peek(self) -> Any:
        if self._head is None:
            raise IndexError("peek from empty stack")
        return self._head.value

    def is_empty(self) -> bool:
        return self._head is None

    def size(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Iterate from top to bottom."""
        current = self._head
        while current is not None:
            yield current.value
            current = current.next

    def __repr__(self) -> str:
        return f"LinkedStack({list(self)})"


class Queue:
    """FIFO queue backed by a singly-linked list."""

    def __init__(self) -> None:
        self._front: _Node | None = None
        self._rear: _Node | None = None
        self._size: int = 0

    def enqueue(self, value: Any) -> None:
        node = _Node(value)
        if self._rear is None:
            self._front = self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def dequeue(self) -> Any:
        if self._front is None:
            raise IndexError("dequeue from empty queue")
        value = self._front.value
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return value

    def peek(self) -> Any:
        if self._front is None:
            raise IndexError("peek from empty queue")
        return self._front.value

    def is_empty(self) -> bool:
        return self._front is None

    def size(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Iterate from front to rear."""
        current = self._front
        while current is not None:
            yield current.value
            current = current.next

    def __repr__(self) -> str:
        return f"Queue({list(self)})"


class CircularQueue:
    """FIFO queue of fixed capacity backed by a circular array."""

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._capacity = capacity
        self._data: list[Any | None] = [None] * capacity
        self._front: int = 0
        self._size: int = 0

    def enqueue(self, value: Any) -> None:
        if self.is_full():
            raise OverflowError("enqueue into full circular queue")
        rear = (self._front + self._size) % self._capacity
        self._data[rear] = value
        self._size += 1

    def dequeue(self) -> Any:
        if self.is_empty():
            raise IndexError("dequeue from empty circular queue")
        value = self._data[self._front]
        self._data[self._front] = None
        self._front = (self._front + 1) % self._capacity
        self._size -= 1
        return value

    def peek(self) -> Any:
        if self.is_empty():
            raise IndexError("peek from empty circular queue")
        return self._data[self._front]

    def is_empty(self) -> bool:
        return self._size == 0

    def is_full(self) -> bool:
        return self._size == self._capacity

    def size(self) -> int:
        return self._size

    def capacity(self) -> int:
        return self._capacity

    def __iter__(self) -> Iterator[Any]:
        """Iterate from front to rear."""
        for i in range(self._size):
            idx = (self._front + i) % self._capacity
            yield self._data[idx]

    def __repr__(self) -> str:
        return f"CircularQueue({list(self)}, capacity={self._capacity})"


class Deque:
    """Double-ended queue backed by a doubly-linked list."""

    def __init__(self) -> None:
        self._head: _DNode | None = None
        self._tail: _DNode | None = None
        self._size: int = 0

    def add_front(self, value: Any) -> None:
        node = _DNode(value, None, self._head)
        if self._head is None:
            self._head = self._tail = node
        else:
            self._head.prev = node
            self._head = node
        self._size += 1

    def add_rear(self, value: Any) -> None:
        node = _DNode(value, self._tail, None)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def remove_front(self) -> Any:
        if self._head is None:
            raise IndexError("remove_front from empty deque")
        value = self._head.value
        self._head = self._head.next
        if self._head is None:
            self._tail = None
        else:
            self._head.prev = None
        self._size -= 1
        return value

    def remove_rear(self) -> Any:
        if self._tail is None:
            raise IndexError("remove_rear from empty deque")
        value = self._tail.value
        self._tail = self._tail.prev
        if self._tail is None:
            self._head = None
        else:
            self._tail.next = None
        self._size -= 1
        return value

    def peek_front(self) -> Any:
        if self._head is None:
            raise IndexError("peek_front from empty deque")
        return self._head.value

    def peek_rear(self) -> Any:
        if self._tail is None:
            raise IndexError("peek_rear from empty deque")
        return self._tail.value

    def is_empty(self) -> bool:
        return self._head is None

    def size(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Iterate from front to rear."""
        current = self._head
        while current is not None:
            yield current.value
            current = current.next

    def __repr__(self) -> str:
        return f"Deque({list(self)})"


def demonstrate() -> None:
    """Run a self-terminating demo of every structure."""
    print("=== ArrayStack (LIFO) ===")
    stack = ArrayStack()
    for value in "abc":
        stack.push(value)
    print(f"pushed a,b,c -> {stack}")
    while not stack.is_empty():
        print(f"  pop -> {stack.pop()}")

    print("\n=== LinkedStack (LIFO) ===")
    linked = LinkedStack()
    for value in (1, 2, 3):
        linked.push(value)
    print(f"pushed 1,2,3 -> {linked}")
    print(f"peek -> {linked.peek()}, size -> {linked.size()}")

    print("\n=== Queue (FIFO) ===")
    queue = Queue()
    for value in "xyz":
        queue.enqueue(value)
    print(f"enqueued x,y,z -> {queue}")
    while not queue.is_empty():
        print(f"  dequeue -> {queue.dequeue()}")

    print("\n=== CircularQueue (bounded FIFO) ===")
    cq = CircularQueue(3)
    for value in (10, 20, 30):
        cq.enqueue(value)
    print(f"enqueued 10,20,30 -> {cq}")
    print(f"dequeue -> {cq.dequeue()}, then enqueue 40")
    cq.enqueue(40)
    print(f"after wrap-around -> {cq}")

    print("\n=== Deque (double-ended) ===")
    deque = Deque()
    deque.add_front(2)
    deque.add_front(1)
    deque.add_rear(3)
    deque.add_rear(4)
    print(f"1,2 front-rear 3,4 -> {deque}")
    print(f"front={deque.peek_front()}, rear={deque.peek_rear()}")
    print(f"remove_front -> {deque.remove_front()}, remove_rear -> {deque.remove_rear()}")
    print(f"remaining -> {deque}")


def main() -> None:
    demonstrate()


if __name__ == "__main__":
    main()
