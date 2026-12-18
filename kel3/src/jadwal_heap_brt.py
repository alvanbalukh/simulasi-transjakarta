"""
ANGGOTA 4: JADWAL ARMADA BRT TERURUT ETA (integrasi Tree Anggota 2 + MinHeap)
File: src/jadwal_heap_brt.py

Alur:
  Tree (Anggota 2) -> tiap node KORIDOR menjadi 1 bus (FleetBus, Anggota 5)
  -> push ke MinHeap -> delay / tick simulasi -> heap menyusun ulang
  -> Sorted Dynamic Schedule Matrix

CATATAN DATA SIMULASI
Data rute (kode, trayek, wilayah, halte) berasal dari tree Anggota 2.
Jarak, kecepatan, dan jam berangkat TIDAK ada di data tersebut, jadi
dibuat dengan aturan tetap di bawah (estimasi simulasi, bukan data resmi).
"""
from kel3.src.min_heap import MinHeap
from kel3.src.schedule import FleetBus as BusBRT

JAM_MULAI = "06:00"        # jam berangkat bus pertama
JEDA_BERANGKAT = 3         # menit antar keberangkatan bus
KECEPATAN_REGULER = 20     # km/jam
KECEPATAN_EXPRESS = 30     # km/jam (kode berawalan L, atau trayek EXPRESS)

HIJAU, KUNING, ABU, RESET, TEBAL = "\033[92m", "\033[93m", "\033[90m", "\033[0m", "\033[1m"


def ke_menit(jam):
    h, m = jam.split(":")
    return int(h) * 60 + int(m)


def ke_jam(menit):
    return f"{(menit // 60) % 24:02d}:{menit % 60:02d}"


def _jarak_estimasi(kode, jumlah_halte):
    """4-8 km per ruas, tetap (deterministik) untuk tiap kode rute."""
    per_ruas = 4 + sum(ord(c) for c in kode) % 5
    return per_ruas * max(jumlah_halte - 1, 1)


class ModulHeapBRT:
    """Class utama Anggota 4. Menerima root dari ModulZonaBRT (Anggota 2)."""

    def __init__(self, root):
        if root is None:
            raise ValueError("Root Tree BRT tidak boleh kosong.")
        self.root = root
        self.muat()

    def muat(self):
        """Bangun armada dari tree dan masukkan semua ke heap."""
        self.heap = MinHeap()
        self.armada = []
        self.sudah_tiba = []
        self.jam = ke_menit(JAM_MULAI)
        urutan = 0
        for wilayah in self.root.daftar_anak():
            for kor in wilayah.daftar_anak():
                halte = [h.nama for h in kor.daftar_anak()]
                if not halte:
                    continue
                express = kor.kode_rute.upper().startswith("L") or "EXPRESS" in (kor.info_tambahan or "").upper()
                bus = BusBRT(
                    kode=kor.kode_rute,
                    trayek=kor.info_tambahan,
                    wilayah=wilayah.nama,
                    terminal=halte[0],
                    tujuan=halte[-1],
                    jarak=_jarak_estimasi(kor.kode_rute, len(halte)),
                    kecepatan=KECEPATAN_EXPRESS if express else KECEPATAN_REGULER,
                    berangkat=ke_menit(JAM_MULAI) + JEDA_BERANGKAT * urutan,
                )
                urutan += 1
                self.armada.append(bus)
                self.heap.push(bus)

    def cari_bus(self, kode):
        kode = str(kode).strip().upper()
        for b in self.armada:
            if b.kode.upper() == kode:
                return b
        return None

    def tambah_delay(self, kode, menit):
        """Tambah delay lalu heap menyusun ulang. Hasil: bus, atau None bila gagal."""
        bus = self.cari_bus(kode)
        if bus is None or bus.tiba:
            return None
        bus.update_delay(menit)
        self.heap.perbarui(bus)
        return bus

    def tick(self, menit=5):
        """Waktu simulasi maju. Bus ber-ETA <= waktu sekarang di-pop (tiba)."""
        self.jam += menit
        baru = []
        while not self.heap.is_empty() and self.heap.peek().eta <= self.jam:
            bus = self.heap.pop()
            bus.tiba = True
            self.sudah_tiba.append(bus)
            baru.append(bus)
        return baru

    def jadwal(self, n=None):
        hasil = self.heap.urutan()
        return hasil if n is None else hasil[:n]

    def render_jadwal(self, n=10):
        semua = self.heap.urutan()
        baris = [
            f"{TEBAL}=== SORTED DYNAMIC SCHEDULE MATRIX (urut ETA) ==={RESET}",
            f"Jam simulasi: {ke_jam(self.jam)} | Menunggu: {len(semua)} | Sudah tiba: {len(self.sudah_tiba)}",
            f"{'No':<4}{'Kode':<7}{'Terminal':<17}{'Tujuan':<22}{'Berangkat':<10}{'Delay':<7}{'ETA':<6}",
        ]
        for i, b in enumerate(semua[:n], 1):
            warna = HIJAU if i == 1 else (KUNING if b.delay_menit else "")
            baris.append(
                f"{warna}{i:<4}{b.kode:<7}{b.terminal[:16]:<17}{b.tujuan[:21]:<22}"
                f"{ke_jam(b.berangkat):<10}+{b.delay_menit:<6}{ke_jam(b.eta):<6}{RESET}"
            )
        if len(semua) > n:
            baris.append(f"{ABU}... {len(semua) - n} bus lain{RESET}")
        return "\n".join(baris)

    def render_heap(self, n=7):
        h = self.heap.heap
        baris = [f"Isi heap (array, {len(h)} bus), {n} pertama:"]
        for i, b in enumerate(h[:n]):
            anak = [h[k].kode for k in (2 * i + 1, 2 * i + 2) if k < len(h)]
            baris.append(f"  [{i}] {b.kode} ({ke_jam(b.eta)}) -> anak: {anak if anak else '-'}")
        return "\n".join(baris)
