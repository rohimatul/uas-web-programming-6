from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from datetime import timedelta

from anggota.models import Anggota
from kepalaperpustakaan.models import KebijakanPerpustakaan
from petugas.models import (
    Buku,
    Denda,
    DetailPeminjaman,
    EksemplarBuku,
    Kategori,
    Peminjaman,
)


def anggota_required(view_function):
    @login_required
    @wraps(view_function)
    def wrapper(request, *args, **kwargs):
        if not request.user.groups.filter(name='Anggota').exists():
            raise PermissionDenied

        return view_function(request, *args, **kwargs)

    return wrapper


@anggota_required
def katalog_buku(request):
    pencarian = request.GET.get('q', '').strip()
    kategori_id = request.GET.get('kategori', '').strip()

    daftar_buku = (
        Buku.objects
        .select_related('kategori', 'penerbit')
        .prefetch_related('penulis', 'eksemplar__rak')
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
            )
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

    paginator = Paginator(daftar_buku, 9)
    halaman = request.GET.get('page')
    page_obj = paginator.get_page(halaman)

    return render(
        request,
        'anggota/katalog.html',
        {
            'page_obj': page_obj,
            'daftar_kategori': Kategori.objects.all(),
            'pencarian': pencarian,
            'kategori_aktif': kategori_id,
        }
    )


@anggota_required
def detail_katalog_buku(request, pk):
    buku = get_object_or_404(
        Buku.objects
        .select_related('kategori', 'penerbit')
        .prefetch_related('penulis', 'eksemplar__rak'),
        pk=pk
    )

    eksemplar_tersedia = buku.eksemplar.filter(
        status=EksemplarBuku.Status.TERSEDIA
    ).select_related('rak')

    return render(
        request,
        'anggota/detail_buku.html',
        {
            'buku': buku,
            'eksemplar_tersedia': eksemplar_tersedia,
        }
    )


@anggota_required
def pinjam_buku(request, buku_id):
    buku = get_object_or_404(Buku, pk=buku_id)

    anggota = get_object_or_404(
        Anggota,
        user=request.user
    )

    if anggota.status != Anggota.Status.AKTIF or not anggota.user.is_active:
        messages.error(request, 'Akun anggota belum aktif.')
        return redirect('anggota:detail_buku', pk=buku_id)

    if buku.stok_tersedia < 1:
        messages.error(
            request,
            'Maaf, tidak ada eksemplar buku yang tersedia.'
        )
        return redirect('anggota:detail_buku', pk=buku_id)

    hari_ini = timezone.localdate()

    kebijakan = (
        KebijakanPerpustakaan.objects
        .filter(
            aktif=True,
            tanggal_berlaku__lte=hari_ini
        )
        .filter(
            Q(tanggal_selesai__isnull=True)
            | Q(tanggal_selesai__gte=hari_ini)
        )
        .order_by('-tanggal_berlaku')
        .first()
    )

    lama_peminjaman = (
        kebijakan.lama_peminjaman_hari
        if kebijakan
        else 7
    )

    maksimal_buku = (
        kebijakan.maksimal_buku
        if kebijakan
        else 3
    )

    jumlah_pinjam_aktif = DetailPeminjaman.objects.filter(
        peminjaman__anggota=anggota,
        status=DetailPeminjaman.Status.DIPINJAM
    ).count()

    if jumlah_pinjam_aktif >= maksimal_buku:
        messages.error(
            request,
            f'Maksimal peminjaman adalah {maksimal_buku} buku. '
            f'Kamu sudah meminjam {jumlah_pinjam_aktif} buku.'
        )
        return redirect('anggota:detail_buku', pk=buku_id)

    memiliki_denda = Denda.objects.filter(
        pengembalian__detail_peminjaman__peminjaman__anggota=anggota,
        status=Denda.Status.BELUM_LUNAS
    ).exists()

    if memiliki_denda:
        messages.error(
            request,
            'Kamu masih mempunyai denda yang belum lunas.'
        )
        return redirect('anggota:detail_buku', pk=buku_id)

    if request.method == 'POST':
        from django.db import transaction

        eksemplar_id = request.POST.get('eksemplar')
        eksemplar = get_object_or_404(
            EksemplarBuku,
            pk=eksemplar_id,
            buku=buku,
            status=EksemplarBuku.Status.TERSEDIA
        )

        with transaction.atomic():
            peminjaman = Peminjaman.objects.create(
                anggota=anggota,
                petugas=None,
                tanggal_jatuh_tempo=(
                    hari_ini + timedelta(days=lama_peminjaman)
                ),
                status=Peminjaman.Status.AKTIF
            )

            DetailPeminjaman.objects.create(
                peminjaman=peminjaman,
                eksemplar=eksemplar,
                status=DetailPeminjaman.Status.DIPINJAM
            )

            eksemplar.status = EksemplarBuku.Status.DIPINJAM
            eksemplar.save(update_fields=['status'])

        messages.success(
            request,
            f'Peminjaman buku "{buku.judul}" berhasil. '
            f'Jatuh tempo: {peminjaman.tanggal_jatuh_tempo:%d-%m-%Y}. '
            f'Silakan ambil buku di perpustakaan dan '
            f'tunjukkan kode peminjaman ke Petugas.'
        )

        return redirect('anggota:riwayat_peminjaman')

    eksemplar_tersedia = buku.eksemplar.filter(
        status=EksemplarBuku.Status.TERSEDIA
    ).select_related('rak')

    return render(
        request,
        'anggota/pinjam_buku.html',
        {
            'buku': buku,
            'eksemplar_tersedia': eksemplar_tersedia,
            'tanggal_jatuh_tempo': (
                hari_ini + timedelta(days=lama_peminjaman)
            ),
        }
    )