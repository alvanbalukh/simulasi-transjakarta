"""
bus_handler.py - Dipanggil saat BUS TIBA di sebuah halte (sinyal dari Tim 1).
  1) hitung halte yang dilewati penumpang di dalam bus
  2) dequeue() penumpang dari antrean halte sesuai SISA KAPASITAS bus
Penumpang TIDAK turun otomatis (juga tidak di halte ujung): turun hanya lewat
fitur [D] Turun dari Bus, dengan memilih nomor tiket / penumpangnya.
"""
from kel2.src.stack.transaksi import DI_BUS


def bus_tiba(bus, catat, hitung_halte=True):
    """`catat(teks)` = fungsi untuk menulis Event Log."""
    node = bus.posisi
    catat("%s tiba di Halte %s" % (bus.id, node.nama))

    if hitung_halte:
        for p in bus.penumpang:
            p.halte_lewat += 1

    antrean = node.antrean
    sisa = bus.kapasitas - len(bus.penumpang)
    naik = 0
    while sisa > 0 and not antrean.is_empty():
        p = antrean.dequeue()
        p.status = DI_BUS
        p.rute = bus.rute
        bus.penumpang.tambah(p)
        catat("  + %s naik (tiket %s)" % (p.nama, p.tiket))
        sisa -= 1
        naik += 1
    if not antrean.is_empty():
        catat("  ! Bus penuh, %d orang masih menunggu" % antrean.size())
    return naik

