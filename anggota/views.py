from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone


from petugas.models import (
    Buku,
    Denda,
    DetailPeminjaman,
    EksemplarBuku,
    Peminjaman,
)
from .forms import ProfilForm, RegistrasiAnggotaForm, UbahPasswordForm
from .models import Anggota


def registrasi_anggota(request):
    if request.method == 'POST':
        form = RegistrasiAnggotaForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Registrasi berhasil. '
                'Akun sudah aktif dan siap digunakan.'
            )

            return redirect('anggota:registrasi')
    else:
        form = RegistrasiAnggotaForm()

    return render(
        request,
        'anggota/registrasi.html',
        {'form': form}
    )


@login_required
def dashboard_anggota(request):
    if not request.user.groups.filter(name='Anggota').exists():
        raise PermissionDenied

    anggota = get_object_or_404(
        Anggota,
        user=request.user
    )

    hari_ini = timezone.localdate()

    # Perbarui status peminjaman yang terlambat
    Peminjaman.objects.filter(
        anggota=anggota,
        status=Peminjaman.Status.AKTIF,
        tanggal_jatuh_tempo__lt=hari_ini
    ).update(
        status=Peminjaman.Status.TERLAMBAT
    )

    jumlah_buku_dipinjam = DetailPeminjaman.objects.filter(
        peminjaman__anggota=anggota,
        status=DetailPeminjaman.Status.DIPINJAM
    ).count()

    jumlah_buku_tersedia = EksemplarBuku.objects.filter(
        status=EksemplarBuku.Status.TERSEDIA
    ).count()

    jumlah_judul_buku = Buku.objects.count()

    peminjaman_aktif = (
        Peminjaman.objects
        .filter(
            anggota=anggota,
            status__in=[
                Peminjaman.Status.AKTIF,
                Peminjaman.Status.TERLAMBAT,
            ]
        )
        .prefetch_related(
            'detail__eksemplar__buku'
        )
        .order_by('tanggal_jatuh_tempo')
    )

    peminjaman_terdekat = peminjaman_aktif.first()

    riwayat_terbaru = (
        Peminjaman.objects
        .filter(anggota=anggota)
        .prefetch_related(
            'detail__eksemplar__buku'
        )
        .order_by('-tanggal_pinjam')[:5]
    )

    daftar_denda_belum_lunas = (
        Denda.objects
        .filter(
            pengembalian__detail_peminjaman__peminjaman__anggota=(
                anggota
            ),
            status=Denda.Status.BELUM_LUNAS
        )
        .prefetch_related('pembayaran')
    )

    total_denda_belum_lunas = sum(
        (
            denda.sisa_denda
            for denda in daftar_denda_belum_lunas
        ),
        Decimal('0.00')
    )

    context = {
        'anggota': anggota,
        'jumlah_buku_dipinjam': jumlah_buku_dipinjam,
        'jumlah_buku_tersedia': jumlah_buku_tersedia,
        'jumlah_judul_buku': jumlah_judul_buku,
        'peminjaman_terdekat': peminjaman_terdekat,
        'riwayat_terbaru': riwayat_terbaru,
        'total_denda_belum_lunas': total_denda_belum_lunas,
    }

    return render(
        request,
        'anggota/dashboard.html',
        context
    )


@login_required
def kartu_anggota(request):
    if not request.user.groups.filter(name='Anggota').exists():
        raise PermissionDenied

    anggota = get_object_or_404(
        Anggota,
        user=request.user
    )

    from datetime import timedelta

    hari_ini = timezone.localdate()
    masa_berlaku = hari_ini + timedelta(days=365)

    return render(
        request,
        'anggota/kartu_anggota.html',
        {
            'anggota': anggota,
            'masa_berlaku': masa_berlaku,
        }
    )


@login_required
def profil_anggota(request):
    if not request.user.groups.filter(name='Anggota').exists():
        raise PermissionDenied

    anggota = get_object_or_404(
        Anggota,
        user=request.user
    )

    if request.method == 'POST':
        if 'ubah_profil' in request.POST:
            form_profil = ProfilForm(
                request.POST,
                instance=anggota
            )
            form_password = UbahPasswordForm(
                user=request.user
            )

            if form_profil.is_valid():
                form_profil.save()
                messages.success(
                    request,
                    'Profil berhasil diperbarui.'
                )
                return redirect('anggota:profil')

        elif 'ubah_password' in request.POST:
            form_profil = ProfilForm(
                instance=anggota
            )
            form_password = UbahPasswordForm(
                user=request.user,
                data=request.POST
            )

            if form_password.is_valid():
                form_password.save()
                update_session_auth_hash(
                    request,
                    request.user
                )
                messages.success(
                    request,
                    'Password berhasil diubah.'
                )
                return redirect('anggota:profil')
    else:
        form_profil = ProfilForm(instance=anggota)
        form_password = UbahPasswordForm(
            user=request.user
        )

    return render(
        request,
        'anggota/profil.html',
        {
            'anggota': anggota,
            'form_profil': form_profil,
            'form_password': form_password,
        }
    )