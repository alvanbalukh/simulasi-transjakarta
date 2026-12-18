"""
pembatalan.py - Fitur UNDO (tombol U): pop() Stack
+ cabut penumpang dari antrean halte (agar data tetap konsisten).
Tidak ada refund karena saldo belum dipotong saat tap-in.
Hanya bisa selama penumpang masih MENUNGGU di halte asal (belum naik/transit).
"""
from kel2.src.stack.transaksi import MENUNGGU, DIBATALKAN
from kel2.src.ticket.errors import TiketError


def undo_tiket_terakhir(riwayat):
    trx = riwayat.tumpukan.peek()
    if trx is None:
        raise TiketError("Tidak ada transaksi untuk dibatalkan.")
    p = trx.penumpang
    if p.status != MENUNGGU or p.transfer > 0:
        raise TiketError("%s sudah dipakai (%s), tidak bisa dibatalkan."
                         % (trx.kode, p.status))
    if not p.halte_tunggu.antrean.hapus(p):
        raise TiketError("Data antrean tidak konsisten untuk %s." % trx.kode)
    riwayat.tumpukan.pop()
    p.status = DIBATALKAN
    return trx

