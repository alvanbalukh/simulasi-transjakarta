"""
transaksi.py - Model Penumpang, Transaksi (tiket), dan Riwayat (Stack).
"""
from kel2.src.stack.stack import Stack

MENUNGGU = "MENUNGGU"        # sudah tap-in, masih di antrean halte
DI_BUS = "DI BUS"            # sudah naik bus
SELESAI = "SELESAI"          # sudah turun (dipilih lewat fitur Turun)
DIBATALKAN = "DIBATALKAN"    # di-undo (saldo belum sempat dipotong)


class Penumpang:
    """Penumpang hanya punya halte ASAL. Halte turun (tujuan) baru diketahui
    saat penumpang dipilih di fitur 'Turun dari bus'."""

    def __init__(self, nama, kartu, rute, asal):
        self.nama = nama
        self.kartu = kartu
        self.rute = rute          # koridor yang sedang dipakai (berubah saat transit)
        self.asal = asal          # HalteNode tempat tap-in (Tim 1)
        self.halte_tunggu = asal  # halte tempat antre sekarang (berubah saat transit)
        self.tujuan = None        # diisi saat turun
        self.biaya = 0            # total ongkos, diisi saat saldo dipotong (turun)
        self.halte_lewat = 0      # jumlah halte yang sudah dilewati di bus
        self.transfer = 0         # berapa kali pindah koridor
        self.tiket = None         # nomor tiket (kode transaksi), diisi saat dicatat
        self.status = MENUNGGU


class Transaksi:
    def __init__(self, kode, penumpang, tarif, waktu):
        self.kode = kode
        self.penumpang = penumpang
        self.tarif = tarif
        self.waktu = waktu


class RiwayatTransaksi:
    """Stack global transaksi tap-in (LIFO) -> dasar fitur UNDO."""

    def __init__(self):
        self.tumpukan = Stack()
        self._counter = 0

    def catat(self, penumpang, tarif, waktu):
        self._counter += 1
        trx = Transaksi("TRX-%03d" % self._counter, penumpang, tarif, waktu)
        penumpang.tiket = trx.kode
        self.tumpukan.push(trx)
        return trx

