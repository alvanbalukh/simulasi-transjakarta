
"""""
ANGGOTA 3: BREADTH-FIRST SEARCH (BFS)
Traversal Koridor dan Rute TransJakarta BRT.

Integrasi dengan:
- src/zone_tree.py
- src/integrasi_tree_brt.py

Menggunakan struktur ZoneNode milik Anggota 2.
"""""

from collections import deque


# ==================================================
# 1. BFS TRAVERSAL MULTI-WAY TREE
# ==================================================

def bfs_traversal_tree(root):
    """
    Menelusuri Multi-way Tree menggunakan Breadth-First Search.

    Urutan penelusuran:
    KOTA -> WILAYAH -> KORIDOR -> SUB-HALTE
    """

    if root is None:
        return []

    hasil = []
    antrean = deque([root])

    while antrean:
        node = antrean.popleft()
        hasil.append(node)

        # Memasukkan seluruh anak ke dalam antrean.
        for anak in node.daftar_anak():
            antrean.append(anak)

    return hasil


# ==================================================
# 2. MENCARI KORIDOR DENGAN BFS
# ==================================================

def cari_koridor_bfs(root, kode_rute):
    """
    Mencari koridor berdasarkan kode rute.
    Contoh: 1, 2, 2A, 3F, 13E, L13E.
    """

    if root is None:
        return None

    target = str(kode_rute).strip().upper()
    antrean = deque([root])

    while antrean:
        node = antrean.popleft()

        if node.level == "KORIDOR":
            if str(node.kode_rute).strip().upper() == target:
                return node

        for anak in node.daftar_anak():
            antrean.append(anak)

    return None


# ==================================================
# 3. MEMBUAT GRAF HUBUNGAN ANTARKORIDOR
# ==================================================

def bangun_graf_koridor(root):
    """
    Membuat graf hubungan antarkoridor.

    Dua koridor dianggap terhubung apabila mempunyai
    minimal satu sub-halte dengan nama yang sama.

    Data koridor dan halte diambil dari Multi-way Tree
    milik Anggota 2.
    """

    koridor = [
        node for node in bfs_traversal_tree(root)
        if node.level == "KORIDOR"
    ]

    graf = {}

    halte_koridor = {}

    # Mengumpulkan halte dari setiap koridor.
    for node in koridor:
        kode = node.kode_rute

        graf[kode] = []

        halte_koridor[kode] = {
            halte.nama.strip().casefold()
            for halte in node.daftar_anak()
        }

    # Memeriksa kesamaan halte antarkoridor.
    daftar_kode = list(halte_koridor.keys())

    for i in range(len(daftar_kode)):
        for j in range(i + 1, len(daftar_kode)):

            kode_a = daftar_kode[i]
            kode_b = daftar_kode[j]

            halte_sama = (
                halte_koridor[kode_a]
                & halte_koridor[kode_b]
            )

            if halte_sama:
                graf[kode_a].append(kode_b)
                graf[kode_b].append(kode_a)

    return graf


# ==================================================
# 4. BFS TRAVERSAL GRAF KORIDOR
# ==================================================

def traversal_graf_bfs(root, kode_awal):
    """
    Menelusuri hubungan antarkoridor menggunakan BFS.

    Dimulai dari kode koridor yang dipilih.
    """

    graf = bangun_graf_koridor(root)

    if kode_awal not in graf:
        return []

    hasil = []
    antrean = deque([kode_awal])

    dikunjungi = {kode_awal}

    while antrean:

        koridor = antrean.popleft()
        hasil.append(koridor)

        for tetangga in graf[koridor]:

            if tetangga not in dikunjungi:

                dikunjungi.add(tetangga)
                antrean.append(tetangga)

    return hasil


# ==================================================
# 5. MENCARI JALUR ANTARKORIDOR DENGAN BFS
# ==================================================

def bfs_rute(root, kode_awal, kode_tujuan):
    """
    Mencari jalur antarkoridor menggunakan BFS.

    Menghasilkan jalur dengan jumlah perpindahan
    antarkoridor paling sedikit berdasarkan graf
    hubungan halte yang tersedia.
    """

    graf = bangun_graf_koridor(root)

    if kode_awal not in graf or kode_tujuan not in graf:
        return []

    antrean = deque([kode_awal])

    dikunjungi = {kode_awal}

    induk = {
        kode_awal: None
    }

    while antrean:

        sekarang = antrean.popleft()

        # Tujuan ditemukan.
        if sekarang == kode_tujuan:

            jalur = []
            node = kode_tujuan

            while node is not None:
                jalur.append(node)
                node = induk[node]

            return jalur[::-1]

        # Memeriksa koridor yang terhubung.
        for tetangga in graf[sekarang]:

            if tetangga not in dikunjungi:

                dikunjungi.add(tetangga)
                induk[tetangga] = sekarang

                antrean.append(tetangga)

    return []


