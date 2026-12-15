import json, os, sqlite3, tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, simpledialog, ttk

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "database.db")
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")
C = {"bg":"#f4f7fd","border":"#dce5f4","text":"#182746","muted":"#66738e","blue":"#315de5","sidebar":"#203f78","green":"#13b88a"}
WARNA_MENU = {"Beranda":"#315DE5", "Jadwal Kuliah":"#28736B", "Absensi":"#7C3AED"}

HARI = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
BULAN_ID = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]
JADWAL_AWAL = [
    ("PD_SENIN","Pemrograman Dasar",3,"E2.01.04","Senin","13:00","15:30"),("PD_KAMIS","Pemrograman Dasar",3,"E2.01.04","Kamis","13:00","14:40"),
    ("MD_SEL","Matematika Diskrit",3,"E2.01.02","Selasa","07:00","09:30"),("AKSO_JUMAT","Arsitektur Komputer dan Sistem Operasi",3,"E2.01.09","Jumat","07:00","09:30"),
    ("AM_RABU","Aljabar Matriks",3,"E2.01.08","Rabu","13:00","15:30"),("MTK_KAMIS","Matematika Dasar",3,"E2.01.06","Kamis","15:30","18:00"),
    ("ING_SEL","Bahasa Inggris",2,"VIRTUAL","Selasa","14:40","16:10"),("AGAMA_SENIN","Agama Islam",2,"VIRTUAL","Senin","16:20","18:00")]
DASH_IDS = ("PD_SENIN","MD_SEL","AKSO_JUMAT","AM_RABU","MTK_KAMIS")
WARNA_JADWAL = {"Pemrograman Dasar":"#4b8ff0","Matematika Diskrit":"#9b59dd","Arsitektur Komputer dan Sistem Operasi":"#2fbe91","Aljabar Matriks":"#2fbe91","Matematika Dasar":"#f39a42","Bahasa Inggris":"#f39a42","Agama Islam":"#2fbe91"}
WARNA_MATKUL = {"Pemrograman Dasar":"#DBEAFE","Matematika Diskrit":"#FEF3C7","Arsitektur Komputer dan Sistem Operasi":"#FCE7F3","Aljabar Matriks":"#DCFCE7","Matematika Dasar":"#E0E7FF","Bahasa Inggris":"#FFEDD5","Agama Islam":"#D1FAE5"}
STATUS_PRESENSI = {"Hadir":("#10b981","#d1fae5"),"Izin":("#f59e0b","#fef3c7"),"Sakit":("#3b82f6","#dbeafe"),"Alfa":("#ef4444","#fee2e2")}

def db():
    con = sqlite3.connect(DB_PATH, timeout=30); con.execute("PRAGMA busy_timeout = 30000"); return con
def siap_db():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS jadwal_kuliah (id_jadwal TEXT, username TEXT, mata_kuliah TEXT, sks INTEGER DEFAULT 0, kelas TEXT DEFAULT '', ruangan TEXT DEFAULT '', hari TEXT DEFAULT '', jam_mulai TEXT DEFAULT '', jam_selesai TEXT DEFAULT '', dosen TEXT DEFAULT '')")
    if "dosen" not in {r[1] for r in con.execute("PRAGMA table_info(jadwal_kuliah)")}: con.execute("ALTER TABLE jadwal_kuliah ADD COLUMN dosen TEXT DEFAULT ''")
    con.execute("CREATE TABLE IF NOT EXISTS presensi (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL, mata_kuliah TEXT NOT NULL, tanggal TEXT NOT NULL, status TEXT NOT NULL)")
    con.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_presensi ON presensi (username, mata_kuliah, tanggal)")
    con.commit

def F(p, bg, **k): return tk.Frame(p, bg=bg, **k)
def L(p, t, s=9, b=False, fg=None, bg=None, **k): return tk.Label(p, text=t, font=("Segoe UI", s, "bold" if b else "normal"), fg=fg or C["text"], bg=bg or p["bg"], **k)
def B(p, t, cmd, bg=C["blue"], fg="white", s=9, **k): return tk.Button(p, text=t, command=cmd, font=("Segoe UI", s, "bold"), bg=bg, fg=fg, relief="flat", bd=0, cursor="hand2", activebackground=bg, activeforeground=fg, **k)

