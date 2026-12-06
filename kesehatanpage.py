import os
import sqlite3
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import messagebox, ttk


WARNA = {
    "latar": "#F4F6FA",
    "biru": "#365B9D",
    "biru_gelap": "#263B63",
    "teks": "#263B63",
    "aksen": "#7C5CE7",
    "garis": "#D9E0EA",
    "hijau": "#16A34A",
    "putih": "#FFFFFF",
}

PILIHAN_SUASANA = (
    (1, "😞", "Sangat buruk"),
    (2, "🙁", "Kurang baik"),
    (3, "😐", "Biasa saja"),
    (4, "🙂", "Baik"),
    (5, "😄", "Sangat baik"),
)

KEBIASAAN_HARIAN = (
    ("sarapan", "Sarapan sebelum memulai aktivitas"),
    ("tugas_kampus", "Mengerjakan tugas kampus"),
    ("olahraga_ringan", "Olahraga ringan, seperti jalan kaki atau peregangan"),
    ("istirahat_mata", "Mengistirahatkan mata dari layar secara berkala"),
)


def koneksi_database():
    lokasi_db = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "database.db",
    )
    return sqlite3.connect(lokasi_db)


def buat_tabel_kesehatan():
    conn = koneksi_database()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS catatan_kesehatan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                tanggal TEXT NOT NULL,
                jam_tidur TEXT NOT NULL,
                jam_minum TEXT NOT NULL,
                suasana_hati INTEGER NOT NULL CHECK (suasana_hati BETWEEN 1 AND 5),
                UNIQUE (username, tanggal)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checklist_kesehatan (
                username TEXT NOT NULL,
                tanggal TEXT NOT NULL,
                kebiasaan_id TEXT NOT NULL,
                selesai INTEGER NOT NULL DEFAULT 0 CHECK (selesai IN (0, 1)),
                PRIMARY KEY (username, tanggal, kebiasaan_id)
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def ambil_catatan_harian(username, tanggal):
    conn = koneksi_database()
    try:
        return conn.execute(
            """
            SELECT jam_tidur, jam_minum, suasana_hati
            FROM catatan_kesehatan
            WHERE username = ? AND tanggal = ?
            """,
            (username, tanggal),
        ).fetchone()
    finally:
        conn.close()


def ambil_riwayat_suasana_hati(username, tanggal_mulai, tanggal_akhir):
    conn = koneksi_database()
    try:
        return conn.execute(
            """
            SELECT tanggal, suasana_hati
            FROM catatan_kesehatan
            WHERE username = ? AND tanggal BETWEEN ? AND ?
            ORDER BY tanggal
            """,
            (username, tanggal_mulai, tanggal_akhir),
        ).fetchall()
    finally:
        conn.close()


def simpan_catatan_harian(username, tanggal, jam_tidur, jam_minum, suasana_hati):
    conn = koneksi_database()
    try:
        conn.execute(
            """
            INSERT INTO catatan_kesehatan
                (username, tanggal, jam_tidur, jam_minum, suasana_hati)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (username, tanggal) DO UPDATE SET
                jam_tidur = excluded.jam_tidur,
                jam_minum = excluded.jam_minum,
                suasana_hati = excluded.suasana_hati
            """,
            (username, tanggal, jam_tidur, jam_minum, suasana_hati),
        )
        conn.commit()
    finally:
        conn.close()


def ambil_checklist_harian(username, tanggal):
    conn = koneksi_database()
    try:
        rows = conn.execute(
            """
            SELECT kebiasaan_id, selesai
            FROM checklist_kesehatan
            WHERE username = ? AND tanggal = ?
            """,
            (username, tanggal),
        ).fetchall()
        return {kebiasaan_id: bool(selesai) for kebiasaan_id, selesai in rows}
    finally:
        conn.close()


def simpan_status_checklist(username, tanggal, kebiasaan_id, selesai):
    conn = koneksi_database()
    try:
        conn.execute(
            """
            INSERT INTO checklist_kesehatan
                (username, tanggal, kebiasaan_id, selesai)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (username, tanggal, kebiasaan_id) DO UPDATE SET
                selesai = excluded.selesai
            """,
            (username, tanggal, kebiasaan_id, int(selesai)),
        )
        conn.commit()
    finally:
        conn.close()


class HealthPage(tk.Frame):
    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg=WARNA["latar"])
        self.username = username
        self.on_back = on_back
        self.tanggal_hari_ini = date.today().isoformat()
        self.suasana_hati_var = tk.IntVar(value=0)
        self.checklist_vars = {
            kebiasaan_id: tk.BooleanVar(value=False)
            for kebiasaan_id, _ in KEBIASAAN_HARIAN
        }

        buat_tabel_kesehatan()
        self.buat_tampilan()
        self.isi_catatan_hari_ini()
        self.isi_checklist_hari_ini()
        self.gambar_grafik()

    def kembali(self):
        if self.on_back:
            self.on_back()
        else:
            self.destroy()

    def buat_tampilan(self):
        header = tk.Frame(self, bg=WARNA["biru"], height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Button(
            header,
            text="← Kembali",
            command=self.kembali,
            bg=WARNA["biru_gelap"],
            fg="white",
            activebackground="#1E2F4F",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Arial", 10, "bold"),
            padx=14,
            pady=6,
        ).pack(side="left", padx=20, pady=14)
        tk.Label(
            header,
            text="CampusLife | Kesehatan",
            font=("Arial", 16, "bold"),
            bg=WARNA["biru"],
            fg="white",
        ).pack(side="left")

        area = tk.Frame(self, bg=WARNA["latar"], padx=24, pady=18)
        area.pack(fill="both", expand=True)
        tk.Label(
            area,
            text="Catatan kesehatan harian",
            font=("Arial", 20, "bold"),
            bg=WARNA["latar"],
            fg=WARNA["teks"],
        ).pack(anchor="w")
        tk.Label(
            area,
            text=f"Hari ini, {date.today().strftime('%d %B %Y')} — luangkan waktu untuk dirimu.",
            font=("Arial", 10),
            bg=WARNA["latar"],
            fg="#607086",
        ).pack(anchor="w", pady=(3, 14))

        form = tk.Frame(
            area,
            bg=WARNA["putih"],
            padx=18,
            pady=16,
            highlightbackground=WARNA["garis"],
            highlightthickness=1,
        )
        form.pack(fill="x")
        tk.Label(
            form,
            text="Kebiasaan hari ini",
            font=("Arial", 13, "bold"),
            bg=WARNA["putih"],
            fg=WARNA["teks"],
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        tk.Label(
            form,
            text="Jam tidur (HH:MM)",
            font=("Arial", 10, "bold"),
            bg=WARNA["putih"],
            fg=WARNA["teks"],
        ).grid(row=1, column=0, sticky="w", padx=(0, 12))
        tk.Label(
            form,
            text="Jam minum (HH:MM)",
            font=("Arial", 10, "bold"),
            bg=WARNA["putih"],
            fg=WARNA["teks"],
        ).grid(row=1, column=1, sticky="w")

        self.input_jam_tidur = ttk.Entry(form, font=("Arial", 11))
        self.input_jam_tidur.grid(row=2, column=0, sticky="ew", padx=(0, 12), pady=(5, 12))
        self.input_jam_minum = ttk.Entry(form, font=("Arial", 11))
        self.input_jam_minum.grid(row=2, column=1, sticky="ew", pady=(5, 12))
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        tk.Label(
            form,
            text="Bagaimana suasana hatimu hari ini?",
            font=("Arial", 10, "bold"),
            bg=WARNA["putih"],
            fg=WARNA["teks"],
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(2, 8))

        pilihan = tk.Frame(form, bg=WARNA["putih"])
        pilihan.grid(row=4, column=0, columnspan=2, sticky="ew")
        for nilai, emoji, label in PILIHAN_SUASANA:
            tk.Radiobutton(
                pilihan,
                text=f"{emoji}\n{label}",
                variable=self.suasana_hati_var,
                value=nilai,
                indicatoron=False,
                selectcolor="#EDE9FE",
                bg=WARNA["putih"],
                activebackground="#F4F0FF",
                fg=WARNA["teks"],
                font=("Arial", 8),
                relief="solid",
                bd=1,
                padx=6,
                pady=6,
                cursor="hand2",
            ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        tk.Label(
            form,
            text="Checklist kebiasaan sehat hari ini",
            font=("Arial", 10, "bold"),
            bg=WARNA["putih"],
            fg=WARNA["teks"],
        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=(12, 4))
        for index, (kebiasaan_id, teks) in enumerate(KEBIASAAN_HARIAN):
            tk.Checkbutton(
                form,
                text=teks,
                variable=self.checklist_vars[kebiasaan_id],
                command=lambda habit_id=kebiasaan_id: self.simpan_checklist(habit_id),
                bg=WARNA["putih"],
                activebackground=WARNA["putih"],
                fg=WARNA["teks"],
                font=("Arial", 9),
                anchor="w",
                cursor="hand2",
            ).grid(row=6 + index, column=0, columnspan=2, sticky="w")

        tombol_bawah = tk.Frame(form, bg=WARNA["putih"])
        tombol_bawah.grid(
            row=6 + len(KEBIASAAN_HARIAN),
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(12, 0),
        )
        tk.Button(
            tombol_bawah,
            text="Simpan catatan hari ini",
            command=self.simpan,
            bg=WARNA["hijau"],
            fg="white",
            activebackground="#15803D",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Arial", 10, "bold"),
            padx=14,
            pady=8,
        ).pack(side="left")
        self.label_status = tk.Label(
            tombol_bawah,
            text="",
            font=("Arial", 9),
            bg=WARNA["putih"],
            fg="#15803D",
        )
        self.label_status.pack(side="left", padx=10)

        panel_grafik = tk.Frame(
            area,
            bg=WARNA["putih"],
            padx=18,
            pady=14,
            highlightbackground=WARNA["garis"],
            highlightthickness=1,
        )
        panel_grafik.pack(fill="both", expand=True, pady=(14, 0))
        tk.Label(
            panel_grafik,
            text="Suasana hati 7 hari terakhir",
            font=("Arial", 13, "bold"),
            bg=WARNA["putih"],
            fg=WARNA["teks"],
        ).pack(anchor="w")
        tk.Label(
            panel_grafik,
            text="Skala: 1 = sangat buruk · 5 = sangat baik",
            font=("Arial", 9),
            bg=WARNA["putih"],
            fg="#607086",
        ).pack(anchor="w", pady=(2, 6))
        self.grafik = tk.Canvas(
            panel_grafik,
            height=210,
            bg=WARNA["putih"],
            highlightthickness=0,
        )
        self.grafik.pack(fill="both", expand=True)
        self.grafik.bind("<Configure>", self.gambar_grafik)

    def isi_catatan_hari_ini(self):
        catatan = ambil_catatan_harian(self.username, self.tanggal_hari_ini)
        if catatan is None:
            return
        jam_tidur, jam_minum, suasana_hati = catatan
        self.input_jam_tidur.insert(0, jam_tidur)
        self.input_jam_minum.insert(0, jam_minum)
        self.suasana_hati_var.set(suasana_hati)

    def isi_checklist_hari_ini(self):
        status = ambil_checklist_harian(self.username, self.tanggal_hari_ini)
        for kebiasaan_id, variable in self.checklist_vars.items():
            variable.set(status.get(kebiasaan_id, False))

    def simpan_checklist(self, kebiasaan_id):
        variable = self.checklist_vars[kebiasaan_id]
        status_baru = variable.get()
        try:
            simpan_status_checklist(
                self.username,
                self.tanggal_hari_ini,
                kebiasaan_id,
                status_baru,
            )
        except sqlite3.Error as error:
            variable.set(not status_baru)
            messagebox.showerror(
                "Gagal menyimpan checklist",
                f"Perubahan checklist tidak dapat disimpan:\n{error}",
                parent=self,
            )
            return
        self.label_status.config(text="Checklist tersimpan.")

    @staticmethod
    def waktu_valid(waktu):
        try:
            return datetime.strptime(waktu, "%H:%M").strftime("%H:%M") == waktu
        except ValueError:
            return False

    def simpan(self):
        jam_tidur = self.input_jam_tidur.get().strip()
        jam_minum = self.input_jam_minum.get().strip()
        suasana_hati = self.suasana_hati_var.get()

        if not self.waktu_valid(jam_tidur) or not self.waktu_valid(jam_minum):
            messagebox.showwarning(
                "Periksa waktu",
                "Masukkan jam tidur dan jam minum dengan format 24 jam HH:MM, misalnya 22:30.",
                parent=self,
            )
            return
        if suasana_hati not in range(1, 6):
            messagebox.showwarning(
                "Pilih suasana hati",
                "Pilih suasana hatimu untuk hari ini sebelum menyimpan.",
                parent=self,
            )
            return

        try:
            simpan_catatan_harian(
                self.username,
                self.tanggal_hari_ini,
                jam_tidur,
                jam_minum,
                suasana_hati,
            )
        except sqlite3.Error as error:
            messagebox.showerror(
                "Gagal menyimpan",
                f"Catatan kesehatan tidak dapat disimpan:\n{error}",
                parent=self,
            )
            return

        self.label_status.config(text="Catatan hari ini tersimpan.")
        self.gambar_grafik()

    def gambar_grafik(self, event=None):
        canvas = self.grafik
        canvas.delete("all")
        lebar = canvas.winfo_width()
        tinggi = canvas.winfo_height()
        if lebar <= 1 or tinggi <= 1:
            return

        hari_ini = date.today()
        tanggal_tujuh_hari = [
            hari_ini - timedelta(days=selisih)
            for selisih in range(6, -1, -1)
        ]
        riwayat = ambil_riwayat_suasana_hati(
            self.username,
            tanggal_tujuh_hari[0].isoformat(),
            hari_ini.isoformat(),
        )
        nilai_per_tanggal = dict(riwayat)

        kiri, kanan, atas, bawah = 38, 12, 12, 28
        area_lebar = max(1, lebar - kiri - kanan)
        area_tinggi = max(1, tinggi - atas - bawah)
        for nilai in range(1, 6):
            y = atas + (5 - nilai) * area_tinggi / 4
            canvas.create_line(kiri, y, lebar - kanan, y, fill="#E8ECF2")
            canvas.create_text(
                kiri - 12,
                y,
                text=str(nilai),
                fill="#607086",
                font=("Arial", 8),
            )

        titik = []
        for index, tanggal in enumerate(tanggal_tujuh_hari):
            x = kiri + index * area_lebar / 6
            canvas.create_text(
                x,
                tinggi - 11,
                text=tanggal.strftime("%d/%m"),
                fill="#607086",
                font=("Arial", 8),
            )
            nilai = nilai_per_tanggal.get(tanggal.isoformat())
            if nilai is not None:
                y = atas + (5 - nilai) * area_tinggi / 4
                titik.append((x, y))

        for awal, akhir in zip(titik, titik[1:]):
            canvas.create_line(
                awal[0], awal[1], akhir[0], akhir[1],
                fill=WARNA["aksen"], width=3,
            )
        for x, y in titik:
            canvas.create_oval(
                x - 5, y - 5, x + 5, y + 5,
                fill=WARNA["aksen"], outline="white", width=2,
            )
        if not titik:
            canvas.create_text(
                lebar / 2,
                tinggi / 2,
                text="Catat suasana hatimu untuk mulai melihat grafik.",
                fill="#607086",
                font=("Arial", 9),
            )
