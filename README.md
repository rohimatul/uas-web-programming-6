# SIMPEL

**Sistem Informasi Manajemen Perpustakaan Elektronik**

SIMPEL adalah aplikasi manajemen perpustakaan berbasis Django yang membantu pengelolaan anggota, buku, peminjaman, pengembalian, denda, dan laporan perpustakaan.

## Hak Akses

Aplikasi memiliki tiga hak akses:

1. **Anggota**
   - Registrasi menggunakan NIM.
   - Melihat dan mencari katalog buku.
   - Melihat ketersediaan serta lokasi buku.
   - Melihat riwayat peminjaman dan denda.
   - Mengelola profil.

2. **Petugas**
   - Memverifikasi akun anggota.
   - Mengelola data buku dan stok eksemplar.
   - Mencatat peminjaman dan pengembalian.
   - Mengelola denda dan pembayaran.

3. **Kepala Perpustakaan**
   - Melihat statistik perpustakaan.
   - Melihat laporan buku dan transaksi.
   - Melihat kinerja Petugas.
   - Mengelola kebijakan dan riwayat jabatan.

## Teknologi

- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript
- Git dan GitHub

## Instalasi

Clone repository:

```bash
git clone https://github.com/rohimatul/uas-web-programming-6.git
```

Masuk ke folder project:

```bash
cd uas-web-programming-6
```

Buat virtual environment:

```bash
python -m venv env
```

Aktifkan virtual environment melalui Windows Git Bash:

```bash
source env/Scripts/activate
```

Instal dependensi:

```bash
python -m pip install -r requirements.txt
```

Jalankan migrasi:

```bash
python manage.py migrate
```

Jalankan aplikasi:

```bash
python manage.py runserver 4000
```

Buka aplikasi melalui:

```text
http://localhost:4000/
```
## Akun Pengujian

| Hak Akses | Username/NIM | Password |
|---|---|---|
| Anggota | `2421400017` | `rohi2803` |
| Petugas | `anita` | `H!hs@vVhU2aW%` |
| Kepala Perpustakaan | `Fahri` | `%JfL2wQX3qh5!` |

## Anggota Kelompok

| Nama | NIM |
|---|---|
|Rohimatul Munibah|2421400017|
|Lailia Rohmatul Ula|2421400049|
|Fiska Febriyanti|2421400103|
|Yulia Pamilu Wati|2421400085|

## Mata Kuliah

UAS Web Programming — Kelas A
