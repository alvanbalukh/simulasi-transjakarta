# main.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kel3.transport_system import TransportSystem

MENU = """
===== INFO BRT TRANSJAKARTA =====
1. Lihat daftar wilayah, koridor, dan halte
2. Jadwal bus terdekat
3. Info satu koridor (jam berangkat, tiba, keterlambatan)
4. Cari koridor yang melewati sebuah halte
5. Cari rute dan transit antar koridor
6. Laporkan bus terlambat
7. Majukan jam
8. Kembali ke jam awal
0. Keluar
Pilih: """


def main():
    s = TransportSystem()
    while True:
        p = input(MENU).strip()
        try:
            if p == "1":
                print(s.zona.render_panel_dashboard())
            elif p == "2":
                print(s.heap.render_jadwal(10))
            elif p == "3":
                s.info_bus(input("Kode koridor (contoh: 1, 2A, 13E): "))
            elif p == "4":
                s.cari_halte(input("Nama halte (contoh: Kuningan): "))
            elif p == "5":
                print("Contoh koridor: 6A, 6B, 9, 9A")
                s.cari_rute(input("Naik dari koridor: "), input("Ingin ke koridor: "))
            elif p == "6":
                s.tambah_delay(input("Kode koridor (contoh: 1, 2A, 13E): "),
                               int(input("Terlambat berapa menit? ")))
            elif p == "7":
                s.tick(int(input("Majukan berapa menit? ")))
            elif p == "8":
                s.reset()
            elif p == "0":
                break
            else:
                print("Pilihan tidak valid")
        except ValueError:
            print("Masukkan angka yang valid.")


if __name__ == "__main__":
    main()
