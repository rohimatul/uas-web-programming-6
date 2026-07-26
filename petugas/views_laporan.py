from decimal import Decimal

from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date

from .models import (
    Denda,
    DetailPeminjaman,
    PembayaranDenda,
    Peminjaman,
    Pengembalian,
)
from .views_buku import petugas_required


@petugas_required
def laporan_perpustakaan(request):
    hari_ini = timezone.localdate()
    awal_bulan = hari_ini.replace(day=1)

    tanggal_mulai = (
        parse_date(request.GET.get('mulai', ''))
        or awal_bulan
    )

    tanggal_selesai = (
        parse_date(request.GET.get('selesai', ''))
        or hari_ini
    )

    status = request.GET.get('status', '').strip()

    if tanggal_mulai > tanggal_selesai:
        tanggal_mulai, tanggal_selesai = (
            tanggal_selesai,
            tanggal_mulai,
        )

    daftar_peminjaman = (
        Peminjaman.objects
        .filter(
            tanggal_pinjam__date__range=(
                tanggal_mulai,
                tanggal_selesai,
            )
        )
        .select_related(
            'anggota',
            'petugas',
        )
        .prefetch_related(
            'detail__eksemplar__buku'
        )
        .order_by('-tanggal_pinjam')
    )

    if status:
        daftar_peminjaman = daftar_peminjaman.filter(
            status=status
        )

    total_transaksi = daftar_peminjaman.count()

    total_buku_dipinjam = (
        DetailPeminjaman.objects
        .filter(peminjaman__in=daftar_peminjaman)
        .count()
    )

    total_pengembalian = (
        Pengembalian.objects
        .filter(
            tanggal_kembali__date__range=(
                tanggal_mulai,
                tanggal_selesai,
            )
        )
        .count()
    )

    jumlah_terlambat = (
        daftar_peminjaman
        .filter(status=Peminjaman.Status.TERLAMBAT)
        .count()
    )

    daftar_denda = Denda.objects.filter(
        tanggal_dibuat__date__range=(
            tanggal_mulai,
            tanggal_selesai,
        )
    )

    total_denda = (
        daftar_denda
        .aggregate(total=Sum('nominal'))
        .get('total')
        or Decimal('0.00')
    )

    jumlah_denda_belum_lunas = (
        daftar_denda
        .filter(status=Denda.Status.BELUM_LUNAS)
        .count()
    )

    total_pembayaran = (
        PembayaranDenda.objects
        .filter(
            tanggal_bayar__date__range=(
                tanggal_mulai,
                tanggal_selesai,
            )
        )
        .aggregate(total=Sum('jumlah_bayar'))
        .get('total')
        or Decimal('0.00')
    )

    paginator = Paginator(daftar_peminjaman, 20)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'petugas/laporan_perpustakaan.html',
        {
            'page_obj': page_obj,
            'tanggal_mulai': tanggal_mulai,
            'tanggal_selesai': tanggal_selesai,
            'status_aktif': status,
            'pilihan_status': Peminjaman.Status.choices,
            'total_transaksi': total_transaksi,
            'total_buku_dipinjam': total_buku_dipinjam,
            'total_pengembalian': total_pengembalian,
            'jumlah_terlambat': jumlah_terlambat,
            'total_denda': total_denda,
            'jumlah_denda_belum_lunas': (
                jumlah_denda_belum_lunas
            ),
            'total_pembayaran': total_pembayaran,
        }
    )