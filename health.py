import os
import random
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date, timedelta


MOOD = {
    "Sangat senang": "😄",
    "Senang": "🙂",
    "Biasa saja": "😐",
    "Sedih": "🙁",
    "Lelah": "😴",
}

MOOD_PESAN = {
    "Sangat senang": "Semangatmu hari ini luar biasa!",
    "Senang": "Pertahankan suasana baikmu hari ini.",
    "Biasa saja": "Hari yang biasa tetap berharga.",
    "Sedih": "Tidak apa-apa, ambil waktu untuk dirimu.",
    "Lelah": "Istirahat sebentar, tubuhmu juga berhak dipulihkan.",
}

HABITS = [
    "Sarapan sebelum memulai aktivitas",
    "Mengerjakan tugas kampus",
    "Olahraga ringan",
    "Mengistirahatkan mata dari layar",
    "Minum air putih minimal 8 gelas",
    "Tidur sebelum jam 23:00",
]

TIPS = [
    "💧 Minum air putih minimal 8 gelas setiap hari.",
    "👀 Istirahatkan mata 20 detik setiap 20 menit menggunakan layar.",
    "🚶 Jalan kaki 10 menit setelah makan siang.",
    "😴 Tidur sebelum jam 23:00 agar tubuh lebih segar.",
    "🍌 Sarapan pisang dan susu untuk energi pagi.",
    "🧘 Tarik napas 4 detik, tahan 7 detik, buang 8 detik.",
    "📵 Jangan menggunakan HP 30 menit sebelum tidur.",
]


def koneksi_database():
    lokasi_db = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "database.db",
    )
    return sqlite3.connect(lokasi_db)


