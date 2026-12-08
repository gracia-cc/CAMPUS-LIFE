import tkinter as tk, sqlite3, os, calendar
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

JADWAL_AWAL = [
    ("PD_SENIN", "Pemrograman Dasar", 3, "2026", "E2.01.04", "Senin", "13:00", "15:30"),
    ("PD_KAMIS", "Pemrograman Dasar", 3, "2026", "E2.01.04", "Kamis", "13:00", "14:40"),
    ("MD_SEL", "Matematika Diskrit", 3, "2026", "E2.01.02", "Selasa", "07:00", "09:30"),
    ("AKSO_JUMAT", "Arsitektur Komputer dan Sistem Operasi", 3, "2026C", "E2.01.09", "Jumat", "07:00", "09:30"),
    ("AM_RABU", "Aljabar Matriks", 3, "2026", "E2.01.08", "Rabu", "13:00", "15:30"),
    ("MTK_KAMIS", "Matematika Dasar", 3, "2026", "E2.01.06", "Kamis", "15:30", "18:00"),
    ("ING_SEL", "Bahasa Inggris", 2, "2026", "VIRTUAL", "Selasa", "14:40", "16:10"),
    ("AGAMA_SENIN", "Agama Islam", 2, "2026", "VIRTUAL", "Senin", "16:20", "18:00"),
]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
WARNA_MATKUL = {"Pemrograman Dasar": "#DBEAFE", "Matematika Diskrit": "#FEF3C7", "Arsitektur Komputer dan Sistem Operasi": "#FCE7F3", "Aljabar Matriks": "#DCFCE7", "Matematika Dasar": "#E0E7FF", "Bahasa Inggris": "#FFEDD5", "Agama Islam": "#D1FAE5"}

def koneksi_database():
    return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db"))

def buat_tabel_todo():
    c = koneksi_database()
    c.execute("CREATE TABLE IF NOT EXISTS tugas (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, nama_tugas TEXT, mata_kuliah TEXT, deadline TEXT, selesai INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS jadwal_kuliah (id_jadwal TEXT, username TEXT, mata_kuliah TEXT, sks INTEGER, kelas TEXT, ruangan TEXT, hari TEXT, jam_mulai TEXT, jam_selesai TEXT, PRIMARY KEY (id_jadwal, username))")
    c.commit(); c.close()

