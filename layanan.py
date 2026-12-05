from menu import StokTidakCukupError
from pesanan import Pesanan


class LayananPemesanan:
    """Mengubah isi keranjang menjadi pesanan (satu pesanan per kantin).

    Dipisah dari Pelanggan (SRP): Pelanggan hanya MEMINTA pesanan dibuat,
    sedangkan aturan validasi stok, pemotongan stok, dan pembentukan Pesanan
    ada di sini.
    """

    def buat_pesanan(self, pelanggan, keranjang):
        if keranjang.kosong():
            raise ValueError("Keranjang masih kosong.")
        items = keranjang.daftar_item
        self._validasi_stok(items)       # validasi semua dulu, baru potong stok
        for item in items:
            item.menu.kurangi_stok(item.jumlah)
        hasil = self._bentuk_pesanan(pelanggan, items)
        keranjang.kosongkan()
        return hasil

    @staticmethod
    def _validasi_stok(items):
        for item in items:
            if not item.menu.tersedia(item.jumlah):
                raise StokTidakCukupError(
                    f"Stok '{item.menu.nama}' tidak cukup (sisa {item.menu.stok})."
                )

    @staticmethod
    def _bentuk_pesanan(pelanggan, items):
        kelompok = {}  # kantin -> list item (urutan kemunculan terjaga)
        for item in items:
            kelompok.setdefault(item.menu.kantin, []).append(item)
        hasil = []
        for kantin, daftar in kelompok.items():
            pesanan = Pesanan(pelanggan, daftar, kantin)
            if kantin is not None:
                kantin.catat_pesanan(pesanan)
            hasil.append(pesanan)
        return hasil
