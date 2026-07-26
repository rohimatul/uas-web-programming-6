from django.contrib import admin

from .models import Anggota


@admin.register(Anggota)
class AnggotaAdmin(admin.ModelAdmin):
    list_display = (
        'nim',
        'nama_lengkap',
        'program_studi',
        'no_whatsapp',
        'status',
        'tanggal_daftar',
    )
    search_fields = ('nim', 'nama_lengkap')
    list_filter = ('status', 'program_studi')
    readonly_fields = (
        'tanggal_daftar',
        'tanggal_diperbarui',
    )