"""
stack.py - Stack (LIFO) manual berbasis linked list.
push/pop dilakukan di TOP (head).
"""
from kel2.src.queue.node import Node


class Stack:
    def __init__(self):
        self._top = None
        self._ukuran = 0

    def push(self, data):
        self._top = Node(data, self._top)
        self._ukuran += 1

    def pop(self):
        if self._top is None:
            return None
        node = self._top
        self._top = node.next
        node.next = None
        self._ukuran -= 1
        return node.data

    def peek(self):
        return None if self._top is None else self._top.data

    def is_empty(self):
        return self._top is None

    def size(self):
        return self._ukuran

    def __iter__(self):
        """Iterasi dari TOP ke dasar (untuk ditampilkan)."""
        now = self._top
        while now is not None:
            yield now.data
            now = now.next

