from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    get_user_model,
    login as auth_login,
    logout as auth_logout,
)
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render

from kehadiran.models import Kehadiran
from .forms import LoginForm
from .models import (
    Buku,
    Denda,
    EksemplarBuku,
    Peminjaman,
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
        username = form.cleaned_data['username'].strip().lower()
        password = form.cleaned_data['password']

        akun = User.objects.filter(username=username).first()

        if akun and not akun.is_active:
            messages.warning(
                request,
                'Akun tidak aktif. Silakan lakukan registrasi ulang.'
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

    buku_tersedia = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.TERSEDIA
    ).count()

    buku_dipinjam = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.DIPINJAM
    ).count()

    buku_perbaikan = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.PERBAIKAN
    ).count()

    buku_hilang = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.HILANG
    ).count()

    hari_ini = timezone.localdate()
    hadir_hari_ini = Kehadiran.objects.filter(waktu_masuk__date=hari_ini).count()

    return render(
        request,
        'petugas/dashboard.html',
        {
            'total_buku': total_buku,
            'peminjaman_aktif': peminjaman_aktif,
            'buku_terlambat': buku_terlambat,
            'denda_belum_lunas': denda_belum_lunas,
            'buku_tersedia': buku_tersedia,
            'buku_dipinjam': buku_dipinjam,
            'buku_perbaikan': buku_perbaikan,
            'buku_hilang': buku_hilang,
            'hadir_hari_ini': hadir_hari_ini,
        }
    )


@login_required
def absensi_harian(request):
    if not request.user.groups.filter(name='Petugas').exists():
        raise PermissionDenied

    hari_ini = timezone.localdate()

    daftar_hadir = (
        Kehadiran.objects
        .filter(waktu_masuk__date=hari_ini)
        .select_related('anggota')
        .order_by('-waktu_masuk')
    )

    total = daftar_hadir.count()
    jumlah_anggota = daftar_hadir.filter(
        jenis_pengunjung=Kehadiran.JenisPengunjung.ANGGOTA
    ).count()
    jumlah_tamu = daftar_hadir.filter(
        jenis_pengunjung=Kehadiran.JenisPengunjung.TAMU
    ).count()

    return render(request, 'petugas/absensi_harian.html', {
        'daftar_hadir': daftar_hadir,
        'total': total,
        'jumlah_anggota': jumlah_anggota,
        'jumlah_tamu': jumlah_tamu,
        'hari_ini': hari_ini,
    })