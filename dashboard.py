import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import os
import sqlite3
from datetime import datetime
import vlc


class DashboardPage(tk.Frame):
    """Dashboard glassmorphism CAMPUS LIFE dengan layout grid responsif."""

    def __init__(self, master, username, on_logout, on_todo=None, on_notes=None,
                 on_foodcourt=None, on_health=None):
        super().__init__(master, bg="#DCEBFA")
        self.username = username
        self.on_logout = on_logout
        self.on_todo = on_todo
        self.on_notes = on_notes
        self.on_foodcourt = on_foodcourt
        self.on_health = on_health
        self.language, self.music_on, self.volume = "Indonesia", False, 50
        self.vlc_instance = self.vlc_player = self.vlc_media = None
        lokasi = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(lokasi, "database.db")
        self.music_path = os.path.join(lokasi, "assets", "music.mp3")
        gambar_path = os.path.join(lokasi, "assets", "background.png")
        self.bg_original = self.bg_photo = None

        try:
            self.bg_original = Image.open(gambar_path).convert("RGB")
        except (FileNotFoundError, OSError) as e:
            print("Background tidak ditemukan:", e)

        self.bg_label = tk.Label(self, bg="#DCEBFA")
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_label.lower()
        self.bind("<Configure>", self.atur_background)

        # Lapisan konten utama
        self.content = tk.Frame(self, bg="#DCEBFA")
        self.content.pack(fill="both", expand=True)

        self.buat_header()
        self.buat_konten()

    def buat_header(self):
        header = tk.Frame(self.content, bg="#28558F", height=82)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="🎓  CAMPUS LIFE", font=("Arial", 23, "bold"),
                 bg="#28558F", fg="white").pack(side="left", padx=28)
        tk.Label(header, text="Manage Your Campus Life Better",
                 font=("Arial", 10), bg="#28558F", fg="#EAF3FF").pack(side="left", padx=(0, 10))

        tk.Button(header, text="Logout", command=self.logout, bg="#E75B68",
                  fg="white", activebackground="#D94A58", relief="flat",
                  font=("Arial", 10, "bold"), padx=17, pady=8,
                  cursor="hand2").pack(side="right", padx=(5, 22), pady=20)
        tk.Button(header, text="⚙ Pengaturan", command=self.tampilkan_pengaturan,
                  bg="#4776B5", fg="white", activebackground="#38669F",
                  relief="flat", font=("Arial", 10, "bold"), padx=14, pady=8,
                  cursor="hand2").pack(side="right", padx=5, pady=20)
        tk.Button(header, text=f"👤 {self.username}", command=self.tampilkan_profil,
                  bg="#4776B5", fg="white", activebackground="#38669F",
                  relief="flat", font=("Arial", 10, "bold"), padx=14, pady=8,
                  cursor="hand2").pack(side="right", padx=5, pady=20)

    def buat_konten(self):
        wrapper = tk.Frame(self.content, bg="#DCEBFA")
        wrapper.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(wrapper, bg="#DCEBFA", highlightthickness=0)
        scrollbar = tk.Scrollbar(wrapper, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.area = tk.Frame(self.canvas, bg="#DCEBFA")
        self.canvas_window = self.canvas.create_window((0, 0), window=self.area, anchor="nw")
        self.area.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.canvas_window, width=e.width))
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._scroll))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

        self.lbl_dashboard = tk.Label(self.area, text="Dashboard",
            font=("Arial", 25, "bold"), bg="#DCEBFA", fg="#123B73")
        self.lbl_dashboard.pack(anchor="w", padx=28, pady=(18, 0))
        self.lbl_subtitle = tk.Label(self.area, text=f"Selamat datang kembali, {self.username}! 👋",
            font=("Arial", 12), bg="#DCEBFA", fg="#244D7B")
        self.lbl_subtitle.pack(anchor="w", padx=30, pady=(2, 14))

        self.buat_statistik()
        self.buat_menu_grid()
        self.buat_panel_bawah()

    def _scroll(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def panel_kaca(self, parent, warna="#F2F8FF"):
        return tk.Frame(parent, bg=warna, highlightbackground="#FFFFFF",
                        highlightthickness=2, bd=0)

    def buat_statistik(self):
        bar = tk.Frame(self.area, bg="#DCEBFA")
        bar.pack(fill="x", padx=25, pady=(0, 14))
        self.stat_labels = []
        data = self.ambil_statistik()
        for i, (ikon, angka, label, warna) in enumerate([
            ("📋", data[0], "Total Tugas", "#EAF3FF"),
            ("✅", data[1], "Tugas Selesai", "#E5FAF4"),
            ("⏰", data[2], "Deadline Aktif", "#FFF2E8")
        ]):
            card = self.panel_kaca(bar, warna)
            card.grid(row=0, column=i, sticky="nsew", padx=6)
            tk.Label(card, text=ikon, font=("Arial", 23), bg=warna).pack(side="left", padx=(15, 8), pady=12)
            kol = tk.Frame(card, bg=warna)
            kol.pack(side="left", padx=5, pady=8)
            angka_label = tk.Label(kol, text=str(angka), font=("Arial", 19, "bold"),
                                   bg=warna, fg="#123B73")
            angka_label.pack(anchor="w")
            tk.Label(kol, text=label, font=("Arial", 9), bg=warna, fg="#45617F").pack(anchor="w")
            self.stat_labels.append(angka_label)
            bar.grid_columnconfigure(i, weight=1)

    def ambil_statistik(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                tables = [r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
                if "tugas" not in tables:
                    return (0, 0, 0)
                total, selesai = conn.execute(
                    "SELECT COUNT(*), COALESCE(SUM(selesai),0) FROM tugas WHERE username=?",
                    (self.username,)).fetchone()
                aktif = conn.execute(
                    "SELECT COUNT(*) FROM tugas WHERE username=? AND selesai=0",
                    (self.username,)).fetchone()[0]
                return total, selesai, aktif
        except sqlite3.Error:
            return (0, 0, 0)

    def buat_menu_grid(self):
        judul = tk.Label(self.area, text="Fitur Utama", font=("Arial", 16, "bold"),
                         bg="#DCEBFA", fg="#123B73")
        judul.pack(anchor="w", padx=30, pady=(2, 8))
        grid = tk.Frame(self.area, bg="#DCEBFA")
        grid.pack(fill="x", padx=24, pady=(0, 15))
        fitur = [
            ("📝", "Notes", "Catat materi dan ide kuliah", "#E7F1FF", self.on_notes),
            ("✅", "To-Do List", "Atur tugas dan deadline", "#E3F8F3", self.on_todo),
            ("🍱", "Food Court", "Pilih menu dan catat pengeluaran", "#FFF0E3", self.on_foodcourt),
            ("💗", "Kesehatan", "Pantau kebiasaan dan kesehatan", "#F0E9FF", self.on_health),
        ]
        self.menu_widgets = []
        for i, (ikon, nama, desc, warna, aksi) in enumerate(fitur):
            card = self.panel_kaca(grid, warna)
            card.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
            tk.Label(card, text=ikon, font=("Segoe UI Emoji", 32),
                     bg=warna).pack(pady=(14, 3))
            label = tk.Label(card, text=nama, font=("Arial", 14, "bold"),
                             bg=warna, fg="#123B73")
            label.pack(pady=(0, 4))
            deskripsi = tk.Label(card, text=desc, font=("Arial", 9),
                                 bg=warna, fg="#45617F", wraplength=220,
                                 justify="center")
            deskripsi.pack(padx=8, pady=(0, 12), fill="x")
            tombol = tk.Button(card, text="↗  Buka Fitur",
                command=aksi if aksi else self.belum_tersedia,
                bg="#3478C8", fg="white", activebackground="#245FA5",
                activeforeground="white", relief="flat", cursor="hand2",
                font=("Arial", 10, "bold"), padx=15, pady=7)
            tombol.pack(pady=(0, 15))
            self.menu_widgets.append((label, deskripsi, tombol))
            grid.grid_columnconfigure(i, weight=1, uniform="menu")

    def buat_panel_bawah(self):
        bawah = tk.Frame(self.area, bg="#DCEBFA")
        bawah.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        jadwal = self.panel_kaca(bawah, "#F4F8FF")
        deadline = self.panel_kaca(bawah, "#FFF4F5")
        aktivitas = self.panel_kaca(bawah, "#F4F8FF")
        for i, panel in enumerate((jadwal, deadline, aktivitas)):
            panel.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
            bawah.grid_columnconfigure(i, weight=1, uniform="panel")

        self.panel_jadwal(jadwal)
        self.panel_deadline(deadline)
        self.panel_aktivitas(aktivitas)

    def panel_jadwal(self, parent):
        tk.Label(parent, text="📅  Jadwal Kuliah Hari Ini",
                 font=("Arial", 12, "bold"), bg=parent["bg"], fg="#123B73").pack(anchor="w", padx=13, pady=(12, 8))
        hari = datetime.now().strftime("%A")
        terjemah = {"Monday":"Senin","Tuesday":"Selasa","Wednesday":"Rabu",
                    "Thursday":"Kamis","Friday":"Jumat","Saturday":"Sabtu","Sunday":"Minggu"}
        hari = terjemah.get(hari, hari)
        try:
            with sqlite3.connect(self.db_path) as conn:
                rows = conn.execute("""SELECT jam_mulai, jam_selesai, mata_kuliah
                    FROM jadwal_kuliah WHERE username=? AND hari=? ORDER BY jam_mulai LIMIT 4""",
                    (self.username, hari)).fetchall()
        except sqlite3.Error:
            rows = []
        if not rows:
            tk.Label(parent, text="Belum ada jadwal tersimpan untuk hari ini.",
                     bg=parent["bg"], fg="#64748B", font=("Arial", 9),
                     wraplength=260, justify="left").pack(anchor="w", padx=14, pady=(0, 14))
        for mulai, selesai, matkul in rows:
            tk.Label(parent, text=f"{mulai}–{selesai}   {matkul}",
                     bg=parent["bg"], fg="#243B5A", font=("Arial", 9),
                     anchor="w", wraplength=270).pack(fill="x", padx=14, pady=3)

    def panel_deadline(self, parent):
        tk.Label(parent, text="⏰  Deadline Terdekat",
                 font=("Arial", 12, "bold"), bg=parent["bg"], fg="#9D3447").pack(anchor="w", padx=13, pady=(12, 8))
        try:
            with sqlite3.connect(self.db_path) as conn:
                row = conn.execute("""SELECT nama_tugas, mata_kuliah, deadline FROM tugas
                    WHERE username=? AND selesai=0 ORDER BY deadline LIMIT 1""",
                    (self.username,)).fetchone()
        except sqlite3.Error:
            row = None
        teks = f"{row[0]}\n{row[1]}\nDeadline: {row[2]}" if row else "Belum ada tugas aktif.\nTambahkan tugas melalui To-Do List."
        tk.Label(parent, text=teks, bg=parent["bg"], fg="#713744",
                 font=("Arial", 10), justify="left", wraplength=270).pack(anchor="w", padx=14, pady=(0, 14))

    def panel_aktivitas(self, parent):
        tk.Label(parent, text="🕒  Aktivitas Terbaru",
                 font=("Arial", 12, "bold"), bg=parent["bg"], fg="#123B73").pack(anchor="w", padx=13, pady=(12, 8))
        tk.Label(parent, text="Aktivitas Notes dan Food Court akan ditampilkan di sini setelah pencatatan aktivitas diaktifkan.",
                 bg=parent["bg"], fg="#64748B", font=("Arial", 9),
                 wraplength=270, justify="left").pack(anchor="w", padx=14, pady=(0, 14))

    def atur_background(self, event):
        if event.width < 2 or event.height < 2 or self.bg_original is None:
            return
        try:
            gambar = self.bg_original.resize((event.width, event.height), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(gambar)
            self.bg_label.configure(image=self.bg_photo)
        except Exception as e:
            print("Gagal menampilkan background:", e)

    def buat_menu(self, parent, judul, deskripsi, perintah):
        # Dipertahankan untuk kompatibilitas bila dipanggil dari kode lain.
        kartu = self.panel_kaca(parent)
        kartu.pack(fill="x", pady=6)
        tk.Label(kartu, text=judul, bg=kartu["bg"], fg="#123B73",
                 font=("Arial", 13, "bold")).pack(anchor="w", padx=12, pady=6)
        tk.Label(kartu, text=deskripsi, bg=kartu["bg"], fg="#45617F").pack(anchor="w", padx=12)
        tk.Button(kartu, text="Buka Fitur", command=perintah).pack(anchor="e", padx=12, pady=8)

    def tampilkan_profil(self):
        profil = tk.Toplevel(self)
        profil.title("Profil Pengguna")
        profil.geometry("350x250")
        profil.resizable(False, False)
        profil.configure(bg="white")

        tk.Label(
            profil,
            text="Profil Pengguna",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#263B63",
        ).pack(pady=25)

        tk.Label(
            profil,
            text=f"Username: {self.username}",
            font=("Arial", 12),
            bg="white",
        ).pack(pady=10)

        tk.Button(
            profil,
            text="Tutup",
            bg="#365B9D",
            fg="white",
            relief="flat",
            command=profil.destroy,
        ).pack(pady=20)

    def tampilkan_pengaturan(self):
        pengaturan = tk.Toplevel(self)
        pengaturan.title("Pengaturan CAMPUS LIFE")
        pengaturan.geometry("420x480")
        pengaturan.resizable(False, False)
        pengaturan.configure(bg="white")

        tk.Label(
            pengaturan,
            text="Pengaturan",
            font=("Arial", 20, "bold"),
            bg="white",
            fg="#263B63",
        ).pack(pady=20)

        tk.Label(
            pengaturan,
            text="Bahasa Aplikasi",
            font=("Arial", 11, "bold"),
            bg="white",
        ).pack(anchor="w", padx=30)

        bahasa = tk.StringVar(value=self.language)

        tk.OptionMenu(
            pengaturan,
            bahasa,
            "Indonesia",
            "English",
            command=self.ubah_bahasa,
        ).pack(fill="x", padx=30, pady=8)

        tk.Label(
            pengaturan,
            text="Musik Latar",
            font=("Arial", 11, "bold"),
            bg="white",
        ).pack(anchor="w", padx=30, pady=(15, 5))

        musik = tk.BooleanVar(value=self.music_on)

        tk.Checkbutton(
            pengaturan,
            text="Aktifkan musik",
            variable=musik,
            bg="white",
            command=lambda: self.toggle_musik(musik),
        ).pack(anchor="w", padx=30)

        tk.Label(
            pengaturan,
            text="Volume Musik",
            font=("Arial", 11, "bold"),
            bg="white",
        ).pack(anchor="w", padx=30, pady=(15, 5))

        volume = tk.Scale(
            pengaturan,
            from_=0,
            to=100,
            orient="horizontal",
            bg="white",
            highlightthickness=0,
            command=self.ubah_volume,
        )
        volume.set(self.volume)
        volume.pack(fill="x", padx=30)

        tk.Label(
            pengaturan,
            text="Latar Belakang",
            font=("Arial", 11, "bold"),
            bg="white",
        ).pack(anchor="w", padx=30, pady=(15, 5))

        tk.Button(
            pengaturan,
            text="Pilih Background dari Laptop",
            bg="#365B9D",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.ganti_background,
        ).pack(fill="x", padx=30, pady=8)

        tk.Button(
            pengaturan,
            text="Tutup",
            bg="#777777",
            fg="white",
            relief="flat",
            command=pengaturan.destroy,
        ).pack(pady=20)

    def ubah_bahasa(self, bahasa):
        self.language = bahasa
        if bahasa == "Indonesia":
            self.lbl_subtitle.config(text=f"Selamat datang kembali, {self.username}! 👋")
            daftar = [
                ("Notes", "Catat materi dan ide kuliah", "↗  Buka Fitur"),
                ("To-Do List", "Atur tugas dan deadline", "↗  Buka Fitur"),
                ("Food Court", "Pilih menu dan catat pengeluaran", "↗  Buka Fitur"),
                ("Kesehatan", "Pantau kebiasaan dan kesehatan", "↗  Buka Fitur"),
            ]
        else:
            self.lbl_subtitle.config(text=f"Welcome back, {self.username}! 👋")
            daftar = [
                ("Notes", "Write down your lecture notes", "↗  Open Feature"),
                ("To-Do List", "Manage tasks and deadlines", "↗  Open Feature"),
                ("Food Court", "Choose meals and track expenses", "↗  Open Feature"),
                ("Health", "Track your health and habits", "↗  Open Feature"),
            ]
        for widgets, teks in zip(self.menu_widgets, daftar):
            widgets[0].config(text=teks[0])
            widgets[1].config(text=teks[1])
            widgets[2].config(text=teks[2])

    def toggle_musik(self, musik):
        if musik.get():
            if not os.path.exists(self.music_path):
                messagebox.showwarning(
                    "Musik Tidak Ditemukan",
                    "File music.mp3 tidak ditemukan di folder assets.",
                )
                musik.set(False)
                return

            try:
                import vlc
            
                if self.vlc_instance is None:
                    self.vlc_instance = vlc.Instance("--no-video", "--quiet")

                if self.vlc_instance is None:
                    raise RuntimeError("VLC gagal dijalankan.")

                self.vlc_player = self.vlc_instance.media_player_new()
                self.vlc_media = self.vlc_instance.media_new(
                    self.music_path
                )
                self.vlc_media.add_option(":input-repeat=-1")
                self.vlc_player.set_media(self.vlc_media)
                self.vlc_player.audio_set_volume(self.volume)

                hasil = self.vlc_player.play()

                if hasil == -1:
                    raise RuntimeError(
                        "VLC gagal memulai pemutaran musik."
                    )

                self.music_on = True
                print("Musik berhasil diputar menggunakan VLC.")

            except Exception as e:
                self.music_on = False
                musik.set(False)
                self.hentikan_musik()
                messagebox.showerror(
                    "Musik Error",
                    f"Gagal memutar musik:\n{e}",
                )
        else:
            self.music_on = False
            self.hentikan_musik()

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

        if self.vlc_player is not None:
            self.vlc_player.audio_set_volume(self.volume)

    def ganti_background(self):
        file_gambar = filedialog.askopenfilename(
            title="Pilih gambar background",
            filetypes=[
                ("File gambar", "*.png *.jpg *.jpeg"),
            ],
        )

        if file_gambar:
            try:
                gambar_baru = Image.open(file_gambar).convert("RGB")
                self.bg_original = gambar_baru
                self.update_idletasks()

                event = type(
                    "Event",
                    (),
                    {
                        "width": self.winfo_width(),
                        "height": self.winfo_height(),
                    },
                )()

                self.atur_background(event)
                messagebox.showinfo(
                    "Berhasil",
                    "Background berhasil diganti!",
                )

            except Exception as e:
                messagebox.showerror(
                    "Gagal",
                    f"Gambar tidak dapat dibuka:\n{e}",
                )

    def logout(self):
        self.music_on = False
        self.hentikan_musik()

        if self.vlc_instance is not None:
            self.vlc_instance.release()
            self.vlc_instance = None

        self.on_logout()

    def belum_tersedia(self):
        messagebox.showinfo(
            "Informasi",
            "Fitur ini akan segera tersedia!",
         "Informasi",
            "Fitur ini akan segera tersedia!",
        ) 
