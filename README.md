
# 🎓 CAMPUS-LIFE

<img width="2240" height="1120" alt="CAMPUS-LIFE Banner" src="https://github.com/user-attachments/assets/84a53ca5-9562-4e0c-94b5-a1c789752186" />

Sistem pendamping mahasiswa berbasis Python dan tkinter. Sistem membantu pengelolaan kehidupan kampus dalam satu tempat: jadwal kuliah, presensi, perpustakaan mini, catatan kelas, kesehatan harian, dan musik pengiring belajar.

Proyek Akhir UAS Pemrograman Dasar 2026.

## ✨ Fitur Utama

- **Beranda / Dashboard** - Ringkasan jadwal hari ini, musik, dan aktivitas terbaru
- **Jadwal Kuliah** - Tambah, edit, hapus jadwal kuliah (mata kuliah, SKS, kelas, ruangan, hari, jam, dosen)
- **Presensi** - Catat kehadiran per mata kuliah per tanggal (Hadir / Izin / Sakit / Alpa)
- **Perpustakaan** - Simpan buku / PDF, cover, rating, progress baca, dan catatan
- **Catatan (Notes)** - Catatan kelas dengan pencarian dan tanggal
- **Kesehatan (Health)** - Catat mood, jam tidur, air minum, olahraga, dan catatan harian
- **Musik** - Putar musik pengiring belajar (`Mood booster`, `Positive Mindset`)
- **Pengaturan (Settings)** - Ganti tema, musik, dan profil
- **Login / Signup** - Akun per pengguna, data tersimpan per username
- **Penyimpanan data permanen** - Semua data tersimpan di `database.db` dan bisa dibuka lagi

## 🎨 UI/UX Aplikasi

**UI (Tampilan):**
- Header **Navy** (biru tua) yang konsisten di semua halaman
- Navigasi **sidebar di kiri**, konten di kanan, tanpa membuka jendela baru
- Setiap menu memiliki **warna tombol yang berbeda** agar mudah dibedakan sekilas
- Data ditampilkan dalam bentuk **card**, bukan tabel kaku, seperti jadwal, buku, dan catatan
- Hierarki font jelas: judul besar untuk nama mata kuliah / judul buku, teks kecil untuk detail (dosen, jam, ruangan)

**UX (Pengalaman Pengguna):**
- Alur sederhana: **Login -> Beranda** langsung melihat jadwal hari ini dan musik
- Semua aksi dalam **1 klik**: tambah jadwal, tambah buku, tambah catatan lewat pop-up form, langsung muncul di list tanpa refresh
- Presensi cepat: pilih mata kuliah -> pilih tanggal -> pilih Hadir / Izin / Sakit / Alpa
- Perpustakaan terasa seperti rak buku: upload PDF + cover, ada progress baca dan rating bintang
- Musik pengiring belajar bisa diputar dari Beranda sambil mengerjakan tugas
- Data tersimpan **per akun**, jadi jadwal, buku, dan catatan tiap user tidak tercampur

## 🚀 Cara Menjalankan

Kebutuhan: Python 3.10 atau lebih baru.

git clone https://github.com/gracia-cc/CAMPUS-LIFE.git
cd CAMPUS-LIFE
python main.py
Di macOS/Linux, jika `python` tidak dikenali, pakai `python3 main.py`.

Catatan platform:

- *Windows:* tkinter sudah ikut terinstal bersama Python dari python.org (pastikan opsi tcl/tk tidak dicentang off saat instalasi).
- *Linux:* jika muncul `No module named 'tkinter'`, jalankan `sudo apt install python3-tk`.
- *macOS:* gunakan Python dari python.org atau Homebrew (`brew install python-tk`).

Folder `assets/` dibuat otomatis saat program pertama kali dijalankan dan file `database.db` dibuat otomatis saat pertama kali dibuka.

## 🧪 Pengujian
python -m py_compile main.py database.py jadwal.py perpustakaan.py notespage.py health.py dashboard.py settings.py login.py signup.py

## 📁 Struktur Proyek

<pre>
CAMPUS-LIFE/
├── main.py          # Jendela utama, navigasi antar halaman
├── database.py      # init_db: users, jadwal_kuliah, presensi, notes, perpustakaan, health_daily
├── jadwal.py        # Jadwal Kuliah + Presensi
├── perpustakaan.py  # Perpustakaan mini (buku, cover, PDF, progress)
├── notespage.py     # Catatan kelas
├── health.py        # Kesehatan harian
├── dashboard.py     # Beranda / Dashboard
├── settings.py      # Pengaturan, tema, musik
├── login.py         # Halaman Login
├── signup.py        # Halaman Daftar
├── notification.py  # Notifikasi
├── database.db      # Database utama (dibuat otomatis)
└── assets/
    ├── buku/        # File PDF buku yang di-upload
    └── music/       # File musik (Mood booster, Positive Mindset)
</pre>

    
## 🔄 Alur Program

<pre>
MULAI
  ↓
Login / Signup
  ↓ cek tabel users di database.db
  ↓ kalau salah, balik lagi ke Login
Beranda / Dashboard
  ↓ liat jadwal hari ini + musik
Pilih Menu
  ├── Jadwal Kuliah + Presensi
  ├── Perpustakaan (buku, PDF, rating, progress)
  ├── Notes (catatan kelas)
  ├── Health (mood, tidur, air)
  └── Settings (tema, musik, profil)
  ↓
Simpan ke database.db
  (jadwal_kuliah, presensi, notes, perpustakaan, health_daily)
  ↓
Kembali ke Beranda?
  ├── Ya -> balik ke Beranda
  └── Logout -> SELESAI
</pre>
  
## 👥 Kelompok 3 - CAMPUS-LIFE
| Nama | NIM |
| --- | --- | 
| Ingat Dev Gracia Ndraha | 26031554059 | 
| Kayla Shafana Putri | 26031554092 | 
| Naylatus Sa'adah | 26031554152 |

**Dosen pengampu:**
- Dr. Atik Wintarti, M.Kom.
- Sabrina Amalialevi, S.Kom., M.Kom.


*Dosen pengampu:*
- Dr. Atik Wintarti, M.Kom.
- Sabrina Amalialevi, S.Kom., M.Kom.
