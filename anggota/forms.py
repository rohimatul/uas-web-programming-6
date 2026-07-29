from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction

from .models import Anggota


User = get_user_model()


class ProfilForm(forms.ModelForm):
    nama_lengkap = forms.CharField(
        max_length=100,
        label='Nama Lengkap',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
        })
    )
    program_studi = forms.CharField(
        max_length=100,
        label='Program Studi',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
        })
    )
    no_whatsapp = forms.CharField(
        max_length=20,
        label='Nomor WhatsApp',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
        })
    )
    alamat = forms.CharField(
        required=False,
        label='Alamat',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
        })
    )

    class Meta:
        model = Anggota
        fields = [
            'nama_lengkap',
            'program_studi',
            'no_whatsapp',
            'alamat',
        ]


class UbahPasswordForm(forms.Form):
    password_lama = forms.CharField(
        label='Password Lama',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
        })
    )
    password_baru1 = forms.CharField(
        min_length=8,
        label='Password Baru',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
        })
    )
    password_baru2 = forms.CharField(
        label='Konfirmasi Password Baru',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
        })
    )

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_password_lama(self):
        password_lama = self.cleaned_data.get('password_lama')
        if not self.user.check_password(password_lama):
            raise forms.ValidationError('Password lama salah.')
        return password_lama

    def clean(self):
        cleaned_data = super().clean()
        password_baru1 = cleaned_data.get('password_baru1')
        password_baru2 = cleaned_data.get('password_baru2')

        if password_baru1 and password_baru2 and password_baru1 != password_baru2:
            self.add_error(
                'password_baru2',
                'Konfirmasi password tidak sama.'
            )

        return cleaned_data

    def save(self):
        self.user.set_password(
            self.cleaned_data['password_baru1']
        )
        self.user.save(update_fields=['password'])
        return self.user


class RegistrasiAnggotaForm(forms.Form):
    nim = forms.CharField(
        max_length=20,
        label='Username / NIM',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan username/NIM (lowercase, tanpa spasi)',
        })
    )
    nama_lengkap = forms.CharField(
        max_length=100,
        label='Nama Lengkap',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan nama lengkap',
        })
    )
    program_studi = forms.CharField(
        max_length=100,
        label='Program Studi',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan program studi',
        })
    )
    no_whatsapp = forms.CharField(
        max_length=20,
        label='Nomor WhatsApp',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contoh: 628123456789',
        })
    )
    alamat = forms.CharField(
        required=False,
        label='Alamat',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Masukkan alamat',
        })
    )
    password1 = forms.CharField(
        min_length=8,
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Minimal 8 karakter',
        })
    )
    password2 = forms.CharField(
        label='Konfirmasi Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ulangi password',
        })
    )

    def clean_nim(self):
        nim = self.cleaned_data['nim'].strip()

        if ' ' in nim:
            raise forms.ValidationError('NIM tidak boleh mengandung spasi.')

        if nim != nim.lower():
            raise forms.ValidationError('NIM harus menggunakan huruf kecil (lowercase).')

        anggota_existing = Anggota.objects.filter(
            nim__iexact=nim
        ).select_related('user').first()

        if anggota_existing:
            if anggota_existing.status in (
                Anggota.Status.DITOLAK,
                Anggota.Status.NONAKTIF,
            ):
                self.anggota_existing = anggota_existing
                return nim

            raise forms.ValidationError('NIM sudah terdaftar.')

        if User.objects.filter(username__iexact=nim).exists():
            raise forms.ValidationError('NIM sudah terdaftar.')

        return nim

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error(
                'password2',
                'Konfirmasi password tidak sama.'
            )

        return cleaned_data

    @transaction.atomic
    def save(self):
        anggota_existing = getattr(self, 'anggota_existing', None)

        if anggota_existing:
            user = anggota_existing.user
            user.set_password(self.cleaned_data['password1'])
            user.is_active = True

            group_anggota, _ = Group.objects.get_or_create(
                name='Anggota'
            )
            user.groups.add(group_anggota)

            user.save(update_fields=['password', 'is_active'])

            anggota_existing.nama_lengkap = self.cleaned_data['nama_lengkap']
            anggota_existing.program_studi = self.cleaned_data['program_studi']
            anggota_existing.no_whatsapp = self.cleaned_data['no_whatsapp']
            anggota_existing.alamat = self.cleaned_data['alamat']
            anggota_existing.status = Anggota.Status.AKTIF
            anggota_existing.save(update_fields=[
                'nama_lengkap', 'program_studi', 'no_whatsapp',
                'alamat', 'status',
            ])

            return anggota_existing

        user = User.objects.create_user(
            username=self.cleaned_data['nim'],
            password=self.cleaned_data['password1'],
            is_active=True
        )

        group_anggota, _ = Group.objects.get_or_create(
            name='Anggota'
        )
        user.groups.add(group_anggota)

        anggota = Anggota.objects.create(
            user=user,
            nim=self.cleaned_data['nim'],
            nama_lengkap=self.cleaned_data['nama_lengkap'],
            program_studi=self.cleaned_data['program_studi'],
            no_whatsapp=self.cleaned_data['no_whatsapp'],
            alamat=self.cleaned_data['alamat'],
            status=Anggota.Status.AKTIF
        )

        return anggota