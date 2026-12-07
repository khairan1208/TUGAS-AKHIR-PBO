from flask import Flask, flash, redirect, render_template_string, request, url_for
from main import siapkan_food_court
from pembayaran import Pembayaran, PembayaranTunai
from pesanan import StatusPesanan
from user import Pelanggan

app = Flask(__name__)
app.secret_key = "kunci-rahasia-lokal-sederhana"

# Inisialisasi state aplikasi saat server mulai
fc = siapkan_food_court()
daftar_pelanggan = [
    Pelanggan("C01", "Fandi"),
    Pelanggan("C02", "Khairan"),
    Pelanggan("C03", "Deni"),
    Pelanggan("C04", "Givari"),
]
pelanggan_aktif = daftar_pelanggan[0]
pesanan_list = []

HALAMAN_HTML = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Kantin FST - Aplikasi Flask</title>
  <style>
    :root {
      --bg: #f3f5f8;
      --surface: #ffffff;
      --surface-subtle: #f8fafc;
      --text: #0f172a;
      --muted: #64748b;
      --border: #e2e8f0;
      --primary: #2563eb;
      --primary-hover: #1d4ed8;
      --danger: #dc2626;
      --danger-hover: #b91c1c;
      --success: #059669;
      --success-bg: #ecfdf5;
      --success-border: #a7f3d0;
    }

    * {
      box-sizing: border-box;
    }

    body {
      font-family: "Segoe UI", system-ui, -apple-system, Arial, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      max-width: 1140px;
      margin: 28px auto;
      padding: 0 18px 40px;
      line-height: 1.5;
    }

    .header-app {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 22px;
      margin-bottom: 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }

    h1 {
      margin: 0;
      font-size: 26px;
      letter-spacing: -0.02em;
    }

    h2 {
      margin: 0 0 12px;
      font-size: 18px;
    }

    h3 {
      margin: 18px 0 8px;
      font-size: 15px;
      color: var(--text);
    }

    .badge-user {
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 13px;
      color: var(--muted);
    }

    .badge-user strong {
      color: var(--text);
    }

    .user-panel {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 14px;
    }

    .user-box {
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 14px;
    }

    .user-box label {
      display: block;
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
      margin-bottom: 6px;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }

    .grid {
      display: grid;
      grid-template-columns: 1.25fr 1fr;
      gap: 20px;
      align-items: start;
    }

    @media (max-width: 880px) {
      .grid {
        grid-template-columns: 1fr;
      }
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
      margin-bottom: 18px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }

    .pesan-flash {
      padding: 11px 15px;
      border-radius: 10px;
      margin-bottom: 16px;
      background: var(--success-bg);
      color: var(--success);
      border: 1px solid var(--success-border);
      font-size: 14px;
      font-weight: 500;
    }

    .form-cari {
      display: flex;
      gap: 8px;
      align-items: center;
      flex-wrap: wrap;
    }

    .link-reset {
      color: var(--muted);
      font-size: 13px;
      text-decoration: none;
      margin-left: 4px;
    }

    .link-reset:hover {
      color: var(--text);
      text-decoration: underline;
    }

    .hasil-cari {
      margin-top: 12px;
      padding: 10px 14px;
      background: var(--surface-subtle);
      border-radius: 8px;
      border: 1px solid var(--border);
    }

    .hasil-cari ul {
      margin: 6px 0 0;
      padding-left: 18px;
    }

    .kantin-header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 6px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 6px;
    }

    .kantin-header small {
      color: var(--muted);
      font-weight: 400;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 8px;
      font-size: 14px;
    }

    th, td {
      border-bottom: 1px solid var(--border);
      padding: 8px 8px;
      text-align: left;
      vertical-align: middle;
    }

    th {
      background: var(--surface-subtle);
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    tbody tr:hover {
      background: #f8fafc;
    }

    .stok-habis {
      color: var(--danger);
      font-weight: 600;
      font-size: 12px;
    }

    input[type="text"],
    input[type="number"],
    select {
      padding: 6px 9px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      font-size: 14px;
      background: var(--surface);
      color: var(--text);
    }

    input:focus,
    select:focus {
      outline: 2px solid rgba(37, 99, 235, 0.25);
      border-color: var(--primary);
    }

    button {
      background: var(--primary);
      color: #ffffff;
      border: none;
      border-radius: 8px;
      padding: 6px 12px;
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 0.15s ease;
    }

    button:hover:not(:disabled) {
      background: var(--primary-hover);
    }

    button:disabled {
      opacity: 0.45;
      cursor: not-allowed;
    }

    .btn-batal {
      background: var(--danger);
    }

    .btn-batal:hover:not(:disabled) {
      background: var(--danger-hover);
    }

    .total-box {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin: 12px 0;
      padding-top: 10px;
      border-top: 1px solid var(--border);
      font-size: 15px;
    }

    .pesanan-card {
      border-top: 1px solid var(--border);
      padding-top: 12px;
      margin-top: 12px;
    }

    .pesanan-card:first-child {
      border-top: none;
      padding-top: 0;
      margin-top: 0;
    }

    .pesanan-meta {
      font-size: 14px;
      margin-bottom: 6px;
    }

    .pesanan-card ul {
      margin: 6px 0 10px;
      padding-left: 18px;
      font-size: 14px;
      color: #334155;
    }

    .inline {
      display: inline-flex;
      gap: 6px;
      align-items: center;
      flex-wrap: wrap;
      margin-top: 4px;
    }

    .kosong {
      color: var(--muted);
      font-size: 14px;
      margin: 4px 0;
    }
  </style>
</head>
<body>
  <div class="header-app">
    <h1>Kantin FST</h1>
    <div class="badge-user">
      Pengguna aktif: <strong>{{ pelanggan.nama }}</strong> ({{ pelanggan.id_pengguna }})
    </div>
  </div>

  {% with messages = get_flashed_messages() %}
    {% if messages %}
      {% for msg in messages %}
        <div class="pesan-flash">{{ msg }}</div>
      {% endfor %}
    {% endif %}
  {% endwith %}

  <div class="card">
    <h2>Kelola Pengguna</h2>
    <div class="user-panel">
      <div class="user-box">
        <label for="pilih-user">Ganti Pengguna Aktif</label>
        <form method="post" action="{{ url_for('ganti_pengguna') }}" class="inline">
          <select id="pilih-user" name="id_pengguna">
            {% for u in daftar_pelanggan %}
              <option value="{{ u.id_pengguna }}" {% if u.id_pengguna == pelanggan.id_pengguna %}selected{% endif %}>
                {{ u.nama }} ({{ u.id_pengguna }})
              </option>
            {% endfor %}
          </select>
          <button type="submit">Pilih</button>
        </form>
      </div>

      <div class="user-box">
        <label for="nama-baru">Ubah Nama Pengguna Aktif</label>
        <form method="post" action="{{ url_for('ubah_nama_pengguna') }}" class="inline">
          <input id="nama-baru" type="text" name="nama_baru" value="{{ pelanggan.nama }}" placeholder="Nama baru..." required style="width: 150px;">
          <button type="submit">Simpan Nama</button>
        </form>
      </div>

      <div class="user-box">
        <label for="id-user-baru">Tambah Pengguna Baru</label>
        <form method="post" action="{{ url_for('tambah_pengguna') }}" class="inline">
          <input id="id-user-baru" type="text" name="id_pengguna" placeholder="ID (mis. C05)" required style="width: 88px;">
          <input type="text" name="nama" placeholder="Nama pelanggan" required style="width: 130px;">
          <button type="submit">+ Tambah</button>
        </form>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>Cari Menu</h2>
    <form method="get" action="{{ url_for('beranda') }}" class="form-cari">
      <input type="text" name="q" value="{{ kata_cari }}" placeholder="Contoh: es teh, nasi, kopi...">
      <button type="submit">Cari</button>
      {% if kata_cari %}
        <a href="{{ url_for('beranda') }}" class="link-reset">Reset</a>
      {% endif %}
    </form>

    {% if hasil_cari %}
      <div class="hasil-cari">
        <strong>Hasil Pencarian "{{ kata_cari }}"</strong>
        <ul>
          {% for kantin, menu in hasil_cari %}
            <li>
              <strong>{{ kantin.nama }}</strong> - {{ menu.nama }}
              (Rp{{ "{:,.0f}".format(menu.harga) }}, stok {{ menu.stok }})
            </li>
          {% endfor %}
        </ul>
      </div>
    {% elif kata_cari %}
      <p class="kosong">Tidak ada menu yang cocok dengan "{{ kata_cari }}".</p>
    {% endif %}
  </div>

  <div class="grid">
    <div class="card">
      <h2>Daftar Kantin & Menu</h2>
      {% for kantin in fc.daftar_kantin %}
        <div class="kantin-header">
          <h3>{{ kantin.nama }}</h3>
          <small>Penjual: {{ kantin.penjual.nama }}</small>
        </div>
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
                <td>
                  {% if menu.stok > 0 %}
                    {{ menu.stok }}
                  {% else %}
                    <span class="stok-habis">HABIS</span>
                  {% endif %}
                </td>
                <td>
                  <form method="post" action="{{ url_for('tambah_keranjang') }}" class="inline">
                    <input type="hidden" name="nomor_kantin" value="{{ kantin.nomor }}">
                    <input type="hidden" name="nama_menu" value="{{ menu.nama }}">
                    <input type="number" name="jumlah" value="1" min="1" style="width: 56px;">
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
        <h2>Keranjang Belanja ({{ pelanggan.nama }})</h2>
        {% if pelanggan.keranjang.kosong() %}
          <p class="kosong">Keranjang masih kosong.</p>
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
                    {% if item.menu.kantin %}<br><small style="color: var(--muted);">({{ item.menu.kantin.nama }})</small>{% endif %}
                  </td>
                  <td>{{ item.jumlah }}</td>
                  <td>Rp{{ "{:,.0f}".format(item.subtotal()) }}</td>
                  <td>
                    <form method="post" action="{{ url_for('hapus_keranjang') }}" class="inline">
                      <input type="hidden" name="nomor_kantin" value="{{ item.menu.kantin.nomor }}">
                      <input type="hidden" name="nama_menu" value="{{ item.menu.nama }}">
                      <button type="submit" class="btn-batal">Hapus</button>
                    </form>
                  </td>
                </tr>
              {% endfor %}
            </tbody>
          </table>
          <div class="total-box">
            <span>Total</span>
            <strong>Rp{{ "{:,.0f}".format(pelanggan.keranjang.hitung_total()) }}</strong>
          </div>
          <form method="post" action="{{ url_for('checkout') }}">
            <button type="submit" style="width: 100%;">Checkout (Buat Pesanan per Kantin)</button>
          </form>
        {% endif %}
      </div>

      <div class="card">
        <h2>Daftar Pesanan</h2>
        {% if not pesanan_list %}
          <p class="kosong">Belum ada pesanan dibuat.</p>
        {% else %}
          {% for p in pesanan_list %}
            <div class="pesanan-card">
              <div class="pesanan-meta">
                <strong>{{ p.id_pesanan }}</strong>
                — Pemesan: <strong>{{ p.pelanggan.nama }}</strong>
                {% if p.kantin %} — {{ p.kantin.nama }}{% endif %}
                | Status: <strong>{{ p.status.value }}</strong>
                | Total: <strong>Rp{{ "{:,.0f}".format(p.hitung_total()) }}</strong>
              </div>
              <ul>
                {% for item in p.daftar_item %}
                  <li>{{ item.menu.nama }} x{{ item.jumlah }} = Rp{{ "{:,.0f}".format(item.subtotal()) }}</li>
                {% endfor %}
              </ul>

              {% if p.status.name == "MENUNGGU_PEMBAYARAN" %}
                <form method="post" action="{{ url_for('bayar_pesanan', id_pesanan=p.id_pesanan) }}" class="inline">
                  <input type="number" name="uang_diterima" placeholder="Uang tunai (Rp)" min="1" required style="width: 135px;">
                  <button type="submit">Bayar Tunai</button>
                </form>
                <form method="post" action="{{ url_for('batalkan_pesanan', id_pesanan=p.id_pesanan) }}" class="inline">
                  <button type="submit" class="btn-batal">Batalkan</button>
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


def cari_pelanggan(id_pengguna):
    for u in daftar_pelanggan:
        if u.id_pengguna == id_pengguna:
            return u
    raise ValueError(f"Pengguna '{id_pengguna}' tidak ditemukan.")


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
        pelanggan=pelanggan_aktif,
        daftar_pelanggan=daftar_pelanggan,
        pesanan_list=pesanan_list,
        kata_cari=kata_cari,
        hasil_cari=hasil_cari,
    )


