"""Simulator bersama untuk proyek Kelompok 1, 2, dan 3."""

from __future__ import annotations

from pathlib import Path

from kel1.src.bus_manager import BusManager
from kel1.src.route_manager import RouteManager
from kel1.src.route_map import RouteMap
from kel2.src.integration.system import Sistem
from kel2.src.queue.halte_queue import HalteQueue
from kel2.src.queue.node import DaftarTertaut
from kel2.src.ticket.kartu import rupiah
from kel3.src.bfs_brt import ModulBFSBRT
from kel3.src.integrasi_tree_brt import ModulZonaBRT
from kel3.src.min_heap import MinHeap
from kel3.src.schedule import FleetBus


ROOT = Path(__file__).resolve().parent
RUPIAH = rupiah


class BusPenumpang:
    """Tampilan bus Kelompok 1 yang memenuhi kontrak handler Queue Kelompok 2."""

    def __init__(self, bus, rute_tiket, node_tiket):
        self.id = bus.bus_id
        self.bus_asli = bus
        self.rute = rute_tiket
        self.posisi = node_tiket
        self.kapasitas = 6
        self.penumpang = DaftarTertaut()

    @property
    def arah(self):
        return 1 if self.bus_asli.direction == "forward" else -1


class RuteArah:
    """View berarah Kelompok 2 atas node DLL milik Kelompok 1."""

    def __init__(self, route, arah, alias):
        self.id = alias
        self.kode_rute = route.route_id
        self.nama = f"{route.route_name} ({arah})"
        self.path = route.get_path(arah)
        self.head = self.path.head
        self.tail = self.path.tail
        self.panjang = self.path.get_stop_count()
        for indeks, node in enumerate(self.path.iter_nodes()):
            node.nama = node.stop_name
            node.indeks = indeks
            node.antrean = HalteQueue()

    def cari(self, nama):
        target = str(nama).strip().casefold()
        for node in self:
            if node.nama.strip().casefold() == target:
                return node
        return None

    def __iter__(self):
        return self.path.iter_nodes()


