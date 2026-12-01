import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from menu import Menu, Keranjang, StokTidakCukupError
from user import User, Pelanggan, Penjual
from pesanan import Pesanan, StatusPesanan
from pembayaran import Pembayaran


def siapkan():
    nasi = Menu("Nasi Goreng", 12000, 5)
    teh = Menu("Es Teh", 4000, 10)
    soto = Menu("Soto Ayam", 13000, 0)
    return nasi, teh, soto, Pelanggan("C01", "Fandi"), Penjual("P01", "Bu Sari", "Kios Bu Sari")


class TestMenu(unittest.TestCase):
    def test_T01_total_keranjang(self):
        nasi, teh, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 2)
        plg.tambah_ke_keranjang(teh, 2)
        self.assertEqual(plg.keranjang.hitung_total(), 32000)

    def test_T02_stok_habis_ditolak(self):
        _, _, soto, plg, _ = siapkan()
        with self.assertRaises(StokTidakCukupError):
            plg.tambah_ke_keranjang(soto, 1)

    def test_T03_jumlah_tidak_valid(self):
        nasi, _, _, plg, _ = siapkan()
        for jml in (0, -1, 1.5):
            with self.assertRaises(ValueError):
                plg.tambah_ke_keranjang(nasi, jml)

    def test_T04_enkapsulasi_harga_stok(self):
        nasi = siapkan()[0]
        with self.assertRaises(ValueError):
            nasi.harga = -500
        with self.assertRaises(ValueError):
            nasi.stok = -1
        with self.assertRaises(ValueError):
            nasi.nama = "  "

    def test_T05_akumulasi_melebihi_stok(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 3)
        with self.assertRaises(StokTidakCukupError):
            plg.tambah_ke_keranjang(nasi, 3)  # total 6 > stok 5


class TestPesananPembayaran(unittest.TestCase):
    def test_T06_buat_pesanan_kurangi_stok_kosongkan_keranjang(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 2)
        p = plg.buat_pesanan()
        self.assertEqual(nasi.stok, 3)
        self.assertTrue(plg.keranjang.kosong())
        self.assertEqual(p.status, StatusPesanan.MENUNGGU_PEMBAYARAN)

    def test_T07_keranjang_kosong_ditolak(self):
        plg = siapkan()[3]
        with self.assertRaises(ValueError):
            plg.buat_pesanan()

    def test_T08_pembayaran_kurang_dan_cukup(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 2)
        p = plg.buat_pesanan()  # total 24000
        with self.assertRaises(ValueError):
            Pembayaran(p, 10000).proses()
        self.assertEqual(p.status, StatusPesanan.MENUNGGU_PEMBAYARAN)
        self.assertEqual(Pembayaran(p, 50000).proses(), 26000)
        self.assertEqual(p.status, StatusPesanan.DIPROSES)

    def test_T09_bayar_dua_kali_ditolak(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 1)
        p = plg.buat_pesanan()
        Pembayaran(p, 12000).proses()
        with self.assertRaises(ValueError):
            Pembayaran(p, 12000).proses()

    def test_T10_alur_status_penjual(self):
        nasi, _, _, plg, pjl = siapkan()
        plg.tambah_ke_keranjang(nasi, 1)
        p = plg.buat_pesanan()
        with self.assertRaises(ValueError):  # belum dibayar
            pjl.ubah_status_pesanan(p, StatusPesanan.SIAP_DIAMBIL)
        Pembayaran(p, 12000).proses()
        pjl.ubah_status_pesanan(p, StatusPesanan.SIAP_DIAMBIL)
        pjl.ubah_status_pesanan(p, StatusPesanan.SELESAI)
        with self.assertRaises(ValueError):  # mundur
            pjl.ubah_status_pesanan(p, StatusPesanan.DIPROSES)

    def test_T11_batal_kembalikan_stok(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 2)
        p = plg.buat_pesanan()
        p.batalkan()
        self.assertEqual(nasi.stok, 5)
        self.assertEqual(p.status, StatusPesanan.DIBATALKAN)

    def test_T12_batal_setelah_bayar_ditolak(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 1)
        p = plg.buat_pesanan()
        Pembayaran(p, 12000).proses()
        with self.assertRaises(ValueError):
            p.batalkan()


class TestPolimorfismeAbstraksi(unittest.TestCase):
    def test_T13_user_abstrak_tidak_bisa_diinstansiasi(self):
        with self.assertRaises(TypeError):
            User("X", "Y")

    def test_T14_polimorfisme_tampilkan_info(self):
        _, _, _, plg, pjl = siapkan()
        hasil = [u.tampilkan_info() for u in (plg, pjl)]
        self.assertTrue(hasil[0].startswith("[Pelanggan]"))
        self.assertTrue(hasil[1].startswith("[Penjual]"))

    def test_T15_menu_duplikat_ditolak(self):
        pjl = siapkan()[4]
        pjl.tambah_menu(Menu("Es Teh", 4000, 1))
        with self.assertRaises(ValueError):
            pjl.tambah_menu(Menu("es teh", 5000, 1))


if __name__ == "__main__":
    unittest.main()