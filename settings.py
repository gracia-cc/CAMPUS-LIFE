import tkinter as tk
from tkinter import messagebox, ttk
import os

class SettingsWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.w = {"biru": "#28558F", "bg": "#EDF4FC", "side": "#E2ECFA", "teks": "#173B68", "aktif": "#D1E4FA", "abu": "#647B99"}
        self.title("CAMPUS LIFE Settings"); self.geometry("950x650"); self.minsize(800, 550)
        self.configure(bg=self.w["bg"]); self.transient(parent); self.grab_set()
        self.buat_ui(); self.buka("Music & Audio")

    def L(self, p, t, **kw): return tk.Label(p, text=t, **kw)
    def B(self, p, t, cmd=None, **kw): return tk.Button(p, text=t, command=cmd, relief="flat", cursor="hand2", **kw)
    def F(self, p, **kw): return tk.Frame(p, **kw)

    def buat_ui(self):
        h = self.F(self, bg=self.w["biru"], height=65); h.pack(fill="x"); h.pack_propagate(False)
        self.L(h, "⚙ CAMPUS LIFE SETTINGS", bg=self.w["biru"], fg="white", font=("Arial", 19, "bold")).pack(side="left", padx=25)
        self.B(h, "✕", self.destroy, bg=self.w["biru"], fg="white", font=("Arial", 14, "bold")).pack(side="right", padx=25)
        body = self.F(self, bg=self.w["bg"]); body.pack(fill="both", expand=True, padx=15, pady=15)
        self.sidebar = self.F(body, bg=self.w["side"], width=220); self.sidebar.pack(side="left", fill="y", padx=(0, 15)); self.sidebar.pack_propagate(False)
        self.L(self.sidebar, "PENGATURAN", bg=self.w["side"], fg=self.w["abu"], font=("Arial", 11, "bold")).pack(anchor="w", padx=18, pady=20)
        self.menu = {}
        for nama, ikon in [("Music & Audio", "🎵"), ("Notifications", "🔔"), ("My Account", "👤"), ("Privacy", "🔒"), ("About", "ℹ️")]:
            b = self.B(self.sidebar, f"{ikon}  {nama}", lambda n=nama: self.buka(n), bg=self.w["side"], fg=self.w["teks"], anchor="w", padx=15, pady=12)
            b.pack(fill="x", padx=8, pady=3); self.menu[nama] = b
        self.konten = self.F(body, bg=self.w["bg"]); self.konten.pack(side="left", fill="both", expand=True)

    def judul(self, nama, desk):
        self.L(self.konten, nama, bg=self.w["bg"], fg=self.w["teks"], font=("Arial", 21, "bold")).pack(anchor="w", pady=(10, 3))
        self.L(self.konten, desk, bg=self.w["bg"], fg=self.w["abu"]).pack(anchor="w", pady=(0, 12))

    def kartu(self, nama, desk):
        f = self.F(self.konten, bg="white", highlightbackground="#D9E6F5", highlightthickness=1); f.pack(fill="x", pady=7)
        self.L(f, nama, bg="white", fg=self.w["teks"], font=("Arial", 12, "bold")).pack(anchor="w", padx=15, pady=(12, 3))
        self.L(f, desk, bg="white", fg=self.w["abu"], wraplength=550, justify="left").pack(anchor="w", padx=15, pady=(0, 10))
        return f

    def buka(self, nama):
        for w in self.konten.winfo_children(): w.destroy()
        for n, b in self.menu.items(): b.config(bg=self.w["aktif"] if n == nama else self.w["side"])
        {"Music & Audio": self.music, "Notifications": self.notifications, "My Account": self.account, "Privacy": self.privacy, "About": self.about}[nama]()

    def music(self):
        self.judul("🎵 Music & Audio", "Pilih musik dan atur volume.")
        folder = self.parent.music_dir
        files = sorted(x for x in os.listdir(folder) if x.lower().endswith(".mp3")) if os.path.isdir(folder) else []
        pilihan = {os.path.splitext(x)[0]: os.path.join(folder, x) for x in files}
        f = self.kartu("Pilih Musik", "Pilih musik latar aplikasi.")
        nama = os.path.splitext(os.path.basename(self.parent.music_path))[0]
        self.track = tk.StringVar(value=nama if nama in pilihan else next(iter(pilihan), ""))
        combo = ttk.Combobox(f, textvariable=self.track, values=list(pilihan), state="readonly", width=35); combo.pack(anchor="w", padx=15, pady=(0, 12))
        if pilihan: combo.bind("<<ComboboxSelected>>", lambda e: self.parent.pilih_musik(pilihan[self.track.get()]))
        else: combo.config(state="disabled"); self.L(f, "Belum ada file musik di assets/music.", bg="white", fg="#DC2626").pack(anchor="w", padx=15, pady=(0, 10))
        f = self.kartu("Background Music", "Aktifkan atau matikan musik.")
        self.musik = tk.BooleanVar(value=self.parent.music_on)
        tk.Checkbutton(f, text="Aktifkan musik", variable=self.musik, bg="white", command=lambda: self.parent.toggle_musik(self.musik.get())).pack(anchor="w", padx=15, pady=(0, 10))
        f = self.kartu("Volume", "Atur tingkat suara musik.")
        self.volume = self.L(f, f"{self.parent.volume}%", bg="white", fg=self.w["teks"]); self.volume.pack(anchor="e", padx=15)
        s = tk.Scale(f, from_=0, to=100, orient="horizontal", bg="white", highlightthickness=0, command=self.ubah_volume); s.set(self.parent.volume); s.pack(fill="x", padx=15, pady=(0, 10))

    def ubah_volume(self, nilai):
        self.parent.ubah_volume(nilai); self.volume.config(text=f"{int(float(nilai))}%")

    def notifications(self):
        self.judul("🔔 Notifications", "Atur pemberitahuan aplikasi.")
        for key, nama in [("notifications_enabled", "Notifikasi"), ("task_reminders", "Pengingat Tugas"), ("activity_reminders", "Pengingat Aktivitas")]:
            f = self.kartu(nama, "Aktifkan atau nonaktifkan pengingat.")
            v = tk.BooleanVar(value=self.parent.settings.get(key, True))
            tk.Checkbutton(f, text="Aktif", variable=v, bg="white", command=lambda k=key, x=v: self.simpan(k, x.get())).pack(anchor="w", padx=15, pady=(0, 10))

    def simpan(self, key, value):
        self.parent.settings[key] = value; self.parent.simpan_pengaturan()

    def account(self):
        self.judul("👤 My Account", "Informasi akun pengguna.")
        self.kartu("Username", self.parent.username)
        f = self.kartu("Logout", "Keluar dari akun CAMPUS LIFE.")
        self.B(f, "Logout", self.logout, bg="#3976B9", fg="white").pack(anchor="w", padx=15, pady=(0, 10))

    def logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            self.destroy(); self.parent.logout()

    def privacy(self):
        self.judul("🔒 Privacy & Security", "Informasi keamanan akun.")
        self.kartu("Keamanan Akun", "Jaga kerahasiaan username dan password.")
        self.kartu("Data Pengguna", "Data aplikasi tersimpan dalam database lokal.")

    def about(self):
        self.judul("ℹ️ About CampusLife", "Informasi aplikasi.")
        self.kartu("🎓 CAMPUS LIFE", "Aplikasi pendamping mahasiswa untuk mengelola kehidupan kampus.")
        self.kartu("Fitur", "Perpustakaan • Health • Jadwal • Notes")
        self.kartu("Versi", "CAMPUS LIFE Version 1.0")