import os
import sys
import unittest

_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _DIR)
sys.path.insert(0, os.path.dirname(_DIR))

from menu import Menu, Keranjang, StokTidakCukupError
from user import User, Pelanggan, Penjual
from pesanan import Pesanan, StatusPesanan
from pembayaran import (Pembayaran, PembayaranTunai, PembayaranQRIS,
                        MetodePembayaran)
from layanan import LayananPemesanan
from kantin import Kantin, FoodCourt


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
        p = plg.buat_pesanan()[0]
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
        p = plg.buat_pesanan()[0]  # total 24000
        with self.assertRaises(ValueError):
            Pembayaran(p, PembayaranTunai(10000)).proses()
        self.assertEqual(p.status, StatusPesanan.MENUNGGU_PEMBAYARAN)
        self.assertEqual(Pembayaran(p, PembayaranTunai(50000)).proses(), 26000)
        self.assertEqual(p.status, StatusPesanan.DIPROSES)

    def test_T09_bayar_dua_kali_ditolak(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 1)
        p = plg.buat_pesanan()[0]
        Pembayaran(p, PembayaranTunai(12000)).proses()
        with self.assertRaises(ValueError):
            Pembayaran(p, PembayaranTunai(12000)).proses()

    def test_T10_alur_status_penjual(self):
        nasi, _, _, plg, pjl = siapkan()
        plg.tambah_ke_keranjang(nasi, 1)
        p = plg.buat_pesanan()[0]
        with self.assertRaises(ValueError):  # belum dibayar
            pjl.ubah_status_pesanan(p, StatusPesanan.SIAP_DIAMBIL)
        Pembayaran(p, PembayaranTunai(12000)).proses()
        pjl.ubah_status_pesanan(p, StatusPesanan.SIAP_DIAMBIL)
        pjl.ubah_status_pesanan(p, StatusPesanan.SELESAI)
        with self.assertRaises(ValueError):  # mundur
            pjl.ubah_status_pesanan(p, StatusPesanan.DIPROSES)

    def test_T11_batal_kembalikan_stok(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 2)
        p = plg.buat_pesanan()[0]
        p.batalkan()
        self.assertEqual(nasi.stok, 5)
        self.assertEqual(p.status, StatusPesanan.DIBATALKAN)

    def test_T12_batal_setelah_bayar_ditolak(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 1)
        p = plg.buat_pesanan()[0]
        Pembayaran(p, PembayaranTunai(12000)).proses()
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


class TestFoodCourt(unittest.TestCase):
    def test_T16_ada_8_kantin_bernama_kantin_1_sampai_8(self):
        fc = FoodCourt.standar()
        self.assertEqual(len(fc), 8)
        self.assertEqual([k.nama for k in fc.daftar_kantin],
                         [f"Kantin {i}" for i in range(1, 9)])
        with self.assertRaises(ValueError):
            fc.kantin(9)

    def test_T17_nama_menu_sama_boleh_beda_kantin(self):
        fc = FoodCourt.standar()
        fc.kantin(1).tambah_menu(Menu("Es Teh", 4000, 5))
        fc.kantin(2).tambah_menu(Menu("Es Teh", 4000, 5))
        with self.assertRaises(ValueError):  # duplikat di kantin yang sama
            fc.kantin(1).tambah_menu(Menu("es teh", 4000, 5))
        self.assertEqual(len(fc.cari_menu("teh")), 2)

    def test_T18_menu_tidak_bisa_di_dua_kantin(self):
        fc = FoodCourt.standar()
        m = Menu("Bakso", 12000, 5)
        fc.kantin(2).tambah_menu(m)
        with self.assertRaises(ValueError):
            fc.kantin(3).tambah_menu(m)

    def test_T19_keranjang_lintas_kantin_dipecah_per_kantin(self):
        fc = FoodCourt.standar()
        a = Menu("Nasi Goreng", 12000, 5)
        b = Menu("Ayam Geprek", 14000, 5)
        c = Menu("Es Teh", 4000, 5)
        fc.kantin(1).tambah_menu(a)
        fc.kantin(4).tambah_menu(b)
        fc.kantin(1).tambah_menu(c)
        plg = Pelanggan("C01", "Fandi")
        plg.tambah_ke_keranjang(a, 1)
        plg.tambah_ke_keranjang(b, 1)
        plg.tambah_ke_keranjang(c, 2)
        hasil = plg.buat_pesanan()
        self.assertEqual(len(hasil), 2)
        self.assertEqual([p.kantin.nama for p in hasil], ["Kantin 1", "Kantin 4"])
        self.assertEqual(hasil[0].hitung_total(), 20000)
        self.assertEqual(hasil[1].hitung_total(), 14000)
        self.assertEqual(len(fc.kantin(1).pesanan_masuk), 1)
        self.assertEqual(len(plg.riwayat_pesanan), 2)

    def test_T20_stok_tidak_terpotong_bila_salah_satu_gagal(self):
        fc = FoodCourt.standar()
        a = Menu("Nasi Goreng", 12000, 5)
        b = Menu("Ayam Geprek", 14000, 2)
        fc.kantin(1).tambah_menu(a)
        fc.kantin(4).tambah_menu(b)
        plg = Pelanggan("C01", "Fandi")
        plg.tambah_ke_keranjang(a, 2)
        plg.tambah_ke_keranjang(b, 2)
        b.kurangi_stok(1)  # stok berubah (dibeli pelanggan lain)
        with self.assertRaises(StokTidakCukupError):
            plg.buat_pesanan()
        self.assertEqual(a.stok, 5)
        self.assertEqual(b.stok, 1)

    def test_T21_penjual_hanya_boleh_ubah_pesanan_kantinnya(self):
        fc = FoodCourt.standar()
        a = Menu("Nasi Goreng", 12000, 5)
        fc.kantin(1).tambah_menu(a)
        plg = Pelanggan("C01", "Fandi")
        plg.tambah_ke_keranjang(a, 1)
        p = plg.buat_pesanan()[0]
        Pembayaran(p, PembayaranTunai(12000)).proses()
        with self.assertRaises(PermissionError):
            fc.kantin(2).penjual.ubah_status_pesanan(p, StatusPesanan.SIAP_DIAMBIL)
        fc.kantin(1).penjual.ubah_status_pesanan(p, StatusPesanan.SIAP_DIAMBIL)
        self.assertEqual(p.status, StatusPesanan.SIAP_DIAMBIL)

    def test_T22_kantin_tidak_valid(self):
        for nomor in (0, -1, True, "1"):
            with self.assertRaises(ValueError):
                Kantin(nomor, Penjual("P98", "Y", "Kios Y"))
        pjl = Penjual("P99", "X", "Kios X")
        Kantin(1, pjl)
        with self.assertRaises(ValueError):  # penjual sudah punya kantin
            Kantin(2, pjl)
        with self.assertRaises(ValueError):
            FoodCourt.standar(jumlah_kantin=0)


