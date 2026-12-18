# transport_system.py
from kel3.src.integrasi_tree_brt import ModulZonaBRT
from kel3.src.bfs_brt import ModulBFSBRT
from kel3.src.jadwal_heap_brt import ModulHeapBRT
from kel3.src.schedule import FleetBus


class TransportSystem:
    def __init__(self):
        self.zona = ModulZonaBRT()                # Anggota 2 (Tree)
        self.bfs = ModulBFSBRT(self.zona.root)    # Anggota 3 (BFS)
        self.heap = ModulHeapBRT(self.zona.root)  # Anggota 4 (MinHeap) + 5 (FleetBus)

    def tick(self, delta_waktu=5):
        if delta_waktu <= 0:
            print("Waktu harus lebih dari 0.")
            return []
        tiba = self.heap.tick(delta_waktu)
        print(f"Jam sekarang: {FleetBus.format_jam(self.heap.jam)}")
        for b in tiba:
            print(f"  TIBA: {b.kode} di {b.tujuan} (jam {FleetBus.format_jam(b.eta)})")
        if not tiba:
            print("  Belum ada bus yang tiba.")
        return tiba

    def tambah_delay(self, kode, menit):
        if menit <= 0:
            print("Keterlambatan harus lebih dari 0 menit.")
            return None
        bus = self.heap.tambah_delay(kode, menit)
        if bus:
            print(f"Bus {bus.kode}: terlambat +{menit} menit, "
                  f"perkiraan tiba {FleetBus.format_jam(bus.eta)}")
        else:
            print("Bus tidak ditemukan atau sudah tiba.")
        return bus

    def cari_rute(self, awal, tujuan):
        for k in (awal, tujuan):
            if self.bfs.cari_koridor(k) is None:
                print(f"Koridor {k.strip().upper()} tidak ditemukan.")
                return []
        a, t = awal.strip().upper(), tujuan.strip().upper()
        jalur = self.bfs.cari_jalur(a, t)
        if not jalur:
            print("Rute tidak ditemukan (tidak ada halte penghubung).")
            return []
        print("Rute: naik koridor " + ", lalu pindah ke koridor ".join(jalur))
        for d in self.bfs.detail_jalur(a, t):
            print(f"  {d['kode_rute']}: {' -> '.join(d['halte'])}")
        return jalur

    def info_bus(self, kode):
        bus = self.heap.cari_bus(kode)
        if bus is None:
            print("Koridor tidak ditemukan.")
            return None
        status = "Sudah tiba" if bus.tiba else "Dalam perjalanan"
        fmt = FleetBus.format_jam
        print(f"Koridor {bus.kode}: {bus.trayek}")
        print(f"Dari {bus.terminal} ke {bus.tujuan}")
        print(f"Berangkat {fmt(bus.berangkat)} | Terlambat {bus.delay_menit} menit "
              f"| Tiba {fmt(bus.eta)} | {status}")
        return bus

    def cari_halte(self, nama):
        hasil = self.zona.daftar_koridor_pada_halte(nama)
        if hasil:
            print(f"Halte {nama.strip().title()} dilewati: " + ", ".join(hasil))
        else:
            print("Halte tidak ditemukan.")
        return hasil

    def reset(self):
        self.heap.muat()
        print("Jadwal dikembalikan ke jam awal.")
