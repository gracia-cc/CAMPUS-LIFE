import os, random, sqlite3, tkinter as tk
from tkinter import messagebox, ttk
from datetime import date, timedelta

MOOD = {"Sangat senang":"😄","Senang":"🙂","Biasa saja":"😐","Sedih":"🙁","Lelah":"😴"}
MOOD_PESAN = {"Sangat senang":"Semangatmu hari ini luar biasa!","Senang":"Pertahankan suasana baikmu hari ini.","Biasa saja":"Hari yang biasa tetap berharga.","Sedih":"Tidak apa-apa, ambil waktu untuk dirimu.","Lelah":"Istirahat sebentar, tubuhmu juga berhak dipulihkan."}
HABITS = ["Sarapan sebelum memulai aktivitas","Mengerjakan tugas kampus","Olahraga ringan","Mengistirahatkan mata dari layar","Minum air putih minimal 8 gelas","Tidur sebelum jam 23:00"]
TIPS = ["💧 Minum air putih minimal 8 gelas setiap hari.","👀 Istirahatkan mata 20 detik setiap 20 menit menggunakan layar.","🚶 Jalan kaki 10 menit setelah makan siang.","😴 Tidur sebelum jam 23:00 agar tubuh lebih segar.","🍌 Sarapan pisang dan susu untuk energi pagi.","🧘 Tarik napas 4 detik, tahan 7 detik, buang 8 detik.","📵 Jangan menggunakan HP 30 menit sebelum tidur."]
HARI = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
BULAN = ["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]

def db():
    return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db"))

def buat_tabel_kesehatan():
    c = db(); cur = c.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS health_daily(username TEXT NOT NULL,tanggal TEXT NOT NULL,jam_tidur REAL DEFAULT 0,aktivitas_menit INTEGER DEFAULT 0,study_hours REAL DEFAULT 0,water_glasses INTEGER DEFAULT 0,mood TEXT,PRIMARY KEY(username,tanggal))""")
    cur.execute("PRAGMA table_info(health_daily)")
    cols = [x[1] for x in cur.fetchall()]
    for col, typ in [("study_hours","REAL"),("water_glasses","INTEGER")]:
        if col not in cols: cur.execute(f"ALTER TABLE health_daily ADD COLUMN {col} {typ} DEFAULT 0")
    cur.execute("""CREATE TABLE IF NOT EXISTS health_habits(username TEXT NOT NULL,tanggal TEXT NOT NULL,kebiasaan TEXT NOT NULL,selesai INTEGER DEFAULT 0,PRIMARY KEY(username,tanggal,kebiasaan))""")
    cur.execute("""CREATE TABLE IF NOT EXISTS health_reminder_state(username TEXT PRIMARY KEY,last_tip TEXT NOT NULL)""")
    c.commit(); c.close()

class HealthyPage(tk.Frame):
    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg="#F4F7FF"); buat_tabel_kesehatan()
        self.username, self.on_back = username, on_back
        self.mode_grafik = "tidur"; self.napas_aktif=False; self.napas_after_id=None; self.siklus_napas=0; self.total_siklus_napas=3; self.fase_napas=[]
        self.health_reminder = self.pilih_health_reminder()
        self.pack(fill="both", expand=True); self.buat_tampilan(); self.muat_data_hari_ini(); self.gambar_grafik()

    def L(self, p, text="", **kw): w=tk.Label(p, text=text, **kw); return w
    def B(self, p, text="", cmd=None, **kw): return tk.Button(p, text=text, command=cmd, relief="flat", cursor="hand2", **kw)
    def F(self, p, **kw): return tk.Frame(p, **kw)

    def pilih_health_reminder(self):
        c=db(); cur=c.cursor(); cur.execute("SELECT last_tip FROM health_reminder_state WHERE username=?", (self.username,)); h=cur.fetchone()
        tip=random.choice([t for t in TIPS if t!=(h[0] if h else None)])
        cur.execute("INSERT INTO health_reminder_state VALUES(?,?) ON CONFLICT(username) DO UPDATE SET last_tip=excluded.last_tip", (self.username, tip)); c.commit(); c.close(); return tip
    def ambil_data(self, tgl):
        c=db(); cur=c.cursor(); cur.execute("SELECT jam_tidur,water_glasses,mood FROM health_daily WHERE username=? AND tanggal=?", (self.username, tgl)); d=cur.fetchone(); c.close(); return d
    def simpan_data(self, jam_tidur=None, water_glasses=None, mood=None):
        t=date.today().isoformat(); lama=self.ambil_data(t) or (0,0,None)
        jam_tidur = lama[0] if jam_tidur is None else jam_tidur; water_glasses = lama[1] if water_glasses is None else water_glasses; mood = lama[2] if mood is None else mood
        c=db(); cur=c.cursor(); cur.execute("INSERT INTO health_daily(username,tanggal,jam_tidur,water_glasses,mood) VALUES(?,?,?,?,?) ON CONFLICT(username,tanggal) DO UPDATE SET jam_tidur=excluded.jam_tidur,water_glasses=excluded.water_glasses,mood=excluded.mood", (self.username,t,jam_tidur,water_glasses,mood)); c.commit(); c.close()
        self.muat_data_hari_ini(); self.gambar_grafik()
    def status_tidur(self, j):
        return ("Belum dicatat","#64748B") if j<=0 else ("Kurang — coba istirahat","#DC2626") if j<7 else ("Cukup — pertahankan","#16A34A") if j<=9 else ("Lebih lama dari biasanya","#F59E0B")
    def kembali(self):
        if self.napas_after_id: self.after_cancel(self.napas_after_id); self.napas_after_id=None
        self.destroy()
        if self.on_back: self.on_back()

    def buat_tampilan(self):
        h=self.F(self, bg="#203B70", height=52); h.pack(fill="x"); h.pack_propagate(False)
        self.L(h, "◆  CampusLife | Health", bg="#203B70", fg="white", font=("Arial",15,"bold")).pack(side="left", padx=24)
        self.B(h, "← Kembali", self.kembali, bg="#203B70", fg="white", font=("Arial",10,"bold"), padx=14, pady=6).pack(side="right", padx=22)
        w=self.F(self, bg="#F4F7FF"); w.pack(fill="both", expand=True, padx=28, pady=10)
        self.canvas_scroll=tk.Canvas(w, bg="#F4F7FF", highlightthickness=0); sc=tk.Scrollbar(w, orient="vertical", command=self.canvas_scroll.yview); self.canvas_scroll.configure(yscrollcommand=sc.set)
        sc.pack(side="right", fill="y"); self.canvas_scroll.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y"); self.canvas_scroll.pack(side="left", fill="both", expand=True)
        def _scroll(e): self.canvas_scroll.yview_scroll(int(-1*(e.delta/120)), "units")
        self.canvas_scroll.bind_all("<MouseWheel>", _scroll)
        self.area=self.F(self.canvas_scroll, bg="#F4F7FF"); win=self.canvas_scroll.create_window((0,0), window=self.area, anchor="nw")
        self.area.bind("<Configure>", lambda e: self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all")))
        self.canvas_scroll.bind("<Configure>", lambda e: self.canvas_scroll.itemconfigure(win, width=e.width))

        j=self.F(self.area, bg="#F4F7FF"); j.pack(fill="x", pady=(0,10))
        self.L(j, "♥", bg="#E5EEFF", fg="#4382F4", font=("Arial",35,"bold"), width=3).pack(side="left", padx=(0,20))
        tj=self.F(j, bg="#F4F7FF"); tj.pack(side="left", anchor="w")
        self.L(tj, "Health Dashboard", bg="#F4F7FF", fg="#172554", font=("Arial",27,"bold")).pack(anchor="w")
        self.L(tj, "Jaga kesehatanmu, kamu sudah melakukan yang terbaik! ✨", bg="#F4F7FF", fg="#172554", font=("Arial",12)).pack(anchor="w", pady=(3,0))
        s=date.today(); self.L(j, f"▣  {HARI[s.weekday()]}, {s.day} {BULAN[s.month-1]} {s.year}", bg="white", fg="#172554", font=("Arial",11), padx=18, pady=12).pack(side="right", padx=5)

        kartu=self.F(self.area, bg="#F4F7FF"); kartu.pack(fill="x", pady=(0,10))
        self.nilai_tidur=tk.StringVar(value="Belum dicatat"); self.nilai_air=tk.StringVar(value="Belum dicatat"); self.nilai_mood=tk.StringVar(value="Belum dicatat"); self.status_tidur_var=tk.StringVar()
        self.buat_kartu(kartu,"☾","Tidur",self.nilai_tidur,"Catat durasi tidur","#E9E9FF",self.dialog_catatwaktutidur , self.status_tidur_var)
        self.buat_kartu(kartu,"💧","Air Hari Ini",self.nilai_air,"Catat jumlah gelas","#E1F4FF",self.dialog_catatjumlahgelas)
        self.buat_kartu(kartu,"☺","Mood",self.nilai_mood,"Pilih mood di bawah","#FFF4DC",None)

        bawah=self.F(self.area, bg="#F4F7FF"); bawah.pack(fill="both", expand=True)
        pg=self.F(bawah, bg="white", highlightbackground="#DCE5F5", highlightthickness=1); pg.pack(side="left", fill="both", expand=True, padx=(0,8))
        bg=self.F(pg, bg="white"); bg.pack(fill="x", padx=18, pady=(14,2))
        self.L(bg, "▮  Aktivitas Mingguan", bg="white", fg="#172554", font=("Arial",15,"bold")).pack(side="left")
        self.tombol={m: self.B(bg, t, lambda m=m: self.ubah_mode_grafik(m), padx=12) for m,t in [("tidur","Tidur"),("air","Air"),("mood","Mood")]}
        for b in self.tombol.values(): b.pack(side="right", padx=3)
        self.tombol_tidur, self.tombol_air, self.tombol_mood = self.tombol["tidur"], self.tombol["air"], self.tombol["mood"]
        self.canvas_grafik=tk.Canvas(pg, bg="white", height=180, highlightthickness=0); self.canvas_grafik.pack(fill="both", expand=True, padx=12, pady=8); self.canvas_grafik.bind("<Configure>", lambda e: self.gambar_grafik())

        pm=self.F(bawah, bg="white", width=390, highlightbackground="#DCE5F5", highlightthickness=1); pm.pack(side="right", fill="both", padx=(8,0)); pm.pack_propagate(False)
        self.L(pm, "☺  Mood Hari Ini", bg="white", fg="#172554", font=("Arial",15,"bold")).pack(anchor="w", padx=18, pady=(16,5))
        self.L(pm, "Bagaimana perasaanmu hari ini?", bg="white", fg="#64748B", font=("Arial",10)).pack(anchor="w", padx=18)
        pf=self.F(pm, bg="white"); pf.pack(fill="x", padx=12, pady=18)
        for nama, emoji in MOOD.items(): self.B(pf, emoji, lambda m=nama: self.pilih_mood(m), font=("Segoe UI Emoji",20), bg="#F0F3FA", activebackground="#FFE69A").pack(side="left", fill="both", expand=True, padx=3, ipady=8)
        self.teks_mood=tk.StringVar(value="Pilih mood yang paling sesuai.")
        self.L(pm, textvariable=self.teks_mood, bg="#E5EEFF", fg="#172554", font=("Arial",10), padx=12, pady=12, wraplength=330).pack(fill="x", padx=15, side="bottom", pady=15)

        self.buat_panel_kebiasaan(); self.buat_panel_latihan_napas(); self.buat_panel_health_reminder(); self.ubah_mode_grafik("tidur")

    def buat_kartu(self, parent, ikon, judul, var, ket, warna, cmd, status=None):
        card=self.F(parent, bg=warna, highlightbackground="#DCE5F5", highlightthickness=1); card.pack(side="left", fill="both", expand=True, padx=6)
        self.L(card, ikon, bg=warna, fg="#203B70", font=("Arial",25,"bold")).pack(anchor="w", padx=18, pady=(12,0))
        self.L(card, judul, bg=warna, fg="#172554", font=("Arial",13,"bold")).pack(anchor="w", padx=18)
        self.L(card, textvariable=var, bg=warna, fg="#172554", font=("Arial",18,"bold"), wraplength=320, justify="left").pack(anchor="w", padx=18, pady=(5,0))
        if status is not None:
            self.label_status_tidur=self.L(card, textvariable=status, bg=warna, fg="#64748B", font=("Arial",10,"bold"), wraplength=320, justify="left"); self.label_status_tidur.pack(anchor="w", padx=18, pady=(3,0))
        if cmd: self.B(card, ket, cmd, bg=warna, fg="#4382F4", activebackground=warna, font=("Arial",9,"underline")).pack(anchor="w", padx=14, pady=(0,10))
        else: self.L(card, ket, bg=warna, fg="#64748B", font=("Arial",9)).pack(anchor="w", padx=18, pady=(0,10))

    def muat_data_hari_ini(self):
        d=self.ambil_data(date.today().isoformat())
        if not d:
            self.nilai_tidur.set("Belum dicatat"); self.nilai_air.set("Belum dicatat"); self.nilai_mood.set("Belum dicatat"); self.status_tidur_var.set(""); self.label_status_tidur.config(fg="#64748B"); self.teks_mood.set("Pilih mood yang paling sesuai."); return
        jam, air, mood = d
        if jam and jam>0: teks, warna=self.status_tidur(jam); self.nilai_tidur.set(f"{jam:g} jam"); self.status_tidur_var.set(teks); self.label_status_tidur.config(fg=warna)
        else: self.nilai_tidur.set("Belum dicatat"); self.status_tidur_var.set("")
        self.nilai_air.set(f"{air} gelas" if air and air>0 else "Belum dicatat"); self.nilai_mood.set(mood or "Belum dicatat")
        if mood: self.teks_mood.set(f"{MOOD.get(mood,'')}  {MOOD_PESAN.get(mood,'Jaga kesehatanmu hari ini.')}")

    def pilih_mood(self, mood): self.simpan_data(mood=mood); self.teks_mood.set(f"{MOOD[mood]}  {MOOD_PESAN[mood]}")

    def dialog_catatwaktutidur(self):
        f=tk.Toplevel(self); f.title("Catat Waktu Tidur"); f.geometry("360x340"); f.configure(bg="white"); f.resizable(False,False); f.transient(self.winfo_toplevel()); f.grab_set()
        self.L(f, "Catat Durasi Tidur", bg="white", fg="#172554", font=("Arial",16,"bold")).pack(pady=(20,15))
        lama=self.ambil_data(date.today().isoformat()) or (0,0,None)
        self.L(f, "Durasi tidur (jam), misalnya 7.5", bg="white", font=("Arial",10)).pack(anchor="w", padx=28)
        it=tk.Entry(f, font=("Arial",11)); it.pack(fill="x", padx=28, pady=(5,12)); it.insert(0, str(lama[0] or ""))
        def simpan():
            try:
                tidur=float(it.get().strip() or 0); 
                if not (0<=tidur<=24): raise ValueError
            except ValueError: messagebox.showerror("Input tidak valid","Tidur harus 0–24 jam.", parent=f); return
            self.simpan_data(jam_tidur=tidur); f.destroy()
        self.B(f, "Simpan", simpan, bg="#4382F4", fg="white", activebackground="#2F6DD4", activeforeground="white", font=("Arial",11,"bold"), pady=9).pack(fill="x", padx=28, pady=(0,18))

    def dialog_catatjumlahgelas(self):
        f=tk.Toplevel(self); f.title("Catat Jumlah Gelas"); f.geometry("360x340"); f.configure(bg="white"); f.resizable(False,False); f.transient(self.winfo_toplevel()); f.grab_set()
        self.L(f, "Catat Jumlah Gelas Air Hari ini", bg="white", fg="#172554", font=("Arial",16,"bold")).pack(pady=(20,15))
        lama=self.ambil_data(date.today().isoformat()) or (0,0,None)
        self.L(f, "Catat Jumlah Gelas Air Hari ini(gelas), misalnya 7", bg="white", font=("Arial",10)).pack(anchor="w", padx=28)
        ia=tk.Entry(f, font=("Arial",11)); ia.pack(fill="x", padx=28, pady=(5,12)); ia.insert(0, str(lama[0] or ""))
        def simpan():
            try:
                air=float(ia.get().strip() or 0); 
                if not (0<=air<=50): raise ValueError
            except ValueError: messagebox.showerror("Input tidak valid",".", parent=f); return
            self.simpan_data(water_glasses=air); f.destroy()
        self.B(f, "Simpan", simpan, bg="#4382F4", fg="white", activebackground="#2F6DD4", activeforeground="white", font=("Arial",11,"bold"), pady=9).pack(fill="x", padx=28, pady=(0,18))

    def buat_panel_kebiasaan(self):
        p=self.F(self.area, bg="white", highlightbackground="#DCE5F5", highlightthickness=1); p.pack(fill="x", pady=(10,0))
        self.L(p, "✓  Checklist Kebiasaan Hari Ini", bg="white", fg="#172554", font=("Arial",13,"bold")).pack(anchor="w", padx=16, pady=(8,4))
        self.check_kebiasaan={h: tk.BooleanVar() for h in HABITS}
        for h, v in self.check_kebiasaan.items(): tk.Checkbutton(p, text=h, variable=v, bg="white", fg="#172554", activebackground="white", font=("Arial",10)).pack(anchor="w", padx=16)
        b=self.F(p, bg="white"); b.pack(fill="x", padx=12, pady=(4,10))
        self.teks_streak=tk.StringVar(value="🔥 Streak: 0 hari"); self.L(b, textvariable=self.teks_streak, bg="white", fg="#172554", font=("Arial",10,"bold")).pack(side="left", padx=4)
        self.B(b, "Simpan checklist", self.simpan_kebiasaan, bg="#4382F4", fg="white").pack(side="right", padx=4)
        self.muat_kebiasaan_hari_ini(); self.perbarui_streak()
    def muat_kebiasaan_hari_ini(self):
        c=db(); cur=c.cursor(); cur.execute("SELECT kebiasaan FROM health_habits WHERE username=? AND tanggal=? AND selesai=1", (self.username, date.today().isoformat())); s={r[0] for r in cur.fetchall()}; c.close()
        for h,v in self.check_kebiasaan.items(): v.set(h in s)
    def simpan_kebiasaan(self):
        t=date.today().isoformat(); c=db(); cur=c.cursor(); cur.execute("DELETE FROM health_habits WHERE username=? AND tanggal=?", (self.username,t))
        cur.executemany("INSERT INTO health_habits VALUES(?,?,?,1)", [(self.username,t,h) for h,v in self.check_kebiasaan.items() if v.get()]); c.commit(); c.close(); self.perbarui_streak()
        messagebox.showinfo("Checklist tersimpan","Kebiasaan hari ini berhasil disimpan.", parent=self.winfo_toplevel())
    def perbarui_streak(self):
        c=db(); cur=c.cursor(); cur.execute("SELECT DISTINCT tanggal FROM health_habits WHERE username=? AND selesai=1", (self.username,)); s={date.fromisoformat(r[0]) for r in cur.fetchall()}; c.close()
        streak=0; hari=date.today()
        while hari in s: streak+=1; hari-=timedelta(days=1)
        self.teks_streak.set(f"🔥 Streak: {streak} hari")

    def buat_panel_latihan_napas(self):
        p=tk.LabelFrame(self.area, text="♧ Latihan napas", bg="white", fg="#087FA3", font=("Arial",11,"bold"), padx=14, pady=10); p.pack(fill="x", pady=(14,0))
        k=self.F(p, bg="white"); k.pack(anchor="center", pady=(4,8))
        self.L(k, "Mode:", bg="white", fg="#172554", font=("Arial",9,"bold")).pack(side="left", padx=(0,6))
        self.mode_napas=tk.StringVar(value="4-7-8 Santai"); ttk.Combobox(k, textvariable=self.mode_napas, values=("4-7-8 Santai","Box breathing"), state="readonly", width=18).pack(side="left", padx=(0,14))
        self.L(k, "Siklus:", bg="white", fg="#172554", font=("Arial",9,"bold")).pack(side="left", padx=(0,6))
        self.jumlah_siklus=tk.Spinbox(k, from_=1, to=10, width=4, justify="center"); self.jumlah_siklus.delete(0,"end"); self.jumlah_siklus.insert(0,"3"); self.jumlah_siklus.pack(side="left")
        a=self.F(p, bg="white", height=285); a.pack(fill="x"); a.pack_propagate(False)
        self.canvas_napas=tk.Canvas(a, width=150, height=125, bg="white", highlightthickness=0); self.canvas_napas.pack(pady=(4,0)); self.gambar_bola_napas(0.7)
        self.teks_fase_napas=tk.StringVar(value="Siap? Klik Mulai untuk memulai."); self.L(a, textvariable=self.teks_fase_napas, bg="white", fg="#087FA3", font=("Arial",11,"bold")).pack(pady=(2,0))
        self.teks_hitung_napas=tk.StringVar(); self.L(a, textvariable=self.teks_hitung_napas, bg="white", fg="#087FA3", font=("Arial",20,"bold")).pack()
        self.teks_siklus_napas=tk.StringVar(value="Siklus 0 / 3"); self.L(a, textvariable=self.teks_siklus_napas, bg="white", fg="#64748B", font=("Arial",9)).pack(pady=(2,8))
        t=self.F(a, bg="white"); t.pack()
        self.tombol_mulai_napas=self.B(t, "▶  Mulai", self.mulai_latihan_napas, bg="#06B6D4", fg="white", activebackground="#0891B2", activeforeground="white", font=("Arial",10,"bold"), padx=18, pady=9); self.tombol_mulai_napas.pack(side="left", padx=4)
        self.tombol_stop_napas=self.B(t, "■  Berhenti", self.berhenti_latihan_napas, bg="#DC2626", fg="white", activebackground="#B91C1C", activeforeground="white", font=("Arial",10), padx=18, pady=9, state="disabled"); self.tombol_stop_napas.pack(side="left", padx=4)
    def gambar_bola_napas(self, skala):
        self.canvas_napas.delete("all"); r=40*skala
        self.canvas_napas.create_oval(75-r,62-r,75+r,62+r, fill="#06B6D4", outline=""); self.canvas_napas.create_text(75,62, text="☺", fill="#083344", font=("Arial",22))
    def mulai_latihan_napas(self):
        if self.napas_aktif: return
        self.fase_napas=[("Tarik napas",4),("Tahan",4),("Embuskan napas",4),("Tahan",4)] if self.mode_napas.get()=="Box breathing" else [("Tarik napas",4),("Tahan",7),("Embuskan napas",8)]
        try: self.total_siklus_napas=int(self.jumlah_siklus.get())
        except ValueError: self.total_siklus_napas=3
        self.napas_aktif=True; self.siklus_napas=0; self.tombol_mulai_napas.config(state="disabled"); self.tombol_stop_napas.config(state="normal"); self.perbarui_teks_siklus_napas(); self.jalankan_fase_napas(0)
    def jalankan_fase_napas(self, index, sisa=None):
        if not self.napas_aktif: return
        if index>=len(self.fase_napas):
            self.siklus_napas+=1; self.perbarui_teks_siklus_napas()
            if self.siklus_napas>=self.total_siklus_napas:
                self.napas_aktif=False; self.teks_fase_napas.set("Selesai. Bagus, kamu sudah meluangkan waktu."); self.teks_hitung_napas.set(""); self.gambar_bola_napas(0.7); self.tombol_mulai_napas.config(state="normal"); self.tombol_stop_napas.config(state="disabled"); self.napas_after_id=None; return
            index=0
        nama, durasi=self.fase_napas[index]; sisa=durasi if sisa is None else sisa
        self.teks_fase_napas.set(nama); self.teks_hitung_napas.set(str(sisa)); self.perbarui_teks_siklus_napas()
        skala=1-0.3*(sisa-1)/max(durasi-1,1) if nama=="Tarik napas" else 0.7+0.3*(sisa-1)/max(durasi-1,1) if nama=="Embuskan napas" else 1
        self.gambar_bola_napas(skala)
        self.napas_after_id=self.after(1000, lambda: self.jalankan_fase_napas(index, sisa-1) if sisa>1 else self.jalankan_fase_napas(index+1))
    def perbarui_teks_siklus_napas(self): self.teks_siklus_napas.set(f"Siklus {self.siklus_napas} / {self.total_siklus_napas}")
    def berhenti_latihan_napas(self):
        self.napas_aktif=False
        if self.napas_after_id: self.after_cancel(self.napas_after_id); self.napas_after_id=None
        self.teks_fase_napas.set("Latihan dihentikan."); self.teks_hitung_napas.set(""); self.gambar_bola_napas(0.7); self.tombol_mulai_napas.config(state="normal"); self.tombol_stop_napas.config(state="disabled")

    def buat_panel_health_reminder(self):
        p=self.F(self.area, bg="#E5EEFF", highlightbackground="#C8D8FF", highlightthickness=1, padx=18, pady=12); p.pack(fill="x", pady=(14,6))
        self.L(p, "♧  Health Reminder", bg="#E5EEFF", fg="#172554", font=("Arial",12,"bold")).pack(anchor="w")
        self.L(p, self.health_reminder, bg="#E5EEFF", fg="#172554", font=("Arial",10), wraplength=900, justify="left").pack(anchor="w", pady=(5,0))

    def ubah_mode_grafik(self, mode):
        self.mode_grafik=mode; aktif={"bg":"#4382F4","fg":"white","activebackground":"#4382F4","activeforeground":"white"}; biasa={"bg":"#EDF1F8","fg":"#172554","activebackground":"#DDE6F5","activeforeground":"#172554"}
        for m,b in self.tombol.items(): b.config(**(aktif if m==mode else biasa))
        self.gambar_grafik()
    def gambar_grafik(self):
        if not hasattr(self, "canvas_grafik"): return
        cv=self.canvas_grafik; cv.delete("all"); w,h=cv.winfo_width(), cv.winfo_height()
        if w<=10 or h<=10: return
        hari_ini=date.today(); awal=hari_ini-timedelta(days=6)
        c=db(); cur=c.cursor(); cur.execute("SELECT tanggal,jam_tidur,water_glasses,mood FROM health_daily WHERE username=? AND tanggal BETWEEN ? AND ?", (self.username, awal.isoformat(), hari_ini.isoformat())); hasil=cur.fetchall(); c.close()
        if self.mode_grafik=="mood": return self.gambar_grafik_mood(cv, hasil, w, h)
        data={t:(tidur or 0, air or 0) for t,tidur,air,_ in hasil}; nama=["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
        nilai=[]; 
        for i in range(7):
            t=awal+timedelta(days=i); tidur,air=data.get(t.isoformat(),(0,0)); nilai.append(tidur if self.mode_grafik=="tidur" else air)
        self.gambar_batang(cv, nilai, [nama[(awal+timedelta(days=i)).weekday()] for i in range(7)], w, h, "jam tidur" if self.mode_grafik=="tidur" else "gelas air", "#72A5FF")
    def gambar_batang(self, cv, nilai, labels, w, h, satuan, warna, warna_list=None):
        kiri, kanan, atas, bawah = 48, w-20, 28, h-35; hp=max(1,bawah-atas); maks=max(max(nilai, default=0),8) if not warna_list else max(max(nilai, default=1),1)
        for i in range(5):
            y=bawah-hp*i/4; cv.create_line(kiri,y,kanan,y, fill="#E5EAF3"); cv.create_text(kiri-7,y, text=f"{maks*i/4:g}", anchor="e", fill="#64748B", font=("Arial",8))
        jarak=(kanan-kiri)/len(nilai); lb=min(42,jarak*0.55)
        for i, angka in enumerate(nilai):
            x=kiri+jarak*(i+0.5); tb=(angka/maks)*hp; at=bawah-tb
            if angka>0:
                cv.create_rectangle(x-lb/2,at,x+lb/2,bawah, fill=(warna_list[i] if warna_list else warna), outline=""); cv.create_text(x,at-12, text=f"{angka:g}", fill="#172554", font=("Arial",9,"bold"))
            cv.create_text(x,bawah+17, text=labels[i], fill="#172554", font=("Arial",9 if not warna_list else 8), width=jarak-4 if warna_list else 0, justify="center")
        if not any(nilai): cv.create_text((kiri+kanan)/2,(atas+bawah)/2, text=f"Belum ada data {satuan}. Tekan Catat untuk menambahkan data." if not warna_list else "Belum ada data mood minggu ini.", fill="#64748B", font=("Arial",10))
    def gambar_grafik_mood(self, cv, hasil, w, h):
        jumlah={n:0 for n in MOOD}
        for *_, mood in hasil:
            if mood in jumlah: jumlah[mood]+=1
        warna={"Sangat senang":"#16A34A","Senang":"#65A30D","Biasa saja":"#F59E0B","Sedih":"#3B82F6","Lelah":"#8B5CF6"}
        self.gambar_batang(cv, [jumlah[n] for n in MOOD], [f"{MOOD[n]} {n}" for n in MOOD], w, h, "mood", None, [warna[n] for n in MOOD])