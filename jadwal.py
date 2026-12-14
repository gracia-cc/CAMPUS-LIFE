import tkinter as tk, os, sqlite3
from tkinter import messagebox, ttk
from datetime import datetime

HARI_LIST = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
WARNA_HARI = {"Senin": "#DBEAFE", "Selasa": "#DCFCE7", "Rabu": "#FEF3C7", "Kamis": "#FCE7F3", "Jumat": "#E0E7FF", "Sabtu": "#FFEDD5", "Minggu": "#F1F5F9"}

def ke_menit(s):
    try:
        s = str(s).strip().replace(".", ":").replace(" ", "").replace("WIB", "").replace("WITA", "").replace("WIT", "")
        j, m = s.split(":"); return int(j) * 60 + int(m)
    except: return None

def parse_jam(jam_full):
    s = str(jam_full).replace("s/d", "-").replace("sampai", "-").replace("–", "-").replace("—", "-")
    p = s.split("-")
    return (ke_menit(p[0]), ke_menit(p[1])) if len(p) >= 2 else (ke_menit(s), ke_menit(s))

class JadwalPage(tk.Frame):
    def __init__(self, master, username, on_back=None, on_navigate=None):
        super().__init__(master, bg="#DCEBFA")
        self.username, self.on_back, self.filter_hari = username, on_back, "Semua"
        self.db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")
        try: self.buat_tabel(); self.buat_ui()
        except Exception as e:
            tk.Label(self, text=f"Error Jadwal:\n{e}", bg="white", fg="red", font=("Arial", 12), justify="left").pack(padx=20, pady=20)
            print("ERROR JADWAL:", e); import traceback; traceback.print_exc()

    def L(self, p, t="", **kw): return tk.Label(p, text=t, **kw)
    def B(self, p, t="", cmd=None, **kw): return tk.Button(p, text=t, command=cmd, relief="flat", cursor="hand2", **kw)
    def F(self, p, **kw): return tk.Frame(p, **kw)

    def buat_tabel(self):
        with sqlite3.connect(self.db_path) as c:
            c.execute("CREATE TABLE IF NOT EXISTS jadwal (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, hari TEXT, jam TEXT, matkul TEXT, dosen TEXT, ruangan TEXT)")
            cols = [r[1] for r in c.execute("PRAGMA table_info(jadwal)")]
            for kolom in ["username", "hari", "jam", "matkul", "dosen", "ruangan"]:
                if kolom not in cols: c.execute(f"ALTER TABLE jadwal ADD COLUMN {kolom} TEXT DEFAULT ''")
            c.commit()

    def q(self, sql, args=(), one=False):
        try:
            with sqlite3.connect(self.db_path) as c:
                return c.execute(sql, args).fetchone() if one else c.execute(sql, args).fetchall()
        except Exception as e: print("DB Error:", e); return None if one else []

    def buat_ui(self):
        header = self.F(self, bg="#28558F"); header.pack(fill="x")
        self.B(header, "← Kembali ke Dashboard", lambda: self.on_back() if self.on_back else None, bg="#4776B5", fg="white", font=("Arial", 10, "bold"), padx=12, pady=8).pack(side="left", padx=14, pady=12)
        self.L(header, "🗓️ Jadwal Kuliah", bg="#28558F", fg="white", font=("Segoe UI Emoji", 16, "bold")).pack(side="left", padx=8)
        self.B(header, "＋ Tambah Jadwal", self.popup_tambah, bg="#FF8A00", fg="white", font=("Arial", 11, "bold"), padx=14, pady=7).pack(side="right", padx=14, pady=12)
        self.frame_info = self.F(self, bg="#DCEBFA"); self.frame_info.pack(fill="x", padx=16, pady=(12, 4))
        bar = self.F(self, bg="#DCEBFA"); bar.pack(fill="x", padx=16, pady=(0, 8))
        self.L(bar, "📅 Filter:", bg="#DCEBFA", font=("Arial", 10, "bold")).pack(side="left")
        self.frame_filter = bar; self.buat_tombol_filter()
        w = self.F(self, bg="#DCEBFA"); w.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(w, bg="#DCEBFA", highlightthickness=0); self.canvas.pack(side="left", fill="both", expand=True)
        sb = tk.Scrollbar(w, command=self.canvas.yview); sb.pack(side="right", fill="y"); self.canvas.configure(yscrollcommand=sb.set)
        self.area_jadwal = self.F(self.canvas, bg="#DCEBFA")
        win = self.canvas.create_window((0, 0), window=self.area_jadwal, anchor="nw")
        self.area_jadwal.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda _: self.canvas.itemconfigure(win, width=_.width))
        self.canvas.bind("<Enter>", lambda _: self.canvas.bind_all("<MouseWheel>", self._scroll)); self.canvas.bind("<Leave>", lambda _: self.canvas.unbind_all("<MouseWheel>"))
        self.tampilkan_jadwal()

    def _scroll(self, e):
        try: self.canvas.yview_scroll(int(-e.delta / 120), "units")
        except: pass

    def buat_tombol_filter(self):
        for s in ["Hari Ini"] + ["Semua"] + HARI_LIST:
            aktif = s == self.filter_hari or (s == "Hari Ini" and self.filter_hari == HARI_LIST[datetime.now().weekday()])
            warna = "#16A34A" if s == "Hari Ini" else ("#2563EB" if aktif else "white")
            fg = "white" if s == "Hari Ini" or aktif else "#123B73"
            target = HARI_LIST[datetime.now().weekday()] if s == "Hari Ini" else s
            self.B(self.frame_filter, s, lambda st=target: self.set_filter(st), bg=warna, fg=fg, font=("Arial", 9, "bold"), padx=9, pady=5).pack(side="left", padx=2)

    def set_filter(self, st):
        self.filter_hari = st
        for w in list(self.frame_filter.winfo_children()):
            if isinstance(w, tk.Button): w.destroy()
        self.buat_tombol_filter(); self.tampilkan_jadwal()

    def tampilkan_jadwal(self):
        for w in self.frame_info.winfo_children(): w.destroy()
        for w in self.area_jadwal.winfo_children(): w.destroy()
        hari_ini = HARI_LIST[datetime.now().weekday()]
        now, skrg = datetime.now().strftime("%H:%M"), datetime.now().hour * 60 + datetime.now().minute
        total = (self.q("SELECT COUNT(*) FROM jadwal WHERE username=?", (self.username,), 1) or [0])[0]
        jml_hari_ini = (self.q("SELECT COUNT(*) FROM jadwal WHERE username=? AND hari=?", (self.username, hari_ini), 1) or [0])[0]
        for teks, angka, warna in [(f"📅 Jadwal Hari Ini ({hari_ini})", jml_hari_ini, "#16A34A"), ("📚 Total Jadwal Seminggu", total, "#2563EB"), (f"🕐 Sekarang: {now} WIB", " ", "#D97706")]:
            card = self.F(self.frame_info, bg="white"); card.pack(side="left", fill="x", expand=True, padx=4)
            self.L(card, str(angka), bg="white", font=("Arial", 20, "bold"), fg=warna).pack(pady=(8, 0))
            self.L(card, teks, bg="white", font=("Arial", 9), fg="#64748B").pack(pady=(0, 8))

        sql, args = "SELECT id, hari, jam, matkul, dosen, ruangan FROM jadwal WHERE username=?", [self.username]
        if self.filter_hari != "Semua": sql += " AND hari=?"; args.append(self.filter_hari)
        rows = self.q(sql, tuple(args))
        if not rows:
            self.L(self.area_jadwal, f"Belum ada jadwal {'untuk ' + self.filter_hari if self.filter_hari != 'Semua' else 'seminggu ini'}.\nYuk klik + Tambah Jadwal di atas! 🗓️", bg="#DCEBFA", font=("Arial", 12), fg="#64748B", justify="center").pack(pady=50); return

        rows = sorted(rows, key=lambda r: ({h: i for i, h in enumerate(HARI_LIST)}.get(str(r[1]).strip(), 99), r[2] or ""))
        hari_terakhir = None
        for jid, hari, jam, matkul, dosen, ruangan in rows:
            hari = str(hari).strip()
            if hari != hari_terakhir:
                hari_terakhir = hari
                jf = self.F(self.area_jadwal, bg=WARNA_HARI.get(hari, "#F1F5F9")); jf.pack(fill="x", padx=8, pady=(14, 6))
                self.L(jf, f"📅 {hari} {'• HARI INI' if hari == hari_ini else ''}", bg=WARNA_HARI.get(hari, "#F1F5F9"), font=("Arial", 12, "bold"), fg="#123B73").pack(side="left", padx=12, pady=8)
                self.L(jf, f"{len([r for r in rows if str(r[1]).strip() == hari])} kelas", bg=WARNA_HARI.get(hari, "#F1F5F9"), font=("Arial", 9), fg="#64748B").pack(side="right", padx=12)

            mulai, selesai = parse_jam(jam)
            if hari == hari_ini and selesai is not None and selesai < skrg: status, ws, emoji = "Selesai", "#64748B", "✅"
            elif hari == hari_ini and mulai is not None and selesai is not None and mulai <= skrg <= selesai: status, ws, emoji = "SEDANG JALAN", "#16A34A", "🔵"
            elif hari == hari_ini: status, ws, emoji = "Akan Datang", "#2563EB", "⏳"
            else: status, ws, emoji = hari, "#64748B", "📚"

            card = self.F(self.area_jadwal, bg="white", highlightbackground="#E2E8F0", highlightthickness=1); card.pack(fill="x", padx=8, pady=4)
            kiri = self.F(card, bg="white"); kiri.pack(side="left", padx=12, pady=10)
            self.L(kiri, f"{emoji} {jam or '-'}", bg="white", font=("Arial", 11, "bold"), fg="#123B73").pack(anchor="w")
            self.L(kiri, status, bg="white", font=("Arial", 8, "bold"), fg=ws).pack(anchor="w")
            tengah = self.F(card, bg="white"); tengah.pack(side="left", fill="x", expand=True, padx=8, pady=10)
            self.L(tengah, matkul or "-", bg="white", font=("Arial", 12, "bold"), fg="#123B73", anchor="w").pack(anchor="w")
            self.L(tengah, f"👨‍🏫 {dosen or '-'}  •  📍 {ruangan or '-'}", bg="white", font=("Arial", 10), fg="#64748B", anchor="w").pack(anchor="w")
            kanan = self.F(card, bg="white"); kanan.pack(side="right", padx=10, pady=10)
            self.B(kanan, "✏️ Edit", lambda i=jid: self.popup_tambah(edit_id=i), bg="#E0E7FF", fg="#123B73", font=("Arial", 8, "bold"), padx=8).pack(side="left", padx=2)
            self.B(kanan, "🗑️", lambda i=jid: self.hapus_jadwal(i), bg="#FEE2E2", fg="#DC2626", font=("Arial", 8, "bold"), padx=8).pack(side="left", padx=2)
        try: self.update_idletasks(); self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except: pass

    def hapus_jadwal(self, jid):
        if messagebox.askyesno("Hapus", "Yakin hapus jadwal ini?"):
            with sqlite3.connect(self.db_path) as c: c.execute("DELETE FROM jadwal WHERE id=?", (jid,)); c.commit()
            self.tampilkan_jadwal()

    def popup_tambah(self, edit_id=None):
        lama = self.q("SELECT hari, jam, matkul, dosen, ruangan FROM jadwal WHERE id=?", (edit_id,), 1) if edit_id else None
        top = tk.Toplevel(self); top.title("Edit Jadwal" if edit_id else "Tambah Jadwal Baru"); top.geometry("480x540"); top.configure(bg="white"); top.grab_set()
        self.L(top, "✏️ Edit Jadwal" if edit_id else "🗓️ Tambah Jadwal Baru", bg="white", font=("Arial", 16, "bold"), fg="#123B73").pack(pady=(16, 12))
        self.L(top, "Hari", bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=20)
        hari_var = tk.StringVar(value=lama[0] if lama else HARI_LIST[datetime.now().weekday()])
        ttk.Combobox(top, textvariable=hari_var, values=HARI_LIST, state="readonly", font=("Arial", 11)).pack(fill="x", padx=20, pady=(0, 10))
        jam_var = {}
        for label, kunci, default in [("Jam Mulai (contoh: 07:00)", "mulai", "07:00"), ("Jam Selesai (contoh: 09:00)", "selesai", "09:00")]:
            self.L(top, label, bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=20)
            val = lama[1].split(" - ")[0] if lama and " - " in lama[1] and kunci == "mulai" else (lama[1].split(" - ")[1] if lama and " - " in lama[1] and kunci == "selesai" else default)
            jam_var[kunci] = tk.StringVar(value=val)
            tk.Entry(top, textvariable=jam_var[kunci], font=("Arial", 11), relief="solid", borderwidth=1).pack(fill="x", padx=20, pady=(0, 10))
        entries = {}
        for label, kunci, idx in [("Mata Kuliah *", "matkul", 2), ("Dosen", "dosen", 3), ("Ruangan", "ruangan", 4)]:
            self.L(top, label, bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=20)
            e = tk.Entry(top, font=("Arial", 11), relief="solid", borderwidth=1); e.insert(0, lama[idx] if lama else ""); e.pack(fill="x", padx=20, pady=(0, 10)); entries[kunci] = e
        def simpan():
            matkul = entries["matkul"].get().strip()
            if not matkul: return messagebox.showwarning("Wajib Isi", "Mata kuliah harus diisi!")
            jam = f"{jam_var['mulai'].get().strip()} - {jam_var['selesai'].get().strip()}"
            data = (hari_var.get(), jam, matkul, entries["dosen"].get().strip(), entries["ruangan"].get().strip())
            try:
                with sqlite3.connect(self.db_path) as c:
                    if edit_id: c.execute("UPDATE jadwal SET hari=?, jam=?, matkul=?, dosen=?, ruangan=? WHERE id=?", (*data, edit_id))
                    else: c.execute("INSERT INTO jadwal (username, hari, jam, matkul, dosen, ruangan) VALUES (?,?,?,?,?,?)", (self.username, *data))
                    c.commit()
                messagebox.showinfo("Berhasil", f"Jadwal '{matkul}' berhasil {'diupdate' if edit_id else 'ditambah'}! 🎉"); top.destroy(); self.tampilkan_jadwal()
            except Exception as e: messagebox.showerror("Gagal Simpan", str(e))
        self.B(top, "💾 Simpan Jadwal", simpan, bg="#2563EB", fg="white", font=("Arial", 12, "bold"), padx=20, pady=10).pack(pady=16)
        self.B(top, "Batal", top.destroy, bg="#F1F5F9", fg="#123B73", padx=20, pady=8).pack()