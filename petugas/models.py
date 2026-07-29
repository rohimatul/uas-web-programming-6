import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Petugas(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_petugas'
    )
    nip = models.CharField(max_length=30, unique=True)
    nama_lengkap = models.CharField(max_length=100)
    no_whatsapp = models.CharField(max_length=20, blank=True)
    aktif = models.BooleanField(default=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nama_lengkap']
        verbose_name_plural = 'Petugas'

    def __str__(self):
        return f'{self.nip} - {self.nama_lengkap}'


class RiwayatVerifikasiAnggota(models.Model):
    class StatusBaru(models.TextChoices):
        AKTIF = 'aktif', 'Diaktifkan'
        DITOLAK = 'ditolak', 'Ditolak'
        NONAKTIF = 'nonaktif', 'Dinonaktifkan'

    anggota = models.ForeignKey(
        'anggota.Anggota',
        on_delete=models.PROTECT,
        related_name='riwayat_verifikasi'
    )
    petugas = models.ForeignKey(
        Petugas,
        on_delete=models.PROTECT,
        related_name='verifikasi_anggota'
    )
    status_baru = models.CharField(
        max_length=15,
        choices=StatusBaru.choices
    )
    catatan = models.TextField(blank=True)
    tanggal_verifikasi = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-tanggal_verifikasi']
        verbose_name_plural = 'Riwayat Verifikasi Anggota'

    def __str__(self):
        return f'{self.anggota.nim} - {self.get_status_baru_display()}'


class Kategori(models.Model):
    nama = models.CharField(max_length=100, unique=True)
    deskripsi = models.TextField(blank=True)

    class Meta:
        ordering = ['nama']
        verbose_name_plural = 'Kategori'

    def __str__(self):
        return self.nama


class Penulis(models.Model):
    nama = models.CharField(max_length=150)
    keterangan = models.TextField(blank=True)

    class Meta:
        ordering = ['nama']
        verbose_name_plural = 'Penulis'

    def __str__(self):
        return self.nama


class Penerbit(models.Model):
    nama = models.CharField(max_length=150, unique=True)
    alamat = models.TextField(blank=True)

    class Meta:
        ordering = ['nama']
        verbose_name_plural = 'Penerbit'

    def __str__(self):
        return self.nama


class Rak(models.Model):
    kode_rak = models.CharField(max_length=30, unique=True)
    nama_rak = models.CharField(max_length=100)
    lokasi = models.CharField(max_length=150)
    keterangan = models.TextField(blank=True)

    class Meta:
        ordering = ['kode_rak']
        verbose_name_plural = 'Rak'

    def __str__(self):
        return f'{self.kode_rak} - {self.lokasi}'


class Buku(models.Model):
    isbn = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True
    )
    judul = models.CharField(max_length=200)
    penulis = models.ManyToManyField(
        Penulis,
        related_name='daftar_buku'
    )
    penerbit = models.ForeignKey(
        Penerbit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='daftar_buku'
    )
    kategori = models.ForeignKey(
        Kategori,
        on_delete=models.PROTECT,
        related_name='daftar_buku'
    )
    tahun_terbit = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )
    deskripsi = models.TextField(blank=True)
    tanggal_ditambahkan = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['judul']
        verbose_name_plural = 'Buku'

    def __str__(self):
        return self.judul

    @property
    def jumlah_buku(self):
        return self.eksemplar.count()

    @property
    def stok_tersedia(self):
        return self.eksemplar.filter(
            status=EksemplarBuku.Status.TERSEDIA
        ).count()


class EksemplarBuku(models.Model):
    class Kondisi(models.TextChoices):
        BAIK = 'baik', 'Baik'
        RUSAK_RINGAN = 'rusak_ringan', 'Rusak Ringan'
        RUSAK_BERAT = 'rusak_berat', 'Rusak Berat'
        HILANG = 'hilang', 'Hilang'

    class Status(models.TextChoices):
        TERSEDIA = 'tersedia', 'Tersedia'
        DIPINJAM = 'dipinjam', 'Dipinjam'
        PERBAIKAN = 'perbaikan', 'Dalam Perbaikan'
        HILANG = 'hilang', 'Hilang'

    buku = models.ForeignKey(
        Buku,
        on_delete=models.CASCADE,
        related_name='eksemplar'
    )
    kode_buku = models.CharField(max_length=50, unique=True)
    rak = models.ForeignKey(
        Rak,
        on_delete=models.PROTECT,
        related_name='eksemplar_buku'
    )
    kondisi = models.CharField(
        max_length=20,
        choices=Kondisi.choices,
        default=Kondisi.BAIK
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.TERSEDIA
    )
    tanggal_pengadaan = models.DateField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['kode_buku']
        verbose_name_plural = 'Eksemplar Buku'

    def __str__(self):
        return f'{self.kode_buku} - {self.buku.judul}'


class Peminjaman(models.Model):
    class Status(models.TextChoices):
        AKTIF = 'aktif', 'Aktif'
        TERLAMBAT = 'terlambat', 'Terlambat'
        SELESAI = 'selesai', 'Selesai'

    kode_peminjaman = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )
    anggota = models.ForeignKey(
        'anggota.Anggota',
        on_delete=models.PROTECT,
        related_name='peminjaman'
    )
    petugas = models.ForeignKey(
        Petugas,
        on_delete=models.PROTECT,
        related_name='peminjaman_diproses',
        null=True,
        blank=True
    )
    tanggal_pinjam = models.DateTimeField(default=timezone.now)
    tanggal_jatuh_tempo = models.DateField()
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.AKTIF
    )
    catatan = models.TextField(blank=True)

    class Meta:
        ordering = ['-tanggal_pinjam']
        verbose_name_plural = 'Peminjaman'

    def __str__(self):
        return f'{self.anggota.nim} - {self.tanggal_pinjam:%d-%m-%Y}'


