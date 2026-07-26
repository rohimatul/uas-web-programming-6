from django.urls import path

from . import views
from . import views_buku
from . import views_denda
from . import views_pengembalian
from . import views_transaksi
from . import views_anggota


app_name = 'petugas'

urlpatterns = [
    # Dashboard Petugas
    path(
        'petugas/',
        views.dashboard_petugas,
        name='dashboard'
    ),

    # Verifikasi Anggota
    path(
        'petugas/verifikasi-anggota/',
        views.daftar_verifikasi_anggota,
        name='verifikasi_anggota'
    ),
    path(
        'petugas/verifikasi-anggota/<int:anggota_id>/proses/',
        views.proses_verifikasi_anggota,
        name='proses_verifikasi_anggota'
    ),

    # Data Master
    path(
        'petugas/master-data/',
        views_buku.master_data,
        name='master_data'
    ),
    path(
        'petugas/master-data/<str:jenis>/tambah/',
        views_buku.tambah_master,
        name='tambah_master'
    ),
    path(
        'petugas/master-data/<str:jenis>/<int:pk>/ubah/',
        views_buku.ubah_master,
        name='ubah_master'
    ),
    path(
        'petugas/master-data/<str:jenis>/<int:pk>/hapus/',
        views_buku.hapus_master,
        name='hapus_master'
    ),

    # Data Buku
    path(
        'petugas/buku/',
        views_buku.daftar_buku,
        name='daftar_buku'
    ),
    path(
        'petugas/buku/tambah/',
        views_buku.tambah_buku,
        name='tambah_buku'
    ),
    path(
        'petugas/buku/<int:pk>/',
        views_buku.detail_buku,
        name='detail_buku'
    ),
    path(
        'petugas/buku/<int:pk>/ubah/',
        views_buku.ubah_buku,
        name='ubah_buku'
    ),
    path(
        'petugas/buku/<int:pk>/hapus/',
        views_buku.hapus_buku,
        name='hapus_buku'
    ),

    # Eksemplar Buku
    path(
        'petugas/buku/<int:buku_id>/eksemplar/tambah/',
        views_buku.tambah_eksemplar,
        name='tambah_eksemplar'
    ),
    path(
        'petugas/eksemplar/<int:pk>/ubah/',
        views_buku.ubah_eksemplar,
        name='ubah_eksemplar'
    ),
    path(
        'petugas/eksemplar/<int:pk>/hapus/',
        views_buku.hapus_eksemplar,
        name='hapus_eksemplar'
    ),
        # Transaksi Peminjaman
    path(
        'petugas/peminjaman/',
        views_transaksi.daftar_peminjaman,
        name='daftar_peminjaman'
    ),
    path(
        'petugas/peminjaman/tambah/',
        views_transaksi.tambah_peminjaman,
        name='tambah_peminjaman'
    ),
    path(
        'petugas/peminjaman/<int:pk>/',
        views_transaksi.detail_peminjaman,
        name='detail_peminjaman'
    ),
        # Pengembalian Buku
    path(
        'petugas/pengembalian/',
        views_pengembalian.daftar_pengembalian,
        name='daftar_pengembalian'
    ),
    path(
        'petugas/pengembalian/tambah/',
        views_pengembalian.tambah_pengembalian,
        name='tambah_pengembalian'
    ),
    path(
        'petugas/pengembalian/<int:pk>/',
        views_pengembalian.detail_pengembalian,
        name='detail_pengembalian'
    ),
        # Denda
    path(
        'petugas/denda/',
        views_denda.daftar_denda,
        name='daftar_denda'
    ),
    path(
        'petugas/denda/<int:pk>/',
        views_denda.detail_denda,
        name='detail_denda'
    ),
    path(
        'petugas/denda/<int:pk>/bayar/',
        views_denda.bayar_denda,
        name='bayar_denda'
    ),
        # Data Anggota
    path(
        'petugas/anggota/',
        views_anggota.daftar_anggota,
        name='daftar_anggota'
    ),
    path(
        'petugas/anggota/<int:pk>/',
        views_anggota.detail_anggota,
        name='detail_anggota'
    ),
    path(
        'petugas/anggota/<int:pk>/status/',
        views_anggota.ubah_status_anggota,
        name='ubah_status_anggota'
    ),
]