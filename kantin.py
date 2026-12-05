from menu import Menu
from user import Penjual


class Kantin:
    """Satu kios di food court (mis. 'Kantin 1'), dikelola oleh satu Penjual."""

    def __init__(self, nomor, penjual):
        if not isinstance(nomor, int) or isinstance(nomor, bool) or nomor <= 0:
            raise ValueError("Nomor kantin harus bilangan bulat lebih dari 0.")
        if not isinstance(penjual, Penjual):
            raise TypeError("Pengelola kantin harus objek Penjual.")
        self._nomor = nomor
        self._penjual = penjual
        self._pesanan_masuk = []
        penjual.kantin = self  # tautkan dua arah (error jika sudah punya kantin lain)

    @property
    def nomor(self):
        return self._nomor

    @property
    def nama(self):
        return f"Kantin {self._nomor}"

    @property
    def penjual(self):
        return self._penjual

    @property
    def daftar_menu(self):
        return self._penjual.daftar_menu

    @property
    def pesanan_masuk(self):
        return list(self._pesanan_masuk)

    def tambah_menu(self, menu):
        """Daftarkan menu ke kantin ini (nama menu unik per kantin)."""
        if not isinstance(menu, Menu):
            raise TypeError("Yang ditambahkan harus objek Menu.")
        if menu.kantin is not None:
            raise ValueError(f"Menu '{menu.nama}' sudah terdaftar di {menu.kantin.nama}.")
        self._penjual.tambah_menu(menu)  # validasi duplikat nama
        menu.kantin = self

    def ambil_menu(self, nama):
        """Cari menu berdasarkan nama persis (tanpa membedakan huruf besar/kecil)."""
        for m in self._penjual.daftar_menu:
            if m.nama.lower() == str(nama).strip().lower():
                return m
        raise ValueError(f"Menu '{nama}' tidak ada di {self.nama}.")

    def catat_pesanan(self, pesanan):
        if pesanan.kantin is not self:
            raise ValueError("Pesanan ini bukan milik kantin ini.")
        self._pesanan_masuk.append(pesanan)

    def __str__(self):
        return (f"{self.nama} (Penjual: {self._penjual.nama}) - "
                f"{len(self._penjual.daftar_menu)} menu")


class FoodCourt:
    """Kumpulan kantin. Secara bawaan berisi 8 kantin: Kantin 1 s.d. Kantin 8."""

    JUMLAH_KANTIN_BAWAAN = 8

    def __init__(self, nama="Food Court FST", jumlah_kantin=JUMLAH_KANTIN_BAWAAN):
        if not isinstance(jumlah_kantin, int) or isinstance(jumlah_kantin, bool) \
                or jumlah_kantin <= 0:
            raise ValueError("Jumlah kantin harus bilangan bulat lebih dari 0.")
        self._nama = nama
        self._daftar_kantin = [
            Kantin(n, Penjual(f"P{n:02d}", f"Penjual Kantin {n}", f"Kantin {n}"))
            for n in range(1, jumlah_kantin + 1)
        ]

    @property
    def nama(self):
        return self._nama

    @property
    def daftar_kantin(self):
        return list(self._daftar_kantin)

    def kantin(self, nomor):
        for k in self._daftar_kantin:
            if k.nomor == nomor:
                return k
        raise ValueError(f"Kantin {nomor} tidak ada di {self._nama}.")

    def cari_menu(self, kata):
        """Cari menu di SEMUA kantin. Mengembalikan list (kantin, menu)."""
        kata = str(kata).strip().lower()
        return [(k, m) for k in self._daftar_kantin
                for m in k.daftar_menu if kata and kata in m.nama.lower()]

    def __len__(self):
        return len(self._daftar_kantin)

    def __str__(self):
        baris = [f"{self._nama} ({len(self)} kantin)"]
        baris += [f"  - {k}" for k in self._daftar_kantin]
        return "\n".join(baris)
