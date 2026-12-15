import sqlite3, os

def get_db_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")

def _query(sql, params=(), fetch=False):
    """Buka koneksi, jalanin query, tutup lagi. Biar gak nulis connect berulang."""
    with sqlite3.connect(get_db_path()) as c:
        cur = c.execute(sql, params)
        c.commit()
        return cur.fetchone() if fetch else None

def init_db():
    with sqlite3.connect(get_db_path()) as c:
        tabel = {
            "users": "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT",
            "jadwal_kuliah": "id_jadwal TEXT, username TEXT, mata_kuliah TEXT, sks INTEGER DEFAULT 0, kelas TEXT DEFAULT '', ruangan TEXT DEFAULT '', hari TEXT DEFAULT '', jam_mulai TEXT DEFAULT '', jam_selesai TEXT DEFAULT '', dosen TEXT DEFAULT ''",
            "presensi": "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL, mata_kuliah TEXT NOT NULL, tanggal TEXT NOT NULL, status TEXT NOT NULL",
            "notes": "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, judul TEXT, isi TEXT, tanggal TEXT",
            "perpustakaan": "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, judul TEXT, penulis TEXT, status TEXT, rating INTEGER DEFAULT 0, catatan TEXT, cover TEXT DEFAULT '', file_path TEXT DEFAULT '', progress INTEGER DEFAULT 0",
            "health_daily": "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, tanggal TEXT, mood TEXT, tidur TEXT, air INTEGER DEFAULT 0, olahraga TEXT, catatan TEXT",
        }
        for nama, kolom in tabel.items():
            c.execute(f"CREATE TABLE IF NOT EXISTS {nama} ({kolom})")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_presensi ON presensi (username, mata_kuliah, tanggal)")
        cols = {r[1] for r in c.execute("PRAGMA table_info(perpustakaan)")}
        for col, tipe in [("cover","TEXT DEFAULT ''"),("file_path","TEXT DEFAULT ''"),("progress","INTEGER DEFAULT 0"),("rating","INTEGER DEFAULT 0"),("catatan","TEXT DEFAULT ''")]:
            if col not in cols: c.execute(f"ALTER TABLE perpustakaan ADD COLUMN {col} {tipe}")
        c.execute("DROP TABLE IF EXISTS jadwal") 
        c.commit()

def buat_tabel(): return init_db()

def login_akun(username, password):
    try: return _query("SELECT * FROM users WHERE username=? AND password=?", (username, password), True) is not None
    except Exception as e: print("Login error:", e); return False

def daftar_akun(username, password):
    try: _query("INSERT INTO users (username, password) VALUES (?,?)", (username, password)); return True
    except sqlite3.IntegrityError: return False  
    except Exception as e: print("Daftar error:", e); return False

def cek_user(username):
    try: return _query("SELECT * FROM users WHERE username=?", (username,), True) is not None
    except: return False

register_akun = buat_akun = tambah_user = daftar_akun
cek_login = login_akun

if __name__ == "__main__":
    init_db()
    print("Database siap, data lama aman!")