import os
import sqlite3
from symtable import Class
import tkinter as tk
from tkinter import messagebox
from datetime import date, timedelta

def koneksi_database():
    lokasi_db = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "database.db",
    )
    return sqlite3.connect(lokasi_db)
    
class HealthPage(tk.Frame):
    def __init__(self, master, username, on_back):
        super().__init__(master)
        self.master = master
        self.username = username
        self.on_back = on_back
        self.configure(bg=WARNA["latar"])
        self.buat_tampilan()
