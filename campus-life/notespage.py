import json, sqlite3, tkinter as tk, os
from tkinter import messagebox, ttk
from datetime import datetime

class NotesPage(tk.Frame):
    # Warna per kategori - ini yang bikin kartu keliatan beda-beda
    WARNA_KAT = {"Kuliah": "#DCEAFE", "Tugas": "#FFE8CC", "Ide": "#E9D5FF", "Pribadi": "#D9FBE7"}
    FORMAT_TAG = ("bold", "italic", "underline", "strikethrough", "highlight")
    MARKER = "__NOTES_RICH_V1__"

    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg="#EEF3FA")
        self.username, self.on_back, self.note_id = username, on_back, None
        self.buat_tabel(); self.buat_tampilan(); self.tampilkan()

    def db(self): return sqlite3.connect(os.path.join(os.path.dirname(__file__), "database.db"))

    def buat_tabel(self):
        c = self.db()
        c.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, judul TEXT, isi TEXT)")
        ada = [r[1] for r in c.execute("PRAGMA table_info(notes)")]
        for kol, tipe in [("kategori", "TEXT DEFAULT 'Pribadi'"), ("pin", "INTEGER DEFAULT 0"), ("tanggal", "TEXT DEFAULT ''")]:
            if kol not in ada: c.execute(f"ALTER TABLE notes ADD COLUMN {kol} {tipe}")
        c.commit(); c.close()

    def L(self, p, t="", **kw):
        d = dict(font=("Arial", 10), bg="white", fg="#263B63"); d.update(kw); return tk.Label(p, text=t, **d)
    def B(self, p, t="", cmd=None, bg="#2864F0", fg="white", **kw):
        return tk.Button(p, text=t, command=cmd, bg=bg, fg=fg, relief="flat", cursor="hand2", padx=14, pady=6, **kw)

    def buat_tampilan(self):
        # Header
        top = tk.Frame(self, bg="#28558F"); top.pack(fill="x", padx=0, pady=0)
        tk.Label(top, text="📝  My Notes", font=("Arial", 16, "bold"), bg="#28558F", fg="white").pack(side="left", padx=14, pady=12)
        if self.on_back: self.B(top, "← Kembali", self.kembali, "white", "#28558F").pack(side="right", padx=14)
        tk.Label(self, text="✨ Catat ide, tugas, dan materi perkuliahanmu.", font=("Arial", 10), bg="#EEF3FA", fg="#777").pack(anchor="w", padx=14, pady=(12, 8))

        # Search + Tambah
        bar = tk.Frame(self, bg="#EEF3FA"); bar.pack(fill="x", padx=14)
        self.cari = tk.StringVar(); self.cari.trace_add("write", lambda *_: self.tampilkan())
        e_cari = ttk.Entry(bar, textvariable=self.cari, font=("Arial", 10)); e_cari.pack(side="left", fill="x", expand=True, ipady=7)
        e_cari.insert(0, "🔍  Cari catatan..."); e_cari.bind("<FocusIn>", lambda _: e_cari.delete(0, tk.END) if e_cari.get().startswith("🔍") else None)
        self.B(bar, "＋ Tambah", self.baru, "#FF8A00").pack(side="left", padx=(8, 0))
        tk.Label(self, text="Semua Catatan", font=("Arial", 12, "bold"), bg="#EEF3FA", fg="#222").pack(anchor="w", padx=14, pady=(14, 8))

        # Editor
        self.editor = tk.Frame(self, bg="white", padx=14, pady=12, highlightthickness=1, highlightbackground="#E1E5EB")
        self.L(self.editor, "Judul catatan", font=("Arial", 10, "bold")).pack(anchor="w")
        self.e_judul = ttk.Entry(self.editor, font=("Arial", 11)); self.e_judul.pack(fill="x", pady=(5, 10))
        extra = tk.Frame(self.editor, bg="white"); extra.pack(fill="x", pady=(0, 8))
        self.var_kat = tk.StringVar(value="Pribadi"); self.var_pin = tk.BooleanVar()
        self.L(extra, "Kategori:", font=("Arial", 9, "bold")).pack(side="left")
        ttk.Combobox(extra, textvariable=self.var_kat, values=list(self.WARNA_KAT), width=12, state="readonly").pack(side="left", padx=5)
        tk.Checkbutton(extra, text="📌 Pin catatan ini", variable=self.var_pin, bg="white", font=("Arial", 9, "bold")).pack(side="left", padx=15)
        self.lbl_hitung = self.L(extra, "0 karakter", font=("Arial", 9), fg="#999"); self.lbl_hitung.pack(side="right")
        tb = tk.Frame(self.editor, bg="white"); tb.pack(fill="x", pady=(0, 6))
        for lbl, tag, f in [("𝐁", "bold", ("Arial", 10, "bold")), ("𝐼", "italic", ("Arial", 10, "italic")), ("U̲", "underline", ("Arial", 10, "underline")), ("S̶", "strikethrough", ("Arial", 10, "overstrike")), ("🖍️ Stabilo", "highlight", ("Arial", 9, "bold"))]:
            tk.Button(tb, text=lbl, command=lambda t=tag: self.format(t), font=f, bg="#F1F5F9", fg="#263B63", relief="flat", cursor="hand2", padx=10, pady=4).pack(side="left", padx=(0, 5))
        self.e_isi = tk.Text(self.editor, wrap="word", font=("Arial", 11), height=8, relief="solid", borderwidth=1); self.e_isi.pack(fill="both", expand=True, pady=(0, 10))
        self.e_isi.bind("<KeyRelease>", lambda _: self.lbl_hitung.config(text=f"{len(self.e_isi.get('1.0', 'end-1c'))} karakter"))
        for tag, cfg in [("bold", {"font": ("Arial", 11, "bold")}), ("italic", {"font": ("Arial", 11, "italic")}), ("underline", {"underline": True}), ("strikethrough", {"overstrike": True}), ("highlight", {"background": "#FFF176"})]:
            self.e_isi.tag_config(tag, **cfg)
        be = tk.Frame(self.editor, bg="white"); be.pack(fill="x")
        self.B(be, "💾 Simpan", self.simpan, "#16A34A").pack(side="left")
        self.B(be, "🗑️ Hapus", self.hapus, "#DC2626").pack(side="left", padx=8)
        self.B(be, "Tutup", self.tutup, "#E5E7EB", "#333").pack(side="right")

        # Daftar kartu + scroll
        self.area = tk.Frame(self, bg="#EEF3FA"); self.area.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self.canvas = tk.Canvas(self.area, bg="#EEF3FA", highlightthickness=0)
        sb = ttk.Scrollbar(self.area, orient="vertical", command=self.canvas.yview); self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); self.canvas.pack(side="left", fill="both", expand=True)
        self.konten = tk.Frame(self.canvas, bg="#EEF3FA"); self.win = self.canvas.create_window((0, 0), window=self.konten, anchor="nw")
        self.konten.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda _: self.canvas.itemconfigure(self.win, width=_.width))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-e.delta / 120), "units") if self.winfo_exists() else None)

    # ===== Encode / Decode rich text (bold, dll disimpan jadi JSON) =====
    def _decode(self, isi):
        if isi.startswith(self.MARKER):
            try: return json.loads(isi[len(self.MARKER):]).get("text", "")
            except: pass
        return isi
    def _encode(self):
        teks = self.e_isi.get("1.0", "end-1c"); tags = {}
        for tag in self.FORMAT_TAG:
            r = self.e_isi.tag_ranges(tag); p = [[len(self.e_isi.get("1.0", r[i])), len(self.e_isi.get("1.0", r[i+1]))] for i in range(0, len(r), 2)]
            if p: tags[tag] = p
        return self.MARKER + json.dumps({"text": teks, "tags": tags}, ensure_ascii=False)
    def _isi_editor(self, isi):
        teks, tags = isi, {}
        if isi.startswith(self.MARKER):
            try: d = json.loads(isi[len(self.MARKER):]); teks, tags = d.get("text", ""), d.get("tags", {})
            except: teks = isi
        self.e_isi.delete("1.0", tk.END); self.e_isi.insert("1.0", teks)
        for tag, p in tags.items():
            for a, b in p: self.e_isi.tag_add(tag, f"1.0 + {a} chars", f"1.0 + {b} chars")
        self.lbl_hitung.config(text=f"{len(teks)} karakter")

    def tampilkan(self):
        for w in self.konten.winfo_children(): w.destroy()
        kata = self.cari.get().strip()
        if kata.startswith("🔍"): kata = ""
        c = self.db()
        q = "SELECT id, judul, isi, kategori, pin, tanggal FROM notes WHERE username=? ORDER BY pin DESC, id DESC"
        args = (self.username,) if not kata else (self.username, f"%{kata}%", f"%{kata}%")
        if kata: q = q.replace("ORDER", "AND (judul LIKE ? OR isi LIKE ?) ORDER")
        rows = c.execute(q, args).fetchall(); c.close()
        if not rows:
            tk.Label(self.konten, text="🔍 Catatan tidak ditemukan." if kata else "📝 Belum ada catatan. Tekan + Tambah!", font=("Arial", 11), bg="#EEF3FA", fg="#777").grid(row=0, column=0, pady=20); return
        for kol in range(2): self.konten.grid_columnconfigure(kol, weight=1)
        for i, (nid, judul, isi, kat, pin, tgl) in enumerate(rows):
            self._kartu(nid, judul, self._decode(isi), i // 2, i % 2, kat or "Pribadi", pin or 0, tgl or "")

    def _kartu(self, nid, judul, isi, baris, kolom, kat, pin, tgl):
        warna = self.WARNA_KAT.get(kat, "#D9FBE7")
        # Warna hover - dikit lebih gelap biar keliatan hidup
        hover = {"#DCEAFE": "#BFDBFE", "#FFE8CC": "#FED7AA", "#E9D5FF": "#DDD6FE", "#D9FBE7": "#BBF7D0"}.get(warna, warna)
        k = tk.Frame(self.konten, bg=warna, padx=14, pady=12, cursor="hand2", highlightthickness=1, highlightbackground="white")
        k.grid(row=baris, column=kolom, sticky="nsew", padx=(0, 8) if kolom == 0 else 0, pady=(0, 8))
        ring = " ".join(isi.split()); ring = ring[:60] + "..." if len(ring) > 63 else ring or "— kosong —"
        ikon = {"Kuliah": "📚", "Tugas": "✅", "Ide": "💡", "Pribadi": "📓"}.get(kat, "📓")
        lj = tk.Label(k, text=f"{'📌 ' if pin else ''}{ikon}  {judul}", font=("Arial", 11, "bold"), bg=warna, anchor="w"); lj.pack(fill="x", pady=(0, 6))
        lr = tk.Label(k, text=ring, font=("Arial", 9), bg=warna, fg="#566171", anchor="w", wraplength=250, justify="left"); lr.pack(fill="x", pady=(0, 10))
        lk = tk.Label(k, text=f"{kat}  •  {tgl}  •  {len(isi)} karakter", font=("Arial", 8, "bold"), bg=warna, fg="#667085", anchor="w"); lk.pack(fill="x")
        # Efek hover
        for w in (k, lj, lr, lk):
            w.bind("<Button-1>", lambda _, nid=nid: self.buka(nid))
            w.bind("<Enter>", lambda _, k=k: k.config(bg=hover))
            w.bind("<Leave>", lambda _, k=k: k.config(bg=warna))

    def _show_editor(self):
        if not self.editor.winfo_manager(): self.editor.pack(fill="x", padx=14, pady=(0, 10), before=self.area)

    def baru(self):
        self.note_id = None; self.e_judul.delete(0, tk.END); self._isi_editor("")
        self.var_kat.set("Pribadi"); self.var_pin.set(False); self._show_editor(); self.e_judul.focus_set()

    def buka(self, nid):
        c = self.db(); row = c.execute("SELECT judul, isi, kategori, pin FROM notes WHERE id=? AND username=?", (nid, self.username)).fetchone(); c.close()
        if row:
            self.note_id = nid; self.e_judul.delete(0, tk.END); self.e_judul.insert(0, row[0]); self._isi_editor(row[1])
            self.var_kat.set(row[2] or "Pribadi"); self.var_pin.set(bool(row[3])); self._show_editor(); self.e_judul.focus_set()

    def format(self, nama):
        try: a, b = self.e_isi.index("sel.first"), self.e_isi.index("sel.last")
        except tk.TclError: return messagebox.showinfo("Pilih teks", "Sorot teks yang ingin diformat dulu.", parent=self)
        self.e_isi.tag_remove(nama, a, b) if nama in self.e_isi.tag_names(a) else self.e_isi.tag_add(nama, a, b)
        self.e_isi.focus_set()

    def simpan(self):
        judul = self.e_judul.get().strip()
        if not judul: return messagebox.showwarning("Judul kosong", "Isi judul catatan dulu.", parent=self)
        kat, pin, tgl = self.var_kat.get() or "Pribadi", 1 if self.var_pin.get() else 0, datetime.now().strftime("%d %b %Y")
        c = self.db()
        if self.note_id is None: self.note_id = c.execute("INSERT INTO notes (username, judul, isi, kategori, pin, tanggal) VALUES (?,?,?,?,?,?)", (self.username, judul, self._encode(), kat, pin, tgl)).lastrowid
        else: c.execute("UPDATE notes SET judul=?, isi=?, kategori=?, pin=?, tanggal=? WHERE id=? AND username=?", (judul, self._encode(), kat, pin, tgl, self.note_id, self.username))
        c.commit(); c.close(); self.tampilkan(); messagebox.showinfo("Berhasil", "Catatan berhasil disimpan.", parent=self)

    def hapus(self):
        if self.note_id is None: return messagebox.showinfo("Pilih catatan", "Pilih catatan dulu.", parent=self)
        if not messagebox.askyesno("Konfirmasi", "Hapus catatan ini?", parent=self): return
        c = self.db(); c.execute("DELETE FROM notes WHERE id=? AND username=?", (self.note_id, self.username)); c.commit(); c.close()
        self.note_id = None; self.tutup(); self.tampilkan()

    def tutup(self): self.editor.pack_forget(); self.note_id = None
    def kembali(self): self.on_back() if self.on_back else self.destroy()