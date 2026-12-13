import tkinter as tk
import sqlite3
import os
import calendar
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

JADWAL_AWAL = [
    ("PD_SENIN", "Pemrograman Dasar", 3, "semester 1", "E2.01.04", "Senin", "13:00", "15:30"),
    ("PD_KAMIS", "Pemrograman Dasar", 3, "semester 1", "E2.01.04", "Kamis", "13:00", "14:40"),
    ("MD_SEL", "Matematika Diskrit", 3, "semester 1", "E2.01.02", "Selasa", "07:00", "09:30"),
    ("AKSO_JUMAT", "Arsitektur Komputer dan Sistem Operasi", 3, "semester 1", "E2.01.09", "Jumat", "07:00", "09:30"),
    ("AM_RABU", "Aljabar Matriks", 3, "semester 1", "E2.01.08", "Rabu", "13:00", "15:30"),
    ("MTK_KAMIS", "Matematika Dasar", 3, "semester 1", "E2.01.06", "Kamis", "15:30", "18:00"),
    ("ING_SEL", "Bahasa Inggris", 2, "semester 1", "VIRTUAL", "Selasa", "14:40", "16:10"),
    ("AGAMA_SENIN", "Agama Islam", 2, "semester 1", "VIRTUAL", "Senin", "16:20", "18:00"),
]

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

WARNA_MATKUL = {
    "Pemrograman Dasar": "#DBEAFE",
    "Matematika Diskrit": "#FEF3C7",
    "Arsitektur Komputer dan Sistem Operasi": "#FCE7F3",
    "Aljabar Matriks": "#DCFCE7",
    "Matematika Dasar": "#E0E7FF",
    "Bahasa Inggris": "#FFEDD5",
    "Agama Islam": "#D1FAE5"
}


def koneksi_database():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")
    return sqlite3.connect(path)


def buat_tabel():
    conn = koneksi_database()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tugas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            nama_tugas TEXT,
            mata_kuliah TEXT,
            deadline TEXT,
            selesai INTEGER DEFAULT 0
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jadwal_kuliah (
            id_jadwal TEXT,
            username TEXT,
            mata_kuliah TEXT,
            sks INTEGER,
            semester TEXT,
            ruangan TEXT,
            hari TEXT,
            jam_mulai TEXT,
            jam_selesai TEXT,
            PRIMARY KEY (id_jadwal, username)
        )
    """)
    kolom = {
        row[1] for row in conn.execute("PRAGMA table_info(jadwal_kuliah)")
    }

    if "kelas" in kolom and "semester" not in kolom:
        conn.execute(
            "ALTER TABLE jadwal_kuliah RENAME COLUMN kelas TO semester"
        )

    conn.execute("""
    UPDATE jadwal_kuliah
    SET semester = 'semester 1'
    WHERE semester = '2026' OR semester = '2026C'
