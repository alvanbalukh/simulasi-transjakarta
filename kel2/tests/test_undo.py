import os
import unittest
from kel2.src.integration.system import Sistem
from kel2.src.ticket.errors import TiketError, SaldoKurangError

JSON = os.path.join(os.path.dirname(__file__), "..", "data", "rute_demo.json")
# K1: Blok M(0) GBK(1) Dukuh Atas(2) Bundaran HI(3) Monas(4) Harmoni(5) Kota(6)
# K6: Ragunan(0) Pasar Minggu(1) Kuningan Timur(2) Latuharhary(3) Dukuh Atas(4)  <- TRANSIT dgn K1
# BUS-01 mulai Blok M (tick n -> halte indeks n). BUS-02 mulai Kota (mundur).
# Kartu uji (dibuat di _kartu_uji, bukan dari data/rute.json): 1001 Andi 20.000 | 1002 Budi 10.000 | 1003 Citra 2.000 | 1004 Dewi 50.000


def _kartu_uji(s):
    for nama, saldo in (("Andi", 20000), ("Budi", 10000),
                        ("Citra", 2000), ("Dewi", 50000)):
        s.kartu.terbitkan(nama, saldo)


class TestTapInDanUndo(unittest.TestCase):
    def setUp(self):
        self.s = Sistem(JSON)
        self.s.waktu = 180          # 08:00 -> di luar jam tarif pagi (tarif reguler Rp3.500)
        _kartu_uji(self.s)

    def test_saldo_tidak_dipotong_sebelum_turun(self):
        k = self.s.kartu.cari("1001")
        self.s.tap_in("1001", "K1", "Dukuh Atas")
        self.assertEqual(k.saldo, 20000)
        for _ in range(6):                 # naik lalu lewat banyak halte
            self.s.tick()
        self.assertEqual(k.saldo, 20000)

    def test_tiket_punya_nomor(self):
        trx = self.s.tap_in("1001", "K1", "Monas")
        self.assertEqual(trx.penumpang.tiket, "TRX-001")

    def test_saldo_kurang_ditolak_dan_bisa_topup(self):
        with self.assertRaises(SaldoKurangError):
            self.s.tap_in("1003", "K1", "Monas")       # saldo 2.000 < 3.500
        self.assertEqual(self.s.riwayat.tumpukan.size(), 0)
        self.s.topup("1003", 10000)
        self.s.tap_in("1003", "K1", "Monas")
        self.assertEqual(self.s.kartu.cari("1003").saldo, 12000)

    def test_undo_saldo_utuh_dan_antrean_bersih(self):
        k = self.s.kartu.cari("1001")
        self.s.tap_in("1001", "K1", "Bundaran HI")
        self.s.undo()
        self.assertEqual(k.saldo, 20000)
        self.assertTrue(self.s.riwayat.tumpukan.is_empty())
        hi = self.s.cari_rute("K1").cari("Bundaran HI")
        self.assertEqual(hi.antrean.size(), 0)

    def test_undo_lifo_urutan(self):
        self.s.tap_in("1001", "K1", "Monas")
        self.s.tap_in("1002", "K1", "Monas")
        self.assertEqual(self.s.undo().penumpang.nama, "Budi")
        self.assertEqual(self.s.undo().penumpang.nama, "Andi")
        with self.assertRaises(TiketError):
            self.s.undo()

    def test_undo_ditolak_bila_sudah_naik(self):
        self.s.tap_in("1001", "K1", "Dukuh Atas")
        for _ in range(2):
            self.s.tick()
        with self.assertRaises(TiketError):
            self.s.undo()

    def test_satu_kartu_satu_perjalanan(self):
        self.s.tap_in("1001", "K1", "Monas")
        with self.assertRaises(TiketError):
            self.s.tap_in("1001", "K1", "GBK")

    def test_antrean_penuh_ditolak_saldo_aman(self):
        for i in range(9):
            self.s.kartu_baru("T%d" % i, 10000)
        for n in range(1005, 1013):
            self.s.tap_in(str(n), "K1", "Dukuh Atas")
        with self.assertRaises(TiketError):
            self.s.tap_in("1013", "K1", "Dukuh Atas")
        self.assertEqual(self.s.kartu.cari("1013").saldo, 10000)


