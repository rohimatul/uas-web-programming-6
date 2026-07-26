from decimal import Decimal

from django.core.paginator import Paginator
from django.db.models import Count, Q, Sum
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date

from petugas.models import (
    Buku,
    Denda,
    DetailPeminjaman,
    EksemplarBuku,
    Kategori,
    PembayaranDenda,
    Peminjaman,
    Pengembalian,
    Petugas,
)
from .views import kepala_required


@kepala_required
def laporan_buku(request):
    pencarian = request.GET.get('q', '').strip()
    kategori_id = request.GET.get('kategori', '').strip()

    daftar_buku = (
        Buku.objects
        .select_related('kategori', 'penerbit')
        .prefetch_related('penulis')
        .annotate(
            jumlah_eksemplar=Count(
                'eksemplar',
                distinct=True
            ),
            jumlah_tersedia=Count(
                'eksemplar',
                filter=Q(
                    eksemplar__status=EksemplarBuku.Status.TERSEDIA
                ),
                distinct=True
            ),
            jumlah_dipinjam=Count(
                'eksemplar',
                filter=Q(
                    eksemplar__status=EksemplarBuku.Status.DIPINJAM
                ),
                distinct=True
            ),
            jumlah_perbaikan=Count(
                'eksemplar',
                filter=Q(
                    eksemplar__status=EksemplarBuku.Status.PERBAIKAN
                ),
                distinct=True
            ),
            jumlah_hilang=Count(
                'eksemplar',
                filter=Q(
                    eksemplar__status=EksemplarBuku.Status.HILANG
                ),
                distinct=True
            ),
        )
        .order_by('judul')
    )

    if pencarian:
        daftar_buku = daftar_buku.filter(
            Q(judul__icontains=pencarian)
            | Q(isbn__icontains=pencarian)
            | Q(penulis__nama__icontains=pencarian)
            | Q(penerbit__nama__icontains=pencarian)
        ).distinct()

    if kategori_id:
        daftar_buku = daftar_buku.filter(
            kategori_id=kategori_id
        )

    ringkasan = {
        'total_judul': Buku.objects.count(),
        'total_eksemplar': EksemplarBuku.objects.count(),
        'tersedia': EksemplarBuku.objects.filter(
            status=EksemplarBuku.Status.TERSEDIA
        ).count(),
        'dipinjam': EksemplarBuku.objects.filter(
            status=EksemplarBuku.Status.DIPINJAM
        ).count(),
        'perbaikan': EksemplarBuku.objects.filter(
            status=EksemplarBuku.Status.PERBAIKAN
        ).count(),
        'hilang': EksemplarBuku.objects.filter(
            status=EksemplarBuku.Status.HILANG
        ).count(),
    }

    paginator = Paginator(daftar_buku, 20)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'kepalaperpustakaan/laporan_buku.html',
        {
            'page_obj': page_obj,
            'ringkasan': ringkasan,
            'daftar_kategori': Kategori.objects.all(),
            'pencarian': pencarian,
            'kategori_aktif': kategori_id,
        }
    )


@kepala_required
def laporan_transaksi(request):
    hari_ini = timezone.localdate()
    awal_default = hari_ini.replace(day=1)

    tanggal_mulai = (
        parse_date(request.GET.get('mulai', ''))
        or awal_default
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
        .select_related('anggota', 'petugas')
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

    total_buku_dipinjam = DetailPeminjaman.objects.filter(
        peminjaman__in=daftar_peminjaman
    ).count()

    total_pengembalian = Pengembalian.objects.filter(
        tanggal_kembali__date__range=(
            tanggal_mulai,
            tanggal_selesai,
        )
    ).count()

    jumlah_terlambat = daftar_peminjaman.filter(
        status=Peminjaman.Status.TERLAMBAT
    ).count()

    daftar_denda = Denda.objects.filter(
        tanggal_dibuat__date__range=(
            tanggal_mulai,
            tanggal_selesai,
        )
    )

    total_denda = (
        daftar_denda.aggregate(total=Sum('nominal'))['total']
        or Decimal('0.00')
    )

    total_pembayaran = (
        PembayaranDenda.objects
        .filter(
            tanggal_bayar__date__range=(
                tanggal_mulai,
                tanggal_selesai,
            )
        )
        .aggregate(total=Sum('jumlah_bayar'))['total']
        or Decimal('0.00')
    )

    paginator = Paginator(daftar_peminjaman, 20)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'kepalaperpustakaan/laporan_transaksi.html',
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
            'total_pembayaran': total_pembayaran,
        }
    )


@kepala_required
def laporan_kinerja_petugas(request):
    hari_ini = timezone.localdate()
    awal_default = hari_ini.replace(day=1)

    tanggal_mulai = (
        parse_date(request.GET.get('mulai', ''))
        or awal_default
    )
    tanggal_selesai = (
        parse_date(request.GET.get('selesai', ''))
        or hari_ini
    )

    if tanggal_mulai > tanggal_selesai:
        tanggal_mulai, tanggal_selesai = (
            tanggal_selesai,
            tanggal_mulai,
        )

    daftar_petugas = Petugas.objects.filter(
        aktif=True
    ).select_related('user')

    laporan_petugas = []

    for petugas in daftar_petugas:
        jumlah_peminjaman = Peminjaman.objects.filter(
            petugas=petugas,
            tanggal_pinjam__date__range=(
                tanggal_mulai,
                tanggal_selesai,
            )
        ).count()

        jumlah_pengembalian = Pengembalian.objects.filter(
            petugas=petugas,
            tanggal_kembali__date__range=(
                tanggal_mulai,
                tanggal_selesai,
            )
        ).count()

        jumlah_pembayaran = PembayaranDenda.objects.filter(
            petugas=petugas,
            tanggal_bayar__date__range=(
                tanggal_mulai,
                tanggal_selesai,
            )
        ).count()

        nominal_pembayaran = (
            PembayaranDenda.objects
            .filter(
                petugas=petugas,
                tanggal_bayar__date__range=(
                    tanggal_mulai,
                    tanggal_selesai,
                )
            )
            .aggregate(total=Sum('jumlah_bayar'))['total']
            or Decimal('0.00')
        )

        total_aktivitas = (
            jumlah_peminjaman
            + jumlah_pengembalian
            + jumlah_pembayaran
        )

        laporan_petugas.append({
            'petugas': petugas,
            'jumlah_peminjaman': jumlah_peminjaman,
            'jumlah_pengembalian': jumlah_pengembalian,
            'jumlah_pembayaran': jumlah_pembayaran,
            'nominal_pembayaran': nominal_pembayaran,
            'total_aktivitas': total_aktivitas,
        })

    laporan_petugas.sort(
        key=lambda item: item['total_aktivitas'],
        reverse=True
    )

    return render(
        request,
        'kepalaperpustakaan/laporan_kinerja.html',
        {
            'laporan_petugas': laporan_petugas,
            'tanggal_mulai': tanggal_mulai,
            'tanggal_selesai': tanggal_selesai,
        }
    )