def buat_tabel_kesehatan():
    conn = koneksi_database()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS health_daily (
            username TEXT NOT NULL,
            tanggal TEXT NOT NULL,
            jam_tidur REAL DEFAULT 0,
            aktivitas_menit INTEGER DEFAULT 0,
            study_hours REAL DEFAULT 0,
            water_glasses INTEGER DEFAULT 0,
            mood TEXT,
            PRIMARY KEY (username, tanggal)
        )
    """)

    cursor.execute("PRAGMA table_info(health_daily)")
    nama_kolom = [kolom[1] for kolom in cursor.fetchall()]

    if "study_hours" not in nama_kolom:
        cursor.execute("""
            ALTER TABLE health_daily
            ADD COLUMN study_hours REAL DEFAULT 0
        """)

    if "water_glasses" not in nama_kolom:
        cursor.execute("""
            ALTER TABLE health_daily
            ADD COLUMN water_glasses INTEGER DEFAULT 0
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS health_habits (
            username TEXT NOT NULL,
            tanggal TEXT NOT NULL,
            kebiasaan TEXT NOT NULL,
            selesai INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (username, tanggal, kebiasaan)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS health_reminder_state (
            username TEXT PRIMARY KEY,
            last_tip TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


class HealthyPage(tk.Frame):
    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg="#F4F7FF")

        buat_tabel_kesehatan()

        self.username = username
        self.on_back = on_back
        self.mode_grafik = "tidur"

        self.napas_aktif = False
        self.napas_after_id = None
        self.siklus_napas = 0
        self.total_siklus_napas = 3
        self.fase_napas = []

        self.health_reminder = self.pilih_health_reminder()

        self.pack(fill="both", expand=True)
        self.buat_tampilan()
        self.muat_data_hari_ini()
        self.gambar_grafik()

    def pilih_health_reminder(self):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT last_tip
            FROM health_reminder_state
            WHERE username = ?
        """, (self.username,))
        hasil = cursor.fetchone()
        tip_sebelumnya = hasil[0] if hasil else None

        pilihan = [tip for tip in TIPS if tip != tip_sebelumnya]
        tip_baru = random.choice(pilihan)

        cursor.execute("""
            INSERT INTO health_reminder_state (username, last_tip)
            VALUES (?, ?)
            ON CONFLICT(username) DO UPDATE SET
                last_tip = excluded.last_tip
        """, (self.username, tip_baru))

        conn.commit()
        conn.close()
        return tip_baru

    def ambil_data(self, tanggal):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT jam_tidur, water_glasses, mood
            FROM health_daily
            WHERE username = ? AND tanggal = ?
        """, (self.username, tanggal))

        data = cursor.fetchone()
        conn.close()
        return data

    def simpan_data(self, jam_tidur=None, water_glasses=None, mood=None):
        tanggal_hari_ini = date.today().isoformat()
        data_lama = self.ambil_data(tanggal_hari_ini)

        tidur_lama = data_lama[0] if data_lama else 0
        air_lama = data_lama[1] if data_lama else 0
        mood_lama = data_lama[2] if data_lama else None

        if jam_tidur is None:
            jam_tidur = tidur_lama
        if water_glasses is None:
            water_glasses = air_lama
        if mood is None:
            mood = mood_lama

        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO health_daily
                (username, tanggal, jam_tidur, water_glasses, mood)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(username, tanggal) DO UPDATE SET
                jam_tidur = excluded.jam_tidur,
                water_glasses = excluded.water_glasses,
                mood = excluded.mood
        """, (
            self.username,
            tanggal_hari_ini,
            jam_tidur,
            water_glasses,
            mood,
        ))

        conn.commit()
        conn.close()

        self.muat_data_hari_ini()
        self.gambar_grafik()

    def status_tidur(self, jam):
        if jam <= 0:
            return "Belum dicatat", "#64748B"
        if jam < 7:
            return "Kurang — coba istirahat", "#DC2626"
        if jam <= 9:
            return "Cukup — pertahankan", "#16A34A"
        return "Lebih lama dari biasanya", "#F59E0B"

    def kembali(self):
        if self.on_back:
            self.on_back()
        else:
            self.destroy()

    def buat_tampilan(self):
        header = tk.Frame(self, bg="#203B70", height=52)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="◆  CampusLife | Health",
            bg="#203B70",
            fg="white",
            font=("Arial", 15, "bold"),
        ).pack(side="left", padx=24)

        tk.Button(header, text='← Kembali', command=self.kembali, bg="#203B70", fg='white', relief='flat', font=('Arial', 10, 'bold'), padx=14, pady=6, cursor='hand2').pack(side='right', padx=22)

        wadah_scroll = tk.Frame(self, bg="#F4F7FF")
        wadah_scroll.pack(fill="both", expand=True, padx=28, pady=10)

        self.canvas_scroll = tk.Canvas(
            wadah_scroll,
            bg="#F4F7FF",
            highlightthickness=0,
        )
        scrollbar = tk.Scrollbar(
            wadah_scroll,
            orient="vertical",
            command=self.canvas_scroll.yview,
        )
        self.canvas_scroll.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas_scroll.pack(side="left", fill="both", expand=True)

        self.area = tk.Frame(self.canvas_scroll, bg="#F4F7FF")
        self.area_window = self.canvas_scroll.create_window(
            (0, 0),
            window=self.area,
            anchor="nw",
        )

        self.area.bind(
            "<Configure>",
            lambda _event: self.canvas_scroll.configure(
                scrollregion=self.canvas_scroll.bbox("all")
            ),
        )
        self.canvas_scroll.bind(
            "<Configure>",
            lambda event: self.canvas_scroll.itemconfigure(
                self.area_window,
                width=event.width,
            ),
        )

        judul = tk.Frame(self.area, bg="#F4F7FF")
        judul.pack(fill="x", pady=(0, 10))

        tk.Label(
            judul,
            text="♥",
            bg="#E5EEFF",
            fg="#4382F4",
            font=("Arial", 35, "bold"),
            width=3,
            height=1,
        ).pack(side="left", padx=(0, 20))

        teks_judul = tk.Frame(judul, bg="#F4F7FF")
        teks_judul.pack(side="left", anchor="w")

        tk.Label(
            teks_judul,
            text="Health Dashboard",
            bg="#F4F7FF",
            fg="#172554",
            font=("Arial", 27, "bold"),
        ).pack(anchor="w")

        tk.Label(
            teks_judul,
            text="Jaga kesehatanmu, kamu sudah melakukan yang terbaik! ✨",
            bg="#F4F7FF",
            fg="#172554",
            font=("Arial", 12),
        ).pack(anchor="w", pady=(3, 0))

        nama_hari = [
            "Senin", "Selasa", "Rabu", "Kamis",
            "Jumat", "Sabtu", "Minggu",
        ]
        nama_bulan = [
            "Januari", "Februari", "Maret", "April",
            "Mei", "Juni", "Juli", "Agustus",
            "September", "Oktober", "November", "Desember",
        ]

        sekarang = date.today()
        teks_tanggal = (
            f"▣  {nama_hari[sekarang.weekday()]}, "
            f"{sekarang.day} {nama_bulan[sekarang.month - 1]} "
            f"{sekarang.year}"
        )

        tk.Label(
            judul,
            text=teks_tanggal,
            bg="white",
            fg="#172554",
            font=("Arial", 11),
            padx=18,
            pady=12,
        ).pack(side="right", padx=5)

        kartu = tk.Frame(self.area, bg="#F4F7FF")
        kartu.pack(fill="x", pady=(0, 10))

        self.nilai_tidur = tk.StringVar(value="Belum dicatat")
        self.nilai_air = tk.StringVar(value="Belum dicatat")
        self.nilai_mood = tk.StringVar(value="Belum dicatat")
        self.status_tidur_var = tk.StringVar(value="")

        self.buat_kartu(
            kartu, "☾", "Tidur", self.nilai_tidur,
            "Catat durasi tidur", "#E9E9FF",
            self.dialog_catat,
            status_variable=self.status_tidur_var,
        )
        self.buat_kartu(
            kartu, "💧", "Air Hari Ini", self.nilai_air,
            "Catat jumlah gelas", "#E1F4FF",
            self.dialog_catat,
        )
        self.buat_kartu(
            kartu, "☺", "Mood", self.nilai_mood,
            "Pilih mood di bawah", "#FFF4DC",
            None,
        )

        bagian_bawah = tk.Frame(self.area, bg="#F4F7FF")
        bagian_bawah.pack(fill="both", expand=True)

        panel_grafik = tk.Frame(
            bagian_bawah,
            bg="white",
            highlightbackground="#DCE5F5",
            highlightthickness=1,
        )
        panel_grafik.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8),
        )

        bar_grafik = tk.Frame(panel_grafik, bg="white")
        bar_grafik.pack(fill="x", padx=18, pady=(14, 2))

        tk.Label(
            bar_grafik,
            text="▮  Aktivitas Mingguan",
            bg="white",
            fg="#172554",
            font=("Arial", 15, "bold"),
        ).pack(side="left")

        self.tombol_tidur = tk.Button(
            bar_grafik,
            text="Tidur",
            command=lambda: self.ubah_mode_grafik("tidur"),
            relief="flat",
            cursor="hand2",
            padx=12,
        )
        self.tombol_tidur.pack(side="right", padx=3)

        self.tombol_air = tk.Button(
            bar_grafik,
            text="Air",
            command=lambda: self.ubah_mode_grafik("air"),
            relief="flat",
            cursor="hand2",
            padx=12,
        )
        self.tombol_air.pack(side="right", padx=3)

        self.tombol_mood = tk.Button(
            bar_grafik,
            text="Mood",
            command=lambda: self.ubah_mode_grafik("mood"),
            relief="flat",
            cursor="hand2",
            padx=12,
        )
        self.tombol_mood.pack(side="right", padx=3)

        self.canvas_grafik = tk.Canvas(
            panel_grafik,
            bg="white",
            height=180,
            highlightthickness=0,
        )
        self.canvas_grafik.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=8,
        )
        self.canvas_grafik.bind(
            "<Configure>",
            lambda _event: self.gambar_grafik(),
        )

        panel_mood = tk.Frame(
            bagian_bawah,
            bg="white",
            width=390,
            highlightbackground="#DCE5F5",
            highlightthickness=1,
        )
        panel_mood.pack(side="right", fill="both", padx=(8, 0))
        panel_mood.pack_propagate(False)

        tk.Label(
            panel_mood,
            text="☺  Mood Hari Ini",
            bg="white",
            fg="#172554",
            font=("Arial", 15, "bold"),
        ).pack(anchor="w", padx=18, pady=(16, 5))

        tk.Label(
            panel_mood,
            text="Bagaimana perasaanmu hari ini?",
            bg="white",
            fg="#64748B",
            font=("Arial", 10),
        ).pack(anchor="w", padx=18)

        pilihan_mood = tk.Frame(panel_mood, bg="white")
        pilihan_mood.pack(fill="x", padx=12, pady=18)

        for nama, emoji in MOOD.items():
            tk.Button(
                pilihan_mood,
                text=emoji,
                font=("Segoe UI Emoji", 20),
                bg="#F0F3FA",
                activebackground="#FFE69A",
                relief="flat",
                cursor="hand2",
                command=lambda m=nama: self.pilih_mood(m),
            ).pack(
                side="left",
                fill="both",
                expand=True,
                padx=3,
                ipady=8,
            )

        self.teks_mood = tk.StringVar(
            value="Pilih mood yang paling sesuai."
        )
        tk.Label(
            panel_mood,
            textvariable=self.teks_mood,
            bg="#E5EEFF",
            fg="#172554",
            font=("Arial", 10),
            padx=12,
            pady=12,
            wraplength=330,
        ).pack(fill="x", padx=15, side="bottom", pady=15)

        self.buat_panel_kebiasaan()
        self.buat_panel_latihan_napas()
        self.buat_panel_health_reminder()
        self.ubah_mode_grafik("tidur")

    def buat_kartu(
        self,
        parent,
        ikon,
        judul,
        variabel,
        keterangan,
        warna,
        perintah,
        status_variable=None,
    ):
        card = tk.Frame(
            parent,
            bg=warna,
            highlightbackground="#DCE5F5",
            highlightthickness=1,
        )
        card.pack(side="left", fill="both", expand=True, padx=6)

        tk.Label(
            card,
            text=ikon,
            bg=warna,
            fg="#203B70",
            font=("Arial", 25, "bold"),
        ).pack(anchor="w", padx=18, pady=(12, 0))

        tk.Label(
            card,
            text=judul,
            bg=warna,
            fg="#172554",
            font=("Arial", 13, "bold"),
        ).pack(anchor="w", padx=18, pady=(2, 0))

        tk.Label(
            card,
            textvariable=variabel,
            bg=warna,
            fg="#172554",
            font=("Arial", 18, "bold"),
            wraplength=320,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(5, 0))

        if status_variable is not None:
            self.label_status_tidur = tk.Label(
                card,
                textvariable=status_variable,
                bg=warna,
                fg="#64748B",
                font=("Arial", 10, "bold"),
                wraplength=320,
                justify="left",
            )
            self.label_status_tidur.pack(
                anchor="w",
                padx=18,
                pady=(3, 0),
            )

        if perintah:
            tk.Button(
                card,
                text=keterangan,
                command=perintah,
                bg=warna,
                fg="#4382F4",
                activebackground=warna,
                relief="flat",
                cursor="hand2",
                font=("Arial", 9, "underline"),
            ).pack(anchor="w", padx=14, pady=(0, 10))
        else:
            tk.Label(
                card,
                text=keterangan,
                bg=warna,
                fg="#64748B",
                font=("Arial", 9),
            ).pack(anchor="w", padx=18, pady=(0, 10))

    def muat_data_hari_ini(self):
        data = self.ambil_data(date.today().isoformat())

        if not data:
            self.nilai_tidur.set("Belum dicatat")
            self.nilai_air.set("Belum dicatat")
            self.nilai_mood.set("Belum dicatat")
            self.status_tidur_var.set("")
            self.label_status_tidur.config(fg="#64748B")
            self.teks_mood.set("Pilih mood yang paling sesuai.")
            return

        jam_tidur, water_glasses, mood = data

        if jam_tidur and jam_tidur > 0:
            teks_status, warna_status = self.status_tidur(jam_tidur)
            self.nilai_tidur.set(f"{jam_tidur:g} jam")
            self.status_tidur_var.set(teks_status)
            self.label_status_tidur.config(fg=warna_status)
        else:
            self.nilai_tidur.set("Belum dicatat")
            self.status_tidur_var.set("")
            self.label_status_tidur.config(fg="#64748B")

        if water_glasses and water_glasses > 0:
            self.nilai_air.set(f"{water_glasses} gelas")
        else:
            self.nilai_air.set("Belum dicatat")

        self.nilai_mood.set(mood or "Belum dicatat")

        if mood:
            emoji = MOOD.get(mood, "")
            pesan = MOOD_PESAN.get(mood, "Jaga kesehatanmu hari ini.")
            self.teks_mood.set(f"{emoji}  {pesan}")

    def pilih_mood(self, mood):
        self.simpan_data(mood=mood)
        self.teks_mood.set(f"{MOOD[mood]}  {MOOD_PESAN[mood]}")

    def dialog_catat(self):
        form = tk.Toplevel(self)
        form.title("Catat Kesehatan")
        form.geometry("360x340")
        form.configure(bg="white")
        form.resizable(False, False)
        form.transient(self.winfo_toplevel())
        form.grab_set()

        tk.Label(
            form,
            text="Catat Kesehatan Hari Ini",
            bg="white",
            fg="#172554",
            font=("Arial", 16, "bold"),
        ).pack(pady=(20, 15))

        data_lama = self.ambil_data(date.today().isoformat())
        tidur_awal = data_lama[0] if data_lama else 0
        air_awal = data_lama[1] if data_lama else 0

        tk.Label(
            form,
            text="Durasi tidur (jam), misalnya 7.5",
            bg="white",
            font=("Arial", 10),
        ).pack(anchor="w", padx=28)

        input_tidur = tk.Entry(form, font=("Arial", 11))
        input_tidur.pack(fill="x", padx=28, pady=(5, 12))
        input_tidur.insert(0, str(tidur_awal or ""))

        tk.Label(
            form,
            text="Jumlah gelas air hari ini",
            bg="white",
            font=("Arial", 10),
        ).pack(anchor="w", padx=28)

        input_air = tk.Entry(form, font=("Arial", 11))
        input_air.pack(fill="x", padx=28, pady=(5, 15))
        input_air.insert(0, str(air_awal or ""))

        def simpan():
            try:
                tidur = float(input_tidur.get().strip() or 0)
                air = int(input_air.get().strip() or 0)

                if tidur < 0 or tidur > 24 or air < 0 or air > 50:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Input tidak valid",
                    "Tidur harus 0–24 jam dan air harus berupa bilangan "
                    "bulat antara 0–50 gelas.",
                    parent=form,
                )
                return

            self.simpan_data(
                jam_tidur=tidur,
                water_glasses=air,
            )
            form.destroy()

        tk.Button(
            form,
            text="Simpan",
            command=simpan,
            bg="#4382F4",
            fg="white",
            activebackground="#2F6DD4",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Arial", 11, "bold"),
            pady=9,
        ).pack(fill="x", padx=28, pady=(0, 18))

    def buat_panel_kebiasaan(self):
        panel = tk.Frame(
            self.area,
            bg="white",
            highlightbackground="#DCE5F5",
            highlightthickness=1,
        )
        panel.pack(fill="x", pady=(10, 0))

        tk.Label(
            panel,
            text="✓  Checklist Kebiasaan Hari Ini",
            bg="white",
            fg="#172554",
            font=("Arial", 13, "bold"),
        ).pack(anchor="w", padx=16, pady=(8, 4))

        self.check_kebiasaan = {}

        for kebiasaan in HABITS:
            var = tk.BooleanVar(value=False)
            self.check_kebiasaan[kebiasaan] = var

            tk.Checkbutton(
                panel,
                text=kebiasaan,
                variable=var,
                bg="white",
                fg="#172554",
                activebackground="white",
                font=("Arial", 10),
            ).pack(anchor="w", padx=16)

        baris_tombol = tk.Frame(panel, bg="white")
        baris_tombol.pack(fill="x", padx=12, pady=(4, 10))

        self.teks_streak = tk.StringVar(value="🔥 Streak: 0 hari")
        tk.Label(
            baris_tombol,
            textvariable=self.teks_streak,
            bg="white",
            fg="#172554",
            font=("Arial", 10, "bold"),
        ).pack(side="left", padx=4)

        tk.Button(
            baris_tombol,
            text="Simpan checklist",
            command=self.simpan_kebiasaan,
            bg="#4382F4",
            fg="white",
            relief="flat",
            cursor="hand2",
        ).pack(side="right", padx=4)

        self.muat_kebiasaan_hari_ini()
        self.perbarui_streak()

    def muat_kebiasaan_hari_ini(self):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT kebiasaan
            FROM health_habits
            WHERE username = ? AND tanggal = ? AND selesai = 1
        """, (self.username, date.today().isoformat()))

        selesai = {baris[0] for baris in cursor.fetchall()}
        conn.close()

        for kebiasaan, var in self.check_kebiasaan.items():
            var.set(kebiasaan in selesai)

    def simpan_kebiasaan(self):
        tanggal = date.today().isoformat()
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM health_habits
            WHERE username = ? AND tanggal = ?
        """, (self.username, tanggal))

        cursor.executemany("""
            INSERT INTO health_habits
                (username, tanggal, kebiasaan, selesai)
            VALUES (?, ?, ?, 1)
        """, [
            (self.username, tanggal, kebiasaan)
            for kebiasaan, var in self.check_kebiasaan.items()
            if var.get()
        ])

        conn.commit()
        conn.close()

        self.perbarui_streak()
        messagebox.showinfo(
            "Checklist tersimpan",
            "Kebiasaan hari ini berhasil disimpan.",
            parent=self.winfo_toplevel(),
        )

    def perbarui_streak(self):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT tanggal
            FROM health_habits
            WHERE username = ? AND selesai = 1
        """, (self.username,))

        tanggal_selesai = {
            date.fromisoformat(baris[0])
            for baris in cursor.fetchall()
        }
        conn.close()

        streak = 0
        hari = date.today()

        while hari in tanggal_selesai:
            streak += 1
            hari -= timedelta(days=1)

        self.teks_streak.set(f"🔥 Streak: {streak} hari")

    def buat_panel_latihan_napas(self):
        panel = tk.LabelFrame(
            self.area,
            text="♧ Latihan napas",
            bg="white",
            fg="#087FA3",
            font=("Arial", 11, "bold"),
            padx=14,
            pady=10,
        )
        panel.pack(fill="x", pady=(14, 0))

        kontrol = tk.Frame(panel, bg="white")
        kontrol.pack(anchor="center", pady=(4, 8))

        tk.Label(
            kontrol,
            text="Mode:",
            bg="white",
            fg="#172554",
            font=("Arial", 9, "bold"),
        ).pack(side="left", padx=(0, 6))

        self.mode_napas = tk.StringVar(value="4-7-8 Santai")
        ttk.Combobox(
            kontrol,
            textvariable=self.mode_napas,
            values=("4-7-8 Santai", "Box breathing"),
            state="readonly",
            width=18,
        ).pack(side="left", padx=(0, 14))

        tk.Label(
            kontrol,
            text="Siklus:",
            bg="white",
            fg="#172554",
            font=("Arial", 9, "bold"),
        ).pack(side="left", padx=(0, 6))

        self.jumlah_siklus = tk.Spinbox(
            kontrol,
            from_=1,
            to=10,
            width=4,
            justify="center",
        )
        self.jumlah_siklus.delete(0, "end")
        self.jumlah_siklus.insert(0, "3")
        self.jumlah_siklus.pack(side="left")

        area_napas = tk.Frame(panel, bg="white", height=285)
        area_napas.pack(fill="x")
        area_napas.pack_propagate(False)

        self.canvas_napas = tk.Canvas(
            area_napas,
            width=150,
            height=125,
            bg="white",
            highlightthickness=0,
        )
        self.canvas_napas.pack(pady=(4, 0))
        self.gambar_bola_napas(0.7)

        self.teks_fase_napas = tk.StringVar(
            value="Siap? Klik Mulai untuk memulai."
        )
        tk.Label(
            area_napas,
            textvariable=self.teks_fase_napas,
            bg="white",
            fg="#087FA3",
            font=("Arial", 11, "bold"),
        ).pack(pady=(2, 0))

        self.teks_hitung_napas = tk.StringVar(value="")
        tk.Label(
            area_napas,
            textvariable=self.teks_hitung_napas,
            bg="white",
            fg="#087FA3",
            font=("Arial", 20, "bold"),
        ).pack(pady=(0, 2))

        self.teks_siklus_napas = tk.StringVar(value="Siklus 0 / 3")
        tk.Label(
            area_napas,
            textvariable=self.teks_siklus_napas,
            bg="white",
            fg="#64748B",
            font=("Arial", 9),
        ).pack(pady=(2, 8))

        tombol = tk.Frame(area_napas, bg="white")
        tombol.pack()

        self.tombol_mulai_napas = tk.Button(
            tombol,
            text="▶  Mulai",
            command=self.mulai_latihan_napas,
            bg="#06B6D4",
            fg="white",
            activebackground="#0891B2",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Arial", 10, "bold"),
            padx=18,
            pady=9,
        )
        self.tombol_mulai_napas.pack(side="left", padx=4)

        self.tombol_stop_napas = tk.Button(
            tombol,
            text="■  Berhenti",
            command=self.berhenti_latihan_napas,
            bg="#DC2626",
            fg="white",
            activebackground="#B91C1C",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Arial", 10),
            padx=18,
            pady=9,
            state="disabled",
        )
        self.tombol_stop_napas.pack(side="left", padx=4)

    def gambar_bola_napas(self, skala):
        self.canvas_napas.delete("all")

        tengah_x = 75
        tengah_y = 62
        radius = 40 * skala

        self.canvas_napas.create_oval(
            tengah_x - radius,
            tengah_y - radius,
            tengah_x + radius,
            tengah_y + radius,
            fill="#06B6D4",
            outline="",
        )
        self.canvas_napas.create_text(
            tengah_x,
            tengah_y,
            text="☺",
            fill="#083344",
            font=("Arial", 22),
        )

    def mulai_latihan_napas(self):
        if self.napas_aktif:
            return

        if self.mode_napas.get() == "Box breathing":
            self.fase_napas = [
                ("Tarik napas", 4),
                ("Tahan", 4),
                ("Embuskan napas", 4),
                ("Tahan", 4),
            ]
        else:
            self.fase_napas = [
                ("Tarik napas", 4),
                ("Tahan", 7),
                ("Embuskan napas", 8),
            ]

        try:
            self.total_siklus_napas = int(self.jumlah_siklus.get())
        except ValueError:
            self.total_siklus_napas = 3

        self.napas_aktif = True
        self.siklus_napas = 0
        self.tombol_mulai_napas.config(state="disabled")
        self.tombol_stop_napas.config(state="normal")
        self.perbarui_teks_siklus_napas()
        self.jalankan_fase_napas(0)

    def jalankan_fase_napas(self, index, sisa=None):
        if not self.napas_aktif:
            return

        if index >= len(self.fase_napas):
            self.siklus_napas += 1
            self.perbarui_teks_siklus_napas()

            if self.siklus_napas >= self.total_siklus_napas:
                self.napas_aktif = False
                self.teks_fase_napas.set(
                    "Selesai. Bagus, kamu sudah meluangkan waktu."
                )
                self.teks_hitung_napas.set("")
                self.gambar_bola_napas(0.7)
                self.tombol_mulai_napas.config(state="normal")
                self.tombol_stop_napas.config(state="disabled")
                self.napas_after_id = None
                return

            index = 0

        nama_fase, durasi = self.fase_napas[index]
        if sisa is None:
            sisa = durasi

        self.teks_fase_napas.set(nama_fase)
        self.teks_hitung_napas.set(str(sisa))
        self.perbarui_teks_siklus_napas()

        if nama_fase == "Tarik napas":
            skala = 1 - 0.3 * (sisa - 1) / max(durasi - 1, 1)
        elif nama_fase == "Embuskan napas":
            skala = 0.7 + 0.3 * (sisa - 1) / max(durasi - 1, 1)
        else:
            skala = 1

        self.gambar_bola_napas(skala)

        if sisa > 1:
            self.napas_after_id = self.after(
                1000,
                lambda: self.jalankan_fase_napas(index, sisa - 1),
            )
        else:
            self.napas_after_id = self.after(
                1000,
                lambda: self.jalankan_fase_napas(index + 1),
            )

    def perbarui_teks_siklus_napas(self):
        self.teks_siklus_napas.set(
            f"Siklus {self.siklus_napas} / {self.total_siklus_napas}"
        )

    def berhenti_latihan_napas(self):
        self.napas_aktif = False

        if self.napas_after_id is not None:
            self.after_cancel(self.napas_after_id)
            self.napas_after_id = None

        self.teks_fase_napas.set("Latihan dihentikan.")
        self.teks_hitung_napas.set("")
        self.gambar_bola_napas(0.7)
        self.tombol_mulai_napas.config(state="normal")
        self.tombol_stop_napas.config(state="disabled")

    def buat_panel_health_reminder(self):
        panel = tk.Frame(
            self.area,
            bg="#E5EEFF",
            highlightbackground="#C8D8FF",
            highlightthickness=1,
            padx=18,
            pady=12,
        )
        panel.pack(fill="x", pady=(14, 6))

        tk.Label(
            panel,
            text="♧  Health Reminder",
            bg="#E5EEFF",
            fg="#172554",
            font=("Arial", 12, "bold"),
        ).pack(anchor="w")

        tk.Label(
            panel,
            text=self.health_reminder,
            bg="#E5EEFF",
            fg="#172554",
            font=("Arial", 10),
            wraplength=900,
            justify="left",
        ).pack(anchor="w", pady=(5, 0))

    def ubah_mode_grafik(self, mode):
        self.mode_grafik = mode

        tombol_aktif = {
            "bg": "#4382F4",
            "fg": "white",
            "activebackground": "#4382F4",
            "activeforeground": "white",
        }
        tombol_biasa = {
            "bg": "#EDF1F8",
            "fg": "#172554",
            "activebackground": "#DDE6F5",
            "activeforeground": "#172554",
        }

        self.tombol_tidur.config(
            **(tombol_aktif if mode == "tidur" else tombol_biasa)
        )
        self.tombol_air.config(
            **(tombol_aktif if mode == "air" else tombol_biasa)
        )
        self.tombol_mood.config(
            **(tombol_aktif if mode == "mood" else tombol_biasa)
        )

        self.gambar_grafik()

    def gambar_grafik(self):
        if not hasattr(self, "canvas_grafik"):
            return

        canvas = self.canvas_grafik
        canvas.delete("all")

        lebar = canvas.winfo_width()
        tinggi = canvas.winfo_height()

        if lebar <= 10 or tinggi <= 10:
            return

        hari_ini = date.today()
        tanggal_awal = hari_ini - timedelta(days=6)

        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT tanggal, jam_tidur, water_glasses, mood
            FROM health_daily
            WHERE username = ? AND tanggal BETWEEN ? AND ?
        """, (
            self.username,
            tanggal_awal.isoformat(),
            hari_ini.isoformat(),
        ))

        hasil = cursor.fetchall()
        conn.close()

        if self.mode_grafik == "mood":
            self.gambar_grafik_mood(canvas, hasil, lebar, tinggi)
            return

        data = {
            tanggal: (jam_tidur or 0, water_glasses or 0)
            for tanggal, jam_tidur, water_glasses, _mood in hasil
        }

        nilai = []
        label_hari = []
        nama_hari = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

        for i in range(7):
            tanggal = tanggal_awal + timedelta(days=i)
            tidur, air = data.get(tanggal.isoformat(), (0, 0))

            nilai.append(tidur if self.mode_grafik == "tidur" else air)
            label_hari.append(nama_hari[tanggal.weekday()])

        kiri = 48
        kanan = lebar - 20
        atas = 28
        bawah = tinggi - 35
        tinggi_plot = max(1, bawah - atas)

        nilai_maksimum = max(nilai, default=0)

        if self.mode_grafik == "tidur":
            nilai_maksimum = max(nilai_maksimum, 8)
            satuan = "jam tidur"
        else:
            nilai_maksimum = max(nilai_maksimum, 8)
            satuan = "gelas air"

        for i in range(5):
            pecahan = i / 4
            y = bawah - tinggi_plot * pecahan
            angka = nilai_maksimum * pecahan

            canvas.create_line(kiri, y, kanan, y, fill="#E5EAF3")
            canvas.create_text(
                kiri - 7,
                y,
                text=f"{angka:g}",
                anchor="e",
                fill="#64748B",
                font=("Arial", 8),
            )

        jarak = (kanan - kiri) / 7
        lebar_batang = min(42, jarak * 0.55)

        for i, angka in enumerate(nilai):
            tengah_x = kiri + jarak * (i + 0.5)
            tinggi_batang = (angka / nilai_maksimum) * tinggi_plot
            atas_batang = bawah - tinggi_batang

            if angka > 0:
                canvas.create_rectangle(
                    tengah_x - lebar_batang / 2,
                    atas_batang,
                    tengah_x + lebar_batang / 2,
                    bawah,
                    fill="#72A5FF",
                    outline="",
                )
                canvas.create_text(
                    tengah_x,
                    atas_batang - 12,
                    text=f"{angka:g}",
                    fill="#172554",
                    font=("Arial", 9, "bold"),
                )

            canvas.create_text(
                tengah_x,
                bawah + 17,
                text=label_hari[i],
                fill="#172554",
                font=("Arial", 9),
            )

        if not any(nilai):
            canvas.create_text(
                (kiri + kanan) / 2,
                (atas + bawah) / 2,
                text=(
                    f"Belum ada data {satuan}. "
                    "Tekan Catat untuk menambahkan data."
                ),
                fill="#64748B",
                font=("Arial", 10),
            )

    def gambar_grafik_mood(self, canvas, hasil, lebar, tinggi):
        jumlah_mood = {nama: 0 for nama in MOOD}

        for _tanggal, _tidur, _air, mood in hasil:
            if mood in jumlah_mood:
                jumlah_mood[mood] += 1

        if not any(jumlah_mood.values()):
            canvas.create_text(
                lebar / 2,
                tinggi / 2,
                text="Belum ada data mood minggu ini.",
                fill="#64748B",
                font=("Arial", 10),
            )
            return

        warna_mood = {
            "Sangat senang": "#16A34A",
            "Senang": "#65A30D",
            "Biasa saja": "#F59E0B",
            "Sedih": "#3B82F6",
            "Lelah": "#8B5CF6",
        }

        kiri = 48
        kanan = lebar - 16
        atas = 24
        bawah = tinggi - 48
        tinggi_plot = max(1, bawah - atas)

        nilai_maksimum = max(jumlah_mood.values(), default=1)
        nilai_maksimum = max(nilai_maksimum, 1)

        for i in range(5):
            pecahan = i / 4
            y = bawah - tinggi_plot * pecahan
            angka = nilai_maksimum * pecahan

            canvas.create_line(kiri, y, kanan, y, fill="#E5EAF3")
            canvas.create_text(
                kiri - 7,
                y,
                text=f"{angka:g}",
                anchor="e",
                fill="#64748B",
                font=("Arial", 8),
            )

        mood_items = list(MOOD.items())
        jarak = (kanan - kiri) / len(mood_items)
        lebar_batang = min(48, jarak * 0.55)

        for i, (nama, emoji) in enumerate(mood_items):
            jumlah = jumlah_mood[nama]
            tengah_x = kiri + jarak * (i + 0.5)
            tinggi_batang = (jumlah / nilai_maksimum) * tinggi_plot
            atas_batang = bawah - tinggi_batang

            if jumlah > 0:
                canvas.create_rectangle(
                    tengah_x - lebar_batang / 2,
                    atas_batang,
                    tengah_x + lebar_batang / 2,
                    bawah,
                    fill=warna_mood[nama],
                    outline="",
                )
                canvas.create_text(
                    tengah_x,
                    atas_batang - 12,
                    text=str(jumlah),
                    fill="#172554",
                    font=("Arial", 9, "bold"),
                )

            canvas.create_text(
                tengah_x,
                bawah + 22,
                text=f"{emoji} {nama}",
                width=jarak - 4,
                justify="center",
                fill="#172554",
                font=("Arial", 8),
            )

    def kembali(self):
        if self.napas_after_id is not None:
            self.after_cancel(self.napas_after_id)
            self.napas_after_id = None

        self.destroy()
        if self.on_back:
            self.on_back()
