from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms_manajemen import (
    EvaluasiPetugasForm,
    KebijakanPerpustakaanForm,
    RiwayatJabatanForm,
)
from .models import (
    EvaluasiPetugas,
    KepalaPerpustakaan,
    KebijakanPerpustakaan,
    RiwayatJabatan,
)
from .views import kepala_required


def get_profil_kepala(request):
    try:
        return KepalaPerpustakaan.objects.get(
            user=request.user,
            aktif=True
        )
    except KepalaPerpustakaan.DoesNotExist:
        messages.error(
            request,
            'Akun ini belum mempunyai profil '
            'Kepala Perpustakaan aktif.'
        )

        return None


# =========================================================
# Kebijakan Perpustakaan
# =========================================================

@kepala_required
def daftar_kebijakan(request):
    daftar_data = (
        KebijakanPerpustakaan.objects
        .select_related('ditetapkan_oleh')
        .order_by('-tanggal_berlaku')
    )

    return render(
        request,
        'kepalaperpustakaan/daftar_kebijakan.html',
        {'daftar_kebijakan': daftar_data}
    )


@kepala_required
@transaction.atomic
def tambah_kebijakan(request):
    kepala = get_profil_kepala(request)

    if kepala is None:
        return redirect('kepalaperpustakaan:dashboard')

    form = KebijakanPerpustakaanForm(
        request.POST or None
    )

    if request.method == 'POST' and form.is_valid():
        kebijakan = form.save(commit=False)
        kebijakan.ditetapkan_oleh = kepala

        if kebijakan.aktif:
            KebijakanPerpustakaan.objects.filter(
                aktif=True
            ).update(aktif=False)

        kebijakan.save()

        messages.success(
            request,
            'Kebijakan perpustakaan berhasil ditambahkan.'
        )

        return redirect(
            'kepalaperpustakaan:daftar_kebijakan'
        )

    return render(
        request,
        'kepalaperpustakaan/form_manajemen.html',
        {
            'form': form,
            'judul': 'Tambah Kebijakan Perpustakaan',
            'kembali_url': (
                'kepalaperpustakaan:daftar_kebijakan'
            ),
        }
    )


@kepala_required
@transaction.atomic
def ubah_kebijakan(request, pk):
    kepala = get_profil_kepala(request)

    if kepala is None:
        return redirect('kepalaperpustakaan:dashboard')

    kebijakan = get_object_or_404(
        KebijakanPerpustakaan,
        pk=pk
    )

    form = KebijakanPerpustakaanForm(
        request.POST or None,
        instance=kebijakan
    )

    if request.method == 'POST' and form.is_valid():
        kebijakan = form.save(commit=False)
        kebijakan.ditetapkan_oleh = kepala

        if kebijakan.aktif:
            KebijakanPerpustakaan.objects.filter(
                aktif=True
            ).exclude(pk=kebijakan.pk).update(
                aktif=False
            )

        kebijakan.save()

        messages.success(
            request,
            'Kebijakan perpustakaan berhasil diperbarui.'
        )

        return redirect(
            'kepalaperpustakaan:daftar_kebijakan'
        )

    return render(
        request,
        'kepalaperpustakaan/form_manajemen.html',
        {
            'form': form,
            'judul': 'Ubah Kebijakan Perpustakaan',
            'kembali_url': (
                'kepalaperpustakaan:daftar_kebijakan'
            ),
        }
    )


@kepala_required
@require_POST
def hapus_kebijakan(request, pk):
    kebijakan = get_object_or_404(
        KebijakanPerpustakaan,
        pk=pk
    )

    kebijakan.delete()

    messages.success(
        request,
        'Kebijakan perpustakaan berhasil dihapus.'
    )

    return redirect(
        'kepalaperpustakaan:daftar_kebijakan'
    )


# =========================================================
# Riwayat Jabatan
# =========================================================

@kepala_required
def daftar_riwayat_jabatan(request):
    daftar_data = (
        RiwayatJabatan.objects
        .select_related('user')
        .order_by('-tanggal_mulai')
    )

    return render(
        request,
        'kepalaperpustakaan/riwayat_jabatan.html',
        {'daftar_riwayat': daftar_data}
    )


