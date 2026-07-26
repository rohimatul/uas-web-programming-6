from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone

from anggota.models import Anggota
from .models import Peminjaman


class PerbaruiStatusPeminjamanMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        halaman_aplikasi = request.path.startswith(
            (
                '/anggota/',
                '/petugas/',
                '/kepalaperpustakaan/',
            )
        )

        if halaman_aplikasi:
            Peminjaman.objects.filter(
                status=Peminjaman.Status.AKTIF,
                tanggal_jatuh_tempo__lt=timezone.localdate(),
            ).update(
                status=Peminjaman.Status.TERLAMBAT
            )

        return self.get_response(request)


class NonaktifkanAnggotaTidakAktifMiddleware:
    BATAS_WAKTU = timedelta(days=365)

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        halaman_aplikasi = request.path.startswith(
            (
                '/anggota/',
                '/petugas/',
                '/kepalaperpustakaan/',
            )
        )

        if halaman_aplikasi:
            batas = timezone.now() - self.BATAS_WAKTU

            User.objects.filter(
                is_active=True,
                groups__name='Anggota',
                profil_anggota__status=Anggota.Status.AKTIF,
                last_login__lt=batas,
            ).update(is_active=False)

            Anggota.objects.filter(
                status=Anggota.Status.AKTIF,
                user__is_active=False,
            ).update(status=Anggota.Status.NONAKTIF)

        return self.get_response(request)