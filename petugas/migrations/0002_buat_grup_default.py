from django.db import migrations


NAMA_GRUP = [
    'Anggota',
    'Petugas',
    'Kepala Perpustakaan',
]


def buat_grup(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    for nama in NAMA_GRUP:
        Group.objects.get_or_create(name=nama)


def hapus_grup(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=NAMA_GRUP).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('petugas', '0001_initial'),
        ('auth', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(buat_grup, hapus_grup),
    ]
