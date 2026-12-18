"""
queue.py - Queue (FIFO) manual berbasis linked list.
enqueue di BELAKANG (rear), dequeue dari DEPAN (front).
"""
from kel2.src.queue.node import Node


class Queue:
    def __init__(self):
        self._depan = None      # front
        self._belakang = None   # rear
        self._ukuran = 0

    def enqueue(self, data):
        baru = Node(data)
        if self._belakang is None:
            self._depan = self._belakang = baru
        else:
            self._belakang.next = baru
            self._belakang = baru
        self._ukuran += 1

    def dequeue(self):
        """Ambil data paling depan. Return None jika kosong."""
        if self._depan is None:
            return None
        node = self._depan
        self._depan = node.next
        if self._depan is None:
            self._belakang = None
        node.next = None
        self._ukuran -= 1
        return node.data

    def front(self):
        return None if self._depan is None else self._depan.data

    def is_empty(self):
        return self._depan is None

    def size(self):
        return self._ukuran

    def hapus(self, kondisi):
        """Hapus satu elemen pertama yang cocok (dipakai fitur UNDO tiket
        agar penumpang dicabut dari tengah antrean). Return data / None."""
        sebelum, now = None, self._depan
        while now is not None:
            if kondisi(now.data):
                if sebelum is None:
                    self._depan = now.next
                else:
                    sebelum.next = now.next
                if now is self._belakang:
                    self._belakang = sebelum
                now.next = None
                self._ukuran -= 1
                return now.data
            sebelum, now = now, now.next
        return None

    def __iter__(self):
        now = self._depan
        while now is not None:
            yield now.data
            now = now.next

