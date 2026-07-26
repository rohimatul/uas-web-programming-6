from django import forms

from .models import (
    Buku,
    EksemplarBuku,
    Kategori,
    Penerbit,
    Penulis,
    Rak,
)


class BootstrapModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if isinstance(
                field.widget,
                (forms.Select, forms.SelectMultiple)
            ):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'


class KategoriForm(BootstrapModelForm):
    class Meta:
        model = Kategori
        fields = ['nama', 'deskripsi']
        widgets = {
            'deskripsi': forms.Textarea(attrs={'rows': 3}),
        }


class PenulisForm(BootstrapModelForm):
    class Meta:
        model = Penulis
        fields = ['nama', 'keterangan']
        widgets = {
            'keterangan': forms.Textarea(attrs={'rows': 3}),
        }


class PenerbitForm(BootstrapModelForm):
    class Meta:
        model = Penerbit
        fields = ['nama', 'alamat']
        widgets = {
            'alamat': forms.Textarea(attrs={'rows': 3}),
        }


class RakForm(BootstrapModelForm):
    class Meta:
        model = Rak
        fields = [
            'kode_rak',
            'nama_rak',
            'lokasi',
            'keterangan',
        ]
        widgets = {
            'keterangan': forms.Textarea(attrs={'rows': 3}),
        }


class BukuForm(BootstrapModelForm):
    jumlah_stok = forms.IntegerField(
        min_value=0,
        required=False,
        label='Jumlah Stok',
        help_text='Jumlah eksemplar yang akan dibuat otomatis.',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 0,
            'placeholder': '0',
        }),
    )

    class Meta:
        model = Buku
        fields = [
            'isbn',
            'judul',
            'penulis',
            'penerbit',
            'kategori',
            'tahun_terbit',
            'deskripsi',
        ]
        widgets = {
            'tahun_terbit': forms.NumberInput(attrs={
                'min': 1900,
            }),
            'deskripsi': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        self.is_edit = kwargs.pop('is_edit', False)
        super().__init__(*args, **kwargs)

        if self.is_edit:
            self.fields['jumlah_stok'].label = 'Tambah Stok'
            self.fields['jumlah_stok'].help_text = (
                'Jumlah eksemplar tambahan. '
                'Kosongkan jika tidak ingin menambah.'
            )
            self.fields['jumlah_stok'].initial = 0
        else:
            self.fields['jumlah_stok'].required = True
            self.fields['jumlah_stok'].initial = 1
            self.fields['jumlah_stok'].help_text = (
                'Jumlah eksemplar yang akan dibuat otomatis.'
            )


class EksemplarBukuForm(BootstrapModelForm):
    class Meta:
        model = EksemplarBuku
        fields = [
            'buku',
            'kode_buku',
            'rak',
            'kondisi',
            'status',
            'tanggal_pengadaan',
        ]
        widgets = {
            'tanggal_pengadaan': forms.DateInput(attrs={
                'type': 'date',
            }),
        }