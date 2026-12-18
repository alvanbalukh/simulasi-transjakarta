"""
ADAPTER INTEGRASI MODUL ANGGOTA 2 (MULTI-WAY TREE BRT)
Untuk dihubungkan ke alur utama / dashboard akhir proyek Tim 3.
"""

from kel3.src.zone_tree import (
    RUTE_BRT,
    bangun_tree_brt,
    cari_node_by_nama,
    dfs_traversal,
    format_city_zone_tree,
)


class ModulZonaBRT:
    """Pembungkus operasional modul Tree zona BRT untuk integrasi proyek."""

    def __init__(self, data_rute=RUTE_BRT, nama_kota="Jaringan BRT Kota"):
        self.data_rute = data_rute
        self.root = bangun_tree_brt(data_rute=data_rute, nama_kota=nama_kota)

    def ringkasan_status(self):
        semua_node = dfs_traversal(self.root)
        total_koridor = sum(1 for n in semua_node if n.level == "KORIDOR")
        total_halte = sum(1 for n in semua_node if n.level == "SUB-HALTE")
        return {
            "kota": self.root.nama,
            "total_wilayah": len(self.root.daftar_anak()),
            "total_koridor_brt": total_koridor,
            "total_sub_halte": total_halte,
        }

    def daftar_koridor_pada_halte(self, nama_halte):
        """Mengembalikan daftar koridor BRT yang melewati nama sub-halte tertentu."""
        target = nama_halte.strip().lower()
        koridor_cocok = []
        for node in dfs_traversal(self.root):
            if node.level == "KORIDOR":
                halte_anak = [h.nama.strip().lower() for h in node.daftar_anak()]
                if target in halte_anak and node.nama not in koridor_cocok:
                    koridor_cocok.append(node.nama)
        return koridor_cocok

    def render_panel_dashboard(self, fokus_koridor=None):
        """Menghasilkan blok teks ringkas untuk output akhir proyek."""
        status = self.ringkasan_status()
        baris = [
            f"ZONA KOTA (MULTI-WAY TREE BRT): {status['kota']} "
            f"[{status['total_wilayah']} Wilayah | {status['total_koridor_brt']} Koridor | {status['total_sub_halte']} Sub-Halte]"
        ]
        if fokus_koridor:
            node_kor = cari_node_by_nama(self.root, fokus_koridor, level="KORIDOR")
            if node_kor:
                trayek = f" - {node_kor.info_tambahan}" if node_kor.info_tambahan else ""
                halte_urutan = " -> ".join(h.nama for h in node_kor.daftar_anak())
                baris.append(f"  Fokus {node_kor.nama}{trayek}: {halte_urutan}")
        else:
            baris.append(format_city_zone_tree(self.root, max_koridor_per_wilayah=1))
        return "\n".join(baris)


if __name__ == "__main__":
    modul = ModulZonaBRT()
    print(modul.render_panel_dashboard(fokus_koridor="KORIDOR 1"))
    print("Koridor melewati CSW:", modul.daftar_koridor_pada_halte("CSW"))