class TransportSystemTerpadu:
    def __init__(self):
        self.route_manager = RouteManager(str(ROOT / "kel1" / "data" / "routes.json"))
        self.bus_manager = BusManager(min_gap_stops=1)
        self.tiket_route = {}
        self.rute_tiket = []
        self.bus_tiket = {}
        self.delay_bus = {}

        cfg_tiket = self._buat_konfigurasi_tiket()
        self.tiket = Sistem(config=cfg_tiket, external_rutes=self.rute_tiket)
        self.tiket.waktu = 60  # mulai bersama pada pukul 06.00
        self.zona, self.bfs = self._buat_tree_bersama()

    def _buat_konfigurasi_tiket(self):
        """Konversi rute dua arah Kelompok 1 ke kontrak halte Kelompok 2."""
        self.rute_tiket = []
        for route in self.route_manager.get_all_routes():
            for arah, suffix in (("forward", "F"), ("backward", "B")):
                alias = f"{route.route_id}-{suffix}"
                if route.get_direction_count(arah) == 0:
                    continue
                self.tiket_route[(route.route_id, arah)] = alias
                self.rute_tiket.append(RuteArah(route, arah, alias))

        return {
            "tarif": 3500,
            "rute": [],
            "bus": [],
            "kartu_demo": [],
        }

    @staticmethod
    def _rute_brt_kel3():
        from kel3.src.zone_tree import RUTE_BRT
        return RUTE_BRT

    def _buat_tree_bersama(self):
        wilayah_kode = {str(kode): wilayah for kode, _, wilayah, _ in self._rute_brt_kel3()}
        data = []
        for route in self.route_manager.get_all_routes():
            stops = [n.stop_name for n in route.get_path("forward").iter_nodes()]
            seen = {name.casefold() for name in stops}
            for node in route.get_path("backward").iter_nodes():
                if node.stop_name.casefold() not in seen:
                    stops.append(node.stop_name)
                    seen.add(node.stop_name.casefold())
            if not stops:
                continue
            wilayah = wilayah_kode.get(route.route_id, "Jaringan TransJakarta")
            data.append((route.route_id, route.route_name, wilayah, stops))
        zona = ModulZonaBRT(data_rute=data, nama_kota="Jaringan TransJakarta")
        return zona, ModulBFSBRT(zona.root)

    def daftar_bus(self):
        return list(self.bus_manager.buses.values())

    def dispatch(self, bus_id, route_id, arah):
        berhasil = self.bus_manager.dispatch_bus(
            bus_id, route_id, self.route_manager, arah
        )
        if not berhasil:
            return False
        bus = self.bus_manager.get_bus(bus_id)
        proxy = self._sinkronkan_proxy(bus)
        self.bus_tiket[bus.bus_id] = proxy
        self.tiket.daftarkan_bus_eksternal(proxy)
        return True

    def _sinkronkan_proxy(self, bus):
        arah = bus.direction
        alias = self.tiket_route[(bus.route.route_id, arah)]
        rute_tiket = self.tiket.cari_rute(alias)
        posisi = rute_tiket.cari(bus.bus_position.stop_name)
        proxy = self.bus_tiket.get(bus.bus_id)
        if proxy is None:
            proxy = BusPenumpang(bus, rute_tiket, posisi)
        else:
            proxy.bus_asli = bus
            proxy.rute = rute_tiket
            proxy.posisi = posisi
        return proxy

    def tick(self):
        sebelum = {
            b.bus_id: (b.direction, b.bus_position.stop_id, b.total_steps)
            for b in self.daftar_bus()
        }
        self.bus_manager.step_all()
        tiba = []
        for bus in self.daftar_bus():
            sesudah = (bus.direction, bus.bus_position.stop_id, bus.total_steps)
            if sebelum.get(bus.bus_id) != sesudah:
                tiba.append(self._sinkronkan_proxy(bus))
        self.tiket.tick_eksternal(tiba)
        for bus_id in list(self.delay_bus):
            if self.delay_bus[bus_id] > 0:
                self.delay_bus[bus_id] -= 1
                bus = self.bus_manager.get_bus(bus_id)
                if bus is not None:
                    bus.delay_ticks = max(getattr(bus, "delay_ticks", 0) - 1, 0)
        return tiba

    def tap_in(self, nomor_kartu, kode_rute_arah, nama_halte):
        return self.tiket.tap_in(nomor_kartu, kode_rute_arah, nama_halte)

    def manifest(self):
        print("\n========== ANTREAN HALTE (FIFO) ==========")
        ada = False
        for rute in self.tiket.rute:
            for node in rute:
                if node.antrean.size():
                    ada = True
                    antre = ", ".join(f"{p.nama}/{p.tiket}" for p in node.antrean)
                    print(f"{rute.id:10} | {node.nama:30} | {node.antrean.size():2} orang | {antre}")
        if not ada:
            print("Tidak ada penumpang yang sedang menunggu.")
        print("\nPenumpang di bus:")
        ada_di_bus = False
        for proxy in self.tiket.bus:
            if len(proxy.penumpang):
                ada_di_bus = True
                daftar = ", ".join(f"{p.nama}/{p.tiket}" for p in proxy.penumpang)
                print(f"{proxy.id:10} | {proxy.posisi.nama:30} | {daftar}")
        if not ada_di_bus:
            print("Tidak ada penumpang di dalam bus.")

    def jadwal(self):
        """Min-Heap Kelompok 3 menghitung ETA dari posisi armada aktif."""
        heap = MinHeap()
        now = self.tiket.menit_hari()
        for bus in self.daftar_bus():
            path = bus.route.get_path(bus.direction)
            index = bus.get_current_index()
            tersisa = max(path.get_stop_count() - index - 1, 0)
            # delay_ticks adalah sisa waktu tertahan, bukan total delay historis.
            # Total delay akan membuat ETA tetap tertahan setelah bus kembali bergerak.
            extra = max(getattr(bus, "delay_ticks", 0), 0)
            tersisa = 0 if bus.status == "arrived" else tersisa
            layanan = FleetBus(
                kode=bus.bus_id,
                trayek=bus.route.route_name,
                wilayah="TransJakarta",
                terminal=bus.bus_position.stop_name,
                tujuan=path.tail.stop_name,
                jarak=tersisa,
                kecepatan=60,
                berangkat=now,
            )
            layanan.delay_menit = extra
            layanan.hitung_eta()
            layanan.tiba = bus.status == "arrived"
            heap.push(layanan)

        print("\n========== JADWAL ARMADA (MIN-HEAP ETA) ==========")
        if heap.is_empty():
            print("Belum ada bus yang didispatch.")
            return
        print(
            f"{'No':<4}{'Bus':<12}{'Koridor':<10}{'Posisi':<28}"
            f"{'Tujuan':<28}{'Sisa':<8}{'ETA':<8}{'Status'}"
        )
        print("Sisa adalah menit menuju tujuan. ETA adalah perkiraan jam tiba.")
        for no, bus in enumerate(heap.urutan(), 1):
            status = "Tiba" if bus.tiba else "Berjalan"
            sisa_menit = max(bus.eta - now, 0)
            print(
                f"{no:<4}{bus.kode:<12}{bus.trayek[:9]:<10}"
                f"{bus.terminal[:27]:<28}{bus.tujuan[:27]:<28}"
                f"{sisa_menit:<8}{FleetBus.format_jam(bus.eta):<8}{status}"
            )

    def tambah_delay(self, bus_id, menit):
        bus = self.bus_manager.get_bus(bus_id)
        if bus is None or menit <= 0:
            print("Bus tidak ditemukan atau jumlah menit tidak valid.")
            return
        self.delay_bus[bus_id] = self.delay_bus.get(bus_id, 0) + menit
        bus.delay_ticks = getattr(bus, "delay_ticks", 0) + menit
        print(f"Delay ETA {bus_id} bertambah {menit} menit.")


