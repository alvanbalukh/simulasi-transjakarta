import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

"""
tarif.py - Aturan tarif TransJakarta (bagian BIAYA, Tim 2).

Modul ini berdiri sendiri (tidak meng-import kode jalur halte), tetapi
"berbicara dengan bahasa yang sama" dengan modul jalur halte (Kelompok 3):
  * kode rute  : "1", "2A", "6B", "L13E", "SH2" (juga "K1" / "KORIDOR 6A"
                 dari data/rute.json Tim 2 -> otomatis dinormalkan)
  * rute       : objek apa pun yang punya .kode_rute (ZoneNode koridor),
                 .kode (FleetBus) atau .id (Rute Tim 1/Tim 2) - atau string kode
  * trayek     : .nama / .info_tambahan / .trayek dipakai untuk mengenali
                 layanan khusus (mis. "BLOK M - BANDARA SOEKARNO HATTA")
  * jam        : menit sejak 00:00 (sama seperti FleetBus.berangkat) atau
                 string "HH:MM" (sama seperti ke_menit() di jadwal_heap_brt)

ATURAN
  1. Jam keberangkatan (jam tap-in, tetap dipakai walau transit):
       05.00 - 06.59  -> Rp2.000 (tarif pagi)
       di luar itu    -> Rp3.500 (siang, malam, layanan dini hari)
  2. Layanan khusus (tarif sendiri, tidak mengikuti jam):
       Trans Bandara Blok M - Soekarno Hatta (SH2)  Rp15.000
       Royaltrans rute khusus (S13, S14, T21)       Rp35.000
       Royaltrans rute standar                      Rp20.000
  3. Integrasi JakLingko: total biaya perjalanan reguler dalam 3 jam
     (sejak tap-in pertama di jendela itu) dibatasi maksimal Rp10.000.
     Layanan khusus tidak ikut dihitung/dibatasi.
Halte BRT reguler tidak dibedakan: naik-turun di halte mana pun tarifnya sama.
"""
import re
from collections import namedtuple
from types import SimpleNamespace

TARIF_REGULER = 3_500
TARIF_PAGI = 2_000
JAM_PAGI_MULAI = 5 * 60          # 05:00 (termasuk)
JAM_PAGI_AKHIR = 7 * 60          # 07:00 (tidak termasuk)
BATAS_INTEGRASI = 10_000         # maks Rp10.000 ...
JENDELA_INTEGRASI = 3 * 60       # ... dalam 3 jam

# (nama layanan, tarif, kode rute, kata kunci pada nama/trayek) - urutan = prioritas
LAYANAN_KHUSUS = (
    ("Trans Bandara Blok M - Soekarno Hatta", 15_000, ("SH2",),
     ("BANDARA", "SOEKARNO", "SOETTA")),
    ("Royaltrans rute khusus", 35_000, ("S13", "S14", "T21"), ()),
    ("Royaltrans", 20_000, (), ("ROYALTRANS",)),
)

# Hasil perhitungan: biaya = yang dipotong, dasar = tarif sebelum batas integrasi
Hasil = namedtuple("Hasil", "biaya dasar jenis khusus")

_AWALAN_KORIDOR = re.compile(r"^(?:KORIDOR|KOR|K)[\s\-_.]*(?=\d)")


def normalisasi_kode(kode):
    """'K1' / 'koridor 1' / '1' -> '1' ; '6a' -> '6A' ; 'L13E' tetap."""
    return _AWALAN_KORIDOR.sub("", str(kode).strip().upper())


def kode_rute(rute):
    """Ambil kode rute dari string atau objek rute/koridor/bus mana pun."""
    if isinstance(rute, str):
        return normalisasi_kode(rute)
    for atribut in ("kode_rute", "kode", "id"):
        nilai = getattr(rute, atribut, None)
        if nilai:
            return normalisasi_kode(nilai)
    raise TypeError("Rute tidak punya kode (kode_rute / kode / id).")


def keterangan_rute(rute):
    """Teks nama/trayek rute (huruf besar) untuk pengenalan layanan khusus."""
    if isinstance(rute, str):
        return rute.upper()
    bagian = [getattr(rute, a, None) for a in ("nama", "info_tambahan", "trayek")]
    return " ".join(str(b) for b in bagian if b).upper()


