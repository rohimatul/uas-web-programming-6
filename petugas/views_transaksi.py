from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms_transaksi import PeminjamanForm
from .models import (
    Peminjaman,
    Petugas,
)
from .views_buku import petugas_required


@petugas_required
def daftar_peminjaman(request):
    hari_ini = timezone.localdate()

    # Otomatis ubah status jika melewati jatuh tempo
    Peminjaman.objects.filter(
        status=Peminjaman.Status.AKTIF,
        tanggal_jatuh_tempo__lt=hari_ini
    ).update(status=Peminjaman.Status.TERLAMBAT)

    pencarian = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    daftar_transaksi = (
        Peminjaman.objects
        .select_related('anggota', 'petugas')
        .prefetch_related(
            'detail__eksemplar__buku'
        )
        .order_by('-tanggal_pinjam')
    )

    if pencarian:
        daftar_transaksi = daftar_transaksi.filter(
            Q(anggota__nim__icontains=pencarian)
            | Q(anggota__nama_lengkap__icontains=pencarian)
            | Q(
                detail__eksemplar__kode_buku__icontains=pencarian
            )
            | Q(
                detail__eksemplar__buku__judul__icontains=pencarian
            )
        ).distinct()

    if status:
        daftar_transaksi = daftar_transaksi.filter(
            status=status
        )

    paginator = Paginator(daftar_transaksi, 15)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'petugas/daftar_peminjaman.html',
        {
            'page_obj': page_obj,
            'pencarian': pencarian,
            'status_aktif': status,
            'pilihan_status': Peminjaman.Status.choices,
        }
    )


@petugas_required
def tambah_peminjaman(request):
    try:
        petugas = Petugas.objects.get(
            user=request.user,
            aktif=True
        )
    except Petugas.DoesNotExist:
        messages.error(
            request,
            'Akun ini belum mempunyai profil Petugas aktif.'
        )

        return redirect('petugas:dashboard')

    form = PeminjamanForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        peminjaman = form.save(petugas)

        messages.success(
            request,
            'Transaksi peminjaman berhasil disimpan.'
        )

        return redirect(
            'petugas:detail_peminjaman',
            pk=peminjaman.pk
        )

    return render(
        request,
        'petugas/form_peminjaman.html',
        {'form': form}
    )


@petugas_required
def detail_peminjaman(request, pk):
    peminjaman = get_object_or_404(
        Peminjaman.objects
        .select_related(
            'anggota',
            'anggota__user',
            'petugas'
        )
        .prefetch_related(
            'detail__eksemplar__buku',
            'detail__pengembalian__denda',
        ),
        pk=pk
    )

    hari_ini = timezone.localdate()

    if (
        peminjaman.status == Peminjaman.Status.AKTIF
        and peminjaman.tanggal_jatuh_tempo < hari_ini
    ):
        peminjaman.status = Peminjaman.Status.TERLAMBAT
        peminjaman.save(update_fields=['status'])

    return render(
        request,
        'petugas/detail_peminjaman.html',
        {
            'peminjaman': peminjaman,
            'hari_ini': hari_ini,
        }
    )