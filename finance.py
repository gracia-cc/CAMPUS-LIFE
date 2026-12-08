import tkinter as tk, sqlite3, os, random
from tkinter import ttk, messagebox
from datetime import datetime

def koneksi_database():
    return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db"))

def buat_tabel_finance():
    c = koneksi_database()
    c.execute("CREATE TABLE IF NOT EXISTS finance (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, tanggal TEXT, jenis TEXT, kategori TEXT, keterangan TEXT, jumlah REAL)")
    c.commit(); c.close()

class FinancePage(tk.Frame):
    WARNA = {"bg": "#F4F6FA", "biru": "#2563EB", "sidebar": "#FFF0E3", "teks": "#1E293B", "abu": "#64748B"}
    IKON_KAT = {"Makanan": "🍔", "Transportasi": "🚌", "Pendidikan": "📚", "Hiburan": "🎬", "Kebutuhan": "🛒", "Uang Saku": "💰", "Lainnya": "✨"}
    TIPS = [
        ("Bijak Mengelola Uang!", "Sebelum membeli, pikirkan apakah barang itu benar-benar kamu butuhkan.", "Mulai dari langkah kecil, tujuan besar akan tercapai!"),
        ("Sisihkan Uang di Awal", "Sisihkan sebagian uang saku sebelum dipakai untuk kebutuhan lain.", "Menabung sedikit demi sedikit tetap berarti."),
        ("Catat Pengeluaranmu", "Mencatat transaksi membantu kamu tahu ke mana uangmu pergi.", "Catatan kecil, kendali keuangan lebih baik."),
        ("Bedakan Kebutuhan & Keinginan", "Dahulukan kebutuhan penting sebelum membeli yang hanya kamu inginkan.", "Belanja lebih bijak, hati pun lebih tenang."),
        ("Tetapkan Batas Belanja", "Tentukan anggaran tiap kebutuhan agar pengeluaran tetap terkontrol.", "Rencana sederhana membantu mencapai tujuan."),
    ]

    def __init__(self, master, username, on_back=None):
        super().__init__(master, bg=self.WARNA["bg"])
        buat_tabel_finance()
        self.username, self.on_back = username, on_back
        self.buat_tampilan(); self.tampilkan_dashboard()
        
    def tambah_transaksi(self, tanggal, jenis, kategori, keterangan, jumlah):
        c = koneksi_database(); c.execute("INSERT INTO finance (username, tanggal, jenis, kategori, keterangan, jumlah) VALUES (?,?,?,?,?,?)", (self.username, tanggal, jenis, kategori, keterangan, jumlah)); c.commit(); c.close()

    def ambil_transaksi(self):
        c = koneksi_database(); d = c.execute("SELECT id, tanggal, jenis, kategori, keterangan, jumlah FROM finance WHERE username=? ORDER BY id DESC", (self.username,)).fetchall(); c.close(); return d

    def hapus_data_transaksi(self, tid):
        c = koneksi_database(); c.execute("DELETE FROM finance WHERE id=? AND username=?", (tid, self.username)); c.commit(); c.close()

    def hitung_ringkasan(self):
        c = koneksi_database(); r = c.execute("SELECT SUM(CASE WHEN jenis='Pemasukan' THEN jumlah ELSE 0 END), SUM(CASE WHEN jenis='Pengeluaran' THEN jumlah ELSE 0 END) FROM finance WHERE username=?", (self.username,)).fetchone(); c.close()
        masuk, keluar = r[0] or 0, r[1] or 0; return masuk - keluar, masuk, keluar

    def laporan_kategori(self):
        c = koneksi_database(); d = c.execute("SELECT kategori, SUM(jumlah) FROM finance WHERE username=? AND jenis='Pengeluaran' GROUP BY kategori ORDER BY SUM(jumlah) DESC", (self.username,)).fetchall(); c.close(); return d

    def data_grafik_bulanan(self):
        c = koneksi_database(); d = c.execute("SELECT strftime('%m', tanggal), SUM(CASE WHEN jenis='Pemasukan' THEN jumlah ELSE 0 END), SUM(CASE WHEN jenis='Pengeluaran' THEN jumlah ELSE 0 END) FROM finance WHERE username=? AND strftime('%Y', tanggal)=? GROUP BY 1 ORDER BY 1", (self.username, datetime.now().strftime("%Y"))).fetchall(); c.close(); return d

    def format_rupiah(self, a): return f"Rp {a:,.0f}".replace(",", ".")

    def buat_tampilan(self):
        self.sidebar = tk.Frame(self, bg=self.WARNA["sidebar"], width=230); self.sidebar.pack(side="left", fill="y"); self.sidebar.pack_propagate(False)
        self.content = tk.Frame(self, bg=self.WARNA["bg"]); self.content.pack(side="right", fill="both", expand=True)
        tk.Label(self.sidebar, text="CAMPUS LIFE", font=("Arial", 20, "bold"), bg=self.WARNA["sidebar"], fg="#1E293B").pack(pady=(35, 5))
        tk.Label(self.sidebar, text="FINANCE TRACKER", font=("Arial", 9, "bold"), bg=self.WARNA["sidebar"], fg="#93C5FD").pack(pady=(0, 35))
        self.menu_btn = {}
        for teks, cmd in [("📊  Dashboard", self.tampilkan_dashboard), ("➕  Tambah Transaksi", self.dialog_tambah), ("📜  Riwayat Transaksi", self.tampilkan_riwayat), ("📈  Laporan Keuangan", self.tampilkan_laporan)]:
            b = tk.Button(self.sidebar, text=teks, font=("Arial", 11), bg=self.WARNA["sidebar"], fg="#1E293B", relief="flat", anchor="w", padx=25, pady=13, cursor="hand2", command=lambda c=cmd, t=teks: self._klik_menu(t, c))
            b.pack(fill="x", padx=8, pady=3); self.menu_btn[teks] = b
        tk.Button(self.sidebar, text="← Kembali", font=("Arial", 11), bg="#334155", fg="white", relief="flat", cursor="hand2", command=self.kembali).pack(side="bottom", fill="x", padx=15, pady=25)

    def _klik_menu(self, teks, cmd):
        for t, b in self.menu_btn.items(): b.config(bg=self.WARNA["sidebar"], fg="#1E293B")
        self.menu_btn[teks].config(bg="#2563EB", fg="white"); cmd()

    def bersihkan_content(self):
        for w in self.content.winfo_children(): w.destroy()

    def buat_judul(self, judul, deskripsi):
        tk.Label(self.content, text=judul, font=("Arial", 23, "bold"), bg=self.WARNA["bg"], fg=self.WARNA["teks"]).pack(anchor="w", padx=35, pady=(30, 5))
        tk.Label(self.content, text=deskripsi, font=("Arial", 10), bg=self.WARNA["bg"], fg="#64748B").pack(anchor="w", padx=35, pady=(0, 25))

    def buat_card(self, parent, judul, nilai, warna):
        card = tk.Frame(parent, bg="white", highlightbackground="#E2E8F0", highlightthickness=1, padx=20, pady=15)
        card.pack(side="left", fill="both", expand=True, padx=10)
        tk.Label(card, text=judul, font=("Arial", 10, "bold"), bg="white", fg="#64748B").pack(anchor="w")
        tk.Label(card, text=nilai, font=("Arial", 18, "bold"), bg="white", fg=warna).pack(anchor="w", pady=(5, 0))

    def tampilkan_dashboard(self):
        self.bersihkan_content()
        self.buat_judul(f"Halo, {self.username} 👋", datetime.now().strftime("%d %B %Y") + " • Pantau uangmu hari ini.")
        saldo, masuk, keluar = self.hitung_ringkasan()
        hero = tk.Frame(self.content, bg="#2563EB", padx=25, pady=20); hero.pack(fill="x", padx=35, pady=(0, 20))
        tk.Label(hero, text="TOTAL SALDO KAMU", font=("Arial", 10, "bold"), bg="#2563EB", fg="#BFDBFE").pack(anchor="w")
        tk.Label(hero, text=self.format_rupiah(saldo), font=("Arial", 28, "bold"), bg="#2563EB", fg="white").pack(anchor="w", pady=(5, 10))
        persen = int(keluar / masuk * 100) if masuk else 0
        tk.Label(hero, text=f"Terpakai {persen}% dari pemasukan  •  Sisa {self.format_rupiah(masuk - keluar)}", font=("Arial", 9), bg="#2563EB", fg="white").pack(anchor="w")
        bar = tk.Frame(hero, bg="#1E40AF", height=8); bar.pack(fill="x", pady=(8, 0))
        tk.Frame(bar, bg="#FACC15" if persen < 70 else "#F87171").place(relwidth=min(persen, 100) / 100, relheight=1)
        f = tk.Frame(self.content, bg=self.WARNA["bg"]); f.pack(fill="x", padx=25)
        self.buat_card(f, "📈  Pemasukan", self.format_rupiah(masuk), "#16A34A")
        self.buat_card(f, "📉  Pengeluaran", self.format_rupiah(keluar), "#DC2626")
        tk.Label(self.content, text="🔥  Paling Boros Bulan Ini", font=("Arial", 14, "bold"), bg=self.WARNA["bg"], fg=self.WARNA["teks"]).pack(anchor="w", padx=35, pady=(25, 10))
        kat = self.laporan_kategori()
        if kat: tk.Label(self.content, text=f"{self.IKON_KAT.get(kat[0][0], '✨')}  {kat[0][0]} — {self.format_rupiah(kat[0][1])}", font=("Arial", 11, "bold"), bg="#FEF2F2", fg="#DC2626", padx=15, pady=10).pack(anchor="w", padx=35)
        else: tk.Label(self.content, text="Belum ada pengeluaran. Aman! 🎉", font=("Arial", 11), bg="#F0FDF4", fg="#16A34A", padx=15, pady=10).pack(anchor="w", padx=35)
        tk.Label(self.content, text="Transaksi Terbaru", font=("Arial", 14, "bold"), bg=self.WARNA["bg"], fg=self.WARNA["teks"]).pack(anchor="w", padx=35, pady=(25, 10))
        self.buat_tabel(self.content, expand=False, height=6); self.isi_tabel(self.ambil_transaksi()[:6])
        self.buat_financial_tip()

    def buat_financial_tip(self):
        j, d, p = random.choice(self.TIPS)
        b = tk.Frame(self.content, bg="#EAF8E8", highlightbackground="#D3EBD0", highlightthickness=1, height=140); b.pack(fill="x", padx=35, pady=(16, 5)); b.pack_propagate(False)
        t = tk.Frame(b, bg="#EAF8E8"); t.pack(side="left", fill="both", expand=True, padx=16, pady=12)
        tk.Label(t, text="Financial Tips  •  Daily Advice", bg="#EAF8E8", fg="#397344", font=("Arial", 9, "bold")).pack(anchor="w")
        tk.Label(t, text=j, bg="#EAF8E8", fg="#263A29", font=("Arial", 14, "bold")).pack(anchor="w", pady=(5, 1))
        tk.Label(t, text=d, bg="#EAF8E8", fg="#526454", font=("Arial", 10), wraplength=650, justify="left").pack(anchor="w")
        tk.Label(t, text=f"✓  {p}", bg="#EAF8E8", fg="#397344", font=("Arial", 9, "bold")).pack(anchor="w", pady=(4, 0))
        tk.Label(b, text="💰", bg="#EAF8E8", font=("Arial", 48)).pack(side="right", padx=18)

    def buat_tabel(self, parent, expand=True, height=12):
        fr = tk.Frame(parent, bg="white"); fr.pack(fill="both" if expand else "x", expand=expand, padx=35, pady=5)
        s = ttk.Style(); s.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#2563EB", foreground="white"); s.configure("Treeview", font=("Arial", 10), rowheight=28); s.map("Treeview", background=[("selected", "#DBEAFE")])
        self.tabel = ttk.Treeview(fr, columns=("Tanggal", "Jenis", "Kategori", "Keterangan", "Jumlah"), show="headings", height=height)
        for c in ("Tanggal", "Jenis", "Kategori", "Keterangan", "Jumlah"): self.tabel.heading(c, text=c)
        self.tabel.column("Tanggal", width=110, anchor="center"); self.tabel.column("Jenis", width=110, anchor="center"); self.tabel.column("Kategori", width=140, anchor="center"); self.tabel.column("Keterangan", width=200); self.tabel.column("Jumlah", width=150, anchor="e")
        sb = ttk.Scrollbar(fr, orient="vertical", command=self.tabel.yview); self.tabel.configure(yscrollcommand=sb.set)
        self.tabel.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")

    def isi_tabel(self, data):
        for i in self.tabel.get_children(): self.tabel.delete(i)
        for tid, tgl, jenis, kat, ket, jml in data:
            ikon = self.IKON_KAT.get(kat, "✨")
            self.tabel.insert("", "end", iid=str(tid), values=(tgl, "🟢 " + jenis if jenis == "Pemasukan" else "🔴 " + jenis, f"{ikon} {kat}", ket, self.format_rupiah(jml)))

    def dialog_tambah(self):
        form = tk.Toplevel(self); form.title("Tambah Transaksi"); form.geometry("430x520"); form.configure(bg="white"); form.resizable(False, False); form.transient(self.winfo_toplevel()); form.grab_set()
        tk.Label(form, text="Tambah Transaksi", font=("Arial", 19, "bold"), bg="white", fg=self.WARNA["teks"]).pack(pady=(25, 20))
        def field(lbl, values, default):
            tk.Label(form, text=lbl, bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=35)
            cb = ttk.Combobox(form, values=values, state="readonly"); cb.pack(fill="x", padx=35, pady=(5, 15)); cb.set(default); return cb
        jenis = field("Jenis Transaksi", ["Pemasukan", "Pengeluaran"], "Pengeluaran")
        kategori = field("Kategori", list(self.IKON_KAT), "Makanan")
        tk.Label(form, text="Keterangan", bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=35)
        ket = tk.Entry(form, font=("Arial", 10)); ket.pack(fill="x", padx=35, pady=(5, 15))
        tk.Label(form, text="Jumlah (Rupiah)", bg="white", font=("Arial", 10, "bold")).pack(anchor="w", padx=35)
        jml = tk.Entry(form, font=("Arial", 10)); jml.pack(fill="x", padx=35, pady=(5, 20))
        def simpan():
            if not jml.get().strip(): return messagebox.showwarning("Peringatan", "Lengkapi jumlah transaksi.", parent=form)
            try:
                nom = int(jml.get().replace(".", "").replace(",", "").strip())
                if nom <= 0: raise ValueError
            except ValueError: return messagebox.showerror("Kesalahan", "Jumlah harus angka positif.", parent=form)
            self.tambah_transaksi(datetime.now().strftime("%Y-%m-%d"), jenis.get(), kategori.get(), ket.get(), nom)
            messagebox.showinfo("Berhasil", "Transaksi berhasil disimpan.", parent=form); form.destroy(); self.tampilkan_dashboard()
        tk.Button(form, text="Simpan Transaksi", font=("Arial", 11, "bold"), bg=self.WARNA["biru"], fg="white", relief="flat", cursor="hand2", command=simpan).pack(fill="x", padx=35, pady=10, ipady=9)

    def tampilkan_riwayat(self):
        self.bersihkan_content(); self.buat_judul("Riwayat Transaksi", "Lihat seluruh pemasukan dan pengeluaran kamu.")
        self.buat_tabel(self.content); self.isi_tabel(self.ambil_transaksi())
        tk.Button(self.content, text="🗑️  Hapus Transaksi Terpilih", font=("Arial", 10, "bold"), bg="#DC2626", fg="white", relief="flat", cursor="hand2", command=self.hapus_transaksi).pack(anchor="e", padx=35, pady=15)

    def hapus_transaksi(self):
        pil = self.tabel.selection()
        if not pil: return messagebox.showwarning("Peringatan", "Pilih transaksi yang ingin dihapus.")
        if messagebox.askyesno("Konfirmasi", "Yakin hapus transaksi ini?"):
            self.hapus_data_transaksi(int(pil[0])); messagebox.showinfo("Berhasil", "Transaksi berhasil dihapus."); self.tampilkan_riwayat()

    def tampilkan_laporan(self):
        self.bersihkan_content(); self.buat_judul("Laporan Keuangan", "Ringkasan pemasukan dan pengeluaran kamu.")
        saldo, masuk, keluar = self.hitung_ringkasan()
        fr = tk.Frame(self.content, bg="white"); fr.pack(fill="x", padx=35, pady=10)
        for txt, warna in [(f"Total Pemasukan  :  {self.format_rupiah(masuk)}", "#16A34A"), (f"Total Pengeluaran  :  {self.format_rupiah(keluar)}", "#DC2626"), (f"Total Saldo  :  {self.format_rupiah(saldo)}", self.WARNA["biru"])]:
            tk.Label(fr, text=txt, font=("Arial", 12, "bold"), bg="white", fg=warna).pack(anchor="w", padx=20, pady=5)
        tk.Label(self.content, text="Pengeluaran Berdasarkan Kategori", font=("Arial", 15, "bold"), bg=self.WARNA["bg"], fg=self.WARNA["teks"]).pack(anchor="w", padx=35, pady=(30, 15))
        ft = tk.Frame(self.content, bg="white"); ft.pack(fill="x", padx=35)
        tab = ttk.Treeview(ft, columns=("Kategori", "Total"), show="headings", height=4)
        tab.heading("Kategori", text="Kategori"); tab.heading("Total", text="Total Pengeluaran"); tab.column("Kategori", width=200); tab.column("Total", width=200, anchor="e"); tab.pack(fill="x", padx=10, pady=10)
        data_kat = self.laporan_kategori()
        for k, t in data_kat: tab.insert("", "end", values=(f"{self.IKON_KAT.get(k, '✨')} {k}", self.format_rupiah(t)))
        if not data_kat: tab.insert("", "end", values=("Belum ada pengeluaran", "-"))
        tk.Label(self.content, text="Grafik Keuangan Bulanan", font=("Arial", 15, "bold"), bg=self.WARNA["bg"], fg=self.WARNA["teks"]).pack(anchor="w", padx=35, pady=(30, 15))
        self._gambar_grafik()

    def _gambar_grafik(self):
        data = self.data_grafik_bulanan(); bulan_nama = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
        masuk_b, keluar_b = [0] * 12, [0] * 12
        for b, m, k in data: masuk_b[int(b) - 1], keluar_b[int(b) - 1] = m or 0, k or 0
        g = tk.Canvas(self.content, height=260, bg="white", highlightthickness=0); g.pack(fill="x", padx=35, pady=(5, 30))
        def gambar(_e=None):
            g.delete("all"); W, H = g.winfo_width(), g.winfo_height()
            if W <= 1 or H <= 1: return
            kiri, kanan, atas, bawah = 100, W - 30, 25, H - 35; hp = bawah - atas
            maks = max(max(masuk_b, default=0), max(keluar_b, default=0), 1)
            for i in range(4):
                y = bawah - (hp * i / 3)
                g.create_line(kiri, y, kanan, y, fill="#E2E8F0"); g.create_text(kiri - 10, y, text=f"{maks * i / 3 / 1000:.0f} rb", anchor="e", fill="#64748B", font=("Arial", 8))
            jx = (kanan - kiri) / 11; xs = [kiri + i * jx for i in range(12)]
            for x, b in zip(xs, bulan_nama): g.create_text(x, bawah + 20, text=b, fill="#64748B", font=("Arial", 8))
            def garis(data, warna):
                pts = []
                for x, v in zip(xs, data): pts.extend((x, bawah - (v / maks) * hp))
                g.create_line(*pts, fill=warna, width=3)
                for i in range(0, len(pts), 2): g.create_oval(pts[i] - 4, pts[i+1] - 4, pts[i] + 4, pts[i+1] + 4, fill=warna, outline=warna)
            garis(masuk_b, "#16A34A"); garis(keluar_b, "#DC2626")
            g.create_line(kanan - 205, 17, kanan - 180, 17, fill="#16A34A", width=3); g.create_text(kanan - 175, 17, text="Pemasukan", anchor="w", fill="#334155", font=("Arial", 9))
            g.create_line(kanan - 90, 17, kanan - 65, 17, fill="#DC2626", width=3); g.create_text(kanan - 60, 17, text="Pengeluaran", anchor="w", fill="#334155", font=("Arial", 9))
        g.bind("<Configure>", gambar); self.after(100, gambar)

    def kembali(self):
        self.destroy()
        if self.on_back: self.on_back()