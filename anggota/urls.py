from django.urls import path

from . import views
from . import views_katalog
from . import views_riwayat


app_name = 'anggota'

urlpatterns = [
    # Registrasi
    path(
        'registrasi/',
        views.registrasi_anggota,
        name='registrasi'
    ),

    # Dashboard
    path(
        'anggota/',
        views.dashboard_anggota,
        name='dashboard'
    ),

    # Katalog
    path(
        'anggota/katalog/',
        views_katalog.katalog_buku,
        name='katalog'
    ),
    path(
        'anggota/katalog/<int:pk>/',
        views_katalog.detail_katalog_buku,
        name='detail_buku'
    ),

    # Peminjaman Online
    path(
        'anggota/buku/<int:buku_id>/pinjam/',
        views_katalog.pinjam_buku,
        name='pinjam_buku'
    ),

    # Riwayat Peminjaman
    path(
        'anggota/riwayat/',
        views_riwayat.riwayat_peminjaman,
        name='riwayat_peminjaman'
    ),

    # Denda
    path(
        'anggota/denda/',
        views_riwayat.daftar_denda_anggota,
        name='denda'
    ),

    # Kartu Anggota
    path(
        'anggota/kartu/',
        views.kartu_anggota,
        name='kartu'
    ),

    # Profil
    path(
        'anggota/profil/',
        views.profil_anggota,
        name='profil'
    ),
]