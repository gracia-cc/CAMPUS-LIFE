import sqlite3, os

def get_db_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")

def init_db():
    db_path = get_db_path()
    with sqlite3.connect(db_path) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE, password TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS jadwal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT, hari TEXT, jam TEXT, matkul TEXT, dosen TEXT, ruangan TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT, judul TEXT, isi TEXT, tanggal TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS perpustakaan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT, judul TEXT, penulis TEXT, status TEXT,
            rating INTEGER DEFAULT 0, catatan TEXT,
            cover TEXT DEFAULT '', file_path TEXT DEFAULT '', progress INTEGER DEFAULT 0
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS health_daily (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT, tanggal TEXT, mood TEXT, tidur TEXT,
            air INTEGER DEFAULT 0, olahraga TEXT, catatan TEXT
        )""")
        cols = [r[1] for r in c.execute("PRAGMA table_info(perpustakaan)")]
        if "cover" not in cols:
            c.execute("ALTER TABLE perpustakaan ADD COLUMN cover TEXT DEFAULT ''")
        if "file_path" not in cols:
            c.execute("ALTER TABLE perpustakaan ADD COLUMN file_path TEXT DEFAULT ''")
        if "progress" not in cols:
            c.execute("ALTER TABLE perpustakaan ADD COLUMN progress INTEGER DEFAULT 0")
        if "rating" not in cols:
            c.execute("ALTER TABLE perpustakaan ADD COLUMN rating INTEGER DEFAULT 0")
        if "catatan" not in cols:
            c.execute("ALTER TABLE perpustakaan ADD COLUMN catatan TEXT DEFAULT ''")
        c.commit()

def buat_tabel():
    return init_db()

def login_akun(username, password):
    """Return True kalau username + password bener, False kalau salah"""
    try:
        with sqlite3.connect(get_db_path()) as c:
            row = c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
            return row is not None
    except Exception as e:
        print("Login error:", e)
        return False

def daftar_akun(username, password):
    """Return True kalau berhasil daftar, False kalau username udah ada"""
    try:
        with sqlite3.connect(get_db_path()) as c:
            c.execute("INSERT INTO users (username, password) VALUES (?,?)", (username, password))
            c.commit()
            return True
    except sqlite3.IntegrityError:
        return False  # username udah ada
    except Exception as e:
        print("Daftar error:", e)
        return False

def register_akun(username, password):
    return daftar_akun(username, password)

def buat_akun(username, password):
    return daftar_akun(username, password)

def tambah_user(username, password):
    return daftar_akun(username, password)

def cek_login(username, password):
    return login_akun(username, password)

def cek_user(username):
    try:
        with sqlite3.connect(get_db_path()) as c:
            row = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            return row is not None
    except:
        return False

if __name__ == "__main__":
    init_db()
    print("Database siap, data lama aman!")