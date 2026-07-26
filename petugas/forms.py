from django import forms


class LoginForm(forms.Form):
    username = forms.CharField(
        label='Username / NIM',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan username atau NIM',
            'autofocusocus': True,
        })
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Masukkan password',
        })
    )