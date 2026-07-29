from django.urls import path

from . import views

app_name = 'kehadiran'

urlpatterns = [
    path('kehadiran/', views.checkin, name='checkin'),
]
