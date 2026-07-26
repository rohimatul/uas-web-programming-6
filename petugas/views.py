from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    get_user_model,
    login as auth_login,
    logout as auth_logout,
)
from django.contrib.auth.models import Group
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from anggota.models import Anggota
from .forms import LoginForm
from .models import (
    Buku,
    Denda,
    EksemplarBuku,
    Peminjaman,
    Petugas,
    RiwayatVerifikasiAnggota,
)


User = get_user_model()


def redirect_setelah_login(request):
    user = request.user

    if user.is_superuser:
        return redirect('/admin/')

    if user.groups.filter(name='Kepala Perpustakaan').exists():
        return redirect('kepalaperpustakaan:dashboard')

    if user.groups.filter(name='Petugas').exists():
        return redirect('petugas:dashboard')

    if user.groups.filter(name='Anggota').exists():
        return redirect('anggota:dashboard')

    auth_logout(request)
    messages.error(request, 'Akun belum memiliki hak akses.')

    return redirect('login')


def login_view(request):
    if request.user.is_authenticated:
        return redirect_setelah_login(request)

    form = LoginForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        username = form.cleaned_data['username'].strip()
        password = form.cleaned_data['password']

        akun = User.objects.filter(username=username).first()

        if akun and not akun.is_active:
            messages.warning(
                request,
                'Akun belum aktif. Silakan tunggu verifikasi petugas.'
            )
        else:
            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:
                auth_login(request, user)
                return redirect_setelah_login(request)

            messages.error(
                request,
                'Username/NIM atau password salah.'
            )

    return render(request, 'login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        auth_logout(request)

    return redirect('login')


@login_required
def dashboard_petugas(request):
    if not request.user.groups.filter(name='Petugas').exists():
        raise PermissionDenied

    jumlah_menunggu = Anggota.objects.filter(
        status=Anggota.Status.MENUNGGU
    ).count()

    total_buku = Buku.objects.count()

    peminjaman_aktif = Peminjaman.objects.filter(
        status=Peminjaman.Status.AKTIF
    ).count()

    buku_terlambat = Peminjaman.objects.filter(
        status=Peminjaman.Status.TERLAMBAT
    ).count()

    denda_belum_lunas = Denda.objects.filter(
        status=Denda.Status.BELUM_LUNAS
    ).count()

    return render(
        request,
        'petugas/dashboard.html',
        {
            'jumlah_menunggu': jumlah_menunggu,
            'total_buku': total_buku,
            'peminjaman_aktif': peminjaman_aktif,
            'buku_terlambat': buku_terlambat,
            'denda_belum_lunas': denda_belum_lunas,
        }
    )


@login_required
def daftar_verifikasi_anggota(request):
    if not request.user.groups.filter(name='Petugas').exists():
        raise PermissionDenied

    anggota_menunggu = Anggota.objects.filter(
        status=Anggota.Status.MENUNGGU
    ).select_related('user')

    return render(
        request,
        'petugas/verifikasi_anggota.html',
        {'anggota_menunggu': anggota_menunggu}
    )


@login_required
@require_POST
@transaction.atomic
def proses_verifikasi_anggota(request, anggota_id):
    if not request.user.groups.filter(name='Petugas').exists():
        raise PermissionDenied

    petugas = get_object_or_404(
        Petugas,
        user=request.user,
        aktif=True
    )
    anggota = get_object_or_404(Anggota, id=anggota_id)
    aksi = request.POST.get('aksi')
    catatan = request.POST.get('catatan', '').strip()

    if aksi == 'aktifkan':
        anggota.status = Anggota.Status.AKTIF
        anggota.user.is_active = True

        group_anggota, _ = Group.objects.get_or_create(
            name='Anggota'
        )
        anggota.user.groups.add(group_anggota)

        status_riwayat = (
            RiwayatVerifikasiAnggota.StatusBaru.AKTIF
        )
        keterangan = 'diaktifkan'

    elif aksi == 'tolak':
        anggota.status = Anggota.Status.DITOLAK
        anggota.user.is_active = False

        group_anggota = Group.objects.filter(
            name='Anggota'
        ).first()

        if group_anggota:
            anggota.user.groups.remove(group_anggota)

        status_riwayat = (
            RiwayatVerifikasiAnggota.StatusBaru.DITOLAK
        )
        keterangan = 'ditolak'

    else:
        messages.error(request, 'Aksi verifikasi tidak valid.')
        return redirect('petugas:verifikasi_anggota')

    anggota.save(update_fields=['status', 'tanggal_diperbarui'])
    anggota.user.save(update_fields=['is_active'])

    RiwayatVerifikasiAnggota.objects.create(
        anggota=anggota,
        petugas=petugas,
        status_baru=status_riwayat,
        catatan=catatan
    )

    messages.success(
        request,
        f'Akun {anggota.nama_lengkap} berhasil {keterangan}.'
    )

    return redirect('petugas:verifikasi_anggota')