"""
dashboard.py - Tampilan konsol (ANSI): peta rute, antrean, stack, kartu, log.
Layar di-redraw dari posisi kursor (0,0) -> tidak berkedip & tidak memanjang.
"""
import re

from kel2.src.queue.halte_queue import MAKS_ANTREAN
from kel2.src.stack.transaksi import DI_BUS, SELESAI
from kel2.src.ticket.kartu import rupiah
from kel2.src.ticket.pembayaran import hitung_biaya

LEBAR = 100
R = "\033[0m"
CYAN, HIJAU, KUNING, MERAH = "\033[36m", "\033[32m", "\033[33m", "\033[31m"
BIRU, TEBAL, REDUP, MAGENTA = "\033[34m", "\033[1m", "\033[2m", "\033[35m"
_ANSI = re.compile(r"\033\[[0-9;]*m")


def _vlen(s):
    return len(_ANSI.sub("", s))


def _baris(teks=""):
    teks = teks if _vlen(teks) <= LEBAR - 2 else _ANSI.sub("", teks)[:LEBAR - 2]
    return "│" + teks + " " * (LEBAR - 2 - _vlen(teks)) + "│"


def _garis(kiri="├", kanan="┤"):
    return kiri + "─" * (LEBAR - 2) + kanan


def _tengah(teks):
    sisa = LEBAR - 2 - _vlen(teks)
    return "│" + " " * (sisa // 2) + teks + " " * (sisa - sisa // 2) + "│"


def _peta_rute(s, rute, daftar_bus):
    """Return list baris: label halte (* = transit), jumlah antrean, 1 baris per bus."""
    teks, jml, pusat = "", "", {}
    for node in rute:
        label = "[" + node.nama + ("*" if s.adalah_transit(node) else "") + "]"
        pusat[node] = len(teks) + len(label) // 2
        n = node.antrean.size()
        sel = ("(%d)" % n).center(len(label)) if n else " " * len(label)
        warna = MERAH if node.antrean.penuh() else KUNING
        jml += warna + sel + R
        teks += label
        if node.next is not None:
            teks += " <=> "
            jml += " " * 5
    baris = [" " + CYAN + TEBAL + teks + R, " " + jml]
    for bus in daftar_bus:
        if bus.rute is not rute:
            continue
        isi = ("▲ %s %s (%d/%d)" % (bus.id, ">>" if bus.arah == 1 else "<<",
                                    len(bus.penumpang), bus.kapasitas))
        mulai = max(0, min(pusat[bus.posisi] - 1, LEBAR - 4 - len(isi)))
        baris.append(" " + " " * mulai + HIJAU + TEBAL + isi + R)
    return baris


def _ringkas(p):
    """Ringkasan perjalanan satu penumpang untuk panel Stack."""
    tr = " (transit %dx)" % p.transfer if p.transfer else ""
    if p.status == SELESAI:
        ket = "SELESAI di %s, %d halte, %s" % (
            p.tujuan.nama, p.halte_lewat, rupiah(p.biaya))
    elif p.status == DI_BUS:
        ket = "DI BUS, %d halte" % p.halte_lewat
    else:
        ket = "%s di %s" % (p.status, p.halte_tunggu.nama)
    return "%s | %s%s" % (p.asal.nama, ket, tr)


MAKS_RUTE_TAMPIL = 4


def _rute_tampil(s):
    """Bila rute banyak (seluruh jalur halte), tampilkan yang AKTIF dulu (ada
    antrean / penumpang di bus), maksimal MAKS_RUTE_TAMPIL. Rute <= batas: semua."""
    semua = list(s.rute)
    if len(semua) <= MAKS_RUTE_TAMPIL:
        return semua, 0
    def aktif(r):
        return (any(n.antrean.size() for n in r) or
                any(len(b.penumpang) for b in s.bus if b.rute is r))
    urut = [r for r in semua if aktif(r)] + [r for r in semua if not aktif(r)]
    tampil = [r for r in semua if r in urut[:MAKS_RUTE_TAMPIL]]
    return tampil, len(semua) - len(tampil)


def render(s, pesan="", pesan_error=False, auto=False):
    out = []
    out.append("┌" + "─" * (LEBAR - 2) + "┐")
    out.append(_tengah(TEBAL + "SMART TRANSJAKARTA - LIVE DASHBOARD (TIM 2: QUEUE & STACK)" + R))
    out.append(_tengah(REDUP + "Waktu simulasi %s  |  Tarif flat %s/perjalanan  |  Auto: %s" % (
        s.jam(), rupiah(s.tarif), "ON" if auto else "OFF") + R))
    # ---- peta rute (Tim 1)
    out.append(_garis())
    out.append(_baris(BIRU + TEBAL + " RUTE BUS LIVE (Double Linked List - Tim 1)   * = halte transit:" + R))
    tampil, sisa_rute = _rute_tampil(s)
    for rute in tampil:
        out.append(_baris(" " + MAGENTA + rute.nama + R))
        for b in _peta_rute(s, rute, s.bus):
            out.append(_baris(b))
    if sisa_rute:
        out.append(_baris(REDUP + " ... +%d koridor lain (tampil bila ada antrean/penumpang)" % sisa_rute + R))
    # ---- antrean halte
    out.append(_garis())
    out.append(_baris(BIRU + TEBAL + " ANTREAN HALTE (Queue - FIFO)  [maks %d/halte]:" % MAKS_ANTREAN + R))
    ada = 0
    for rute in s.rute:
        for node in rute:
            q = node.antrean
            if q.is_empty():
                continue
            ada += 1
            if ada > 4:
                continue
            orang = " -> ".join("%d. %s" % (i + 1, p.nama) for i, p in enumerate(q))
            warna = MERAH + TEBAL if q.penuh() else CYAN
            tanda = " PENUH!" if q.penuh() else ""
            out.append(_baris(" %s%s [%s] (%d)%s%s: %s" % (
                warna, node.nama, rute.id, q.size(), tanda, R, orang)))
    if ada == 0:
        out.append(_baris(REDUP + " (semua halte kosong - tekan [B] atau [P] untuk tap-in)" + R))
    elif ada > 4:
        out.append(_baris(REDUP + " ... +%d antrean lain" % (ada - 4) + R))
    # ---- penumpang di dalam bus
    out.append(_garis())
    dalam = list(s.penumpang_di_bus())
    out.append(_baris(MAGENTA + TEBAL + " PENUMPANG DI BUS (%d)  - pilih yang turun lewat [D], pindah koridor lewat [X]:" % len(dalam) + R))
    for i, (p, bus) in enumerate(dalam):
        if i >= 4:
            out.append(_baris(REDUP + "   ... +%d penumpang lain" % (len(dalam) - 4) + R))
            break
        out.append(_baris("   %s %s %s %s %-6s| dari %-14s| %d halte | tarif %s%s" % (
            bus.id, ">>" if bus.arah == 1 else "<<", p.tiket, p.kartu.nomor, p.nama,
            p.asal.nama, p.halte_lewat,
            rupiah(hitung_biaya(s.tarif)),
            " [transit]" if s.adalah_transit(bus.posisi) else "")))
    if not dalam:
        out.append(_baris(REDUP + "   (tidak ada penumpang di dalam bus)" + R))
    # ---- stack transaksi
    out.append(_garis())
    out.append(_baris(HIJAU + TEBAL + " LOG TRANSAKSI TIKET (Stack - LIFO), total %d:" % s.riwayat.tumpukan.size() + R))
    i = 0
    for trx in s.riwayat.tumpukan:
        i += 1
        if i > 4:
            out.append(_baris(REDUP + "   ... %d transaksi di bawah" % (s.riwayat.tumpukan.size() - 4) + R))
            break
        p = trx.penumpang
        top = "TOP>" if i == 1 else "    "
        out.append(_baris(" %s %s | %-6s | %s" % (top, trx.kode, p.nama, _ringkas(p))))
    if i == 0:
        out.append(_baris(REDUP + " (stack kosong)" + R))
    # ---- kartu
    out.append(_garis())
    kartu = " | ".join("%s %s %s" % (k.nomor, k.nama, rupiah(k.saldo)) for k in s.kartu)
    out.append(_baris(KUNING + TEBAL + " KARTU & SALDO: " + R + kartu))
    # ---- event log
    out.append(_garis())
    out.append(_baris(BIRU + TEBAL + " EVENT LOG:" + R))
    n = 0
    for teks in s.log:
        n += 1
        out.append(_baris(" " + teks))
    for _ in range(7 - n):
        out.append(_baris())
    # ---- pesan & kontrol
    out.append(_garis())
    if pesan:
        out.append(_baris(" " + (MERAH if pesan_error else HIJAU) + TEBAL + pesan + R))
    else:
        out.append(_baris())
    out.append(_baris(" [SPACE] Majukan Waktu | [B] Tap-In | [D] Turun dari Bus | [X] Transit (pindah koridor)"))
    out.append(_baris(" [P] Penumpang Acak (tap-in) | [T] Top-Up | [K] Kartu Baru | [U] Undo Tap-In"))
    out.append(_baris(" [A] Auto ON/OFF | [Q] Keluar"))
    out.append("└" + "─" * (LEBAR - 2) + "┘")
    return "\n".join(out)

