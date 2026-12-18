"""
ANGGOTA 4: MIN-HEAP ANTREAN ETA TERCEPAT
File: src/min_heap.py | Branch: feature/heap

Binary Min-Heap manual berbasis list (tanpa heapq / sort bawaan).
Objek yang dimasukkan harus punya atribut `eta` (menit sejak 00:00).
Posisi di list:  induk (i-1)//2 | anak kiri 2i+1 | anak kanan 2i+2
Aturan: ETA induk <= ETA anak, jadi bus tercepat selalu di indeks 0.
"""


class MinHeap:
    def __init__(self):
        self.heap = []

    def size(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0

    def peek(self):
        """Lihat bus tercepat tanpa mengambilnya. O(1)."""
        return self.heap[0] if self.heap else None

    def push(self, bus):
        """Taruh di belakang, lalu naikkan ke posisi benar. O(log n)."""
        self.heap.append(bus)
        self._naik(len(self.heap) - 1)

    def pop(self):
        """Ambil bus ber-ETA terkecil. Heap kosong -> None. O(log n)."""
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()
        root = self.heap[0]
        self.heap[0] = self.heap.pop()   # bus paling belakang pindah ke puncak
        self._turun(0)
        return root

    def perbarui(self, bus):
        """Dipanggil setelah ETA sebuah bus berubah (delay).
        Cari posisinya (O(n)), lalu perbaiki naik/turun (O(log n))."""
        for i, b in enumerate(self.heap):
            if b is bus:
                self._naik(i)
                self._turun(i)
                return True
        return False

    def urutan(self):
        """Daftar bus terurut ETA tanpa merusak heap (untuk ditampilkan)."""
        salinan = MinHeap()
        salinan.heap = list(self.heap)
        hasil = []
        while not salinan.is_empty():
            hasil.append(salinan.pop())
        return hasil

    def _naik(self, idx):
        if idx == 0:
            return
        parent = (idx - 1) // 2
        if self.heap[idx].eta < self.heap[parent].eta:
            self.heap[idx], self.heap[parent] = self.heap[parent], self.heap[idx]
            self._naik(parent)

    def _turun(self, idx):
        terkecil = idx
        kiri, kanan = 2 * idx + 1, 2 * idx + 2
        if kiri < len(self.heap) and self.heap[kiri].eta < self.heap[terkecil].eta:
            terkecil = kiri
        if kanan < len(self.heap) and self.heap[kanan].eta < self.heap[terkecil].eta:
            terkecil = kanan
        if terkecil != idx:
            self.heap[idx], self.heap[terkecil] = self.heap[terkecil], self.heap[idx]
            self._turun(terkecil)
