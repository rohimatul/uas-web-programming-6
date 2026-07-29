from django.contrib import admin

from .models import (
    Buku,
    Denda,
    DetailPeminjaman,
    EksemplarBuku,
    Kategori,
    NotifikasiWhatsApp,
    PembayaranDenda,
    Peminjaman,
    Penerbit,
    Pengembalian,
    Penulis,
    Petugas,
    Rak,
    RiwayatVerifikasiAnggota,
)


admin.site.register([
    Petugas,
    RiwayatVerifikasiAnggota,
    Kategori,
    Penulis,
    Penerbit,
    Rak,
    Buku,
    EksemplarBuku,
    Peminjaman,
    DetailPeminjaman,
    Pengembalian,
    Denda,
    PembayaranDenda,
    NotifikasiWhatsApp,
])
