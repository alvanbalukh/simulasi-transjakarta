"""
ANGGOTA 2: MULTI-WAY TREE ZONA KOTA (RUTE BRT)
Branch: tim3/feat-tree | File: src/zone_tree.py

Struktur Data:
- Multi-way Tree (N-ary Tree) manual tanpa library tree bawaan:
  * `anak` : pointer ke anak pertama (first-child)
  * `adik` : pointer ke saudara kandung berikutnya (next-sibling)

Hierarki:
- KOTA -> KECAMATAN / WILAYAH -> KORIDOR BRT -> SUB-HALTE
"""

# Daftar rute BRT sesuai data referensi BRT (kode rute, trayek, wilayah/kecamatan, sub-halte utama)
RUTE_BRT = [
    ("1", "BLOK M - KOTA", "Kebayoran Baru & Tamansari", ["Blok M", "CSW", "Kota"]),
    ("2", "PULO GADUNG - MONUMEN NASIONAL", "Pulo Gadung & Gambir", ["Pulo Gadung", "Senen", "Monumen Nasional"]),
    ("2A", "PULO GADUNG - RAWA BUAYA", "Pulo Gadung & Cengkareng", ["Pulo Gadung", "Harmoni", "Rawa Buaya"]),
    ("3", "KALIDERES - MONUMEN NASIONAL VIA VETERAN", "Kalideres & Gambir", ["Kalideres", "Veteran", "Monumen Nasional"]),
    ("3F", "KALIDERES - SENAYAN BANK JAKARTA", "Kalideres & Tanah Abang", ["Kalideres", "Grogol", "Senayan Bank Jakarta"]),
    ("3H", "DAMAI - KOTA", "Tambora & Tamansari", ["Damai", "Duri", "Kota"]),
    ("4", "PULO GADUNG - GALUNGGUNG", "Pulo Gadung & Setiabudi", ["Pulo Gadung", "Matraman", "Galunggung"]),
    ("4D", "PULO GADUNG - KUNINGAN", "Pulo Gadung & Setiabudi", ["Pulo Gadung", "Kuningan", "Karet"]),
    ("5", "KAMPUNG MELAYU - ANCOL", "Jatinegara & Pademangan", ["Kampung Melayu", "Senen", "Ancol"]),
    ("5C", "CILILITAN - JUANDA", "Kramat Jati & Sawah Besar", ["Cililitan", "Matraman", "Juanda"]),
    ("6", "RAGUNAN - GALUNGGUNG", "Pasar Minggu & Setiabudi", ["Ragunan", "Kuningan", "Galunggung"]),
    ("6A", "RAGUNAN - BALAI KOTA VIA KUNINGAN", "Pasar Minggu & Gambir", ["Ragunan", "Kuningan", "Balai Kota"]),
    ("6B", "RAGUNAN - BALAI KOTA VIA SEMANGGI", "Pasar Minggu & Gambir", ["Ragunan", "Semanggi", "Balai Kota"]),
    ("6V", "RAGUNAN - SENAYAN BANK JAKARTA", "Pasar Minggu & Kebayoran Baru", ["Ragunan", "Blok M", "Senayan Bank Jakarta"]),
    ("7", "KAMPUNG MELAYU - KAMPUNG RAMBUTAN", "Jatinegara & Ciracas", ["Kampung Melayu", "PGC", "Kampung Rambutan"]),
    ("7F", "KAMPUNG RAMBUTAN - JUANDA VIA CEMPAKA PUTIH", "Ciracas & Sawah Besar", ["Kampung Rambutan", "Cempaka Putih", "Juanda"]),
    ("8", "LEBAK BULUS - PASAR BARU", "Cilandak & Sawah Besar", ["Lebak Bulus", "Pondok Indah", "Pasar Baru"]),
    ("9", "PINANG RANTI - PLUIT", "Makasar & Penjaringan", ["Pinang Ranti", "Cawang", "Pluit"]),
    ("9A", "CILILITAN - GROGOL", "Kramat Jati & Grogol Petamburan", ["Cililitan", "Cawang", "Grogol"]),
    ("9C", "PINANG RANTI - BUNDARAN SENAYAN", "Makasar & Kebayoran Baru", ["Pinang Ranti", "Semanggi", "Bundaran Senayan"]),
    ("9N", "PINANG RANTI - SIMPANG CAWANG", "Makasar & Jatinegara", ["Pinang Ranti", "Halim", "Simpang Cawang"]),
    ("10", "TANJUNG PRIOK - PGC", "Tanjung Priok & Kramat Jati", ["Tanjung Priok", "Cempaka Putih", "PGC"]),
    ("10H", "TANJUNG PRIOK - BUNDARAN SENAYAN", "Tanjung Priok & Kebayoran Baru", ["Tanjung Priok", "Kuningan", "Bundaran Senayan"]),
    ("11", "PULO GEBANG - KAMPUNG MELAYU", "Cakung & Jatinegara", ["Pulo Gebang", "Klender", "Kampung Melayu"]),
    ("12", "PLUIT - TANJUNG PRIOK", "Penjaringan & Tanjung Priok", ["Pluit", "Ancol", "Tanjung Priok"]),
    ("13", "CILEDUG - TEGAL MAMPANG", "Kebayoran Lama & Mampang Prapatan", ["Ciledug", "CSW", "Tegal Mampang"]),
    ("13B", "PURI BETA - PANCORAN", "Ciledug & Pancoran", ["Puri Beta", "CSW", "Pancoran"]),
    ("13E", "PURI BETA - FLYOVER KUNINGAN", "Ciledug & Setiabudi", ["Puri Beta", "Kuningan", "Flyover Kuningan"]),
    ("14", "JAKARTA INTERNATIONAL STADIUM - SENEN", "Tanjung Priok & Senen", ["JIS", "Sunter", "Senen"]),
    ("L13E", "PURI BETA - FLYOVER KUNINGAN (EXPRESS)", "Ciledug & Setiabudi", ["Puri Beta", "Flyover Kuningan"]),
]


