"""
pembelian.py - TAP-IN kartu di halte (saldo BELUM dipotong).

Penumpang hanya menentukan halte asal. Tidak ada tujuan dan tidak ada arah:
penumpang masuk antrean halte dan naik di bus pertama yang tiba.

1) validasi kartu & saldo  2) enqueue ke antrean halte
3) push transaksi (tiket) ke Stack
Saldo baru dipotong saat turun (lihat pembayaran.py). Syarat tap-in: saldo
minimal cukup untuk 1 tarif flat.
"""
from kel2.src.stack.transaksi import Penumpang
from kel2.src.ticket.errors import TiketError, SaldoKurangError
from kel2.src.ticket.kartu import rupiah


def proses_tap_in(kartu, rute, asal, riwayat, tarif, waktu):
    if kartu is None:
        raise TiketError("Kartu tidak ditemukan.")
    if asal is None:
        raise TiketError("Halte tidak ada di rute ini.")
    if kartu.saldo < tarif:
        raise SaldoKurangError(
            kartu, tarif - kartu.saldo,
            "Saldo %s kurang dari tarif %s. Silakan TOP-UP dulu."
            % (rupiah(kartu.saldo), rupiah(tarif)))

    p = Penumpang(kartu.nama, kartu, rute, asal)
    if not asal.antrean.enqueue(p):          # antrean penuh -> tap-in batal
        raise TiketError("Antrean halte %s penuh! Tap-in ditolak." % asal.nama)
    return riwayat.catat(p, tarif, waktu)

