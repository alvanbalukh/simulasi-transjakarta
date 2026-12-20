"""
system.py - Pusat integrasi Tim 1 (rute/bus) + Tim 2 (queue/stack/kartu).
"""
import json

from kel2.src.queue.node import DaftarTertaut
from kel2.src.queue.queue import Queue
from kel2.src.queue.halte_queue import HalteQueue
from kel2.src.stack.transaksi import RiwayatTransaksi, MENUNGGU, SELESAI
from kel2.src.ticket.kartu import RegistrasiKartu, rupiah, TOPUP_MIN, SALDO_MAKS
from kel2.src.ticket.pembelian import proses_tap_in
from kel2.src.ticket.pembatalan import undo_tiket_terakhir
from kel2.src.ticket.pembayaran import potong_saldo
from kel2.src.ticket.tarif import AturanTarif
from kel2.src.ticket.errors import TiketError
from kel2.src.integration.tim1_stub import Rute, Bus
from kel2.src.integration.bus_handler import bus_tiba

LOG_MAKS = 7


class Sistem:
    def __init__(self, path_json="data/rute.json", config=None, external_rutes=None):
        if config is None:
            with open(path_json, encoding="utf-8") as f:
                cfg = json.load(f)
        else:
            cfg = config
        self.aturan_tarif = AturanTarif(reguler=cfg["tarif"])  # tarif reguler dari JSON
        self.waktu = 0                       # menit sejak 05:00
        self.log = Queue()                   # event log (Queue FIFO)
        self.riwayat = RiwayatTransaksi()    # Stack transaksi
        self.kartu = RegistrasiKartu()
        self.rute = DaftarTertaut()
        self.bus = DaftarTertaut()

        if external_rutes is None:
            for r in cfg["rute"]:
                rute = Rute(r["id"], r["nama"])
                rute.kode_rute = r.get("kode_rute", r["id"])
                for nama in r["halte"]:
                    node = rute.tambah_halte(nama)
                    node.antrean = HalteQueue()  # <- Queue ditempel di Node Halte
                self.rute.tambah(rute)
        else:
            for rute in external_rutes:
                self.rute.tambah(rute)

        for b in cfg.get("bus", []):
            rute = self.cari_rute(b["rute"])
            bus = Bus(b["id"], rute, rute.cari(b["mulai"]), b["kapasitas"])
            self.bus.tambah(bus)
            bus_tiba(bus, self.catat)

        for k in cfg.get("kartu_demo", []):
            self.kartu.terbitkan(k["nama"], k["saldo"])

    # ---------- util ----------
    @property
    def tarif(self):
        """Tarif reguler per perjalanan pada jam simulasi sekarang
        (Rp2.000 pukul 05.00-07.00, selain itu Rp3.500)."""
        return self.aturan_tarif.tarif_reguler(self.menit_hari())

    def menit_hari(self):
        """Jam simulasi sekarang dalam menit sejak 00:00 (format sama dgn
        FleetBus.berangkat pada modul jalur halte)."""
        return (5 * 60 + self.waktu) % 1440

    def jam(self):
        total = 5 * 60 + self.waktu
        return "%02d:%02d" % ((total // 60) % 24, total % 60)

    def catat(self, teks):
        self.log.enqueue("[%s] %s" % (self.jam(), teks))
        while self.log.size() > LOG_MAKS:
            self.log.dequeue()

    def cari_rute(self, id_rute):
        return self.rute.cari(lambda r: r.id == id_rute)

    def penumpang_di_bus(self):
        for bus in self.bus:
            for p in bus.penumpang:
                yield p, bus

    def penumpang_menunggu(self):
        for rute in self.rute:
            for node in rute:
                for p in node.antrean:
                    yield p

    def cari_aktif(self, identitas):
        """Cari penumpang aktif lewat NOMOR TIKET (TRX-001) atau NOMOR KARTU
        (nomor penumpang). Return (penumpang, bus) - bus None bila masih antre."""
        kunci = str(identitas).strip().upper()
        cocok = lambda p: kunci in (p.tiket.upper(), p.kartu.nomor.upper())
        for p, bus in self.penumpang_di_bus():
            if cocok(p):
                return p, bus
        for p in self.penumpang_menunggu():
            if cocok(p):
                return p, None
        return None, None

    # ---------- transit ----------
    def pilihan_transit(self, node):
        """Daftar (rute, node) koridor LAIN yang punya halte bernama sama
        dengan `node` -> halte tersebut adalah HALTE TRANSIT."""
        hasil = []
        for r in self.rute:
            n = r.cari(node.nama)
            if n is not None and n is not node:
                hasil.append((r, n))
        return hasil

    def adalah_transit(self, node):
        return len(self.pilihan_transit(node)) > 0

    # ---------- simulasi ----------
    def tick(self):
        """Majukan waktu 1 menit: tiap bus pindah 1 halte -> proses Queue."""
        self.waktu += 1
        for bus in self.bus:
            balik = bus.maju()
            bus_tiba(bus, self.catat)
            if balik:
                arah = "KANAN >>" if bus.arah == 1 else "<< KIRI"
                self.catat("  * %s di halte ujung, BALIK ARAH %s" % (bus.id, arah))

    def daftarkan_bus_eksternal(self, bus):
        """Daftarkan bus dari simulator lain dan proses halte awalnya."""
        self.bus.tambah(bus)
        bus_tiba(bus, self.catat)

    def proses_kedatangan_eksternal(self, bus, hitung_halte=True):
        """Proses naik penumpang pada halte bersama tanpa menggerakkan bus."""
        bus_tiba(bus, self.catat, hitung_halte=hitung_halte)

    def tick_eksternal(self, bus_yang_tiba=()):
        """Majukan jam bersama dan proses hanya bus eksternal yang tiba.

        Pemilik simulasi bus harus lebih dulu menggerakkan DLL bus. Cara ini
        memastikan Queue diproses setelah perpindahan posisi yang sebenarnya.
        """
        self.waktu += 1
        for bus in bus_yang_tiba:
            bus_tiba(bus, self.catat)

    # ---------- layanan kartu ----------
    def kartu_baru(self, nama, saldo_awal):
        if not str(nama).strip():
            raise TiketError("Nama pemilik kartu tidak boleh kosong.")
        if saldo_awal < TOPUP_MIN:
            raise TiketError("Saldo awal minimal %s." % rupiah(TOPUP_MIN))
        if saldo_awal > SALDO_MAKS:
            raise TiketError("Saldo awal maksimal %s." % rupiah(SALDO_MAKS))
        k = self.kartu.terbitkan(nama, saldo_awal)
        self.catat("Kartu baru %s (%s) saldo %s" % (k.nomor, nama, rupiah(saldo_awal)))
        return k

    def topup(self, nomor, nominal):
        k = self.kartu.cari(nomor)
        if k is None:
            raise TiketError("Kartu tidak ditemukan.")
        if nominal < TOPUP_MIN:
            raise TiketError("Top-up minimal %s." % rupiah(TOPUP_MIN))
        if k.saldo + nominal > SALDO_MAKS:
            raise TiketError("Saldo maksimal %s." % rupiah(SALDO_MAKS))
        k.tambah(nominal)
        self.catat("TOP-UP %s +%s -> saldo %s" % (k.nama, rupiah(nominal), rupiah(k.saldo)))
        return k

    # ---------- perjalanan ----------
    def tap_in(self, nomor_kartu, id_rute, nama_asal):
        """Tap-in di halte asal. Saldo belum dipotong. Tanpa tujuan/arah."""
        rute = self.cari_rute(id_rute)
        if rute is None:
            raise TiketError("Rute tidak ada.")
        kartu = self.kartu.cari(nomor_kartu)
        if kartu is None:
            raise TiketError("Kartu tidak ditemukan. Masukkan nomor kartu lengkap yang tampil pada daftar kartu.")
        if kartu is not None and self.cari_aktif(kartu.nomor)[0] is not None:
            raise TiketError("Kartu %s masih dalam perjalanan. Turun dulu [D]." % kartu.nomor)
        tarif = self.tarif if kartu is None else \
            self.aturan_tarif.hitung(kartu, rute, self.menit_hari()).biaya
        trx = proses_tap_in(kartu, rute, rute.cari(nama_asal),
                            self.riwayat, tarif, self.waktu)
        p = trx.penumpang
        p.jam_berangkat = self.menit_hari()   # dasar tarif: jam tap-in
        p.rute_tarif = rute                   # dasar tarif: rute/kode koridor asal
        self.catat("TAP-IN %s %s di %s (saldo %s)" % (
            trx.kode, p.nama, p.asal.nama, rupiah(p.kartu.saldo)))
        return trx

    def turun(self, identitas):
        """Fitur TURUN DARI BUS: PILIH penumpang (nomor tiket / nomor kartu).
        Penumpang turun di halte tempat bus berada sekarang dan saldo dipotong
        OTOMATIS: tarif flat per perjalanan (berapa pun halte dilewati). Bila saldo kurang, muncul
        SaldoKurangError dan penumpang tetap berada di dalam bus."""
        p, bus = self.cari_aktif(identitas)
        if p is None:
            raise TiketError("Tiket/penumpang '%s' tidak ditemukan." % identitas)
        if bus is None:
            raise TiketError("%s (%s) masih menunggu di halte %s, belum naik bus."
                             % (p.nama, p.tiket, p.halte_tunggu.nama))
        biaya = potong_saldo(p, self.tarif, self.aturan_tarif)  # dulu bayar; gagal -> tidak jadi turun
        bus.penumpang.ambil_jika(lambda x: x is p)
        p.status = SELESAI
        p.tujuan = bus.posisi
        self.catat("TURUN %s di %s (%d halte): tarif flat -%s, sisa %s" % (
            p.nama, p.tujuan.nama, p.halte_lewat,
            rupiah(biaya), rupiah(p.kartu.saldo)))
        return p, bus

    def pindah_koridor(self, identitas, id_rute_tujuan):
        """TRANSIT: penumpang turun di halte transit & antre di koridor lain
        (halte bernama sama). Belum ada potongan saat transit; tiket sama, tarif tetap
        satu kali (flat), dibayar saat turun/keluar dari halte."""
        p, bus = self.cari_aktif(identitas)
        if p is None:
            raise TiketError("Tiket/penumpang '%s' tidak ditemukan." % identitas)
        if bus is None:
            raise TiketError("%s masih menunggu di halte, belum naik bus." % p.nama)
        node = bus.posisi
        tujuan = None
        for r, n in self.pilihan_transit(node):
            if r.id == id_rute_tujuan:
                tujuan = (r, n)
        if tujuan is None:
            raise TiketError("Halte %s bukan halte transit ke koridor itu." % node.nama)
        rute, nbaru = tujuan
        if not nbaru.antrean.enqueue(p):
            raise TiketError("Antrean %s (%s) penuh, belum bisa transit." % (
                nbaru.nama, rute.id))
        bus.penumpang.ambil_jika(lambda x: x is p)
        p.status = MENUNGGU
        p.rute = rute
        p.halte_tunggu = nbaru
        p.transfer += 1
        self.catat("TRANSIT %s (%s) di %s: %s -> %s" % (
            p.nama, p.tiket, node.nama, bus.rute.id, rute.id))
        return p

    def undo(self):
        trx = undo_tiket_terakhir(self.riwayat)
        p = trx.penumpang
        self.catat("UNDO %s %s dibatalkan, saldo tetap %s" % (
            trx.kode, p.nama, rupiah(p.kartu.saldo)))
        return trx

