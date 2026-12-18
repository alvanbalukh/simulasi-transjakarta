import os
import unittest
from types import SimpleNamespace as NS

from kel2.src.integration.system import Sistem
from kel2.src.ticket.errors import SaldoKurangError
from kel2.src.ticket.tarif import (AturanTarif, kode_rute, normalisasi_kode, ke_menit)

JSON = os.path.join(os.path.dirname(__file__), "..", "data", "rute_demo.json")


def _sistem(jam="08:00"):
    s = Sistem(JSON)
    s.waktu = ke_menit(jam) - 5 * 60
    s.kartu.terbitkan("Andi", 100000)
    return s


class TestKodeJalurHalte(unittest.TestCase):
    """Format kode/rute/jam dari modul jalur halte (kel3) diterima apa adanya."""

    def test_normalisasi_kode(self):
        for mentah, hasil in (("K1", "1"), ("k6", "6"), ("KORIDOR 6A", "6A"),
                              ("2a", "2A"), ("L13E", "L13E"), ("SH2", "SH2")):
            self.assertEqual(normalisasi_kode(mentah), hasil)

    def test_objek_dari_berbagai_modul(self):
        zone_node = NS(kode_rute="13E", nama="KORIDOR 13E", info_tambahan="PURI BETA - FLYOVER KUNINGAN")
        fleet_bus = NS(kode="2A", id="BRT-2A", trayek="PULO GADUNG - RAWA BUAYA")
        rute_tim = NS(id="K6", nama="Koridor 6 Ragunan - Dukuh Atas")
        self.assertEqual([kode_rute(x) for x in (zone_node, fleet_bus, rute_tim, "9C")],
                         ["13E", "2A", "6", "9C"])

    def test_jam_menit_dan_string(self):
        self.assertEqual(ke_menit("06:00"), 360)      # JAM_MULAI kel3
        self.assertEqual(ke_menit(360), 360)          # FleetBus.berangkat
        self.assertEqual(ke_menit(24 * 60 + 5), 5)


class TestAturanTarif(unittest.TestCase):
    def setUp(self):
        self.a = AturanTarif()
        self.k = NS()

    def tarif(self, rute, jam):
        return self.a.hitung(self.k, rute, jam).biaya

    def test_jam_pagi_dan_di_luarnya(self):
        self.assertEqual(self.tarif("1", "05:00"), 2000)
        self.assertEqual(self.tarif("1", "06:59"), 2000)
        self.assertEqual(self.tarif("1", "07:00"), 3500)
        self.assertEqual(self.tarif("1", "12:00"), 3500)
        self.assertEqual(self.tarif("1", "23:30"), 3500)
        self.assertEqual(self.tarif("1", "02:00"), 3500)      # dini hari
        self.assertEqual(self.tarif("1", "04:59"), 3500)

    def test_halte_tidak_membedakan_tarif(self):
        # tarif hanya bergantung rute+jam, bukan halte naik/turun
        self.assertEqual(self.tarif("6A", "09:00"), self.tarif("6B", "09:00"))

    def test_layanan_khusus_tidak_ikut_jam(self):
        bandara = NS(kode_rute="SH2", nama="KORIDOR SH2", info_tambahan="BLOK M - BANDARA SOEKARNO HATTA")
        self.assertEqual(self.tarif(bandara, "05:30"), 15000)
        self.assertEqual(self.tarif(bandara, "14:00"), 15000)
        self.assertEqual(self.tarif(NS(id="Blok M - Soekarno Hatta", nama="Trans Bandara"), "08:00"), 15000)
        self.assertEqual(self.tarif("S13", "08:00"), 35000)
        self.assertEqual(self.tarif(NS(id="D31", nama="Royaltrans Cibubur"), "08:00"), 20000)

    def test_rute_brt_kel3_tidak_salah_dikira_khusus(self):
        # "Bundaran Senayan" tidak boleh cocok dengan kata kunci "BANDARA"
        r = NS(kode_rute="9C", info_tambahan="PINANG RANTI - BUNDARAN SENAYAN")
        self.assertIsNone(self.a.layanan_khusus(r))

    def test_batas_integrasi_jaklingko_3_jam(self):
        a, k = self.a, self.k
        total = 0
        for jam, harapan in (("08:00", 3500), ("08:30", 3500), ("09:00", 3000), ("10:00", 0)):
            h = a.hitung(k, "1", jam)
            self.assertEqual(h.biaya, harapan)
            a.catat(k, "1", jam, h.biaya)
            total += h.biaya
        self.assertEqual(total, 10000)
        self.assertEqual(a.hitung(k, "1", "11:00").biaya, 3500)   # jendela baru (>= 3 jam)

    def test_khusus_tidak_dibatasi_dan_tidak_menghabiskan_batas(self):
        a, k = self.a, self.k
        h = a.hitung(k, "SH2", "08:00")
        a.catat(k, "SH2", "08:00", h.biaya)
        self.assertEqual(h.biaya, 15000)
        self.assertEqual(a.hitung(k, "1", "08:10").biaya, 3500)


def _naik_dan_turun(s, nomor="1001"):
    """Tap-in di halte yang akan disinggahi BUS-01 (K1) tick berikutnya, naik, turun."""
    bus = s.bus.cari(lambda b: b.id == "BUS-01")
    asal = bus.posisi.next.nama
    s.tap_in(nomor, "K1", asal)
    s.tick()
    return s.turun(nomor)[0]


