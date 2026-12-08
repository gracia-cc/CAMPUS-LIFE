import tkinter as tk, sqlite3, os, random
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

TIPS = [
    "💧 Minum air putih 8 gelas sehari bikin fokus naik 20%.",
    "👀 Tiap 20 menit liat layar, istirahatin mata 20 detik liat yang jauh.",
    "🚶 Jalan kaki 10 menit abis makan siang bikin ngantuk hilang.",
    "😴 Tidur sebelum jam 23:00 bikin bangun lebih seger.",
    "🍌 Sarapan pisang + susu itu udah cukup buat energi sampe siang.",
    "🧘 Tarik napas 4 detik, tahan 7 detik, buang 8 detik. Ulangi 3x kalo stres.",
    "📵 Jangan scroll HP 30 menit sebelum tidur, mata + otak jadi tenang.",
]
MOODS = [(1, "😭", "Sangat buruk", "#FEE2E2"), (2, "😕", "Kurang baik", "#FFEDD5"), (3, "😐", "Biasa saja", "#FEF3C7"), (4, "🙂", "Baik", "#DCFCE7"), (5, "🤩", "Sangat baik", "#BBF7D0")]
HABITS = ["Sarapan sebelum memulai aktivitas", "Mengerjakan tugas kampus", "Olahraga ringan, seperti jalan kaki atau peregangan", "Mengistirahatkan mata dari layar secara berkala", "Minum air putih minimal 8 gelas", "Tidur sebelum jam 23:00"]
WARNA_MOOD = {1: "#EF4444", 2: "#F97316", 3: "#EAB308", 4: "#22C55E", 5: "#16A34A"}

def koneksi():
    return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db"))

def siapkan_tabel():
    c = koneksi()
    c.execute("CREATE TABLE IF NOT EXISTS health_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, tanggal TEXT, jam_tidur TEXT, jam_minum TEXT, mood INTEGER, habits TEXT, air INTEGER DEFAULT 0, tidur_jam REAL DEFAULT 0, UNIQUE(username, tanggal))")
    cols = [r[1] for r in c.execute("PRAGMA table_info(health_logs)")]
    if "air" not in cols: c.execute("ALTER TABLE health_logs ADD COLUMN air INTEGER DEFAULT 0")
    if "tidur_jam" not in cols: c.execute("ALTER TABLE health_logs ADD COLUMN tidur_jam REAL DEFAULT 0")
    if "habits" not in cols: c.execute("ALTER TABLE health_logs ADD COLUMN habits TEXT")
    if "mood" not in cols: c.execute("ALTER TABLE health_logs ADD COLUMN mood INTEGER")
    c.commit(); c.close()

