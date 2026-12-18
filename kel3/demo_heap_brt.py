"""
Demo Anggota 4 - jalankan dari folder utama proyek:  python demo_heap_brt.py
Memakai tree BRT milik Anggota 2 (ModulZonaBRT) + MinHeap Anggota 4.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kel3.src.integrasi_tree_brt import ModulZonaBRT
from kel3.src.jadwal_heap_brt import ModulHeapBRT, ke_jam
from kel3.src.min_heap import MinHeap


def main():
    modul = ModulHeapBRT(ModulZonaBRT().root)
    print(f"Armada dimuat dari tree: {len(modul.armada)} koridor BRT")
    while True:
        print()
        print(modul.render_jadwal(10))
        print("\n[D] Delay  [K] Tick +5 mnt  [H] Isi heap  [P] Pop tercepat  "
              "[S] Semua  [E] Tes kosong  [R] Reset  [Q] Keluar")
        p = input("Pilih > ").strip().upper()
        if p == "D":
            kode = input("Kode koridor (mis. 1, 2A, 13E): ").strip()
            try:
                menit = int(input("Delay (menit): "))
            except ValueError:
                print("Masukkan angka."); continue
            bus = modul.tambah_delay(kode, menit)
            print(f"Delay diterapkan. ETA {bus.kode} jadi {ke_jam(bus.eta)}." if bus
                  else "Koridor tidak ditemukan / sudah tiba.")
        elif p == "K":
            baru = modul.tick(5)
            print(f"Jam simulasi sekarang {ke_jam(modul.jam)}.")
            for b in baru:
                print(f"  TIBA: {b.kode} {b.trayek} (ETA {ke_jam(b.eta)})")
            if not baru:
                print("  Belum ada bus yang tiba.")
        elif p == "H":
            print(modul.render_heap()); input("Enter untuk lanjut...")
        elif p == "P":
            b = modul.heap.pop()
            if b:
                b.tiba = True; modul.sudah_tiba.append(b)
            print("Di-pop:", b.kode if b else None); input("Enter untuk lanjut...")
        elif p == "S":
            print(modul.render_jadwal(len(modul.armada))); input("Enter untuk lanjut...")
        elif p == "E":
            print("pop() pada heap kosong ->", MinHeap().pop()); input("Enter untuk lanjut...")
        elif p == "R":
            modul.muat()
        elif p == "Q":
            break
        elif p:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()

