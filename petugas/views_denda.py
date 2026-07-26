from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms_denda import PembayaranDendaForm
from .models import (
    Denda,
    Petugas,
)
from .views_buku import petugas_required


@petugas_required
def daftar_denda(request):
    pencarian = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    jenis = request.GET.get('jenis', '').strip()

    daftar_tagihan = (
        Denda.objects
        .select_related(
            'pengembalian',
            'pengembalian__detail_peminjaman',
            'pengembalian__detail_peminjaman__peminjaman',
            'pengembalian__detail_peminjaman__peminjaman__anggota',
            'pengembalian__detail_peminjaman__eksemplar',
            'pengembalian__detail_peminjaman__eksemplar__buku',
        )
        .prefetch_related(
            'pembayaran',
            'pembayaran__petugas',
        )
        .order_by('-tanggal_dibuat')
    )

    if pencarian:
        daftar_tagihan = daftar_tagihan.filter(
            Q(
                pengembalian__detail_peminjaman__peminjaman__anggota__nim__icontains=(
                    pencarian
                )
            )
            | Q(
                pengembalian__detail_peminjaman__peminjaman__anggota__nama_lengkap__icontains=(
                    pencarian
                )
            )
            | Q(
                pengembalian__detail_peminjaman__eksemplar__kode_buku__icontains=(
                    pencarian
                )
            )
            | Q(
                pengembalian__detail_peminjaman__eksemplar__buku__judul__icontains=(
                    pencarian
                )
            )
        ).distinct()

    if status:
        daftar_tagihan = daftar_tagihan.filter(
            status=status
        )

    if jenis:
        daftar_tagihan = daftar_tagihan.filter(
            jenis=jenis
        )

    paginator = Paginator(daftar_tagihan, 15)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'petugas/daftar_denda.html',
        {
            'page_obj': page_obj,
            'pencarian': pencarian,
            'status_aktif': status,
            'jenis_aktif': jenis,
            'pilihan_status': Denda.Status.choices,
            'pilihan_jenis': Denda.Jenis.choices,
        }
    )


@petugas_required
def detail_denda(request, pk):
    denda = get_object_or_404(
        Denda.objects
        .select_related(
            'pengembalian',
            'pengembalian__detail_peminjaman',
            'pengembalian__detail_peminjaman__peminjaman',
            'pengembalian__detail_peminjaman__peminjaman__anggota',
            'pengembalian__detail_peminjaman__eksemplar',
            'pengembalian__detail_peminjaman__eksemplar__buku',
        )
        .prefetch_related(
            'pembayaran',
            'pembayaran__petugas',
        ),
        pk=pk
    )

    return render(
        request,
        'petugas/detail_denda.html',
        {'denda': denda}
    )


@petugas_required
def bayar_denda(request, pk):
    denda = get_object_or_404(
        Denda.objects
        .select_related(
            'pengembalian',
            'pengembalian__detail_peminjaman',
            'pengembalian__detail_peminjaman__peminjaman',
            'pengembalian__detail_peminjaman__peminjaman__anggota',
            'pengembalian__detail_peminjaman__eksemplar',
            'pengembalian__detail_peminjaman__eksemplar__buku',
        ),
        pk=pk
    )

    if denda.status == Denda.Status.LUNAS:
        messages.info(
            request,
            'Denda tersebut sudah lunas.'
        )

        return redirect(
            'petugas:detail_denda',
            pk=denda.pk
        )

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

    form = PembayaranDendaForm(
        request.POST or None,
        denda=denda
    )

    if request.method == 'POST' and form.is_valid():
        form.save(petugas)

        messages.success(
            request,
            'Pembayaran denda berhasil dicatat.'
        )

        return redirect(
            'petugas:detail_denda',
            pk=denda.pk
        )

    return render(
        request,
        'petugas/form_pembayaran_denda.html',
        {
            'form': form,
            'denda': denda,
        }
    )