def ke_menit(jam):
    """int menit (sejak 00:00) atau 'HH:MM' / 'HH.MM' -> menit dalam sehari."""
    if isinstance(jam, str):
        h, m = re.split(r"[:.]", jam.strip())[:2]
        jam = int(h) * 60 + int(m)
    return int(jam) % 1440


def format_jam(menit):
    return "%02d:%02d" % ((menit // 60) % 24, menit % 60)


class AturanTarif:
    def __init__(self, reguler=TARIF_REGULER, pagi=TARIF_PAGI,
                 layanan_khusus=LAYANAN_KHUSUS, batas_integrasi=BATAS_INTEGRASI):
        self.reguler = reguler
        self.pagi = pagi
        self.layanan = layanan_khusus
        self.batas_integrasi = batas_integrasi

    # ---------- komponen aturan ----------
    def jam_pagi(self, jam):
        return JAM_PAGI_MULAI <= ke_menit(jam) < JAM_PAGI_AKHIR

    def tarif_reguler(self, jam):
        return self.pagi if self.jam_pagi(jam) else self.reguler

    def layanan_khusus(self, rute):
        """Return (nama, tarif) bila rute termasuk layanan khusus, selain itu None."""
        kode, ket = kode_rute(rute), keterangan_rute(rute)
        for nama, tarif, kodes, kata in self.layanan:
            if kode in kodes or any(k in ket for k in kata):
                return nama, tarif
        return None

    # ---------- integrasi JakLingko (status disimpan di objek kartu) ----------
    @staticmethod
    def _jendela(kartu, jam):
        """(mulai, total) jendela 3 jam yang berlaku untuk tap-in pada `jam`."""
        st = getattr(kartu, "_integrasi", None)
        if st is None or (jam - st[0]) % 1440 >= JENDELA_INTEGRASI:
            return jam, 0
        return st

    def hitung(self, kartu, rute, jam):
        """Hitung biaya tanpa mengubah data apa pun. Return Hasil."""
        jam = ke_menit(jam)
        khusus = self.layanan_khusus(rute)
        if khusus is not None:
            return Hasil(khusus[1], khusus[1], khusus[0], True)
        dasar = self.tarif_reguler(jam)
        jenis = "Pagi (05.00-07.00)" if self.jam_pagi(jam) else "Reguler"
        _, total = self._jendela(kartu, jam)
        biaya = min(dasar, max(0, self.batas_integrasi - total))
        if biaya < dasar:
            jenis += " + batas integrasi JakLingko"
        return Hasil(biaya, dasar, jenis, False)

    def catat(self, kartu, rute, jam, biaya):
        """Catat biaya yang SUDAH dipotong ke jendela integrasi (non-khusus)."""
        jam = ke_menit(jam)
        if self.layanan_khusus(rute) is not None:
            return
        mulai, total = self._jendela(kartu, jam)
        kartu._integrasi = (mulai, total + biaya)

    # ---------- daftar seluruh rute ----------
    def tabel_tarif(self, daftar_rute, jam, kartu=None):
        """Tarif tiap rute pada `jam` (tanpa mengubah data). `daftar_rute` boleh
        berisi kode, objek rute/koridor/bus, atau tuple RUTE_BRT jalur halte
        (kode, trayek, wilayah, halte). Return [(kode, nama, Hasil), ...]."""
        kartu = kartu if kartu is not None else SimpleNamespace()
        hasil = []
        for r in daftar_rute:
            if isinstance(r, (tuple, list)):
                r = SimpleNamespace(kode_rute=r[0], nama=r[1])
            hasil.append((kode_rute(r), keterangan_rute(r), self.hitung(kartu, r, jam)))
        return hasil

    def format_tabel(self, daftar_rute, jam):
        baris = ["Tarif tap-in pukul %s" % format_jam(ke_menit(jam))]
        for kode, nama, h in self.tabel_tarif(daftar_rute, jam):
            baris.append("  %-5s %-45s Rp%s  (%s)" % (
                kode, nama[:45], "{:,}".format(h.biaya).replace(",", "."), h.jenis))
        return "\n".join(baris)


