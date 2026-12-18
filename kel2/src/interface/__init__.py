"""
tim1_stub.py - SIMULASI modul Tim 1 (Double Linked List) agar modul Tim 2
bisa dijalankan & dites sendiri.

>>> Saat integrasi: GANTI file ini dengan modul asli Tim 1. <<<
KONTRAK yang dibutuhkan Tim 2 dari Tim 1:
  HalteNode : .nama .indeks .next .prev .antrean (slot untuk HalteQueue Tim 2)
  Rute      : .id .nama .head .tail ; iterasi node ; cari(nama)
  Bus       : .id .rute .posisi(HalteNode) .arah(+1/-1) .kapasitas
              .penumpang(DaftarTertaut) ; maju() -> True jika baru balik arah
"""
from kel2.src.queue.node import DaftarTertaut


class HalteNode:
    def __init__(self, nama, indeks):
        self.nama = nama
        self.indeks = indeks
        self.next = None
        self.prev = None
        self.antrean = None      # diisi Tim 2 (HalteQueue)


class Rute:
    def __init__(self, id_, nama):
        self.id = id_
        self.nama = nama
        self.head = None
        self.tail = None
        self.panjang = 0

    def tambah_halte(self, nama):
        node = HalteNode(nama, self.panjang)
        if self.head is None:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self.panjang += 1
        return node

    def cari(self, nama):
        n = nama.strip().lower()
        now = self.head
        while now is not None:
            if now.nama.lower() == n:
                return now
            now = now.next
        return None

    def __iter__(self):
        now = self.head
        while now is not None:
            yield now
            now = now.next


class Bus:
    def __init__(self, id_, rute, posisi, kapasitas):
        self.id = id_
        self.rute = rute
        self.posisi = posisi
        self.kapasitas = kapasitas
        self.penumpang = DaftarTertaut()
        self.arah = 1 if posisi.next is not None else -1

    def maju(self):
        """Geser pointer posisi 1 halte. Di halte ujung -> otomatis balik arah."""
        nxt = self.posisi.next if self.arah == 1 else self.posisi.prev
        if nxt is None:                       # pengaman bound-check
            self.arah = -self.arah
            nxt = self.posisi.next if self.arah == 1 else self.posisi.prev
        self.posisi = nxt
        ujung = (nxt.next is None) if self.arah == 1 else (nxt.prev is None)
        if ujung:
            self.arah = -self.arah
        return ujung

