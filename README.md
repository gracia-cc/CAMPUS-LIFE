# 🎓 CAMPUS-LIFE

**Aplikasi pendamping mahasiswa untuk mengelola kehidupan kampus dalam satu tempat.**

> Perpustakaan mini, jadwal kuliah, catatan kelas, dan kesehatan mahasiswa.

---

## ✨ Fitur Utama

### 1. 📚 Perpustakaan Mini
- Tambah buku + upload file PDF
- Baca PDF langsung di dalam aplikasi, tanpa buka aplikasi lain
- Pindah halaman pakai `◀ Sebelumnya` / `Berikutnya ▶` atau lompat ke halaman tertentu
- Progress baca otomatis, contoh baca sampai hal 2 dari 13 -> `15%`
- Kalau udah 100%, status otomatis jadi `Selesai`
- Rating bintang buat buku yang udah dibaca

### 2. 🗓️ Jadwal Kuliah
- Tambah / edit / hapus jadwal kuliah
- Filter per hari: Senin - Minggu / Hari Ini
- Status otomatis ngikutin jam sekarang:
    - `✅ Selesai` kalau jam selesai udah lewat
    - `🔵 SEDANG JALAN` kalau lagi jam kuliah
    - `⏳ Akan Datang` kalau belum mulai

### 3. 📝 Catatan Kelas (Notes)
- Tulis catatan materi kuliah
- Rich text: bold, highlight, tag
- Cari catatan pakai kolom pencarian
- Kategori: Pribadi, Kuliah, dll

### 4. ❤️ Kesehatan Mahasiswa
- Catat jam tidur, mood, dan air minum harian
- Checklist kebiasaan sehat
- Ringkasan harian & tips kesehatan
- Pengingat biar gak begadang terus

### 5. 🔐 Login & Akun
- Daftar akun & login per user
- Data tiap user terpisah, jadwal / buku / catatan kamu gak kecampur sama user lain

### 6. ⚙️ Settings & Musik
- Ganti musik latar, atur volume
- Atur notifikasi
- Logout

---

## 🛠️ Teknologi yang Dipakai

- **Python 3.14** - Bahasa utama
- **Tkinter** - GUI (bawaan Python)
- **SQLite3** - Database lokal `database.db`
- **Pillow (PIL)** - Tampil gambar & render PDF
- **PyMuPDF (fitz)** - Baca file PDF
- **Pygame** - Putar musik latar

Konsep yang dipakai:
- `class` & `OOP` - Tiap fitur jadi 1 class
- `Kondisi (if/elif/else)` - Validasi login, status jadwal, status baca
- `Perulangan (for)` - Tampilkan daftar buku, jadwal, catatan
- `Pengolahan File` - Upload & simpan PDF ke `assets/buku`
- `GUI` - Semua halaman pakai Tkinter