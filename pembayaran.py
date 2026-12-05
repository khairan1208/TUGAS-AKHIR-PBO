from abc import ABC, abstractmethod
from typing import Protocol

from validasi import adalah_angka


class DapatDibayar(Protocol):
    """Kontrak sempit: hanya yang dibutuhkan Pembayaran dari sebuah pesanan (ISP, DIP)."""

    def hitung_total(self): ...
    def tandai_dibayar(self): ...


class MetodePembayaran(ABC):
    """Abstraksi metode bayar. Metode baru = turunan baru (OCP)."""

    nama = "Metode"

    @abstractmethod
    def bayar(self, total):
        """Validasi pembayaran untuk `total`. Mengembalikan kembalian.
        Melempar ValueError bila pembayaran tidak sah."""


class PembayaranTunai(MetodePembayaran):
    nama = "Tunai"

    def __init__(self, uang_diterima):
        if not adalah_angka(uang_diterima) or uang_diterima <= 0:
            raise ValueError("Uang yang diterima harus lebih dari 0.")
        self._uang_diterima = uang_diterima

    @property
    def uang_diterima(self):
        return self._uang_diterima

    def bayar(self, total):
        if self._uang_diterima < total:
            kurang = total - self._uang_diterima
            raise ValueError(f"Uang kurang Rp{kurang:,.0f}. Pembayaran gagal.")
        return self._uang_diterima - total


class PembayaranQRIS(MetodePembayaran):
    """Contoh ekstensi: metode baru ditambah TANPA mengubah class lain."""

    nama = "QRIS"

    def __init__(self, referensi):
        if not isinstance(referensi, str) or not referensi.strip():
            raise ValueError("Nomor referensi QRIS tidak boleh kosong.")
        self._referensi = referensi.strip()

    @property
    def referensi(self):
        return self._referensi

    def bayar(self, total):
        return 0  # nominal pas, tidak ada kembalian


class Pembayaran:
    """Pembayaran atas sebuah pesanan memakai metode apa pun (strategy)."""

    def __init__(self, pesanan: DapatDibayar, metode: MetodePembayaran):
        if not isinstance(metode, MetodePembayaran):
            raise TypeError("Metode pembayaran harus turunan MetodePembayaran.")
        self._pesanan = pesanan
        self._metode = metode
        self._jumlah = pesanan.hitung_total()
        self._kembalian = 0
        self._berhasil = False

    @property
    def jumlah(self):
        return self._jumlah

    @property
    def metode(self):
        return self._metode

    @property
    def kembalian(self):
        return self._kembalian

    @property
    def berhasil(self):
        return self._berhasil

    def proses(self):
        """Proses pembayaran. Mengembalikan jumlah kembalian."""
        kembalian = self._metode.bayar(self._jumlah)
        self._pesanan.tandai_dibayar()  # error jika pesanan sudah dibayar/batal
        self._kembalian = kembalian
        self._berhasil = True
        return kembalian
