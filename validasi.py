"""Fungsi validasi bersama (satu tempat, dipakai ulang di seluruh modul)."""


def adalah_bilangan_bulat(nilai):
    """int murni; bool (True/False) ditolak walau bool adalah subclass int."""
    return isinstance(nilai, int) and not isinstance(nilai, bool)


def adalah_angka(nilai):
    """int/float murni; bool ditolak."""
    return isinstance(nilai, (int, float)) and not isinstance(nilai, bool)


def validasi_jumlah(jumlah):
    """Jumlah porsi: bilangan bulat > 0."""
    if not adalah_bilangan_bulat(jumlah) or jumlah <= 0:
        raise ValueError("Jumlah harus bilangan bulat lebih dari 0.")
