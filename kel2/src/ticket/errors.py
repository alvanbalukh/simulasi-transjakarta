class TiketError(Exception):
    """Kesalahan bisnis (saldo kurang, antrean penuh, dll.)."""


class SaldoKurangError(TiketError):
    """Saldo tidak cukup -> pemanggil (menu) dapat langsung menawarkan TOP-UP.
    .kartu  : Kartu yang kurang saldo
    .kurang : perkiraan kekurangan saldo (Rupiah)
    """

    def __init__(self, kartu, kurang, pesan):
        super().__init__(pesan)
        self.kartu = kartu
        self.kurang = kurang
