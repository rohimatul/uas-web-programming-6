from decimal import Decimal

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from petugas.models import (
    Denda,
    Peminjaman,
)
from .models import Anggota
from .views_katalog import anggota_required


@anggota_required
def riwayat_peminjaman(request):
    anggota = get_object_or_404(
        Anggota,
        user=request.user
    )

    hari_ini = timezone.localdate()

    Peminjaman.objects.filter(
        anggota=anggota,
        status=Peminjaman.Status.AKTIF,
        tanggal_jatuh_tempo__lt=hari_ini
    ).update(
        status=Peminjaman.Status.TERLAMBAT
    )

    daftar_peminjaman = (
        Peminjaman.objects
        .filter(anggota=anggota)
        .select_related('petugas')
        .prefetch_related(
            'detail__eksemplar__buku',
            'detail__pengembalian',
            'detail__pengembalian__denda',
        )
        .order_by('-tanggal_pinjam')
    )

    paginator = Paginator(daftar_peminjaman, 10)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'anggota/riwayat_peminjaman.html',
        {
            'anggota': anggota,
            'page_obj': page_obj,
            'hari_ini': hari_ini,
        }
    )


@anggota_required
def daftar_denda_anggota(request):
    anggota = get_object_or_404(
        Anggota,
        user=request.user
    )

    daftar_denda = (
        Denda.objects
        .filter(
            pengembalian__detail_peminjaman__peminjaman__anggota=(
                anggota
            )
        )
        .select_related(
            'pengembalian',
            'pengembalian__detail_peminjaman',
            'pengembalian__detail_peminjaman__eksemplar',
            'pengembalian__detail_peminjaman__eksemplar__buku',
        )
        .prefetch_related(
            'pembayaran',
            'pembayaran__petugas',
        )
        .order_by('-tanggal_dibuat')
    )

    total_denda = sum(
        (denda.nominal for denda in daftar_denda),
        Decimal('0.00')
    )

    total_dibayar = sum(
        (denda.total_dibayar for denda in daftar_denda),
        Decimal('0.00')
    )

    total_belum_lunas = sum(
        (
            denda.sisa_denda
            for denda in daftar_denda
            if denda.status == Denda.Status.BELUM_LUNAS
        ),
        Decimal('0.00')
    )

    paginator = Paginator(daftar_denda, 10)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'anggota/denda.html',
        {
            'anggota': anggota,
            'page_obj': page_obj,
            'total_denda': total_denda,
            'total_dibayar': total_dibayar,
            'total_belum_lunas': total_belum_lunas,
        }
    )