class HealthyPage(tk.Frame):
    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg="#F0FDF4")
        self.username, self.on_back = username, on_back
        self.mood_terpilih = tk.IntVar(value=0)
        self.habit_vars = [tk.BooleanVar() for _ in HABITS]
        self.air_hari_ini = tk.IntVar(value=0)
        self.napas_aktif, self.napas_step, self.napas_after = False, 0, None
        siapkan_tabel()
        self.buat_tampilan(); self.muat_hari_ini(); self.update_dashboard()

    def kembali(self):
        self.on_back() if self.on_back else self.destroy()

    def buat_tampilan(self):
        top = tk.Frame(self, bg="#15803D", height=64); top.pack(fill="x"); top.pack_propagate(False)
        tk.Button(top, text="← Kembali", command=self.kembali, bg="#14532D", fg="white", font=("Arial", 10, "bold"), relief="flat", padx=14, pady=6, cursor="hand2").pack(side="left", padx=(20, 12), pady=14)
        tk.Label(top, text="🌿  CampusLife | Kesehatan", font=("Arial", 16, "bold"), bg="#15803D", fg="white").pack(side="left")
        tk.Label(top, text=datetime.now().strftime("%d %B %Y"), font=("Arial", 10, "bold"), bg="#14532D", fg="white", padx=12, pady=6).pack(side="right", padx=20)
        wadah = tk.Frame(self, bg="#F0FDF4"); wadah.pack(fill="both", expand=True)
        cv = tk.Canvas(wadah, bg="#F0FDF4", highlightthickness=0); sb = ttk.Scrollbar(wadah, orient="vertical", command=cv.yview); cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); cv.pack(side="left", fill="both", expand=True)
        self.fr = tk.Frame(cv, bg="#F0FDF4"); w = cv.create_window((0, 0), window=self.fr, anchor="nw")
        self.fr.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.bind("<Configure>", lambda e: cv.itemconfigure(w, width=e.width))
        cv.bind("<Enter>", lambda e: cv.bind_all("<MouseWheel>", lambda ev: cv.yview_scroll(int(-1 * (ev.delta / 120)), "units")))
        cv.bind("<Leave>", lambda e: cv.unbind_all("<MouseWheel>"))
        tk.Label(self.fr, text="Catatan kesehatan harian", bg="#F0FDF4", fg="#14532D", font=("Arial", 20, "bold")).pack(anchor="w", padx=20, pady=(16, 2))
        tk.Label(self.fr, text="Hari ini, " + datetime.now().strftime("%d %B %Y") + " — luangkan waktu untuk dirimu. 💚", bg="#F0FDF4", fg="#64748B", font=("Arial", 11)).pack(anchor="w", padx=20, pady=(0, 12))
        tip_fr = tk.Frame(self.fr, bg="#FFFBEB", highlightbackground="#F59E0B", highlightthickness=1); tip_fr.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(tip_fr, text="💡  Tips Hari Ini:", bg="#FFFBEB", fg="#92400E", font=("Arial", 10, "bold")).pack(side="left", padx=14, pady=10)
        tk.Label(tip_fr, text=random.choice(TIPS), bg="#FFFBEB", fg="#78350F", font=("Arial", 10), wraplength=700, justify="left").pack(side="left", pady=10)
        cards = tk.Frame(self.fr, bg="#F0FDF4"); cards.pack(fill="x", padx=20, pady=(0, 12))
        self.card_labels = {}
        for i, (judul, bg, fg) in enumerate([("🔥 STREAK", "#FFF7ED", "#EA580C"), ("💧 AIR HARI INI", "#EFF6FF", "#1D4ED8"), ("😴 TIDUR", "#EEF2FF", "#4F46E5"), ("😊 MOOD", "#FEF2F2", "#DC2626")]):
            c = tk.Frame(cards, bg=bg, highlightbackground="#E2E8F0", highlightthickness=1); c.pack(side="left", fill="x", expand=True, padx=(0, 10) if i < 3 else (0, 0))
            tk.Label(c, text=judul, bg=bg, fg=fg, font=("Arial", 9, "bold")).pack(anchor="w", padx=14, pady=(12, 2))
            lbl = tk.Label(c, text="-", bg=bg, fg="#1E293B", font=("Arial", 20, "bold")); lbl.pack(anchor="w", padx=14, pady=(0, 12))
            self.card_labels[judul] = lbl
        box = tk.LabelFrame(self.fr, text="  Kebiasaan hari ini  ", bg="white", fg="#14532D", font=("Arial", 11, "bold"), padx=14, pady=12); box.pack(fill="x", padx=20, pady=(0, 12))
        atas = tk.Frame(box, bg="white"); atas.pack(fill="x")
        kiri = tk.Frame(atas, bg="white"); kiri.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(kiri, text="💧  Air Minum Hari Ini", bg="white", fg="#1D4ED8", font=("Arial", 10, "bold")).pack(anchor="w")
        self.label_air = tk.Label(kiri, text="0 / 8 gelas", bg="white", fg="#1E293B", font=("Arial", 16, "bold")); self.label_air.pack(anchor="w", pady=4)
        bar = tk.Frame(kiri, bg="#E2E8F0", height=10); bar.pack(fill="x", pady=4); bar.pack_propagate(False)
        self.bar_air = tk.Frame(bar, bg="#2563EB"); self.bar_air.place(relheight=1, relwidth=0)
        bf = tk.Frame(kiri, bg="white"); bf.pack(fill="x", pady=6)
        tk.Button(bf, text="+ 1 Gelas 💧", command=self.tambah_air, bg="#2563EB", fg="white", relief="flat", font=("Arial", 9, "bold"), padx=12, pady=6, cursor="hand2").pack(side="left")
        tk.Button(bf, text="− Kurangi", command=self.kurangi_air, bg="#F1F5F9", relief="flat", font=("Arial", 9), padx=10, pady=6, cursor="hand2").pack(side="left", padx=6)
        kanan = tk.Frame(atas, bg="white"); kanan.pack(side="left", fill="x", expand=True, padx=(10, 0))
        tk.Label(kanan, text="😴  Jam Tidur (HH:MM) & Durasi", bg="white", fg="#4F46E5", font=("Arial", 10, "bold")).pack(anchor="w")
        jf = tk.Frame(kanan, bg="white"); jf.pack(fill="x", pady=4)
        tk.Label(jf, text="Tidur jam:", bg="white", font=("Arial", 9)).pack(side="left")
        self.input_tidur = ttk.Entry(jf, width=10); self.input_tidur.pack(side="left", padx=6); self.input_tidur.insert(0, "23:00")
        tk.Label(jf, text="Bangun jam:", bg="white", font=("Arial", 9)).pack(side="left")
        self.input_bangun = ttk.Entry(jf, width=10); self.input_bangun.pack(side="left", padx=6); self.input_bangun.insert(0, "06:30")
        tk.Label(jf, text="Minum terakhir jam:", bg="white", font=("Arial", 9)).pack(side="left")
        self.input_minum = ttk.Entry(jf, width=10); self.input_minum.pack(side="left", padx=6); self.input_minum.insert(0, "20:00")
        self.label_durasi = tk.Label(kanan, text="Durasi tidur: -", bg="white", fg="#475569", font=("Arial", 9)); self.label_durasi.pack(anchor="w")
        tk.Button(kanan, text="Hitung Durasi Tidur", command=self.hitung_tidur, bg="#EEF2FF", fg="#4F46E5", relief="flat", font=("Arial", 9, "bold"), padx=10, pady=5, cursor="hand2").pack(anchor="w", pady=4)
        tk.Label(box, text="Bagaimana suasana hatimu hari ini?", bg="white", fg="#14532D", font=("Arial", 11, "bold")).pack(anchor="w", pady=(16, 8))
        mood_fr = tk.Frame(box, bg="white"); mood_fr.pack(fill="x")
        self.mood_btns = {}
        for val, emoji, nama, bg in MOODS:
            b = tk.Button(mood_fr, text=f"{emoji}\n{nama}", command=lambda v=val: self.pilih_mood(v), bg="white", fg="#334155", relief="solid", borderwidth=1, font=("Arial", 11, "bold"), width=14, height=3, cursor="hand2")
            b.pack(side="left", fill="x", expand=True, padx=4); self.mood_btns[val] = (b, bg)
        tk.Label(box, text="Checklist kebiasaan sehat hari ini", bg="white", fg="#14532D", font=("Arial", 11, "bold")).pack(anchor="w", pady=(16, 6))
        for var, teks in zip(self.habit_vars, HABITS):
            tk.Checkbutton(box, text="  " + teks, variable=var, command=self.update_dashboard, bg="white", fg="#334155", font=("Arial", 10), anchor="w").pack(fill="x", pady=2)
        self.label_progress_habit = tk.Label(box, text="Progress kebiasaan: 0/6", bg="white", fg="#15803D", font=("Arial", 10, "bold")); self.label_progress_habit.pack(anchor="w", pady=(8, 0))
        tk.Button(box, text="💾  Simpan catatan hari ini", command=self.simpan, bg="#16A34A", fg="white", relief="flat", font=("Arial", 11, "bold"), padx=18, pady=10, cursor="hand2").pack(anchor="w", pady=(12, 4))
        bawah = tk.Frame(self.fr, bg="#F0FDF4"); bawah.pack(fill="x", padx=20, pady=(0, 15))
        # ---- LATIHAN NAPAS BARU ----
        napas = tk.LabelFrame(bawah, text="  🫁  Latihan Napas  ", bg="white", fg="#0E7490", font=("Arial", 11, "bold"), padx=14, pady=12); napas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        mf = tk.Frame(napas, bg="white"); mf.pack()
        tk.Label(mf, text="Mode:", bg="white", font=("Arial", 9, "bold")).pack(side="left")
        self.combo_napas = ttk.Combobox(mf, values=["4-7-8 Santai", "Kotak 4-4-4-4", "Tenang 4-4-6"], state="readonly", width=16); self.combo_napas.pack(side="left", padx=6); self.combo_napas.set("4-7-8 Santai")
        tk.Label(mf, text="Siklus:", bg="white", font=("Arial", 9, "bold")).pack(side="left")
        self.spin_siklus = ttk.Spinbox(mf, from_=1, to=5, width=3); self.spin_siklus.pack(side="left", padx=6); self.spin_siklus.delete(0, tk.END); self.spin_siklus.insert(0, "3")
        self.canvas_napas = tk.Canvas(napas, bg="white", width=200, height=200, highlightthickness=0); self.canvas_napas.pack(pady=6)
        self.canvas_napas.create_oval(60, 60, 140, 140, fill="#06B6D4", outline="", tags="bola")
        self.canvas_napas.create_text(100, 100, text="😌", font=("Arial", 28), tags="emoji")
        self.label_napas_teks = tk.Label(napas, text="Siap? Klik Mulai 👇", bg="white", fg="#0E7490", font=("Arial", 12, "bold")); self.label_napas_teks.pack()
        self.label_napas_count = tk.Label(napas, text="", bg="white", fg="#475569", font=("Arial", 28, "bold")); self.label_napas_count.pack()
        self.label_napas_siklus = tk.Label(napas, text="Siklus 0 / 3", bg="white", fg="#64748B", font=("Arial", 9)); self.label_napas_siklus.pack()
        bf2 = tk.Frame(napas, bg="white"); bf2.pack(pady=8)
        self.btn_mulai_napas = tk.Button(bf2, text="▶  Mulai", command=self.mulai_napas, bg="#06B6D4", fg="white", relief="flat", font=("Arial", 11, "bold"), padx=18, pady=8, cursor="hand2"); self.btn_mulai_napas.pack(side="left", padx=4)
        self.btn_stop_napas = tk.Button(bf2, text="⏹  Berhenti", command=self.berhenti_napas, bg="#DC2626", fg="white", relief="flat", font=("Arial", 11, "bold"), padx=18, pady=8, cursor="hand2", state="disabled"); self.btn_stop_napas.pack(side="left", padx=4)
        tk.Label(napas, text="Ikutin lingkarannya: membesar = tarik, diam = tahan,\nmengecil = buang. Bagus buat hilangin stres.", bg="white", fg="#64748B", font=("Arial", 9), justify="center").pack()
        grafik = tk.LabelFrame(bawah, text="  📊  Suasana hati 7 hari terakhir  ", bg="white", fg="#14532D", font=("Arial", 11, "bold"), padx=14, pady=12); grafik.pack(side="left", fill="both", expand=True)
        self.canvas_grafik = tk.Canvas(grafik, bg="white", height=150, highlightthickness=0); self.canvas_grafik.pack(fill="x")
        self.label_grafik = tk.Label(grafik, text="", bg="white", fg="#64748B", font=("Arial", 9), justify="center"); self.label_grafik.pack()

    def pilih_mood(self, v):
        self.mood_terpilih.set(v)
        for val, (b, bg) in self.mood_btns.items():
            b.config(bg=bg if val == v else "white", fg="#14532D" if val == v else "#334155", borderwidth=2 if val == v else 1)
        self.update_dashboard()

    def tambah_air(self): self.air_hari_ini.set(min(12, self.air_hari_ini.get() + 1)); self.update_dashboard()
    def kurangi_air(self): self.air_hari_ini.set(max(0, self.air_hari_ini.get() - 1)); self.update_dashboard()

    def hitung_tidur(self):
        try:
            t = datetime.strptime(self.input_tidur.get().strip(), "%H:%M"); b = datetime.strptime(self.input_bangun.get().strip(), "%H:%M")
            d = (b - t).total_seconds() / 3600
            if d <= 0: d += 24
            self.label_durasi.config(text=f"Durasi tidur: {d:.1f} jam  {'✅ Ideal (7-9 jam)' if 7 <= d <= 9 else '⚠ Kurang / kebanyakan, idealnya 7-9 jam'}")
            return d
        except ValueError:
            messagebox.showwarning("Format Salah", "Pakai HH:MM, contoh 23:00"); return 0

    def muat_hari_ini(self):
        c = koneksi(); r = c.execute("SELECT jam_tidur, jam_minum, mood, habits, air FROM health_logs WHERE username=? AND tanggal=?", (self.username, datetime.now().strftime("%Y-%m-%d"))).fetchone(); c.close()
        if r:
            if r[0]: self.input_tidur.delete(0, tk.END); self.input_tidur.insert(0, r[0])
            if r[1]: self.input_minum.delete(0, tk.END); self.input_minum.insert(0, r[1])
            if r[2]: self.pilih_mood(r[2])
            if r[3]:
                for var, ada in zip(self.habit_vars, r[3].split(",")): var.set(ada == "1")
            self.air_hari_ini.set(r[4] or 0)

    def update_dashboard(self):
        air = self.air_hari_ini.get(); self.label_air.config(text=f"{air} / 8 gelas  {'🎉 Target tercapai!' if air >= 8 else ''}"); self.bar_air.place(relwidth=min(1, air / 8))
        habits_done = sum(v.get() for v in self.habit_vars); self.label_progress_habit.config(text=f"Progress kebiasaan: {habits_done}/{len(HABITS)}  ({int(habits_done/len(HABITS)*100)}%)")
        mood = self.mood_terpilih.get()
        c = koneksi(); rows = c.execute("SELECT tanggal, mood FROM health_logs WHERE username=? ORDER BY tanggal DESC LIMIT 7", (self.username,)).fetchall(); c.close()
        self.card_labels["🔥 STREAK"].config(text=f"{len(rows)} hari")
        self.card_labels["💧 AIR HARI INI"].config(text=f"{air}/8 gelas")
        self.card_labels["😴 TIDUR"].config(text=self.input_tidur.get() or "-")
        self.card_labels["😊 MOOD"].config(text=dict((v, e) for v, e, n, b in MOODS).get(mood, "-"))
        self.gambar_grafik(rows)

    def gambar_grafik(self, rows):
        cv = self.canvas_grafik; cv.delete("all"); cv.update_idletasks(); W = cv.winfo_width() or 340; H = 150
        if not rows:
            self.label_grafik.config(text="Belum ada data. Simpan catatan hari ini dulu ya! 🌱"); return
        self.label_grafik.config(text="")
        data = sorted(rows, key=lambda x: x[0])[-7:]
        bw = W / max(7, len(data))
        for i, (tgl, mood) in enumerate(data):
            mood = mood or 3; h = (mood / 5) * 110; x = i * bw + 10
            cv.create_rectangle(x, H - h, x + bw - 18, H - 18, fill=WARNA_MOOD.get(mood, "#94A3B8"), outline="")
            cv.create_text(x + (bw - 18) / 2, H - h - 10, text=dict((v, e) for v, e, n, b in MOODS).get(mood, ""), font=("Arial", 14))
            cv.create_text(x + (bw - 18) / 2, H - 6, text=tgl[5:], font=("Arial", 8), fill="#64748B")

    def simpan(self):
        if self.mood_terpilih.get() == 0:
            return messagebox.showwarning("Mood Kosong", "Pilih dulu suasana hatimu hari ini!")
        durasi = self.hitung_tidur()
        habits = ",".join("1" if v.get() else "0" for v in self.habit_vars)
        c = koneksi()
        c.execute("INSERT INTO health_logs (username, tanggal, jam_tidur, jam_minum, mood, habits, air, tidur_jam) VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(username, tanggal) DO UPDATE SET jam_tidur=excluded.jam_tidur, jam_minum=excluded.jam_minum, mood=excluded.mood, habits=excluded.habits, air=excluded.air, tidur_jam=excluded.tidur_jam", (self.username, datetime.now().strftime("%Y-%m-%d"), self.input_tidur.get().strip(), self.input_minum.get().strip(), self.mood_terpilih.get(), habits, self.air_hari_ini.get(), durasi))
        c.commit(); c.close(); self.update_dashboard()
        messagebox.showinfo("Tersimpan! 🎉", "Catatan kesehatan hari ini tersimpan.\nJaga kesehatanmu ya!")

    # ---- NAPAS ----
    def mode_napas(self):
        m = self.combo_napas.get()
        if "Kotak" in m: return [("Tarik napas... 🫁", "#06B6D4", 4), ("Tahan... ✋", "#F59E0B", 4), ("Buang... 😮‍💨", "#16A34A", 4), ("Tahan... ✋", "#8B5CF6", 4)]
        if "Tenang" in m: return [("Tarik napas... 🫁", "#06B6D4", 4), ("Buang pelan... 😮‍💨", "#16A34A", 6)]
        return [("Tarik napas... 🫁", "#06B6D4", 4), ("Tahan... ✋", "#F59E0B", 7), ("Buang pelan... 😮‍💨", "#16A34A", 8)]

    def mulai_napas(self):
        if self.napas_aktif: return
        self.napas_aktif = True; self.napas_step = 0
        self.total_siklus = int(self.spin_siklus.get()); self.fase_napas = self.mode_napas()
        self.btn_mulai_napas.config(state="disabled"); self.btn_stop_napas.config(state="normal")
        self.langkah_napas()

    def berhenti_napas(self):
        self.napas_aktif = False
        if self.napas_after:
            try: self.after_cancel(self.napas_after)
            except tk.TclError: pass
        self.canvas_napas.delete("bola"); self.canvas_napas.create_oval(60, 60, 140, 140, fill="#94A3B8", outline="", tags="bola")
        self.label_napas_teks.config(text="Dihentikan. Tarik napas biasa dulu ya 😌"); self.label_napas_count.config(text="")
        self.btn_mulai_napas.config(state="normal"); self.btn_stop_napas.config(state="disabled")

    def langkah_napas(self):
        if not self.napas_aktif or not self.winfo_exists(): return
        if self.napas_step >= len(self.fase_napas) * self.total_siklus:
            self.napas_aktif = False
            self.label_napas_teks.config(text="Selesai! Gimana, lebih tenang kan? 😊🎉"); self.label_napas_count.config(text="✨")
            self.btn_mulai_napas.config(state="normal"); self.btn_stop_napas.config(state="disabled")
            return
        teks, warna, detik = self.fase_napas[self.napas_step % len(self.fase_napas)]
        siklus_ke = self.napas_step // len(self.fase_napas) + 1
        self.label_napas_teks.config(text=teks, fg=warna)
        self.label_napas_siklus.config(text=f"Siklus {siklus_ke} / {self.total_siklus}  •  {self.combo_napas.get()}")
        self.animasi_napas(warna, detik, detik, teks)

    def animasi_napas(self, warna, total, sisa, teks):
        if not self.napas_aktif: return
        if "Tarik" in teks: r = 40 + (1 - sisa / total) * 45
        elif "Buang" in teks: r = 85 - (1 - sisa / total) * 45
        else: r = 85
        self.canvas_napas.delete("bola")
        self.canvas_napas.create_oval(100-r, 100-r, 100+r, 100+r, fill=warna, outline="")
        self.canvas_napas.tag_raise("emoji")
        self.label_napas_count.config(text=str(sisa), fg=warna)
        if sisa <= 0:
            self.napas_step += 1; self.langkah_napas(); return
        self.napas_after = self.after(1000, lambda: self.animasi_napas(warna, total, sisa-1, teks))