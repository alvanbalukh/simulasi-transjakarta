"""
menu.py - Input keyboard (tanpa Enter) + dialog interaktif.
Mendukung Windows (msvcrt) dan Linux/macOS (termios).
"""
import sys
import time

from kel2.src.ticket.errors import TiketError, SaldoKurangError
from kel2.src.ticket.kartu import rupiah, TOPUP_MIN
from kel2.src.ticket.pembayaran import hitung_biaya

try:
    import msvcrt
    WINDOWS = True
except ImportError:
    WINDOWS = False
    import select
    import termios
    import tty


class Keyboard:
    def __init__(self):
        self._lama = None
        self._tty = sys.stdin.isatty()

    def mulai(self):
        if not WINDOWS and self._tty:
            self._lama = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())

    def selesai(self):
        if not WINDOWS and self._lama is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self._lama)

    def tombol(self, timeout=None):
        """Return 1 karakter huruf besar / ' ' ; None jika timeout."""
        if not self._tty:                       # fallback bila di-pipe
            baris = sys.stdin.readline()
            return baris[:1].upper() if baris else "Q"
        akhir = None if timeout is None else time.time() + timeout
        while True:
            if WINDOWS:
                if msvcrt.kbhit():
                    c = msvcrt.getwch()
                    if c in ("\x00", "\xe0"):
                        msvcrt.getwch()
                        continue
                    return c.upper()
                time.sleep(0.03)
            else:
                sisa = None if akhir is None else max(0, akhir - time.time())
                r, _, _ = select.select([sys.stdin], [], [], sisa)
                if r:
                    return sys.stdin.read(1).upper()
            if akhir is not None and time.time() >= akhir:
                return None

    def tanya(self, prompt):
        """Input teks biasa (mode normal sementara)."""
        if not WINDOWS and self._lama is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self._lama)
        try:
            return input(prompt).strip()
        finally:
            if not WINDOWS and self._lama is not None:
                tty.setcbreak(sys.stdin.fileno())


def _bersih():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def _pilih_nomor(kb, judul, pilihan):
    print(judul)
    for i, teks in enumerate(pilihan, 1):
        print("  %d. %s" % (i, teks))
    jawab = kb.tanya("Pilih nomor: ")
    if not jawab.isdigit() or not 1 <= int(jawab) <= len(pilihan):
        raise TiketError("Pilihan tidak valid.")
    return int(jawab) - 1


def _daftar_rute(s):
    out = []
    for r in s.rute:
        out.append(r)
    return out


def _topup_wajib(s, kb, kartu, kurang):
    """Saldo tidak cukup -> tawarkan TOP-UP langsung. Kosong = batal."""
    print("\n!!! SALDO TIDAK CUKUP !!!")
    print("  Kartu %s %s | saldo %s | dibutuhkan %s | kekurangan %s" % (
        kartu.nomor, kartu.nama, rupiah(kartu.saldo),
        rupiah(kartu.saldo + kurang), rupiah(kurang)))
    jawab = kb.tanya("Nominal top-up (min %s, kosongkan = batal): " % rupiah(TOPUP_MIN))
    if jawab == "":
        raise TiketError("Top-up dibatalkan.")
    if not jawab.isdigit():
        raise TiketError("Nominal harus angka.")
    s.topup(kartu.nomor, int(jawab))


def _coba_topup(s, kb, aksi):
    """Jalankan aksi; bila saldo kurang -> top-up lalu ulangi sekali."""
    try:
        return aksi()
    except SaldoKurangError as e:
        _topup_wajib(s, kb, e.kartu, e.kurang)
        return aksi()


def dialog_tap_in(s, kb):
    _bersih()
    print("=== TAP-IN KARTU DI HALTE (tarif flat %s per perjalanan) ===" % rupiah(s.tarif))
    print("Pilih halte asal. Saldo dipotong otomatis saat turun [D]; transit lewat [X].\n")
    for k in s.kartu:
        print("  Kartu %s  %-8s saldo %s" % (k.nomor, k.nama, rupiah(k.saldo)))
    nomor = kb.tanya("\nNomor kartu: ")
    rutes = _daftar_rute(s)
    ir = _pilih_nomor(kb, "\nRute:", [r.nama for r in rutes])
    rute = rutes[ir]
    halte = [n.nama + ("  (TRANSIT)" if s.adalah_transit(n) else "") for n in rute]
    ia = _pilih_nomor(kb, "\nHalte ASAL tap-in:", halte)
    asal = list(rute)[ia].nama
    trx = _coba_topup(s, kb, lambda: s.tap_in(nomor, rute.id, asal))
    return "Tap-in berhasil: tiket %s (%s di %s), saldo %s" % (
        trx.kode, trx.penumpang.nama, asal, rupiah(trx.penumpang.kartu.saldo))