class DetailPeminjaman(models.Model):
    class Status(models.TextChoices):
        DIPINJAM = 'dipinjam', 'Dipinjam'
        DIKEMBALIKAN = 'dikembalikan', 'Dikembalikan'
        HILANG = 'hilang', 'Hilang'

    peminjaman = models.ForeignKey(
        Peminjaman,
        on_delete=models.CASCADE,
        related_name='detail'
    )
    eksemplar = models.ForeignKey(
        EksemplarBuku,
        on_delete=models.PROTECT,
        related_name='riwayat_peminjaman'
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DIPINJAM
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['peminjaman', 'eksemplar'],
                name='unik_eksemplar_dalam_peminjaman'
            )
        ]
        verbose_name_plural = 'Detail Peminjaman'

    def __str__(self):
        return f'{self.peminjaman} - {self.eksemplar.kode_buku}'


class Pengembalian(models.Model):
    detail_peminjaman = models.OneToOneField(
        DetailPeminjaman,
        on_delete=models.PROTECT,
        related_name='pengembalian'
    )
    petugas = models.ForeignKey(
        Petugas,
        on_delete=models.PROTECT,
        related_name='pengembalian_diproses'
    )
    tanggal_kembali = models.DateTimeField(default=timezone.now)
    kondisi_kembali = models.CharField(
        max_length=20,
        choices=EksemplarBuku.Kondisi.choices,
        default=EksemplarBuku.Kondisi.BAIK
    )
    hari_terlambat = models.PositiveIntegerField(default=0)
    catatan = models.TextField(blank=True)

    class Meta:
        ordering = ['-tanggal_kembali']
        verbose_name_plural = 'Pengembalian'

    def save(self, *args, **kwargs):
        jatuh_tempo = (
            self.detail_peminjaman
            .peminjaman
            .tanggal_jatuh_tempo
        )

        if timezone.is_aware(self.tanggal_kembali):
            tanggal_kembali = timezone.localtime(
                self.tanggal_kembali
            ).date()
        else:
            tanggal_kembali = self.tanggal_kembali.date()

        self.hari_terlambat = max(
            (tanggal_kembali - jatuh_tempo).days,
            0
        )

        super().save(*args, **kwargs)

    def __str__(self):
        return f'Pengembalian {self.detail_peminjaman}'


class Denda(models.Model):
    class Jenis(models.TextChoices):
        TERLAMBAT = 'terlambat', 'Keterlambatan'
        RUSAK = 'rusak', 'Buku Rusak'
        HILANG = 'hilang', 'Buku Hilang'

    class Status(models.TextChoices):
        BELUM_LUNAS = 'belum_lunas', 'Belum Lunas'
        LUNAS = 'lunas', 'Lunas'

    pengembalian = models.ForeignKey(
        Pengembalian,
        on_delete=models.PROTECT,
        related_name='denda'
    )
    jenis = models.CharField(max_length=15, choices=Jenis.choices)
    nominal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.BELUM_LUNAS
    )
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-tanggal_dibuat']
        verbose_name_plural = 'Denda'

    @property
    def total_dibayar(self):
        return sum(
            (item.jumlah_bayar for item in self.pembayaran.all()),
            Decimal('0.00')
        )

    @property
    def sisa_denda(self):
        return max(
            self.nominal - self.total_dibayar,
            Decimal('0.00')
        )

    def __str__(self):
        return f'{self.get_jenis_display()} - Rp{self.nominal}'


class PembayaranDenda(models.Model):
    class Metode(models.TextChoices):
        TUNAI = 'tunai', 'Tunai'
        TRANSFER = 'transfer', 'Transfer'

    denda = models.ForeignKey(
        Denda,
        on_delete=models.PROTECT,
        related_name='pembayaran'
    )
    petugas = models.ForeignKey(
        Petugas,
        on_delete=models.PROTECT,
        related_name='pembayaran_denda_diproses'
    )
    jumlah_bayar = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    metode = models.CharField(
        max_length=15,
        choices=Metode.choices,
        default=Metode.TUNAI
    )
    tanggal_bayar = models.DateTimeField(default=timezone.now)
    catatan = models.TextField(blank=True)

    class Meta:
        ordering = ['-tanggal_bayar']
        verbose_name_plural = 'Pembayaran Denda'

    def __str__(self):
        return f'Pembayaran Rp{self.jumlah_bayar}'


class NotifikasiWhatsApp(models.Model):
    class Jenis(models.TextChoices):
        PEMINJAMAN = 'peminjaman', 'Informasi Peminjaman'
        PENGINGAT = 'pengingat', 'Pengingat Jatuh Tempo'
        TERLAMBAT = 'terlambat', 'Pemberitahuan Terlambat'

    class Status(models.TextChoices):
        MENUNGGU = 'menunggu', 'Menunggu'
        BERHASIL = 'berhasil', 'Berhasil'
        GAGAL = 'gagal', 'Gagal'

    anggota = models.ForeignKey(
        'anggota.Anggota',
        on_delete=models.PROTECT,
        related_name='notifikasi_whatsapp'
    )
    peminjaman = models.ForeignKey(
        Peminjaman,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifikasi'
    )
    jenis = models.CharField(max_length=20, choices=Jenis.choices)
    nomor_tujuan = models.CharField(max_length=20)
    pesan = models.TextField()
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.MENUNGGU
    )
    respons_fonnte = models.TextField(blank=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    waktu_dikirim = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-tanggal_dibuat']
        verbose_name_plural = 'Notifikasi WhatsApp'

    def __str__(self):
        return f'{self.get_jenis_display()} - {self.nomor_tujuan}'
