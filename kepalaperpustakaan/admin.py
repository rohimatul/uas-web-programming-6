from django.contrib import admin

from .models import (
    EvaluasiPetugas,
    KepalaPerpustakaan,
    KebijakanPerpustakaan,
    RiwayatJabatan,
)


admin.site.register([
    KepalaPerpustakaan,
    RiwayatJabatan,
    KebijakanPerpustakaan,
    EvaluasiPetugas,
])