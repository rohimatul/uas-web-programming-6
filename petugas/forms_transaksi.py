import re
from datetime import timedelta

from django import forms
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from anggota.models import Anggota
from kepalaperpustakaan.models import KebijakanPerpustakaan
from .models import (
    Denda,
    DetailPeminjaman,
    EksemplarBuku,
    NotifikasiWhatsApp,
    Peminjaman,
)


class PeminjamanForm(forms.Form):
    nim = forms.CharField(
        max_length=20,
        label='NIM Anggota',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan NIM anggota',
            'autofocus': True,
        })
    )
    kode_buku = forms.CharField(
        label='Kode Buku',
        help_text='Masukkan satu kode buku per baris.',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Contoh:\nBK001\nBK002',
        })
    )
    tanggal_jatuh_tempo = forms.DateField(
        label='Tanggal Jatuh Tempo',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        hari_ini = timezone.localdate()

        self.kebijakan = (
            KebijakanPerpustakaan.objects
            .filter(
                aktif=True,
                tanggal_berlaku__lte=hari_ini
            )
            .filter(
                Q(tanggal_selesai__isnull=True)
                | Q(tanggal_selesai__gte=hari_ini)
            )
            .order_by('-tanggal_berlaku')
            .first()
        )

        lama_peminjaman = (
            self.kebijakan.lama_peminjaman_hari
            if self.kebijakan
            else 7
        )

        if not self.is_bound:
            self.fields['tanggal_jatuh_tempo'].initial = (
                hari_ini + timedelta(days=lama_peminjaman)
            )

        self.anggota = None
        self.daftar_eksemplar = []

    def clean_nim(self):
        nim = self.cleaned_data['nim'].strip()

        try:
            anggota = Anggota.objects.select_related('user').get(
                nim=nim
            )
        except Anggota.DoesNotExist:
            raise forms.ValidationError(
                'Anggota dengan NIM tersebut tidak ditemukan.'
            )

        if (
            anggota.status != Anggota.Status.AKTIF
            or not anggota.user.is_active
        ):
            raise forms.ValidationError(
                'Akun anggota belum aktif.'
            )

        self.anggota = anggota

        return nim

    def clean_kode_buku(self):
        nilai = self.cleaned_data['kode_buku']

        daftar_kode = [
            kode.strip()
            for kode in re.split(r'[\s,;]+', nilai)
            if kode.strip()
        ]

        if not daftar_kode:
            raise forms.ValidationError(
                'Masukkan minimal satu kode buku.'
            )

        if len(daftar_kode) != len(set(daftar_kode)):
            raise forms.ValidationError(
                'Terdapat kode buku yang dimasukkan lebih dari satu kali.'
            )

        eksemplar_ditemukan = EksemplarBuku.objects.filter(
            kode_buku__in=daftar_kode
        ).select_related('buku', 'rak')

        eksemplar_map = {
            eksemplar.kode_buku: eksemplar
            for eksemplar in eksemplar_ditemukan
        }

        kode_tidak_ditemukan = [
            kode
            for kode in daftar_kode
            if kode not in eksemplar_map
        ]

        if kode_tidak_ditemukan:
            raise forms.ValidationError(
                'Kode buku tidak ditemukan: '
                + ', '.join(kode_tidak_ditemukan)
            )

        tidak_tersedia = [
            kode
            for kode in daftar_kode
            if (
                eksemplar_map[kode].status
                != EksemplarBuku.Status.TERSEDIA
            )
        ]

        if tidak_tersedia:
            raise forms.ValidationError(
                'Buku sedang tidak tersedia: '
                + ', '.join(tidak_tersedia)
            )

        self.daftar_eksemplar = [
            eksemplar_map[kode]
            for kode in daftar_kode
        ]

        return daftar_kode

    def clean_tanggal_jatuh_tempo(self):
        tanggal = self.cleaned_data['tanggal_jatuh_tempo']

        if tanggal <= timezone.localdate():
            raise forms.ValidationError(
                'Tanggal jatuh tempo harus setelah hari ini.'
            )

        return tanggal

    def clean(self):
        cleaned_data = super().clean()

        if not self.anggota or not self.daftar_eksemplar:
            return cleaned_data

        memiliki_denda = Denda.objects.filter(
            pengembalian__detail_peminjaman__peminjaman__anggota=(
                self.anggota
            ),
            status=Denda.Status.BELUM_LUNAS
        ).exists()

        if memiliki_denda:
            raise forms.ValidationError(
                'Anggota masih mempunyai denda yang belum lunas.'
            )

        jumlah_pinjam_aktif = DetailPeminjaman.objects.filter(
            peminjaman__anggota=self.anggota,
            status=DetailPeminjaman.Status.DIPINJAM
        ).count()

        maksimal_buku = (
            self.kebijakan.maksimal_buku
            if self.kebijakan
            else 3
        )

        total_setelah_pinjam = (
            jumlah_pinjam_aktif + len(self.daftar_eksemplar)
        )

        if total_setelah_pinjam > maksimal_buku:
            raise forms.ValidationError(
                f'Maksimal peminjaman adalah {maksimal_buku} buku. '
                f'Anggota saat ini sudah meminjam '
                f'{jumlah_pinjam_aktif} buku.'
            )

        return cleaned_data

    @transaction.atomic
    def save(self, petugas=None):
        peminjaman = Peminjaman.objects.create(
            anggota=self.anggota,
            petugas=petugas,
            tanggal_jatuh_tempo=(
                self.cleaned_data['tanggal_jatuh_tempo']
            ),
            status=Peminjaman.Status.AKTIF
        )

        for eksemplar in self.daftar_eksemplar:
            DetailPeminjaman.objects.create(
                peminjaman=peminjaman,
                eksemplar=eksemplar,
                status=DetailPeminjaman.Status.DIPINJAM
            )

            eksemplar.status = EksemplarBuku.Status.DIPINJAM
            eksemplar.save(update_fields=['status'])

        daftar_judul = ', '.join(
            eksemplar.buku.judul
            for eksemplar in self.daftar_eksemplar
        )

        NotifikasiWhatsApp.objects.create(
            anggota=self.anggota,
            peminjaman=peminjaman,
            jenis=NotifikasiWhatsApp.Jenis.PEMINJAMAN,
            nomor_tujuan=self.anggota.no_whatsapp,
            pesan=(
                f'Peminjaman berhasil. Buku: {daftar_judul}. '
                f'Jatuh tempo: '
                f'{peminjaman.tanggal_jatuh_tempo:%d-%m-%Y}.'
            ),
            status=NotifikasiWhatsApp.Status.MENUNGGU
        )

        return peminjaman