def tampilkan_rute(app):
    print("\n========== KORIDOR DAN HALTE ==========")
    for route in app.route_manager.get_all_routes():
        print(f"\n{route.route_id} | {route.route_name}")
        for arah in ("forward", "backward"):
            names = [n.stop_name for n in route.get_path(arah).iter_nodes()]
            print(f"  {arah:<8} ({app.tiket_route[(route.route_id, arah)]}): " + " -> ".join(names))


def tampilkan_bus(app):
    print("\n========== POSISI BUS ==========")
    if not app.daftar_bus():
        print("Belum ada bus. Gunakan menu Dispatch.")
        return
    for bus in app.daftar_bus():
        bus.display_info()


def tampilkan_stack(app):
    print("\n========== RIWAYAT TRANSAKSI (STACK) ==========")
    stack = app.tiket.riwayat.tumpukan
    if stack.is_empty():
        print("Belum ada transaksi.")
        return
    for trx in stack:
        print(f"{trx.kode} | {trx.penumpang.nama} | {trx.penumpang.status} | {trx.penumpang.halte_tunggu.nama}")


def tampilkan_kartu(app):
    kartu = list(app.tiket.kartu)
    if not kartu:
        print("Belum ada kartu. Pilih menu 7 lalu K untuk membuat kartu.")
        return False
    print("Nomor kartu lengkap | Pemilik | Saldo")
    for item in kartu:
        print(f"{item.nomor} | {item.nama} | {RUPIAH(item.saldo)}")
    return True


def menu():
    print("""
===== SIMULASI TRANSJAKARTA TERPADU =====
1. Lihat Tree zona dan koridor (Kelompok 3)
2. Lihat katalog rute dan halte (Kelompok 1)
3. Dispatch bus
4. STEP: gerakkan bus + proses Queue (Kelompok 1 + 2)
5. Reverse arah bus di terminal
6. Peta rute dinamis
7. Buat kartu / top-up
8. Tap-in penumpang
9. Turunkan penumpang / bayar
10. Transit penumpang
11. Lihat antrean dan manifest bus
12. Undo transaksi terakhir (Stack)
13. Jadwal ETA aktif (Min-Heap)
14. Cari koridor dan rute transit (BFS)
15. Laporkan keterlambatan ETA
16. Event log
17. Riwayat transaksi (Stack)
18. Tampilkan seluruh posisi bus
19. Deteksi konflik bus
20. Cari halte pada koridor
0. Keluar
""")


def minta_int(teks):
    return int(input(teks).strip())


