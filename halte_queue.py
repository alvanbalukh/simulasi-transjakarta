"""
halte_queue.py - Antrean penumpang untuk SATU halte (satu Queue FIFO).

Penumpang tidak memilih arah/tujuan, jadi tiap halte cukup punya satu antrean.
Bus pertama yang tiba (dari arah mana pun) mengangkut penumpang sesuai urutan
datang (FIFO) dan sisa kapasitas.
"""
from kel2.src.queue.queue import Queue

MAKS_ANTREAN = 8   # batas antrean per halte; lewat ini tampil merah/ditolak


class HalteQueue:
    def __init__(self):
        self.antre = Queue()

    def enqueue(self, penumpang):
        if self.antre.size() >= MAKS_ANTREAN:
            return False
        self.antre.enqueue(penumpang)
        return True

    def dequeue(self):
        return self.antre.dequeue()

    def hapus(self, penumpang):
        return self.antre.hapus(lambda p: p is penumpang) is not None

    def is_empty(self):
        return self.antre.is_empty()

    def size(self):
        return self.antre.size()

    def penuh(self):
        return self.antre.size() >= MAKS_ANTREAN

    def __iter__(self):
        return iter(self.antre)

