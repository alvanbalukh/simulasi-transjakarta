"""
node.py - Node dasar + Daftar Berantai (Singly Linked List) manual.

Semua struktur data di proyek ini dibuat MANUAL dengan pointer (referensi)
`next`, tanpa memakai list/deque/queue bawaan sebagai penyimpan data utama.
"""


class Node:
    """Satu simpul: menyimpan data + pointer next."""
    __slots__ = ("data", "next")

    def __init__(self, data, next=None):
        self.data = data
        self.next = next


class DaftarTertaut:
    """
    Singly Linked List sederhana (head + tail).
    Dipakai untuk: daftar penumpang di dalam bus, registrasi kartu, dll.
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.ukuran = 0

    def tambah(self, data):
        baru = Node(data)
        if self.head is None:
            self.head = self.tail = baru
        else:
            self.tail.next = baru
            self.tail = baru
        self.ukuran += 1

    def ambil_jika(self, kondisi):
        """Cabut SEMUA node yang memenuhi `kondisi(data)`.
        Mengembalikan DaftarTertaut baru berisi data yang dicabut."""
        hasil = DaftarTertaut()
        sebelum, now = None, self.head
        while now is not None:
            berikut = now.next
            if kondisi(now.data):
                if sebelum is None:
                    self.head = berikut
                else:
                    sebelum.next = berikut
                if now is self.tail:
                    self.tail = sebelum
                now.next = None          # putuskan pointer (bebas dangling ref)
                hasil.tambah(now.data)
                self.ukuran -= 1
            else:
                sebelum = now
            now = berikut
        return hasil

    def cari(self, kondisi):
        now = self.head
        while now is not None:
            if kondisi(now.data):
                return now.data
            now = now.next
        return None

    def kosong(self):
        return self.head is None

    def __len__(self):
        return self.ukuran

    def __iter__(self):
        now = self.head
        while now is not None:
            yield now.data
            now = now.next