def jalankan():
    app = TransportSystemTerpadu()
    while True:
        menu()
        pilihan = input("Pilih: ").strip()
        try:
            if pilihan == "1":
                print(app.zona.render_panel_dashboard())
            elif pilihan == "2":
                tampilkan_rute(app)
            elif pilihan == "3":
                bus_id = input("ID bus: ").strip()
                route_id = input("Kode koridor dasar (tanpa -F/-B, contoh 1): ").strip().upper()
                arah = input("Arah (forward/backward) [forward]: ").strip().lower() or "forward"
                app.dispatch(bus_id, route_id, arah)
            elif pilihan == "4":
                app.tick()
                app.jadwal()
            elif pilihan == "5":
                bus_id = input("ID bus: ").strip()
                if app.bus_manager.reverse_direction(bus_id):
                    proxy = app._sinkronkan_proxy(app.bus_manager.get_bus(bus_id))
                    app.tiket.proses_kedatangan_eksternal(proxy, hitung_halte=False)
            elif pilihan == "6":
                route_id = input("Kode koridor dasar: ").strip().upper()
                route = app.route_manager.get_route(route_id)
                if route:
                    buses = [b for b in app.daftar_bus() if b.route.route_id == route_id]
                    RouteMap.display(route, buses)
                else:
                    print("Koridor tidak ditemukan.")
            elif pilihan == "7":
                aksi = input("Kartu baru [K] atau top-up [T]? ").strip().upper()
                if aksi == "K":
                    k = app.tiket.kartu_baru(
                        input("Nama pemilik: ").strip(),
                        minta_int("Saldo awal (Rp10.000-Rp2.000.000): Rp"),
                    )
                    print(f"Kartu {k.nomor} dibuat untuk {k.nama}, saldo {RUPIAH(k.saldo)}.")
                elif aksi == "T":
                    if not tampilkan_kartu(app):
                        continue
                    k = app.tiket.topup(input("Nomor kartu lengkap: ").strip(), minta_int("Nominal top-up: Rp"))
                    print(f"Saldo {k.nomor}: {RUPIAH(k.saldo)}")
                else:
                    print("Pilihan tidak dikenali. Masukkan K atau T.")
            elif pilihan == "8":
                if not tampilkan_kartu(app):
                    continue
                trx = app.tap_in(
                    input("Nomor kartu lengkap (contoh 1001, bukan urutan daftar): ").strip(),
                    input("Kode rute arah (lihat katalog, contoh 1-F): ").strip().upper(),
                    input("Nama halte asal: ").strip(),
                )
                penumpang = trx.penumpang
                print(
                    f"Tap-in berhasil: tiket {trx.kode}, antrean "
                    f"{penumpang.halte_tunggu.antrean.size()} orang di "
                    f"{penumpang.halte_tunggu.nama}. Saldo belum dipotong."
                )
            elif pilihan == "9":
                p, bus = app.tiket.turun(input("Nomor tiket/kartu: ").strip())
                print(f"{p.nama} turun di {p.tujuan.nama}; bus {bus.id}.")
            elif pilihan == "10":
                identitas = input("Nomor tiket/kartu: ").strip()
                penumpang, bus = app.tiket.cari_aktif(identitas)
                if penumpang is None:
                    print("Tiket/kartu tidak ditemukan atau tidak sedang aktif.")
                    continue
                if bus is None:
                    print(f"{penumpang.nama} masih menunggu di halte; belum bisa transit.")
                    continue
                pilihan_transit = app.tiket.pilihan_transit(bus.posisi)
                print(f"Posisi bus {bus.id}: {bus.posisi.nama} pada {bus.rute.id}.")
                if not pilihan_transit:
                    print("Tidak ada koridor lain yang terhubung di halte ini.")
                    continue
                print("Kode arah tujuan yang tersedia di halte ini:")
                for rute_tujuan, _node_tujuan in pilihan_transit:
                    print(f"  {rute_tujuan.id} | {rute_tujuan.nama}")
                kode_tujuan = input("Pilih kode arah tujuan: ").strip().upper()
                if not any(r.id == kode_tujuan for r, _ in pilihan_transit):
                    print("Kode tersebut tidak melewati halte bus saat ini. Pilih dari daftar di atas.")
                    continue
                penumpang = app.tiket.pindah_koridor(identitas, kode_tujuan)
                print(
                    f"Transit berhasil: tiket {penumpang.tiket} menunggu di "
                    f"{penumpang.halte_tunggu.nama} ({penumpang.rute.id})."
                )
            elif pilihan == "11":
                app.manifest()
            elif pilihan == "12":
                trx = app.tiket.undo()
                print(f"{trx.kode} dibatalkan dari antrean.")
            elif pilihan == "13":
                app.jadwal()
            elif pilihan == "14":
                awal = input("Koridor awal: ").strip().upper()
                tujuan = input("Koridor tujuan: ").strip().upper()
                print(app.bfs.render_traversal_tree())
                detail = app.bfs.detail_jalur(awal, tujuan)
                if not detail:
                    print("Rute transit tidak ditemukan dari data halte bersama.")
                else:
                    for item in detail:
                        print(f"{item['kode_rute']} {item['trayek']}: {' -> '.join(item['halte'])}")
            elif pilihan == "15":
                app.tambah_delay(input("ID bus: ").strip(), minta_int("Delay menit: "))
            elif pilihan == "16":
                for catatan in app.tiket.log:
                    print(catatan)
                app.bus_manager.logger.display_events()
            elif pilihan == "17":
                tampilkan_stack(app)
            elif pilihan == "18":
                tampilkan_bus(app)
            elif pilihan == "19":
                app.bus_manager.detect_conflicts()
            elif pilihan == "20":
                keyword = input("Nama/kata pada nama halte: ").strip()
                hasil = app.route_manager.search_stop(keyword)
                if hasil:
                    for item in hasil:
                        print(
                            f"{item['route_id']} | {item['route_name']} | "
                            f"{item['direction']} | {item['stop_name']}"
                        )
                else:
                    print("Halte tidak ditemukan.")
            elif pilihan == "0":
                print("Simulasi selesai.")
                break
            else:
                print("Pilihan tidak valid.")
        except (ValueError, KeyError) as error:
            print(f"Input tidak valid: {error}")
        except Exception as error:
            from kel2.src.ticket.errors import TiketError
            if isinstance(error, TiketError):
                print(f"Operasi ditolak: {error}")
            else:
                raise


if __name__ == "__main__":
    jalankan()