class TestIntegrasiSistem(unittest.TestCase):
    def test_header_tarif_mengikuti_jam(self):
        self.assertEqual(_sistem("05:00").tarif, 2000)
        self.assertEqual(_sistem("08:00").tarif, 3500)

    def test_tarif_pagi_dipotong_saat_turun(self):
        s = _sistem("05:00")
        p = _naik_dan_turun(s)
        self.assertEqual((p.biaya, s.kartu.cari("1001").saldo), (2000, 98000))
        self.assertEqual(p.jenis_tarif, "Pagi (05.00-07.00)")

    def test_tarif_ditentukan_jam_tap_in_bukan_jam_turun(self):
        s = _sistem("06:59")
        bus = s.bus.cari(lambda b: b.id == "BUS-01")
        s.tap_in("1001", "K1", bus.posisi.next.nama)
        s.tick()                                       # naik di 07:00
        self.assertEqual(s.jam(), "07:00")
        self.assertEqual(s.turun("1001")[0].biaya, 2000)

    def test_tarif_siang_dan_dini_hari(self):
        self.assertEqual(_naik_dan_turun(_sistem("12:00")).biaya, 3500)
        self.assertEqual(_naik_dan_turun(_sistem("02:00")).biaya, 3500)

    def test_transit_tetap_satu_tarif_berdasar_jam_tap_in(self):
        s = _sistem("05:00")
        s.tap_in("1001", "K6", "Pasar Minggu")
        for _ in range(4):
            s.tick()                                   # bus K6 sampai Dukuh Atas
        p, bus = s.cari_aktif("1001")
        self.assertEqual(bus.posisi.nama, "Dukuh Atas")
        s.pindah_koridor("1001", "K1")
        self.assertEqual(s.kartu.cari("1001").saldo, 100000)   # transit tidak memotong
        for _ in range(40):
            if p.status == "DI BUS":
                break
            s.tick()
        s.waktu = 5 * 60                               # jam turun 10:00 (di luar pagi)
        s.turun("1001")
        self.assertEqual((p.biaya, s.kartu.cari("1001").saldo), (2000, 98000))

    def test_batas_integrasi_lewat_sistem(self):
        s = _sistem("08:00")
        self.assertEqual([_naik_dan_turun(s).biaya for _ in range(4)],
                         [3500, 3500, 3000, 0])

    def test_tap_in_minimal_saldo_sesuai_tarif_jam(self):
        s = Sistem(JSON)
        s.kartu.terbitkan("Citra", 2000)
        s.waktu = 0                                    # 05:00 -> Rp2.000 cukup
        s.tap_in("1001", "K1", "Monas")
        s2 = Sistem(JSON)
        s2.kartu.terbitkan("Citra", 2000)
        s2.waktu = 180                                 # 08:00 -> Rp3.500
        with self.assertRaises(SaldoKurangError):
            s2.tap_in("1001", "K1", "Monas")


class TestSemuaRuteJalurHalte(unittest.TestCase):
    """data/rute.json berisi seluruh rute jalur halte (+SH2) dan semuanya bertarif."""
    JSON_SEMUA = os.path.join(os.path.dirname(__file__), "..", "data", "rute.json")

    def test_semua_rute_dimuat_dan_punya_tarif(self):
        s = Sistem(self.JSON_SEMUA)
        kode = [r.id for r in s.rute]
        self.assertEqual(len(kode), 31)
        for k in ("1", "2A", "6B", "13E", "L13E", "SH2"):
            self.assertIn(k, kode)
        pagi = s.aturan_tarif.tabel_tarif(list(s.rute), "06:00")
        siang = s.aturan_tarif.tabel_tarif(list(s.rute), "09:00")
        self.assertEqual({h.biaya for k, _, h in pagi if k != "SH2"}, {2000})
        self.assertEqual({h.biaya for k, _, h in siang if k != "SH2"}, {3500})
        self.assertEqual([h.biaya for k, _, h in siang if k == "SH2"], [15000])

    def test_tabel_dari_tuple_rute_brt(self):
        data = [("1", "BLOK M - KOTA", "Kebayoran Baru & Tamansari", ["Blok M", "CSW", "Kota"]),
                ("L13E", "PURI BETA - FLYOVER KUNINGAN (EXPRESS)", "Ciledug & Setiabudi", ["Puri Beta"])]
        baris = AturanTarif().tabel_tarif(data, 360)
        self.assertEqual([(k, h.biaya) for k, _, h in baris], [("1", 2000), ("L13E", 2000)])

    def test_tap_in_turun_di_rute_jalur_halte(self):
        s = Sistem(self.JSON_SEMUA)
        s.kartu.terbitkan("Andi", 50000)
        s.waktu = 180
        s.tap_in("1001", "6A", "Kuningan")
        s.tick()
        p, _ = s.turun("1001")
        self.assertEqual(p.biaya, 3500)
        s2 = Sistem(self.JSON_SEMUA)
        s2.kartu.terbitkan("Budi", 50000)
        s2.waktu = 0                                   # 05:00, tapi layanan khusus tetap Rp15.000
        s2.tap_in("1001", "SH2", "Bandara Soekarno Hatta")
        s2.tick()
        self.assertEqual(s2.turun("1001")[0].biaya, 15000)

    def test_transit_antar_koridor_jalur_halte(self):
        s = Sistem(self.JSON_SEMUA)
        self.assertTrue(s.adalah_transit(s.cari_rute("6A").cari("Kuningan")))


if __name__ == "__main__":
    unittest.main()

