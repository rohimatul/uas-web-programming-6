from django.conf import settings
from django.db import models


class Anggota(models.Model):
    class Status(models.TextChoices):
        MENUNGGU = 'menunggu', 'Menunggu Verifikasi'
        AKTIF = 'aktif', 'Aktif'
        DITOLAK = 'ditolak', 'Ditolak'
        NONAKTIF = 'nonaktif', 'Nonaktif'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_anggota'
    )
    nim = models.CharField(max_length=20, unique=True)
    nama_lengkap = models.CharField(max_length=100)
    program_studi = models.CharField(max_length=100)
    no_whatsapp = models.CharField(max_length=20)
    alamat = models.TextField(blank=True)
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.MENUNGGU
    )
    tanggal_daftar = models.DateTimeField(auto_now_add=True)
    tanggal_diperbarui = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nama_lengkap']
        verbose_name_plural = 'Anggota'

    def __str__(self):
        return f'{self.nim} - {self.nama_lengkap}'