@kepala_required
def tambah_riwayat_jabatan(request):
    form = RiwayatJabatanForm(
        request.POST or None
    )

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(
            request,
            'Riwayat jabatan berhasil ditambahkan.'
        )

        return redirect(
            'kepalaperpustakaan:riwayat_jabatan'
        )

    return render(
        request,
        'kepalaperpustakaan/form_manajemen.html',
        {
            'form': form,
            'judul': 'Tambah Riwayat Jabatan',
            'kembali_url': (
                'kepalaperpustakaan:riwayat_jabatan'
            ),
        }
    )


@kepala_required
def ubah_riwayat_jabatan(request, pk):
    riwayat = get_object_or_404(
        RiwayatJabatan,
        pk=pk
    )

    form = RiwayatJabatanForm(
        request.POST or None,
        instance=riwayat
    )

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(
            request,
            'Riwayat jabatan berhasil diperbarui.'
        )

        return redirect(
            'kepalaperpustakaan:riwayat_jabatan'
        )

    return render(
        request,
        'kepalaperpustakaan/form_manajemen.html',
        {
            'form': form,
            'judul': 'Ubah Riwayat Jabatan',
            'kembali_url': (
                'kepalaperpustakaan:riwayat_jabatan'
            ),
        }
    )


@kepala_required
@require_POST
def hapus_riwayat_jabatan(request, pk):
    riwayat = get_object_or_404(
        RiwayatJabatan,
        pk=pk
    )

    riwayat.delete()

    messages.success(
        request,
        'Riwayat jabatan berhasil dihapus.'
    )

    return redirect(
        'kepalaperpustakaan:riwayat_jabatan'
    )


# =========================================================
# Evaluasi Petugas
# =========================================================

@kepala_required
def daftar_evaluasi_petugas(request):
    daftar_data = (
        EvaluasiPetugas.objects
        .select_related(
            'petugas',
            'dinilai_oleh'
        )
        .order_by('-periode_selesai')
    )

    return render(
        request,
        'kepalaperpustakaan/evaluasi_petugas.html',
        {'daftar_evaluasi': daftar_data}
    )


@kepala_required
def tambah_evaluasi_petugas(request):
    kepala = get_profil_kepala(request)

    if kepala is None:
        return redirect('kepalaperpustakaan:dashboard')

    form = EvaluasiPetugasForm(
        request.POST or None
    )

    if request.method == 'POST' and form.is_valid():
        evaluasi = form.save(commit=False)
        evaluasi.dinilai_oleh = kepala
        evaluasi.save()

        messages.success(
            request,
            'Evaluasi Petugas berhasil ditambahkan.'
        )

        return redirect(
            'kepalaperpustakaan:daftar_evaluasi'
        )

    return render(
        request,
        'kepalaperpustakaan/form_manajemen.html',
        {
            'form': form,
            'judul': 'Tambah Evaluasi Petugas',
            'kembali_url': (
                'kepalaperpustakaan:daftar_evaluasi'
            ),
        }
    )


@kepala_required
def ubah_evaluasi_petugas(request, pk):
    kepala = get_profil_kepala(request)

    if kepala is None:
        return redirect('kepalaperpustakaan:dashboard')

    evaluasi = get_object_or_404(
        EvaluasiPetugas,
        pk=pk
    )

    form = EvaluasiPetugasForm(
        request.POST or None,
        instance=evaluasi
    )

    if request.method == 'POST' and form.is_valid():
        evaluasi = form.save(commit=False)
        evaluasi.dinilai_oleh = kepala
        evaluasi.save()

        messages.success(
            request,
            'Evaluasi Petugas berhasil diperbarui.'
        )

        return redirect(
            'kepalaperpustakaan:daftar_evaluasi'
        )

    return render(
        request,
        'kepalaperpustakaan/form_manajemen.html',
        {
            'form': form,
            'judul': 'Ubah Evaluasi Petugas',
            'kembali_url': (
                'kepalaperpustakaan:daftar_evaluasi'
            ),
        }
    )


@kepala_required
@require_POST
def hapus_evaluasi_petugas(request, pk):
    evaluasi = get_object_or_404(
        EvaluasiPetugas,
        pk=pk
    )

    evaluasi.delete()

    messages.success(
        request,
        'Evaluasi Petugas berhasil dihapus.'
    )

    return redirect(
        'kepalaperpustakaan:daftar_evaluasi'
    )