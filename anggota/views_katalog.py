from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from petugas.models import (
    Buku,
    EksemplarBuku,
    Kategori,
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