class JadwalPage(tk.Frame):
    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg=C["bg"]); self.username, self.on_back = username, on_back
        self.settings, self.target, self.after_jam, self.popup_jadwal, self.jadwal_terpilih_id = {}, 80, None, None, None
        self.status, self.show_all_history, self.halaman_aktif = tk.StringVar(value="Hadir"), False, "Beranda"
        self.load_settings(); siap_db(); self.isi_jadwal_awal()
        self.buat_tampilan(); self.tampilkan_jadwal(); self.perbarui_data(); self.perbarui_dashboard(); self.perbarui_jam(); self.pilih_tab("Beranda")
        self.bind("<Destroy>", self.hentikan_timer)

    def load_settings(self):
        try:
            with open(SETTINGS_PATH, encoding="utf-8") as f: self.settings = json.load(f)
            if isinstance(self.settings, dict): self.target = int(self.settings.get("attendance_target", 80))
        except FileNotFoundError: pass
        except (json.JSONDecodeError, ValueError) as e: messagebox.showwarning("Pengaturan", f"Pengaturan tidak dapat dibaca.\n\n{e}", parent=self)
    def isi_jadwal_awal(self):
        con = db()
        if con.execute("SELECT COUNT(*) FROM jadwal_kuliah WHERE username=?", (self.username,)).fetchone()[0] == 0:
            con.executemany("INSERT INTO jadwal_kuliah (id_jadwal, username, mata_kuliah, sks, ruangan, hari, jam_mulai, jam_selesai, dosen) VALUES (?,?,?,?,?,?,?,?,?)", [(i[0], self.username, i[1], i[2], i[3], i[4], i[5], i[6], "") for i in JADWAL_AWAL])
        con.commit(); con.close()
    def card(self, p, padx=14, pady=12): return F(p, "white", highlightbackground=C["border"], highlightthickness=1, padx=padx, pady=pady)

    def buat_halaman_scroll(self, bg):
        holder = F(self.container, bg); canvas = tk.Canvas(holder, bg=bg, highlightthickness=0); canvas.pack(fill="both", expand=True)
        content = F(canvas, bg); win = canvas.create_window((0, 0), window=content, anchor="nw")
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win, width=e.width))
        return content, holder, canvas

    def buat_tampilan(self):
        st = ttk.Style(self); st.theme_use("clam")
        st.configure("Schedule.Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#DCEAE2", foreground="#173F3C", relief="flat")
        st.configure("Schedule.Treeview", font=("Segoe UI", 9), rowheight=32, background="#FFFEFA", foreground="#263C39", fieldbackground="#FFFEFA", borderwidth=0)
        st.map("Schedule.Treeview", background=[("selected", "#C6DDD1")], foreground=[("selected", "#173F3C")])
        header = F(self, C["sidebar"], height=58); header.pack(fill="x"); header.pack_propagate(False)
        L(header, "🎓", 22, fg="#73b6fa", bg=C["sidebar"]).pack(side="left", padx=(18, 6))
        L(header, "Campus Life", 15, True, "white", C["sidebar"]).pack(side="left")
        B(header, "←  Kembali", self.kembali_dashboard, bg="#31558D", padx=14, pady=7).pack(side="right", padx=16, pady=10)
        nav = F(self, "white", highlightbackground=C["border"], highlightthickness=1, height=48); nav.pack(fill="x"); nav.pack_propagate(False)
        nav.grid_columnconfigure((0, 1, 2), weight=1, uniform="nav")
        self.sidebar_buttons = {}
        for i, (label, page) in enumerate([("⌂  Beranda", "Beranda"), ("▦  Jadwal Kuliah", "Jadwal Kuliah"), ("✓  Absensi", "Absensi")]):
            btn = B(nav, label, lambda p=page: self.pilih_tab(p), bg="white", fg=C["text"], s=10); btn.grid(row=0, column=i, sticky="nsew", padx=1, pady=6); self.sidebar_buttons[page] = btn
        self.container = F(self, C["bg"]); self.container.pack(fill="both", expand=True)
        self.dashboard_tab, dh, self.dashboard_canvas = self.buat_halaman_scroll(C["bg"])
        self.schedule_tab, sh, self.schedule_canvas = self.buat_halaman_scroll("#F7F5EF")
        self.absensi_tab, ah, self.absensi_canvas = self.buat_halaman_scroll(C["bg"])
        self.absensi_content = self.absensi_tab
        self.pages = {"Beranda": dh, "Jadwal Kuliah": sh, "Absensi": ah}
        self.canvases = {"Beranda": self.dashboard_canvas, "Jadwal Kuliah": self.schedule_canvas, "Absensi": self.absensi_canvas}
        self.bind_all("<MouseWheel>", lambda e: self.canvases.get(self.halaman_aktif, self.dashboard_canvas).yview_scroll(-1 * (e.delta // 120), "units"))
        self.buat_tampilan_dashboard(); self.buat_tampilan_jadwal(); self.buat_tampilan_absensi()

    def pilih_tab(self, nama):
        if nama == "Dashboard": nama = "Beranda"
        self.halaman_aktif = nama
        for h in self.pages.values(): h.pack_forget()
        self.pages.get(nama, self.pages["Beranda"]).pack(fill="both", expand=True)
        self.terapkan_warna_tombol(nama)

    def terapkan_warna_tombol(self, nama):
        for page, btn in self.sidebar_buttons.items():
            aktif = page == nama; warna = WARNA_MENU[page]
            if aktif: btn.configure(bg=warna, fg="white", activebackground=warna, activeforeground="white")
            else: btn.configure(bg="white", fg=C["text"], activebackground="#F1F5F9", activeforeground=C["text"])
    def perbarui_sidebar(self, nama=None): self.terapkan_warna_tombol(nama or self.halaman_aktif)
    def kembali_dashboard(self):
        if self.on_back: self.on_back()

    def buat_tampilan_dashboard(self):
        p = self.dashboard_tab; p.grid_columnconfigure((0,1), weight=1); p.grid_rowconfigure(2, weight=1)
        header = F(p, C["bg"], padx=20, pady=16); header.grid(row=0, column=0, columnspan=2, sticky="ew")
        L(header, "Halo, Mahasiswa! 👋", 20, True).pack(anchor="w"); L(header, "Semangat menjalani perkuliahan hari ini!", 11, fg="#52617a").pack(anchor="w")
        summary = F(p, C["bg"]); summary.grid(row=1, column=0, columnspan=2, sticky="ew", padx=14); self.dashboard_summary = []
        for col, (icon, title, init, tint) in enumerate([("📘","Total Mata Kuliah","0 Mata Kuliah","#edf3ff"),("★","Total SKS","0 SKS","#fff4ec"),("◌","Kehadiran","0%","#eaf9f5")]):
            summary.grid_columnconfigure(col, weight=1, uniform="summary")
            tile = F(summary, tint, highlightbackground=C["border"], highlightthickness=1, padx=12, pady=12); tile.grid(row=0, column=col, sticky="ew", padx=6, pady=6)
            L(tile, icon, 23, True, C["blue"], tint).pack(side="left", padx=(2,10)); txt = F(tile, tint); txt.pack(side="left", fill="y")
            L(txt, title, 9, True, bg=tint).pack(anchor="w"); val = L(txt, init, 12, True, bg=tint); val.pack(anchor="w")
            tgt = L(txt, f"(Target: {self.target}%)", 8, fg=C["muted"], bg=tint) if title=="Kehadiran" else None
            if tgt: tgt.pack(anchor="w")
            self.dashboard_summary.append((val, tgt))
        weekly = self.card(p); weekly.grid(row=2, column=0, sticky="nsew", padx=6, pady=6); weekly.grid_columnconfigure(0, weight=1); weekly.grid_rowconfigure(1, weight=1)
        wh = F(weekly, "white"); wh.grid(row=0, column=0, sticky="ew", pady=(0,8)); wh.grid_columnconfigure(0, weight=1)
        L(wh, "▦  Jadwal Mingguan", 12, True, bg="white").grid(row=0, column=0, sticky="w")
        B(wh, "Lihat Semua →", lambda: self.pilih_tab("Jadwal Kuliah"), bg="white", fg=C["blue"]).grid(row=0, column=1, sticky="e")
        self.dashboard_weekly_rows = F(weekly, "white"); self.dashboard_weekly_rows.grid(row=1, column=0, sticky="nsew")
        right = F(p, C["bg"]); right.grid(row=2, column=1, sticky="nsew"); right.grid_columnconfigure(0, weight=1)
        today = self.card(right); today.grid(row=0, column=0, sticky="ew", padx=6, pady=6)
        L(today, "📚  Jadwal Hari Ini", 12, True, bg="white").pack(anchor="w", pady=(0,8))
        self.dashboard_today_label = L(today, "Tidak ada kuliah hari ini.", 9, fg="#6E5B3E", bg="#FFF2D9", anchor="w", justify="left", padx=10, pady=9); self.dashboard_today_label.pack(fill="x")
        target = self.card(right); target.grid(row=1, column=0, sticky="ew", padx=6, pady=6); target.grid_columnconfigure(0, weight=1)
        th = F(target, "white"); th.grid(row=0, column=0, sticky="ew"); th.grid_columnconfigure(0, weight=1)
        L(th, "◎  Target Kehadiran", 12, True, bg="white").grid(row=0, column=0, sticky="w")
        B(th, "Atur Target →", self.configure_target, bg="white", fg=C["blue"]).grid(row=0, column=1, sticky="e")
        pr = F(target, "white"); pr.grid(row=1, column=0, sticky="ew", pady=(12,4)); pr.grid_columnconfigure(0, weight=1)
        self.dashboard_progress = ttk.Progressbar(pr, maximum=100, value=0); self.dashboard_progress.grid(row=0, column=0, sticky="ew", padx=(0,10))
        self.dashboard_progress_label = L(pr, "0%", 13, True, bg="white"); self.dashboard_progress_label.grid(row=0, column=1)
    def perbarui_dashboard(self):
        con = db(); ph = ",".join("?" for _ in DASH_IDS)
        courses = con.execute(f"SELECT mata_kuliah, MAX(sks) FROM jadwal_kuliah WHERE username=? AND id_jadwal IN ({ph}) GROUP BY mata_kuliah", (self.username, *DASH_IDS)).fetchall()
        total, hadir = con.execute("SELECT COUNT(*), SUM(CASE WHEN status='Hadir' THEN 1 ELSE 0 END) FROM presensi WHERE username=?", (self.username,)).fetchone()
        today = HARI[datetime.now().weekday()]
        today_c = con.execute("SELECT mata_kuliah, jam_mulai, jam_selesai, ruangan FROM jadwal_kuliah WHERE username=? AND hari=? ORDER BY jam_mulai", (self.username, today)).fetchall()
        weekly = con.execute(f"SELECT id_jadwal, mata_kuliah, sks, hari, jam_mulai, jam_selesai, ruangan FROM jadwal_kuliah WHERE username=? AND id_jadwal IN ({ph}) ORDER BY CASE hari WHEN 'Senin' THEN 1 WHEN 'Selasa' THEN 2 WHEN 'Rabu' THEN 3 WHEN 'Kamis' THEN 4 WHEN 'Jumat' THEN 5 ELSE 6 END, jam_mulai", (self.username, *DASH_IDS)).fetchall()
        con.close(); total, hadir = total or 0, hadir or 0; persen = round(hadir/total*100) if total else 0
        self.dashboard_summary[0][0].config(text="7 Mata Kuliah"); self.dashboard_summary[1][0].config(text=f"{sum(r[1] or 0 for r in courses)} SKS")
        self.dashboard_summary[2][0].config(text=f"{persen}%"); self.dashboard_summary[2][1].config(text=f"(Target: {self.target}%)")
        self.dashboard_progress.configure(value=persen); self.dashboard_progress_label.config(text=f"{persen}%")
        self.dashboard_today_label.config(text="\n".join(f"{c} ({s}-{e}, {r})" for c,s,e,r in today_c) or "Tidak ada kuliah hari ini.")
        for w in self.dashboard_weekly_rows.winfo_children(): w.destroy()
        monday = datetime.now().date() - timedelta(days=datetime.now().weekday())
        for _, course, sks, day, start, end, room in weekly:
            date = monday + timedelta(days=HARI.index(day)); color = WARNA_JADWAL.get(course, "#4b8ff0")
            row = F(self.dashboard_weekly_rows, "#fbfcff", highlightbackground="#e7edf7", highlightthickness=1, padx=7, pady=5); row.pack(fill="x", pady=2)
            box = F(row, "#eef3fc", width=64); box.pack(side="left", fill="y", padx=(0,8)); box.pack_propagate(False)
            L(box, day[:3], 9, True, bg="#eef3fc").pack(anchor="w", padx=8, pady=(4,0)); L(box, f"{date.day} {BULAN_ID[date.month-1]}", 8, fg=C["muted"], bg="#eef3fc").pack(anchor="w", padx=8)
            F(row, color, width=5).pack(side="left", fill="y", padx=(0,10)); info = F(row, "#fbfcff"); info.pack(side="left", fill="both", expand=True)
            L(info, course, 9, True, bg="#fbfcff").pack(fill="x"); L(info, f"{start} – {end}  •  {room}", 8, fg=C["muted"], bg="#fbfcff").pack(fill="x")
    def configure_target(self):
        v = simpledialog.askinteger("Atur Target Kehadiran", "Masukkan target kehadiran (1–100%):", parent=self.winfo_toplevel(), minvalue=1, maxvalue=100, initialvalue=self.target)
        if v is None: return
        self.target = v; self.settings["attendance_target"] = v; self.settings["updated_at"] = datetime.now().isoformat(timespec="seconds")
        try:
            os.makedirs(BASE_DIR, exist_ok=True)
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f: json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except OSError as e: messagebox.showerror("Gagal menyimpan", f"Pengaturan tidak dapat disimpan:\n{e}", parent=self.winfo_toplevel()); return
        self.perbarui_dashboard()

    def buat_tampilan_jadwal(self):
        header = F(self.schedule_tab, "#FFFEFA", height=72); header.pack(fill="x"); header.pack_propagate(False)
        logo = F(header, "#FFFEFA"); logo.pack(side="left", padx=(18,12))
        L(logo, "🎓", 26, fg="#28736B", bg="#FFFEFA").pack(side="left", padx=(0,8)); L(logo, "CAMPUS\nLIFE", 10, True, "#173F3C", "#FFFEFA").pack(side="left")
        F(header, "#D9E2DA", width=2, height=45).pack(side="left", padx=12); title = F(header, "#FFFEFA"); title.pack(side="left", fill="y", pady=12)
        L(title, "Jadwal Kuliah", 16, True, "#173F3C", "#FFFEFA").pack(anchor="w"); L(title, "Kelola jadwal perkuliahanmu dengan mudah!", 9, fg="#71827B", bg="#FFFEFA").pack(anchor="w", pady=(2,0))
        content = F(self.schedule_tab, "#F7F5EF", padx=14, pady=12); content.pack(fill="both", expand=True)
        hero = F(content, "#F7F5EF"); hero.pack(fill="x", pady=(0,12)); hero.grid_columnconfigure((0,1), weight=1, uniform="hero")
        cur = F(hero, "#28736B", highlightbackground="#DADFD7", highlightthickness=1, padx=16, pady=12); cur.grid(row=0, column=0, sticky="nsew", padx=5)
        L(cur, "◷  WAKTU SEKARANG", 9, True, "white", "#28736B").pack(anchor="w")
        self.label_jam = L(cur, "00:00:00", 25, True, "white", "#28736B"); self.label_jam.pack(anchor="w", pady=(3,0))
        self.label_tanggal = L(cur, "", 9, fg="#E1F2E8", bg="#28736B"); self.label_tanggal.pack(anchor="w", pady=(2,0))
        today = F(hero, "white", highlightbackground="#DADFD7", highlightthickness=1, padx=14, pady=12); today.grid(row=0, column=1, sticky="nsew", padx=5)
        L(today, "📚  KULIAH HARI INI", 9, True, "#28736B", "white").pack(anchor="w", pady=(0,7))
        self.label_hari_ini = L(today, "Tidak ada kuliah hari ini.", 9, fg="#6E5B3E", bg="#FFF2D9", anchor="w", justify="left", wraplength=420, padx=10, pady=9); self.label_hari_ini.pack(fill="x")
        besok_f = F(content, "white", highlightbackground="#DADFD7", highlightthickness=1, padx=14, pady=10); besok_f.pack(fill="x", padx=5, pady=(0,12))
        L(besok_f, "▣  JADWAL BESOK", 9, True, "#28736B", "white").pack(anchor="w", pady=(0,6))
        self.label_jadwal_besok = L(besok_f, "Tidak ada kuliah besok.", 9, fg="#365B50", bg="#E8F0E9", anchor="w", justify="left", padx=10, pady=8); self.label_jadwal_besok.pack(fill="x")
        panel = F(content, "white", highlightbackground="#DADFD7", highlightthickness=1); panel.pack(fill="both", expand=True, padx=5)
        toolbar = F(panel, "#28736B"); toolbar.pack(fill="x")
        L(toolbar, "▦  DAFTAR JADWAL KULIAH", 11, True, "white", "#28736B").pack(side="left", padx=14, pady=10)
        B(toolbar, "✎ Edit Jadwal", self.buka_popup_jadwal, bg="#D6EBDD", fg="#365B50").pack(side="right", padx=10, pady=5)
        L(panel, "Pilih jadwal yang ingin diubah, kemudian klik tombol Edit Jadwal.", 8, fg="#84918A", bg="white").pack(anchor="w", padx=12, pady=(8,4))
        tf = F(panel, "white"); tf.pack(fill="both", expand=True, padx=12, pady=(0,5))
        self.tabel_jadwal = ttk.Treeview(tf, columns=("matkul","sks","semester","dosen","ruangan","hari","waktu"), show="headings", height=10, style="Schedule.Treeview")
        for k, h, w, a in [("matkul","Mata Kuliah",220,"w"),("sks","SKS",50,"center"),("semester","Semester",90,"center"),("dosen","Nama Dosen",150,"center"),("ruangan","Ruangan",100,"center"),("hari","Hari",85,"center"),("waktu","Jam Kuliah",120,"center")]:
            self.tabel_jadwal.heading(k, text=h); self.tabel_jadwal.column(k, width=w, anchor=a)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tabel_jadwal.yview)
        self.tabel_jadwal.configure(yscrollcommand=sb.set); self.tabel_jadwal.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        self.tabel_jadwal.bind("<<TreeviewSelect>>", self.pilih_jadwal); self.tabel_jadwal.bind("<Double-1>", lambda e: self.buka_popup_jadwal())
        self.label_pesan_jadwal = L(panel, "", 9, True, "#28736B", "white"); self.label_pesan_jadwal.pack(anchor="w", padx=14, pady=(0,8))
    def tampilkan_jadwal(self):
        for i in self.tabel_jadwal.get_children(): self.tabel_jadwal.delete(i)
        con = db(); rows = con.execute("SELECT id_jadwal, mata_kuliah, sks, ruangan, hari, jam_mulai, jam_selesai, dosen FROM jadwal_kuliah WHERE username=?", (self.username,)).fetchall(); con.close()
        rows.sort(key=lambda r: (HARI.index(r[4]) if r[4] in HARI else 99, r[5] or "")); hari_ini = HARI[datetime.now().weekday()]
        self.tabel_jadwal.tag_configure("hari_ini", background="#BFDBFE", foreground="#1E293B", font=("Segoe UI", 9, "bold"))
        for id_j, course, sks, room, day, start, end, dosen in rows:
            tag = "hari_ini" if day == hari_ini else "matkul_" + course.replace(" ", "_")
            if tag != "hari_ini": self.tabel_jadwal.tag_configure(tag, background=WARNA_MATKUL.get(course, "white"), foreground="#1E293B")
            self.tabel_jadwal.insert("", "end", iid=id_j, values=(course, sks, "Semester 1", dosen or "-", room, day, f"{start} - {end}"), tags=(tag,))
        fmt = lambda r: f"{r[1]} ({r[5]}-{r[6]}, {r[3]})"
        self.label_hari_ini.config(text="\n".join(map(fmt, [r for r in rows if r[4]==hari_ini])) or "Tidak ada kuliah hari ini.")
        besok = HARI[(datetime.now().weekday()+1)%7]
        self.label_jadwal_besok.config(text="\n".join(map(fmt, [r for r in rows if r[4]==besok])) or "Tidak ada kuliah besok.")
        self.perbarui_dashboard()
    def perbarui_jam(self):
        now = datetime.now(); self.label_jam.config(text=now.strftime("%H:%M:%S")); self.label_tanggal.config(text=now.strftime("%A, %d-%m-%Y")); self.after_jam = self.after(1000, self.perbarui_jam)
    def hentikan_timer(self, event):
        if event.widget is self and self.after_jam:
            try: self.after_cancel(self.after_jam)
            except tk.TclError: pass
            self.after_jam = None
    def pilih_jadwal(self, event=None):
        sel = self.tabel_jadwal.selection()
        if not sel: return
        self.jadwal_terpilih_id = sel[0]; self.label_pesan_jadwal.config(text=f"Jadwal terpilih: {self.tabel_jadwal.item(sel[0], 'values')[0]}", fg="#28736B")
    def buka_popup_jadwal(self):
        sel = self.tabel_jadwal.selection()
        if not sel: messagebox.showinfo("Info", "Pilih jadwal yang ingin diedit terlebih dahulu.", parent=self); return
        if self.popup_jadwal and self.popup_jadwal.winfo_exists(): self.popup_jadwal.lift(); self.popup_jadwal.focus_force(); return
        self.jadwal_terpilih_id = sel[0]; v = self.tabel_jadwal.item(self.jadwal_terpilih_id, "values")
        course, dosen, room, day = v[0], ("" if v[3]=="-" else v[3]), v[4], v[5]; start, end = [p.strip() for p in v[6].split("-")]
        pop = tk.Toplevel(self); self.popup_jadwal = pop; pop.title("Edit Jadwal Kuliah"); pop.configure(bg="white"); pop.resizable(False, False); pop.transient(self.winfo_toplevel()); pop.grab_set(); pop.geometry("360x440")
        tk.Label(pop, text=f"Edit Jadwal — {course}", bg="#28736B", fg="white", font=("Segoe UI", 12, "bold"), padx=16, pady=12, wraplength=330).pack(fill="x")
        form = F(pop, "white", padx=20, pady=12); form.pack(fill="both", expand=True)
        def add_field(label, val="", readonly=False, is_combo=False):
            L(form, label, 9, True, bg="white").pack(anchor="w", pady=(5,2))
            w = ttk.Combobox(form, values=HARI, state="readonly") if is_combo else ttk.Entry(form); w.pack(fill="x")
            w.configure(state="normal"); w.insert(0, val)
            if readonly or is_combo: w.configure(state="readonly")
            return w
        add_field("Semester", "Semester 1", readonly=True); self.edit_dosen = add_field("Nama Dosen", dosen); self.edit_ruangan = add_field("Ruangan", room); self.edit_hari = add_field("Hari", day, is_combo=True)
        tr = F(form, "white"); tr.pack(fill="x", pady=(5,0))
        for lbl, val, attr, pad in [("Jam Mulai", start, "edit_mulai", (0,5)), ("Jam Selesai", end, "edit_selesai", (5,0))]:
            fr = F(tr, "white"); fr.pack(side="left", fill="x", expand=True, padx=pad); L(fr, lbl, 9, True, bg="white").pack(anchor="w")
            e = ttk.Entry(fr); e.pack(fill="x", pady=(2,0)); e.insert(0, val); setattr(self, attr, e)
        B(form, "Simpan Perubahan", self.simpan_perubahan_jadwal, bg="#28736B").pack(fill="x", pady=(14,0), ipady=9)
    def simpan_perubahan_jadwal(self):
        dosen, room, day, start, end = self.edit_dosen.get().strip(), self.edit_ruangan.get().strip(), self.edit_hari.get().strip(), self.edit_mulai.get().strip(), self.edit_selesai.get().strip()
        if not all((dosen, room, day, start, end)): messagebox.showwarning("Peringatan", "Semua kolom harus diisi.", parent=self.popup_jadwal); return
        try:
            if datetime.strptime(end, "%H:%M") <= datetime.strptime(start, "%H:%M"): raise ValueError
        except ValueError: messagebox.showwarning("Waktu Tidak Valid", "Gunakan format HH:MM dan jam selesai > jam mulai.", parent=self.popup_jadwal); return
        con = db()
        try: con.execute("UPDATE jadwal_kuliah SET dosen=?, ruangan=?, hari=?, jam_mulai=?, jam_selesai=? WHERE id_jadwal=? AND username=?", (dosen, room, day, start, end, self.jadwal_terpilih_id, self.username)); con.commit()
        except sqlite3.Error as e: con.rollback(); messagebox.showerror("Database Error", f"Gagal menyimpan jadwal:\n{e}", parent=self.popup_jadwal); return
        finally: con.close()
        self.popup_jadwal.destroy(); self.popup_jadwal = None; self.tampilkan_jadwal(); self.label_pesan_jadwal.config(text="Perubahan jadwal berhasil disimpan!", fg="#15803D")

    def buat_tampilan_absensi(self):
        p = self.absensi_content; p.grid_columnconfigure(0, weight=1)
        header = F(p, C["bg"]); header.grid(row=0, column=0, sticky="ew", padx=14, pady=(12,12)); header.grid_columnconfigure(0, weight=1)
        L(header, "Absensi Perkuliahan", 19, True).grid(row=0, column=0, sticky="w"); L(header, "Catat kehadiran dan pantau persentase kehadiranmu!", 9, fg=C["muted"]).grid(row=1, column=0, sticky="w")
        ov = F(p, C["bg"]); ov.grid(row=1, column=0, sticky="ew", padx=14, pady=(0,10)); ov.grid_columnconfigure((0,1), weight=1, uniform="overview")
        pc = self.card(ov); pc.grid(row=0, column=0, sticky="nsew", padx=(0,5))
        self.ring = tk.Canvas(pc, width=100, height=100, bg="white", highlightthickness=0); self.ring.pack(side="left", padx=(6,12))
        pt = F(pc, "white"); pt.pack(side="left", fill="both", expand=True)
        L(pt, "Persentase Kehadiran", 10, True, bg="white").pack(anchor="w", pady=(14,3)); self.percent_label = L(pt, "0%", 16, True, bg="white"); self.percent_label.pack(anchor="w"); L(pt, "Semester Ini", 8, fg=C["muted"], bg="white").pack(anchor="w")
        cc = self.card(ov); cc.grid(row=0, column=1, sticky="nsew", padx=(5,0)); cc.grid_columnconfigure(1, weight=1); self.status_count_labels = {}
        for r, name in enumerate(STATUS_PRESENSI):
            color, _ = STATUS_PRESENSI[name]; L(cc, "●", 10, True, color, "white").grid(row=r, column=0, sticky="w", padx=(5,8), pady=3); L(cc, name, 9, bg="white").grid(row=r, column=1, sticky="w", pady=3)
            v = L(cc, "0", 9, True, bg="white"); v.grid(row=r, column=2, sticky="e", padx=8, pady=3); self.status_count_labels[name] = v
        cols = F(p, C["bg"]); cols.grid(row=2, column=0, sticky="ew", padx=14); cols.grid_columnconfigure((0,1), weight=1, uniform="columns")
        self.buat_form_absensi(cols); self.buat_riwayat_absensi(cols)
        course_card = self.card(p); course_card.grid(row=3, column=0, sticky="ew", padx=14, pady=(10,12)); course_card.grid_columnconfigure(0, weight=1)
        L(course_card, "▥  Rekap Kehadiran per Mata Kuliah", 10, True, bg="white").grid(row=0, column=0, sticky="w", pady=(0,8))
        self.course_rows = F(course_card, "white"); self.course_rows.grid(row=1, column=0, sticky="ew"); self.course_rows.grid_columnconfigure(1, weight=1)
    def buat_form_absensi(self, parent):
        card = self.card(parent); card.grid(row=0, column=0, sticky="nsew", padx=(0,5)); card.grid_columnconfigure(0, weight=1)
        L(card, "▣  Catat Absensi", 10, True, bg="white").grid(row=0, column=0, sticky="w", pady=(0,9)); L(card, "Mata Kuliah", 8, True, bg="white").grid(row=1, column=0, sticky="w")
        self.course_choice = ttk.Combobox(card, values=list(dict.fromkeys(i[1] for i in JADWAL_AWAL)), state="readonly", font=("Segoe UI", 8)); self.course_choice.grid(row=2, column=0, sticky="ew", pady=(3,8)); self.course_choice.current(0)
        L(card, "Tanggal (YYYY-MM-DD)", 8, True, bg="white").grid(row=3, column=0, sticky="w")
        self.date_entry = ttk.Entry(card, font=("Segoe UI", 8)); self.date_entry.grid(row=4, column=0, sticky="ew", pady=(3,8)); self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        L(card, "Status", 8, True, bg="white").grid(row=5, column=0, sticky="w"); sf = F(card, "white"); sf.grid(row=6, column=0, sticky="ew", pady=(4,8)); self.status_buttons = {}
        for name, (color, tint) in STATUS_PRESENSI.items():
            b = tk.Button(sf, text=f"● {name}", command=lambda s=name: self.pilih_status(s), font=("Segoe UI", 8, "bold"), fg=color, bg=tint, relief="flat", padx=6, pady=5, cursor="hand2"); b.pack(side="left", expand=True, fill="x", padx=2); self.status_buttons[name] = b
        self.pilih_status("Hadir")
        B(card, "▣  Simpan Absensi", self.simpan_absensi, bg="#315da8").grid(row=7, column=0, sticky="ew", ipady=8)
        self.form_message = L(card, "", 8, fg=C["green"], bg="white"); self.form_message.grid(row=8, column=0, sticky="w", pady=(5,0))
    def buat_riwayat_absensi(self, parent):
        card = self.card(parent); card.grid(row=0, column=1, sticky="nsew", padx=(5,0)); card.grid_columnconfigure(0, weight=1); card.grid_rowconfigure(1, weight=1)
        h = F(card, "white"); h.grid(row=0, column=0, sticky="ew", pady=(0,7)); h.grid_columnconfigure(0, weight=1)
        L(h, "▣  Riwayat Absensi", 10, True, bg="white").grid(row=0, column=0, sticky="w"); B(h, "Lihat Semua →", self.toggle_history, bg="white", fg=C["blue"], s=8).grid(row=0, column=1, sticky="e")
        tf = F(card, "white"); tf.grid(row=1, column=0, sticky="nsew"); tf.grid_columnconfigure(0, weight=1); tf.grid_rowconfigure(0, weight=1)
        self.history_table = ttk.Treeview(tf, columns=("tanggal","matkul","status"), show="headings", height=5)
        for k, t, w, a in [("tanggal","Tanggal",90,"w"),("matkul","Mata Kuliah",160,"w"),("status","Status",65,"center")]: self.history_table.heading(k, text=t); self.history_table.column(k, width=w, anchor=a)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.history_table.yview); self.history_table.configure(yscrollcommand=sb.set); self.history_table.grid(row=0, column=0, sticky="nsew"); sb.grid(row=0, column=1, sticky="ns")
        for name, (color, tint) in STATUS_PRESENSI.items(): self.history_table.tag_configure(name, background=tint, foreground=color)
    def pilih_status(self, status):
        self.status.set(status)
        for name, btn in self.status_buttons.items():
            _, tint = STATUS_PRESENSI[name]; sel = name == status; btn.configure(relief="sunken" if sel else "flat", bd=1 if sel else 0, bg=tint if sel else "#f8fafc")
    def simpan_absensi(self):
        course, tanggal, status = self.course_choice.get().strip(), self.date_entry.get().strip(), self.status.get()
        if not course: messagebox.showwarning("Peringatan", "Pilih mata kuliah terlebih dahulu.", parent=self.winfo_toplevel()); return
        try: datetime.strptime(tanggal, "%Y-%m-%d")
        except ValueError: messagebox.showwarning("Format Tanggal", "Masukkan tanggal dengan format YYYY-MM-DD.", parent=self.winfo_toplevel()); return
        con = db()
        try: con.execute("INSERT INTO presensi (username, mata_kuliah, tanggal, status) VALUES (?,?,?,?) ON CONFLICT(username, mata_kuliah, tanggal) DO UPDATE SET status=excluded.status", (self.username, course, tanggal, status)); con.commit()
        except sqlite3.Error as e: con.rollback(); messagebox.showerror("Database Error", f"Absensi gagal disimpan:\n{e}", parent=self.winfo_toplevel()); return
        finally: con.close()
        self.form_message.config(text=f"Absensi {course} berhasil disimpan."); self.perbarui_data(); self.perbarui_dashboard()
    def toggle_history(self):
        self.show_all_history = not self.show_all_history; self.history_table.configure(height=10 if self.show_all_history else 5); self.perbarui_data()
    def perbarui_data(self):
        con = db(); counts = {r[0]: r[1] for r in con.execute("SELECT status, COUNT(*) FROM presensi WHERE username=? GROUP BY status", (self.username,))}
        total, hadir = sum(counts.values()), counts.get("Hadir", 0); persen = round(hadir/total*100) if total else 0
        for s, lbl in self.status_count_labels.items(): lbl.config(text=str(counts.get(s, 0)))
        self.percent_label.config(text=f"{persen}%"); self.draw_attendance_ring(persen)
        for i in self.history_table.get_children(): self.history_table.delete(i)
        hist = con.execute(f"SELECT tanggal, mata_kuliah, status FROM presensi WHERE username=? ORDER BY tanggal DESC, id DESC {'LIMIT 5' if not self.show_all_history else ''}", (self.username,)).fetchall()
        for t, c, s in hist: self.history_table.insert("", "end", values=(t, c, s), tags=(s,))
        totals = {r[0]: (r[1], r[2]) for r in con.execute("SELECT mata_kuliah, COUNT(*), SUM(CASE WHEN status='Hadir' THEN 1 ELSE 0 END) FROM presensi WHERE username=? GROUP BY mata_kuliah", (self.username,))}; con.close()
        for w in self.course_rows.winfo_children(): w.destroy()
        for idx, course in enumerate(list(dict.fromkeys(i[1] for i in JADWAL_AWAL))):
            tot, hd = totals.get(course, (0, 0)); val = round(hd/tot*100) if tot else 0
            L(self.course_rows, course, 8, bg="white", anchor="w").grid(row=idx, column=0, sticky="w", padx=(0,10), pady=4)
            ttk.Progressbar(self.course_rows, maximum=100, value=val).grid(row=idx, column=1, sticky="ew", pady=4)
            L(self.course_rows, f"{val}%", 8, True, C["muted"], "white").grid(row=idx, column=2, sticky="e", padx=(8,0), pady=4)
    def draw_attendance_ring(self, value):
        self.ring.delete("all"); self.ring.create_oval(8, 8, 92, 92, outline="#e5ebf5", width=9)
        self.ring.create_arc(8, 8, 92, 92, start=90, extent=-3.6*value, style=tk.ARC, outline=C["green"], width=9)
        self.ring.create_text(50, 50, text=f"{value}%", fill=C["text"], font=("Segoe UI", 13, "bold"))
    def tutup(self):
        if self.after_jam:
            try: self.after_cancel(self.after_jam)
            except tk.TclError: pass
            self.after_jam = None
        if self.popup_jadwal and self.popup_jadwal.winfo_exists(): self.popup_jadwal.destroy()
        self.destroy()