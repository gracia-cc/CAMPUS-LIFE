import tkinter as tk, os, json, sqlite3, random, vlc
from tkinter import messagebox
from datetime import datetime, date, timedelta 
from settings import SettingsWindow

MOTIVASI=["Konsisten 1% tiap hari > semangat 100% sekali doang. 💪",
          "Tugas yang ditunda itu bunganya stres. Cicil 10 menit aja dulu. 📚","Minum air dulu, baru lanjut ngerjain. 💧","Kamu gak harus sempurna, yang penting jalan. 🚀","Fokus 25 menit, istirahat 5 menit. Ulangi. 🍅"]
HARI=["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
BULAN=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]

class DashboardPage(tk.Frame):
    def __init__(self,master,username,on_logout,on_jadwal=None,on_notes=None,on_perpustakaan=None,on_health=None):
        super().__init__(master,bg="#DCEBFA")
        self.username,self.on_logout=username,on_logout
        self.on_jadwal,self.on_notes,self.on_perpustakaan,self.on_health=on_jadwal,on_notes,on_perpustakaan,on_health
        d=os.path.dirname(os.path.abspath(__file__))
        self.settings_path=os.path.join(d,"settings.json"); self.music_dir=os.path.join(d,"assets","music"); self.db_path=os.path.join(d,"database.db")
        self.settings=self.muat_pengaturan()
        self.music_path=self.settings["music_file"]; self.music_on=self.settings["music_on"]; self.volume=self.settings["volume"]
        self.vlc_instance=self.vlc_player=self.vlc_media=None
        if not os.path.exists(self.music_path): self.music_path=""
        self.content=tk.Frame(self,bg="#DCEBFA"); self.content.pack(fill="both",expand=True)
        self.buat_header(); self.buat_konten()

    def L(self,p,t="",**kw): return tk.Label(p,text=t,**kw)
    def B(self,p,t="",cmd=None,**kw): return tk.Button(p,text=t,command=cmd,relief="flat",cursor="hand2",**kw)
    def F(self,p,**kw): return tk.Frame(p,**kw)
    def q(self,sql,args=(),one=False):
        try:
            with sqlite3.connect(self.db_path) as c:
                return c.execute(sql,args).fetchone() if one else c.execute(sql,args).fetchall()
        except: return None if one else []
    def tables(self):
        return [r[0] for r in self.q("SELECT name FROM sqlite_master WHERE type='table'") or []]

    def muat_pengaturan(self):
        try: data=json.load(open(self.settings_path,encoding="utf-8"))
        except: data={}
        data.setdefault("music_on",False); data.setdefault("volume",50)
        data.setdefault("music_file",os.path.join(self.music_dir,"Disney Piano.mp3"))
        return data
    def simpan_pengaturan(self):
        try: json.dump(self.settings,open(self.settings_path,"w",encoding="utf-8"),indent=4,ensure_ascii=False)
        except Exception as e: messagebox.showerror("Pengaturan Error",str(e))
    def tampilkan_pengaturan(self): SettingsWindow(self)

    def buat_header(self):
        h=self.F(self.content,bg="#28558F",height=82); h.pack(fill="x"); h.pack_propagate(False)
        self.L(h,"🎓 CAMPUS LIFE",font=("Segoe UI Emoji",23,"bold"),bg="#28558F",fg="white").pack(side="left",padx=28)
        self.L(h,"Manage Your Campus Life Better",font=("Arial",10),bg="#28558F",fg="#EAF3FF").pack(side="left")
        self.B(h,"⚙ Pengaturan",self.tampilkan_pengaturan,bg="#4776B5",fg="white",padx=14,pady=8).pack(side="right",padx=(5,22),pady=20)

    def buat_konten(self):
        w=self.F(self.content,bg="#DCEBFA"); w.pack(fill="both",expand=True)
        self.canvas=tk.Canvas(w,bg="#DCEBFA",highlightthickness=0)
        self.canvas.pack(side="left",fill="both",expand=True)
        self.area=self.F(self.canvas,bg="#DCEBFA"); win=self.canvas.create_window((0,0),window=self.area,anchor="nw")
        self.area.bind("<Configure>",lambda e:self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",lambda e:self.canvas.itemconfigure(win,width=e.width))
        self.canvas.bind("<Enter>",lambda e:self.canvas.bind_all("<MouseWheel>",self._scroll))
        self.canvas.bind("<Leave>",lambda e:self.canvas.unbind_all("<MouseWheel>"))
        hero=self.F(self.area,bg="white",highlightbackground="white",highlightthickness=2); hero.pack(fill="x",padx=25,pady=(16,12))
        jam=datetime.now().hour; sapaan="Selamat Pagi" if jam<11 else "Selamat Siang" if jam<15 else "Selamat Sore" if jam<18 else "Selamat Malam"
        self.L(hero,f"{sapaan}, {self.username}! 👋",font=("Segoe UI Emoji",22,"bold"),bg="white",fg="#123B73").pack(anchor="w",padx=20,pady=(14,2))
        now=datetime.now()
        tgl_indo=f"{HARI[now.weekday()]}, {now.day} {BULAN[now.month-1]} {now.year}  •  "+random.choice(MOTIVASI)
        self.L(hero,tgl_indo,font=("Segoe UI Emoji",11),bg="white",fg="#244D7B").pack(anchor="w",padx=20,pady=(0,4))
        self.lbl_ringkas=self.L(hero,"",font=("Arial",10,"bold"),bg="white",fg="#1D4ED8"); self.lbl_ringkas.pack(anchor="w",padx=20,pady=(0,12))
        self.buat_statistik(); self.buat_menu_grid(); self.buat_panel_bawah()

    def _scroll(self,e): self.canvas.yview_scroll(int(-e.delta/120),"units")
    def panel_kaca(self,p,w="#F2F8FF"): return self.F(p,bg=w,highlightbackground="white",highlightthickness=2)

    def buat_menu_grid(self):
        grid=self.F(self.area,bg="#DCEBFA"); grid.pack(fill="x",padx=24,pady=(0,15))
        for i,(ikon,nama,desc,w,aksi) in enumerate([
            ("📝","Notes","Catat materi dan ide kuliah","#2563EB",self.on_notes),
            ("🗓️","Jadwal Kuliah","Lihat jadwal kuliah dan kelas","#16A34A",self.on_jadwal),
            ("📚","Perpustakaan Mini","Kelola buku dan materi kuliah","#D97706",self.on_perpustakaan),
            ("💗","Kesehatan","Pantau kebiasaan dan kesehatan","#DB2777",self.on_health)]):

            card=self.panel_kaca(grid,w); card.grid(row=0,column=i,sticky="nsew",padx=6,pady=4)
            card.configure(cursor="hand2")
            self.L(card,ikon,font=("Segoe UI Emoji",32),bg=w).pack(pady=(18,3))
            self.L(card,nama,font=("Arial",14,"bold"),bg=w,fg="white").pack(pady=(0,4))
            self.L(card,desc,font=("Arial",9),bg=w,fg="white",wraplength=220,justify="center").pack(padx=8,pady=(0,18),fill="x")

            def buka(e=None, a=aksi):
                (a or self.belum_tersedia)()
            card.bind("<Button-1>", buka)
            for anak in card.winfo_children():
                anak.bind("<Button-1>", buka)
                anak.configure(cursor="hand2")
            grid.grid_columnconfigure(i,weight=1,uniform="menu")

    def buat_statistik(self):
        if hasattr(self, 'frame_statistik'):
            try:
                self.frame_statistik.destroy()
            except:
                pass
        self.frame_statistik = self.F(self.area, bg="#DCEBFA")
        self.frame_statistik.pack(fill="x", padx=24, pady=(0, 15))

        try: jml_jadwal = self.q("SELECT COUNT(*) FROM jadwal WHERE username=?", (self.username,), 1)[0]
        except: jml_jadwal = 0
        try: jml_buku = self.q("SELECT COUNT(*) FROM perpustakaan WHERE username=?", (self.username,), 1)[0]
        except: jml_buku = 0
        try: jml_selesai = self.q("SELECT COUNT(*) FROM perpustakaan WHERE username=? AND status='Selesai'", (self.username,), 1)[0]
        except: jml_selesai = 0
        try: jml_notes = self.q("SELECT COUNT(*) FROM notes WHERE username=?", (self.username,), 1)[0]
        except: jml_notes = 0

        for teks, angka, warna in [
            ("Jadwal Kuliah", jml_jadwal, "#2563EB"),
            ("Buku di Perpustakaan", jml_buku, "#D97706"),
            ("Buku Selesai Dibaca", jml_selesai, "#16A34A"),
            ("Total Catatan", jml_notes, "#DB2777"),
        ]:
            card = self.F(self.frame_statistik, bg="white", highlightbackground="white", highlightthickness=2)
            card.pack(side="left", fill="x", expand=True, padx=6)
            self.L(card, str(angka), font=("Segoe UI Emoji", 20, "bold"), bg="white", fg=warna).pack(pady=(10, 0))
            self.L(card, teks, font=("Arial", 9), bg="white", fg="#64748B").pack(pady=(0, 10))

        try:
            self.lbl_ringkas.config(text=f"📅 {jml_jadwal} jadwal • 📚 {jml_buku} buku • 📝 {jml_notes} catatan")
        except: pass

    def refresh(self):
        try: self.buat_statistik()
        except: pass
        try: self.update_panel_bawah()
        except: pass

    def buat_panel_bawah(self):
        bawah=self.F(self.area,bg="#DCEBFA"); bawah.pack(fill="both",expand=True,padx=24,pady=(0,20)); self.panel_frames=[]
        for i in range(3):
            p=self.panel_kaca(bawah,"#FFF4F5" if i==1 else "#F4F8FF"); p.grid(row=0,column=i,sticky="nsew",padx=6,pady=4); bawah.grid_columnconfigure(i,weight=1,uniform="panel"); self.panel_frames.append(p)
        self.update_panel_bawah()
    def update_panel_bawah(self):
        for p in self.panel_frames:
            for w in p.winfo_children(): w.destroy()
        self.panel_jadwal(self.panel_frames[0]); self.panel_bacaan(self.panel_frames[1]); self.panel_aktivitas(self.panel_frames[2])
    def _judul(self,p,t,c): self.L(p,t,font=("Segoe UI Emoji",12,"bold"),bg=p["bg"],fg=c).pack(anchor="w",padx=13,pady=(12,8))
    def _isi(self,p,t,c="#475569"): self.L(p,t,bg=p["bg"],fg=c,font=("Segoe UI Emoji",9),justify="left",wraplength=270).pack(anchor="w",padx=14,pady=3)

    def panel_jadwal(self,p):
        self._judul(p,"📅 Jadwal Kuliah Hari Ini","#123B73")
        hari={"Monday":"Senin","Tuesday":"Selasa","Wednesday":"Rabu","Thursday":"Kamis","Friday":"Jumat","Saturday":"Sabtu","Sunday":"Minggu"}.get(datetime.now().strftime("%A"))
        rows=self.q("SELECT jam,matkul,ruangan,dosen FROM jadwal WHERE username=? AND hari=? ORDER BY jam LIMIT 4",(self.username,hari))
        if not rows: self._isi(p,"Tidak ada kuliah hari ini.\nSantai dulu! 🎉","#64748B"); return
        now=datetime.now().strftime("%H:%M")
        for jam,mk,ru,dosen in rows:
            jam_mulai = jam.split(" - ")[0] if " - " in jam else jam
            jam_selesai = jam.split(" - ")[1] if " - " in jam else jam
            ikon="✅" if jam_selesai<now else "🔵 SEDANG JALAN" if jam_mulai<=now<=jam_selesai else "⏳"
            self._isi(p,f"{ikon} {jam} {mk}\n📍 {ru or '-'} • {dosen or '-'}","#243B5A")

    def panel_bacaan(self,p):
        self._judul(p,"📚 Lagi Dibaca - Perpustakaan Mini","#9D3447")
        rows=self.q("SELECT judul,penulis,rating FROM perpustakaan WHERE username=? AND status='Lagi Dibaca' ORDER BY id DESC LIMIT 3",(self.username,))
        if not rows: self._isi(p,"Belum ada buku yang lagi dibaca.\nYuk tambah buku di Perpustakaan Mini! 📖","#713744"); return
        for judul,penulis,rating in rows:
            bintang = "⭐" * (rating or 0)
            self._isi(p,f"• {judul}\n✍️ {penulis or '-'} {bintang}","#713744")

    def panel_aktivitas(self,p):
        self._judul(p,"🕘 Aktivitas Terbaru","#123B73"); items=[]; t=self.tables()
        if "jadwal" in t:
            r=self.q("SELECT matkul,hari FROM jadwal WHERE username=? ORDER BY id DESC LIMIT 1",(self.username,),1)
            if r: items.append(f"🗓️ Jadwal terbaru: {r[0]}\nHari {r[1]}")
        if "perpustakaan" in t:
            r=self.q("SELECT judul,status FROM perpustakaan WHERE username=? ORDER BY id DESC LIMIT 1",(self.username,),1)
            if r: items.append(f"📚 Buku terbaru: {r[0]}\nStatus: {r[1]}")
        if "notes" in t:
            r=self.q("SELECT judul FROM notes WHERE username=? ORDER BY id DESC LIMIT 1",(self.username,),1)
            if r: items.append(f"📝 Catatan terbaru: {r[0]}")
        if "health_daily" in t:
            r=self.q("SELECT tanggal,mood FROM health_daily WHERE username=? ORDER BY tanggal DESC LIMIT 1",(self.username,),1)
            if r: items.append(f"💚 Kesehatan terakhir: {r[0]} (mood {r[1] or '-'})")
        if not items: items=["Belum ada aktivitas.\nCoba tambah jadwal / buku / catatan dulu ya! 🌱"]
        for x in items[:3]: self._isi(p,x)

    def toggle_musik(self,aktif):
        self.music_on=bool(aktif); self.settings["music_on"]=self.music_on; self.simpan_pengaturan()
        if not self.music_on: self.hentikan_musik(); return
        if not self.music_path or not os.path.exists(self.music_path):
            self.music_on=False; self.settings["music_on"]=False; self.simpan_pengaturan(); messagebox.showwarning("Musik","File musik tidak ditemukan."); return
        try:
            self.hentikan_musik()
            if self.vlc_instance is None: self.vlc_instance=vlc.Instance("--no-video","--quiet")
            self.vlc_player=self.vlc_instance.media_player_new(); self.vlc_media=self.vlc_instance.media_new(self.music_path)
            self.vlc_media.add_option(":input-repeat=-1"); self.vlc_player.set_media(self.vlc_media); self.vlc_player.audio_set_volume(self.volume)
            if self.vlc_player.play()==-1: raise RuntimeError("VLC gagal memutar musik.")
        except Exception as e:
            self.music_on=False; self.settings["music_on"]=False; self.simpan_pengaturan(); self.hentikan_musik(); messagebox.showerror("Musik Error",str(e))
    def pilih_musik(self,path):
        self.music_path=path; self.settings["music_file"]=path; self.simpan_pengaturan()
        if self.music_on: self.toggle_musik(True)
    def hentikan_musik(self):
        if self.vlc_player: self.vlc_player.stop(); self.vlc_player.release(); self.vlc_player=None
        if self.vlc_media: self.vlc_media.release(); self.vlc_media=None
    def ubah_volume(self,nilai):
        self.volume=int(float(nilai)); self.settings["volume"]=self.volume; self.simpan_pengaturan()
        if self.vlc_player: self.vlc_player.audio_set_volume(self.volume)
    def tampilkan_profil(self):
        p=tk.Toplevel(self); p.title("Profil Pengguna"); p.geometry("350x250"); p.resizable(False,False); p.configure(bg="white")
        self.L(p,"Profil Pengguna",font=("Arial",18,"bold"),bg="white",fg="#263B63").pack(pady=25)
        self.L(p,f"Username: {self.username}",font=("Arial",12),bg="white").pack(pady=10)
        self.B(p,"Tutup",p.destroy,bg="#365B9D",fg="white",padx=14,pady=7).pack(pady=20)
    def logout(self):
        self.music_on=False; self.hentikan_musik()
        if self.vlc_instance: self.vlc_instance.release(); self.vlc_instance=None
        self.on_logout()
    def belum_tersedia(self): messagebox.showinfo("Informasi","Fitur ini akan segera tersedia!")