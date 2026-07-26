from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from anggota.models import Anggota
from petugas.models import (
    Buku,
    Denda,
    EksemplarBuku,
    Peminjaman,
    Pengembalian,
    Petugas,
)


def kepala_required(view_function):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.groups.filter(
            name='Kepala Perpustakaan'
        ).exists():
            raise PermissionDenied

        return view_function(request, *args, **kwargs)

    return wrapper


@kepala_required
def dashboard_kepala(request):
    hari_ini = timezone.localdate()
    awal_bulan = hari_ini.replace(day=1)

    # Perbarui status keterlambatan
    Peminjaman.objects.filter(
        status=Peminjaman.Status.AKTIF,
        tanggal_jatuh_tempo__lt=hari_ini
    ).update(
        status=Peminjaman.Status.TERLAMBAT
    )

    total_judul = Buku.objects.count()
    total_eksemplar = EksemplarBuku.objects.count()

    buku_tersedia = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.TERSEDIA
    ).count()

    buku_dipinjam = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.DIPINJAM
    ).count()

    buku_perbaikan = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.PERBAIKAN
    ).count()

    buku_hilang = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.HILANG
    ).count()

    anggota_aktif = Anggota.objects.filter(
        status=Anggota.Status.AKTIF
    ).count()

    total_petugas = Petugas.objects.filter(
        aktif=True
    ).count()

    peminjaman_bulan_ini = Peminjaman.objects.filter(
        tanggal_pinjam__date__gte=awal_bulan
    ).count()

    pengembalian_bulan_ini = Pengembalian.objects.filter(
        tanggal_kembali__date__gte=awal_bulan
    ).count()

    peminjaman_terlambat = Peminjaman.objects.filter(
        status=Peminjaman.Status.TERLAMBAT
    ).count()

    denda_belum_lunas = (
        Denda.objects
        .filter(status=Denda.Status.BELUM_LUNAS)
        .prefetch_related('pembayaran')
    )

    total_denda_belum_lunas = sum(
        (denda.sisa_denda for denda in denda_belum_lunas),
        Decimal('0.00')
    )

    buku_populer = (
        Buku.objects
        .annotate(
            jumlah_dipinjam=Count(
                'eksemplar__riwayat_peminjaman',
                distinct=True
            )
        )
        .select_related('kategori')
        .prefetch_related('penulis')
        .order_by('-jumlah_dipinjam', 'judul')[:5]
    )

    kinerja_petugas = (
        Petugas.objects
        .filter(aktif=True)
        .annotate(
            jumlah_peminjaman=Count(
                'peminjaman_diproses',
                filter=Q(
                    peminjaman_diproses__tanggal_pinjam__date__gte=(
                        awal_bulan
                    )
                ),
                distinct=True
            ),
            jumlah_pengembalian=Count(
                'pengembalian_diproses',
                filter=Q(
                    pengembalian_diproses__tanggal_kembali__date__gte=(
                        awal_bulan
                    )
                ),
                distinct=True
            )
        )
        .order_by('-jumlah_peminjaman')
    )

    transaksi_terbaru = (
        Peminjaman.objects
        .select_related('anggota', 'petugas')
        .prefetch_related(
            'detail__eksemplar__buku'
        )
        .order_by('-tanggal_pinjam')[:5]
    )

    context = {
        'total_judul': total_judul,
        'total_eksemplar': total_eksemplar,
        'buku_tersedia': buku_tersedia,
        'buku_dipinjam': buku_dipinjam,
        'buku_perbaikan': buku_perbaikan,
        'buku_hilang': buku_hilang,
        'anggota_aktif': anggota_aktif,
        'total_petugas': total_petugas,
        'peminjaman_bulan_ini': peminjaman_bulan_ini,
        'pengembalian_bulan_ini': pengembalian_bulan_ini,
        'peminjaman_terlambat': peminjaman_terlambat,
        'total_denda_belum_lunas': total_denda_belum_lunas,
        'buku_populer': buku_populer,
        'kinerja_petugas': kinerja_petugas,
        'transaksi_terbaru': transaksi_terbaru,
        'awal_bulan': awal_bulan,
    }

    return render(
        request,
        'kepalaperpustakaan/dashboard.html',
        context
    )