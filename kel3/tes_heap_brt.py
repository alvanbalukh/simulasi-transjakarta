"""Jalankan dari folder utama proyek:  python tes_heap_brt.py"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kel3.src.min_heap import MinHeap
from kel3.src.zone_tree import RUTE_BRT
from kel3.src.integrasi_tree_brt import ModulZonaBRT
from kel3.src.jadwal_heap_brt import ModulHeapBRT


class B:
    def __init__(self, eta): self.eta = eta


def tes_kosong():
    h = MinHeap(); assert h.pop() is None and h.peek() is None and h.is_empty()

def tes_satu():
    h = MinHeap(); h.push(B(5)); assert h.pop().eta == 5 and h.is_empty()

def tes_urutan():
    h = MinHeap()
    for e in [50, 10, 40, 20, 30]: h.push(B(e))
    assert [h.pop().eta for _ in range(5)] == [10, 20, 30, 40, 50]

def tes_acak():
    d = [random.randint(0, 1000) for _ in range(200)]
    h = MinHeap()
    for e in d: h.push(B(e))
    assert [h.pop().eta for _ in range(200)] == sorted(d)

def tes_urutan_tidak_merusak():
    h = MinHeap()
    for e in [3, 1, 2]: h.push(B(e))
    h.urutan(); assert h.size() == 3

def tes_armada_dari_tree():
    m = ModulHeapBRT(ModulZonaBRT().root)
    assert len(m.armada) == len(RUTE_BRT) and m.heap.size() == len(RUTE_BRT)
    etas = [b.eta for b in m.jadwal()]
    assert etas == sorted(etas)

def tes_delay_urut_ulang():
    m = ModulHeapBRT(ModulZonaBRT().root)
    puncak = m.heap.peek()
    m.tambah_delay(puncak.kode, 120)
    etas = [b.eta for b in m.jadwal()]
    assert etas == sorted(etas) and m.heap.peek() is not puncak

def tes_tick_pop_bus_tiba():
    m = ModulHeapBRT(ModulZonaBRT().root)
    awal = m.heap.size()
    tiba = m.tick(60)
    assert len(tiba) > 0 and m.heap.size() == awal - len(tiba)
    assert all(b.eta <= m.jam for b in tiba)
    assert m.tambah_delay(tiba[0].kode, 5) is None   # bus yang sudah tiba tidak bisa di-delay

TES = [v for k, v in list(globals().items()) if k.startswith("tes_")]
for t in TES:
    t()
print(f"{len(TES)} tes lolos")

