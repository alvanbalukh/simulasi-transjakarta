# src/schedule.py
import math


class FleetBus:
    """Armada BRT. ETA = berangkat + ceil(jarak/kecepatan*60) + delay_menit."""

    def __init__(self, kode, trayek, wilayah, terminal, tujuan,
                 jarak, kecepatan, berangkat):
        self.id = f"BRT-{kode}"
        self.kode = self.koridor = kode
        self.trayek, self.wilayah = trayek, wilayah
        self.terminal, self.tujuan = terminal, tujuan
        self.jarak, self.kecepatan, self.berangkat = jarak, kecepatan, berangkat
        self.delay_menit = 0
        self.tiba = False
        self.eta = 0
        self.hitung_eta()

    @property
    def delay(self):                      # alias agar cocok dengan modul Anggota 4
        return self.delay_menit

    def hitung_eta(self):
        tempuh = math.ceil(self.jarak / self.kecepatan * 60)
        self.eta = self.berangkat + tempuh + self.delay_menit
        return self.eta

    def update_delay(self, menit):
        self.delay_menit += menit
        return self.hitung_eta()

    tambah_delay = update_delay           # nama yang dipanggil ModulHeapBRT

    @staticmethod
    def format_jam(menit):
        return f"{(menit // 60) % 24:02d}:{menit % 60:02d}"