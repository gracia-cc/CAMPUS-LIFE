import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from datetime import datetime
import random

def koneksi_database():
    lokasi_db = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "database.db"
    )
    return sqlite3.connect(lokasi_db)

def buat_tabel_finance():
    conn = koneksi_database()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS finance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            tanggal TEXT NOT NULL,
            jenis TEXT NOT NULL,
            kategori TEXT NOT NULL,
            keterangan TEXT,
            jumlah REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()

class FinancePage(tk.Frame):

    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg="#F4F6FA")

        buat_tabel_finance()

        self.master = master
        self.username = username
        self.on_back = on_back

        self.warna_sidebar = "#FFF0E3"
        self.warna_utama = "#2563EB"
        self.warna_background = "#F4F6FA"
        self.warna_teks = "#1E293B"

        self.buat_tampilan()
        self.tampilkan_dashboard()

    def tambah_transaksi(
        self, tanggal, jenis, kategori, keterangan, jumlah
    ):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO finance
            (username, tanggal, jenis, kategori, keterangan, jumlah)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            self.username,
            tanggal,
            jenis,
            kategori,
            keterangan,
            jumlah
        ))

        conn.commit()
        conn.close()

    def ambil_transaksi(self):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, tanggal, jenis, kategori, keterangan, jumlah
            FROM finance
            WHERE username = ?
            ORDER BY id DESC
        """, (self.username,))

        data = cursor.fetchall()
        conn.close()

        return data

    def hapus_data_transaksi(self, transaksi_id):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM finance
            WHERE id = ? AND username = ?
        """, (transaksi_id, self.username))

        conn.commit()
        conn.close()

    def hitung_ringkasan(self):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                SUM(CASE WHEN jenis = 'Pemasukan'
                    THEN jumlah ELSE 0 END),
                SUM(CASE WHEN jenis = 'Pengeluaran'
                    THEN jumlah ELSE 0 END)
            FROM finance
            WHERE username = ?
        """, (self.username,))

        hasil = cursor.fetchone()
        conn.close()

        pemasukan = hasil[0] or 0
        pengeluaran = hasil[1] or 0
        saldo = pemasukan - pengeluaran

        return saldo, pemasukan, pengeluaran

    def laporan_kategori(self):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT kategori, SUM(jumlah)
            FROM finance
            WHERE username = ?
            AND jenis = 'Pengeluaran'
            GROUP BY kategori
            ORDER BY SUM(jumlah) DESC
        """, (self.username,))

        data = cursor.fetchall()
        conn.close()
        return data

    def data_grafik_bulanan(self):
        conn = koneksi_database()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                strftime('%m', tanggal) AS bulan,
                SUM(CASE WHEN jenis = 'Pemasukan'
                    THEN jumlah ELSE 0 END),
                SUM(CASE WHEN jenis = 'Pengeluaran'
                    THEN jumlah ELSE 0 END)
            FROM finance
            WHERE username = ?
            AND strftime('%Y', tanggal) = ?
            GROUP BY bulan
            ORDER BY bulan
        """, (
            self.username,
            datetime.now().strftime("%Y")
        ))

        data = cursor.fetchall()
        conn.close()
        return data

    def format_rupiah(self, angka):
        return "Rp {:,.0f}".format(angka).replace(",", ".")

    def buat_tampilan(self):

        self.sidebar = tk.Frame(
            self,
            bg=self.warna_sidebar,
            width=230
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = tk.Frame(
            self,
            bg=self.warna_background
        )
        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        tk.Label(
            self.sidebar,
            text="CAMPUS LIFE",
            font=("Arial", 20, "bold"),
            bg=self.warna_sidebar,
            fg="#1E293B"
        ).pack(pady=(35, 5))

        tk.Label(
            self.sidebar,
            text="FINANCE TRACKER",
            font=("Arial", 9, "bold"),
            bg=self.warna_sidebar,
            fg="#93C5FD"
        ).pack(pady=(0, 35))

        self.buat_menu("Dashboard", self.tampilkan_dashboard)
        self.buat_menu("Tambah Transaksi", self.dialog_tambah)
        self.buat_menu("Riwayat Transaksi", self.tampilkan_riwayat)
        self.buat_menu("Laporan Keuangan", self.tampilkan_laporan)

        tk.Button(
            self.sidebar,
            text="← Kembali",
            font=("Arial", 11),
            bg="#334155",
            fg="white",
            activebackground="#475569",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.kembali
        ).pack(side="bottom", fill="x", padx=15, pady=25)

    def buat_menu(self, teks, perintah):

        tk.Button(
            self.sidebar,
            text=teks,
            font=("Arial", 11),
            bg=self.warna_sidebar,
            fg="#1E293B",
            activebackground="#334155",
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=25,
            pady=13,
            cursor="hand2",
            command=perintah
        ).pack(fill="x", padx=8, pady=3)

    def bersihkan_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def buat_judul(self, judul, deskripsi):

        tk.Label(
            self.content,
            text=judul,
            font=("Arial", 23, "bold"),
            bg=self.warna_background,
            fg=self.warna_teks
        ).pack(anchor="w", padx=35, pady=(30, 5))

        tk.Label(
            self.content,
            text=deskripsi,
            font=("Arial", 10),
            bg=self.warna_background,
            fg="#64748B"
        ).pack(anchor="w", padx=35, pady=(0, 25))

    def tampilkan_dashboard(self):

        self.bersihkan_content()

        self.buat_judul(
            "Dashboard Keuangan",
            "Pantau kondisi keuangan dan transaksi kamu."
        )

        saldo, pemasukan, pengeluaran = self.hitung_ringkasan()

        frame_card = tk.Frame(
            self.content,
            bg=self.warna_background
        )
        frame_card.pack(fill="x", padx=25)

        self.buat_card(
            frame_card,
            "Total Saldo",
            self.format_rupiah(saldo),
            "#2563EB"
        )

        self.buat_card(
            frame_card,
            "Total Pemasukan",
            self.format_rupiah(pemasukan),
            "#16A34A"
        )

        self.buat_card(
            frame_card,
            "Total Pengeluaran",
            self.format_rupiah(pengeluaran),
            "#DC2626"
        )

        tk.Label(
            self.content,
            text="Transaksi Terbaru",
            font=("Arial", 15, "bold"),
            bg=self.warna_background,
            fg=self.warna_teks
        ).pack(anchor="w", padx=35, pady=(35, 15))

        self.buat_tabel(self.content, expand=False, height=9)
        
        data = self.ambil_transaksi()
        self.isi_tabel(data[:8])

        self.buat_card(
        frame_card, "Total Pengeluaran", self.format_rupiah(pengeluaran),"#DC2626")
                
        self.buat_financial_tip()

    def buat_card(self, parent, judul, nilai, warna):

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        tk.Label(
            card,
            text=judul,
            font=("Arial", 10),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w", padx=20, pady=(20, 8))

        tk.Label(
            card,
            text=nilai,
            font=("Arial", 17, "bold"),
            bg="white",
            fg=warna
        ).pack(anchor="w", padx=20, pady=(0, 20))

    def buat_financial_tip(self):
        tips = [
            (
                "Bijak Mengelola Uang!",
                "Sebelum membeli sesuatu, pikirkan apakah barang tersebut benar-benar kamu butuhkan.",
                "Mulai dari langkah kecil, tujuan besar akan tercapai!",
            ),
            (
                "Sisihkan Uang di Awal",
                "Coba sisihkan sebagian uang saku sebelum menggunakannya untuk kebutuhan lain.",
                "Menabung sedikit demi sedikit tetap berarti.",
            ),
            (
                "Catat Pengeluaranmu",
                "Mencatat transaksi membantu kamu tahu ke mana uangmu pergi.",
                "Catatan kecil, kendali keuangan lebih baik.",
            ),
            (
                "Bedakan Kebutuhan dan Keinginan",
                "Dahulukan kebutuhan penting sebelum membeli sesuatu yang hanya kamu inginkan.",
                "Belanja lebih bijak, hati pun lebih tenang.",
            ),
            (
                "Tetapkan Batas Belanja",
                "Tentukan anggaran untuk tiap kebutuhan agar pengeluaran tetap terkontrol.",
                "Rencana sederhana membantu mencapai tujuan.",
            ),
        ]

        judul_tip, deskripsi_tip, penutup_tip = random.choice(tips)

        banner = tk.Frame(
            self.content,
            bg="#EAF8E8",
            highlightbackground="#D3EBD0",
            highlightthickness=1,
            height=150,
        )
        banner.pack(fill="x", padx=35, pady=(16, 5))
        banner.pack_propagate(False)

        teks = tk.Frame(banner, bg="#EAF8E8")
        teks.pack(side="left", fill="both", expand=True, padx=16, pady=12)

        baris_atas = tk.Frame(teks, bg="#EAF8E8")
        baris_atas.pack(anchor="w")

        tk.Label(
            baris_atas,
            text="Financial Tips",
            bg="#EAF8E8",
            fg="#315B38",
            font=("Arial", 9, "bold"),
        ).pack(side="left")

        tk.Label(
            baris_atas,
            text="  Daily Advice  ",
            bg="#D7F0D2",
            fg="#397344",
            font=("Arial", 8, "bold"),
        ).pack(side="left", padx=(8, 0))

        tk.Label(
            teks,
            text=judul_tip,
            bg="#EAF8E8",
            fg="#263A29",
            font=("Arial", 14, "bold"),
        ).pack(anchor="w", pady=(5, 1))

        tk.Label(
            teks,
            text=deskripsi_tip,
            bg="#EAF8E8",
            fg="#526454",
            font=("Arial", 10),
            wraplength=650,
            justify="left",
        ).pack(anchor="w")

        tk.Label(
            teks,
            text=f"✓  {penutup_tip}",
            bg="#EAF8E8",
            fg="#397344",
            font=("Arial", 9, "bold"),
        ).pack(anchor="w", pady=(4, 0))

        tk.Label(
            banner,
            text="💰💸",
            bg="#EAF8E8",
            fg="#263A29",
            font=("Arial", 50, "bold"),
        ).pack(side="right", padx=18)

    def buat_tabel(self, parent, expand=True, height=12):

        frame = tk.Frame(parent, bg="white")
        frame.pack(
        fill="both" if expand else "x",
        expand=expand,
        padx=35,
        pady=5
    )

        kolom = (
        "Tanggal",
        "Jenis",
        "Kategori",
        "Keterangan",
        "Jumlah"
    )

        self.tabel = ttk.Treeview(
        frame,
        columns=kolom,
        show="headings",
        height=height
    )

        for kolom_item in kolom:
            self.tabel.heading(kolom_item, text=kolom_item)

        self.tabel.column("Tanggal", width=110, anchor="center")
        self.tabel.column("Jenis", width=110, anchor="center")
        self.tabel.column("Kategori", width=140, anchor="center")
        self.tabel.column("Keterangan", width=200, anchor="w")
        self.tabel.column("Jumlah", width=150, anchor="e")

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.tabel.yview
        )

        self.tabel.configure(yscrollcommand=scrollbar.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def isi_tabel(self, data):

        for item in self.tabel.get_children():
            self.tabel.delete(item)

        for transaksi in data:

            transaksi_id, tanggal, jenis, kategori, keterangan, jumlah = transaksi

            self.tabel.insert(
                "",
                "end",
                iid=str(transaksi_id),
                values=(
                    tanggal,
                    jenis,
                    kategori,
                    keterangan,
                    self.format_rupiah(jumlah)
                )
            )

    def dialog_tambah(self):

        form = tk.Toplevel(self)
        form.title("Tambah Transaksi")
        form.geometry("430x520")
        form.configure(bg="white")
        form.resizable(False, False)
        form.transient(self.winfo_toplevel())
        form.grab_set()

        tk.Label(
            form,
            text="Tambah Transaksi",
            font=("Arial", 19, "bold"),
            bg="white",
            fg=self.warna_teks
        ).pack(pady=(25, 20))

        tk.Label(
            form,
            text="Jenis Transaksi",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=35)

        jenis = ttk.Combobox(
            form,
            values=["Pemasukan", "Pengeluaran"],
            state="readonly"
        )
        jenis.pack(fill="x", padx=35, pady=(5, 15))
        jenis.set("Pengeluaran")

        tk.Label(
            form,
            text="Kategori",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=35)

        kategori = ttk.Combobox(
            form,
            values=[
                "Uang Saku",
                "Makanan",
                "Transportasi",
                "Pendidikan",
                "Hiburan",
                "Kebutuhan",
                "Lainnya"
            ],
            state="readonly"
        )
        kategori.pack(fill="x", padx=35, pady=(5, 15))
        kategori.set("Makanan")

        tk.Label(
            form,
            text="Keterangan",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=35)

        keterangan = tk.Entry(form, font=("Arial", 10))
        keterangan.pack(fill="x", padx=35, pady=(5, 15))

        tk.Label(
            form,
            text="Jumlah (Rupiah)",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=35)

        jumlah = tk.Entry(form, font=("Arial", 10))
        jumlah.pack(fill="x", padx=35, pady=(5, 20))

        def simpan():

            if not jenis.get() or not kategori.get() or not jumlah.get().strip():
                messagebox.showwarning(
                    "Peringatan",
                    "Lengkapi jenis, kategori, dan jumlah transaksi.",
                    parent=form
                )
                return

            try:
                nominal = int(
                    jumlah.get().replace(".", "").replace(",", "").strip()
                )

                if nominal <= 0:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Kesalahan",
                    "Jumlah harus berupa angka positif.",
                    parent=form
                )
                return

            tanggal = datetime.now().strftime("%Y-%m-%d")

            self.tambah_transaksi(
                tanggal,
                jenis.get(),
                kategori.get(),
                keterangan.get(),
                nominal
            )

            messagebox.showinfo(
                "Berhasil",
                "Transaksi berhasil disimpan.",
                parent=form
            )

            form.destroy()
            self.tampilkan_dashboard()

        tk.Button(
            form,
            text="Simpan Transaksi",
            font=("Arial", 11, "bold"),
            bg=self.warna_utama,
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=simpan
        ).pack(fill="x", padx=35, pady=10, ipady=9)

    def tampilkan_riwayat(self):

        self.bersihkan_content()

        self.buat_judul(
            "Riwayat Transaksi",
            "Lihat seluruh pemasukan dan pengeluaran kamu."
        )

        self.buat_tabel(self.content)

        data = self.ambil_transaksi()
        self.isi_tabel(data)

        tk.Button(
            self.content,
            text="Hapus Transaksi Terpilih",
            font=("Arial", 10, "bold"),
            bg="#DC2626",
            fg="white",
            activebackground="#B91C1C",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.hapus_transaksi
        ).pack(anchor="e", padx=35, pady=15)

    def hapus_transaksi(self):

        pilihan = self.tabel.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih transaksi yang ingin dihapus."
            )
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            "Apakah kamu yakin ingin menghapus transaksi ini?"
        )

        if konfirmasi:

            transaksi_id = int(pilihan[0])
            self.hapus_data_transaksi(transaksi_id)

            messagebox.showinfo(
                "Berhasil",
                "Transaksi berhasil dihapus."
            )

            self.tampilkan_riwayat()

    def tampilkan_laporan(self):

        self.bersihkan_content()

        self.buat_judul(
            "Laporan Keuangan",
            "Ringkasan pemasukan dan pengeluaran kamu."
        )

        saldo, pemasukan, pengeluaran = self.hitung_ringkasan()

        frame_ringkasan = tk.Frame(
            self.content,
            bg="white"
        )
        frame_ringkasan.pack(
            fill="x",
            padx=35,
            pady=10
        )

        tk.Label(
            frame_ringkasan,
            text="Total Pemasukan : " + self.format_rupiah(pemasukan),
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#16A34A"
        ).pack(anchor="w", padx=20, pady=(20, 8))

        tk.Label(
            frame_ringkasan,
            text="Total Pengeluaran : " + self.format_rupiah(pengeluaran),
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#DC2626"
        ).pack(anchor="w", padx=20, pady=8)

        tk.Label(
            frame_ringkasan,
            text="Total Saldo : " + self.format_rupiah(saldo),
            font=("Arial", 12, "bold"),
            bg="white",
            fg=self.warna_utama
        ).pack(anchor="w", padx=20, pady=(8, 20))

        tk.Label(
            self.content,
            text="Pengeluaran Berdasarkan Kategori",
            font=("Arial", 15, "bold"),
            bg=self.warna_background,
            fg=self.warna_teks
        ).pack(anchor="w", padx=35, pady=(30, 15))

        frame_tabel = tk.Frame(
            self.content,
            bg="white"
        )
        frame_tabel.pack(fill="x", padx=35)

        tabel = ttk.Treeview(
            frame_tabel,
            columns=("Kategori", "Total Pengeluaran"),
            show="headings",
            height=4
        )

        tabel.heading("Kategori", text="Kategori")
        tabel.heading("Total Pengeluaran", text="Total Pengeluaran")

        tabel.column("Kategori", width=200)
        tabel.column("Total Pengeluaran", width=200, anchor="e")

        tabel.pack(fill="x", padx=10, pady=10)

        data_kategori = self.laporan_kategori()

        for kategori, total in data_kategori:
            tabel.insert(
                "",
                "end",
                values=(
                    kategori,
                    self.format_rupiah(total)
                )
            )

        if not data_kategori:
            tabel.insert(
                "",
                "end",
                values=("Belum ada pengeluaran", "-")
            )

        tk.Label(
            self.content,
            text="Grafik Keuangan Bulanan",
            font=("Arial", 15, "bold"),
            bg=self.warna_background,
            fg=self.warna_teks
        ).pack(anchor="w", padx=35, pady=(30, 15))

        data_grafik = self.data_grafik_bulanan()

        bulan_nama = [
            "Jan", "Feb", "Mar", "Apr",
            "Mei", "Jun", "Jul", "Agu",
            "Sep", "Okt", "Nov", "Des"
        ]

        pemasukan_bulanan = [0] * 12
        pengeluaran_bulanan = [0] * 12

        for bulan, pemasukan_data, pengeluaran_data in data_grafik:

            index = int(bulan) - 1

            pemasukan_bulanan[index] = pemasukan_data or 0
            pengeluaran_bulanan[index] = pengeluaran_data or 0

            grafik = tk.Canvas(
            self.content,
            height=260,
            bg="white",
            highlightthickness=0,
        )
        grafik.pack(fill="x", padx=35, pady=(5, 30))

        def gambar_grafik(_event=None):
            grafik.delete("all")

            lebar = grafik.winfo_width()
            tinggi = grafik.winfo_height()

            if lebar <= 1 or tinggi <= 1:
                return

            kiri = 100
            kanan = lebar - 30
            atas = 25
            bawah = tinggi - 35
            tinggi_plot = bawah - atas

            nilai_maksimum = max(
                max(pemasukan_bulanan, default=0),
                max(pengeluaran_bulanan, default=0),
                1,
            )

            for i in range(5):
                nilai = nilai_maksimum * i / 3
                y = bawah - (tinggi_plot * i / 3)

                grafik.create_line(
                    kiri,
                    y,
                    kanan,
                    y,
                    fill="#E2E8F0",
                )
                grafik.create_text(
                    kiri - 10,
                    y,
                    text=f"{nilai / 1000:.0f} rb",
                    anchor="e",
                    fill="#64748B",
                    font=("Arial", 8),
                )

            jarak_x = (kanan - kiri) / 11
            posisi_x = [
                kiri + i * jarak_x
                for i in range(12)
            ]

            for x, bulan in zip(posisi_x, bulan_nama):
                grafik.create_text(
                    x,
                    bawah + 20,
                    text=bulan,
                    fill="#64748B",
                    font=("Arial", 8),
                )

            def gambar_garis(data, warna):
                titik = []

                for x, nilai in zip(posisi_x, data):
                    y = bawah - (nilai / nilai_maksimum) * tinggi_plot
                    titik.extend((x, y))

                grafik.create_line(
                    *titik,
                    fill=warna,
                    width=3,
                )

                for i in range(0, len(titik), 2):
                    x = titik[i]
                    y = titik[i + 1]

                    grafik.create_oval(
                        x - 4,
                        y - 4,
                        x + 4,
                        y + 4,
                        fill=warna,
                        outline=warna,
                    )

            gambar_garis(pemasukan_bulanan, "#16A34A")
            gambar_garis(pengeluaran_bulanan, "#DC2626")

            # Legenda
            grafik.create_line(
                kanan - 205, 17,
                kanan - 180, 17,
                fill="#16A34A",
                width=3,
            )
            grafik.create_text(
                kanan - 175,
                17,
                text="Pemasukan",
                anchor="w",
                fill="#334155",
                font=("Arial", 9),
            )

            grafik.create_line(
                kanan - 90, 17,
                kanan - 65, 17,
                fill="#DC2626",
                width=3,
            )
            grafik.create_text(
                kanan - 60,
                17,
                text="Pengeluaran",
                anchor="w",
                fill="#334155",
                font=("Arial", 9),
            )

        grafik.bind("<Configure>", gambar_grafik)
        self.after(100, gambar_grafik)

    def kembali(self):
        self.destroy()
        if self.on_back:
            self.on_back()
