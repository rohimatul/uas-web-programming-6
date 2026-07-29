from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Max, OuterRef, Subquery
from django.utils import timezone

from anggota.models import Anggota
from kehadiran.models import Kehadiran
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

            subquery_terakhir = Kehadiran.objects.filter(
                anggota=OuterRef('pk')
            ).order_by('-waktu_masuk').values('waktu_masuk')[:1]

            anggota_nonaktif = Anggota.objects.filter(
                status=Anggota.Status.AKTIF,
            ).annotate(
                absensi_terakhir=Subquery(subquery_terakhir)
            ).filter(
                absensi_terakhir__isnull=True,
                tanggal_daftar__lt=batas
            )

            for anggota in anggota_nonaktif:
                anggota.status = Anggota.Status.NONAKTIF
                anggota.user.is_active = False
                anggota.save(update_fields=['status'])
                anggota.user.save(update_fields=['is_active'])

            anggota_nonaktif2 = Anggota.objects.filter(
                status=Anggota.Status.AKTIF,
                riwayat_kehadiran__waktu_masuk__lt=batas,
            ).exclude(
                riwayat_kehadiran__waktu_masuk__gte=batas,
            )

            for anggota in anggota_nonaktif2:
                anggota.status = Anggota.Status.NONAKTIF
                anggota.user.is_active = False
                anggota.save(update_fields=['status'])
                anggota.user.save(update_fields=['is_active'])

        return self.get_response(request)