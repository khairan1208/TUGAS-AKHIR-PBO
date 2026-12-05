from menu import Menu, StokTidakCukupError
from user import Pelanggan
from pesanan import StatusPesanan
from pembayaran import Pembayaran, PembayaranTunai, PembayaranQRIS
from kantin import FoodCourt


def garis(judul):
    print(f"\n{'=' * 8} {judul} {'=' * 8}")


# Data contoh: nomor kantin -> [(nama menu, harga, stok), ...]
DATA_MENU = {
    1: [("Nasi Goreng", 12000, 5), ("Mie Goreng", 11000, 5), ("Es Teh", 4000, 10)],
    2: [("Mie Ayam", 10000, 3), ("Bakso", 12000, 6), ("Es Jeruk", 5000, 10)],
    3: [("Soto Ayam", 13000, 0), ("Rawon", 15000, 4), ("Teh Hangat", 3000, 10)],
    4: [("Ayam Geprek", 14000, 6), ("Ayam Bakar", 16000, 4), ("Es Teh", 4000, 8)],
    5: [("Gado-gado", 11000, 5), ("Pecel", 10000, 5), ("Es Kelapa", 6000, 7)],
    6: [("Nasi Padang", 18000, 8), ("Rendang", 20000, 3), ("Teh Tawar", 2000, 10)],
    7: [("Roti Bakar", 9000, 6), ("Pisang Goreng", 7000, 8), ("Kopi", 6000, 10)],
    8: [("Jus Alpukat", 12000, 5), ("Jus Mangga", 11000, 5), ("Smoothie", 15000, 4)],
}


def siapkan_food_court():
    fc = FoodCourt.standar("Food Court FST")  # Kantin 1 s.d. Kantin 8
    for nomor, daftar in DATA_MENU.items():
        kantin = fc.kantin(nomor)
        for nama, harga, stok in daftar:
            kantin.tambah_menu(Menu(nama, harga, stok))
    return fc


def main():
    fc = siapkan_food_court()
    pelanggan = Pelanggan("C01", "Fandi")

    garis("Daftar Kantin")
    print(fc)

    garis("Daftar Menu per Kantin")
    for k in fc.daftar_kantin:
        print(f"{k.nama}:")
        for m in k.daftar_menu:
            print("  -", m)

    garis("Polimorfisme: info penjual & pelanggan")
    for user in (fc.kantin(1).penjual, fc.kantin(4).penjual, pelanggan):
        print(user.tampilkan_info())

    garis("Cari menu 'es teh' di seluruh kantin")
    for k, m in fc.cari_menu("es teh"):
        print(f"  {k.nama}: {m}")

    # --- Keranjang lintas kantin ---
    garis("Keranjang berisi menu dari beberapa kantin")
    nasi = fc.kantin(1).ambil_menu("Nasi Goreng")
    teh1 = fc.kantin(1).ambil_menu("Es Teh")
    geprek = fc.kantin(4).ambil_menu("Ayam Geprek")
    kopi = fc.kantin(7).ambil_menu("Kopi")
    pelanggan.tambah_ke_keranjang(nasi, 2)
    pelanggan.tambah_ke_keranjang(teh1, 1)
    pelanggan.tambah_ke_keranjang(geprek, 1)
    pelanggan.tambah_ke_keranjang(kopi, 2)
    print(pelanggan.keranjang)

    garis("Validasi: menu stok habis (Kantin 3)")
    try:
        pelanggan.tambah_ke_keranjang(fc.kantin(3).ambil_menu("Soto Ayam"), 1)
    except StokTidakCukupError as e:
        print("Ditolak ->", e)

    # --- Checkout: dipecah per kantin ---
    garis("Checkout: satu pesanan per kantin")
    daftar_pesanan = pelanggan.buat_pesanan()
    for p in daftar_pesanan:
        print(p)
    print("Stok Nasi Goreng (Kantin 1) sekarang:", nasi.stok)

    # --- Bayar tiap pesanan di kasir kantin masing-masing ---
    garis("Pembayaran per kantin (tunai & QRIS)")
    p1, p4, p7 = daftar_pesanan
    try:
        Pembayaran(p1, PembayaranTunai(10000)).proses()
    except ValueError as e:
        print(f"{p1.kantin.nama} gagal ->", e)
    for p, metode in ((p1, PembayaranTunai(50000)),
                      (p4, PembayaranTunai(20000)),
                      (p7, PembayaranQRIS("QR-0001"))):
        kembalian = Pembayaran(p, metode).proses()
        print(f"{p.kantin.nama}: {p.id_pesanan} lunas via {metode.nama}, "
              f"kembalian Rp{kembalian:,.0f}")

    # --- Penjual hanya mengurus pesanan kantinnya ---
    garis("Penjual mengubah status pesanan")
    penjual1, penjual4 = fc.kantin(1).penjual, fc.kantin(4).penjual
    try:
        penjual4.ubah_status_pesanan(p1, StatusPesanan.SIAP_DIAMBIL)
    except PermissionError as e:
        print("Ditolak ->", e)
    penjual1.ubah_status_pesanan(p1, StatusPesanan.SIAP_DIAMBIL)
    penjual1.ubah_status_pesanan(p1, StatusPesanan.SELESAI)
    print(f"{p1.id_pesanan} ({p1.kantin.nama}):", p1.status.value)

    # --- Pembatalan ---
    garis("Pembatalan pesanan belum dibayar")
    bakso = fc.kantin(2).ambil_menu("Bakso")
    pelanggan.tambah_ke_keranjang(bakso, 2)
    p_batal = pelanggan.buat_pesanan()[0]
    print("Stok Bakso setelah pesan:", bakso.stok)
    p_batal.batalkan()
    print("Stok Bakso setelah batal:", bakso.stok)

    garis("Pesanan masuk di Kantin 1 & Kantin 2")
    for nomor in (1, 2):
        k = fc.kantin(nomor)
        print(f"{k.nama}: {len(k.pesanan_masuk)} pesanan")
        for p in k.pesanan_masuk:
            print(p)

    garis("Riwayat Pesanan Pelanggan")
    for p in pelanggan.riwayat_pesanan:
        print(p)


if __name__ == "__main__":
    main()
