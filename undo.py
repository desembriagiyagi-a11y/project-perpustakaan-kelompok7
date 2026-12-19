#Tahap 3 — Stack (Undo)
from riwayat import catat_riwayat


class Stack:
    """Struktur data Stack (LIFO) untuk fitur Undo."""

    def __init__(self):
        self._data = []

    def push(self, item):
        self._data.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self._data.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self._data[-1]

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def clear(self):
        """Mengosongkan stack menggunakan operasi pop() sampai habis."""
        while not self.is_empty():
            self.pop()


# Instance global stack undo
stack_undo = Stack()


def rekam_undo(aksi, kode_buku, data_pulih, posisi=None):
    """Fitur U2: Merekam satu entri aksi ke stack undo."""
    entri = {
        "aksi": aksi,
        "kode_buku": kode_buku,
        "data_pulih": data_pulih,
    }
    if posisi is not None:
        entri["posisi"] = posisi
    stack_undo.push(entri)


def kosongkan_undo():
    """Digunakan Tahap 4 (Q5) untuk mengosongkan stack undo saat antrean berubah."""
    stack_undo.clear()


def lihat_aksi_terakhir():
    """Fitur U5: Melihat jumlah aksi dan aksi paling atas menggunakan peek()."""
    if stack_undo.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return

    terakhir = stack_undo.peek()
    aksi = terakhir["aksi"]
    kode = terakhir["kode_buku"]
    data_pulih = terakhir["data_pulih"]

    print(f"Aksi yang bisa dibatalkan: {stack_undo.size()}")
    if aksi in ("PINJAM", "KEMBALI"):
        print(f"Aksi terakhir: {aksi} buku {kode} (status lama: {data_pulih})")
    elif aksi == "HAPUS":
        print(
            f"Aksi terakhir: HAPUS buku {kode} "
            f"(judul: {data_pulih['judul']}, posisi: {terakhir['posisi']})"
        )
    else:
        print(f"Aksi terakhir: {aksi} buku {kode}")


def undo_terakhir(
    daftar_buku,
    cari_buku_fn,
    hapus_buku_inti_fn,
    ubah_status_inti_fn,
    sisipkan_buku_inti_fn,
):
    """
    Fitur U3 & U4: Membatalkan aksi teratas memakai fungsi inti (bukan F1/F4/F6)
    lalu mencatat aksi UNDO ke riwayat.
    """
    if stack_undo.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return

    entri = stack_undo.pop()
    aksi = entri["aksi"]
    kode = entri["kode_buku"]
    data_pulih = entri["data_pulih"]

    if aksi == "TAMBAH":
        _, buku = cari_buku_fn(daftar_buku, kode)
        if buku is None:
            print(f"Data buku '{kode}' tidak ditemukan saat proses Undo.")
            return
        judul = buku["judul"]
        ringkasan = f"{buku['genre']}; {buku['tahun_terbit']}"
        hapus_buku_inti_fn(daftar_buku, kode)
        catat_riwayat("UNDO", kode, judul, ringkasan, "-", aksi_dibatalkan="TAMBAH")
        print(f"Undo berhasil: penambahan buku '{judul}' dibatalkan.")

    elif aksi == "PINJAM":
        _, buku = cari_buku_fn(daftar_buku, kode)
        if buku is None:
            print(f"Data buku '{kode}' tidak ditemukan saat proses Undo.")
            return
        judul = buku["judul"]
        ubah_status_inti_fn(buku, data_pulih)  # "Tersedia"
        catat_riwayat("UNDO", kode, judul, "Dipinjam", data_pulih, aksi_dibatalkan="PINJAM")
        print(
            f"Undo berhasil: peminjaman buku '{judul}' dibatalkan. "
            f"Status dikembalikan dari Dipinjam menjadi {data_pulih}."
        )

    elif aksi == "KEMBALI":
        _, buku = cari_buku_fn(daftar_buku, kode)
        if buku is None:
            print(f"Data buku '{kode}' tidak ditemukan saat proses Undo.")
            return
        judul = buku["judul"]
        ubah_status_inti_fn(buku, data_pulih)  # "Dipinjam"
        catat_riwayat("UNDO", kode, judul, "Tersedia", data_pulih, aksi_dibatalkan="KEMBALI")
        print(
            f"Undo berhasil: pengembalian buku '{judul}' dibatalkan. "
            f"Status dikembalikan dari Tersedia menjadi {data_pulih}."
        )

    elif aksi == "HAPUS":
        salinan_buku = data_pulih.copy()
        posisi = entri.get("posisi", len(daftar_buku))
        judul = salinan_buku["judul"]
        ringkasan = f"{salinan_buku['genre']}; {salinan_buku['tahun_terbit']}"
        sisipkan_buku_inti_fn(daftar_buku, salinan_buku, posisi)
        catat_riwayat("UNDO", kode, judul, "-", ringkasan, aksi_dibatalkan="HAPUS")
        print(f"Undo berhasil: buku '{judul}' dikembalikan ke koleksi.")
