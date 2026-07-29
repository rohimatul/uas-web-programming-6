# SIMPEL

**Sistem Informasi Manajemen Perpustakaan Elektronik**

SIMPEL merupakan aplikasi manajemen perpustakaan berbasis Django yang mengintegrasikan pengelolaan anggota, buku, eksemplar, peminjaman daring, pengembalian, denda, pembayaran, absensi, dan laporan perpustakaan.

Anggota melakukan registrasi menggunakan NIM dan akun langsung aktif tanpa verifikasi Petugas.

## Anggota Kelompok

| Nama | NIM |
|---|---|
| Rohimatul Munibah | 2421400017 |
| Lailia Rohmatul Ula | 2421400049 |
| Fiska Febriyanti | 2421400103 |
| Yulia Pamilu Wati | 2421400085 |

## Pembagian Tugas

| Anggota | Pembagian Tugas |
|---|---|
| Rohimatul Munibah | Pengembangan utama aplikasi, perancangan database, autentikasi, pengelolaan buku, peminjaman, pengembalian, denda, absensi, laporan, tampilan, integrasi fitur, pengumpulan screenshot dan penyusunan lapoan. |
| Lailia Rohmatul Ula | Diskusi alur dan tampilan, validasi fitur, pengujian aplikasi, dan penyusunan laporan. |
| Fiska Febriyanti | Tidak terdapat kontribusi yang terdokumentasi. |
| Yulia Pamilu Wati | Tidak terdapat kontribusi yang terdokumentasi. |

## Fitur Aplikasi

### Anggota

- Registrasi menggunakan NIM/username.
- Login dan dashboard anggota.
- Pencarian katalog buku.
- Melihat ketersediaan dan lokasi rak.
- Peminjaman buku secara daring.
- Riwayat peminjaman dan denda.
- Pengelolaan profil dan password.
- Kartu anggota dengan barcode.
- Absensi kehadiran.

### Petugas

- Pengelolaan data anggota aktif.
- Pengelolaan kategori, penulis, penerbit, dan rak.
- Pengelolaan buku dan stok eksemplar.
- Pemantauan transaksi peminjaman.
- Pencatatan pengembalian dan kondisi buku.
- Pengelolaan denda dan pembayaran.
- Pemantauan absensi harian.

### Kepala Perpustakaan

- Dashboard dan statistik perpustakaan.
- Laporan buku dan stok.
- Laporan transaksi.
- Laporan kinerja Petugas.
- Laporan kehadiran.
- Pengelolaan kebijakan perpustakaan.
- Evaluasi Petugas.
- Pengelolaan riwayat jabatan.

### Tamu

- Mengisi absensi kunjungan tanpa memiliki akun.

## Teknologi

- Python
- Django 6.0.7
- SQLite
- HTML
- CSS
- JavaScript
- Bootstrap 5
- Bootstrap Icons
- Git dan GitHub

## Instalasi

Clone repository:

```bash
git clone https://github.com/rohimatul/uas-web-programming-6.git
```

Masuk ke folder proyek:

```bash
cd uas-web-programming-6
```

Buat virtual environment:

```bash
python -m venv env
```

Aktifkan virtual environment melalui Git Bash Windows:

```bash
source env/Scripts/activate
```

Instal seluruh dependensi:

```bash
python -m pip install -r requirements.txt
```

Jalankan migrasi database:

```bash
python manage.py migrate
```

Jika diperlukan, buat akun administrator:

```bash
python manage.py createsuperuser
```

## Menjalankan Aplikasi

Jalankan development server pada port 4000:

```bash
python manage.py runserver 4000
```

Buka aplikasi melalui browser:

```text
http://localhost:4000/
```
## Akun Pengujian

| Hak Akses | Username/NIM | Password |
|---|---|---|
| Anggota | `2421400017` | `rohi2803` |
| Petugas | `anita` | `H!hs@vVhU2aW%` |
| Kepala Perpustakaan | `Fahri` | `%JfL2wQX3qh5!` |

Halaman absensi anggota dan tamu:

<<<<<<< HEAD
```text
http://localhost:4000/kehadiran/
```

Halaman Django Admin:

```text
http://localhost:4000/admin/
```

## Akun Pengujian

| Hak Akses | Username | Password |
|---|---|---|
| Anggota | 2421400017 | `rohi2803` |
| Petugas | anita | `H!hs@vVhU2aW%` |
| Kepala Perpustakaan | fahri | `%JfL2wQX3qh5!` |

Password akun tidak dapat dilihat dari database karena disimpan dalam bentuk terenkripsi. Jika lupa, password dapat diatur ulang menggunakan:

```bash
python manage.py changepassword 2421400017
python manage.py changepassword anita
python manage.py changepassword fahri
```

## Repository

Repository GitHub Public:

[https://github.com/rohimatul/uas-web-programming-6](https://github.com/rohimatul/uas-web-programming-6)
=======
| Nama | NIM |
|---|---|
|Rohimatul Munibah|2421400017|
|Lailia Rohmatul Ula|2421400049|
|Fiska Febriyanti|2421400103|
|Yulia Pamilu Wati|2421400085|
>>>>>>> ce378774622ead87cef0e309470c668114c302ab

## Mata Kuliah

UAS Web Programming — Kelas A
