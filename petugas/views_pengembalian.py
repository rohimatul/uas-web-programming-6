from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms_pengembalian import PengembalianForm
from .models import (
    Pengembalian,
    Petugas,
)
from .views_buku import petugas_required


@petugas_required
def daftar_pengembalian(request):
    pencarian = request.GET.get('q', '').strip()

    daftar_transaksi = (
        Pengembalian.objects
        .select_related(
            'detail_peminjaman',
            'detail_peminjaman__peminjaman',
            'detail_peminjaman__peminjaman__anggota',
            'detail_peminjaman__eksemplar',
            'detail_peminjaman__eksemplar__buku',
            'petugas',
        )
        .prefetch_related(
            'denda',
            'denda__pembayaran',
        )
        .order_by('-tanggal_kembali')
    )

    if pencarian:
        daftar_transaksi = daftar_transaksi.filter(
            Q(
                detail_peminjaman__peminjaman__anggota__nim__icontains=(
                    pencarian
                )
            )
            | Q(
                detail_peminjaman__peminjaman__anggota__nama_lengkap__icontains=(
                    pencarian
                )
            )
            | Q(
                detail_peminjaman__eksemplar__kode_buku__icontains=(
                    pencarian
                )
            )
            | Q(
                detail_peminjaman__eksemplar__buku__judul__icontains=(
                    pencarian
                )
            )
        ).distinct()

    paginator = Paginator(daftar_transaksi, 15)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'petugas/daftar_pengembalian.html',
        {
            'page_obj': page_obj,
            'pencarian': pencarian,
        }
    )


@petugas_required
def tambah_pengembalian(request):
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

    form = PengembalianForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        pengembalian = form.save(petugas)

        messages.success(
            request,
            'Pengembalian buku berhasil diproses.'
        )

        return redirect(
            'petugas:detail_pengembalian',
            pk=pengembalian.pk
        )

    return render(
        request,
        'petugas/form_pengembalian.html',
        {'form': form}
    )


@petugas_required
def detail_pengembalian(request, pk):
    pengembalian = get_object_or_404(
        Pengembalian.objects
        .select_related(
            'detail_peminjaman',
            'detail_peminjaman__peminjaman',
            'detail_peminjaman__peminjaman__anggota',
            'detail_peminjaman__eksemplar',
            'detail_peminjaman__eksemplar__buku',
            'detail_peminjaman__eksemplar__rak',
            'petugas',
        )
        .prefetch_related(
            'denda',
            'denda__pembayaran',
        ),
        pk=pk
    )

    total_denda = sum(
        denda.nominal
        for denda in pengembalian.denda.all()
    )

    total_dibayar = sum(
        denda.total_dibayar
        for denda in pengembalian.denda.all()
    )

    sisa_denda = total_denda - total_dibayar

    return render(
        request,
        'petugas/detail_pengembalian.html',
        {
            'pengembalian': pengembalian,
            'total_denda': total_denda,
            'total_dibayar': total_dibayar,
            'sisa_denda': sisa_denda,
        }
    )