class TestNaikDanTurun(unittest.TestCase):
    def setUp(self):
        self.s = Sistem(JSON)
        self.s.waktu = 180          # 08:00 -> di luar jam tarif pagi (tarif reguler Rp3.500)
        _kartu_uji(self.s)

    def _naik(self, nomor="1001", halte="Dukuh Atas", tick=2):
        self.s.tap_in(nomor, "K1", halte)
        for _ in range(tick):
            self.s.tick()

    def test_naik_bus_pertama_yang_tiba_fifo_kapasitas(self):
        for i in range(8):
            self.s.kartu_baru("T%d" % i, 10000)
        for n in range(1005, 1013):
            self.s.tap_in(str(n), "K1", "Dukuh Atas")
        for _ in range(2):
            self.s.tick()
        bus = self.s.bus.head.data                       # BUS-01 kapasitas 6
        self.assertEqual(len(bus.penumpang), 6)
        self.assertEqual([p.kartu.nomor for p in bus.penumpang][0], "1005")   # FIFO
        self.assertEqual(self.s.cari_rute("K1").cari("Dukuh Atas").antrean.size(), 2)

    def test_turun_pilih_lewat_nomor_tiket(self):
        self._naik("1001")
        self.s.tick()                                    # Bundaran HI
        p, bus = self.s.turun("TRX-001")
        self.assertEqual(p.status, "SELESAI")
        self.assertEqual(p.tujuan.nama, "Bundaran HI")
        self.assertEqual(p.halte_lewat, 1)
        self.assertEqual(len(bus.penumpang), 0)
        self.assertEqual(self.s.kartu.cari("1001").saldo, 20000 - 3500)  # tarif flat

    def test_turun_pilih_lewat_nomor_kartu(self):
        self._naik("1002")
        p, _ = self.s.turun("1002")
        self.assertEqual(p.status, "SELESAI")

    def test_hanya_yang_dipilih_yang_turun(self):
        self.s.tap_in("1001", "K1", "Dukuh Atas")
        self.s.tap_in("1002", "K1", "Dukuh Atas")
        for _ in range(3):
            self.s.tick()
        self.s.turun("TRX-002")
        bus = self.s.bus.head.data
        self.assertEqual([p.nama for p in bus.penumpang], ["Andi"])

    def test_tidak_turun_otomatis_di_halte_ujung(self):
        self._naik("1001", "Monas", 4)
        for _ in range(2):                               # Harmoni, Kota (ujung)
            self.s.tick()
        p, bus = self.s.cari_aktif("1001")
        self.assertIsNotNone(bus)
        self.assertEqual(p.status, "DI BUS")

    def test_turun_penumpang_yang_masih_menunggu_ditolak(self):
        self.s.tap_in("1002", "K1", "Monas")
        with self.assertRaises(TiketError):
            self.s.turun("TRX-001")

    def test_turun_tiket_tidak_ada(self):
        with self.assertRaises(TiketError):
            self.s.turun("TRX-999")

    def test_bus_balik_arah_di_ujung(self):
        bus = self.s.bus.head.data
        for _ in range(6):
            bus.maju()
        self.assertEqual(bus.posisi.nama, "Kota")
        self.assertEqual(bus.arah, -1)


