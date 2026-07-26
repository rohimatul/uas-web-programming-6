from decimal import Decimal

from django import forms
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from kepalaperpustakaan.models import KebijakanPerpustakaan
from .models import (
    Denda,
    DetailPeminjaman,
    EksemplarBuku,
    Pengembalian,
    Peminjaman,
)


class PengembalianForm(forms.Form):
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
        max_length=50,
        label='Kode Buku',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan atau pindai kode buku',
        })
    )
    kondisi_kembali = forms.ChoiceField(
        label='Kondisi Buku',
        choices=EksemplarBuku.Kondisi.choices,
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    nominal_denda_kondisi = forms.DecimalField(
        required=False,
        min_value=Decimal('0.00'),
        label='Denda Kerusakan/Kehilangan',
        help_text=(
            'Kosongkan jika tidak ada denda kerusakan. '
            'Denda keterlambatan dihitung otomatis.'
        ),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0',
            'step': '1000',
        })
    )
    catatan = forms.CharField(
        required=False,
        label='Catatan',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Catatan kondisi atau pengembalian',
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.detail_peminjaman = None

    def clean(self):
        cleaned_data = super().clean()

        nim = cleaned_data.get('nim')
        kode_buku = cleaned_data.get('kode_buku')

        if not nim or not kode_buku:
            return cleaned_data

        detail = (
            DetailPeminjaman.objects
            .select_related(
                'peminjaman',
                'peminjaman__anggota',
                'eksemplar',
                'eksemplar__buku'
            )
            .filter(
                peminjaman__anggota__nim=nim.strip(),
                eksemplar__kode_buku=kode_buku.strip(),
                status=DetailPeminjaman.Status.DIPINJAM
            )
            .first()
        )

        if detail is None:
            raise forms.ValidationError(
                'Tidak ditemukan peminjaman aktif dengan '
                'NIM dan kode buku tersebut.'
            )

        self.detail_peminjaman = detail

        return cleaned_data

    def get_kebijakan_aktif(self):
        hari_ini = timezone.localdate()

        return (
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

    @transaction.atomic
    def save(self, petugas):
        detail = self.detail_peminjaman
        eksemplar = detail.eksemplar
        peminjaman = detail.peminjaman

        kondisi = self.cleaned_data['kondisi_kembali']
        nominal_denda_kondisi = (
            self.cleaned_data.get('nominal_denda_kondisi')
            or Decimal('0.00')
        )

        pengembalian = Pengembalian.objects.create(
            detail_peminjaman=detail,
            petugas=petugas,
            kondisi_kembali=kondisi,
            catatan=self.cleaned_data.get('catatan', '')
        )

        # Perbarui status detail dan eksemplar
        if kondisi == EksemplarBuku.Kondisi.HILANG:
            detail.status = DetailPeminjaman.Status.HILANG
            eksemplar.status = EksemplarBuku.Status.HILANG

        elif kondisi in (
            EksemplarBuku.Kondisi.RUSAK_RINGAN,
            EksemplarBuku.Kondisi.RUSAK_BERAT,
        ):
            detail.status = DetailPeminjaman.Status.DIKEMBALIKAN
            eksemplar.status = EksemplarBuku.Status.PERBAIKAN

        else:
            detail.status = DetailPeminjaman.Status.DIKEMBALIKAN
            eksemplar.status = EksemplarBuku.Status.TERSEDIA

        eksemplar.kondisi = kondisi

        detail.save(update_fields=['status'])
        eksemplar.save(update_fields=['status', 'kondisi'])

        # Denda keterlambatan
        if pengembalian.hari_terlambat > 0:
            kebijakan = self.get_kebijakan_aktif()

            denda_per_hari = (
                kebijakan.denda_per_hari
                if kebijakan
                else Decimal('1000.00')
            )

            Denda.objects.create(
                pengembalian=pengembalian,
                jenis=Denda.Jenis.TERLAMBAT,
                nominal=(
                    pengembalian.hari_terlambat
                    * denda_per_hari
                ),
                status=Denda.Status.BELUM_LUNAS
            )

        # Denda kerusakan atau kehilangan
        if nominal_denda_kondisi > 0:
            if kondisi == EksemplarBuku.Kondisi.HILANG:
                jenis_denda = Denda.Jenis.HILANG
            else:
                jenis_denda = Denda.Jenis.RUSAK

            Denda.objects.create(
                pengembalian=pengembalian,
                jenis=jenis_denda,
                nominal=nominal_denda_kondisi,
                status=Denda.Status.BELUM_LUNAS
            )

        # Perbarui status transaksi utama
        masih_dipinjam = peminjaman.detail.filter(
            status=DetailPeminjaman.Status.DIPINJAM
        ).exists()

        if not masih_dipinjam:
            peminjaman.status = Peminjaman.Status.SELESAI

        elif peminjaman.tanggal_jatuh_tempo < timezone.localdate():
            peminjaman.status = Peminjaman.Status.TERLAMBAT

        else:
            peminjaman.status = Peminjaman.Status.AKTIF

        peminjaman.save(update_fields=['status'])

        return pengembalian