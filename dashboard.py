
import tkinter as tk
from tkinter import messagebox
import os, json, sqlite3, random, vlc
from datetime import datetime, timedelta
from settings import SettingsWindow

MOTIVASI = [
    "Konsisten 1% tiap hari > semangat 100% sekali doang. 💪",
    "Tugas yang ditunda itu bunganya stres. Cicil 10 menit aja dulu. 📚",
    "Minum air dulu, baru lanjut ngerjain. 💧",
    "Kamu gak harus sempurna, yang penting jalan. 🚀",
    "Fokus 25 menit, istirahat 5 menit. Ulangi. 🍅"
]


class DashboardPage(tk.Frame):
    def __init__(self, master, username, on_logout, on_todo=None,
                 on_notes=None, on_finance=None, on_health=None):
        super().__init__(master, bg="#DCEBFA")
        self.username, self.on_logout = username, on_logout
        self.on_todo, self.on_notes = on_todo, on_notes
        self.on_finance, self.on_health = on_finance, on_health

        lokasi = os.path.dirname(os.path.abspath(__file__))
        self.settings_path = os.path.join(lokasi, "settings.json")
        self.music_dir = os.path.join(lokasi, "assets", "music")
        self.db_path = os.path.join(lokasi, "database.db")
        self.settings = self.muat_pengaturan()

        self.music_path = self.settings["music_file"]
        self.music_on = self.settings["music_on"]
        self.volume = self.settings["volume"]
        self.vlc_instance = self.vlc_player = self.vlc_media = None

        if not os.path.exists(self.music_path):
            self.music_path = ""

        self.content = tk.Frame(self, bg="#DCEBFA")
        self.content.pack(fill="both", expand=True)
        self.buat_header()
        self.buat_konten()

    # PENGATURAN
    def muat_pengaturan(self):
        try:
            with open(self.settings_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = {}

        data.setdefault("music_on", False)
        data.setdefault("volume", 50)
        data.setdefault("music_file", os.path.join(
            self.music_dir, "Disney Piano.mp3"))
        return data

    def simpan_pengaturan(self):
        try:
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Pengaturan Error", str(e))

    def tampilkan_pengaturan(self):
        SettingsWindow(self)

    # HEADER
    def buat_header(self):
        h = tk.Frame(self.content, bg="#28558F", height=82)
        h.pack(fill="x")
        h.pack_propagate(False)

        tk.Label(h, text="🎓 CAMPUS LIFE", font=("Arial", 23, "bold"),
                 bg="#28558F", fg="white").pack(side="left", padx=28)
        tk.Label(h, text="Manage Your Campus Life Better",
                 font=("Arial", 10), bg="#28558F",
                 fg="#EAF3FF").pack(side="left")

        tk.Button(h, text="Logout", command=self.logout, bg="#E75B68",
                  fg="white", relief="flat", padx=17, pady=8).pack(
                      side="right", padx=(5, 22), pady=20)
        tk.Button(h, text="⚙ Pengaturan",
                  command=self.tampilkan_pengaturan, bg="#4776B5",
                  fg="white", relief="flat", padx=14, pady=8).pack(
                      side="right", padx=5, pady=20)
        tk.Button(h, text=f"👤 {self.username}",
                  command=self.tampilkan_profil, bg="#4776B5",
                  fg="white", relief="flat", padx=14, pady=8).pack(
                      side="right", padx=5, pady=20)

    # KONTEN DASHBOARD
    def buat_konten(self):
        wrapper = tk.Frame(self.content, bg="#DCEBFA")
        wrapper.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(wrapper, bg="#DCEBFA", highlightthickness=0)
        scroll = tk.Scrollbar(wrapper, orient="vertical",
                              command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.area = tk.Frame(self.canvas, bg="#DCEBFA")
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.area, anchor="nw")

        self.area.bind("<Configure>", lambda e:
            self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e:
            self.canvas.itemconfigure(self.canvas_window, width=e.width))
        self.canvas.bind("<Enter>", lambda e:
            self.canvas.bind_all("<MouseWheel>", self._scroll))
        self.canvas.bind("<Leave>", lambda e:
            self.canvas.unbind_all("<MouseWheel>"))

        hero = tk.Frame(self.area, bg="white",
                        highlightbackground="white", highlightthickness=2)
        hero.pack(fill="x", padx=25, pady=(16, 12))

        jam = datetime.now().hour
        sapaan = ("Selamat Pagi" if jam < 11 else
                  "Selamat Siang" if jam < 15 else
                  "Selamat Sore" if jam < 18 else "Selamat Malam")

        self.lbl_dashboard = tk.Label(
            hero, text=f"{sapaan}, {self.username}! 👋",
            font=("Arial", 22, "bold"), bg="white", fg="#123B73")
        self.lbl_dashboard.pack(anchor="w", padx=20, pady=(14, 2))

        self.lbl_subtitle = tk.Label(
            hero, text=datetime.now().strftime("%A, %d %B %Y  •  ")
            + random.choice(MOTIVASI), font=("Arial", 11),
            bg="white", fg="#244D7B")
        self.lbl_subtitle.pack(anchor="w", padx=20, pady=(0, 4))

        self.lbl_ringkas = tk.Label(
            hero, text="", font=("Arial", 10, "bold"),
            bg="white", fg="#1D4ED8")
        self.lbl_ringkas.pack(anchor="w", padx=20, pady=(0, 12))

        self.buat_statistik()
        self.buat_fokus()
        self.buat_menu_grid()
        self.buat_panel_bawah()

    def _scroll(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def panel_kaca(self, parent, warna="#F2F8FF"):
        return tk.Frame(parent, bg=warna,
                        highlightbackground="white", highlightthickness=2)

    # STATISTIK
    def ambil_statistik(self):
        aktif = selesai = saldo = streak = 0
        saldo_teks = "Belum ada data keuangan"
        mood_teks = "Belum isi mood hari ini"

        try:
            with sqlite3.connect(self.db_path) as conn:
                tables = [r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")]

                if "tugas" in tables:
                    selesai = conn.execute(
                        "SELECT COALESCE(SUM(selesai),0) FROM tugas WHERE username=?",
                        (self.username,)).fetchone()[0]
                    aktif = conn.execute(
                        "SELECT COUNT(*) FROM tugas WHERE username=? AND selesai=0",
                        (self.username,)).fetchone()[0]

                for tbl in ("keuangan", "finance", "transaksi"):
                    if tbl in tables:
                        try:
                            masuk = conn.execute(
                                f"SELECT COALESCE(SUM(jumlah),0) FROM {tbl} WHERE username=? AND LOWER(jenis) IN ('pemasukan','masuk','income')",
                                (self.username,)).fetchone()[0]
                            keluar = conn.execute(
                                f"SELECT COALESCE(SUM(jumlah),0) FROM {tbl} WHERE username=? AND LOWER(jenis) IN ('pengeluaran','keluar','expense')",
                                (self.username,)).fetchone()[0]
                            saldo = masuk - keluar
                            saldo_teks = (
                                f"Masuk Rp {masuk:,} • Keluar Rp {keluar:,}"
                            ).replace(",", ".")
                            break
                        except Exception:
                            pass

                if "health_logs" in tables:
                    rows = conn.execute(
                        "SELECT tanggal,mood,air FROM health_logs WHERE username=? ORDER BY tanggal DESC LIMIT 7",
                        (self.username,)).fetchall()
                    streak = len(rows)
                    mood_map = {1: "😭", 2: "😕", 3: "😐",
                                4: "🙂", 5: "🤩"}
                    for tanggal, mood, air in rows:
                        if tanggal == datetime.now().strftime("%Y-%m-%d"):
                            mood_teks = (
                                f"Mood hari ini {mood_map.get(mood, '-')} "
                                f"• Air {air or 0}/8 gelas")
                            break
        except sqlite3.Error:
            pass

        return (aktif, selesai, f"Rp {saldo:,}".replace(",", "."),
                streak, saldo_teks, mood_teks, saldo)

    def buat_statistik(self):
        bar = tk.Frame(self.area, bg="#DCEBFA")
        bar.pack(fill="x", padx=25, pady=(0, 12))
        self.stat_labels, self.stat_subs, self.stat_bars = [], [], []
        data = self.ambil_statistik()

        daftar = [
            ("📋", data[0], "Tugas Aktif", "#EAF3FF", "#1D4ED8"),
            ("✅", data[1], "Tugas Selesai", "#E5FAF4", "#059669"),
            ("💰", data[2], "Sisa Saldo", "#FFF2E8", "#D97706"),
            ("🔥", data[3], "Streak Sehat (hari)", "#FCE7F3", "#DB2777")
        ]

        for i, (ikon, angka, nama, warna, fg) in enumerate(daftar):
            card = self.panel_kaca(bar, warna)
            card.grid(row=0, column=i, sticky="nsew", padx=6)
            tk.Label(card, text=ikon, font=("Arial", 23),
                     bg=warna).pack(side="left", padx=(15, 8), pady=12)

            kol = tk.Frame(card, bg=warna)
            kol.pack(side="left", fill="x", expand=True, padx=5, pady=8)
            label = tk.Label(kol, text=str(angka),
                             font=("Arial", 19, "bold"),
                             bg=warna, fg="#123B73")
            label.pack(anchor="w")
            tk.Label(kol, text=nama, font=("Arial", 9),
                     bg=warna, fg="#45617F").pack(anchor="w")
            sub = tk.Label(kol, text="", font=("Arial", 8),
                           bg=warna, fg="#64748B")
            sub.pack(anchor="w")

            bg_bar = tk.Frame(kol, bg="#E2E8F0", height=5)
            bg_bar.pack(fill="x", pady=(4, 0))
            bg_bar.pack_propagate(False)
            pb = tk.Frame(bg_bar, bg=fg)
            pb.place(relheight=1, relwidth=0)

            self.stat_labels.append(label)
            self.stat_subs.append(sub)
            self.stat_bars.append(pb)
            bar.grid_columnconfigure(i, weight=1)

        self.perbarui_statistik_tampilan(data)

    def perbarui_statistik_tampilan(self, data):
        total = data[0] + data[1]
        persen = int(data[1] / total * 100) if total else 0

        for label, nilai in zip(self.stat_labels,
                (str(data[0]), str(data[1]), data[2], str(data[3]))):
            label.config(text=nilai)

        self.stat_subs[0].config(text=f"{total} total tugas")
        self.stat_subs[1].config(text=f"{persen}% selesai")
        self.stat_subs[2].config(text=data[4])
        self.stat_subs[3].config(text=data[5])
        self.stat_bars[1].place(relwidth=persen / 100)
        self.stat_bars[2].place(relwidth=0.7 if data[6] >= 0 else 0.3)
        self.stat_bars[3].place(relwidth=min(1, data[3] / 7))
        self.lbl_ringkas.config(
            text=f"Hari ini: {data[0]} tugas aktif • {data[1]} selesai • Sisa saldo {data[2]}")

    def buat_statistik_refresh(self):
        self.perbarui_statistik_tampilan(self.ambil_statistik())

    # FOKUS TUGAS
    def buat_fokus(self):
        box = tk.Frame(self.area, bg="white",
                       highlightbackground="#FECACA", highlightthickness=1)
        box.pack(fill="x", padx=25, pady=(0, 12))
        tk.Label(box, text="🎯 Fokus Hari Ini", bg="white",
                 fg="#DC2626", font=("Arial", 12, "bold")).pack(
                     anchor="w", padx=16, pady=(12, 2))

        self.label_fokus = tk.Label(
            box, text="", bg="white", fg="#1E293B",
            font=("Arial", 10), justify="left", wraplength=700)
        self.label_fokus.pack(anchor="w", padx=16)

        qf = tk.Frame(box, bg="white")
        qf.pack(fill="x", padx=16, pady=(8, 12))
        self.input_cepat = tk.Entry(qf, width=40)
        self.input_cepat.pack(side="left", padx=(0, 6))
        self.input_cepat.insert(0, "Tugas baru...")
        self.input_cepat.bind("<FocusIn>", lambda e:
            self.input_cepat.delete(0, tk.END)
            if self.input_cepat.get() == "Tugas baru..." else None)

        tk.Button(qf, text="+ Tambah Tugas Cepat",
                  command=self.tambah_tugas_cepat, bg="#DC2626",
                  fg="white", relief="flat", padx=12, pady=6).pack(side="left")
        tk.Button(qf, text="🔄 Refresh", command=self.refresh_dashboard,
                  bg="#F1F5F9", relief="flat", padx=12, pady=6).pack(
                      side="left", padx=6)
        tk.Button(qf, text="Lihat Semua Tugas →",
                  command=self.on_todo if self.on_todo else self.belum_tersedia,
                  bg="#FEE2E2", fg="#DC2626", relief="flat",
                  padx=12, pady=6).pack(side="left")
        self.update_fokus()

    def update_fokus(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                row = conn.execute(
                    "SELECT nama_tugas,mata_kuliah,deadline FROM tugas WHERE username=? AND selesai=0 ORDER BY deadline LIMIT 1",
                    (self.username,)).fetchone()
        except Exception:
            row = None

        if row:
            self.label_fokus.config(
                text=f"📌 Tugas paling dekat: {row[0]} ({row[1]}) • "
                     f"📅 {row[2]} • {self.hitung_sisa(row[2])}")
        else:
            self.label_fokus.config(
                text="🎉 Semua tugas beres! Nikmati harimu, jangan lupa istirahat.")

    def hitung_sisa(self, deadline):
        try:
            dt = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
            d = (dt - datetime.now()).total_seconds()
            if d < 0:
                return "⛔ TERLAMBAT"
            h, j = int(d // 86400), int((d % 86400) // 3600)
            return f"⏳ Sisa {h} hari {j} jam" if h else f"⏳ Sisa {j} jam"
        except (ValueError, TypeError):
            return ""

    def tambah_tugas_cepat(self):
        nama = self.input_cepat.get().strip()
        if not nama or nama == "Tugas baru...":
            return
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO tugas (username,nama_tugas,mata_kuliah,deadline,selesai) VALUES (?,?,?,?,0)",
                    (self.username, nama, "Umum / Lainnya",
                     (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d 23:59")))
        except Exception as e:
            return messagebox.showerror("Gagal", str(e))

        self.input_cepat.delete(0, tk.END)
        self.refresh_dashboard()
        messagebox.showinfo(
            "Ditambahkan! ✅",
            f"'{nama}' ditambahkan, deadline besok 23:59.")

    def refresh_dashboard(self):
        self.buat_statistik_refresh()
        self.update_fokus()
        self.update_panel_bawah()

    # MENU FITUR
    def buat_menu_grid(self):
        tk.Label(self.area, text="Fitur Utama",
                 font=("Arial", 16, "bold"), bg="#DCEBFA",
                 fg="#123B73").pack(anchor="w", padx=30, pady=(2, 8))

        grid = tk.Frame(self.area, bg="#DCEBFA")
        grid.pack(fill="x", padx=24, pady=(0, 15))
        badge = self.hitung_badge()

        fitur = [
            ("📝", "Notes", "Catat materi dan ide kuliah",
             "#E7F1FF", self.on_notes, badge["notes"], "#2563EB"),
            ("✅", "To-Do List", "Atur tugas dan deadline",
             "#E3F8F3", self.on_todo, badge["todo"], "#16A34A"),
            ("💰", "Finance Tracker", "Catat pemasukan dan pengeluaran",
             "#FFF0E3", self.on_finance, badge["finance"], "#D97706"),
            ("💗", "Kesehatan", "Pantau kebiasaan dan kesehatan",
             "#F0E9FF", self.on_health, badge["health"], "#DB2777")
        ]

        self.menu_widgets = []
        for i, (ikon, nama, desc, warna, aksi, teks_badge, btn_bg) in enumerate(fitur):
            card = self.panel_kaca(grid, warna)
            card.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
            tk.Label(card, text=ikon, font=("Segoe UI Emoji", 32),
                     bg=warna).pack(pady=(14, 3))
            label = tk.Label(card, text=nama, font=("Arial", 14, "bold"),
                             bg=warna, fg="#123B73")
            label.pack(pady=(0, 4))
            deskripsi = tk.Label(
                card, text=desc, font=("Arial", 9), bg=warna,
                fg="#45617F", wraplength=220, justify="center")
            deskripsi.pack(padx=8, pady=(0, 6), fill="x")
            tk.Label(card, text=teks_badge, font=("Arial", 9, "bold"),
                     bg="white", fg="#1E293B", padx=10, pady=3).pack(
                         pady=(0, 8))

            tombol = tk.Button(
                card, text="↗ Buka Fitur",
                command=aksi if aksi else self.belum_tersedia,
                bg=btn_bg, fg="white", activebackground="#245FA5",
                activeforeground="white", relief="flat", cursor="hand2",
                font=("Arial", 10, "bold"), padx=15, pady=7)
            tombol.pack(pady=(0, 15))
            self.menu_widgets.append((label, deskripsi, tombol))
            grid.grid_columnconfigure(i, weight=1, uniform="menu")

    def hitung_badge(self):
        out = {
            "notes": "0 catatan", "todo": "0 tugas aktif",
            "finance": "Sisa Rp 0", "health": "Belum tercatat"
        }
        try:
            with sqlite3.connect(self.db_path) as conn:
                tables = [r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")]

                for tbl in ("notes", "catatan"):
                    if tbl in tables:
                        n = conn.execute(
                            f"SELECT COUNT(*) FROM {tbl} WHERE username=?",
                            (self.username,)).fetchone()[0]
                        out["notes"] = f"{n} catatan"
                        break

                if "tugas" in tables:
                    aktif = conn.execute(
                        "SELECT COUNT(*) FROM tugas WHERE username=? AND selesai=0",
                        (self.username,)).fetchone()[0]
                    hari = conn.execute(
                        "SELECT COUNT(*) FROM tugas WHERE username=? AND selesai=0 AND deadline LIKE ?",
                        (self.username, datetime.now().strftime("%Y-%m-%d") + "%")).fetchone()[0]
                    out["todo"] = f"{aktif} tugas aktif • {hari} hari ini"

                for tbl in ("keuangan", "finance", "transaksi"):
                    if tbl in tables:
                        try:
                            masuk = conn.execute(
                                f"SELECT COALESCE(SUM(jumlah),0) FROM {tbl} WHERE username=? AND LOWER(jenis) IN ('pemasukan','masuk','income')",
                                (self.username,)).fetchone()[0]
                            keluar = conn.execute(
                                f"SELECT COALESCE(SUM(jumlah),0) FROM {tbl} WHERE username=? AND LOWER(jenis) IN ('pengeluaran','keluar','expense')",
                                (self.username,)).fetchone()[0]
                            out["finance"] = f"Sisa Rp {masuk-keluar:,}".replace(",", ".")
                            break
                        except Exception:
                            pass

                if "health_logs" in tables:
                    n = conn.execute(
                        "SELECT COUNT(*) FROM health_logs WHERE username=?",
                        (self.username,)).fetchone()[0]
                    out["health"] = f"{n} hari tercatat"
        except Exception:
            pass
        return out

    # PANEL BAWAH
    def buat_panel_bawah(self):
        bawah = tk.Frame(self.area, bg="#DCEBFA")
        bawah.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        self.panel_frames = []

        for i in range(3):
            p = self.panel_kaca(
                bawah, "#FFF4F5" if i == 1 else "#F4F8FF")
            p.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
            bawah.grid_columnconfigure(i, weight=1, uniform="panel")
            self.panel_frames.append(p)
        self.update_panel_bawah()

    def update_panel_bawah(self):
        for p in self.panel_frames:
            for w in p.winfo_children():
                w.destroy()
        self.panel_jadwal(self.panel_frames[0])
        self.panel_deadline(self.panel_frames[1])
        self.panel_aktivitas(self.panel_frames[2])

    def panel_jadwal(self, parent):
        tk.Label(parent, text="📅 Jadwal Kuliah Hari Ini",
                 font=("Arial", 12, "bold"), bg=parent["bg"],
                 fg="#123B73").pack(anchor="w", padx=13, pady=(12, 8))

        hari = {
            "Monday": "Senin", "Tuesday": "Selasa",
            "Wednesday": "Rabu", "Thursday": "Kamis",
            "Friday": "Jumat", "Saturday": "Sabtu",
            "Sunday": "Minggu"
        }.get(datetime.now().strftime("%A"))

        try:
            with sqlite3.connect(self.db_path) as conn:
                rows = conn.execute(
                    "SELECT jam_mulai,jam_selesai,mata_kuliah,ruangan FROM jadwal_kuliah WHERE username=? AND hari=? ORDER BY jam_mulai LIMIT 4",
                    (self.username, hari)).fetchall()
        except Exception:
            rows = []

        if not rows:
            tk.Label(parent, text="Tidak ada kuliah hari ini.\nSantai dulu! 🎉",
                     bg=parent["bg"], fg="#64748B").pack(
                         anchor="w", padx=14, pady=(0, 14))
            return

        now = datetime.now().strftime("%H:%M")
        for mulai, selesai, matkul, ruang in rows:
            ikon = ("✅" if selesai < now else
                    "🔵 SEDANG JALAN" if mulai <= now <= selesai else "⏳")
            tk.Label(
                parent, text=f"{ikon} {mulai}–{selesai} {matkul}\n📍 {ruang or '-'}",
                bg=parent["bg"], fg="#243B5A", font=("Arial", 9),
                anchor="w", justify="left", wraplength=270).pack(
                    fill="x", padx=14, pady=3)

    def panel_deadline(self, parent):
        tk.Label(parent, text="⏰ Deadline Terdekat",
                 font=("Arial", 12, "bold"), bg=parent["bg"],
                 fg="#9D3447").pack(anchor="w", padx=13, pady=(12, 8))

        try:
            with sqlite3.connect(self.db_path) as conn:
                rows = conn.execute(
                    "SELECT nama_tugas,mata_kuliah,deadline FROM tugas WHERE username=? AND selesai=0 ORDER BY deadline LIMIT 3",
                    (self.username,)).fetchall()
        except Exception:
            rows = []

        if not rows:
            tk.Label(
                parent, text="Belum ada tugas aktif.\nTambahkan tugas melalui To-Do List.",
                bg=parent["bg"], fg="#713744", wraplength=270).pack(
                    anchor="w", padx=14, pady=(0, 14))
            return

        for nama, mk, dl in rows:
            tk.Label(
                parent, text=f"• {nama} ({mk})\n📅 {dl} • {self.hitung_sisa(dl)}",
                bg=parent["bg"], fg="#713744", font=("Arial", 9),
                justify="left", wraplength=270).pack(
                    anchor="w", padx=14, pady=3)

    def panel_aktivitas(self, parent):
        tk.Label(parent, text="🕘 Aktivitas Terbaru",
                 font=("Arial", 12, "bold"), bg=parent["bg"],
                 fg="#123B73").pack(anchor="w", padx=13, pady=(12, 8))
        items = []

        try:
            with sqlite3.connect(self.db_path) as conn:
                tables = [r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")]

                if "tugas" in tables:
                    r = conn.execute(
                        "SELECT nama_tugas,deadline FROM tugas WHERE username=? ORDER BY id DESC LIMIT 1",
                        (self.username,)).fetchone()
                    if r:
                        items.append(f"📋 Tugas terbaru: {r[0]}\nDeadline {r[1]}")

                if "health_logs" in tables:
                    r = conn.execute(
                        "SELECT tanggal,mood FROM health_logs WHERE username=? ORDER BY tanggal DESC LIMIT 1",
                        (self.username,)).fetchone()
                    if r:
                        items.append(
                            f"💚 Kesehatan terakhir: {r[0]} (mood {r[1]}/5)")

                for tbl, label in [
                    ("keuangan", "Keuangan"), ("finance", "Keuangan"),
                    ("notes", "Notes"), ("catatan", "Notes")
                ]:
                    if tbl in tables:
                        try:
                            n = conn.execute(
                                f"SELECT COUNT(*) FROM {tbl} WHERE username=?",
                                (self.username,)).fetchone()[0]
                            if n:
                                items.append(f"📝 {label}: {n} data tercatat")
                                break
                        except Exception:
                            pass
        except Exception:
            pass

        if not items:
            items = ["Belum ada aktivitas.\nCoba tambah tugas / isi kesehatan dulu ya! 🌱"]

        for t in items[:3]:
            tk.Label(parent, text=t, bg=parent["bg"], fg="#475569",
                     font=("Arial", 9), justify="left",
                     wraplength=270).pack(anchor="w", padx=14, pady=3)

    # MUSIK
    def toggle_musik(self, aktif):
        self.music_on = bool(aktif)
        self.settings["music_on"] = self.music_on
        self.simpan_pengaturan()

        if not self.music_on:
            self.hentikan_musik()
            return

        if not self.music_path or not os.path.exists(self.music_path):
            self.music_on = False
            self.settings["music_on"] = False
            self.simpan_pengaturan()
            messagebox.showwarning("Musik", "File musik tidak ditemukan.")
            return

        try:
            self.hentikan_musik()
            if self.vlc_instance is None:
                self.vlc_instance = vlc.Instance("--no-video", "--quiet")

            self.vlc_player = self.vlc_instance.media_player_new()
            self.vlc_media = self.vlc_instance.media_new(self.music_path)
            self.vlc_media.add_option(":input-repeat=-1")
            self.vlc_player.set_media(self.vlc_media)
            self.vlc_player.audio_set_volume(self.volume)

            if self.vlc_player.play() == -1:
                raise RuntimeError("VLC gagal memutar musik.")
        except Exception as e:
            self.music_on = False
            self.settings["music_on"] = False
            self.simpan_pengaturan()
            self.hentikan_musik()
            messagebox.showerror("Musik Error", str(e))

    def pilih_musik(self, path):
        self.music_path = path
        self.settings["music_file"] = path
        self.simpan_pengaturan()
        if self.music_on:
            self.toggle_musik(True)

    def hentikan_musik(self):
        if self.vlc_player is not None:
            self.vlc_player.stop()
            self.vlc_player.release()
            self.vlc_player = None
        if self.vlc_media is not None:
            self.vlc_media.release()
            self.vlc_media = None

    def ubah_volume(self, nilai):
        self.volume = int(float(nilai))
        self.settings["volume"] = self.volume
        self.simpan_pengaturan()
        if self.vlc_player is not None:
            self.vlc_player.audio_set_volume(self.volume)

    # PROFIL DAN LOGOUT
    def tampilkan_profil(self):
        profil = tk.Toplevel(self)
        profil.title("Profil Pengguna")
        profil.geometry("350x250")
        profil.resizable(False, False)
        profil.configure(bg="white")

        tk.Label(profil, text="Profil Pengguna",
                 font=("Arial", 18, "bold"), bg="white",
                 fg="#263B63").pack(pady=25)
        tk.Label(profil, text=f"Username: {self.username}",
                 font=("Arial", 12), bg="white").pack(pady=10)
        tk.Button(profil, text="Tutup", bg="#365B9D", fg="white",
                  relief="flat", command=profil.destroy).pack(pady=20)

    def logout(self):
        self.music_on = False
        self.hentikan_musik()
        if self.vlc_instance is not None:
            self.vlc_instance.release()
            self.vlc_instance = None
        self.on_logout()

    def belum_tersedia(self):
        messagebox.showinfo(
            "Informasi", "Fitur ini akan segera tersedia!")