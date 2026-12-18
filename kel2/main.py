""" main.py - Titik awal program (Queue & Stack) - Studi kasus TransJakarta.
(maksimalkan jendela terminal, min. 100x45)
"""
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kel2.src.integration.system import Sistem
from kel2.src.interface.dashboard import render
from kel2.src.interface.menu import (Keyboard, dialog_tap_in, dialog_topup,
                                dialog_kartu_baru, dialog_turun,
                                dialog_transit)
from kel2.src.ticket.errors import TiketError


def penumpang_acak(s):
    """Tombol [P]: tap-in otomatis di halte acak (hanya MASUK; turun tetap
    harus dipilih manual lewat [D])."""
    kandidat = [k for k in s.kartu
                if k.saldo >= s.tarif and s.cari_aktif(k.nomor)[0] is None]
    if not kandidat:
        raise TiketError("Tidak ada kartu yang bebas & saldonya cukup. Lakukan TOP-UP [T].")
    k = random.choice(kandidat)
    r = random.choice([r for r in s.rute])
    node = random.choice([n for n in r])
    trx = s.tap_in(k.nomor, r.id, node.nama)
    return "Penumpang acak: %s tap-in di %s (tiket %s)" % (k.nama, node.nama, trx.kode)


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if sys.platform == "win32":
        os.system("")                              # aktifkan ANSI di CMD
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    s = Sistem("data/rute.json")
    kb = Keyboard()
    kb.mulai()
    auto, pesan, error = False, "Selamat datang! Buat kartu [K], top-up [T], lalu tap-in [B]. Ongkos dipotong saat turun [D].", False
    sys.stdout.write("\033[2J\033[?25l")           # bersihkan layar, sembunyikan kursor
    try:
        while True:
            sys.stdout.write("\033[H" + render(s, pesan, error, auto) + "\033[J")
            sys.stdout.flush()
            pesan, error = "", False
            t = kb.tombol(1.0 if auto else None)
            try:
                if t is None or t == " ":
                    s.tick()
                elif t == "A":
                    auto = not auto
                    pesan = "Mode auto %s" % ("ON (1 detik = 1 menit)" if auto else "OFF")
                elif t == "B":
                    pesan = dialog_tap_in(s, kb)
                elif t == "P":
                    pesan = penumpang_acak(s)
                elif t == "D":
                    pesan = dialog_turun(s, kb)
                elif t == "X":
                    pesan = dialog_transit(s, kb)
                elif t == "T":
                    pesan = dialog_topup(s, kb)
                elif t == "K":
                    pesan = dialog_kartu_baru(s, kb)
                elif t == "U":
                    trx = s.undo()
                    pesan = "UNDO %s dibatalkan (saldo belum terpotong)." % trx.kode
                elif t == "Q":
                    break
            except TiketError as e:
                pesan, error = "GAGAL: %s" % e, True
            if t in ("B", "D", "X", "T", "K"):
                sys.stdout.write("\033[2J")
    finally:
        kb.selesai()
        sys.stdout.write("\033[?25h\033[0m\n")
        print("Terima kasih - sampai jumpa di Halte berikutnya!")


if __name__ == "__main__":
    main()

