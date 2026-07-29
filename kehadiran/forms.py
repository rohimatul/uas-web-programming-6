from django import forms
from django.db import transaction

from anggota.models import Anggota
from .models import Kehadiran


class CheckinForm(forms.Form):
    JENIS_CHOICES = [
        ('', 'Pilih jenis pengunjung'),
        ('anggota', 'Anggota Perpustakaan'),
        ('tamu', 'Tamu / Umum'),
    ]

    jenis_pengunjung = forms.ChoiceField(
        choices=JENIS_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select form-select-lg',
            'id': 'jenisPengunjung',
        })
    )

    nim = forms.CharField(
        max_length=20,
        required=False,
        label='NIM',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Masukkan NIM',
            'id': 'inputNim',
        })
    )

    nama = forms.CharField(
        max_length=100,
        required=False,
        label='Nama Lengkap',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Masukkan nama lengkap',
            'id': 'inputNama',
        })
    )

    alamat = forms.CharField(
        required=False,
        label='Alamat',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Masukkan alamat',
            'id': 'inputAlamat',
        })
    )

    instansi = forms.ChoiceField(
        required=False,
        choices=[('', 'Pilih instansi')] + list(Kehadiran.Instansi.choices),
        label='Instansi',
        widget=forms.Select(attrs={
            'class': 'form-select',
            'id': 'inputInstansi',
        })
    )

    instansi_lainnya = forms.CharField(
        max_length=100,
        required=False,
        label='Instansi (lainnya)',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Sebutkan instansi',
            'id': 'inputInstansiLainnya',
        })
    )

    keperluan = forms.CharField(
        label='Keperluan Kunjungan',
        widget=forms.Textarea(attrs={
            'class': 'form-control form-control-lg',
            'rows': 2,
            'placeholder': 'Tuliskan keperluan kunjungan',
            'id': 'inputKeperluan',
        })
    )

    def clean(self):
        data = super().clean()
        jenis = data.get('jenis_pengunjung')

        if jenis == 'anggota':
            nim = data.get('nim', '').strip()
            if not nim:
                self.add_error('nim', 'NIM wajib diisi untuk anggota')
                return data

            anggota = Anggota.objects.filter(nim=nim).first()
            if not anggota:
                self.add_error('nim', 'NIM tidak ditemukan')
                return data

            if anggota.status != Anggota.Status.AKTIF:
                self.add_error('nim', f'Status anggota: {anggota.get_status_display()}. Tidak dapat check-in.')
                return data

            data['_anggota'] = anggota
            data['nama'] = anggota.nama_lengkap
            data['alamat'] = anggota.alamat

        elif jenis == 'tamu':
            if not data.get('nama', '').strip():
                self.add_error('nama', 'Nama wajib diisi untuk tamu')
            if not data.get('alamat', '').strip():
                self.add_error('alamat', 'Alamat wajib diisi')
            if not data.get('instansi'):
                self.add_error('instansi', 'Pilih instansi')
            instansi = data.get('instansi')
            if instansi == 'lainnya' and not data.get('instansi_lainnya', '').strip():
                self.add_error('instansi_lainnya', 'Sebutkan instansi')

        return data

    @transaction.atomic
    def save(self):
        data = self.cleaned_data
        anggota = data.get('_anggota')
        instansi = data.get('instansi', '')
        if instansi == 'lainnya':
            instansi = 'lainnya'

        kehadiran = Kehadiran.objects.create(
            jenis_pengunjung=data['jenis_pengunjung'],
            anggota=anggota,
            nama=data['nama'],
            nim=anggota.nim if anggota else data.get('nim', ''),
            alamat=data.get('alamat', ''),
            instansi=instansi if data['jenis_pengunjung'] == 'tamu' else '',
            instansi_lainnya=data.get('instansi_lainnya', ''),
            keperluan=data['keperluan'],
        )

        return kehadiran