class TestBiayaFlat(unittest.TestCase):
    def setUp(self):
        self.s = Sistem(JSON)
        self.s.waktu = 180          # 08:00 -> di luar jam tarif pagi (tarif reguler Rp3.500)
        _kartu_uji(self.s)
        self.k = self.s.kartu.cari("1001")           # saldo 20.000

    def _jalan(self, n):
        for _ in range(n):
            self.s.tick()

    def _naik_lalu_lewat(self, halte):
        self.s.tap_in("1001", "K1", "Dukuh Atas")
        self._jalan(2)                               # BUS-01 menjemput
        self._jalan(halte)

    def test_turun_di_halte_pertama(self):
        self._naik_lalu_lewat(1)
        p, _ = self.s.turun("1001")
        self.assertEqual((p.biaya, self.k.saldo), (3500, 16500))

    def test_turun_di_halte_kedua(self):
        self._naik_lalu_lewat(2)
        p, _ = self.s.turun("1001")
        self.assertEqual((p.biaya, self.k.saldo), (3500, 16500))

    def test_turun_di_halte_ketiga(self):
        self._naik_lalu_lewat(3)
        self.assertEqual(self.s.turun("1001")[0].biaya, 3500)

    def test_turun_sebelum_bus_bergerak_tetap_tarif_flat(self):
        self._naik_lalu_lewat(0)
        self.assertEqual(self.s.turun("1001")[0].biaya, 3500)

    def test_tidak_bisa_dipotong_dua_kali(self):
        self._naik_lalu_lewat(2)
        self.s.turun("1001")
        with self.assertRaises(TiketError):
            self.s.turun("1001")
        self.assertEqual(self.k.saldo, 16500)

    def test_jauh_tetap_flat(self):
        self.s.tap_in("1001", "K1", "GBK")
        self._jalan(1 + 5)                           # naik di GBK, lewat 5 halte sampai Kota
        p, _ = self.s.turun("1001")
        self.assertEqual((p.tujuan.nama, p.halte_lewat), ("Kota", 5))
        self.assertEqual((p.biaya, self.k.saldo), (3500, 16500))

    def test_transit_tetap_flat_satu_kali(self):
        self.s.tap_in("1001", "K1", "GBK")
        self._jalan(2)                               # naik di GBK, 1 halte ke Dukuh Atas
        self.s.pindah_koridor("1001", "K6")
        for _ in range(20):                          # tunggu BUS-03 menjemput
            if self.s.cari_aktif("1001")[1] is not None:
                break
            self._jalan(1)
        self._jalan(1)
        p, _ = self.s.turun("1001")
        self.assertEqual((p.halte_lewat, p.biaya, self.k.saldo), (2, 3500, 16500))


class TestTransit(unittest.TestCase):
    def setUp(self):
        self.s = Sistem(JSON)
        self.s.waktu = 180          # 08:00 -> di luar jam tarif pagi (tarif reguler Rp3.500)
        _kartu_uji(self.s)

    def test_halte_transit_terdeteksi(self):
        k1 = self.s.cari_rute("K1")
        self.assertTrue(self.s.adalah_transit(k1.cari("Dukuh Atas")))
        self.assertFalse(self.s.adalah_transit(k1.cari("Monas")))

    def test_pindah_koridor_tanpa_potongan_tiket_sama(self):
        self.s.tap_in("1001", "K1", "GBK")
        for _ in range(2):                  # naik di GBK(tick 1), lalu Dukuh Atas(tick 2)
            self.s.tick()
        p, bus = self.s.cari_aktif("TRX-001")
        self.assertEqual(bus.posisi.nama, "Dukuh Atas")
        saldo = p.kartu.saldo
        self.s.pindah_koridor("TRX-001", "K6")
        self.assertEqual(p.kartu.saldo, saldo)            # belum dipotong saat transit
        self.assertEqual(p.status, "MENUNGGU")
        self.assertEqual(p.rute.id, "K6")
        self.assertEqual(p.tiket, "TRX-001")
        k6_da = self.s.cari_rute("K6").cari("Dukuh Atas")
        self.assertEqual(k6_da.antrean.size(), 1)
        with self.assertRaises(TiketError):               # sudah transit -> tak bisa undo
            self.s.undo()

    def test_transit_di_halte_bukan_transit_ditolak(self):
        self.s.tap_in("1001", "K1", "GBK")
        self.s.tick()                       # bus di GBK (bukan transit), penumpang sudah naik
        with self.assertRaises(TiketError):
            self.s.pindah_koridor("TRX-001", "K6")


if __name__ == "__main__":
    unittest.main()