def _daftar_penumpang_bus(s, hanya_transit=False):
    ada = 0
    for p, bus in s.penumpang_di_bus():
        if hanya_transit and not s.adalah_transit(bus.posisi):
            continue
        ada += 1
        print("  Tiket %s | Kartu %s %-8s | %s di Halte %-14s | %d halte | biaya %s%s" % (
            p.tiket, p.kartu.nomor, p.nama, bus.id, bus.posisi.nama, p.halte_lewat,
            rupiah(hitung_biaya(s.tarif)),
            " | TRANSIT" if s.adalah_transit(bus.posisi) else ""))
    return ada


def dialog_turun(s, kb):
    """TURUN DARI BUS: pilih penumpang (nomor tiket atau nomor kartu)."""
    _bersih()
    print("=== TURUN DARI BUS ===")
    print("Pilih penumpang yang turun di halte tempat bus berada sekarang.\n")
    if _daftar_penumpang_bus(s) == 0:
        raise TiketError("Tidak ada penumpang di dalam bus.")
    ident = kb.tanya("\nNomor tiket (TRX-xxx) atau nomor kartu penumpang: ")
    p, bus = _coba_topup(s, kb, lambda: s.turun(ident))
    return "%s turun di %s (%d halte). Tarif flat dipotong %s, sisa saldo %s" % (
        p.nama, p.tujuan.nama, p.halte_lewat, rupiah(p.biaya),
        rupiah(p.kartu.saldo))


def dialog_transit(s, kb):
    """PINDAH KORIDOR di halte transit (tanpa bayar lagi)."""
    _bersih()
    print("=== TRANSIT: PINDAH KORIDOR (tiket sama, bayar saat turun) ===")
    print("Hanya penumpang yang bus-nya sedang di halte transit.\n")
    if _daftar_penumpang_bus(s, hanya_transit=True) == 0:
        raise TiketError("Tidak ada bus yang sedang berhenti di halte transit.")
    ident = kb.tanya("\nNomor tiket (TRX-xxx) atau nomor kartu penumpang: ")
    p, bus = s.cari_aktif(ident)
    if p is None or bus is None:
        raise TiketError("Penumpang tidak ditemukan di dalam bus.")
    pilihan = s.pilihan_transit(bus.posisi)
    if not pilihan:
        raise TiketError("Halte %s bukan halte transit." % bus.posisi.nama)
    it = _pilih_nomor(kb, "\nPindah ke koridor:", [r.nama for r, _ in pilihan])
    s.pindah_koridor(ident, pilihan[it][0].id)
    return "%s (%s) transit di %s -> %s." % (
        p.nama, p.tiket, bus.posisi.nama, pilihan[it][0].nama)


def dialog_topup(s, kb):
    _bersih()
    print("=== TOP-UP SALDO KARTU (di loket / minimarket) ===\n")
    for k in s.kartu:
        print("  Kartu %s  %-8s saldo %s" % (k.nomor, k.nama, rupiah(k.saldo)))
    nomor = kb.tanya("\nNomor kartu: ")
    nominal = kb.tanya("Nominal top-up (min Rp10.000): ")
    if not nominal.isdigit():
        raise TiketError("Nominal harus angka.")
    k = s.topup(nomor, int(nominal))
    return "Top-up berhasil. Saldo %s: %s" % (k.nama, rupiah(k.saldo))


def dialog_kartu_baru(s, kb):
    _bersih()
    print("=== BELI KARTU BARU (di loket) ===\n")
    nama = kb.tanya("Nama pemilik: ")
    if not nama:
        raise TiketError("Nama tidak boleh kosong.")
    saldo = kb.tanya("Saldo awal (min Rp10.000): ")
    if not saldo.isdigit():
        raise TiketError("Nominal harus angka.")
    k = s.kartu_baru(nama, int(saldo))
    return "Kartu %s atas nama %s diterbitkan." % (k.nomor, k.nama)

