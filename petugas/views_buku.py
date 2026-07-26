from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms_buku import (
    BukuForm,
    EksemplarBukuForm,
    KategoriForm,
    PenerbitForm,
    PenulisForm,
    RakForm,
)
from .models import (
    Buku,
    EksemplarBuku,
    Kategori,
    Penerbit,
    Penulis,
    Rak,
)


def petugas_required(view_function):
    @login_required
    @wraps(view_function)
    def wrapper(request, *args, **kwargs):
        if not request.user.groups.filter(name='Petugas').exists():
            raise PermissionDenied

        return view_function(request, *args, **kwargs)

    return wrapper


MASTER_CONFIG = {
    'kategori': {
        'model': Kategori,
        'form': KategoriForm,
        'judul': 'Kategori',
    },
    'penulis': {
        'model': Penulis,
        'form': PenulisForm,
        'judul': 'Penulis',
    },
    'penerbit': {
        'model': Penerbit,
        'form': PenerbitForm,
        'judul': 'Penerbit',
    },
    'rak': {
        'model': Rak,
        'form': RakForm,
        'judul': 'Rak',
    },
}


def get_master_config(jenis):
    config = MASTER_CONFIG.get(jenis)

    if config is None:
        raise Http404('Jenis data master tidak ditemukan.')

    return config


@transaction.atomic
def _buat_eksemplar(buku, jumlah):
    prefix = f'BK{buku.pk}-'

    existing_codes = list(
        EksemplarBuku.objects
        .filter(buku=buku)
        .order_by('-kode_buku')
        .values_list('kode_buku', flat=True)[:1]
    )

    if existing_codes:
        parts = existing_codes[0].rsplit('-', 1)
        if len(parts) == 2 and parts[1].isdigit():
            nomor_terakhir = int(parts[1])
        else:
            nomor_terakhir = 0
    else:
        nomor_terakhir = 0

    eksemplar_list = []
    for i in range(jumlah):
        nomor_terakhir += 1
        eksemplar_list.append(
            EksemplarBuku(
                buku=buku,
                kode_buku=f'{prefix}{nomor_terakhir:03d}',
                rak=buku.eksemplar.first().rak
                if buku.eksemplar.exists()
                else Rak.objects.first(),
                kondisi=EksemplarBuku.Kondisi.BAIK,
                status=EksemplarBuku.Status.TERSEDIA,
                tanggal_pengadaan=timezone.localdate(),
            )
        )

    EksemplarBuku.objects.bulk_create(eksemplar_list)


@petugas_required
def master_data(request):
    sections = []

    for jenis, config in MASTER_CONFIG.items():
        sections.append({
            'jenis': jenis,
            'judul': config['judul'],
            'data': config['model'].objects.all(),
        })

    return render(
        request,
        'petugas/master_data.html',
        {'sections': sections}
    )


@petugas_required
def tambah_master(request, jenis):
    config = get_master_config(jenis)
    form = config['form'](request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(
            request,
            f'{config["judul"]} berhasil ditambahkan.'
        )

        return redirect('petugas:master_data')

    return render(
        request,
        'petugas/form_master.html',
        {
            'form': form,
            'judul': f'Tambah {config["judul"]}',
        }
    )


@petugas_required
def ubah_master(request, jenis, pk):
    config = get_master_config(jenis)
    instance = get_object_or_404(config['model'], pk=pk)

    form = config['form'](
        request.POST or None,
        instance=instance
    )

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(
            request,
            f'{config["judul"]} berhasil diperbarui.'
        )

        return redirect('petugas:master_data')

    return render(
        request,
        'petugas/form_master.html',
        {
            'form': form,
            'judul': f'Ubah {config["judul"]}',
        }
    )


@petugas_required
@require_POST
def hapus_master(request, jenis, pk):
    config = get_master_config(jenis)
    instance = get_object_or_404(config['model'], pk=pk)

    try:
        instance.delete()

        messages.success(
            request,
            f'{config["judul"]} berhasil dihapus.'
        )
    except ProtectedError:
        messages.error(
            request,
            f'{config["judul"]} tidak dapat dihapus karena masih digunakan.'
        )

    return redirect('petugas:master_data')


@petugas_required
def daftar_buku(request):
    pencarian = request.GET.get('q', '').strip()
    kategori_id = request.GET.get('kategori', '').strip()

    buku = (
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
            )
        )
    )

    if pencarian:
        buku = buku.filter(
            Q(judul__icontains=pencarian)
            | Q(isbn__icontains=pencarian)
            | Q(penulis__nama__icontains=pencarian)
        ).distinct()

    if kategori_id:
        buku = buku.filter(kategori_id=kategori_id)

    return render(
        request,
        'petugas/daftar_buku.html',
        {
            'daftar_buku': buku,
            'daftar_kategori': Kategori.objects.all(),
            'pencarian': pencarian,
            'kategori_aktif': kategori_id,
        }
    )


