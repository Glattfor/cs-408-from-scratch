"""Tests for stacks and queues implementations."""

import unittest

from main import ArrayStack, CircularQueue, Deque, LinkedStack, Queue


class TestArrayStack(unittest.TestCase):
    def test_lifo_order(self) -> None:
        stack = ArrayStack()
        for value in (1, 2, 3):
            stack.push(value)
        self.assertEqual(stack.pop(), 3)
        self.assertEqual(stack.pop(), 2)
        self.assertEqual(stack.peek(), 1)
        self.assertEqual(stack.size(), 1)

    def test_empty_stack_raises(self) -> None:
        stack = ArrayStack()
        self.assertTrue(stack.is_empty())
        with self.assertRaisesRegex(IndexError, "empty stack"):
            stack.pop()
        with self.assertRaisesRegex(IndexError, "empty stack"):
            stack.peek()


class TestLinkedStack(unittest.TestCase):
    def test_push_pop_and_size(self) -> None:
        stack = LinkedStack()
        stack.push("a")
        stack.push("b")
        self.assertEqual(stack.size(), 2)
        self.assertEqual(stack.peek(), "b")
        self.assertEqual(stack.pop(), "b")
        self.assertEqual(stack.pop(), "a")
        self.assertTrue(stack.is_empty())


class TestQueue(unittest.TestCase):
    def test_fifo_order(self) -> None:
        queue = Queue()
        for value in ("x", "y", "z"):
            queue.enqueue(value)
        self.assertEqual(queue.peek(), "x")
        self.assertEqual(queue.dequeue(), "x")
        self.assertEqual(queue.dequeue(), "y")
        self.assertEqual(queue.size(), 1)

    def test_dequeue_until_empty(self) -> None:
        queue = Queue()
        queue.enqueue(42)
        self.assertEqual(queue.dequeue(), 42)
        self.assertTrue(queue.is_empty())
        with self.assertRaisesRegex(IndexError, "empty queue"):
            queue.dequeue()


class TestCircularQueue(unittest.TestCase):
    def test_basic_enqueue_dequeue(self) -> None:
        cq = CircularQueue(4)
        self.assertEqual(cq.capacity(), 4)
        for value in (10, 20, 30):
            cq.enqueue(value)
        self.assertFalse(cq.is_full())
        cq.enqueue(40)
        self.assertTrue(cq.is_full())
        self.assertEqual(list(cq), [10, 20, 30, 40])

    def test_wrap_around_behavior(self) -> None:
        cq = CircularQueue(3)
        cq.enqueue(1)
        cq.enqueue(2)
        cq.enqueue(3)
        self.assertEqual(cq.dequeue(), 1)
        cq.enqueue(4)
        self.assertEqual(list(cq), [2, 3, 4])
        self.assertTrue(cq.is_full())

    def test_full_and_empty_errors(self) -> None:
        cq = CircularQueue(1)
        self.assertTrue(cq.is_empty())
        with self.assertRaisesRegex(IndexError, "empty"):
            cq.dequeue()
        cq.enqueue("only")
        with self.assertRaisesRegex(OverflowError, "full"):
            cq.enqueue("extra")

    def test_zero_capacity_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "capacity must be positive"):
            CircularQueue(0)


class TestDeque(unittest.TestCase):
    def test_add_and_remove_both_ends(self) -> None:
        deque = Deque()
        deque.add_rear(3)
        deque.add_front(2)
        deque.add_front(1)
        deque.add_rear(4)
        self.assertEqual(list(deque), [1, 2, 3, 4])
        self.assertEqual(deque.peek_front(), 1)
        self.assertEqual(deque.peek_rear(), 4)
        self.assertEqual(deque.remove_front(), 1)
        self.assertEqual(deque.remove_rear(), 4)
        self.assertEqual(list(deque), [2, 3])

    def test_empty_deque_raises(self) -> None:
        deque = Deque()
        with self.assertRaisesRegex(IndexError, "empty deque"):
            deque.remove_front()
        with self.assertRaisesRegex(IndexError, "empty deque"):
            deque.remove_rear()
        with self.assertRaisesRegex(IndexError, "empty deque"):
            deque.peek_front()

    def test_single_element_deque(self) -> None:
        deque = Deque()
        deque.add_front("solo")
        self.assertEqual(deque.remove_rear(), "solo")
        self.assertTrue(deque.is_empty())


if __name__ == "__main__":
    unittest.main()
