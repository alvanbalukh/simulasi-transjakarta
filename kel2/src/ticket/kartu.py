"""
kartu.py - Kartu e-money TransJakarta (prabayar).

Alur simulasi: beli kartu -> TOP-UP saldo -> TAP-IN di halte -> naik bus
-> [D] turun, saldo dipotong otomatis (tarif flat per perjalanan).
Pindah koridor di halte transit tidak memotong saldo; tarif tetap flat.
"""
from kel2.src.queue.node import DaftarTertaut

TOPUP_MIN = 10_000
SALDO_MAKS = 2_000_000


def rupiah(n):
    return "Rp" + "{:,}".format(n).replace(",", ".")


class Kartu:
    def __init__(self, nomor, nama, saldo=0):
        self.nomor = nomor
        self.nama = nama
        self.saldo = saldo

    def kurangi(self, jumlah):
        self.saldo -= jumlah

    def tambah(self, jumlah):
        self.saldo += jumlah


class RegistrasiKartu:
    """Daftar semua kartu yang beredar (linked list manual)."""

    def __init__(self):
        self.daftar = DaftarTertaut()
        self._next_nomor = 1001

    def terbitkan(self, nama, saldo_awal=0):
        k = Kartu(str(self._next_nomor), nama, saldo_awal)
        self._next_nomor += 1
        self.daftar.tambah(k)
        return k

    def cari(self, nomor):
        return self.daftar.cari(lambda k: k.nomor == str(nomor).strip())

    def __iter__(self):
        return iter(self.daftar)

    def __len__(self):
        return len(self.daftar)

