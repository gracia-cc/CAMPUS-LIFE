import tkinter as tk, os, sqlite3, shutil
from tkinter import messagebox, filedialog, ttk
from datetime import datetime

class PerpustakaanPage(tk.Frame):
    def __init__(self, master, username, on_back=None, on_navigate=None):
        super().__init__(master, bg="#DCEBFA")
        self.username, self.on_back, self.filter_status = username, on_back, "Semua"
        d = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(d, "database.db")
        self.folder_buku = os.path.join(d, "assets", "buku")
        os.makedirs(self.folder_buku, exist_ok=True)
        self.cari_var = tk.StringVar()
        try: self.buat_tabel(); self.buat_ui()
        except Exception as e:
            tk.Label(self, text=f"Error Perpustakaan:\n{e}", bg="white", fg="red", font=("Arial", 12), justify="left").pack(padx=20, pady=20)
            print("ERROR:", e); import traceback; traceback.print_exc()

    def L(self, p, t="", **kw): return tk.Label(p, text=t, **kw)
    def B(self, p, t="", cmd=None, **kw): return tk.Button(p, text=t, command=cmd, relief="flat", cursor="hand2", **kw)
    def F(self, p, **kw): return tk.Frame(p, **kw)

    def buat_tabel(self):
        with sqlite3.connect(self.db_path) as c:
            c.execute("""CREATE TABLE IF NOT EXISTS perpustakaan
                (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, judul TEXT, penulis TEXT, status TEXT,
                 rating INTEGER DEFAULT 0, catatan TEXT, cover TEXT DEFAULT '', file_path TEXT DEFAULT '', progress INTEGER DEFAULT 0)""")
            cols = [r[1] for r in c.execute("PRAGMA table_info(perpustakaan)")]
            for kolom, tipe in [("cover", "TEXT DEFAULT ''"), ("file_path", "TEXT DEFAULT ''"), ("progress", "INTEGER DEFAULT 0"), ("rating", "INTEGER DEFAULT 0"), ("catatan", "TEXT DEFAULT ''")]:
                if kolom not in cols: c.execute(f"ALTER TABLE perpustakaan ADD COLUMN {kolom} {tipe}")
            c.commit()

    def q(self, sql, args=(), one=False):
        try:
            with sqlite3.connect(self.db_path) as c:
                return c.execute(sql, args).fetchone() if one else c.execute(sql, args).fetchall()
        except Exception as e: print("DB Error:", e); return None if one else []

    def buat_ui(self):
        header = self.F(self, bg="#28558F"); header.pack(fill="x")
        self.B(header, "← Kembali ke Dashboard", lambda: self.on_back() if self.on_back else None, bg="#4776B5", fg="white", font=("Arial", 10, "bold"), padx=12, pady=8).pack(side="left", padx=14, pady=12)
        self.L(header, "📚 Perpustakaan Mini", bg="#28558F", fg="white", font=("Segoe UI Emoji", 16, "bold")).pack(side="left", padx=8)
        self.B(header, "＋ Tambah Buku", self.popup_tambah, bg="#FF8A00", fg="white", font=("Arial", 11, "bold"), padx=14, pady=7).pack(side="right", padx=14, pady=12)
        self.frame_stat = self.F(self, bg="#DCEBFA"); self.frame_stat.pack(fill="x", padx=16, pady=(12, 4))
        bar = self.F(self, bg="#DCEBFA"); bar.pack(fill="x", padx=16, pady=(0, 8))
        self.L(bar, "🔍 Cari:", bg="#DCEBFA", font=("Arial", 10, "bold")).pack(side="left")
        e = tk.Entry(bar, textvariable=self.cari_var, font=("Arial", 11), width=26, relief="solid", borderwidth=1); e.pack(side="left", padx=(6, 12)); e.bind("<KeyRelease>", lambda _: self.tampilkan_buku())
        self.frame_filter = bar; self.buat_tombol_filter()
        w = self.F(self, bg="#DCEBFA"); w.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(w, bg="#DCEBFA", highlightthickness=0); self.canvas.pack(side="left", fill="both", expand=True)
        sb = tk.Scrollbar(w, command=self.canvas.yview); sb.pack(side="right", fill="y"); self.canvas.configure(yscrollcommand=sb.set)
        self.area_buku = self.F(self.canvas, bg="#DCEBFA")
        win = self.canvas.create_window((0, 0), window=self.area_buku, anchor="nw")
        self.area_buku.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda _: self.canvas.itemconfigure(win, width=e.width))
        self.canvas.bind("<Enter>", lambda _: self.canvas.bind_all("<MouseWheel>", self._scroll)); self.canvas.bind("<Leave>", lambda _: self.canvas.unbind_all("<MouseWheel>"))
        self.tampilkan_buku()

    def _scroll(self, e):
        try: self.canvas.yview_scroll(int(-e.delta / 120), "units")
        except: pass

    def buat_tombol_filter(self):
        for s in ["Semua", "Mau Dibaca", "Lagi Dibaca", "Selesai"]:
            aktif = s == self.filter_status
            self.B(self.frame_filter, s, lambda st=s: self.set_filter(st), bg="#2563EB" if aktif else "white", fg="white" if aktif else "#123B73", font=("Arial", 9, "bold"), padx=10, pady=5).pack(side="left", padx=3)

    def set_filter(self, st):
        self.filter_status = st
        for w in list(self.frame_filter.winfo_children()):
            if isinstance(w, tk.Button) and w.cget("text") in ["Semua", "Mau Dibaca", "Lagi Dibaca", "Selesai"]: w.destroy()
        self.buat_tombol_filter(); self.tampilkan_buku()

    def tampilkan_buku(self):
        for w in self.frame_stat.winfo_children(): w.destroy()
        for w in self.area_buku.winfo_children(): w.destroy()
        total = (self.q("SELECT COUNT(*) FROM perpustakaan WHERE username=?", (self.username,), 1) or [0])[0]
        lagi = (self.q("SELECT COUNT(*) FROM perpustakaan WHERE username=? AND status='Lagi Dibaca'", (self.username,), 1) or [0])[0]
        selesai = (self.q("SELECT COUNT(*) FROM perpustakaan WHERE username=? AND status='Selesai'", (self.username,), 1) or [0])[0]
        for teks, angka, warna in [("📚 Total Buku", total, "#2563EB"), ("⏳ Mau Dibaca", total - lagi - selesai, "#D97706"), ("📖 Lagi Dibaca", lagi, "#DB2777"), ("✅ Selesai", selesai, "#16A34A")]:
            card = self.F(self.frame_stat, bg="white"); card.pack(side="left", fill="x", expand=True, padx=4)
            self.L(card, str(angka), bg="white", font=("Arial", 20, "bold"), fg=warna).pack(pady=(8, 0))
            self.L(card, teks, bg="white", font=("Arial", 9), fg="#64748B").pack(pady=(0, 8))
        sql, args = "SELECT id, judul, penulis, status, rating, catatan, cover, file_path, progress FROM perpustakaan WHERE username=?", [self.username]
        if self.filter_status != "Semua": sql += " AND status=?"; args.append(self.filter_status)
        if self.cari_var.get().strip(): sql += " AND (judul LIKE ? OR penulis LIKE ?)"; args += [f"%{self.cari_var.get().strip()}%"] * 2
        rows = self.q(sql + " ORDER BY id DESC", tuple(args))
        if not rows:
            self.L(self.area_buku, "Belum ada buku di sini.\nYuk klik + Tambah Buku di atas! 📖", bg="#DCEBFA", font=("Arial", 12), fg="#64748B", justify="center").pack(pady=50); return
        for idx, (bid, judul, penulis, status, rating, catatan, cover, fp, prog) in enumerate(rows):
            card = self.F(self.area_buku, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
            card.grid(row=idx // 3, column=idx % 3, padx=8, pady=8, sticky="nsew"); self.area_buku.grid_columnconfigure(idx % 3, weight=1)
            wc, ec = {"Mau Dibaca": ("#FEF3C7", "📘"), "Lagi Dibaca": ("#DBEAFE", "📖"), "Selesai": ("#DCFCE7", "📗")}.get(status, ("#F1F5F9", "📕"))
            top = self.F(card, bg=wc); top.pack(fill="x")
            self.L(top, ec, bg=wc, font=("Segoe UI Emoji", 32)).pack(pady=(10, 2))
            self.L(top, status or "-", bg=wc, font=("Arial", 8, "bold"), fg="#123B73").pack(pady=(0, 8))
            self.L(card, judul or "-", bg="white", font=("Arial", 12, "bold"), fg="#123B73", wraplength=200, justify="left").pack(anchor="w", padx=12, pady=(8, 2))
            self.L(card, f"✍️ {penulis or '-'}", bg="white", font=("Arial", 10), fg="#64748B").pack(anchor="w", padx=12)
            self.L(card, "⭐" * (rating or 0) + "☆" * (5 - (rating or 0)), bg="white", font=("Arial", 10)).pack(anchor="w", padx=12, pady=2)
            if catatan: self.L(card, f"📝 {catatan}", bg="white", font=("Arial", 9), fg="#475569", wraplength=200, justify="left").pack(anchor="w", padx=12, pady=2)
            prog = prog or 0
            self.L(card, f"Progress: {prog}%", bg="white", font=("Arial", 9, "bold"), fg="#16A34A" if status == "Selesai" else "#2563EB").pack(anchor="w", padx=12, pady=(4, 0))
            bar_prog = ttk.Progressbar(card, orient="horizontal", length=100, mode="determinate", maximum=100, value=prog)
            bar_prog.pack(fill="x", padx=12, pady=4)
            if fp: self.L(card, f"📎 {os.path.basename(fp)}", bg="white", font=("Arial", 8), fg="#16A34A").pack(anchor="w", padx=12, pady=2)
            btn = self.F(card, bg="white"); btn.pack(fill="x", padx=10, pady=(6, 10))
            self.B(btn, "📂 Buka & Baca", lambda fp=fp, bid2=bid: self.buka_file(fp, bid2), bg="#2563EB", fg="white", font=("Arial", 8, "bold"), padx=10).pack(side="left", padx=2)
            self.B(btn, "🗑️ Hapus", lambda i=bid: self.hapus_buku(i), bg="#FEE2E2", fg="#DC2626", font=("Arial", 8, "bold"), padx=7).pack(side="left", padx=2)
        try: self.update_idletasks(); self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except: pass

    def hapus_buku(self, bid):
        if messagebox.askyesno("Hapus", "Yakin hapus buku ini?"):
            with sqlite3.connect(self.db_path) as c: c.execute("DELETE FROM perpustakaan WHERE id=?", (bid,)); c.commit()
            self.tampilkan_buku()

    def buka_file(self, fp, bid=None):
        if not fp or not os.path.exists(fp): return messagebox.showwarning("File", "File belum ada.\nUpload ulang lewat Tambah Buku.")
        ext = os.path.splitext(fp)[1].lower()
        if ext == ".pdf": self.buka_pdf_di_dalam(fp, bid)
        elif ext in [".txt", ".md"]: self.buka_txt_di_dalam(fp)
        elif ext in [".png", ".jpg", ".jpeg"]: self.buka_gambar_di_dalam(fp)
        else:
            try: os.startfile(fp)
            except: messagebox.showinfo("File", f"File ada di:\n{fp}")

    def simpan_progress(self, bid, halaman, total):
        if not bid or not total: return
        prog = int(halaman / total * 100)
        status = "Selesai" if prog >= 100 else "Lagi Dibaca"
        with sqlite3.connect(self.db_path) as c: c.execute("UPDATE perpustakaan SET progress=?, status=? WHERE id=?", (prog, status, bid)); c.commit()

    def buka_pdf_di_dalam(self, fp, bid=None):
        try:
            try: import pymupdf as fitz
            except ImportError: import fitz
            from PIL import Image, ImageTk
        except: return messagebox.showwarning("Belum Install", "Install dulu:\npip install PyMuPDF Pillow")
        try: doc = fitz.open(fp)
        except Exception as e: return messagebox.showerror("Gagal Buka PDF", str(e))
        top = tk.Toplevel(self); top.title(f"📖 Baca - {os.path.basename(fp)}"); top.geometry("800x650"); top.configure(bg="white")
        header = self.F(top, bg="#28558F"); header.pack(fill="x")
        self.L(header, f"📖 {os.path.basename(fp)}", bg="#28558F", fg="white", font=("Arial", 11, "bold")).pack(side="left", padx=14, pady=10)
        def tutup():
            try: doc.close()
            except: pass
            top.destroy(); self.tampilkan_buku()
        self.B(header, "✕ Tutup", tutup, bg="#DC2626", fg="white", font=("Arial", 9, "bold"), padx=12, pady=5).pack(side="right", padx=12, pady=8)
        self.L(header, f"Total {len(doc)} halaman", bg="#28558F", fg="white", font=("Arial", 9)).pack(side="right")
        w = self.F(top, bg="#E2E8F0"); w.pack(fill="both", expand=True)
        canvas = tk.Canvas(w, bg="#E2E8F0", highlightthickness=0); canvas.pack(side="left", fill="both", expand=True)
        sb = tk.Scrollbar(w, command=canvas.yview); sb.pack(side="right", fill="y"); canvas.configure(yscrollcommand=sb.set)
        frame_hal = self.F(canvas, bg="#E2E8F0"); win = canvas.create_window((0, 0), window=frame_hal, anchor="n")
        frame_hal.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda _: canvas.itemconfigure(win, width=_.width))
        nav = self.F(top, bg="white"); nav.pack(fill="x", pady=8)
        hal_var = tk.IntVar(value=1)
        lbl_hal = self.L(nav, f"Halaman 1 / {len(doc)}", bg="white", font=("Arial", 10, "bold")); lbl_hal.pack(side="left", padx=14)
        lbl_prog = self.L(nav, "Progress: 0%", bg="white", font=("Arial", 10, "bold"), fg="#2563EB"); lbl_prog.pack(side="left", padx=10)
        top.gambar_ref = []
        def tampilkan(nomor):
            nomor = max(1, min(len(doc), nomor)); hal_var.set(nomor)
            for wg in frame_hal.winfo_children(): wg.destroy()
            top.gambar_ref.clear()
            pix = doc[nomor - 1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            if img.width > 750: img = img.resize((750, int(img.height * 750 / img.width)))
            foto = ImageTk.PhotoImage(img); top.gambar_ref.append(foto)
            self.L(frame_hal, f"— Halaman {nomor} —", bg="#E2E8F0", font=("Arial", 9), fg="#64748B").pack(pady=8)
            lbl = self.L(frame_hal, bg="white"); lbl.pack(padx=10, pady=5); lbl.config(image=foto)
            lbl_hal.config(text=f"Halaman {nomor} / {len(doc)}")
            prog = int(nomor / len(doc) * 100); lbl_prog.config(text=f"Progress: {prog}%")
            self.simpan_progress(bid, nomor, len(doc)); canvas.yview_moveto(0)
        self.B(nav, "◀ Sebelumnya", lambda: tampilkan(hal_var.get() - 1), bg="#2563EB", fg="white", font=("Arial", 10, "bold"), padx=12, pady=6).pack(side="left", padx=6)
        self.B(nav, "Berikutnya ▶", lambda: tampilkan(hal_var.get() + 1), bg="#2563EB", fg="white", font=("Arial", 10, "bold"), padx=12, pady=6).pack(side="left", padx=6)
        self.L(nav, "Ke halaman:", bg="white", font=("Arial", 9)).pack(side="left", padx=(14, 4))
        ent = tk.Entry(nav, width=6, font=("Arial", 10), justify="center"); ent.pack(side="left")
        def lompat(_=None):
            try: tampilkan(int(ent.get()))
            except: pass
        ent.bind("<Return>", lompat)
        self.B(nav, "Go", lompat, bg="#FF8A00", fg="white", font=("Arial", 9, "bold"), padx=10).pack(side="left", padx=4)
        canvas.bind("<Enter>", lambda _: canvas.bind_all("<MouseWheel>", lambda ev: canvas.yview_scroll(int(-ev.delta / 120), "units")))
        canvas.bind("<Leave>", lambda _: canvas.unbind_all("<MouseWheel>"))
        tampilkan(1); top.protocol("WM_DELETE_WINDOW", tutup)

    def buka_txt_di_dalam(self, fp):
        top = tk.Toplevel(self); top.title(f"📝 {os.path.basename(fp)}"); top.geometry("700x550"); top.configure(bg="white")
        self.L(top, f"📝 {os.path.basename(fp)}", bg="white", font=("Arial", 13, "bold"), fg="#123B73").pack(pady=12)
        txt = tk.Text(top, font=("Arial", 11), wrap="word", padx=14, pady=10); txt.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        try: txt.insert("1.0", open(fp, encoding="utf-8", errors="ignore").read())
        except Exception as e: txt.insert("1.0", f"Gagal baca file: {e}")

    def buka_gambar_di_dalam(self, fp):
        try:
            from PIL import Image, ImageTk
            top = tk.Toplevel(self); top.title(f"🖼️ {os.path.basename(fp)}"); top.geometry("700x600"); top.configure(bg="white")
            img = Image.open(fp); img.thumbnail((680, 560)); foto = ImageTk.PhotoImage(img)
            lbl = self.L(top, bg="white"); lbl.pack(expand=True); lbl.config(image=foto); lbl.image = foto
            self.B(top, "Tutup", top.destroy, bg="#DC2626", fg="white", padx=14, pady=7).pack(pady=10)
        except Exception as e: messagebox.showerror("Gagal", str(e))

    def popup_tambah(self):
        top = tk.Toplevel(self); top.title("Tambah Buku Baru"); top.geometry("480x620"); top.configure(bg="white"); top.grab_set()
        self.L(top, "📚 Tambah Buku Baru", bg="white", font=("Arial", 16, "bold"), fg="#123B73").pack(pady=(16, 10))
        entries = {}
        for label, key in [("Judul Buku *", "judul"), ("Penulis / Dosen", "penulis"), ("Catatan", "catatan")]:
            self.L(top, label, bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=20)
            e = tk.Entry(top, font=("Arial", 11), relief="solid", borderwidth=1, width=40); e.pack(fill="x", padx=20, pady=(0, 10)); entries[key] = e
        self.L(top, "Status", bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=20)
        status_var = tk.StringVar(value="Mau Dibaca"); ttk.Combobox(top, textvariable=status_var, values=["Mau Dibaca", "Lagi Dibaca", "Selesai"], state="readonly", font=("Arial", 11)).pack(fill="x", padx=20, pady=(0, 10))
        self.L(top, "Rating (1-5)", bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=20)
        rating_var = tk.IntVar(value=5); tk.Scale(top, from_=1, to=5, orient="horizontal", variable=rating_var, bg="white").pack(fill="x", padx=20)
        self.L(top, "Progress Baca (%)", bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 0))
        prog_var = tk.IntVar(value=0)
        tk.Scale(top, from_=0, to=100, orient="horizontal", variable=prog_var, bg="white").pack(fill="x", padx=20)
        file_path = tk.StringVar(value="")
        def pilih_file():
            p = filedialog.askopenfilename(title="Pilih File Buku", filetypes=[("PDF", "*.pdf"), ("Semua File", "*.*")])
            if p:
                tujuan = os.path.join(self.folder_buku, f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{os.path.basename(p)}")
                try: shutil.copy(p, tujuan); file_path.set(tujuan); lbl_file.config(text=f"✅ {os.path.basename(p)}")
                except Exception as e: messagebox.showerror("Upload Gagal", str(e))
        self.B(top, "📎 Upload File Buku (PDF)", pilih_file, bg="#E0E7FF", fg="#123B73", font=("Arial", 10, "bold"), padx=12, pady=8).pack(pady=(12, 4))
        lbl_file = self.L(top, "Belum ada file", bg="white", font=("Arial", 9), fg="#64748B"); lbl_file.pack()
        def simpan():
            judul = entries["judul"].get().strip()
            if not judul: return messagebox.showwarning("Wajib Isi", "Judul buku harus diisi!")
            data = (self.username, judul, entries["penulis"].get().strip(), status_var.get(), rating_var.get(), entries["catatan"].get().strip(), "", file_path.get(), prog_var.get())
            try:
                with sqlite3.connect(self.db_path) as c: c.execute("INSERT INTO perpustakaan (username, judul, penulis, status, rating, catatan, cover, file_path, progress) VALUES (?,?,?,?,?,?,?,?,?)", data); c.commit()
                messagebox.showinfo("Berhasil", f"Buku '{judul}' berhasil ditambah! 🎉"); top.destroy(); self.tampilkan_buku()
            except Exception as e: messagebox.showerror("Gagal Simpan", str(e))
        self.B(top, "💾 Simpan Buku", simpan, bg="#2563EB", fg="white", font=("Arial", 12, "bold"), padx=20, pady=10).pack(pady=16)
        self.B(top, "Batal", top.destroy, bg="#F1F5F9", fg="#123B73", padx=20, pady=8).pack()