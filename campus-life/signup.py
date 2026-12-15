import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import database, os

class SignupPage(tk.Frame):
    def __init__(self, master, on_login):
        super().__init__(master)
        self.on_login = on_login
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0, bg="#087CF0")
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_image = None
        try: self.bg_original = Image.open(os.path.join(os.path.dirname(__file__), "assets", "background.png"))
        except Exception as e: self.bg_original = None; print("Background gagal:", e)
        self.canvas.bind("<Configure>", self.gambar_bg)

        kotak = tk.Frame(self, bg="white", padx=35, pady=25)
        kotak.place(relx=0.5, rely=0.245, anchor="n", relwidth=0.89)
        tk.Label(kotak, text="Create Your Account", font=("Arial", 20, "bold"), bg="white", fg="#263B63").pack(pady=(5, 20))

        self.input = {}
        for label, kunci, is_password in [("Username", "username", False), ("Password", "password", True), ("Confirm Password", "confirm", True)]:
            tk.Label(kotak, text=label, font=("Arial", 11), bg="white", fg="#333333", anchor="w").pack(fill="x")
            e = tk.Entry(kotak, font=("Arial", 12), show="*" if is_password else "", relief="solid", bd=1)
            e.pack(fill="x", ipady=8, pady=(7, 16 if kunci != "confirm" else 22))
            self.input[kunci] = e

        tk.Button(kotak, text="SIGN UP", font=("Arial", 12, "bold"), bg="#365B9D", fg="white", activebackground="#263B63", relief="flat", cursor="hand2", command=self.proses_signup).pack(fill="x", ipady=10)
        tk.Label(kotak, text="Already have an account?", font=("Arial", 10), bg="white", fg="#777777").pack(pady=(20, 5))
        tk.Button(kotak, text="Back to Login", font=("Arial", 11, "bold"), bg="white", fg="#365B9D", relief="flat", cursor="hand2", command=self.on_login).pack(pady=(0, 5))

    def gambar_bg(self, event):
        if event.width < 2 or event.height < 2: return
        self.canvas.delete("all")
        if self.bg_original:
            self.bg_image = ImageTk.PhotoImage(self.bg_original.resize((event.width, event.height), Image.Resampling.LANCZOS))
            self.canvas.create_image(0, 0, image=self.bg_image, anchor="nw")
        self.canvas.create_text(event.width // 2, int(event.height * 0.11), text="CAMPUS LIFE", font=("Arial", 30, "bold"), fill="white")
        self.canvas.create_text(event.width // 2, int(event.height * 0.17), text="Everything you need, All in one place", font=("Arial", 12), fill="white")

    def proses_signup(self):
        u = self.input["username"].get().strip()
        p = self.input["password"].get()
        c = self.input["confirm"].get()

        if not u or not p or not c:
            return messagebox.showwarning("Peringatan", "Semua kolom harus diisi!")
        if p != c:
            return messagebox.showwarning("Pendaftaran Gagal", "Password dan konfirmasi password tidak sama!")
        try:
            if database.daftar_akun(u, p):
                messagebox.showinfo("Pendaftaran Berhasil", "Akun berhasil dibuat! Silakan login.")
                self.on_login()
            else:
                messagebox.showerror("Pendaftaran Gagal", "Username sudah digunakan!")
        except Exception as e:
            messagebox.showerror("Database Error", f"Terjadi kesalahan: {e}")