@app.post("/pengguna/ganti")
def ganti_pengguna():
    global pelanggan_aktif
    try:
        id_pengguna = request.form.get("id_pengguna", "").strip()
        pelanggan_aktif = cari_pelanggan(id_pengguna)
        flash(f"Pengguna aktif diganti ke {pelanggan_aktif.nama} ({pelanggan_aktif.id_pengguna}).")
    except Exception as err:
        flash(f"Gagal mengganti pengguna: {err}")
    return redirect(url_for("beranda"))


@app.post("/pengguna/ubah-nama")
def ubah_nama_pengguna():
    global pelanggan_aktif, pesanan_list
    try:
        nama_baru = request.form.get("nama_baru", "").strip()
        if not nama_baru:
            raise ValueError("Nama pengguna tidak boleh kosong.")

        lama = pelanggan_aktif
        baru = Pelanggan(lama.id_pengguna, nama_baru)
        for item in lama.keranjang.daftar_item:
            baru.tambah_ke_keranjang(item.menu, item.jumlah)
        baru._riwayat_pesanan.extend(lama.riwayat_pesanan)

        for idx, u in enumerate(daftar_pelanggan):
            if u is lama:
                daftar_pelanggan[idx] = baru
                break

        for p in pesanan_list:
            if p.pelanggan is lama:
                p._pelanggan = baru

        pelanggan_aktif = baru
        flash(f"Nama pengguna ({baru.id_pengguna}) berhasil diubah menjadi '{baru.nama}'.")
    except Exception as err:
        flash(f"Gagal mengubah nama: {err}")
    return redirect(url_for("beranda"))


