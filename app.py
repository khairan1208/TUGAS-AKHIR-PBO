from flask import Flask, flash, redirect, render_template_string, request, url_for
from main import siapkan_food_court
from pembayaran import Pembayaran, PembayaranTunai
from pesanan import StatusPesanan
from user import Pelanggan

app = Flask(__name__)
app.secret_key = "kunci-rahasia-lokal-sederhana"

# Inisialisasi state aplikasi saat server mulai
fc = siapkan_food_court()
pelanggan = Pelanggan("C01", "Fandi")
pesanan_list = []

HALAMAN_HTML = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>{{ fc.nama }} - Aplikasi Flask</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 980px; margin: 24px auto; padding: 0 16px; line-height: 1.5; }
    h1, h2, h3 { margin-bottom: 8px; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
    .card { border: 1px solid #ccc; border-radius: 6px; padding: 14px; margin-bottom: 16px; }
    .pesan-flash { padding: 10px 14px; border-radius: 6px; margin-bottom: 16px; background: #eef6ff; border: 1px solid #8ab8f0; }
    table { width: 100%; border-collapse: collapse; margin-top: 8px; }
    th, td { border: 1px solid #ddd; padding: 6px 8px; text-align: left; font-size: 14px; }
    button { cursor: pointer; padding: 4px 10px; }
    input, select { padding: 4px 6px; }
    .inline { display: inline; }
  </style>
</head>
<body>
  <h1>{{ fc.nama }}</h1>
  <p>Pengguna aktif: <strong>{{ pelanggan.nama }}</strong> ({{ pelanggan.id_pengguna }})</p>

  {% with messages = get_flashed_messages() %}
    {% if messages %}
      {% for msg in messages %}
        <div class="pesan-flash">{{ msg }}</div>
      {% endfor %}
    {% endif %}
  {% endwith %}

  <div class="card">
    <h2>Cari Menu</h2>
    <form method="get" action="{{ url_for('beranda') }}">
      <input type="text" name="q" value="{{ kata_cari }}" placeholder="Contoh: es teh, nasi, kopi...">
      <button type="submit">Cari</button>
      {% if kata_cari %}
        <a href="{{ url_for('beranda') }}">Reset</a>
      {% endif %}
    </form>

    {% if hasil_cari %}
      <h3>Hasil Pencarian "{{ kata_cari }}"</h3>
      <ul>
        {% for kantin, menu in hasil_cari %}
          <li>
            <strong>{{ kantin.nama }}</strong> - {{ menu.nama }}
            (Rp{{ "{:,.0f}".format(menu.harga) }}, stok {{ menu.stok }})
          </li>
        {% endfor %}
      </ul>
    {% elif kata_cari %}
      <p>Tidak ada menu yang cocok dengan "{{ kata_cari }}".</p>
    {% endif %}
  </div>

  <div class="grid">
    <div class="card">
      <h2>Daftar Kantin & Menu</h2>
      {% for kantin in fc.daftar_kantin %}
        <h3>{{ kantin.nama }} <small>(Penjual: {{ kantin.penjual.nama }})</small></h3>
        <table>
          <thead>
            <tr>
              <th>Menu</th>
              <th>Harga</th>
              <th>Stok</th>
              <th>Pesan</th>
            </tr>
          </thead>
          <tbody>
            {% for menu in kantin.daftar_menu %}
              <tr>
                <td>{{ menu.nama }}</td>
                <td>Rp{{ "{:,.0f}".format(menu.harga) }}</td>
                <td>{{ menu.stok if menu.stok > 0 else "HABIS" }}</td>
                <td>
                  <form method="post" action="{{ url_for('tambah_keranjang') }}" class="inline">
                    <input type="hidden" name="nomor_kantin" value="{{ kantin.nomor }}">
                    <input type="hidden" name="nama_menu" value="{{ menu.nama }}">
                    <input type="number" name="jumlah" value="1" min="1" style="width: 52px;">
                    <button type="submit" {% if menu.stok == 0 %}disabled{% endif %}>+ Keranjang</button>
                  </form>
                </td>
              </tr>
            {% endfor %}
          </tbody>
        </table>
      {% endfor %}
    </div>

    <div>
      <div class="card">
        <h2>Keranjang Belanja</h2>
        {% if pelanggan.keranjang.kosong() %}
          <p>Keranjang masih kosong.</p>
        {% else %}
          <table>
            <thead>
              <tr>
                <th>Item</th>
                <th>Jumlah</th>
                <th>Subtotal</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody>
              {% for item in pelanggan.keranjang.daftar_item %}
                <tr>
                  <td>
                    {{ item.menu.nama }}
                    {% if item.menu.kantin %}<br><small>({{ item.menu.kantin.nama }})</small>{% endif %}
                  </td>
                  <td>{{ item.jumlah }}</td>
                  <td>Rp{{ "{:,.0f}".format(item.subtotal()) }}</td>
                  <td>
                    <form method="post" action="{{ url_for('hapus_keranjang') }}" class="inline">
                      <input type="hidden" name="nomor_kantin" value="{{ item.menu.kantin.nomor }}">
                      <input type="hidden" name="nama_menu" value="{{ item.menu.nama }}">
                      <button type="submit">Hapus</button>
                    </form>
                  </td>
                </tr>
              {% endfor %}
            </tbody>
          </table>
          <p><strong>Total: Rp{{ "{:,.0f}".format(pelanggan.keranjang.hitung_total()) }}</strong></p>
          <form method="post" action="{{ url_for('checkout') }}">
            <button type="submit">Checkout (Buat Pesanan per Kantin)</button>
          </form>
        {% endif %}
      </div>

      <div class="card">
        <h2>Daftar Pesanan</h2>
        {% if not pesanan_list %}
          <p>Belum ada pesanan dibuat.</p>
        {% else %}
          {% for p in pesanan_list %}
            <div style="border-top: 1px solid #eee; padding-top: 10px; margin-top: 10px;">
              <strong>{{ p.id_pesanan }}</strong>
              {% if p.kantin %} — {{ p.kantin.nama }}{% endif %}
              | Status: <strong>{{ p.status.value }}</strong>
              | Total: <strong>Rp{{ "{:,.0f}".format(p.hitung_total()) }}</strong>
              <ul>
                {% for item in p.daftar_item %}
                  <li>{{ item.menu.nama }} x{{ item.jumlah }} = Rp{{ "{:,.0f}".format(item.subtotal()) }}</li>
                {% endfor %}
              </ul>

              {% if p.status.name == "MENUNGGU_PEMBAYARAN" %}
                <form method="post" action="{{ url_for('bayar_pesanan', id_pesanan=p.id_pesanan) }}" class="inline">
                  <input type="number" name="uang_diterima" placeholder="Uang tunai (Rp)" min="1" required style="width: 130px;">
                  <button type="submit">Bayar Tunai</button>
                </form>
                <form method="post" action="{{ url_for('batalkan_pesanan', id_pesanan=p.id_pesanan) }}" class="inline">
                  <button type="submit">Batalkan</button>
                </form>
              {% elif p.status.name in ("DIPROSES", "SIAP_DIAMBIL") and p.kantin %}
                <form method="post" action="{{ url_for('ubah_status', id_pesanan=p.id_pesanan) }}" class="inline">
                  <select name="nomor_kantin">
                    {% for k in fc.daftar_kantin %}
                      <option value="{{ k.nomor }}" {% if k.nomor == p.kantin.nomor %}selected{% endif %}>
                        Penjual {{ k.nama }}
                      </option>
                    {% endfor %}
                  </select>
                  {% if p.status.name == "DIPROSES" %}
                    <input type="hidden" name="status_baru" value="SIAP_DIAMBIL">
                    <button type="submit">Tandai Siap Diambil</button>
                  {% elif p.status.name == "SIAP_DIAMBIL" %}
                    <input type="hidden" name="status_baru" value="SELESAI">
                    <button type="submit">Tandai Selesai</button>
                  {% endif %}
                </form>
              {% endif %}
            </div>
          {% endfor %}
        {% endif %}
      </div>
    </div>
  </div>
</body>
</html>
"""


def cari_pesanan(id_pesanan):
    for p in pesanan_list:
        if p.id_pesanan == id_pesanan:
            return p
    raise ValueError(f"Pesanan '{id_pesanan}' tidak ditemukan.")


def parse_int(nilai, nama_field):
    try:
        return int(nilai)
    except (TypeError, ValueError):
        raise ValueError(f"{nama_field} harus berupa angka bulat.")


@app.get("/")
def beranda():
    kata_cari = request.args.get("q", "").strip()
    hasil_cari = fc.cari_menu(kata_cari) if kata_cari else []
    return render_template_string(
        HALAMAN_HTML,
        fc=fc,
        pelanggan=pelanggan,
        pesanan_list=pesanan_list,
        kata_cari=kata_cari,
        hasil_cari=hasil_cari,
    )


@app.post("/keranjang/tambah")
def tambah_keranjang():
    try:
        nomor_kantin = parse_int(request.form.get("nomor_kantin"), "Nomor kantin")
        nama_menu = request.form.get("nama_menu", "")
        jumlah = parse_int(request.form.get("jumlah"), "Jumlah")

        kantin = fc.kantin(nomor_kantin)
        menu = kantin.ambil_menu(nama_menu)
        pelanggan.tambah_ke_keranjang(menu, jumlah)
        flash(f"Menambahkan {jumlah}x {menu.nama} ({kantin.nama}) ke keranjang.")
    except Exception as err:
        flash(f"Gagal menambah item: {err}")
    return redirect(url_for("beranda"))


@app.post("/keranjang/hapus")
def hapus_keranjang():
    try:
        nomor_kantin = parse_int(request.form.get("nomor_kantin"), "Nomor kantin")
        nama_menu = request.form.get("nama_menu", "")

        kantin = fc.kantin(nomor_kantin)
        menu = kantin.ambil_menu(nama_menu)
        pelanggan.keranjang.hapus_item(menu)
        flash(f"Menghapus {menu.nama} dari keranjang.")
    except Exception as err:
        flash(f"Gagal menghapus item: {err}")
    return redirect(url_for("beranda"))


@app.post("/checkout")
def checkout():
    try:
        pesanan_baru = pelanggan.buat_pesanan()
        pesanan_list.extend(pesanan_baru)
        flash(f"Berhasil membuat {len(pesanan_baru)} pesanan.")
    except Exception as err:
        flash(f"Checkout gagal: {err}")
    return redirect(url_for("beranda"))


@app.post("/pesanan/<id_pesanan>/bayar")
def bayar_pesanan(id_pesanan):
    try:
        pesanan = cari_pesanan(id_pesanan)
        uang_diterima = parse_int(request.form.get("uang_diterima"), "Uang diterima")
        kembalian = Pembayaran(pesanan, PembayaranTunai(uang_diterima)).proses()
        flash(f"Pembayaran {pesanan.id_pesanan} berhasil. Kembalian: Rp{kembalian:,.0f}.")
    except Exception as err:
        flash(f"Pembayaran gagal: {err}")
    return redirect(url_for("beranda"))


@app.post("/pesanan/<id_pesanan>/status")
def ubah_status(id_pesanan):
    try:
        pesanan = cari_pesanan(id_pesanan)
        nomor_kantin = parse_int(request.form.get("nomor_kantin"), "Nomor kantin")
        status_key = request.form.get("status_baru", "")

        peta_status = {s.name: s for s in StatusPesanan}
        if status_key not in peta_status:
            raise ValueError("Status tujuan tidak valid.")

        penjual = fc.kantin(nomor_kantin).penjual
        penjual.ubah_status_pesanan(pesanan, peta_status[status_key])
        flash(f"Status {pesanan.id_pesanan} diubah menjadi '{pesanan.status.value}'.")
    except Exception as err:
        flash(f"Gagal mengubah status: {err}")
    return redirect(url_for("beranda"))


@app.post("/pesanan/<id_pesanan>/batal")
def batalkan_pesanan(id_pesanan):
    try:
        pesanan = cari_pesanan(id_pesanan)
        pesanan.batalkan()
        flash(f"Pesanan {pesanan.id_pesanan} dibatalkan dan stok dikembalikan.")
    except Exception as err:
        flash(f"Gagal membatalkan pesanan: {err}")
    return redirect(url_for("beranda"))


if __name__ == "__main__":
    app.run(debug=True)