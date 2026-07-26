from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.utils import timezone


class KepalaPerpustakaan(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_kepala_perpustakaan'
    )
    nip = models.CharField(max_length=30, unique=True)
    nama_lengkap = models.CharField(max_length=100)
    no_whatsapp = models.CharField(max_length=20, blank=True)
    aktif = models.BooleanField(default=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nama_lengkap']
        verbose_name_plural = 'Kepala Perpustakaan'

    def __str__(self):
        return f'{self.nip} - {self.nama_lengkap}'


class RiwayatJabatan(models.Model):
    class Jabatan(models.TextChoices):
        PETUGAS = 'petugas', 'Petugas'
        KEPALA = 'kepala', 'Kepala Perpustakaan'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='riwayat_jabatan'
    )
    jabatan = models.CharField(
        max_length=15,
        choices=Jabatan.choices
    )
    tanggal_mulai = models.DateField()
    tanggal_selesai = models.DateField(
        null=True,
        blank=True
    )
    nomor_sk = models.CharField(max_length=100, blank=True)
    keterangan = models.TextField(blank=True)

    class Meta:
        ordering = ['-tanggal_mulai']
        verbose_name_plural = 'Riwayat Jabatan'

    def clean(self):
        if (
            self.tanggal_selesai
            and self.tanggal_selesai < self.tanggal_mulai
        ):
            raise ValidationError({
                'tanggal_selesai':
                    'Tanggal selesai tidak boleh sebelum tanggal mulai.'
            })

    @property
    def sedang_aktif(self):
        if self.tanggal_selesai is None:
            return True
        return self.tanggal_selesai >= timezone.localdate()

    def __str__(self):
        return f'{self.user.username} - {self.get_jabatan_display()}'


class KebijakanPerpustakaan(models.Model):
    nama_kebijakan = models.CharField(max_length=150)
    maksimal_buku = models.PositiveSmallIntegerField(default=3)
    lama_peminjaman_hari = models.PositiveSmallIntegerField(default=7)
    denda_per_hari = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('1000.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    pengingat_sebelum_jatuh_tempo = (
        models.PositiveSmallIntegerField(default=1)
    )
    tanggal_berlaku = models.DateField()
    tanggal_selesai = models.DateField(
        null=True,
        blank=True
    )
    ditetapkan_oleh = models.ForeignKey(
        KepalaPerpustakaan,
        on_delete=models.PROTECT,
        related_name='kebijakan'
    )
    aktif = models.BooleanField(default=True)
    keterangan = models.TextField(blank=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-tanggal_berlaku']
        verbose_name_plural = 'Kebijakan Perpustakaan'

    def clean(self):
        if (
            self.tanggal_selesai
            and self.tanggal_selesai < self.tanggal_berlaku
        ):
            raise ValidationError({
                'tanggal_selesai':
                    'Tanggal selesai tidak boleh sebelum tanggal berlaku.'
            })

    def __str__(self):
        return self.nama_kebijakan


class EvaluasiPetugas(models.Model):
    petugas = models.ForeignKey(
        'petugas.Petugas',
        on_delete=models.PROTECT,
        related_name='evaluasi'
    )
    dinilai_oleh = models.ForeignKey(
        KepalaPerpustakaan,
        on_delete=models.PROTECT,
        related_name='evaluasi_dibuat'
    )
    periode_mulai = models.DateField()
    periode_selesai = models.DateField()
    nilai = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ]
    )
    catatan = models.TextField(blank=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-periode_selesai']
        verbose_name_plural = 'Evaluasi Petugas'

    def clean(self):
        if self.periode_selesai < self.periode_mulai:
            raise ValidationError({
                'periode_selesai':
                    'Periode selesai tidak boleh sebelum periode mulai.'
            })

    def __str__(self):
        return f'{self.petugas.nama_lengkap} - {self.nilai}'