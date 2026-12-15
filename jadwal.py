import json
import os
import sqlite3
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, simpledialog, ttk


APP_DIR = os.path.join(os.path.expanduser("~"), ".campus_life")
DB_PATH = os.path.join(APP_DIR, "campus_life.db")
SETTINGS_PATH = os.path.join(APP_DIR, "settings.json")

COLORS = {
    "background": "#f4f7fd",
    "surface": "#ffffff",
    "border": "#dce5f4",
    "text": "#182746",
    "muted": "#66738e",
    "blue": "#315de5",
    "sidebar": "#203f78",
    "green": "#13b88a",
}

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

JADWAL_AWAL = [
    ("PD_SENIN", "Pemrograman Dasar", 3, "E2.01.04", "Senin", "13:00", "15:30"),
    ("PD_KAMIS", "Pemrograman Dasar", 3, "E2.01.04", "Kamis", "13:00", "14:40"),
    ("MD_SEL", "Matematika Diskrit", 3, "E2.01.02", "Selasa", "07:00", "09:30"),
    ("AKSO_JUMAT", "Arsitektur Komputer dan Sistem Operasi", 3, "E2.01.09", "Jumat", "07:00", "09:30"),
    ("AM_RABU", "Aljabar Matriks", 3, "E2.01.08", "Rabu", "13:00", "15:30"),
    ("MTK_KAMIS", "Matematika Dasar", 3, "E2.01.06", "Kamis", "15:30", "18:00"),
    ("ING_SEL", "Bahasa Inggris", 2, "VIRTUAL", "Selasa", "14:40", "16:10"),
    ("AGAMA_SENIN", "Agama Islam", 2, "VIRTUAL", "Senin", "16:20", "18:00"),
]

JADWAL_DASHBOARD_IDS = (
    "PD_SENIN",
    "MD_SEL",
    "AKSO_JUMAT",
    "AM_RABU",
    "MTK_KAMIS",
)

WARNA_JADWAL = {
    "Pemrograman Dasar": "#4b8ff0",
    "Matematika Diskrit": "#9b59dd",
    "Arsitektur Komputer dan Sistem Operasi": "#2fbe91",
    "Aljabar Matriks": "#2fbe91",
    "Matematika Dasar": "#f39a42",
    "Bahasa Inggris": "#f39a42",
    "Agama Islam": "#2fbe91",
}

WARNA_MATKUL = {
    "Pemrograman Dasar": "#DBEAFE",
    "Matematika Diskrit": "#FEF3C7",
    "Arsitektur Komputer dan Sistem Operasi": "#FCE7F3",
    "Aljabar Matriks": "#DCFCE7",
    "Matematika Dasar": "#E0E7FF",
    "Bahasa Inggris": "#FFEDD5",
    "Agama Islam": "#D1FAE5",
}

STATUS_ABSENSI = {
    "Hadir": ("#10b981", "#d1fae5"),
    "Izin": ("#f59e0b", "#fef3c7"),
    "Sakit": ("#3b82f6", "#dbeafe"),
    "Alfa": ("#ef4444", "#fee2e2"),
}

BULAN_ID = [
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
]


def koneksi_database():
    os.makedirs(APP_DIR, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.execute("PRAGMA busy_timeout = 30000")
    return connection


def buat_tabel_jadwal():
    connection = koneksi_database()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS jadwal_kuliah (
            id_jadwal TEXT,
            username TEXT,
            mata_kuliah TEXT,
            sks INTEGER DEFAULT 0,
            kelas TEXT DEFAULT '',
            ruangan TEXT DEFAULT '',
            hari TEXT DEFAULT '',
            jam_mulai TEXT DEFAULT '',
            jam_selesai TEXT DEFAULT '',
            dosen TEXT DEFAULT ''
        )
        """
    )

    columns = {
        row[1]
        for row in connection.execute(
            "PRAGMA table_info(jadwal_kuliah)"
        ).fetchall()
    }
    if "dosen" not in columns:
        connection.execute(
            "ALTER TABLE jadwal_kuliah ADD COLUMN dosen TEXT DEFAULT ''"
        )

    connection.commit()
    connection.close()


def buat_tabel_absensi():
    connection = koneksi_database()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS absensi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            mata_kuliah TEXT NOT NULL,
            tanggal TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_absensi_user_matkul_tanggal
        ON absensi (username, mata_kuliah, tanggal)
        """
    )
    connection.commit()
    connection.close()


