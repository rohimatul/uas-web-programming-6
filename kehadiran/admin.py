from django.contrib import admin

from .models import Kehadiran


@admin.register(Kehadiran)
class KehadiranAdmin(admin.ModelAdmin):
    list_display = ['nama', 'jenis_pengunjung', 'instansi', 'waktu_masuk']
    list_filter = ['jenis_pengunjung', 'instansi', 'waktu_masuk']
    search_fields = ['nama', 'nim']
