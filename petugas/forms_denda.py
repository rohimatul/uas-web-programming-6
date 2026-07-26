from decimal import Decimal

from django import forms
from django.db import transaction

from .models import (
    Denda,
    PembayaranDenda,
)


class PembayaranDendaForm(forms.Form):
    jumlah_bayar = forms.DecimalField(
        min_value=Decimal('0.01'),
        label='Jumlah Pembayaran',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan jumlah pembayaran',
            'step': '1000',
        })
    )
    metode = forms.ChoiceField(
        label='Metode Pembayaran',
        choices=PembayaranDenda.Metode.choices,
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    catatan = forms.CharField(
        required=False,
        label='Catatan',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Catatan pembayaran',
        })
    )

    def __init__(self, *args, denda=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.denda = denda

        if denda and not self.is_bound:
            self.fields['jumlah_bayar'].initial = (
                denda.sisa_denda
            )

    def clean_jumlah_bayar(self):
        jumlah = self.cleaned_data['jumlah_bayar']

        if self.denda is None:
            raise forms.ValidationError(
                'Data denda tidak ditemukan.'
            )

        if self.denda.status == Denda.Status.LUNAS:
            raise forms.ValidationError(
                'Denda ini sudah lunas.'
            )

        if jumlah > self.denda.sisa_denda:
            raise forms.ValidationError(
                f'Jumlah pembayaran melebihi sisa denda. '
                f'Sisa denda: Rp{self.denda.sisa_denda:,.0f}.'
            )

        return jumlah

    @transaction.atomic
    def save(self, petugas):
        pembayaran = PembayaranDenda.objects.create(
            denda=self.denda,
            petugas=petugas,
            jumlah_bayar=self.cleaned_data['jumlah_bayar'],
            metode=self.cleaned_data['metode'],
            catatan=self.cleaned_data.get('catatan', '')
        )

        self.denda.refresh_from_db()

        if self.denda.sisa_denda <= Decimal('0.00'):
            self.denda.status = Denda.Status.LUNAS
        else:
            self.denda.status = Denda.Status.BELUM_LUNAS

        self.denda.save(update_fields=['status'])

        return pembayaran