def reset_absensi_lama_satu_kali():
    """Menghapus data absensi lama satu kali, bukan pada setiap pembukaan."""
    connection = koneksi_database()
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS app_migrations (
                migration TEXT PRIMARY KEY
            )
            """
        )

        migration = "reset_absensi_ke_nol"
        sudah_reset = connection.execute(
            "SELECT 1 FROM app_migrations WHERE migration=?",
            (migration,),
        ).fetchone()

        if not sudah_reset:
            connection.execute("DELETE FROM absensi")
            connection.execute(
                "INSERT INTO app_migrations (migration) VALUES (?)",
                (migration,),
            )

        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()


class JadwalPage(tk.Frame):
    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg=COLORS["background"])

        self.username = username
        self.on_back = on_back
        self.settings = {}
        self.target = 80
        self.after_jam = None
        self.jadwal_terpilih_id = None
        self.popup_jadwal = None
        self.status = tk.StringVar(value="Hadir")
        self.show_all_history = False

        self.load_settings()
        buat_tabel_jadwal()
        buat_tabel_absensi()
        reset_absensi_lama_satu_kali()
        self.siapkan_jadwal_awal()

        self.buat_tampilan()
        self.tampilkan_jadwal()
        self.perbarui_data()
        self.perbarui_dashboard()
        self.perbarui_jam()
        self.pilih_tab("Dashboard")
        self.bind("<Destroy>", self.hentikan_timer)

    def load_settings(self):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as file:
                settings = json.load(file)

            if isinstance(settings, dict):
                self.settings = settings
                self.target = int(settings.get("attendance_target", 80))
        except FileNotFoundError:
            self.settings = {}
        except (json.JSONDecodeError, ValueError) as error:
            messagebox.showwarning(
                "Pengaturan",
                f"Pengaturan tidak dapat dibaca. Target bawaan digunakan.\n\n{error}",
                parent=self,
            )

    def siapkan_jadwal_awal(self):
        connection = koneksi_database()
        jumlah = connection.execute(
            "SELECT COUNT(*) FROM jadwal_kuliah WHERE username=?",
            (self.username,),
        ).fetchone()[0]

        if jumlah == 0:
            connection.executemany(
                """
                INSERT INTO jadwal_kuliah (
                    id_jadwal, username, mata_kuliah, sks,
                    ruangan, hari, jam_mulai, jam_selesai, dosen
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        item[0], self.username, item[1], item[2],
                        item[3], item[4], item[5], item[6], "",
                    )
                    for item in JADWAL_AWAL
                ],
            )

        connection.commit()
        connection.close()

    def buat_tampilan(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Schedule.Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#DCEAE2",
            foreground="#173F3C",
            relief="flat",
        )
        style.configure(
            "Schedule.Treeview",
            font=("Segoe UI", 9),
            rowheight=32,
            background="#FFFEFA",
            foreground="#263C39",
            fieldbackground="#FFFEFA",
            borderwidth=0,
        )
        style.map(
            "Schedule.Treeview",
            background=[("selected", "#C6DDD1")],
            foreground=[("selected", "#173F3C")],
        )

        shell = tk.Frame(self, bg=COLORS["background"])
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg=COLORS["sidebar"], width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="🎓",
            font=("Segoe UI Emoji", 30),
            fg="#73b6fa",
            bg=COLORS["sidebar"],
        ).pack(pady=(24, 4))
        tk.Label(
            sidebar,
            text="CAMPUS\nLIFE",
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg=COLORS["sidebar"],
            justify="center",
        ).pack(pady=(0, 24))

        tk.Button(
            sidebar,
            text="←  Dashboard Utama",
            command=self.kembali_dashboard,
            anchor="w",
            font=("Segoe UI", 9, "bold"),
            fg="white",
            bg="#31558D",
            activebackground="#426BA8",
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=12,
            pady=9,
            cursor="hand2",
        ).pack(fill="x", padx=12, pady=(0, 18))

        tk.Label(
            sidebar,
            text="MENU",
            font=("Segoe UI", 8, "bold"),
            fg="#aebfdd",
            bg=COLORS["sidebar"],
        ).pack(anchor="w", padx=18, pady=(0, 6))

        self.sidebar_buttons = {}
        for label, page in [
            ("⌂  Dashboard", "Dashboard"),
            ("▦  Jadwal Kuliah", "Jadwal Kuliah"),
            ("✓  Absensi", "Absensi"),
        ]:
            button = tk.Button(
                sidebar,
                text=label,
                command=lambda selected=page: self.pilih_tab(selected),
                anchor="w",
                font=("Segoe UI", 9, "bold"),
                fg="#dce6f8",
                bg=COLORS["sidebar"],
                activebackground="#5175c4",
                activeforeground="white",
                relief="flat",
                bd=0,
                padx=12,
                pady=9,
                cursor="hand2",
            )
            button.pack(fill="x", padx=12, pady=3)
            self.sidebar_buttons[page] = button

        content = tk.Frame(shell, bg=COLORS["background"])
        content.pack(side="left", fill="both", expand=True)

        self.tabs = ttk.Notebook(content)
        self.tabs.pack(fill="both", expand=True)
        self.tabs.bind(
            "<<NotebookTabChanged>>",
            lambda event: self.perbarui_sidebar(),
        )

        self.dashboard_tab = tk.Frame(
            self.tabs, bg=COLORS["background"]
        )
        self.schedule_tab = tk.Frame(self.tabs, bg="#F7F5EF")
        self.absensi_tab = tk.Frame(
            self.tabs, bg=COLORS["background"]
        )

        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.schedule_tab, text="Jadwal Kuliah")
        self.tabs.add(self.absensi_tab, text="Absensi")

        self.buat_scroll_absensi()
        self.buat_tampilan_dashboard()
        self.buat_tampilan_jadwal()
        self.buat_tampilan_absensi()

    def buat_scroll_absensi(self):
        self.absensi_tab.grid_rowconfigure(0, weight=1)
        self.absensi_tab.grid_columnconfigure(0, weight=1)

        self.absensi_canvas = tk.Canvas(
            self.absensi_tab,
            bg=COLORS["background"],
            highlightthickness=0,
        )
        self.absensi_canvas.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(
            self.absensi_tab,
            orient="vertical",
            command=self.absensi_canvas.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.absensi_canvas.configure(yscrollcommand=scrollbar.set)

        self.absensi_content = tk.Frame(
            self.absensi_canvas,
            bg=COLORS["background"],
        )
        self.absensi_window = self.absensi_canvas.create_window(
            (0, 0),
            window=self.absensi_content,
            anchor="nw",
        )

        self.absensi_content.bind(
            "<Configure>",
            lambda event: self.absensi_canvas.configure(
                scrollregion=self.absensi_canvas.bbox("all")
            ),
        )
        self.absensi_canvas.bind(
            "<Configure>",
            lambda event: self.absensi_canvas.itemconfigure(
                self.absensi_window,
                width=event.width,
            ),
        )

    def pilih_tab(self, nama):
        index = {
            "Dashboard": 0,
            "Jadwal Kuliah": 1,
            "Absensi": 2,
        }.get(nama, 0)
        self.tabs.select(index)
        self.perbarui_sidebar(nama)

    def perbarui_sidebar(self, nama=None):
        if nama is None:
            selected_tab = self.tabs.select()
            if not selected_tab:
                return
            nama = self.tabs.tab(selected_tab, "text")

        for page, button in self.sidebar_buttons.items():
            selected = page == nama
            button.configure(
                bg="#5277c7" if selected else COLORS["sidebar"],
                fg="white" if selected else "#dce6f8",
            )

    def kembali_dashboard(self):
        if self.on_back:
            self.on_back()

    def make_card(self, parent, padx=14, pady=12):
        return tk.Frame(
            parent,
            bg="white",
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=padx,
            pady=pady,
        )

    def buat_tampilan_dashboard(self):
        page = self.dashboard_tab
        page.grid_columnconfigure(0, weight=1)
        page.grid_columnconfigure(1, weight=1)
        page.grid_rowconfigure(2, weight=1)

        header = tk.Frame(
            page, bg=COLORS["background"], padx=20, pady=16
        )
        header.grid(row=0, column=0, columnspan=2, sticky="ew")

        tk.Label(
            header,
            text="Halo, Mahasiswa! 👋",
            font=("Segoe UI", 20, "bold"),
            fg=COLORS["text"],
            bg=COLORS["background"],
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Semangat menjalani perkuliahan hari ini!",
            font=("Segoe UI", 11),
            fg="#52617a",
            bg=COLORS["background"],
        ).pack(anchor="w")

        summary = tk.Frame(page, bg=COLORS["background"])
        summary.grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=14
        )
        for column in range(3):
            summary.grid_columnconfigure(
                column, weight=1, uniform="summary"
            )

        self.dashboard_summary = []
        summary_items = [
            ("📘", "Total Mata Kuliah", "0 Mata Kuliah", "#edf3ff"),
            ("★", "Total SKS", "0 SKS", "#fff4ec"),
            ("◌", "Kehadiran", "0%", "#eaf9f5"),
        ]

        for column, (icon, title, initial, tint) in enumerate(summary_items):
            tile = tk.Frame(
                summary,
                bg=tint,
                highlightbackground=COLORS["border"],
                highlightthickness=1,
                padx=12,
                pady=12,
            )
            tile.grid(row=0, column=column, sticky="ew", padx=6, pady=6)

            tk.Label(
                tile,
                text=icon,
                font=("Segoe UI Emoji", 23, "bold"),
                fg=COLORS["blue"],
                bg=tint,
            ).pack(side="left", padx=(2, 10))

            text = tk.Frame(tile, bg=tint)
            text.pack(side="left", fill="y")
            tk.Label(
                text,
                text=title,
                font=("Segoe UI", 9, "bold"),
                fg=COLORS["text"],
                bg=tint,
            ).pack(anchor="w")

            value_label = tk.Label(
                text,
                text=initial,
                font=("Segoe UI", 12, "bold"),
                fg=COLORS["text"],
                bg=tint,
            )
            value_label.pack(anchor="w")

            target_label = None
            if title == "Kehadiran":
                target_label = tk.Label(
                    text,
                    text=f"(Target: {self.target}%)",
                    font=("Segoe UI", 8),
                    fg=COLORS["muted"],
                    bg=tint,
                )
                target_label.pack(anchor="w")

            self.dashboard_summary.append((value_label, target_label))

        weekly_card = self.make_card(page)
        weekly_card.grid(row=2, column=0, sticky="nsew", padx=6, pady=6)
        weekly_card.grid_columnconfigure(0, weight=1)
        weekly_card.grid_rowconfigure(1, weight=1)

        weekly_header = tk.Frame(weekly_card, bg="white")
        weekly_header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        weekly_header.grid_columnconfigure(0, weight=1)

        tk.Label(
            weekly_header,
            text="▦  Jadwal Mingguan",
            font=("Segoe UI", 12, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=0, column=0, sticky="w")

        tk.Button(
            weekly_header,
            text="Lihat Semua →",
            command=lambda: self.pilih_tab("Jadwal Kuliah"),
            font=("Segoe UI", 9, "bold"),
            fg=COLORS["blue"],
            bg="white",
            relief="flat",
            cursor="hand2",
        ).grid(row=0, column=1, sticky="e")

        self.dashboard_weekly_rows = tk.Frame(
            weekly_card, bg="white"
        )
        self.dashboard_weekly_rows.grid(
            row=1, column=0, sticky="nsew"
        )

        right = tk.Frame(page, bg=COLORS["background"])
        right.grid(row=2, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)

        today_card = self.make_card(right)
        today_card.grid(row=0, column=0, sticky="ew", padx=6, pady=6)

        tk.Label(
            today_card,
            text="📚  Jadwal Hari Ini",
            font=("Segoe UI", 12, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).pack(anchor="w", pady=(0, 8))

        self.dashboard_today_label = tk.Label(
            today_card,
            text="Tidak ada kuliah hari ini.",
            font=("Segoe UI", 9),
            fg="#6E5B3E",
            bg="#FFF2D9",
            anchor="w",
            justify="left",
            padx=10,
            pady=9,
        )
        self.dashboard_today_label.pack(fill="x")

        target_card = self.make_card(right)
        target_card.grid(row=1, column=0, sticky="ew", padx=6, pady=6)
        target_card.grid_columnconfigure(0, weight=1)

        target_header = tk.Frame(target_card, bg="white")
        target_header.grid(row=0, column=0, sticky="ew")
        target_header.grid_columnconfigure(0, weight=1)

        tk.Label(
            target_header,
            text="◎  Target Kehadiran",
            font=("Segoe UI", 12, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=0, column=0, sticky="w")

        tk.Button(
            target_header,
            text="Atur Target →",
            command=self.configure_target,
            font=("Segoe UI", 9, "bold"),
            fg=COLORS["blue"],
            bg="white",
            relief="flat",
            cursor="hand2",
        ).grid(row=0, column=1, sticky="e")

        progress_row = tk.Frame(target_card, bg="white")
        progress_row.grid(row=1, column=0, sticky="ew", pady=(12, 4))
        progress_row.grid_columnconfigure(0, weight=1)

        self.dashboard_progress = ttk.Progressbar(
            progress_row,
            maximum=100,
            value=0,
            mode="determinate",
        )
        self.dashboard_progress.grid(
            row=0, column=0, sticky="ew", padx=(0, 10)
        )

        self.dashboard_progress_label = tk.Label(
            progress_row,
            text="0%",
            font=("Segoe UI", 13, "bold"),
            fg=COLORS["text"],
            bg="white",
        )
        self.dashboard_progress_label.grid(row=0, column=1)

    def perbarui_dashboard(self):
        connection = koneksi_database()

        placeholders = ",".join("?" for _ in JADWAL_DASHBOARD_IDS)
        dashboard_courses = connection.execute(
            f"""
            SELECT mata_kuliah, MAX(sks)
            FROM jadwal_kuliah
            WHERE username=? AND id_jadwal IN ({placeholders})
            GROUP BY mata_kuliah
            """,
            (self.username, *JADWAL_DASHBOARD_IDS),
        ).fetchall()

        attendance = connection.execute(
            """
            SELECT COUNT(*),
                   SUM(CASE WHEN status='Hadir' THEN 1 ELSE 0 END)
            FROM absensi
            WHERE username=?
            """,
            (self.username,),
        ).fetchone()

        today_name = HARI[datetime.now().weekday()]
        today_courses = connection.execute(
            """
            SELECT mata_kuliah, jam_mulai, jam_selesai, ruangan
            FROM jadwal_kuliah
            WHERE username=? AND hari=?
            ORDER BY jam_mulai
            """,
            (self.username, today_name),
        ).fetchall()

        weekly_courses = connection.execute(
            f"""
            SELECT id_jadwal, mata_kuliah, sks, hari,
                   jam_mulai, jam_selesai, ruangan
            FROM jadwal_kuliah
            WHERE username=? AND id_jadwal IN ({placeholders})
            ORDER BY CASE hari
                WHEN 'Senin' THEN 1
                WHEN 'Selasa' THEN 2
                WHEN 'Rabu' THEN 3
                WHEN 'Kamis' THEN 4
                WHEN 'Jumat' THEN 5
                ELSE 6
            END, jam_mulai
            """,
            (self.username, *JADWAL_DASHBOARD_IDS),
        ).fetchall()

        connection.close()

        total_absensi = attendance[0] or 0
        hadir = attendance[1] or 0
        percentage = round(hadir / total_absensi * 100) if total_absensi else 0
        total_sks = sum(row[1] or 0 for row in dashboard_courses)

        self.dashboard_summary[0][0].config(text="7 Mata Kuliah")
        self.dashboard_summary[1][0].config(text=f"{total_sks} SKS")
        self.dashboard_summary[2][0].config(text=f"{percentage}%")
        self.dashboard_summary[2][1].config(
            text=f"(Target: {self.target}%)"
        )

        self.dashboard_progress.configure(value=percentage)
        self.dashboard_progress_label.config(text=f"{percentage}%")

        today_text = [
            f"{course} ({start}-{end}, {room})"
            for course, start, end, room in today_courses
        ]
        self.dashboard_today_label.config(
            text="\n".join(today_text)
            if today_text else "Tidak ada kuliah hari ini."
        )

        for child in self.dashboard_weekly_rows.winfo_children():
            child.destroy()

        monday = datetime.now().date() - timedelta(
            days=datetime.now().weekday()
        )

        for _, course, sks, day, start, end, room in weekly_courses:
            date = monday + timedelta(days=HARI.index(day))
            date_label = f"{date.day} {BULAN_ID[date.month - 1]}"
            color = WARNA_JADWAL.get(course, "#4b8ff0")

            row = tk.Frame(
                self.dashboard_weekly_rows,
                bg="#fbfcff",
                highlightbackground="#e7edf7",
                highlightthickness=1,
                padx=7,
                pady=5,
            )
            row.pack(fill="x", pady=2)

            day_box = tk.Frame(
                row,
                bg="#eef3fc",
                width=64,
            )
            day_box.pack(side="left", fill="y", padx=(0, 8))
            day_box.pack_propagate(False)

            tk.Label(
                day_box,
                text=day[:3],
                font=("Segoe UI", 9, "bold"),
                fg=COLORS["text"],
                bg="#eef3fc",
            ).pack(anchor="w", padx=8, pady=(4, 0))

            tk.Label(
                day_box,
                text=date_label,
                font=("Segoe UI", 8),
                fg=COLORS["muted"],
                bg="#eef3fc",
            ).pack(anchor="w", padx=8)

            tk.Frame(
                row,
                bg=color,
                width=5,
            ).pack(side="left", fill="y", padx=(0, 10))

            info = tk.Frame(row, bg="#fbfcff")
            info.pack(side="left", fill="both", expand=True)

            tk.Label(
                info,
                text=course,
                font=("Segoe UI", 9, "bold"),
                fg=COLORS["text"],
                bg="#fbfcff",
                anchor="w",
            ).pack(fill="x")

            tk.Label(
                info,
                text=f"{start} – {end}  •  {room}",
                font=("Segoe UI", 8),
                fg=COLORS["muted"],
                bg="#fbfcff",
                anchor="w",
            ).pack(fill="x")

    def configure_target(self):
        value = simpledialog.askinteger(
            "Atur Target Kehadiran",
            "Masukkan target kehadiran (1–100%):",
            parent=self.winfo_toplevel(),
            minvalue=1,
            maxvalue=100,
            initialvalue=self.target,
        )
        if value is None:
            return

        self.target = value
        self.settings["attendance_target"] = value
        self.settings["updated_at"] = datetime.now().isoformat(
            timespec="seconds"
        )

        try:
            os.makedirs(APP_DIR, exist_ok=True)
            with open(SETTINGS_PATH, "w", encoding="utf-8") as file:
                json.dump(self.settings, file, ensure_ascii=False, indent=2)
        except OSError as error:
            messagebox.showerror(
                "Gagal menyimpan",
                f"Pengaturan tidak dapat disimpan:\n{error}",
                parent=self.winfo_toplevel(),
            )
            return

        self.perbarui_dashboard()

    def buat_tampilan_jadwal(self):
        header = tk.Frame(self.schedule_tab, bg="#FFFEFA", height=72)
        header.pack(fill="x")
        header.pack_propagate(False)

        logo = tk.Frame(header, bg="#FFFEFA")
        logo.pack(side="left", padx=(18, 12))
        tk.Label(
            logo,
            text="🎓",
            font=("Segoe UI Emoji", 26),
            bg="#FFFEFA",
            fg="#28736B",
        ).pack(side="left", padx=(0, 8))
        tk.Label(
            logo,
            text="CAMPUS\nLIFE",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFEFA",
            fg="#173F3C",
            justify="left",
        ).pack(side="left")

        tk.Frame(
            header, bg="#D9E2DA", width=2, height=45
        ).pack(side="left", padx=12)

        title = tk.Frame(header, bg="#FFFEFA")
        title.pack(side="left", fill="y", pady=12)
        tk.Label(
            title,
            text="Jadwal Kuliah",
            font=("Segoe UI", 16, "bold"),
            bg="#FFFEFA",
            fg="#173F3C",
        ).pack(anchor="w")
        tk.Label(
            title,
            text="Kelola jadwal perkuliahanmu dengan mudah!",
            font=("Segoe UI", 9),
            bg="#FFFEFA",
            fg="#71827B",
        ).pack(anchor="w", pady=(2, 0))

        content = tk.Frame(
            self.schedule_tab, bg="#F7F5EF", padx=14, pady=12
        )
        content.pack(fill="both", expand=True)

        hero = tk.Frame(content, bg="#F7F5EF")
        hero.pack(fill="x", pady=(0, 12))
        hero.grid_columnconfigure(0, weight=1, uniform="hero")
        hero.grid_columnconfigure(1, weight=1, uniform="hero")

        current = tk.Frame(
            hero, bg="#28736B", highlightbackground="#DADFD7",
            highlightthickness=1, padx=16, pady=12,
        )
        current.grid(row=0, column=0, sticky="nsew", padx=5)
        tk.Label(
            current, text="◷  WAKTU SEKARANG", bg="#28736B",
            fg="white", font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        self.label_jam = tk.Label(
            current, text="00:00:00", bg="#28736B",
            fg="white", font=("Segoe UI", 25, "bold"),
        )
        self.label_jam.pack(anchor="w", pady=(3, 0))
        self.label_tanggal = tk.Label(
            current, text="", bg="#28736B",
            fg="#E1F2E8", font=("Segoe UI", 9),
        )
        self.label_tanggal.pack(anchor="w", pady=(2, 0))

        today = tk.Frame(
            hero, bg="white", highlightbackground="#DADFD7",
            highlightthickness=1, padx=14, pady=12,
        )
        today.grid(row=0, column=1, sticky="nsew", padx=5)
        tk.Label(
            today, text="📚  KULIAH HARI INI", bg="white",
            fg="#28736B", font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 7))
        self.label_hari_ini = tk.Label(
            today,
            text="Tidak ada kuliah hari ini.",
            bg="#FFF2D9",
            fg="#6E5B3E",
            font=("Segoe UI", 9),
            anchor="w",
            justify="left",
            wraplength=420,
            padx=10,
            pady=9,
        )
        self.label_hari_ini.pack(fill="x")

        tomorrow = tk.Frame(
            content, bg="white", highlightbackground="#DADFD7",
            highlightthickness=1, padx=14, pady=10,
        )
        tomorrow.pack(fill="x", padx=5, pady=(0, 12))
        tk.Label(
            tomorrow, text="▣  JADWAL BESOK", bg="white",
            fg="#28736B", font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 6))
        self.label_jadwal_besok = tk.Label(
            tomorrow,
            text="Tidak ada kuliah besok.",
            bg="#E8F0E9",
            fg="#365B50",
            font=("Segoe UI", 9),
            anchor="w",
            justify="left",
            padx=10,
            pady=8,
        )
        self.label_jadwal_besok.pack(fill="x")

        panel = tk.Frame(
            content, bg="white", highlightbackground="#DADFD7",
            highlightthickness=1,
        )
        panel.pack(fill="both", expand=True, padx=5)

        toolbar = tk.Frame(panel, bg="#28736B")
        toolbar.pack(fill="x")
        tk.Label(
            toolbar,
            text="▦  DAFTAR JADWAL KULIAH",
            bg="#28736B",
            fg="white",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left", padx=14, pady=10)
        tk.Button(
            toolbar,
            text="✎ Edit Jadwal",
            command=self.buka_popup_jadwal,
            bg="#D6EBDD",
            fg="#365B50",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=6,
            cursor="hand2",
        ).pack(side="right", padx=10, pady=5)

        tk.Label(
            panel,
            text="Pilih jadwal yang ingin diubah, kemudian klik tombol Edit Jadwal.",
            bg="white",
            fg="#84918A",
            font=("Segoe UI", 8),
        ).pack(anchor="w", padx=12, pady=(8, 4))

        table_frame = tk.Frame(panel, bg="white")
        table_frame.pack(fill="both", expand=True, padx=12, pady=(0, 5))
        columns = (
            "matkul", "sks", "semester", "dosen",
            "ruangan", "hari", "waktu",
        )
        self.tabel_jadwal = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10,
            style="Schedule.Treeview",
        )
        for key, heading, width, anchor in [
            ("matkul", "Mata Kuliah", 220, "w"),
            ("sks", "SKS", 50, "center"),
            ("semester", "Semester", 90, "center"),
            ("dosen", "Nama Dosen", 150, "center"),
            ("ruangan", "Ruangan", 100, "center"),
            ("hari", "Hari", 85, "center"),
            ("waktu", "Jam Kuliah", 120, "center"),
        ]:
            self.tabel_jadwal.heading(key, text=heading)
            self.tabel_jadwal.column(key, width=width, anchor=anchor)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tabel_jadwal.yview,
        )
        self.tabel_jadwal.configure(yscrollcommand=scrollbar.set)
        self.tabel_jadwal.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tabel_jadwal.bind("<<TreeviewSelect>>", self.pilih_jadwal)
        self.tabel_jadwal.bind(
            "<Double-1>", lambda event: self.buka_popup_jadwal()
        )

        self.label_pesan_jadwal = tk.Label(
            panel,
            text="",
            bg="white",
            fg="#28736B",
            font=("Segoe UI", 9, "bold"),
        )
        self.label_pesan_jadwal.pack(anchor="w", padx=14, pady=(0, 8))

    def tampilkan_jadwal(self):
        for item in self.tabel_jadwal.get_children():
            self.tabel_jadwal.delete(item)

        connection = koneksi_database()
        rows = connection.execute(
            """
            SELECT id_jadwal, mata_kuliah, sks, ruangan, hari,
                   jam_mulai, jam_selesai, dosen
            FROM jadwal_kuliah
            WHERE username=?
            """,
            (self.username,),
        ).fetchall()
        connection.close()

        rows.sort(
            key=lambda row: (
                HARI.index(row[4]) if row[4] in HARI else 99,
                row[5] or "",
            )
        )

        hari_ini = HARI[datetime.now().weekday()]
        self.tabel_jadwal.tag_configure(
            "hari_ini",
            background="#BFDBFE",
            foreground="#1E293B",
            font=("Segoe UI", 9, "bold"),
        )

        for row in rows:
            id_jadwal, course, sks, room, day, start, end, dosen = row
            tag = "matkul_" + course.replace(" ", "_")
            self.tabel_jadwal.tag_configure(
                tag,
                background=WARNA_MATKUL.get(course, "white"),
                foreground="#1E293B",
            )
            if day == hari_ini:
                tag = "hari_ini"

            self.tabel_jadwal.insert(
                "",
                "end",
                iid=id_jadwal,
                values=(
                    course, sks, "Semester 1", dosen or "-",
                    room, day, f"{start} - {end}",
                ),
                tags=(tag,),
            )

        today_courses = [
            f"{row[1]} ({row[5]}-{row[6]}, {row[3]})"
            for row in rows if row[4] == hari_ini
        ]
        self.label_hari_ini.config(
            text="\n".join(today_courses)
            if today_courses else "Tidak ada kuliah hari ini."
        )

        besok = HARI[(datetime.now().weekday() + 1) % 7]
        tomorrow_courses = [
            f"{row[1]} ({row[5]}-{row[6]}, {row[3]})"
            for row in rows if row[4] == besok
        ]
        self.label_jadwal_besok.config(
            text="\n".join(tomorrow_courses)
            if tomorrow_courses else "Tidak ada kuliah besok."
        )
        self.perbarui_dashboard()

    def perbarui_jam(self):
        now = datetime.now()
        self.label_jam.config(text=now.strftime("%H:%M:%S"))
        self.label_tanggal.config(text=now.strftime("%A, %d-%m-%Y"))
        self.after_jam = self.after(1000, self.perbarui_jam)

    def hentikan_timer(self, event):
        if event.widget is self and self.after_jam:
            try:
                self.after_cancel(self.after_jam)
            except tk.TclError:
                pass
            self.after_jam = None

    def pilih_jadwal(self, event=None):
        selection = self.tabel_jadwal.selection()
        if not selection:
            return

        self.jadwal_terpilih_id = selection[0]
        values = self.tabel_jadwal.item(selection[0], "values")
        self.label_pesan_jadwal.config(
            text=f"Jadwal terpilih: {values[0]}",
            fg="#28736B",
        )

    def buka_popup_jadwal(self):
        selection = self.tabel_jadwal.selection()
        if not selection:
            messagebox.showinfo(
                "Info",
                "Pilih jadwal yang ingin diedit terlebih dahulu.",
                parent=self,
            )
            return

        if self.popup_jadwal and self.popup_jadwal.winfo_exists():
            self.popup_jadwal.lift()
            self.popup_jadwal.focus_force()
            return

        self.jadwal_terpilih_id = selection[0]
        values = self.tabel_jadwal.item(self.jadwal_terpilih_id, "values")
        course = values[0]
        dosen = "" if values[3] == "-" else values[3]
        room = values[4]
        day = values[5]
        start, end = [part.strip() for part in values[6].split("-")]

        popup = tk.Toplevel(self)
        self.popup_jadwal = popup
        popup.title("Edit Jadwal Kuliah")
        popup.configure(bg="white")
        popup.resizable(False, False)
        popup.transient(self.winfo_toplevel())
        popup.grab_set()
        popup.geometry("360x440")

        tk.Label(
            popup,
            text=f"Edit Jadwal — {course}",
            bg="#28736B",
            fg="white",
            font=("Segoe UI", 12, "bold"),
            padx=16,
            pady=12,
            wraplength=330,
        ).pack(fill="x")

        form = tk.Frame(popup, bg="white", padx=20, pady=12)
        form.pack(fill="both", expand=True)

        def add_label(text):
            tk.Label(
                form,
                text=text,
                bg="white",
                fg="#243247",
                font=("Segoe UI", 9, "bold"),
            ).pack(anchor="w", pady=(5, 2))

        add_label("Semester")
        semester = ttk.Entry(form, state="readonly")
        semester.pack(fill="x")
        semester.configure(state="normal")
        semester.insert(0, "Semester 1")
        semester.configure(state="readonly")

        add_label("Nama Dosen")
        self.edit_dosen = ttk.Entry(form)
        self.edit_dosen.pack(fill="x")
        self.edit_dosen.insert(0, dosen)

        add_label("Ruangan")
        self.edit_ruangan = ttk.Entry(form)
        self.edit_ruangan.pack(fill="x")
        self.edit_ruangan.insert(0, room)

        add_label("Hari")
        self.edit_hari = ttk.Combobox(
            form, values=HARI, state="readonly"
        )
        self.edit_hari.pack(fill="x")
        self.edit_hari.set(day)

        time_row = tk.Frame(form, bg="white")
        time_row.pack(fill="x", pady=(5, 0))
        start_frame = tk.Frame(time_row, bg="white")
        start_frame.pack(side="left", fill="x", expand=True, padx=(0, 5))
        end_frame = tk.Frame(time_row, bg="white")
        end_frame.pack(side="left", fill="x", expand=True, padx=(5, 0))

        tk.Label(
            start_frame, text="Jam Mulai", bg="white",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        self.edit_mulai = ttk.Entry(start_frame)
        self.edit_mulai.pack(fill="x", pady=(2, 0))
        self.edit_mulai.insert(0, start)

        tk.Label(
            end_frame, text="Jam Selesai", bg="white",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        self.edit_selesai = ttk.Entry(end_frame)
        self.edit_selesai.pack(fill="x", pady=(2, 0))
        self.edit_selesai.insert(0, end)

        tk.Button(
            form,
            text="Simpan Perubahan",
            command=self.simpan_perubahan_jadwal,
            bg="#28736B",
            fg="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=9,
            cursor="hand2",
        ).pack(fill="x", pady=(14, 0))

    def simpan_perubahan_jadwal(self):
        dosen = self.edit_dosen.get().strip()
        room = self.edit_ruangan.get().strip()
        day = self.edit_hari.get().strip()
        start = self.edit_mulai.get().strip()
        end = self.edit_selesai.get().strip()

        if not all((dosen, room, day, start, end)):
            messagebox.showwarning(
                "Peringatan",
                "Semua kolom harus diisi.",
                parent=self.popup_jadwal,
            )
            return

        try:
            mulai = datetime.strptime(start, "%H:%M")
            selesai = datetime.strptime(end, "%H:%M")
            if selesai <= mulai:
                messagebox.showwarning(
                    "Waktu Tidak Valid",
                    "Jam selesai harus lebih besar dari jam mulai.",
                    parent=self.popup_jadwal,
                )
                return
        except ValueError:
            messagebox.showwarning(
                "Format Salah",
                "Gunakan format HH:MM, contoh 13:00.",
                parent=self.popup_jadwal,
            )
            return

        connection = koneksi_database()
        try:
            connection.execute(
                """
                UPDATE jadwal_kuliah
                SET dosen=?, ruangan=?, hari=?, jam_mulai=?, jam_selesai=?
                WHERE id_jadwal=? AND username=?
                """,
                (
                    dosen, room, day, start, end,
                    self.jadwal_terpilih_id, self.username,
                ),
            )
            connection.commit()
        except sqlite3.Error as error:
            connection.rollback()
            messagebox.showerror(
                "Database Error",
                f"Gagal menyimpan jadwal:\n{error}",
                parent=self.popup_jadwal,
            )
            return
        finally:
            connection.close()

        self.popup_jadwal.destroy()
        self.popup_jadwal = None
        self.tampilkan_jadwal()
        self.label_pesan_jadwal.config(
            text="Perubahan jadwal berhasil disimpan!",
            fg="#15803D",
        )

    def buat_tampilan_absensi(self):
        parent = self.absensi_content
        parent.grid_columnconfigure(0, weight=1)

        header = tk.Frame(parent, bg=COLORS["background"])
        header.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 12))
        header.grid_columnconfigure(0, weight=1)

        tk.Label(
            header,
            text="Absensi Perkuliahan",
            font=("Segoe UI", 19, "bold"),
            fg=COLORS["text"],
            bg=COLORS["background"],
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            header,
            text="Catat kehadiran dan pantau persentase kehadiranmu!",
            font=("Segoe UI", 9),
            fg=COLORS["muted"],
            bg=COLORS["background"],
        ).grid(row=1, column=0, sticky="w")

        overview = tk.Frame(parent, bg=COLORS["background"])
        overview.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))
        overview.grid_columnconfigure(0, weight=1, uniform="overview")
        overview.grid_columnconfigure(1, weight=1, uniform="overview")

        percent_card = self.make_card(overview)
        percent_card.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        self.ring = tk.Canvas(
            percent_card,
            width=100,
            height=100,
            bg="white",
            highlightthickness=0,
        )
        self.ring.pack(side="left", padx=(6, 12))

        percent_text = tk.Frame(percent_card, bg="white")
        percent_text.pack(side="left", fill="both", expand=True)
        tk.Label(
            percent_text,
            text="Persentase Kehadiran",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).pack(anchor="w", pady=(14, 3))

        self.percent_label = tk.Label(
            percent_text,
            text="0%",
            font=("Segoe UI", 16, "bold"),
            fg=COLORS["text"],
            bg="white",
        )
        self.percent_label.pack(anchor="w")
        tk.Label(
            percent_text,
            text="Semester Ini",
            font=("Segoe UI", 8),
            fg=COLORS["muted"],
            bg="white",
        ).pack(anchor="w")

        counts_card = self.make_card(overview)
        counts_card.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        self.status_count_labels = {}

        for row, name in enumerate(STATUS_ABSENSI):
            color, _ = STATUS_ABSENSI[name]
            tk.Label(
                counts_card,
                text="●",
                font=("Segoe UI", 10, "bold"),
                fg=color,
                bg="white",
            ).grid(row=row, column=0, sticky="w", padx=(5, 8), pady=3)
            tk.Label(
                counts_card,
                text=name,
                font=("Segoe UI", 9),
                fg=COLORS["text"],
                bg="white",
            ).grid(row=row, column=1, sticky="w", pady=3)

            value = tk.Label(
                counts_card,
                text="0",
                font=("Segoe UI", 9, "bold"),
                fg=COLORS["text"],
                bg="white",
            )
            value.grid(row=row, column=2, sticky="e", padx=8, pady=3)
            self.status_count_labels[name] = value

        counts_card.grid_columnconfigure(1, weight=1)

        columns = tk.Frame(parent, bg=COLORS["background"])
        columns.grid(row=2, column=0, sticky="ew", padx=14)
        columns.grid_columnconfigure(0, weight=1, uniform="columns")
        columns.grid_columnconfigure(1, weight=1, uniform="columns")
        self.buat_form_absensi(columns)
        self.buat_riwayat_absensi(columns)

        course_card = self.make_card(parent)
        course_card.grid(
            row=3, column=0, sticky="ew", padx=14, pady=(10, 12)
        )
        course_card.grid_columnconfigure(0, weight=1)

        tk.Label(
            course_card,
            text="▥  Rekap Kehadiran per Mata Kuliah",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.course_rows = tk.Frame(course_card, bg="white")
        self.course_rows.grid(row=1, column=0, sticky="ew")
        self.course_rows.grid_columnconfigure(1, weight=1)

    def buat_form_absensi(self, parent):
        card = self.make_card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        card.grid_columnconfigure(0, weight=1)

        tk.Label(
            card,
            text="▣  Catat Absensi",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=0, column=0, sticky="w", pady=(0, 9))

        tk.Label(
            card,
            text="Mata Kuliah",
            font=("Segoe UI", 8, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=1, column=0, sticky="w")

        courses = list(dict.fromkeys(item[1] for item in JADWAL_AWAL))
        self.course_choice = ttk.Combobox(
            card,
            values=courses,
            state="readonly",
            font=("Segoe UI", 8),
        )
        self.course_choice.grid(row=2, column=0, sticky="ew", pady=(3, 8))
        self.course_choice.current(0)

        tk.Label(
            card,
            text="Tanggal (YYYY-MM-DD)",
            font=("Segoe UI", 8, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=3, column=0, sticky="w")

        self.date_entry = ttk.Entry(card, font=("Segoe UI", 8))
        self.date_entry.grid(row=4, column=0, sticky="ew", pady=(3, 8))
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        tk.Label(
            card,
            text="Status",
            font=("Segoe UI", 8, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=5, column=0, sticky="w")

        status_frame = tk.Frame(card, bg="white")
        status_frame.grid(row=6, column=0, sticky="ew", pady=(4, 8))
        self.status_buttons = {}

        for name, (color, tint) in STATUS_ABSENSI.items():
            button = tk.Button(
                status_frame,
                text=f"● {name}",
                command=lambda selected=name: self.pilih_status(selected),
                font=("Segoe UI", 8, "bold"),
                fg=color,
                bg=tint,
                activebackground=tint,
                relief="flat",
                padx=6,
                pady=5,
                cursor="hand2",
            )
            button.pack(side="left", expand=True, fill="x", padx=2)
            self.status_buttons[name] = button

        self.pilih_status("Hadir")

        tk.Button(
            card,
            text="▣  Simpan Absensi",
            command=self.simpan_absensi,
            font=("Segoe UI", 9, "bold"),
            fg="white",
            bg="#315da8",
            activebackground="#254d94",
            relief="flat",
            padx=8,
            pady=8,
            cursor="hand2",
        ).grid(row=7, column=0, sticky="ew")

        self.form_message = tk.Label(
            card,
            text="",
            font=("Segoe UI", 8),
            fg=COLORS["green"],
            bg="white",
        )
        self.form_message.grid(row=8, column=0, sticky="w", pady=(5, 0))

    def buat_riwayat_absensi(self, parent):
        card = self.make_card(parent)
        card.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        header = tk.Frame(card, bg="white")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 7))
        header.grid_columnconfigure(0, weight=1)

        tk.Label(
            header,
            text="▣  Riwayat Absensi",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text"],
            bg="white",
        ).grid(row=0, column=0, sticky="w")
        tk.Button(
            header,
            text="Lihat Semua →",
            command=self.toggle_history,
            font=("Segoe UI", 8, "bold"),
            fg=COLORS["blue"],
            bg="white",
            relief="flat",
            cursor="hand2",
        ).grid(row=0, column=1, sticky="e")

        table_frame = tk.Frame(card, bg="white")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        self.history_table = ttk.Treeview(
            table_frame,
            columns=("tanggal", "matkul", "status"),
            show="headings",
            height=5,
        )
        for key, title, width, anchor in [
            ("tanggal", "Tanggal", 90, "w"),
            ("matkul", "Mata Kuliah", 160, "w"),
            ("status", "Status", 65, "center"),
        ]:
            self.history_table.heading(key, text=title)
            self.history_table.column(key, width=width, anchor=anchor)

        history_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.history_table.yview,
        )
        self.history_table.configure(yscrollcommand=history_scroll.set)
        self.history_table.grid(row=0, column=0, sticky="nsew")
        history_scroll.grid(row=0, column=1, sticky="ns")

        for name, (color, tint) in STATUS_ABSENSI.items():
            self.history_table.tag_configure(
                name,
                background=tint,
                foreground=color,
            )

    def pilih_status(self, status):
        self.status.set(status)
        for name, button in self.status_buttons.items():
            _, tint = STATUS_ABSENSI[name]
            selected = name == status
            button.configure(
                relief="sunken" if selected else "flat",
                bd=1 if selected else 0,
                bg=tint if selected else "#f8fafc",
            )

    def simpan_absensi(self):
        course = self.course_choice.get().strip()
        tanggal = self.date_entry.get().strip()
        status = self.status.get()

        if not course:
            messagebox.showwarning(
                "Peringatan",
                "Pilih mata kuliah terlebih dahulu.",
                parent=self.winfo_toplevel(),
            )
            return

        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Format Tanggal",
                "Masukkan tanggal dengan format YYYY-MM-DD.",
                parent=self.winfo_toplevel(),
            )
            return

        connection = koneksi_database()
        try:
            connection.execute(
                """
                INSERT INTO absensi (username, mata_kuliah, tanggal, status)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(username, mata_kuliah, tanggal)
                DO UPDATE SET status=excluded.status
                """,
                (self.username, course, tanggal, status),
            )
            connection.commit()
        except sqlite3.Error as error:
            connection.rollback()
            messagebox.showerror(
                "Database Error",
                f"Absensi gagal disimpan:\n{error}",
                parent=self.winfo_toplevel(),
            )
            return
        finally:
            connection.close()

        self.form_message.config(
            text=f"Absensi {course} berhasil disimpan."
        )
        self.perbarui_data()
        self.perbarui_dashboard()

    def toggle_history(self):
        self.show_all_history = not self.show_all_history
        self.history_table.configure(
            height=10 if self.show_all_history else 5
        )
        self.perbarui_data()

    def perbarui_data(self):
        connection = koneksi_database()

        counts = {
            row[0]: row[1]
            for row in connection.execute(
                """
                SELECT status, COUNT(*)
                FROM absensi
                WHERE username=?
                GROUP BY status
                """,
                (self.username,),
            ).fetchall()
        }

        total = sum(counts.values())
        hadir = counts.get("Hadir", 0)
        percentage = round(hadir / total * 100) if total else 0

        for status, label in self.status_count_labels.items():
            label.config(text=str(counts.get(status, 0)))

        self.percent_label.config(text=f"{percentage}%")
        self.draw_attendance_ring(percentage)

        for item in self.history_table.get_children():
            self.history_table.delete(item)

        limit = "" if self.show_all_history else "LIMIT 5"
        history = connection.execute(
            f"""
            SELECT tanggal, mata_kuliah, status
            FROM absensi
            WHERE username=?
            ORDER BY tanggal DESC, id DESC
            {limit}
            """,
            (self.username,),
        ).fetchall()

        for tanggal, course, status in history:
            self.history_table.insert(
                "",
                "end",
                values=(tanggal, course, status),
                tags=(status,),
            )

        course_totals = {
            row[0]: (row[1], row[2])
            for row in connection.execute(
                """
                SELECT mata_kuliah,
                       COUNT(*),
                       SUM(CASE WHEN status='Hadir' THEN 1 ELSE 0 END)
                FROM absensi
                WHERE username=?
                GROUP BY mata_kuliah
                """,
                (self.username,),
            ).fetchall()
        }
        connection.close()

        for child in self.course_rows.winfo_children():
            child.destroy()

        courses = list(dict.fromkeys(item[1] for item in JADWAL_AWAL))
        for index, course in enumerate(courses):
            course_total, course_hadir = course_totals.get(course, (0, 0))
            value = (
                round(course_hadir / course_total * 100)
                if course_total else 0
            )

            tk.Label(
                self.course_rows,
                text=course,
                font=("Segoe UI", 8),
                fg=COLORS["text"],
                bg="white",
                anchor="w",
            ).grid(row=index, column=0, sticky="w", padx=(0, 10), pady=4)

            progress = ttk.Progressbar(
                self.course_rows,
                maximum=100,
                value=value,
                mode="determinate",
            )
            progress.grid(row=index, column=1, sticky="ew", pady=4)

            tk.Label(
                self.course_rows,
                text=f"{value}%",
                font=("Segoe UI", 8, "bold"),
                fg=COLORS["muted"],
                bg="white",
                width=5,
                anchor="e",
            ).grid(row=index, column=2, sticky="e", padx=(8, 0), pady=4)

    def draw_attendance_ring(self, value):
        self.ring.delete("all")
        self.ring.create_oval(
            8, 8, 92, 92,
            outline="#e5ebf5",
            width=9,
        )
        self.ring.create_arc(
            8, 8, 92, 92,
            start=90,
            extent=-3.6 * value,
            style=tk.ARC,
            outline=COLORS["green"],
            width=9,
        )
        self.ring.create_text(
            50, 50,
            text=f"{value}%",
            fill=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
        )

    def tutup(self):
        if self.after_jam:
            try:
                self.after_cancel(self.after_jam)
            except tk.TclError:
                pass
            self.after_jam = None

        if self.popup_jadwal and self.popup_jadwal.winfo_exists():
            self.popup_jadwal.destroy()

        self.destroy()
