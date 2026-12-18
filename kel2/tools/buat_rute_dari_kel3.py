"""
buat_rute_dari_kel3.py - Membuat data/rute.json dari daftar rute jalur halte
(Kelompok 3: src/zone_tree.py -> RUTE_BRT). TIDAK menggabungkan kode: file
zone_tree.py hanya DIBACA datanya, lalu hasilnya disimpan sebagai JSON Tim 2.

Pemakaian:
    python tools/buat_rute_dari_kel3.py <path>/zone_tree.py [data/rute.json]
"""
import importlib.util
import json
import sys

KAPASITAS_BUS = 6
# Layanan khusus (tidak ada di data kel3), ditambahkan agar tarif Rp15.000 bisa dicoba.
TAMBAHAN = [("SH2", "BLOK M - BANDARA SOEKARNO HATTA", None, ["Blok M", "Bandara Soekarno Hatta"])]


def muat_rute_brt(path_zone_tree):
    spec = importlib.util.spec_from_file_location("zone_tree_kel3", path_zone_tree)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return list(modul.RUTE_BRT)


def bangun(rute_brt, tarif=3500):
    rute, bus = [], []
    for kode, trayek, _wilayah, halte in list(rute_brt) + TAMBAHAN:
        rute.append({"id": kode, "nama": "Koridor %s %s" % (kode, trayek.title()), "halte": list(halte)})
        bus.append({"id": "BUS-%s" % kode, "rute": kode, "mulai": halte[0], "kapasitas": KAPASITAS_BUS})
    return {
        "tarif": tarif,
        "keterangan_tarif": "tarif reguler; aturan lengkap (jam 05.00-07.00, layanan khusus, batas integrasi) di src/ticket/tarif.py",
        "catatan": "Rute dibuat dari RUTE_BRT jalur halte (Kelompok 3) + SH2. Halte bernama sama di dua koridor otomatis menjadi HALTE TRANSIT.",
        "rute": rute, "bus": bus, "kartu_demo": [],
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    keluar = sys.argv[2] if len(sys.argv) > 2 else "data/rute.json"
    data = bangun(muat_rute_brt(sys.argv[1]))
    with open(keluar, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("%d rute, %d bus -> %s" % (len(data["rute"]), len(data["bus"]), keluar))
