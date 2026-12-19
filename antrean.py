#Tahap 4 — Queue (Antrean)
from collections import deque
from riwayat import catat_riwayat
from undo import kosongkan_undo


class Queue:
    """Struktur data Queue (FIFO) berbasis collections.deque."""

    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        self._data.append(item)

    def dequeue(self):
        if self.is_empty():
            return None
        return self._data.popleft()

    def front(self):
        if self.is_empty():
            return None
        return self._data[0]

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def to_list(self):
        """Mengembalikan salinan isi antrean untuk keperluan tampilan."""
        return list(self._data)


# Penampung antrean per buku: {kode_buku: Queue}
antrean_pemesanan = {}
_counter_no_pesan = 0


def jumlah_pemesan(kode_buku):
    """Fungsi bantu Q1: Mengembalikan jumlah pemesan pada buku tertentu."""
    if kode_buku not in antrean_pemesanan:
        return 0
    return antrean_pemesanan[kode_buku].size()


def bisa_dipinjam_langsung(buku):
    """Fungsi bantu Q1: True jika status Tersedia dan tidak ada pemesan."""
    return buku["status"] == "Tersedia" and jumlah_pemesan(buku["kode_buku"]) == 0


def pesan_buku(daftar_buku, cari_buku_fn):
    """Fitur Q3: Mendaftarkan pemesan ke antrean buku yang tidak bisa dipinjam langsung."""
    global _counter_no_pesan

    kode = input("Masukkan kode buku yang ingin dipesan: ").strip()
    if not kode:
        print("Kode buku tidak boleh kosong.")
        return

    _, buku = cari_buku_fn(daftar_buku, kode)
    if buku is None:
        print(f"Buku dengan kode '{kode}' tidak ditemukan dalam koleksi.")
        return

    nama = input("Masukkan nama pemesan: ").strip()
    if not nama:
        print("Nama pemesan tidak boleh kosong.")
        return

    if bisa_dipinjam_langsung(buku):
        print(
            f"Buku '{buku['judul']}' tersedia dan tidak ada antrean. "
            f"Gunakan menu Update status untuk meminjam."
        )
        return

    _counter_no_pesan += 1
    if kode not in antrean_pemesanan:
        antrean_pemesanan[kode] = Queue()

    antrean_pemesanan[kode].enqueue({
        "no_pesan": _counter_no_pesan,
        "nama_pemesan": nama,
    })
    posisi = antrean_pemesanan[kode].size()

    # Q5: Pendaftaran antrean yang berhasil mengosongkan stack undo
    kosongkan_undo()

    print(
        f"Pemesan {nama} masuk antrean buku '{buku['judul']}' "
        f"(no. pesan {_counter_no_pesan}, posisi {posisi})."
    )


def layani_pemesan(daftar_buku, cari_buku_fn, ubah_status_inti_fn):
    """Fitur Q4 & Q5: Meminjamkan buku kepada pemesan terdepan dari antrean."""
    kode = input("Masukkan kode buku yang akan dilayani: ").strip()
    if not kode:
        print("Kode buku tidak boleh kosong.")
        return

    _, buku = cari_buku_fn(daftar_buku, kode)
    if buku is None:
        print(f"Buku dengan kode '{kode}' tidak ditemukan dalam koleksi.")
        return

    if jumlah_pemesan(kode) == 0:
        print(f"Tidak ada pemesan untuk buku '{buku['judul']}'.")
        return

    # Wajib memeriksa status buku sebelum front() dan dequeue()
    if buku["status"] != "Tersedia":
        print(
            f"Buku '{buku['judul']}' masih berstatus Dipinjam. "
            f"Pemesan baru bisa dilayani setelah buku dikembalikan."
        )
        return

    antrean = antrean_pemesanan[kode]
    pemesan_depan = antrean.front()

    print(
        f"Pemesan terdepan untuk buku '{buku['judul']}': "
        f"{pemesan_depan['nama_pemesan']} (no. pesan {pemesan_depan['no_pesan']})"
    )

    while True:
        pilihan = input(
            "Pilihan: [y] pinjamkan, [t] pemesan tidak jadi, [n] kembali: "
        ).strip().lower()
        if pilihan in ("y", "t", "n"):
            break
        print("Pilihan tidak valid. Masukkan y, t, atau n.")

    if pilihan == "y":
        pemesan = antrean.dequeue()
        ubah_status_inti_fn(buku, "Dipinjam")
        catat_riwayat(
            "PINJAM_ANTREAN",
            buku["kode_buku"],
            buku["judul"],
            "Tersedia",
            "Dipinjam",
            aksi_dibatalkan="-",
            keterangan=pemesan["nama_pemesan"],
        )
        kosongkan_undo()
        print(
            f"Buku '{buku['judul']}' dipinjamkan kepada {pemesan['nama_pemesan']} "
            f"(no. pesan {pemesan['no_pesan']}). Status diubah: Tersedia menjadi Dipinjam."
        )

    elif pilihan == "t":
        pemesan = antrean.dequeue()
        print(f"Pemesan {pemesan['nama_pemesan']} dikeluarkan dari antrean (tidak jadi).")

    else:  # pilihan == "n"
        print(
            f"Proses dibatalkan. Pemesan {pemesan_depan['nama_pemesan']} "
            f"tetap berada di urutan terdepan."
        )


def lihat_antrean(daftar_buku, cari_buku_fn):
    """Fitur Q6: Menampilkan seluruh antrean pemesanan dikelompokkan per buku."""
    ada_antrean = False

    for kode, antrean in antrean_pemesanan.items():
        if antrean.is_empty():
            continue

        ada_antrean = True
        _, buku = cari_buku_fn(daftar_buku, kode)
        judul = buku["judul"] if buku else "(Buku tidak ditemukan)"
        status = buku["status"] if buku else "-"

        print(f"\nBuku: '{judul}' ({kode}, status {status}, menunggu {antrean.size()})")
        print("-" * 52)
        print(f"{'Posisi':<8} {'No. Pesan':<12} {'Nama Pemesan':<30}")
        print("-" * 52)

        for idx, item in enumerate(antrean.to_list(), start=1):
            print(f"{idx:<8} {item['no_pesan']:<12} {item['nama_pemesan']:<30}")

        print("-" * 52)
        if not antrean.is_empty():
            berikutnya = antrean.front()
            print(f"Berikutnya: {berikutnya['nama_pemesan']}.")

    if not ada_antrean:
        print("Belum ada antrean pemesanan.")
