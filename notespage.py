import json, sqlite3, tkinter as tk, os
from tkinter import messagebox, ttk
from datetime import datetime

class NotesPage(tk.Frame):
    WARNA_KARTU = ["#FFF3C4", "#D9FBE7", "#DCEAFE", "#FBE3F2"]
    FORMAT_TAG = ("bold", "italic", "underline", "strikethrough", "highlight")
    MARKER = "__NOTES_RICH_V1__"
    WARNA_KAT = {"Kuliah": "#DCEAFE", "Tugas": "#FFE8CC", "Ide": "#E9D5FF", "Pribadi": "#D9FBE7"}

    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg="#EEF3FA")
        self.username, self.on_back, self.note_id = username, on_back, None
        self.buat_tabel(); self.buat_tampilan(); self.tampilkan_catatan()

    def koneksi_database(self):
        return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db"))

    def buat_tabel(self):
        c = self.koneksi_database()
        c.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, judul TEXT, isi TEXT)")
        ada = [r[1] for r in c.execute("PRAGMA table_info(notes)")]
        for kol, tipe in [("kategori", "TEXT DEFAULT 'Pribadi'"), ("pin", "INTEGER DEFAULT 0"), ("tanggal", "TEXT DEFAULT ''")]:
            if kol not in ada: c.execute(f"ALTER TABLE notes ADD COLUMN {kol} {tipe}")
        c.commit(); c.close()

    def _lbl(self, p, txt, **kw):
        d = dict(font=("Arial", 10), bg="white", fg="#263B63"); d.update(kw)
        return tk.Label(p, text=txt, **d)

    def _btn(self, p, txt, cmd, bg, fg="white", **kw):
        return tk.Button(p, text=txt, command=cmd, bg=bg, fg=fg, relief="flat", cursor="hand2", padx=14, pady=6, **kw)

    def buat_tampilan(self):
        top = tk.Frame(self, bg="#28558F"); top.pack(fill="x")
        tk.Label(top, text="My Notes", font=("Arial", 16, "bold"), bg="#28558F", fg="white").pack(side="left")
        if self.on_back: self._btn(top, "← Kembali", self.kembali, "white", "#28558F").pack(side="right")
        tk.Label(self, text="Catat ide, tugas, dan materi perkuliahanmu.", font=("Arial", 10), bg="#FCFCFC", fg="#777").pack(anchor="w", padx=10, pady=(12, 10))
        bar = tk.Frame(self, bg="#FCFCFC"); bar.pack(fill="x", padx=10)
        self.kata_pencarian = tk.StringVar(); self.kata_pencarian.trace_add("write", self._saat_pencarian)
        ttk.Entry(bar, textvariable=self.kata_pencarian, font=("Arial", 10)).pack(side="left", fill="x", expand=True, ipady=7)
        self._btn(bar, "+ Tambah", self.catatan_baru, "#2864F0").pack(side="left", padx=(8, 0))
        tk.Label(self, text="Semua Catatan", font=("Arial", 12, "bold"), bg="#FCFCFC", fg="#222").pack(anchor="w", padx=10, pady=(16, 8))
        self.panel_editor = tk.Frame(self, bg="white", padx=14, pady=12, highlightthickness=1, highlightbackground="#E1E5EB")
        self._lbl(self.panel_editor, "Judul catatan", font=("Arial", 10, "bold")).pack(anchor="w")
        self.input_judul = ttk.Entry(self.panel_editor, font=("Arial", 11)); self.input_judul.pack(fill="x", pady=(5, 10))
        extra = tk.Frame(self.panel_editor, bg="white"); extra.pack(fill="x", pady=(0, 8))
        self.var_kategori = tk.StringVar(value="Pribadi"); self.var_pin = tk.BooleanVar(value=False)
        self._lbl(extra, "Kategori:", font=("Arial", 9, "bold")).pack(side="left")
        ttk.Combobox(extra, textvariable=self.var_kategori, values=list(self.WARNA_KAT), width=12, state="readonly").pack(side="left", padx=5)
        tk.Checkbutton(extra, text="📌 Pin catatan ini", variable=self.var_pin, bg="white", font=("Arial", 9, "bold")).pack(side="left", padx=15)
        tb = tk.Frame(self.panel_editor, bg="white"); tb.pack(fill="x", pady=(0, 6))
        for lbl, tag, f in [("B", "bold", ("Arial", 10, "bold")), ("I", "italic", ("Arial", 10, "italic")), ("U", "underline", ("Arial", 10, "underline")), ("S", "strikethrough", ("Arial", 10, "overstrike")), ("Stabilo", "highlight", ("Arial", 9, "bold"))]:
            tk.Button(tb, text=lbl, command=lambda t=tag: self.format_teks(t), font=f, bg="white", fg="#263B63", relief="solid", borderwidth=1, cursor="hand2", padx=9, pady=3).pack(side="left", padx=(0, 5))
        self.input_isi = tk.Text(self.panel_editor, wrap="word", font=("Arial", 11), height=8, relief="solid", borderwidth=1); self.input_isi.pack(fill="both", expand=True, pady=(0, 10))
        self.input_isi.tag_config("bold", font=("Arial", 11, "bold")); self.input_isi.tag_config("italic", font=("Arial", 11, "italic"))
        self.input_isi.tag_config("underline", underline=True); self.input_isi.tag_config("strikethrough", overstrike=True); self.input_isi.tag_config("highlight", background="#FFF176")
        be = tk.Frame(self.panel_editor, bg="white"); be.pack(fill="x")
        self._btn(be, "Simpan", self.simpan_catatan, "#16A34A").pack(side="left")
        self._btn(be, "Hapus", self.hapus_catatan, "#DC2626").pack(side="left", padx=8)
        self._btn(be, "Tutup", self.tutup_editor, "#E5E7EB", "#333").pack(side="right")
        area = tk.Frame(self, bg="#FCFCFC"); area.pack(fill="both", expand=True, padx=10, pady=(0, 10)); self.area_daftar = area
        self.canvas = tk.Canvas(area, bg="#FCFCFC", highlightthickness=0)
        sb = ttk.Scrollbar(area, orient="vertical", command=self.canvas.yview); self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); self.canvas.pack(side="left", fill="both", expand=True)
        self.konten_kartu = tk.Frame(self.canvas, bg="#FCFCFC")
        self.window_kartu = self.canvas.create_window((0, 0), window=self.konten_kartu, anchor="nw")
        self.konten_kartu.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.window_kartu, width=e.width))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units") if self.winfo_exists() else None)

    def _saat_pencarian(self, *_a): self.tampilkan_catatan()
    def _decode_isi(self, isi):
        if isi.startswith(self.MARKER):
            try: return json.loads(isi[len(self.MARKER):]).get("text", "")
            except Exception: pass
        return isi

    def _encode_isi(self):
        teks = self.input_isi.get("1.0", "end-1c"); tags = {}
        for tag in self.FORMAT_TAG:
            r = self.input_isi.tag_ranges(tag); p = []
            for i in range(0, len(r), 2): p.append([len(self.input_isi.get("1.0", r[i])), len(self.input_isi.get("1.0", r[i+1]))])
            if p: tags[tag] = p
        return self.MARKER + json.dumps({"text": teks, "tags": tags}, ensure_ascii=False)

    def _isi_editor(self, isi):
        teks, tags = isi, {}
        if isi.startswith(self.MARKER):
            try: d = json.loads(isi[len(self.MARKER):]); teks, tags = d.get("text", ""), d.get("tags", {})
            except Exception: teks = isi
        self.input_isi.delete("1.0", tk.END); self.input_isi.insert("1.0", teks)
        for tag, p in tags.items():
            if tag in self.FORMAT_TAG:
                for a, b in p: self.input_isi.tag_add(tag, f"1.0 + {a} chars", f"1.0 + {b} chars")

    def tampilkan_catatan(self):
        for w in self.konten_kartu.winfo_children(): w.destroy()
        kata = self.kata_pencarian.get().strip(); c = self.koneksi_database()
        q = "SELECT id, judul, isi, kategori, pin, tanggal FROM notes WHERE username = ? ORDER BY pin DESC, id DESC"
        rows = c.execute(q.replace("ORDER", "AND (judul LIKE ? OR isi LIKE ?) ORDER") if kata else q, (self.username, f"%{kata}%", f"%{kata}%") if kata else (self.username,)).fetchall()
        c.close()
        if not rows:
            tk.Label(self.konten_kartu, text="Catatan tidak ditemukan." if kata else "Belum ada catatan. Tekan + Tambah.", font=("Arial", 10), bg="#FCFCFC", fg="#777").grid(row=0, column=0, sticky="w", pady=8); return
        for kol in range(2): self.konten_kartu.grid_columnconfigure(kol, weight=1)
        for i, (nid, judul, isi, kat, pin, tgl) in enumerate(rows):
            self._buat_kartu(nid, judul, self._decode_isi(isi), i // 2, i % 2, self.WARNA_KARTU[i % 4], kat or "Pribadi", pin or 0, tgl or "")

    def _buat_kartu(self, nid, judul, isi, baris, kolom, warna, kategori="Pribadi", pin=0, tanggal=""):
        warna = self.WARNA_KAT.get(kategori, warna)
        k = tk.Frame(self.konten_kartu, bg=warna, padx=12, pady=12, cursor="hand2", highlightthickness=1, highlightbackground="white")
        k.grid(row=baris, column=kolom, sticky="nsew", padx=(0, 8) if kolom == 0 else 0, pady=(0, 8))
        ring = " ".join(isi.split()); ring = ring[:62] + "..." if len(ring) > 65 else ring
        lj = tk.Label(k, text=f"{'📌 ' if pin else ''}{judul}", font=("Arial", 11, "bold"), bg=warna, anchor="w"); lj.pack(fill="x", pady=(0, 6))
        lr = tk.Label(k, text=ring, font=("Arial", 9), bg=warna, fg="#566171", anchor="w", wraplength=250, justify="left"); lr.pack(fill="x", pady=(0, 8))
        lk = tk.Label(k, text=f"{kategori}  •  {tanggal}", font=("Arial", 8, "bold"), bg=warna, fg="#667085", anchor="w"); lk.pack(fill="x")
        for w in (k, lj, lr, lk): w.bind("<Button-1>", lambda e, nid=nid: self.buka_catatan(nid))

    def _tampilkan_editor(self):
        if not self.panel_editor.winfo_manager(): self.panel_editor.pack(fill="x", padx=10, pady=(0, 10), before=self.area_daftar)

    def catatan_baru(self):
        self.note_id = None; self.input_judul.delete(0, tk.END); self._isi_editor("")
        self.var_kategori.set("Pribadi"); self.var_pin.set(False); self._tampilkan_editor(); self.input_judul.focus_set()

    def buka_catatan(self, nid):
        c = self.koneksi_database()
        row = c.execute("SELECT judul, isi, kategori, pin FROM notes WHERE id = ? AND username = ?", (nid, self.username)).fetchone(); c.close()
        if row:
            self.note_id = nid; self.input_judul.delete(0, tk.END); self.input_judul.insert(0, row[0]); self._isi_editor(row[1])
            self.var_kategori.set(row[2] or "Pribadi"); self.var_pin.set(bool(row[3])); self._tampilkan_editor(); self.input_judul.focus_set()

    def format_teks(self, nama):
        try: a, b = self.input_isi.index("sel.first"), self.input_isi.index("sel.last")
        except tk.TclError: return messagebox.showinfo("Pilih teks", "Sorot teks yang ingin diformat dulu.", parent=self)
        self.input_isi.tag_remove(nama, a, b) if nama in self.input_isi.tag_names(a) else self.input_isi.tag_add(nama, a, b)
        self.input_isi.focus_set()

    def simpan_catatan(self):
        judul, isi = self.input_judul.get().strip(), self._encode_isi()
        if not judul: return messagebox.showwarning("Judul kosong", "Isi judul catatan dulu.", parent=self)
        kat, pin, tgl = self.var_kategori.get() or "Pribadi", 1 if self.var_pin.get() else 0, datetime.now().strftime("%d %b %Y")
        c = self.koneksi_database()
        try:
            if self.note_id is None: self.note_id = c.execute("INSERT INTO notes (username, judul, isi, kategori, pin, tanggal) VALUES (?,?,?,?,?,?)", (self.username, judul, isi, kat, pin, tgl)).lastrowid
            else: c.execute("UPDATE notes SET judul=?, isi=?, kategori=?, pin=?, tanggal=? WHERE id=? AND username=?", (judul, isi, kat, pin, tgl, self.note_id, self.username))
            c.commit()
        except Exception as e:
            c.rollback()
            if self.note_id is None: self.note_id = c.execute("INSERT INTO notes (username, judul, isi) VALUES (?,?,?)", (self.username, judul, isi)).lastrowid
            else: c.execute("UPDATE notes SET judul=?, isi=? WHERE id=? AND username=?", (judul, isi, self.note_id, self.username))
            c.commit()
        c.close(); self.tampilkan_catatan(); messagebox.showinfo("Berhasil", "Catatan berhasil disimpan.", parent=self)

    def hapus_catatan(self):
        if self.note_id is None: return messagebox.showinfo("Pilih catatan", "Pilih catatan dulu.", parent=self)
        if not messagebox.askyesno("Konfirmasi", "Hapus catatan ini?", parent=self): return
        c = self.koneksi_database(); c.execute("DELETE FROM notes WHERE id=? AND username=?", (self.note_id, self.username)); c.commit(); c.close()
        self.note_id = None; self.tutup_editor(); self.tampilkan_catatan()

    def tutup_editor(self): self.panel_editor.pack_forget(); self.note_id = None
    def kembali(self): self.on_back() if self.on_back else self.destroy()