class ZoneNode:
    """Satu simpul pada Multi-way Tree menggunakan pointer `anak` dan `adik`."""

    def __init__(self, nama, level, info_tambahan=None, kode_rute=None):
        self.nama = nama
        self.level = level.upper()
        self.info_tambahan = info_tambahan
        self.kode_rute = kode_rute
        self.anak = None
        self.adik = None

    def tambah_anak(self, node_baru):
        """Menambahkan node anak ke posisi paling akhir pada rantai `adik`."""
        if not isinstance(node_baru, ZoneNode):
            raise TypeError("node_baru harus berupa instance ZoneNode")

        if self.anak is None:
            self.anak = node_baru
        else:
            curr = self.anak
            while curr.adik is not None:
                curr = curr.adik
            curr.adik = node_baru
        return node_baru

    def daftar_anak(self):
        """Mengembalikan daftar seluruh anak langsung dari node ini."""
        hasil = []
        curr = self.anak
        while curr is not None:
            hasil.append(curr)
            curr = curr.adik
        return hasil

    def __repr__(self):
        detail = f" ({self.info_tambahan})" if self.info_tambahan else ""
        return f"[{self.level}] {self.nama}{detail}"


def dfs_traversal(node, hasil=None):
    """Menelusuri tree secara Depth-First Search (pre-order: node -> anak -> adik)."""
    if hasil is None:
        hasil = []
    if node is None:
        return hasil

    hasil.append(node)
    if node.anak is not None:
        dfs_traversal(node.anak, hasil)
    if node.adik is not None:
        dfs_traversal(node.adik, hasil)
    return hasil


def cari_node_by_nama(root, nama, level=None):
    """Mencari node pertama yang cocok dengan nama (dan opsional level) via DFS."""
    target = nama.strip().lower()
    target_level = level.upper() if level else None
    for node in dfs_traversal(root):
        if node.nama.strip().lower() == target:
            if target_level is None or node.level == target_level:
                return node
    return None


def bangun_tree_brt(data_rute=RUTE_BRT, nama_kota="Jaringan BRT Kota"):
    """
    Membangun Multi-way Tree dari daftar rute BRT:
    KOTA -> KECAMATAN/WILAYAH -> KORIDOR BRT -> SUB-HALTE
    """
    root = ZoneNode(nama_kota, "KOTA", f"{len(data_rute)} Rute BRT")
    peta_wilayah = {}

    for kode, trayek, wilayah, halte_list in data_rute:
        kunci_wilayah = wilayah.strip().lower()
        if kunci_wilayah not in peta_wilayah:
            node_wilayah = ZoneNode(wilayah, "KECAMATAN", "Zona Layanan BRT")
            root.tambah_anak(node_wilayah)
            peta_wilayah[kunci_wilayah] = node_wilayah
        else:
            node_wilayah = peta_wilayah[kunci_wilayah]

        node_koridor = ZoneNode(
            f"KORIDOR {kode}",
            "KORIDOR",
            trayek,
            kode_rute=kode,
        )
        for idx, halte in enumerate(halte_list, start=1):
            node_koridor.tambah_anak(ZoneNode(halte, "SUB-HALTE", f"Halte {idx}"))

        node_wilayah.tambah_anak(node_koridor)

    return root


def format_city_zone_tree(root, max_koridor_per_wilayah=None):
    """Menghasilkan teks City Zone Tree View untuk terminal maupun dashboard integrasi."""
    if root is None:
        return ""

    baris = []
    info_root = f" ({root.info_tambahan})" if root.info_tambahan else ""
    baris.append(f"[{root.level}] {root.nama}{info_root}")

    for kec in root.daftar_anak():
        info_kec = f" ({kec.info_tambahan})" if kec.info_tambahan else ""
        baris.append(f"  ├── [{kec.level}] {kec.nama}{info_kec}")

        daftar_kor = kec.daftar_anak()
        if max_koridor_per_wilayah is not None:
            daftar_kor = daftar_kor[:max_koridor_per_wilayah]

        for kor in daftar_kor:
            info_kor = f" ({kor.info_tambahan})" if kor.info_tambahan else ""
            baris.append(f"  │   ├── [{kor.level}] {kor.nama}{info_kor}")

            for halte in kor.daftar_anak():
                info_halte = f" ({halte.info_tambahan})" if halte.info_tambahan else ""
                baris.append(f"  │   │   └── [{halte.level}] {halte.nama}{info_halte}")

    return "\n".join(baris)


def cetak_tree(root, max_koridor_per_wilayah=None):
    """Mencetak City Zone Tree View ke konsol."""
    print(format_city_zone_tree(root, max_koridor_per_wilayah=max_koridor_per_wilayah))


if __name__ == "__main__":
    tree_brt = bangun_tree_brt()
    print("=== CITY ZONE TREE VIEW (RUTE BRT - SAMPEL 2 KORIDOR/WILAYAH) ===")
    cetak_tree(tree_brt, max_koridor_per_wilayah=2)
    print(f"\nTotal node terjelajahi (DFS): {len(dfs_traversal(tree_brt))}")
    