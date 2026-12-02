import json
import sqlite3
import tkinter as tk
from tkinter import messagebox,ttk
import os

class NotesPage(tk.Frame):
    WARNA_KARTU = ["#FFF3C4", "#D9FBE7", "#DCEAFE", "#FBE3F2"]
    FORMAT_TAG = ("bold", "italic", "underline", "strikethrough", "highlight")
    FORMAT_MARKER = "__NOTES_RICH_V1__"

    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg="#FCFCFC")
        self.username = username
        self.on_back = on_back
        self.catatan_ids = []
        self.note_id = None

        self.buat_tabel()
        self.buat_tampilan()
        self.tampilkan_catatan()

    def koneksi_database(self):
        lokasi_db = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "database.db",
        )
        return sqlite3.connect(lokasi_db)

    def buat_tabel(self):
        conn = self.koneksi_database()
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                judul TEXT NOT NULL,
                isi TEXT NOT NULL
            )
            """
        )
        conn.commit()
        conn.close()

    def buat_tampilan(self):
        bagian_atas = tk.Frame(self, bg="#FCFCFC")
        bagian_atas.pack(fill="x", padx=10, pady=(8, 0))

        tk.Label(
            bagian_atas,
            text="My Notes",
            font=("Arial", 16, "bold"),
            bg="#FCFCFC",
            fg="#333333",
        ).pack(side="left")

        if self.on_back:
            tk.Button(
                bagian_atas,
                text="← Kembali",
                command=self.kembali,
                bg="#FCFCFC",
                fg="#555555",
                relief="flat",
                cursor="hand2",
            ).pack(side="right")

        tk.Label(
            self,
            text="Catat ide, tugas, dan materi perkuliahanmu.",
            font=("Arial", 10),
            bg="#FCFCFC",
            fg="#777777",
        ).pack(anchor="w", padx=10, pady=(12, 10))

        baris_pencarian = tk.Frame(self, bg="#FCFCFC")
        baris_pencarian.pack(fill="x", padx=10)

        self.kata_pencarian = tk.StringVar()
        self.kata_pencarian.trace_add("write", self._saat_pencarian)

        self.input_pencarian = ttk.Entry(
            baris_pencarian,
            textvariable=self.kata_pencarian,
            font=("Arial", 10),
        )
        self.input_pencarian.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=7,
        )

        tk.Button(
            baris_pencarian,
            text="+ Tambah",
            command=self.catatan_baru,
            bg="#2864F0",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8,
        ).pack(side="left", padx=(8, 0))

        tk.Label(
            self,
            text="Semua Catatan",
            font=("Arial", 12, "bold"),
            bg="#FCFCFC",
            fg="#222222",
        ).pack(anchor="w", padx=10, pady=(16, 8))

        # Editor berada di halaman yang sama; tidak memakai jendela popup.
        self.panel_editor = tk.Frame(
            self,
            bg="white",
            padx=14,
            pady=12,
            highlightthickness=1,
            highlightbackground="#E1E5EB",
        )

        tk.Label(
            self.panel_editor,
            text="Judul catatan",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#263B63",
        ).pack(anchor="w")

        self.input_judul = ttk.Entry(
            self.panel_editor,
            font=("Arial", 11),
        )
        self.input_judul.pack(fill="x", pady=(5, 10))

        toolbar = tk.Frame(self.panel_editor, bg="white")
        toolbar.pack(fill="x", pady=(0, 6))

        tombol_format = [
            ("B", "bold", ("Arial", 10, "bold")),
            ("I", "italic", ("Arial", 10, "italic")),
            ("U", "underline", ("Arial", 10, "underline")),
            ("S", "strikethrough", ("Arial", 10, "overstrike")),
            ("Stabilo", "highlight", ("Arial", 9, "bold")),
        ]

        for label, tag, font in tombol_format:
            tk.Button(
                toolbar,
                text=label,
                command=lambda nama_tag=tag: self.format_teks(nama_tag),
                font=font,
                bg="white",
                fg="#263B63",
                relief="solid",
                borderwidth=1,
                cursor="hand2",
                padx=9,
                pady=3,
            ).pack(side="left", padx=(0, 5))

        self.input_isi = tk.Text(
            self.panel_editor,
            wrap="word",
            font=("Arial", 11),
            height=8,
            relief="solid",
            borderwidth=1,
        )
        self.input_isi.pack(fill="both", expand=True, pady=(0, 10))

        self.input_isi.tag_config(
            "bold",
            font=("Arial", 11, "bold"),
        )
        self.input_isi.tag_config(
            "italic",
            font=("Arial", 11, "italic"),
        )
        self.input_isi.tag_config(
            "underline",
            underline=True,
        )
        self.input_isi.tag_config(
            "strikethrough",
            overstrike=True,
        )
        self.input_isi.tag_config(
            "highlight",
            background="#FFF176",
        )

        tombol_editor = tk.Frame(self.panel_editor, bg="white")
        tombol_editor.pack(fill="x")

        tk.Button(
            tombol_editor,
            text="Simpan",
            command=self.simpan_catatan,
            bg="#16A34A",
            fg="white",
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=7,
        ).pack(side="left")

        tk.Button(
            tombol_editor,
            text="Hapus",
            command=self.hapus_catatan,
            bg="#DC2626",
            fg="white",
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=7,
        ).pack(side="left", padx=8)

        tk.Button(
            tombol_editor,
            text="Tutup",
            command=self.tutup_editor,
            bg="#E5E7EB",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=7,
        ).pack(side="right")

        area_daftar = tk.Frame(self, bg="#FCFCFC")
        area_daftar.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.area_daftar = area_daftar

        self.canvas = tk.Canvas(
            area_daftar,
            bg="#FCFCFC",
            highlightthickness=0,
        )
        scrollbar = ttk.Scrollbar(
            area_daftar,
            orient="vertical",
            command=self.canvas.yview,
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.konten_kartu = tk.Frame(self.canvas, bg="#FCFCFC")
        self.window_kartu = self.canvas.create_window(
            (0, 0),
            window=self.konten_kartu,
            anchor="nw",
        )

        self.konten_kartu.bind(
            "<Configure>",
            lambda _event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            ),
        )
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(
                self.window_kartu,
                width=event.width,
            ),
        )
        self.canvas.bind_all("<MouseWheel>", self._gulir_mouse)

    def _gulir_mouse(self, event):
        if self.winfo_exists():
            self.canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units",
            )

    def _saat_pencarian(self, *_args):
        self.tampilkan_catatan()

    def _decode_isi(self, isi):
        """Membaca catatan berformat; teks lama tetap didukung."""
        if isi.startswith(self.FORMAT_MARKER):
            try:
                data = json.loads(isi[len(self.FORMAT_MARKER):])
                return data.get("text", "")
            except (json.JSONDecodeError, TypeError):
                pass
        return isi

    def _encode_isi(self):
        """Menyimpan teks beserta rentang formatnya."""
        teks = self.input_isi.get("1.0", "end-1c")
        tag_ranges = {}

        for tag in self.FORMAT_TAG:
            rentang = self.input_isi.tag_ranges(tag)
            pasangan = []

            for index in range(0, len(rentang), 2):
                awal, akhir = rentang[index:index + 2]
                offset_awal = len(self.input_isi.get("1.0", awal))
                offset_akhir = len(self.input_isi.get("1.0", akhir))
                pasangan.append([offset_awal, offset_akhir])

            if pasangan:
                tag_ranges[tag] = pasangan

        data = {
            "text": teks,
            "tags": tag_ranges,
        }
        return self.FORMAT_MARKER + json.dumps(data, ensure_ascii=False)

    def _isi_editor(self, isi):
        teks = isi
        tag_ranges = {}

        if isi.startswith(self.FORMAT_MARKER):
            try:
                data = json.loads(isi[len(self.FORMAT_MARKER):])
                teks = data.get("text", "")
                tag_ranges = data.get("tags", {})
            except (json.JSONDecodeError, TypeError):
                teks = isi

        self.input_isi.delete("1.0", tk.END)
        self.input_isi.insert("1.0", teks)

        for tag, pasangan in tag_ranges.items():
            if tag not in self.FORMAT_TAG:
                continue

            for offset_awal, offset_akhir in pasangan:
                awal = f"1.0 + {offset_awal} chars"
                akhir = f"1.0 + {offset_akhir} chars"
                self.input_isi.tag_add(tag, awal, akhir)

    def tampilkan_catatan(self):
        for widget in self.konten_kartu.winfo_children():
            widget.destroy()

        kata = self.kata_pencarian.get().strip()

        conn = self.koneksi_database()
        if kata:
            rows = conn.execute(
                """
                SELECT id, judul, isi
                FROM notes
                WHERE username = ?
                  AND (judul LIKE ? OR isi LIKE ?)
                ORDER BY id DESC
                """,
                (self.username, f"%{kata}%", f"%{kata}%"),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, judul, isi
                FROM notes
                WHERE username = ?
                ORDER BY id DESC
                """,
                (self.username,),
            ).fetchall()
        conn.close()

        self.catatan_ids = [row[0] for row in rows]

        if not rows:
            teks = (
                "Catatan tidak ditemukan."
                if kata
                else "Belum ada catatan. Tekan + Tambah untuk membuat catatan."
            )
            tk.Label(
                self.konten_kartu,
                text=teks,
                font=("Arial", 10),
                bg="#FCFCFC",
                fg="#777777",
                wraplength=500,
                justify="left",
            ).grid(row=0, column=0, sticky="w", pady=8)
            return

        for kolom in range(2):
            self.konten_kartu.grid_columnconfigure(kolom, weight=1)

        for index, (note_id, judul, isi) in enumerate(rows):
            self._buat_kartu(
                note_id=note_id,
                judul=judul,
                isi=self._decode_isi(isi),
                baris=index // 2,
                kolom=index % 2,
                warna=self.WARNA_KARTU[index % len(self.WARNA_KARTU)],
            )

    def _buat_kartu(self, note_id, judul, isi, baris, kolom, warna):
        kartu = tk.Frame(
            self.konten_kartu,
            bg=warna,
            padx=12,
            pady=12,
            cursor="hand2",
        )
        kartu.grid(
            row=baris,
            column=kolom,
            sticky="nsew",
            padx=(0, 8) if kolom == 0 else (0, 0),
            pady=(0, 8),
        )

        ringkasan = " ".join(isi.split())
        if len(ringkasan) > 65:
            ringkasan = ringkasan[:62] + "..."

        label_judul = tk.Label(
            kartu,
            text=judul,
            font=("Arial", 11, "bold"),
            bg=warna,
            fg="#202020",
            anchor="w",
        )
        label_judul.pack(fill="x", pady=(0, 10))

        label_ringkasan = tk.Label(
            kartu,
            text=ringkasan,
            font=("Arial", 9),
            bg=warna,
            fg="#566171",
            anchor="w",
        )
        label_ringkasan.pack(fill="x", pady=(0, 6))

        label_kategori = tk.Label(
            kartu,
            text="Catatan pribadi",
            font=("Arial", 8),
            bg=warna,
            fg="#667085",
            anchor="w",
        )
        label_kategori.pack(fill="x")

        for widget in (kartu, label_judul, label_ringkasan, label_kategori):
            widget.bind(
                "<Button-1>",
                lambda _event, identitas=note_id: self.buka_catatan(
                    identitas
                ),
            )

    def _tampilkan_editor(self):
        if not self.panel_editor.winfo_manager():
            self.panel_editor.pack(
                fill="x",
                padx=10,
                pady=(0, 10),
                before=self.area_daftar,
            )

    def catatan_baru(self):
        self.note_id = None
        self.input_judul.delete(0, tk.END)
        self._isi_editor("")
        self._tampilkan_editor()
        self.input_judul.focus_set()

    def buka_catatan(self, note_id):
        conn = self.koneksi_database()
        row = conn.execute(
            """
            SELECT judul, isi
            FROM notes
            WHERE id = ? AND username = ?
            """,
            (note_id, self.username),
        ).fetchone()
        conn.close()

        if row:
            self.note_id = note_id
            self.input_judul.delete(0, tk.END)
            self.input_judul.insert(0, row[0])
            self._isi_editor(row[1])
            self._tampilkan_editor()
            self.input_judul.focus_set()

    def format_teks(self, nama_format):
        try:
            awal = self.input_isi.index("sel.first")
            akhir = self.input_isi.index("sel.last")
        except tk.TclError:
            messagebox.showinfo(
                "Pilih teks",
                "Sorot teks yang ingin diformat terlebih dahulu.",
                parent=self,
            )
            return

        if nama_format in self.input_isi.tag_names(awal):
            self.input_isi.tag_remove(nama_format, awal, akhir)
        else:
            self.input_isi.tag_add(nama_format, awal, akhir)

        self.input_isi.focus_set()

    def simpan_catatan(self):
        judul = self.input_judul.get().strip()
        isi = self._encode_isi()

        if not judul:
            messagebox.showwarning(
                "Judul kosong",
                "Isi judul catatan terlebih dahulu.",
                parent=self,
            )
            return

        conn = self.koneksi_database()

        if self.note_id is None:
            cursor = conn.execute(
                """
                INSERT INTO notes (username, judul, isi)
                VALUES (?, ?, ?)
                """,
                (self.username, judul, isi),
            )
            self.note_id = cursor.lastrowid
        else:
            conn.execute(
                """
                UPDATE notes
                SET judul = ?, isi = ?
                WHERE id = ? AND username = ?
                """,
                (judul, isi, self.note_id, self.username),
            )

        conn.commit()
        conn.close()
        self.tampilkan_catatan()

        messagebox.showinfo(
            "Berhasil",
            "Catatan berhasil disimpan.",
            parent=self,
        )

    def hapus_catatan(self):
        if self.note_id is None:
            messagebox.showinfo(
                "Pilih catatan",
                "Pilih catatan yang ingin dihapus terlebih dahulu.",
                parent=self,
            )
            return

        if not messagebox.askyesno(
            "Konfirmasi",
            "Hapus catatan ini?",
            parent=self,
        ):
            return

        conn = self.koneksi_database()
        conn.execute(
            "DELETE FROM notes WHERE id = ? AND username = ?",
            (self.note_id, self.username),
        )
        conn.commit()
        conn.close()

        self.note_id = None
        self.tutup_editor()
        self.tampilkan_catatan()

    def tutup_editor(self):
        self.panel_editor.pack_forget()
        self.note_id = None

    def kembali(self):
        if self.on_back:
            self.on_back()
        else:
            self.destroy()