""")
    conn.commit()
    conn.close()


class TodoPage(tk.Frame):
    def __init__(self, master, username, on_back=None, notifikasi_aktif=True):
        super().__init__(master, bg="#F4F7FC")
        self.username = username
        self.on_back = on_back
        self.notifikasi_aktif = notifikasi_aktif
        self.after_jam = None
        self.after_notifikasi = None
        self.popup_jadwal = None
        self.popup_tugas = None
        self.popup_tugas_tanggal = None
        self.toast_aktif = None
        self.jadwal_terpilih_id = None
        self.peta_tugas_row = {}
        self.daftar_matkul = []
        self.sudah_diberi_notifikasi = set()

        buat_tabel()
        self.siapkan_jadwal_awal()

        now = datetime.now()
        self.bulan_kalender = now.month
        self.tahun_kalender = now.year
        self.tanggal_terpilih = now.strftime("%Y-%m-%d")
        self.tampilkan_selesai_var = tk.BooleanVar(value=False)

        self.buat_tampilan()
        self.tampilkan_jadwal()
        self.tampilkan_tugas()
        self.tampilkan_kalender()
        self.perbarui_jam()

        self.bind("<Destroy>", self.bersihkan_timer)
        self.after_notifikasi = self.after(1200, self.cek_notifikasi)

    def bersihkan_timer(self, event=None):
        if event is not None and event.widget is not self:
            return

        for timer in (self.after_jam, self.after_notifikasi):
            if timer:
                try:
                    self.after_cancel(timer)
                except tk.TclError:
                    pass

        if self.toast_aktif and self.toast_aktif.winfo_exists():
            try:
                self.toast_aktif.destroy()
            except tk.TclError:
                pass

    def siapkan_jadwal_awal(self):
        conn = koneksi_database()
        jumlah = conn.execute("SELECT COUNT(*) FROM jadwal_kuliah WHERE username=?", (self.username,)).fetchone()[0]

        if jumlah == 0:
            for jadwal in JADWAL_AWAL:
                conn.execute("INSERT OR IGNORE INTO jadwal_kuliah VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (jadwal[0], self.username, *jadwal[1:]))
            conn.commit()

        conn.close()

    def kembali(self):
        if self.on_back:
            self.on_back()
        else:
            self.destroy()

    def buat_tampilan(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#DCEAE2", foreground="#173F3C", relief="flat")
        style.configure("Treeview", font=("Arial", 10), rowheight=35, background="#FFFEFA", foreground="#263C39", fieldbackground="#FFFEFA", borderwidth=0)
        style.map("Treeview", background=[("selected", "#C6DDD1")], foreground=[("selected", "#173F3C")])

        self.configure(bg="#F7F5EF")

        # ================= HEADER =================
        header = tk.Frame(self, bg="white", height=82)
        header.pack(fill="x")
        header.pack_propagate(False)

        logo = tk.Frame(header, bg="#FFFEFA")
        logo.pack(side="left", padx=(18, 12))

        tk.Label(logo, text="🎓", font=("Arial", 29, "bold"), bg="#28736B", fg="#FFFEFA").pack(side="left", padx=(0, 8))
        tk.Label(logo, text="CAMPUS LIFE", font=("Arial", 11, "bold"), bg="#FFFEFA", fg="#173F3C", justify="left").pack(side="left")

        tk.Frame(header, bg="#D9E2DA", width=2, height=48).pack(side="left", padx=12)

        judul = tk.Frame(header, bg="#FFFEFA")
        judul.pack(side="left", fill="y", pady=12)

        tk.Label(judul, text="☑  To-Do & Jadwal Kuliah", font=("Arial", 17, "bold"), bg="#FFFEFA", fg="#173F3C").pack(anchor="w")
        tk.Label(judul, text="Atur tugasmu, kelola jadwalmu, raih prestasimu! ✨", font=("Arial", 9), bg="#FFFEFA", fg="#71827B").pack(anchor="w", pady=(2, 0))

        self.label_ringkasan = tk.Label(header, text="", font=("Arial", 9, "bold"), bg="#E5F0E8", fg="#28736B", padx=15, pady=10)
        self.label_ringkasan.pack(side="right", padx=18)

        tk.Button(header, text="← Kembali", command=self.kembali, bg="#E8F0E9", fg="#28736B", relief="flat", font=("Arial", 9, "bold"), padx=10, pady=7, cursor="hand2").pack(side="right", padx=(0, 10))

        self.banner_notif = tk.Frame(self, bg="#FFF0D9", highlightbackground="#F2C77C", highlightthickness=1)
        self.label_banner_notif = tk.Label(self.banner_notif, text="", bg="#FFF0D9", fg="#986019", font=("Arial", 10, "bold"), anchor="w", justify="left")
        self.label_banner_notif.pack(side="left", fill="x", expand=True, padx=14, pady=8)
        tk.Button(self.banner_notif, text="✕", command=lambda: self.banner_notif.pack_forget(), bg="#FFF0D9", fg="#986019", relief="flat", font=("Arial", 10, "bold"), cursor="hand2").pack(side="right", padx=10)

        self.wadah = tk.Frame(self, bg="#F7F5EF")
        self.wadah.pack(fill="both", expand=True)

        self.canvas_scroll = tk.Canvas(self.wadah, bg="#F7F5EF", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.wadah, orient="vertical", command=self.canvas_scroll.yview)
        self.canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas_scroll.pack(side="left", fill="both", expand=True)

        self.frame_scroll = tk.Frame(self.canvas_scroll, bg="#F7F5EF")
        self.window_scroll = self.canvas_scroll.create_window((0, 0), window=self.frame_scroll, anchor="nw")

        self.frame_scroll.bind("<Configure>", lambda event: self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all")))
        self.canvas_scroll.bind("<Configure>", lambda event: self.canvas_scroll.itemconfigure(self.window_scroll, width=event.width))

        # ================= TOP CARDS =================
        hero = tk.Frame(self.frame_scroll, bg="#F7F5EF")
        hero.pack(fill="x", padx=14, pady=14)

        kiri = tk.Frame(hero, bg="#28736B", highlightbackground="#DADFD7", highlightthickness=1)
        kiri.pack(side="left", fill="both", expand=True, padx=4)

        tk.Label(kiri, text="◷  WAKTU SEKARANG", bg="#28736B", fg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=17, pady=(16, 8))

        self.label_jam = tk.Label(kiri, text="00:00:00", bg="#28736B", fg="white", font=("Arial", 31, "bold"))
        self.label_jam.pack(anchor="w", padx=17)

        self.label_tanggal = tk.Label(kiri, text="", bg="#28736B", fg="#E1F2E8", font=("Arial", 9))
        self.label_tanggal.pack(anchor="w", padx=17, pady=(4, 13))

        self.frame_tugas_hari_ini = tk.Frame(kiri, bg="#E5F0E8")
        self.frame_tugas_hari_ini.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(self.frame_tugas_hari_ini, text="🔥 Tugas Hari Ini", bg="#E5F0E8", fg="#28736B", font=("Arial", 9, "bold")).pack(anchor="w", padx=9, pady=(6, 2))

        self.label_tugas_hari_ini = tk.Label(self.frame_tugas_hari_ini, text="", bg="#E5F0E8", fg="#365B50", font=("Arial", 8), anchor="w", justify="left", wraplength=210)
        self.label_tugas_hari_ini.pack(anchor="w", padx=9, pady=(0, 6))

        # PROGRESS CARD
        progress = tk.Frame(hero, bg="white", highlightbackground="#DADFD7", highlightthickness=1)
        progress.pack(side="left", fill="both", expand=True, padx=4)

        tk.Label(progress, text="▥  PROGRESS TUGAS", bg="white", fg="#28736B", font=("Arial", 10, "bold")).pack(anchor="w", padx=16, pady=(19, 12))

        self.label_progress_persen = tk.Label(progress, text="0%", bg="white", fg="#205D55", font=("Arial", 32, "bold"))
        self.label_progress_persen.pack(anchor="w", padx=16)

        bar_background = tk.Frame(progress, bg="#E5E9E4", height=14)
        bar_background.pack(fill="x", padx=16, pady=13)
        bar_background.pack_propagate(False)

        self.bar_progress = tk.Frame(bar_background, bg="#398C78")
        self.bar_progress.place(relx=0, rely=0, relheight=1, relwidth=0)

        self.label_progress = tk.Label(progress, text="0 dari 0 tugas selesai", bg="white", fg="#64766D", font=("Arial", 9))
        self.label_progress.pack(anchor="w", padx=16, pady=(0, 20))

        # CALENDAR CARD
        kalender = tk.Frame(hero, bg="white", highlightbackground="#DADFD7", highlightthickness=1)
        kalender.pack(side="left", fill="both", expand=True, padx=4)

        tk.Label(kalender, text="▦  KALENDER", bg="white", fg="#28736B", font=("Arial", 10, "bold")).pack(anchor="w", padx=12, pady=(13, 6))

        navigasi = tk.Frame(kalender, bg="white")
        navigasi.pack(fill="x", padx=9)

        tk.Button(navigasi, text="‹", command=self.bulan_sebelumnya, bg="#E8F0E9", fg="#28736B", relief="flat", font=("Arial", 12, "bold"), width=2, cursor="hand2").pack(side="left")

        self.label_bulan = tk.Label(navigasi, text="", bg="white", fg="#173F3C", font=("Arial", 10, "bold"))
        self.label_bulan.pack(side="left", expand=True)

        tk.Button(navigasi, text="›", command=self.bulan_berikutnya, bg="#E8F0E9", fg="#28736B", relief="flat", font=("Arial", 12, "bold"), width=2, cursor="hand2").pack(side="left")
        tk.Button(kalender, text="Hari Ini", command=self.lompat_hari_ini, bg="#E5F0E8", fg="#28736B", relief="flat", font=("Arial", 8, "bold"), cursor="hand2").pack(anchor="e", padx=10, pady=(5, 0))

        self.frame_kalender = tk.Frame(kalender, bg="white")
        self.frame_kalender.pack(padx=7, pady=(3, 13))

        # DEADLINE AND CLASS CARDS
        kanan = tk.Frame(hero, bg="white", highlightbackground="#DADFD7", highlightthickness=1)
        kanan.pack(side="left", fill="both", expand=True, padx=4)

        tk.Label(kanan, text="♟  DEADLINE TERDEKAT", bg="white", fg="#B85B52", font=("Arial", 10, "bold")).pack(anchor="w", padx=12, pady=(13, 7))

        self.label_deadline_terdekat = tk.Label(kanan, text="Tidak ada tugas aktif.", bg="#FCEAE5", fg="#714D43", font=("Arial", 9), justify="left", anchor="w", padx=10, pady=9, wraplength=210)
        self.label_deadline_terdekat.pack(fill="x", padx=9)

        tk.Frame(kanan, bg="#E8E5DB", height=1).pack(fill="x", padx=10, pady=8)
        tk.Label(kanan, text="▣  JADWAL BESOK", bg="white", fg="#28736B", font=("Arial", 10, "bold")).pack(anchor="w", padx=12, pady=(0, 6))

        self.label_jadwal_besok = tk.Label(kanan, text="Tidak ada kuliah besok.", bg="#E8F0E9", fg="#365B50", font=("Arial", 9), justify="left", anchor="w", padx=10, pady=8, wraplength=210)
        self.label_jadwal_besok.pack(fill="x", padx=9)

        self.frame_hari_ini = tk.Frame(kanan, bg="#FFF2D9")
        self.frame_hari_ini.pack(fill="x", padx=9, pady=9)

        tk.Label(self.frame_hari_ini, text="📚 Kuliah Hari Ini", bg="#FFF2D9", fg="#916B2E", font=("Arial", 9, "bold")).pack(anchor="w", padx=9, pady=(6, 2))

        self.label_hari_ini = tk.Label(self.frame_hari_ini, text="", bg="#FFF2D9", fg="#6E5B3E", font=("Arial", 8), anchor="w", justify="left", wraplength=210)
        self.label_hari_ini.pack(anchor="w", padx=9, pady=(0, 6))

        # ================= TASK TABLE =================
        konten = tk.Frame(self.frame_scroll, bg="#F7F5EF")
        konten.pack(fill="both", expand=True, padx=18, pady=(0, 15))

        panel_tugas = tk.Frame(konten, bg="white", highlightbackground="#DADFD7", highlightthickness=1)
        panel_tugas.pack(fill="x", pady=(0, 14))

        toolbar_tugas = tk.Frame(panel_tugas, bg="#28736B")
        toolbar_tugas.pack(fill="x")

        tk.Label(toolbar_tugas, text="☑  TO-DO LIST", bg="#28736B", fg="white", font=("Arial", 12, "bold")).pack(side="left", padx=15, pady=11)

        for teks, fungsi, warna, warna_teks in [
            ("＋ Tambah Tugas", self.buka_popup_tambah_tugas, "#205D55", "white"),
            ("✓ Selesaikan", self.selesaikan_tugas_terpilih, "#D6EBDD", "#365B50"),
            ("▤ Hapus", self.hapus_tugas, "#F8DDDA", "#8F4540")
        ]:
            tk.Button(toolbar_tugas, text=teks, command=fungsi, bg=warna, fg=warna_teks, relief="flat", font=("Arial", 9, "bold"), padx=10, pady=7, cursor="hand2").pack(side="left", padx=4, pady=6)

        tk.Checkbutton(toolbar_tugas, text="Tampilkan yang selesai", variable=self.tampilkan_selesai_var, command=self.tampilkan_tugas, bg="#28736B", fg="white", activebackground="#28736B", activeforeground="white", selectcolor="#205D55", font=("Arial", 8)).pack(side="right", padx=10)

        tk.Label(panel_tugas, text="Pilih tugas, lalu gunakan tombol aksi atau klik dua kali untuk mengubah status.", bg="white", fg="#84918A", font=("Arial", 8)).pack(anchor="w", padx=13, pady=(10, 5))

        self.tabel_tugas = ttk.Treeview(panel_tugas, columns=("nama", "matkul", "deadline", "status"), show="headings", height=7)

        kolom_tugas = [
            ("nama", "Nama Tugas", 260, "w"),
            ("matkul", "Mata Kuliah", 230, "w"),
            ("deadline", "Deadline", 160, "center"),
            ("status", "Status & Sisa Waktu", 270, "w")
        ]

        for kolom, judul, lebar, posisi in kolom_tugas:
            self.tabel_tugas.heading(kolom, text=judul)
            self.tabel_tugas.column(kolom, width=lebar, anchor=posisi)

        self.tabel_tugas.pack(fill="x", padx=12, pady=(0, 13))
        self.tabel_tugas.bind("<Double-1>", self.double_klik_tugas)

        # ================= CLASS SCHEDULE TABLE =================
        panel_jadwal = tk.Frame(konten, bg="white", highlightbackground="#DADFD7", highlightthickness=1)
        panel_jadwal.pack(fill="both", expand=True)

        toolbar_jadwal = tk.Frame(panel_jadwal, bg="#28736B")
        toolbar_jadwal.pack(fill="x")

        tk.Label(toolbar_jadwal, text="▦  JADWAL KULIAH", bg="#28736B", fg="white", font=("Arial", 12, "bold")).pack(side="left", padx=15, pady=11)

        tk.Button(toolbar_jadwal, text="✎ Edit Jadwal", command=self.buka_popup_jadwal, bg="#F4F0E5", fg="#28736B", relief="flat", font=("Arial", 9, "bold"), padx=13, pady=7, cursor="hand2").pack(side="right", padx=10, pady=6)

        tk.Label(panel_jadwal, text="Pilih salah satu jadwal untuk melihat atau mengubah informasi kuliah.", bg="white", fg="#84918A", font=("Arial", 8)).pack(anchor="w", padx=13, pady=(10, 6))

        self.tabel_jadwal = ttk.Treeview(panel_jadwal, columns=("matkul", "sks", "semester", "ruangan", "hari", "waktu"), show="headings", height=8)

        kolom_jadwal = [
            ("matkul", "Mata Kuliah", 290, "w"),
            ("sks", "SKS", 55, "center"),
            ("semester", "semester", 85, "center"),
            ("ruangan", "Ruangan", 110, "center"),
            ("hari", "Hari", 100, "center"),
            ("waktu", "Jam Kuliah", 150, "center")
        ]

        for kolom, judul, lebar, posisi in kolom_jadwal:
            self.tabel_jadwal.heading(kolom, text=judul)
            self.tabel_jadwal.column(kolom, width=lebar, anchor=posisi)

        self.tabel_jadwal.pack(fill="both", expand=True, padx=12, pady=(0, 7))
        self.tabel_jadwal.bind("<<TreeviewSelect>>", self.pilih_jadwal)
        self.tabel_jadwal.bind("<Double-1>", lambda event: self.buka_popup_jadwal())

        self.label_pesan_jadwal = tk.Label(panel_jadwal, text="Pilih salah satu baris jadwal untuk mengedit.", bg="white", fg="#71827B", font=("Arial", 9))
        self.label_pesan_jadwal.pack(anchor="w", padx=13, pady=(0, 11))

    def perbarui_jam(self):
        if not self.winfo_exists():
            return

        now = datetime.now()
        self.label_jam.config(text=now.strftime("%H:%M:%S"))
        self.label_tanggal.config(text=f"{HARI[now.weekday()]}, {now.day} {BULAN[now.month - 1]} {now.year}")

        if now.second == 0:
            self.tampilkan_tugas()

        self.after_jam = self.after(1000, self.perbarui_jam)

    def ambil_tanggal_bertugas(self):
        conn = koneksi_database()
        rows = conn.execute("SELECT deadline FROM tugas WHERE username=?", (self.username,)).fetchall()
        conn.close()

        hasil = {}
        now = datetime.now()

        for (deadline,) in rows:
            try:
                waktu = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
            except ValueError:
                continue

            tanggal = waktu.strftime("%Y-%m-%d")

            if waktu < now:
                hasil[tanggal] = "terlambat"
            elif waktu - now <= timedelta(days=2):
                hasil[tanggal] = "dekat"
            elif waktu - now <= timedelta(days=5):
                hasil[tanggal] = "segera"

        return hasil

    def tampilkan_kalender(self):
        for widget in self.frame_kalender.winfo_children():
            widget.destroy()

        self.label_bulan.config(text=f"{BULAN[self.bulan_kalender - 1]} {self.tahun_kalender}")
        nama_hari = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

        for kolom, nama in enumerate(nama_hari):
            tk.Label(self.frame_kalender, text=nama, bg="white", fg="#DC2626" if kolom == 6 else "#475569", font=("Arial", 8, "bold"), width=5).grid(row=0, column=kolom, padx=1, pady=2)

        today = datetime.now().strftime("%Y-%m-%d")
        peta = self.ambil_tanggal_bertugas()

        for baris, minggu in enumerate(calendar.monthcalendar(self.tahun_kalender, self.bulan_kalender), start=1):
            for kolom, tanggal in enumerate(minggu):
                if tanggal == 0:
                    continue

                tanggal_lengkap = f"{self.tahun_kalender:04d}-{self.bulan_kalender:02d}-{tanggal:02d}"
                status = peta.get(tanggal_lengkap)

                if tanggal_lengkap == self.tanggal_terpilih:
                    bg, fg = "#28736B", "white"
                elif tanggal_lengkap == today:
                    bg, fg = "#28736B", "white"
                elif status == "terlambat":
                    bg, fg = "#FEE2E2", "#B91C1C"
                elif status == "dekat":
                    bg, fg = "#FEE2E2", "#B91C1C"
                elif status == "segera":
                    bg, fg = "#FEF3C7", "#B45309"
                else:
                    bg = "#F8FAFC"
                    fg = "#DC2626" if kolom == 6 else "#1E293B"

                tebal = tanggal_lengkap in (today, self.tanggal_terpilih) or status
                tk.Button(self.frame_kalender, text=f"{tanggal}•" if status else str(tanggal), width=5, bg=bg, fg=fg, relief="flat", font=("Arial", 8, "bold" if tebal else "normal"), cursor="hand2", command=lambda tanggal=tanggal_lengkap: self.pilih_tanggal_kalender(tanggal)).grid(row=baris, column=kolom, padx=1, pady=1)

    def pilih_tanggal_kalender(self, tanggal):
        self.tanggal_terpilih = tanggal
        self.tampilkan_kalender()
        self.tampilkan_tugas_tanggal(tanggal)

    def lompat_hari_ini(self):
        now = datetime.now()
        self.bulan_kalender = now.month
        self.tahun_kalender = now.year
        self.pilih_tanggal_kalender(now.strftime("%Y-%m-%d"))

    def bulan_sebelumnya(self):
        if self.bulan_kalender == 1:
            self.bulan_kalender = 12
            self.tahun_kalender -= 1
        else:
            self.bulan_kalender -= 1
        self.tampilkan_kalender()

    def bulan_berikutnya(self):
        if self.bulan_kalender == 12:
            self.bulan_kalender = 1
            self.tahun_kalender += 1
        else:
            self.bulan_kalender += 1
        self.tampilkan_kalender()

    def tampilkan_tugas_tanggal(self, tanggal):
        conn = koneksi_database()
        rows = conn.execute("""
            SELECT nama_tugas, mata_kuliah, deadline, COALESCE(selesai, 0)
            FROM tugas
            WHERE username=? AND substr(deadline, 1, 10) = ?
            ORDER BY deadline
        """, (self.username, tanggal)).fetchall()
        conn.close()

        if self.popup_tugas_tanggal and self.popup_tugas_tanggal.winfo_exists():
            self.popup_tugas_tanggal.destroy()

        popup = tk.Toplevel(self)
        self.popup_tugas_tanggal = popup
        popup.title(f"Tugas - {tanggal}")
        popup.configure(bg="white")
        popup.resizable(False, False)
        popup.transient(self.winfo_toplevel())
        popup.grab_set()

        lebar, tinggi = 580, 390
        popup.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - lebar) // 2
        y = self.winfo_rooty() + (self.winfo_height() - tinggi) // 2
        popup.geometry(f"{lebar}x{tinggi}+{max(0, x)}+{max(0, y)}")

        header = tk.Frame(popup, bg="#28736B")
        header.pack(fill="x")
        tk.Label(header, text=f"📋  Tugas pada {tanggal}", bg="#28736B", fg="white", font=("Arial", 13, "bold"), padx=18, pady=12).pack(anchor="w")

        isi = tk.Frame(popup, bg="white", padx=14, pady=12)
        isi.pack(fill="both", expand=True)

        tabel = ttk.Treeview(isi, columns=("nama", "matkul", "waktu", "status"), show="headings", height=11)
        kolom = [
            ("nama", "Nama Tugas", 210),
            ("matkul", "Mata Kuliah", 160),
            ("waktu", "Waktu", 80),
            ("status", "Status", 100)
        ]

        for kolom_id, judul, lebar_kolom in kolom:
            tabel.heading(kolom_id, text=judul)
            tabel.column(kolom_id, width=lebar_kolom, anchor="w")

        tabel.pack(fill="both", expand=True)
        tabel.tag_configure("selesai", background="#DCFCE7", foreground="#166534")
        tabel.tag_configure("aktif", background="#FECACA", foreground="#991B1B")

        if rows:
            for nama, matkul, deadline, selesai in rows:
                waktu = deadline[11:] if len(deadline) >= 16 else "-"
                tabel.insert("", "end", values=(nama, matkul, waktu, "Selesai" if selesai else "Belum selesai"), tags=("selesai" if selesai else "aktif",))
        else:
            tabel.insert("", "end", values=("Tidak ada tugas pada tanggal ini", "", "", ""))

        tk.Button(popup, text="Tutup", command=popup.destroy, bg="#E2E8F0", fg="#243247", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=7, cursor="hand2").pack(pady=(10, 0))

    def format_sisa(self, selisih):
        total = int(abs(selisih.total_seconds()))
        hari = total // 86400
        jam = (total % 86400) // 3600
        menit = (total % 3600) // 60

        if hari:
            return f"{hari} hari {jam} jam"
        if jam:
            return f"{jam} jam {menit} mnt"
        return f"{max(1, menit)} menit"

    def evaluasi_status(self, deadline, selesai, now):
        if selesai:
            return "selesai", "✔ Selesai"

        try:
            waktu = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        except ValueError:
            return "aman", "Format deadline tidak standar"

        selisih = (waktu - now).total_seconds()
        teks = self.format_sisa(waktu - now)

        if selisih < 0:
            return "terlambat", f"⛔ TERLAMBAT {teks}"
        if selisih <= 2 * 86400:
            return "mendesak", f"🔴 {teks} lagi"
        if selisih <= 5 * 86400:
            return "segera", f"🟡 {teks} lagi"

        return "aman", f"{teks} lagi"

    def tampilkan_tugas(self):
        for item in self.tabel_tugas.get_children():
            self.tabel_tugas.delete(item)

        self.peta_tugas_row.clear()
        conn = koneksi_database()
        kondisi = "" if self.tampilkan_selesai_var.get() else "AND COALESCE(selesai, 0) = 0"

        rows = conn.execute(f"""
            SELECT id, nama_tugas, mata_kuliah, deadline, COALESCE(selesai, 0)
            FROM tugas
            WHERE username=? {kondisi}
            ORDER BY deadline ASC
        """, (self.username,)).fetchall()

        tugas_aktif = conn.execute("""
            SELECT id, nama_tugas, mata_kuliah, deadline
            FROM tugas
            WHERE username=? AND COALESCE(selesai, 0) = 0
            ORDER BY deadline
        """, (self.username,)).fetchall()

        total = conn.execute("SELECT COUNT(*) FROM tugas WHERE username=?", (self.username,)).fetchone()[0]
        jumlah_selesai = conn.execute("SELECT COUNT(*) FROM tugas WHERE username=? AND COALESCE(selesai, 0) = 1", (self.username,)).fetchone()[0]
        conn.close()

        now = datetime.now()

        for id_tugas, nama, mata_kuliah, deadline, selesai in rows:
            status_tag, status = self.evaluasi_status(deadline, selesai, now)

            if selesai:
                bg_status, fg_status = "#DCFCE7", "#166534"
            elif status_tag == "terlambat":
                bg_status, fg_status = "#FECACA", "#991B1B"
            elif status_tag == "mendesak":
                bg_status, fg_status = "#FCA5A5", "#7F1D1D"
            elif status_tag == "dekat":
                bg_status, fg_status = "#FEE2E2", "#991B1B"
            elif status_tag == "segera":
                bg_status, fg_status = "#FEF3C7", "#854D0E"
            else:
                bg_status, fg_status = "#FFFEFA", "#263C39"

            nama_tag = f"status_{status_tag}_{id_tugas}"
            self.tabel_tugas.tag_configure(nama_tag, background=bg_status, foreground=fg_status)

            iid = self.tabel_tugas.insert("", "end", values=(nama, mata_kuliah, deadline, status), tags=(nama_tag,))
            self.peta_tugas_row[iid] = {"id": id_tugas, "nama": nama, "matkul": mata_kuliah, "deadline": deadline, "selesai": selesai}

        persen = int(jumlah_selesai / total * 100) if total else 0
        self.label_progress_persen.config(text=f"{persen}%")
        self.label_progress.config(text=f"{jumlah_selesai} dari {total} tugas selesai")
        self.bar_progress.place(relx=0, rely=0, relheight=1, relwidth=persen / 100)

        if not rows and not self.tampilkan_selesai_var.get():
            self.tabel_tugas.insert("", "end", values=("🎉 Semua tugas beres!", "", "", ""))

        mendekati = sum(1 for tugas in tugas_aktif if self.evaluasi_status(tugas[3], 0, now)[0] in ("mendesak", "dekat", "segera"))
        terlambat = sum(1 for tugas in tugas_aktif if self.evaluasi_status(tugas[3], 0, now)[0] == "terlambat")
        today = now.strftime("%Y-%m-%d")
        tugas_hari_ini = [tugas for tugas in tugas_aktif if tugas[3].startswith(today)]

        if tugas_hari_ini:
            teks_tugas = "  •  ".join(f"{tugas[1]} ({tugas[3][11:]})" for tugas in tugas_hari_ini)
            self.label_tugas_hari_ini.config(text=teks_tugas)
        else:
            self.label_tugas_hari_ini.config(text="Tidak ada tugas hari ini.")

        self.label_ringkasan.config(text=f"Aktif: {len(tugas_aktif)}  |  Mendekati: {mendekati}  |  Terlewat: {terlambat}")

        if tugas_aktif:
            nama, deadline = tugas_aktif[0][1], tugas_aktif[0][3]
            try:
                waktu_deadline = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
                selisih = waktu_deadline - now

                if selisih.total_seconds() < 0:
                    status_deadline = "Sudah lewat"
                elif selisih <= timedelta(days=2):
                    status_deadline = "Deadline mendesak (0-2 hari)"
                elif selisih <= timedelta(days=5):
                    status_deadline = "Segera dikerjakan (3-5 hari)"
                else:
                    status_deadline = "Masih ada waktu"

                teks_deadline = f"{nama}\n{deadline}\n{status_deadline}"
            except ValueError:
                teks_deadline = f"{nama}\n{deadline}"

            self.label_deadline_terdekat.config(text=teks_deadline)
        else:
            self.label_deadline_terdekat.config(text="Tidak ada tugas aktif.\nSantai! 🎉")

        if terlambat or mendekati:
            self.label_banner_notif.config(text=f"PENGINGAT: ⛔ {terlambat} tugas TERLAMBAT • ⚠ {mendekati} tugas MENDEKATI DEADLINE")
            if not self.banner_notif.winfo_ismapped():
                self.banner_notif.pack(fill="x", before=self.wadah)
        elif self.banner_notif.winfo_ismapped():
            self.banner_notif.pack_forget()

    def buka_popup_tambah_tugas(self):
        if self.popup_tugas and self.popup_tugas.winfo_exists():
            self.popup_tugas.lift()
            self.popup_tugas.focus_force()
            return

        popup = tk.Toplevel(self)
        self.popup_tugas = popup
        popup.title("Tambah Tugas")
        popup.configure(bg="white")
        popup.resizable(False, False)
        popup.transient(self.winfo_toplevel())
        popup.grab_set()

        lebar, tinggi = 480, 340
        popup.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - lebar) // 2
        y = self.winfo_rooty() + (self.winfo_height() - tinggi) // 2
        popup.geometry(f"{lebar}x{tinggi}+{max(0, x)}+{max(0, y)}")

        header = tk.Frame(popup, bg="#28736B")
        header.pack(fill="x")
        tk.Label(header, text="＋  Tambah Tugas", bg="#28736B", fg="white", font=("Arial", 13, "bold"), padx=18, pady=14).pack(anchor="w")

        isi = tk.Frame(popup, bg="white", padx=22, pady=16)
        isi.pack(fill="both", expand=True)

        tk.Label(isi, text="Nama tugas", bg="white", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.input_tugas = ttk.Entry(isi, width=35)
        self.input_tugas.grid(row=0, column=1, sticky="ew", pady=5)

        tk.Label(isi, text="Mata kuliah", bg="white", font=("Arial", 9, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.pilihan_matkul = ttk.Combobox(isi, values=self.daftar_matkul or ["Umum / Lainnya"], state="readonly", width=32)
        self.pilihan_matkul.grid(row=1, column=1, sticky="ew", pady=5)
        self.pilihan_matkul.set(self.daftar_matkul[0] if self.daftar_matkul else "Umum / Lainnya")

        tk.Label(isi, text="Deadline (YYYY-MM-DD)", bg="white", font=("Arial", 9, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.input_tanggal = ttk.Entry(isi, width=35)
        self.input_tanggal.grid(row=2, column=1, sticky="ew", pady=5)
        self.input_tanggal.insert(0, datetime.now().strftime("%Y-%m-%d"))

        tk.Label(isi, text="Jam (HH:MM)", bg="white", font=("Arial", 9, "bold")).grid(row=3, column=0, sticky="w", pady=5)
        frame_jam = tk.Frame(isi, bg="white")
        frame_jam.grid(row=3, column=1, sticky="w", pady=5)

        self.input_jam = ttk.Entry(frame_jam, width=10)
        self.input_jam.pack(side="left")
        self.input_jam.insert(0, "23:59")

        for jam in ("09:00", "13:00", "23:59"):
            tk.Button(frame_jam, text=jam, command=lambda nilai=jam: (self.input_jam.delete(0, tk.END), self.input_jam.insert(0, nilai)), bg="#F1F5F9", relief="flat", font=("Arial", 8), padx=5, cursor="hand2").pack(side="left", padx=(5, 0))

        isi.grid_columnconfigure(1, weight=1)
        toolbar_popup = tk.Frame(isi, bg="white")
        toolbar_popup.grid(row=4, column=0, columnspan=2, sticky="e", pady=(18, 0))

        tk.Button(toolbar_popup, text="Batal", command=popup.destroy, bg="#E2E8F0", fg="#243247", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=7, cursor="hand2").pack(side="right", padx=(8, 0))
        tk.Button(toolbar_popup, text="＋ Simpan Tugas", command=self.tambah_tugas, bg="#28736B", fg="white", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=7, cursor="hand2").pack(side="right")

        popup.bind("<Return>", lambda event: self.tambah_tugas())
        self.input_tugas.focus_set()

    def tambah_tugas(self):
        nama = self.input_tugas.get().strip()
        mata_kuliah = self.pilihan_matkul.get().strip() or "Umum / Lainnya"
        tanggal = self.input_tanggal.get().strip()
        jam = self.input_jam.get().strip()

        if not nama:
            messagebox.showwarning("Input Kurang", "Nama tugas tidak boleh kosong!", parent=self.popup_tugas)
            self.input_tugas.focus_set()
            return

        deadline = f"{tanggal} {jam}"

        try:
            datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showwarning("Format Salah", "Gunakan format YYYY-MM-DD dan HH:MM.\nContoh: semester 1-12-09 23:59", parent=self.popup_tugas)
            return

        conn = koneksi_database()
        conn.execute("INSERT INTO tugas (username, nama_tugas, mata_kuliah, deadline, selesai) VALUES (?, ?, ?, ?, 0)", (self.username, nama, mata_kuliah, deadline))
        conn.commit()
        conn.close()

        if self.popup_tugas.winfo_exists():
            self.popup_tugas.destroy()

        self.tampilkan_tugas()
        self.tampilkan_kalender()
        self.cek_notifikasi(paksa_satu_kali=True)

    def double_klik_tugas(self, event):
        iid = self.tabel_tugas.identify_row(event.y)
        if iid:
            self.toggle_selesai(iid)

    def toggle_selesai(self, iid):
        info = self.peta_tugas_row.get(iid)
        if not info:
            return

        status_baru = 0 if info["selesai"] else 1
        conn = koneksi_database()
        conn.execute("UPDATE tugas SET selesai=? WHERE id=? AND username=?", (status_baru, info["id"], self.username))
        conn.commit()
        conn.close()

        self.tampilkan_tugas()
        self.tampilkan_kalender()

    def selesaikan_tugas_terpilih(self):
        pilihan = self.tabel_tugas.selection()

        if not pilihan:
            messagebox.showinfo("Info", "Pilih tugas dulu.")
            return

        conn = koneksi_database()

        for iid in pilihan:
            if iid in self.peta_tugas_row:
                conn.execute("UPDATE tugas SET selesai=1 WHERE id=? AND username=?", (self.peta_tugas_row[iid]["id"], self.username))

        conn.commit()
        conn.close()

        self.tampilkan_tugas()
        self.tampilkan_kalender()

    def hapus_tugas(self):
        pilihan = self.tabel_tugas.selection()

        if not pilihan:
            messagebox.showinfo("Info", "Pilih tugas yang ingin dihapus dulu.")
            return

        if not messagebox.askyesno("Konfirmasi", "Hapus tugas yang dipilih?"):
            return

        conn = koneksi_database()

        for iid in pilihan:
            if iid in self.peta_tugas_row:
                conn.execute("DELETE FROM tugas WHERE id=? AND username=?", (self.peta_tugas_row[iid]["id"], self.username))

        conn.commit()
        conn.close()

        self.tampilkan_tugas()
        self.tampilkan_kalender()

    def cek_notifikasi(self, paksa_satu_kali=False):
        if not self.winfo_exists():
            return

        if self.notifikasi_aktif:
            conn = koneksi_database()
            rows = conn.execute("""
                SELECT id, nama_tugas, mata_kuliah, deadline
                FROM tugas
                WHERE username=? AND COALESCE(selesai, 0) = 0
                ORDER BY deadline
            """, (self.username,)).fetchall()
            conn.close()

            now = datetime.now()
            pesan = []

            for id_tugas, nama, mata_kuliah, deadline in rows:
                status_tag, status = self.evaluasi_status(deadline, 0, now)
                kunci = (id_tugas, status_tag)

                if status_tag in ("terlambat", "mendesak", "dekat", "segera") and kunci not in self.sudah_diberi_notifikasi:
                    self.sudah_diberi_notifikasi.add(kunci)
                    pesan.append(f"• {nama} ({mata_kuliah})\n  {status}")

            if pesan:
                self.tampilkan_tugas()

                try:
                    self.bell()
                except tk.TclError:
                    pass

                self.tampilkan_toast("\n".join(pesan[:4]))

        if not paksa_satu_kali:
            self.after_notifikasi = self.after(30000, self.cek_notifikasi)

    def tampilkan_toast(self, isi):
        if self.toast_aktif and self.toast_aktif.winfo_exists():
            self.toast_aktif.destroy()

        toast = tk.Toplevel(self)
        self.toast_aktif = toast
        toast.title("Notifikasi Deadline")
        toast.configure(bg="#FFFBEB")
        toast.resizable(False, False)
        toast.attributes("-topmost", True)
        toast.update_idletasks()

        lebar, tinggi = 400, 210
        toast.geometry(f"{lebar}x{tinggi}+{toast.winfo_screenwidth() - lebar - 30}+{toast.winfo_screenheight() - tinggi - 70}")

        header = tk.Frame(toast, bg="#D97706", height=36)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="⏰ Pengingat Deadline Tugas", bg="#D97706", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=12)
        tk.Label(toast, text=isi, bg="#FFFBEB", fg="#78350F", font=("Arial", 9), justify="left", anchor="nw", wraplength=370).pack(fill="both", expand=True, padx=14, pady=10)
        tk.Button(toast, text="Mengerti", command=toast.destroy, bg="#D97706", fg="white", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=4, cursor="hand2").pack(pady=(0, 10))

        toast.after(10000, lambda: toast.destroy() if toast.winfo_exists() else None)

    def tampilkan_jadwal(self):
        for item in self.tabel_jadwal.get_children():
            self.tabel_jadwal.delete(item)

        conn = koneksi_database()
        rows = conn.execute("""
            SELECT id_jadwal, mata_kuliah, sks, semester, ruangan, hari, jam_mulai, jam_selesai
            FROM jadwal_kuliah
            WHERE username=?
        """, (self.username,)).fetchall()
        conn.close()

        rows.sort(key=lambda row: (HARI.index(row[5]) if row[5] in HARI else 99, row[6]))

        daftar_matkul = []
        hari_ini = HARI[datetime.now().weekday()]

        self.tabel_jadwal.tag_configure("hari_ini", background="#BFDBFE", foreground="#1E293B", font=("Arial", 10, "bold"))

        for id_jadwal, mata_kuliah, sks, semester, ruangan, hari, jam_mulai, jam_selesai in rows:
            nama_tag = "jadwal_" + mata_kuliah.replace(" ", "_")
            self.tabel_jadwal.tag_configure(nama_tag, background=WARNA_MATKUL.get(mata_kuliah, "white"), foreground="#1E293B")

            if hari == hari_ini:
                nama_tag = "hari_ini"

            self.tabel_jadwal.insert("", "end", iid=id_jadwal, values=(mata_kuliah, sks, semester, ruangan, hari, f"{jam_mulai} - {jam_selesai}"), tags=(nama_tag,))

            if mata_kuliah not in daftar_matkul:
                daftar_matkul.append(mata_kuliah)

        if "Umum / Lainnya" not in daftar_matkul:
            daftar_matkul.append("Umum / Lainnya")

        self.daftar_matkul = daftar_matkul

        kuliah_hari_ini = [f"{row[1]} ({row[6]}-{row[7]}, {row[4]})" for row in rows if row[5] == hari_ini]
        self.label_hari_ini.config(text="  •  ".join(kuliah_hari_ini) if kuliah_hari_ini else "Tidak ada kuliah hari ini.")

        besok = HARI[(datetime.now().weekday() + 1) % 7]
        kuliah_besok = [f"{row[1]} ({row[6]}-{row[7]})" for row in rows if row[5] == besok]
        self.label_jadwal_besok.config(text="\n".join(kuliah_besok) if kuliah_besok else "Tidak ada kuliah besok. 🎉")

    def pilih_jadwal(self, event=None):
        pilihan = self.tabel_jadwal.selection()

        if not pilihan:
            return

        self.jadwal_terpilih_id = pilihan[0]
        nilai = self.tabel_jadwal.item(pilihan[0], "values")
        self.label_pesan_jadwal.config(text=f"Jadwal terpilih: {nilai[0]}", fg="#28736B")

    def buka_popup_jadwal(self):
        pilihan = self.tabel_jadwal.selection()

        if not pilihan:
            messagebox.showinfo("Info", "Pilih baris jadwal yang ingin diedit dulu.")
            return

        if self.popup_jadwal and self.popup_jadwal.winfo_exists():
            self.popup_jadwal.lift()
            self.popup_jadwal.focus_force()
            return

        self.jadwal_terpilih_id = pilihan[0]
        nilai = self.tabel_jadwal.item(self.jadwal_terpilih_id, "values")
        mata_kuliah, ruangan, hari = nilai[0], nilai[3], nilai[4]
        jam_mulai, jam_selesai = [bagian.strip() for bagian in nilai[5].split("-")]

        popup = tk.Toplevel(self)
        self.popup_jadwal = popup
        popup.title("Edit Jadwal Kuliah")
        popup.configure(bg="white")
        popup.resizable(False, False)
        popup.transient(self.winfo_toplevel())
        popup.grab_set()

        lebar, tinggi = 460, 300
        popup.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - lebar) // 2
        y = self.winfo_rooty() + (self.winfo_height() - tinggi) // 2
        popup.geometry(f"{lebar}x{tinggi}+{max(0, x)}+{max(0, y)}")

        header = tk.Frame(popup, bg="#28736B")
        header.pack(fill="x")
        tk.Label(header, text="✏️  Edit Jadwal Kuliah", bg="#28736B", fg="white", font=("Arial", 13, "bold"), padx=18, pady=14).pack(anchor="w")

        isi = tk.Frame(popup, bg="white", padx=22, pady=16)
        isi.pack(fill="both", expand=True)

        tk.Label(isi, text=f"Mata kuliah: {mata_kuliah}", bg="white", fg="#243247", font=("Arial", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        tk.Label(isi, text="Ruangan", bg="white", font=("Arial", 9, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.edit_ruangan = ttk.Entry(isi, width=30)
        self.edit_ruangan.grid(row=1, column=1, sticky="ew", pady=5)
        self.edit_ruangan.insert(0, ruangan)

        tk.Label(isi, text="Hari", bg="white", font=("Arial", 9, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.edit_hari = ttk.Combobox(isi, values=HARI, state="readonly", width=27)
        self.edit_hari.grid(row=2, column=1, sticky="ew", pady=5)
        self.edit_hari.set(hari)

        tk.Label(isi, text="Jam mulai (HH:MM)", bg="white", font=("Arial", 9, "bold")).grid(row=3, column=0, sticky="w", pady=5)
        self.edit_mulai = ttk.Entry(isi, width=30)
        self.edit_mulai.grid(row=3, column=1, sticky="ew", pady=5)
        self.edit_mulai.insert(0, jam_mulai)

        tk.Label(isi, text="Jam selesai (HH:MM)", bg="white", font=("Arial", 9, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.edit_selesai = ttk.Entry(isi, width=30)
        self.edit_selesai.grid(row=4, column=1, sticky="ew", pady=5)
        self.edit_selesai.insert(0, jam_selesai)

        isi.grid_columnconfigure(1, weight=1)
        toolbar_popup = tk.Frame(isi, bg="white")
        toolbar_popup.grid(row=5, column=0, columnspan=2, sticky="e", pady=(18, 0))

        tk.Button(toolbar_popup, text="Batal", command=popup.destroy, bg="#E2E8F0", fg="#243247", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=7, cursor="hand2").pack(side="right", padx=(8, 0))
        tk.Button(toolbar_popup, text="💾 Simpan Perubahan", command=self.simpan_perubahan_jadwal, bg="#28736B", fg="white", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=7, cursor="hand2").pack(side="right")

    def simpan_perubahan_jadwal(self):
        ruangan = self.edit_ruangan.get().strip()
        hari = self.edit_hari.get().strip()
        jam_mulai = self.edit_mulai.get().strip()
        jam_selesai = self.edit_selesai.get().strip()

        if not all([ruangan, hari, jam_mulai, jam_selesai]):
            messagebox.showwarning("Peringatan", "Semua kolom harus diisi!", parent=self.popup_jadwal)
            return

        try:
            mulai = datetime.strptime(jam_mulai, "%H:%M")
            selesai = datetime.strptime(jam_selesai, "%H:%M")

            if selesai <= mulai:
                messagebox.showwarning("Waktu Tidak Valid", "Jam selesai harus lebih besar dari jam mulai!", parent=self.popup_jadwal)
                return
        except ValueError:
            messagebox.showwarning("Format Salah", "Gunakan format HH:MM, contoh 13:00.", parent=self.popup_jadwal)
            return

        conn = koneksi_database()
        conn.execute("""
            UPDATE jadwal_kuliah
            SET ruangan=?, hari=?, jam_mulai=?, jam_selesai=?
            WHERE id_jadwal=? AND username=?
        """, (ruangan, hari, jam_mulai, jam_selesai, self.jadwal_terpilih_id, self.username))
        conn.commit()
        conn.close()

        if self.popup_jadwal.winfo_exists():
            self.popup_jadwal.destroy()

        self.tampilkan_jadwal()
        self.label_pesan_jadwal.config(text="Perubahan jadwal berhasil disimpan!", fg="#15803D")
