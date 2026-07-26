from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.models import Group
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from anggota.models import Anggota

from .models import Denda, Peminjaman
from .views_buku import petugas_required


@petugas_required
def daftar_anggota(request):
    pencarian = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    daftar = (
        Anggota.objects
        .select_related('user')
        .order_by('-tanggal_daftar')
    )

    if pencarian:
        daftar = daftar.filter(
            Q(nim__icontains=pencarian)
            | Q(nama_lengkap__icontains=pencarian)
            | Q(program_studi__icontains=pencarian)
        )

    if status:
        daftar = daftar.filter(status=status)

    paginator = Paginator(daftar, 15)
    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'petugas/daftar_anggota.html',
        {
            'page_obj': page_obj,
            'pencarian': pencarian,
            'status_aktif': status,
            'pilihan_status': Anggota.Status.choices,
        }
    )


@petugas_required
def detail_anggota(request, pk):
    anggota = get_object_or_404(
        Anggota.objects.select_related('user'),
        pk=pk,
    )

    daftar_peminjaman = (
        Peminjaman.objects
        .filter(anggota=anggota)
        .select_related('petugas')
        .prefetch_related(
            'detail__eksemplar__buku'
        )
        .order_by('-tanggal_pinjam')
    )

    daftar_denda = (
        Denda.objects
        .filter(
            pengembalian__detail_peminjaman__peminjaman__anggota=anggota
        )
        .select_related(
            'pengembalian',
            'pengembalian__detail_peminjaman',
            'pengembalian__detail_peminjaman__peminjaman',
            'pengembalian__detail_peminjaman__eksemplar__buku',
        )
        .order_by('-tanggal_dibuat')
    )

    jumlah_pinjaman_aktif = (
        daftar_peminjaman
        .exclude(status=Peminjaman.Status.SELESAI)
        .count()
    )

    total_tunggakan = sum(
        (
            denda.sisa_denda
            for denda in daftar_denda
            if denda.status == Denda.Status.BELUM_LUNAS
        ),
        Decimal('0.00'),
    )

    return render(
        request,
        'petugas/detail_anggota.html',
        {
            'anggota': anggota,
            'daftar_peminjaman': daftar_peminjaman,
            'daftar_denda': daftar_denda,
            'jumlah_pinjaman_aktif': jumlah_pinjaman_aktif,
            'total_tunggakan': total_tunggakan,
        }
    )


@petugas_required
def ubah_status_anggota(request, pk):
    anggota = get_object_or_404(
        Anggota.objects.select_related('user'),
        pk=pk,
    )

    if request.method != 'POST':
        return redirect(
            'petugas:detail_anggota',
            pk=anggota.pk,
        )

    status_baru = request.POST.get('status', '')
    status_valid = dict(Anggota.Status.choices)

    if status_baru not in status_valid:
        messages.error(
            request,
            'Status anggota tidak valid.'
        )
        return redirect(
            'petugas:detail_anggota',
            pk=anggota.pk,
        )

    anggota.status = status_baru
    anggota.save(update_fields=['status'])

    is_active = status_baru == Anggota.Status.AKTIF
    anggota.user.is_active = is_active
    anggota.user.save(update_fields=['is_active'])

    group_anggota, _ = Group.objects.get_or_create(
        name='Anggota'
    )

    if is_active:
        anggota.user.groups.add(group_anggota)
    else:
        anggota.user.groups.remove(group_anggota)

    messages.success(
        request,
        f'Status anggota {anggota.nim} berhasil diubah.'
    )

    return redirect(
        'petugas:detail_anggota',
        pk=anggota.pk,
    )