@petugas_required
def detail_buku(request, pk):
    buku = get_object_or_404(
        Buku.objects
        .select_related('kategori', 'penerbit')
        .prefetch_related(
            'penulis',
            'eksemplar__rak'
        ),
        pk=pk
    )

    return render(
        request,
        'petugas/detail_buku.html',
        {'buku': buku}
    )


@petugas_required
def tambah_buku(request):
    form = BukuForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        buku = form.save()

        jumlah_stok = form.cleaned_data.get('jumlah_stok') or 0

        if jumlah_stok > 0:
            _buat_eksemplar(buku, jumlah_stok)

        messages.success(
            request,
            'Data buku berhasil ditambahkan.'
        )

        return redirect(
            'petugas:detail_buku',
            pk=buku.pk
        )

    return render(
        request,
        'petugas/form_buku.html',
        {
            'form': form,
            'judul': 'Tambah Buku',
        }
    )


@petugas_required
def ubah_buku(request, pk):
    buku = get_object_or_404(Buku, pk=pk)
    form = BukuForm(
        request.POST or None,
        instance=buku,
        is_edit=True,
    )

    if request.method == 'POST' and form.is_valid():
        buku = form.save()

        jumlah_tambahan = (
            form.cleaned_data.get('jumlah_stok') or 0
        )

        if jumlah_tambahan > 0:
            _buat_eksemplar(buku, jumlah_tambahan)

        messages.success(
            request,
            'Data buku berhasil diperbarui.'
        )

        return redirect(
            'petugas:detail_buku',
            pk=buku.pk
        )

    return render(
        request,
        'petugas/form_buku.html',
        {
            'form': form,
            'judul': 'Ubah Buku',
            'buku': buku,
        }
    )


@petugas_required
@require_POST
def hapus_buku(request, pk):
    buku = get_object_or_404(Buku, pk=pk)

    try:
        buku.delete()
        messages.success(request, 'Buku berhasil dihapus.')

        return redirect('petugas:daftar_buku')

    except ProtectedError:
        messages.error(
            request,
            'Buku tidak dapat dihapus karena mempunyai riwayat transaksi.'
        )

        return redirect(
            'petugas:detail_buku',
            pk=buku.pk
        )


@petugas_required
def tambah_eksemplar(request, buku_id):
    buku = get_object_or_404(Buku, pk=buku_id)

    form = EksemplarBukuForm(
        request.POST or None,
        initial={'buku': buku}
    )

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(
            request,
            'Eksemplar buku berhasil ditambahkan.'
        )

        return redirect(
            'petugas:detail_buku',
            pk=buku.pk
        )

    return render(
        request,
        'petugas/form_eksemplar.html',
        {
            'form': form,
            'judul': 'Tambah Eksemplar Buku',
            'buku': buku,
        }
    )


@petugas_required
def ubah_eksemplar(request, pk):
    eksemplar = get_object_or_404(
        EksemplarBuku,
        pk=pk
    )
    form = EksemplarBukuForm(
        request.POST or None,
        instance=eksemplar
    )

    if request.method == 'POST' and form.is_valid():
        eksemplar = form.save()

        messages.success(
            request,
            'Eksemplar buku berhasil diperbarui.'
        )

        return redirect(
            'petugas:detail_buku',
            pk=eksemplar.buku_id
        )

    return render(
        request,
        'petugas/form_eksemplar.html',
        {
            'form': form,
            'judul': 'Ubah Eksemplar Buku',
            'buku': eksemplar.buku,
        }
    )


@petugas_required
@require_POST
def hapus_eksemplar(request, pk):
    eksemplar = get_object_or_404(
        EksemplarBuku,
        pk=pk
    )
    buku_id = eksemplar.buku_id

    if eksemplar.status == EksemplarBuku.Status.DIPINJAM:
        messages.error(
            request,
            'Eksemplar yang sedang dipinjam tidak dapat dihapus.'
        )

        return redirect(
            'petugas:detail_buku',
            pk=buku_id
        )

    try:
        eksemplar.delete()

        messages.success(
            request,
            'Eksemplar buku berhasil dihapus.'
        )
    except ProtectedError:
        messages.error(
            request,
            'Eksemplar tidak dapat dihapus karena mempunyai riwayat transaksi.'
        )

    return redirect(
        'petugas:detail_buku',
        pk=buku_id
    )