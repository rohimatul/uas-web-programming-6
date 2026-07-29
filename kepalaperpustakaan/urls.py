from django.urls import path

from . import views
from . import views_laporan
from . import views_manajemen


app_name = 'kepalaperpustakaan'

urlpatterns = [
    # Dashboard
    path(
        'kepalaperpustakaan/',
        views.dashboard_kepala,
        name='dashboard'
    ),

    # Laporan Buku
    path(
        'kepalaperpustakaan/laporan/buku/',
        views_laporan.laporan_buku,
        name='laporan_buku'
    ),

    # Laporan Transaksi
    path(
        'kepalaperpustakaan/laporan/transaksi/',
        views_laporan.laporan_transaksi,
        name='laporan_transaksi'
    ),

    # Kinerja Petugas
    path(
        'kepalaperpustakaan/laporan/kinerja-petugas/',
        views_laporan.laporan_kinerja_petugas,
        name='laporan_kinerja'
    ),

    # Kebijakan Perpustakaan
    path(
        'kepalaperpustakaan/kebijakan/',
        views_manajemen.daftar_kebijakan,
        name='daftar_kebijakan'
    ),
    path(
        'kepalaperpustakaan/kebijakan/tambah/',
        views_manajemen.tambah_kebijakan,
        name='tambah_kebijakan'
    ),
    path(
        'kepalaperpustakaan/kebijakan/<int:pk>/ubah/',
        views_manajemen.ubah_kebijakan,
        name='ubah_kebijakan'
    ),
    path(
        'kepalaperpustakaan/kebijakan/<int:pk>/hapus/',
        views_manajemen.hapus_kebijakan,
        name='hapus_kebijakan'
    ),

    # Riwayat Jabatan
    path(
        'kepalaperpustakaan/riwayat-jabatan/',
        views_manajemen.daftar_riwayat_jabatan,
        name='riwayat_jabatan'
    ),
    path(
        'kepalaperpustakaan/riwayat-jabatan/tambah/',
        views_manajemen.tambah_riwayat_jabatan,
        name='tambah_riwayat_jabatan'
    ),
    path(
        'kepalaperpustakaan/riwayat-jabatan/<int:pk>/ubah/',
        views_manajemen.ubah_riwayat_jabatan,
        name='ubah_riwayat_jabatan'
    ),
    path(
        'kepalaperpustakaan/riwayat-jabatan/<int:pk>/hapus/',
        views_manajemen.hapus_riwayat_jabatan,
        name='hapus_riwayat_jabatan'
    ),

    # Evaluasi Petugas
    path(
        'kepalaperpustakaan/evaluasi-petugas/',
        views_manajemen.daftar_evaluasi_petugas,
        name='daftar_evaluasi'
    ),
    path(
        'kepalaperpustakaan/evaluasi-petugas/tambah/',
        views_manajemen.tambah_evaluasi_petugas,
        name='tambah_evaluasi'
    ),
    path(
        'kepalaperpustakaan/evaluasi-petugas/<int:pk>/ubah/',
        views_manajemen.ubah_evaluasi_petugas,
        name='ubah_evaluasi'
    ),
    path(
        'kepalaperpustakaan/evaluasi-petugas/<int:pk>/hapus/',
        views_manajemen.hapus_evaluasi_petugas,
        name='hapus_evaluasi'
    ),

    # Laporan Kehadiran
    path(
        'kepalaperpustakaan/laporan/kehadiran/',
        views_laporan.laporan_kehadiran,
        name='laporan_kehadiran'
    ),
]