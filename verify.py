import django, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'simpel.settings')
django.setup()

from anggota.views_katalog import katalog_buku, detail_katalog_buku, pinjam_buku
print('anggota views: OK')

from petugas.views_transaksi import daftar_peminjaman, detail_peminjaman
print('petugas views: OK')

from django.urls import reverse
url = reverse('anggota:pinjam_buku', kwargs={'buku_id': 1})
print(f'URL anggota:pinjam_buku: {url}')
print('All OK!')