class TodoPage(tk.Frame):
    def __init__(self, master, username, on_back=None, notifikasi_aktif=True):
        super().__init__(master, bg="#F4F6FA")
        self.username, self.on_back, self.notifikasi_aktif = username, on_back, notifikasi_aktif
        buat_tabel_todo(); self.siapkan_jadwal_awal()
        self.sudah_diberi_notifikasi, self.after_jam, self.after_notifikasi, self.jadwal_terpilih_id, self.peta_tugas_row, self.toast_aktif = set(), None, None, None, {}, None
        now = datetime.now(); self.bulan_kalender, self.tahun_kalender, self.tanggal_terpilih = now.month, now.year, now.strftime("%Y-%m-%d")
        self.tampilkan_selesai_var = tk.BooleanVar(value=False)
        self.buat_tampilan(); self.tampilkan_jadwal(); self.tampilkan_tugas(); self.tampilkan_kalender(); self.perbarui_jam()
        self.bind("<Destroy>", self.bersihkan_timer); self.after_notifikasi = self.after(1200, self.cek_notifikasi)

    def bersihkan_timer(self, event=None):
        if event is not None and event.widget is not self: return
        for a in [self.after_jam, self.after_notifikasi]:
            if a:
                try: self.after_cancel(a)
                except tk.TclError: pass
        if self.toast_aktif and self.toast_aktif.winfo_exists():
            try: self.toast_aktif.destroy()
            except tk.TclError: pass

    def siapkan_jadwal_awal(self):
        c = koneksi_database()
        if c.execute("SELECT COUNT(*) FROM jadwal_kuliah WHERE username=?", (self.username,)).fetchone()[0] == 0:
            for it in JADWAL_AWAL: c.execute("INSERT OR IGNORE INTO jadwal_kuliah VALUES (?,?,?,?,?,?,?,?,?)", (it[0], self.username, *it[1:]))
            c.commit()
        c.close()

    def kembali(self): self.on_back() if self.on_back else self.destroy()

    def buat_tampilan(self):
        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#365B9D", foreground="white")
        style.configure("Treeview", font=("Arial", 10), rowheight=30)
        style.map("Treeview", background=[("selected", "#93C5FD")])
        top = tk.Frame(self, bg="#365B9D", height=64); top.pack(fill="x"); top.pack_propagate(False)
        tk.Button(top, text="← Kembali", command=self.kembali, bg="#263B63", fg="white", font=("Arial", 10, "bold"), relief="flat", padx=14, pady=6, cursor="hand2").pack(side="left", padx=(20, 12), pady=14)
        tk.Label(top, text="📋  To-Do & Jadwal Kuliah", font=("Arial", 16, "bold"), bg="#365B9D", fg="white").pack(side="left")
        self.label_ringkasan = tk.Label(top, text="", font=("Arial", 9, "bold"), bg="#263B63", fg="white", padx=12, pady=6); self.label_ringkasan.pack(side="right", padx=20)
        self.banner_notif = tk.Frame(self, bg="#FEF3C7", highlightbackground="#F59E0B", highlightthickness=1)
        self.label_banner_notif = tk.Label(self.banner_notif, text="", bg="#FEF3C7", fg="#92400E", font=("Arial", 10, "bold"), anchor="w", justify="left")
        self.label_banner_notif.pack(side="left", fill="x", expand=True, padx=14, pady=8)
        tk.Button(self.banner_notif, text="✕", command=lambda: self.banner_notif.pack_forget(), bg="#FEF3C7", fg="#92400E", relief="flat", font=("Arial", 10, "bold"), cursor="hand2").pack(side="right", padx=10)
        wadah = tk.Frame(self, bg="#F4F6FA"); wadah.pack(fill="both", expand=True)
        self.canvas_scroll = tk.Canvas(wadah, bg="#F4F6FA", highlightthickness=0)
        sb = ttk.Scrollbar(wadah, orient="vertical", command=self.canvas_scroll.yview); self.canvas_scroll.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); self.canvas_scroll.pack(side="left", fill="both", expand=True)
        self.frame_scroll = tk.Frame(self.canvas_scroll, bg="#F4F6FA")
        self.window_scroll = self.canvas_scroll.create_window((0, 0), window=self.frame_scroll, anchor="nw")
        self.frame_scroll.bind("<Configure>", lambda e: self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all")))
        self.canvas_scroll.bind("<Configure>", lambda e: self.canvas_scroll.itemconfigure(self.window_scroll, width=e.width))
        self.canvas_scroll.bind("<Enter>", lambda e: self.canvas_scroll.bind_all("<MouseWheel>", lambda ev: self.canvas_scroll.yview_scroll(int(-1 * (ev.delta / 120)), "units")))
        self.canvas_scroll.bind("<Leave>", lambda e: self.canvas_scroll.unbind_all("<MouseWheel>"))
        hero = tk.Frame(self.frame_scroll, bg="white", highlightbackground="#E1E7EF", highlightthickness=1); hero.pack(fill="x", padx=20, pady=12)
        kiri = tk.Frame(hero, bg="white"); kiri.pack(side="left", padx=22, pady=15)
        tk.Label(kiri, text="WAKTU SEKARANG", bg="white", fg="#718096", font=("Arial", 9, "bold")).pack(anchor="w")
        self.label_jam = tk.Label(kiri, text="00:00:00", bg="white", fg="#243247", font=("Arial", 32, "bold")); self.label_jam.pack(anchor="w")
        self.label_tanggal = tk.Label(kiri, text="", bg="white", fg="#64748B", font=("Arial", 10)); self.label_tanggal.pack(anchor="w", pady=(2, 10))
        self.label_progress = tk.Label(kiri, text="Progress: 0/0 tugas selesai", bg="white", fg="#1D4ED8", font=("Arial", 9, "bold")); self.label_progress.pack(anchor="w")
        bar_bg = tk.Frame(kiri, bg="#E2E8F0", height=8, width=220); bar_bg.pack(anchor="w", pady=(6, 8)); bar_bg.pack_propagate(False)
        self.bar_progress = tk.Frame(bar_bg, bg="#16A34A"); self.bar_progress.place(relheight=1, relwidth=0)
        self.label_info_kalender = tk.Label(kiri, text=f"Deadline terpilih: {self.tanggal_terpilih}", bg="#EFF6FF", fg="#1D4ED8", font=("Arial", 9, "bold"), padx=10, pady=5); self.label_info_kalender.pack(anchor="w")
        tk.Label(kiri, text="Klik tanggal di kalender untuk isi deadline otomatis.\n• = ada tugas di tanggal itu.", bg="white", fg="#64748B", font=("Arial", 8), justify="left").pack(anchor="w", pady=(8, 0))
        ttk.Separator(hero, orient="vertical").pack(side="left", fill="y", padx=8, pady=12)
        kal = tk.Frame(hero, bg="white"); kal.pack(side="left", padx=15, pady=10)
        nav = tk.Frame(kal, bg="white"); nav.pack(fill="x")
        tk.Button(nav, text="‹", command=self.bulan_sebelumnya, bg="#F1F5F9", relief="flat", font=("Arial", 13, "bold"), width=3, cursor="hand2").pack(side="left")
        self.label_bulan = tk.Label(nav, text="", bg="white", font=("Arial", 11, "bold"), width=18); self.label_bulan.pack(side="left", padx=8)
        tk.Button(nav, text="›", command=self.bulan_berikutnya, bg="#F1F5F9", relief="flat", font=("Arial", 13, "bold"), width=3, cursor="hand2").pack(side="left")
        tk.Button(nav, text="Hari Ini", command=self.lompat_hari_ini, bg="#E0E7FF", fg="#1E40AF", relief="flat", font=("Arial", 9, "bold"), padx=10, pady=3, cursor="hand2").pack(side="right")
        self.frame_kalender = tk.Frame(kal, bg="white"); self.frame_kalender.pack(pady=(8, 0), anchor="w")
        kanan = tk.Frame(hero, bg="#F8FAFC", highlightbackground="#E2E8F0", highlightthickness=1); kanan.pack(side="right", fill="both", expand=True, padx=(15, 20), pady=15)
        tk.Label(kanan, text="⏰  DEADLINE TERDEKAT", bg="#F8FAFC", fg="#DC2626", font=("Arial", 9, "bold")).pack(anchor="w", padx=14, pady=(12, 4))
        self.label_deadline_terdekat = tk.Label(kanan, text="Tidak ada tugas aktif.", bg="#F8FAFC", fg="#1E293B", font=("Arial", 10), justify="left", wraplength=220); self.label_deadline_terdekat.pack(anchor="w", padx=14)
        tk.Label(kanan, text="📅  JADWAL BESOK", bg="#F8FAFC", fg="#2563EB", font=("Arial", 9, "bold")).pack(anchor="w", padx=14, pady=(14, 4))
        self.label_jadwal_besok = tk.Label(kanan, text="Tidak ada kuliah besok.", bg="#F8FAFC", fg="#1E293B", font=("Arial", 10), justify="left", wraplength=220); self.label_jadwal_besok.pack(anchor="w", padx=14, pady=(0, 12))
        self.frame_hari_ini = tk.Frame(self.frame_scroll, bg="#EFF6FF", highlightbackground="#BFDBFE", highlightthickness=1); self.frame_hari_ini.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(self.frame_hari_ini, text="📚  Kuliah Hari Ini:", bg="#EFF6FF", fg="#1E40AF", font=("Arial", 10, "bold")).pack(side="left", padx=14, pady=10)
        self.label_hari_ini = tk.Label(self.frame_hari_ini, text="", bg="#EFF6FF", fg="#1E293B", font=("Arial", 10)); self.label_hari_ini.pack(side="left", pady=10)
        self.frame_tugas_hari_ini = tk.Frame(self.frame_scroll, bg="#FEF3C7", highlightbackground="#F59E0B", highlightthickness=1); self.frame_tugas_hari_ini.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(self.frame_tugas_hari_ini, text="🔥  Tugas Deadline Hari Ini:", bg="#FEF3C7", fg="#92400E", font=("Arial", 11, "bold")).pack(side="left", padx=14, pady=12)
        self.label_tugas_hari_ini = tk.Label(self.frame_tugas_hari_ini, text="", bg="#FEF3C7", fg="#78350F", font=("Arial", 10, "bold")); self.label_tugas_hari_ini.pack(side="left", pady=12)
        konten = tk.Frame(self.frame_scroll, bg="#F4F6FA"); konten.pack(fill="both", expand=True, padx=20, pady=5)
        pt = tk.LabelFrame(konten, text="  ✅  TO-DO LIST  ", bg="white", fg="#243247", font=("Arial", 11, "bold"), padx=12, pady=10); pt.pack(fill="x", pady=(0, 12))
        form = tk.Frame(pt, bg="white"); form.pack(fill="x")
        for i, lbl in enumerate(["Nama tugas", "Mata kuliah", "Deadline (YYYY-MM-DD)", "Jam (HH:MM)"]):
            tk.Label(form, text=lbl, bg="white", font=("Arial", 9, "bold")).grid(row=0, column=i, sticky="w", padx=5, pady=4)
        self.input_tugas = ttk.Entry(form, width=28); self.input_tugas.grid(row=1, column=0, padx=5, pady=3, sticky="ew")
        self.pilihan_matkul = ttk.Combobox(form, width=32, state="readonly"); self.pilihan_matkul.grid(row=1, column=1, padx=5, pady=3, sticky="ew")
        self.input_tanggal = ttk.Entry(form, width=18); self.input_tanggal.grid(row=1, column=2, padx=5, pady=3, sticky="ew"); self.input_tanggal.insert(0, self.tanggal_terpilih)
        fj = tk.Frame(form, bg="white"); fj.grid(row=1, column=3, padx=5, pady=3, sticky="ew")
        self.input_jam = ttk.Entry(fj, width=8); self.input_jam.pack(side="left"); self.input_jam.insert(0, "23:59")
        for p in ("09:00", "13:00", "23:59"):
            tk.Button(fj, text=p, command=lambda x=p: (self.input_jam.delete(0, tk.END), self.input_jam.insert(0, x)), bg="#F1F5F9", relief="flat", font=("Arial", 8), padx=4, cursor="hand2").pack(side="left", padx=(3, 0))
        for k in range(4): form.grid_columnconfigure(k, weight=1)
        tb = tk.Frame(pt, bg="white"); tb.pack(fill="x", pady=10)
        for txt, cmd, bg in [("+ Tambah Tugas", self.tambah_tugas, "#2563EB"), ("✓ Selesaikan", self.selesaikan_tugas_terpilih, "#16A34A"), ("🗑 Hapus", self.hapus_tugas, "#DC2626")]:
            tk.Button(tb, text=txt, command=cmd, bg=bg, fg="white", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=7, cursor="hand2").pack(side="left", padx=(0, 8))
        tk.Checkbutton(tb, text="Tampilkan yang sudah selesai", variable=self.tampilkan_selesai_var, command=self.tampilkan_tugas, bg="white", fg="#475569", font=("Arial", 9)).pack(side="right")
        tk.Label(pt, text="Tip: Klik ☐ di kiri nama tugas untuk centang selesai.", bg="white", fg="#64748B", font=("Arial", 8)).pack(anchor="w", pady=(0, 6))
        self.tabel_tugas = ttk.Treeview(pt, columns=("cek", "nama", "matkul", "deadline", "status"), show="headings", height=7)
        for c, t, w, a in [("cek", "☐", 60, "center"), ("nama", "Nama Tugas", 220, "w"), ("matkul", "Mata Kuliah", 210, "w"), ("deadline", "Deadline", 135, "center"), ("status", "Status & Sisa Waktu", 280, "w")]:
            self.tabel_tugas.heading(c, text=t); self.tabel_tugas.column(c, width=w, anchor=a, stretch=False if c == "cek" else True)
        self.tabel_tugas.pack(fill="x")
        self.tabel_tugas.bind("<ButtonRelease-1>", self.klik_tabel_tugas); self.tabel_tugas.bind("<Double-1>", self.double_klik_tugas)
        pj = tk.LabelFrame(konten, text="  📅  JADWAL KULIAH  ", bg="white", fg="#243247", font=("Arial", 11, "bold"), padx=12, pady=10); pj.pack(fill="both", expand=True, pady=(0, 15))
        tk.Label(pj, text="Mata kuliah & SKS tidak bisa diubah. Pilih baris untuk ubah ruangan / hari / jam. Baris biru terang = kuliah hari ini.", bg="white", fg="#64748B", font=("Arial", 9)).pack(anchor="w", pady=(0, 7))
        self.tabel_jadwal = ttk.Treeview(pj, columns=("matkul", "sks", "kelas", "ruangan", "hari", "waktu"), show="headings", height=7)
        for c, t, w, a in [("matkul", "Mata Kuliah", 300, "w"), ("sks", "SKS", 55, "center"), ("kelas", "Kelas", 75, "center"), ("ruangan", "Ruangan", 105, "center"), ("hari", "Hari", 95, "center"), ("waktu", "Jam Kuliah", 130, "center")]:
            self.tabel_jadwal.heading(c, text=t); self.tabel_jadwal.column(c, width=w, anchor=a)
        self.tabel_jadwal.pack(fill="both", expand=True); self.tabel_jadwal.bind("<<TreeviewSelect>>", self.pilih_jadwal)
        ed = tk.Frame(pj, bg="white"); ed.pack(fill="x", pady=(10, 0))
        for i, lbl in enumerate(["Ruangan", "Hari", "Jam mulai (HH:MM)", "Jam selesai (HH:MM)"]):
            tk.Label(ed, text=lbl, bg="white", font=("Arial", 9, "bold")).grid(row=0, column=i, padx=5, sticky="w")
        self.edit_ruangan = ttk.Entry(ed, width=18); self.edit_ruangan.grid(row=1, column=0, padx=5, pady=4)
        self.edit_hari = ttk.Combobox(ed, values=HARI, state="readonly", width=15); self.edit_hari.grid(row=1, column=1, padx=5, pady=4)
        self.edit_mulai = ttk.Entry(ed, width=15); self.edit_mulai.grid(row=1, column=2, padx=5, pady=4)
        self.edit_selesai = ttk.Entry(ed, width=15); self.edit_selesai.grid(row=1, column=3, padx=5, pady=4)
        tk.Button(ed, text="💾 Simpan Perubahan Jadwal", command=self.simpan_perubahan_jadwal, bg="#0F766E", fg="white", relief="flat", font=("Arial", 9, "bold"), padx=12, pady=7, cursor="hand2").grid(row=1, column=4, padx=10)
        self.label_pesan_jadwal = tk.Label(pj, text="Pilih salah satu baris jadwal untuk mengedit.", bg="white", fg="#64748B", font=("Arial", 9)); self.label_pesan_jadwal.pack(anchor="w", pady=(5, 0))

    def perbarui_jam(self):
        if not self.winfo_exists(): return
        now = datetime.now(); self.label_jam.config(text=now.strftime("%H:%M:%S")); self.label_tanggal.config(text=f"{HARI[now.weekday()]}, {now.day} {BULAN[now.month-1]} {now.year}")
        if now.second == 0: self.tampilkan_tugas()
        self.after_jam = self.after(1000, self.perbarui_jam)

    def ambil_tanggal_bertugas(self):
        c = koneksi_database(); rows = c.execute("SELECT deadline FROM tugas WHERE username=? AND COALESCE(selesai,0)=0", (self.username,)).fetchall(); c.close()
        hasil, now = {}, datetime.now()
        for (dl,) in rows:
            try:
                dt = datetime.strptime(dl, "%Y-%m-%d %H:%M"); t = dt.strftime("%Y-%m-%d")
                hasil[t] = "terlambat" if dt < now else "dekat" if dt - now <= timedelta(hours=24) else hasil.get(t, "aman")
            except ValueError: pass
        return hasil

    def tampilkan_kalender(self):
        for w in self.frame_kalender.winfo_children(): w.destroy()
        self.label_bulan.config(text=f"{BULAN[self.bulan_kalender-1]} {self.tahun_kalender}")
        for col, n in enumerate(["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]):
            tk.Label(self.frame_kalender, text=n, bg="white", fg="#DC2626" if col == 6 else "#475569", font=("Arial", 8, "bold"), width=5).grid(row=0, column=col, padx=1, pady=2)
        now_str, peta = datetime.now().strftime("%Y-%m-%d"), self.ambil_tanggal_bertugas()
        for r, minggu in enumerate(calendar.monthcalendar(self.tahun_kalender, self.bulan_kalender), start=1):
            for col, tgl in enumerate(minggu):
                if tgl == 0: continue
                s = f"{self.tahun_kalender:04d}-{self.bulan_kalender:02d}-{tgl:02d}"; st = peta.get(s)
                bg, fg = ("#0F766E", "white") if s == self.tanggal_terpilih else ("#2563EB", "white") if s == now_str else ("#FEE2E2", "#B91C1C") if st == "terlambat" else ("#FEF3C7", "#B45309") if st == "dekat" else ("#DCFCE7", "#15803D") if st == "aman" else ("#F8FAFC", "#DC2626" if col == 6 else "#1E293B")
                tk.Button(self.frame_kalender, text=f"{tgl}•" if st else str(tgl), width=5, bg=bg, fg=fg, relief="flat", font=("Arial", 8, "bold" if s in (now_str, self.tanggal_terpilih) or st else "normal"), cursor="hand2", command=lambda x=s: self.pilih_tanggal_kalender(x)).grid(row=r, column=col, padx=1, pady=1)

    def pilih_tanggal_kalender(self, s):
        self.tanggal_terpilih = s; self.input_tanggal.delete(0, tk.END); self.input_tanggal.insert(0, s); self.label_info_kalender.config(text=f"Deadline terpilih: {s}"); self.tampilkan_kalender()

    def lompat_hari_ini(self):
        now = datetime.now(); self.bulan_kalender, self.tahun_kalender = now.month, now.year; self.pilih_tanggal_kalender(now.strftime("%Y-%m-%d"))

    def bulan_sebelumnya(self):
        self.bulan_kalender, self.tahun_kalender = (12, self.tahun_kalender - 1) if self.bulan_kalender == 1 else (self.bulan_kalender - 1, self.tahun_kalender); self.tampilkan_kalender()

    def bulan_berikutnya(self):
        self.bulan_kalender, self.tahun_kalender = (1, self.tahun_kalender + 1) if self.bulan_kalender == 12 else (self.bulan_kalender + 1, self.tahun_kalender); self.tampilkan_kalender()

    def format_sisa(self, sel):
        tot = int(abs(sel.total_seconds())); h, j, m = tot // 86400, (tot % 86400) // 3600, (tot % 3600) // 60
        return f"{h} hari {j} jam" if h else f"{j} jam {m} mnt" if j else f"{max(1, m)} menit"

    def evaluasi_status(self, dl, selesai, now):
        if selesai: return "selesai", "✔ Selesai"
        try: dt = datetime.strptime(dl, "%Y-%m-%d %H:%M")
        except ValueError: return "aman", "Format deadline tidak standar"
        d = (dt - now).total_seconds(); teks = self.format_sisa(dt - now)
        if d < 0: return "terlambat", f"⛔ TERLAMBAT {teks}"
        if d <= 3 * 3600: return "mendesak", f"🔥 {teks} LAGI!"
        if d <= 24 * 3600: return "dekat", f"⚠ {teks} lagi"
        if d <= 72 * 3600: return "segera", f"🟡 {teks} lagi"
        return "aman", f"🟢 {teks} lagi"

    def tampilkan_tugas(self):
        for i in self.tabel_tugas.get_children(): self.tabel_tugas.delete(i)
        self.peta_tugas_row.clear()
        c = koneksi_database(); tampil = self.tampilkan_selesai_var.get()
        rows = c.execute(f"SELECT id, nama_tugas, mata_kuliah, deadline, COALESCE(selesai,0) FROM tugas WHERE username=? {' ' if tampil else 'AND COALESCE(selesai,0)=0 '} ORDER BY COALESCE(selesai,0), deadline", (self.username,)).fetchall()
        aktif = c.execute("SELECT id, nama_tugas, mata_kuliah, deadline FROM tugas WHERE username=? AND COALESCE(selesai,0)=0 ORDER BY deadline", (self.username,)).fetchall()
        total = c.execute("SELECT COUNT(*) FROM tugas WHERE username=?", (self.username,)).fetchone()[0]
        selesai_jml = c.execute("SELECT COUNT(*) FROM tugas WHERE username=? AND COALESCE(selesai,0)=1", (self.username,)).fetchone()[0]
        c.close(); now = datetime.now()
        for mk, bg in WARNA_MATKUL.items():
            self.tabel_tugas.tag_configure("matkul_" + mk.replace(" ", "_"), background=bg)
        for tid, nama, matkul, dl, selesai in rows:
            tag, status = self.evaluasi_status(dl, selesai, now)
            tag_matkul = "matkul_" + matkul.replace(" ", "_")
            iid = self.tabel_tugas.insert("", "end", values=("☑" if selesai else "☐", nama, matkul, dl, status), tags=(tag_matkul,))
            self.peta_tugas_row[iid] = {"id": tid, "nama": nama, "matkul": matkul, "deadline": dl, "selesai": selesai}
        persen = int(selesai_jml / total * 100) if total else 0
        self.label_progress.config(text=f"Progress: {selesai_jml}/{total} tugas selesai ({persen}%)"); self.bar_progress.place(relwidth=persen / 100)
        if not rows and not tampil:
            self.tabel_tugas.insert("", "end", values=("", "🎉 Semua tugas beres! Tambah tugas baru di atas.", "", "", ""))
        dekat = sum(1 for r in aktif if self.evaluasi_status(r[3], 0, now)[0] in ("mendesak", "dekat"))
        telat = sum(1 for r in aktif if self.evaluasi_status(r[3], 0, now)[0] == "terlambat")
        self.label_ringkasan.config(text=f"Aktif: {len(aktif)}  |  Mendekati: {dekat}  |  Terlewat: {telat}")
        hari_ini_str = now.strftime("%Y-%m-%d")
        tugas_hari_ini = [r for r in aktif if r[3].startswith(hari_ini_str)]
        if tugas_hari_ini: self.label_tugas_hari_ini.config(text="  •  ".join([f"{r[1]} ({r[3][11:]})" for r in tugas_hari_ini]))
        else: self.label_tugas_hari_ini.config(text="Tidak ada tugas deadline hari ini. Aman! 🎉")
        if aktif: self.label_deadline_terdekat.config(text=f"{aktif[0][1]}\n{aktif[0][3]}")
        else: self.label_deadline_terdekat.config(text="Tidak ada tugas aktif.\nSantai! 🎉")
        if telat or dekat:
            self.label_banner_notif.config(text=f"PENGINGAT: ⛔ {telat} tugas TERLAMBAT  •  ⚠ {dekat} tugas MENDEKATI DEADLINE (<24 jam) — Segera selesaikan!")
            if not self.banner_notif.winfo_ismapped(): self.banner_notif.pack(fill="x", before=self.frame_scroll)
        elif self.banner_notif.winfo_ismapped(): self.banner_notif.pack_forget()

    def tambah_tugas(self):
        nama, matkul, tgl, jam = self.input_tugas.get().strip(), self.pilihan_matkul.get().strip() or "Umum / Lainnya", self.input_tanggal.get().strip(), self.input_jam.get().strip()
        if not nama: return messagebox.showwarning("Input Kurang", "Nama tugas tidak boleh kosong!")
        dl = f"{tgl} {jam}"
        try: datetime.strptime(dl, "%Y-%m-%d %H:%M")
        except ValueError: return messagebox.showwarning("Format Salah", "Tanggal YYYY-MM-DD dan jam HH:MM. Contoh: 2026-12-08 23:59")
        c = koneksi_database(); c.execute("INSERT INTO tugas (username, nama_tugas, mata_kuliah, deadline, selesai) VALUES (?,?,?,?,0)", (self.username, nama, matkul, dl)); c.commit(); c.close()
        self.input_tugas.delete(0, tk.END); self.tampilkan_tugas(); self.tampilkan_kalender(); self.cek_notifikasi(paksa_satu_kali=True)

    def klik_tabel_tugas(self, e):
        if self.tabel_tugas.identify_region(e.x, e.y) == "cell" and self.tabel_tugas.identify_column(e.x) == "#1":
            rid = self.tabel_tugas.identify_row(e.y)
            if rid: self.toggle_selesai(rid)

    def double_klik_tugas(self, e):
        rid = self.tabel_tugas.identify_row(e.y)
        if rid: self.toggle_selesai(rid)

    def toggle_selesai(self, iid):
        info = self.peta_tugas_row.get(iid)
        if not info: return
        c = koneksi_database(); c.execute("UPDATE tugas SET selesai=? WHERE id=? AND username=?", (0 if info["selesai"] else 1, info["id"], self.username)); c.commit(); c.close()
        self.tampilkan_tugas(); self.tampilkan_kalender()

    def selesaikan_tugas_terpilih(self):
        pil = self.tabel_tugas.selection()
        if not pil: return messagebox.showinfo("Info", "Pilih tugas dulu.")
        c = koneksi_database()
        for iid in pil:
            if iid in self.peta_tugas_row: c.execute("UPDATE tugas SET selesai=1 WHERE id=? AND username=?", (self.peta_tugas_row[iid]["id"], self.username))
        c.commit(); c.close(); self.tampilkan_tugas(); self.tampilkan_kalender()

    def hapus_tugas(self):
        pil = self.tabel_tugas.selection()
        if not pil: return messagebox.showinfo("Info", "Pilih tugas yang ingin dihapus dulu.")
        if not messagebox.askyesno("Konfirmasi", "Hapus tugas yang dipilih?"): return
        c = koneksi_database()
        for iid in pil:
            if iid in self.peta_tugas_row: c.execute("DELETE FROM tugas WHERE id=? AND username=?", (self.peta_tugas_row[iid]["id"], self.username))
        c.commit(); c.close(); self.tampilkan_tugas(); self.tampilkan_kalender()

    def cek_notifikasi(self, paksa_satu_kali=False):
        if not self.winfo_exists(): return
        if self.notifikasi_aktif:
            c = koneksi_database(); rows = c.execute("SELECT id, nama_tugas, mata_kuliah, deadline FROM tugas WHERE username=? AND COALESCE(selesai,0)=0 ORDER BY deadline", (self.username,)).fetchall(); c.close()
            now, pesan = datetime.now(), []
            for tid, nama, matkul, dl in rows:
                tag, status = self.evaluasi_status(dl, 0, now)
                if tag in ("terlambat", "mendesak", "dekat") and (tid, tag) not in self.sudah_diberi_notifikasi:
                    self.sudah_diberi_notifikasi.add((tid, tag)); pesan.append(f"• {nama} ({matkul})\n  {status}")
            if pesan:
                self.tampilkan_tugas()
                try: self.bell()
                except tk.TclError: pass
                self.tampilkan_toast("\n".join(pesan[:4]))
        if not paksa_satu_kali: self.after_notifikasi = self.after(30000, self.cek_notifikasi)

    def tampilkan_toast(self, isi):
        if self.toast_aktif and self.toast_aktif.winfo_exists(): self.toast_aktif.destroy()
        t = tk.Toplevel(self); self.toast_aktif = t; t.title("Notifikasi Deadline"); t.configure(bg="#FFFBEB"); t.resizable(False, False); t.attributes("-topmost", True)
        t.update_idletasks(); W, H = 400, 210; t.geometry(f"{W}x{H}+{t.winfo_screenwidth()-W-30}+{t.winfo_screenheight()-H-70}")
        h = tk.Frame(t, bg="#D97706", height=36); h.pack(fill="x"); h.pack_propagate(False)
        tk.Label(h, text="⏰ Pengingat Deadline Tugas", bg="#D97706", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=12)
        tk.Label(t, text=isi, bg="#FFFBEB", fg="#78350F", font=("Arial", 9), justify="left", anchor="nw", wraplength=370).pack(fill="both", expand=True, padx=14, pady=10)
        tk.Button(t, text="Mengerti", command=t.destroy, bg="#D97706", fg="white", relief="flat", font=("Arial", 9, "bold"), padx=14, pady=4, cursor="hand2").pack(pady=(0, 10))
        t.after(10000, lambda: t.destroy() if t.winfo_exists() else None)

    def tampilkan_jadwal(self):
        for i in self.tabel_jadwal.get_children(): self.tabel_jadwal.delete(i)
        c = koneksi_database(); rows = c.execute("SELECT id_jadwal, mata_kuliah, sks, kelas, ruangan, hari, jam_mulai, jam_selesai FROM jadwal_kuliah WHERE username=?", (self.username,)).fetchall(); c.close()
        rows.sort(key=lambda r: (HARI.index(r[5]) if r[5] in HARI else 99, r[6]))
        matkuls = []; hari_ini = HARI[datetime.now().weekday()]
        self.tabel_jadwal.tag_configure("hari_ini", background="#BFDBFE", font=("Arial", 10, "bold"))
        for idj, matkul, sks, kelas, ruang, hari, mulai, selesai in rows:
            tag_j = "jadwal_" + matkul.replace(" ", "_")
            self.tabel_jadwal.tag_configure(tag_j, background=WARNA_MATKUL.get(matkul, "white"))
            if hari == hari_ini: tag_j = "hari_ini"
            self.tabel_jadwal.insert("", "end", iid=idj, values=(matkul, sks, kelas, ruang, hari, f"{mulai} - {selesai}"), tags=(tag_j,))
            if matkul not in matkuls: matkuls.append(matkul)
        matkuls.append("Umum / Lainnya"); self.pilihan_matkul["values"] = matkuls
        if matkuls and not self.pilihan_matkul.get(): self.pilihan_matkul.set(matkuls[0])
        kuliah_hari_ini = [f"{r[1]} ({r[6]}-{r[7]}, {r[4]})" for r in rows if r[5] == hari_ini]
        self.label_hari_ini.config(text="  •  ".join(kuliah_hari_ini) if kuliah_hari_ini else "Tidak ada kuliah hari ini. Santai dulu! 🎉")
        besok = HARI[(datetime.now().weekday() + 1) % 7]
        kuliah_besok = [f"{r[1]} ({r[6]}-{r[7]})" for r in rows if r[5] == besok]
        self.label_jadwal_besok.config(text="\n".join(kuliah_besok) if kuliah_besok else "Tidak ada kuliah besok. 🎉")

    def pilih_jadwal(self, event=None):
        pil = self.tabel_jadwal.selection()
        if not pil: return
        self.jadwal_terpilih_id = pil[0]; matkul, _, _, ruang, hari, waktu = self.tabel_jadwal.item(pil[0], "values"); mulai, selesai = [x.strip() for x in waktu.split("-")]
        self.edit_ruangan.delete(0, tk.END); self.edit_ruangan.insert(0, ruang); self.edit_hari.set(hari)
        self.edit_mulai.delete(0, tk.END); self.edit_mulai.insert(0, mulai); self.edit_selesai.delete(0, tk.END); self.edit_selesai.insert(0, selesai)
        self.label_pesan_jadwal.config(text=f"Mengedit jadwal: {matkul}", fg="#0F766E")

    def simpan_perubahan_jadwal(self):
        if not self.jadwal_terpilih_id: return messagebox.showinfo("Info", "Pilih baris jadwal dulu.")
        ruang, hari, mulai, selesai = self.edit_ruangan.get().strip(), self.edit_hari.get().strip(), self.edit_mulai.get().strip(), self.edit_selesai.get().strip()
        if not all([ruang, hari, mulai, selesai]): return messagebox.showwarning("Peringatan", "Semua kolom harus diisi!")
        try:
            if datetime.strptime(selesai, "%H:%M") <= datetime.strptime(mulai, "%H:%M"): return messagebox.showwarning("Waktu Tidak Valid", "Jam selesai harus lebih besar dari jam mulai!")
        except ValueError: return messagebox.showwarning("Format Salah", "Gunakan HH:MM, contoh 13:00.")
        c = koneksi_database(); c.execute("UPDATE jadwal_kuliah SET ruangan=?, hari=?, jam_mulai=?, jam_selesai=? WHERE id_jadwal=? AND username=?", (ruang, hari, mulai, selesai, self.jadwal_terpilih_id, self.username)); c.commit(); c.close()
        self.label_pesan_jadwal.config(text="Perubahan jadwal berhasil disimpan!", fg="#15803D"); self.tampilkan_jadwal()