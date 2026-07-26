from django import forms
from django.contrib.auth import get_user_model

from .models import (
    EvaluasiPetugas,
    KebijakanPerpustakaan,
    RiwayatJabatan,
)


User = get_user_model()


class BootstrapModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'

            elif isinstance(
                field.widget,
                (forms.Select, forms.SelectMultiple)
            ):
                field.widget.attrs['class'] = 'form-select'

            else:
                field.widget.attrs['class'] = 'form-control'


class KebijakanPerpustakaanForm(BootstrapModelForm):
    class Meta:
        model = KebijakanPerpustakaan
        fields = [
            'nama_kebijakan',
            'maksimal_buku',
            'lama_peminjaman_hari',
            'denda_per_hari',
            'pengingat_sebelum_jatuh_tempo',
            'tanggal_berlaku',
            'tanggal_selesai',
            'aktif',
            'keterangan',
        ]
        widgets = {
            'maksimal_buku': forms.NumberInput(attrs={
                'min': 1,
            }),
            'lama_peminjaman_hari': forms.NumberInput(attrs={
                'min': 1,
            }),
            'denda_per_hari': forms.NumberInput(attrs={
                'min': 0,
                'step': 500,
            }),
            'pengingat_sebelum_jatuh_tempo': (
                forms.NumberInput(attrs={
                    'min': 0,
                })
            ),
            'tanggal_berlaku': forms.DateInput(attrs={
                'type': 'date',
            }),
            'tanggal_selesai': forms.DateInput(attrs={
                'type': 'date',
            }),
            'keterangan': forms.Textarea(attrs={
                'rows': 4,
            }),
        }


class RiwayatJabatanForm(BootstrapModelForm):
    class Meta:
        model = RiwayatJabatan
        fields = [
            'user',
            'jabatan',
            'tanggal_mulai',
            'tanggal_selesai',
            'nomor_sk',
            'keterangan',
        ]
        widgets = {
            'tanggal_mulai': forms.DateInput(attrs={
                'type': 'date',
            }),
            'tanggal_selesai': forms.DateInput(attrs={
                'type': 'date',
            }),
            'keterangan': forms.Textarea(attrs={
                'rows': 4,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['user'].queryset = (
            User.objects
            .filter(
                groups__name__in=[
                    'Petugas',
                    'Kepala Perpustakaan',
                ]
            )
            .distinct()
            .order_by('username')
        )


class EvaluasiPetugasForm(BootstrapModelForm):
    class Meta:
        model = EvaluasiPetugas
        fields = [
            'petugas',
            'periode_mulai',
            'periode_selesai',
            'nilai',
            'catatan',
        ]
        widgets = {
            'periode_mulai': forms.DateInput(attrs={
                'type': 'date',
            }),
            'periode_selesai': forms.DateInput(attrs={
                'type': 'date',
            }),
            'nilai': forms.NumberInput(attrs={
                'min': 0,
                'max': 100,
            }),
            'catatan': forms.Textarea(attrs={
                'rows': 4,
            }),
        }