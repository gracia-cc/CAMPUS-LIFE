import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import database, os

class LoginPage(tk.Frame):
    def __init__(self, master, on_signup, on_login):
        super().__init__(master)
        self.on_signup, self.on_login = on_signup, on_login
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0, bg="#087CF0")
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_image = None
        try: self.bg_original = Image.open(os.path.join(os.path.dirname(__file__), "assets", "background.png"))
        except FileNotFoundError:
            messagebox.showerror("Error", "File background.png tidak ditemukan!")
            self.bg_original = None
        self.canvas.bind("<Configure>", self.gambar_bg)

        kotak = tk.Frame(self, bg="white", padx=35, pady=30)
        kotak.place(relx=0.5, rely=0.285, anchor="n", relwidth=0.89)
        tk.Label(kotak, text="Welcome Back!", font=("Arial", 22, "bold"), bg="white", fg="#263B63").pack(pady=(5, 25))

        self.input = {}
        for label, kunci, is_password in [("Username", "username", False), ("Password", "password", True)]:
            tk.Label(kotak, text=label, font=("Arial", 11), bg="white", fg="#333333", anchor="w").pack(fill="x")
            e = tk.Entry(kotak, font=("Arial", 12), show="*" if is_password else "", relief="solid", bd=1)
            e.pack(fill="x", ipady=9, pady=(8, 22 if kunci == "username" else 25))
            self.input[kunci] = e

        tk.Button(kotak, text="LOGIN", font=("Arial", 12, "bold"), bg="#365B9D", fg="white", activebackground="#263B63", relief="flat", cursor="hand2", command=self.proses_login).pack(fill="x", ipady=10)
        tk.Label(kotak, text="Don't have an account?", font=("Arial", 10), bg="white", fg="#777777").pack(pady=(25, 5))
        tk.Button(kotak, text="Sign Up", font=("Arial", 11, "bold"), bg="white", fg="#365B9D", relief="flat", cursor="hand2", command=self.on_signup).pack(pady=(0, 5))

    def gambar_bg(self, event):
        if event.width < 2 or event.height < 2: return
        self.canvas.delete("all")
        if self.bg_original:
            self.bg_image = ImageTk.PhotoImage(self.bg_original.resize((event.width, event.height), Image.Resampling.LANCZOS))
            self.canvas.create_image(0, 0, image=self.bg_image, anchor="nw")
        else:
            self.canvas.configure(bg="#087CF0")
        self.canvas.create_text(event.width // 2, int(event.height * 0.13), text="CAMPUS LIFE", font=("Arial", 30, "bold"), fill="white")
        self.canvas.create_text(event.width // 2, int(event.height * 0.19), text="Everything you need, All in one place", font=("Arial", 12), fill="white")

    def proses_login(self):
        u = self.input["username"].get().strip()
        p = self.input["password"].get()
        if not u or not p:
            return messagebox.showwarning("Peringatan", "Username dan password tidak boleh kosong!")
        try:
            if database.login_akun(u, p):
                messagebox.showinfo("Login Berhasil", "Selamat datang di CAMPUS LIFE!")
                self.on_login(u)
            else:
                messagebox.showerror("Login Gagal", "Username atau password salah!")
        except Exception as e:
            messagebox.showerror("Database Error", f"Terjadi kesalahan: {e}")