@app.post("/pengguna/tambah")
def tambah_pengguna():
    global pelanggan_aktif
    try:
        id_pengguna = request.form.get("id_pengguna", "").strip()
        nama = request.form.get("nama", "").strip()
        if not id_pengguna:
            raise ValueError("ID pengguna tidak boleh kosong.")
        if any(u.id_pengguna.lower() == id_pengguna.lower() for u in daftar_pelanggan):
            raise ValueError(f"ID pengguna '{id_pengguna}' sudah digunakan.")

        user_baru = Pelanggan(id_pengguna, nama)
        daftar_pelanggan.append(user_baru)
        pelanggan_aktif = user_baru
        flash(f"Pengguna baru '{user_baru.nama}' ({user_baru.id_pengguna}) ditambahkan dan aktif.")
    except Exception as err:
        flash(f"Gagal menambah pengguna: {err}")
    return redirect(url_for("beranda"))


@app.post("/keranjang/tambah")
def tambah_keranjang():
    try:
        nomor_kantin = parse_int(request.form.get("nomor_kantin"), "Nomor kantin")
        nama_menu = request.form.get("nama_menu", "")
        jumlah = parse_int(request.form.get("jumlah"), "Jumlah")

        kantin = fc.kantin(nomor_kantin)
        menu = kantin.ambil_menu(nama_menu)
        pelanggan_aktif.tambah_ke_keranjang(menu, jumlah)
        flash(f"Menambahkan {jumlah}x {menu.nama} ({kantin.nama}) ke keranjang {pelanggan_aktif.nama}.")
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
        pelanggan_aktif.keranjang.hapus_item(menu)
        flash(f"Menghapus {menu.nama} dari keranjang {pelanggan_aktif.nama}.")
    except Exception as err:
        flash(f"Gagal menghapus item: {err}")
    return redirect(url_for("beranda"))


@app.post("/checkout")
def checkout():
    try:
        pesanan_baru = pelanggan_aktif.buat_pesanan()
        pesanan_list.extend(pesanan_baru)
        flash(f"Berhasil membuat {len(pesanan_baru)} pesanan atas nama {pelanggan_aktif.nama}.")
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