# ==================================================
# 6. MENAMPILKAN DETAIL JALUR
# ==================================================

def detail_rute_bfs(root, kode_awal, kode_tujuan):
    """
    Menampilkan detail setiap koridor pada hasil BFS.
    """

    jalur = bfs_rute(root, kode_awal, kode_tujuan)

    if not jalur:
        return []

    hasil = []

    for kode in jalur:

        node = cari_koridor_bfs(root, kode)

        if node is not None:

            hasil.append({
                "kode_rute": node.kode_rute,
                "nama_koridor": node.nama,
                "trayek": node.info_tambahan,
                "halte": [
                    halte.nama
                    for halte in node.daftar_anak()
                ]
            })

    return hasil


# ==================================================
# 7. CLASS MODUL BFS ANGGOTA 3
# ==================================================

class ModulBFSBRT:
    """
    Class utama Anggota 3 untuk integrasi proyek.

    Menggunakan root dari ModulZonaBRT milik Anggota 2.
    """

    def __init__(self, root):

        if root is None:
            raise ValueError("Root Tree BRT tidak boleh kosong.")

        self.root = root

    def traversal_tree(self):
        return bfs_traversal_tree(self.root)

    def daftar_koridor(self):
        return [
            node for node in self.traversal_tree()
            if node.level == "KORIDOR"
        ]

    def cari_koridor(self, kode_rute):
        return cari_koridor_bfs(
            self.root, kode_rute
        )

    def graf_koridor(self):
        return bangun_graf_koridor(self.root)

    def traversal_rute(self, kode_awal):
        return traversal_graf_bfs(
            self.root, kode_awal
        )

    def cari_jalur(self, kode_awal, kode_tujuan):
        return bfs_rute(
            self.root, kode_awal, kode_tujuan
        )

    def detail_jalur(self, kode_awal, kode_tujuan):
        return detail_rute_bfs(
            self.root, kode_awal, kode_tujuan
        )

    def render_traversal_tree(self):
        """
        Menghasilkan tampilan hasil BFS Tree.
        """

        hasil = []

        for node in self.traversal_tree():

            indentasi = {
                "KOTA": "",
                "KECAMATAN": "  ",
                "KORIDOR": "    ",
                "SUB-HALTE": "      "
            }.get(node.level, "")

            tambahan = (
                f" ({node.info_tambahan})"
                if node.info_tambahan else ""
            )

            hasil.append(
                f"{indentasi}[{node.level}] "
                f"{node.nama}{tambahan}"
            )

        return "\n".join(hasil)

    def render_traversal_rute(self, kode_awal):
        """
        Menampilkan hasil penelusuran graf koridor.
        """

        hasil = self.traversal_rute(kode_awal)

        if not hasil:
            return "Koridor tidak ditemukan atau tidak terhubung."

        return " -> ".join(
            f"Koridor {kode}"
            for kode in hasil
        )


# ==================================================
# 8. PENGUJIAN MODUL ANGGOTA 3
# ==================================================

if __name__ == "__main__":

    from kel3.src.integrasi_tree_brt import ModulZonaBRT

    # Mengambil tree dari Anggota 2.
    zona = ModulZonaBRT()

    # Menghubungkan tree dengan BFS Anggota 3.
    bfs = ModulBFSBRT(zona.root)

    print("=" * 55)
    print("       ANGGOTA 3 - BFS TRANSJAKARTA BRT")
    print("=" * 55)

    print("\n1. HASIL BFS TRAVERSAL TREE")
    print("-" * 55)

    print(bfs.render_traversal_tree())

    print("\n2. DAFTAR KORIDOR BRT")
    print("-" * 55)

    for node in bfs.daftar_koridor():
        print(f"{node.kode_rute} - {node.info_tambahan}")

    print("\n3. TRAVERSAL GRAF KORIDOR DARI RUTE 1")
    print("-" * 55)

    print(bfs.render_traversal_rute("1"))

    print("\n4. PENCARIAN JALUR RUTE 1 KE RUTE 2A")
    print("-" * 55)

    jalur = bfs.cari_jalur("1", "2A")

    if jalur:

        print("Jalur ditemukan:")
        print(" -> ".join(jalur))

        print("\nDetail jalur:")

        for item in bfs.detail_jalur("1", "2A"):

            print(f"\nKode       : {item['kode_rute']}")
            print(f"Koridor    : {item['nama_koridor']}")
            print(f"Trayek     : {item['trayek']}")
            print(f"Halte      : {' -> '.join(item['halte'])}")

    else:
        print("Jalur tidak ditemukan berdasarkan data yang tersedia.")

    print("\n" + "=" * 55)
    print("             PENGUJIAN BFS SELESAI")
    print("=" * 55)

