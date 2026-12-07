import tkinter as tk
import database
from login import LoginPage
from signup import SignupPage
from notification import tampilkan_notifikasi
from dashboard import DashboardPage
from todo import TodoPage
from finance import FinancePage
from notespage import NotesPage
from kesehatanpage import HealthPage

class CampusLifeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        database.buat_tabel()
        self.tampilkan_login()
        self.title("CAMPUS LIFE")
        self.state("zoomed")
        self.resizable(True, True)
        self.minsize(500, 650)
        self.configure(bg="#F4F6FA")
        self.tampilkan_login()

    def bersihkan_halaman(self):
        for widget in self.winfo_children():
            widget.destroy()

    def tampilkan_login(self):
        self.bersihkan_halaman()
        halaman = LoginPage(self, on_signup=self.tampilkan_signup, on_login=self.login_berhasil)
        halaman.pack(fill="both", expand=True)

    def tampilkan_signup(self):
        self.bersihkan_halaman()
        halaman = SignupPage(self, on_login=self.tampilkan_login)
        halaman.pack(fill="both", expand=True)

    def login_berhasil(self, username):
        self.username = username
        self.tampilkan_dashboard(username)
        tampilkan_notifikasi("Campus Life", f"Selamat datang, {username}!")

    def tampilkan_dashboard(self, username):
        self.bersihkan_halaman()
        halaman = DashboardPage(
            self,
            username=self.username,
            on_logout=self.tampilkan_login,
            on_todo=lambda: self.tampilkan_todo(self.username),
            on_notes=lambda: self.tampilkan_notes(self.username),
<<<<<<< HEAD
            on_health=lambda: self.tampilkan_health(self.username))
=======
            on_finance=lambda: self.tampilkan_finance(self.username),
            on_health=lambda: self.tampilkan_health(self.username)
        )
>>>>>>> 50b782667d1ee377851c333a3c2c46e246074eca
        halaman.pack(fill="both", expand=True)

    def tampilkan_todo(self, username):
        self.bersihkan_halaman()
        halaman = TodoPage(self, username=username, on_back=lambda: self.tampilkan_dashboard(username))
        halaman.pack(fill="both", expand=True)

    def tampilkan_finance(self, username):
        self.bersihkan_halaman()
        halaman = FinancePage(self, username=username, on_back=lambda: self.tampilkan_dashboard(username))
        halaman.pack(fill="both", expand=True)

    def tampilkan_notes(self, username):
        self.bersihkan_halaman()
        halaman = NotesPage(self, username=username, on_back=lambda: self.tampilkan_dashboard(username))
        halaman.pack(fill="both", expand=True)

    def tampilkan_health(self, username):
        self.bersihkan_halaman()
        halaman = HealthPage(self, username=username, on_back=lambda: self.tampilkan_dashboard(username))
        halaman.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = CampusLifeApp()
    app.mainloop()
