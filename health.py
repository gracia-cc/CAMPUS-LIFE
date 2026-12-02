import os
import sqlite3
from symtable import Class
import tkinter as tk
from tkinter import messagebox
from datetime import date, timedelta


WARNA = {
    "latar": "#F4F7FF",
    "biru_tua": "#203B70",
    "biru": "#4382F4",
    "biru_muda": "#E5EEFF",
    "ungu_muda": "#E9E9FF",
    "kuning_muda": "#FFF4DC",
    "teks": "#172554",
    "teks_samping": "#64748B",
    "garis": "#DCE5F5",
    "hijau": "#16A34A",
    "oranye": "#F59E0B",
    "merah": "#DC2626",
}


MOOD = {
    "Sangat senang": "😄",
    "Senang": "🙂",
    "Biasa saja": "😐",
    "Sedih": "🙁",
    "Lelah": "😴",
}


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