class TestSolid(unittest.TestCase):
    def test_T23_bool_ditolak_pada_validasi(self):
        nasi, _, _, plg, _ = siapkan()
        with self.assertRaises(ValueError):
            nasi.stok = True
        with self.assertRaises(ValueError):
            nasi.harga = True
        with self.assertRaises(ValueError):
            plg.tambah_ke_keranjang(nasi, True)

    def test_T24_metode_pembayaran_abstrak(self):
        with self.assertRaises(TypeError):
            MetodePembayaran()
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 1)
        p = plg.buat_pesanan()[0]
        with self.assertRaises(TypeError):
            Pembayaran(p, 12000)  # harus objek MetodePembayaran

    def test_T25_qris_metode_baru_tanpa_ubah_pembayaran(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 2)
        p = plg.buat_pesanan()[0]
        byr = Pembayaran(p, PembayaranQRIS("QR-1"))
        self.assertEqual(byr.proses(), 0)
        self.assertTrue(byr.berhasil)
        self.assertEqual(p.status, StatusPesanan.DIPROSES)
        with self.assertRaises(ValueError):
            PembayaranQRIS("  ")

    def test_T26_layanan_disuntikkan_ke_pelanggan(self):
        class LayananPalsu:
            def buat_pesanan(self, pelanggan, keranjang):
                return ["pesanan-palsu"]
        plg = Pelanggan("C09", "Uji", layanan=LayananPalsu())
        self.assertEqual(plg.buat_pesanan(), ["pesanan-palsu"])
        self.assertEqual(plg.riwayat_pesanan, ["pesanan-palsu"])

    def test_T27_layanan_pemesanan_berdiri_sendiri(self):
        nasi, _, _, plg, _ = siapkan()
        plg.tambah_ke_keranjang(nasi, 2)
        hasil = LayananPemesanan().buat_pesanan(plg, plg.keranjang)
        self.assertEqual(len(hasil), 1)
        self.assertEqual(nasi.stok, 3)
        self.assertTrue(plg.keranjang.kosong())

    def test_T28_foodcourt_menerima_kantin_dari_luar(self):
        k = Kantin(1, Penjual("P01", "A", "Kios A"))
        fc = FoodCourt("FC Mini", [k])
        self.assertEqual(len(fc), 1)
        with self.assertRaises(ValueError):
            FoodCourt("Kosong", [])
        with self.assertRaises(ValueError):  # nomor kembar
            FoodCourt("Kembar", [Kantin(1, Penjual("P02", "B", "Kios B")),
                                 Kantin(1, Penjual("P03", "C", "Kios C"))])


if __name__ == "__main__":
    unittest.main()