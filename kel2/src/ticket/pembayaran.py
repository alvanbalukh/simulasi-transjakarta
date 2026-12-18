"""
pembayaran.py - Potong saldo OTOMATIS saat penumpang TURUN (tap-out).

Biaya satu perjalanan TETAP satu kali tarif (flat per perjalanan), tetapi
besarnya mengikuti aturan di src/ticket/tarif.py:
  - jam keberangkatan (tap-in): 05.00-07.00 Rp2.000, selain itu Rp3.500
  - layanan khusus (Trans Bandara, Royaltrans) punya tarif sendiri
  - integrasi JakLingko: maks Rp10.000 per 3 jam (layanan reguler)
  - pindah koridor di halte transit TIDAK menambah biaya
Jumlah halte yang dilewati (halte_lewat) hanya dicatat sebagai informasi.

Tanpa `aturan` (atau penumpang tanpa jam_berangkat/rute_tarif) perilakunya sama
seperti sebelumnya: flat sebesar `tarif`.
"""
from kel2.src.ticket.errors import SaldoKurangError
from kel2.src.ticket.kartu import rupiah
from kel2.src.ticket.tarif import Hasil


def _hasil(penumpang, tarif, aturan):
    jam = getattr(penumpang, "jam_berangkat", None)
    rute = getattr(penumpang, "rute_tarif", None)
    if aturan is None or jam is None or rute is None:
        return Hasil(tarif, tarif, "Flat", False)
    return aturan.hitung(penumpang.kartu, rute, jam)


def hitung_biaya(tarif, penumpang=None, aturan=None):
    """Tanpa penumpang/aturan: tarif flat apa adanya (dipakai tampilan).
    Dengan keduanya: biaya sebenarnya penumpang itu."""
    if penumpang is None or aturan is None:
        return tarif
    return _hasil(penumpang, tarif, aturan).biaya


def potong_saldo(penumpang, tarif, aturan=None):
    """Potong saldo kartu. Return biaya yang dipotong.
    Saldo kurang -> SaldoKurangError dan TIDAK ADA data yang berubah."""
    kartu = penumpang.kartu
    hasil = _hasil(penumpang, tarif, aturan)
    biaya = hasil.biaya
    if kartu.saldo < biaya:
        raise SaldoKurangError(
            kartu, biaya - kartu.saldo,
            "Saldo %s kurang untuk biaya %s. Silakan TOP-UP dulu."
            % (rupiah(kartu.saldo), rupiah(biaya)))
    kartu.kurangi(biaya)
    if aturan is not None and hasil.jenis != "Flat":
        aturan.catat(kartu, penumpang.rute_tarif, penumpang.jam_berangkat, biaya)
    penumpang.biaya = biaya
    penumpang.jenis_tarif = hasil.jenis
    return biaya

