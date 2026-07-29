from django.contrib import admin
from django.urls import include, path

from petugas.views import login_view, logout_view


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    path('', include('anggota.urls')),
    path('', include('petugas.urls')),
    path('', include('kepalaperpustakaan.urls')),
    path('', include('kehadiran.urls')),
]