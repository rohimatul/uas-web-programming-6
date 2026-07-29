from django.db import models


class Kehadiran(models.Model):
    class JenisPengunjung(models.TextChoices):
        ANGGOTA = 'anggota', 'Anggota'
        TAMU = 'tamu', 'Tamu'

    class Instansi(models.TextChoices):
        PELAJAR = 'pelajar', 'Pelajar/Mahasiswa'
        PEGAWAI = 'pegawai', 'Pegawai Industri'
        LAINNYA = 'lainnya', 'Lainnya'

    jenis_pengunjung = models.CharField(
        max_length=10,
        choices=JenisPengunjung.choices,
    )
    anggota = models.ForeignKey(
        'anggota.Anggota',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='riwayat_kehadiran',
    )
    nama = models.CharField(max_length=100)
    nim = models.CharField(max_length=20, blank=True)
    alamat = models.TextField(blank=True)
    instansi = models.CharField(
        max_length=20,
        choices=Instansi.choices,
        blank=True,
    )
    instansi_lainnya = models.CharField(max_length=100, blank=True)
    keperluan = models.TextField()
    waktu_masuk = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-waktu_masuk']
        verbose_name_plural = 'Kehadiran'

    def __str__(self):
        return f'{self.nama} ({self.waktu_masuk.strftime("%d/%m/%Y %H:%M")})'
