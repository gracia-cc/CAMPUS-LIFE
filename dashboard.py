import tkinter as tk, os, json, sqlite3, random, vlc
from tkinter import messagebox
from datetime import datetime, date, timedelta # [DIPERBAIKI] tambah date, timedelta buat hitung streak
from settings import SettingsWindow

MOTIVASI=["Konsisten 1% tiap hari > semangat 100% sekali doang. 💪",
          "Tugas yang ditunda itu bunganya stres. Cicil 10 menit aja dulu. 📚","Minum air dulu, baru lanjut ngerjain. 💧","Kamu gak harus sempurna, yang penting jalan. 🚀","Fokus 25 menit, istirahat 5 menit. Ulangi. 🍅"]
HARI=["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
BULAN=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]

def rupiah(n):
    try: return f"Rp {int(float(n)):,}".replace(",",".")
    except: return "Rp 0"

class DashboardPage(tk.Frame):
    def __init__(self,master,username,on_logout,on_todo=None,on_notes=None,on_finance=None,on_health=None):
        super().__init__(master,bg="#DCEBFA")
        self.username,self.on_logout=username,on_logout
        self.on_todo,self.on_notes,self.on_finance,self.on_health=on_todo,on_notes,on_finance,on_health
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

    def ambil_statistik(self):
        t=self.tables(); aktif=selesai=saldo=streak=0; saldo_teks="Belum ada data keuangan"
        streak_teks="Belum tercatat"
        if "tugas" in t:
            selesai=self.q("SELECT COALESCE(SUM(selesai),0) FROM tugas WHERE username=?",(self.username,),1)[0]
            aktif=self.q("SELECT COUNT(*) FROM tugas WHERE username=? AND selesai=0",(self.username,),1)[0]
        for tbl in ("keuangan","finance","transaksi"):
            if tbl in t:
                try:
                    masuk=self.q(f"SELECT COALESCE(SUM(jumlah),0) FROM {tbl} WHERE username=? AND LOWER(jenis) IN ('pemasukan','masuk','income')",(self.username,),1)[0]
                    keluar=self.q(f"SELECT COALESCE(SUM(jumlah),0) FROM {tbl} WHERE username=? AND LOWER(jenis) IN ('pengeluaran','keluar','expense')",(self.username,),1)[0]
                    saldo=int(masuk)-int(keluar); saldo_teks=f"Masuk {rupiah(masuk)} • Keluar {rupiah(keluar)}"; break
                except: pass

        if "health_habits" in t:
            rows=self.q("SELECT DISTINCT tanggal FROM health_habits WHERE username=? AND selesai=1",(self.username,))
            tanggal_set=set()
            for (tgl_str,) in rows:
                try: tanggal_set.add(date.fromisoformat(tgl_str))
                except: pass
            hari=date.today()
            while hari in tanggal_set:
                streak+=1
                hari-=timedelta(days=1)
            streak_teks=f"{streak} hari tercatat" if streak else "Belum tercatat"
        elif "health_daily" in t:
            rows=self.q("SELECT tanggal,mood,water_glasses FROM health_daily WHERE username=? ORDER BY tanggal DESC LIMIT 7",(self.username,))
            streak=len(rows)
            streak_teks=f"{streak} hari tercatat" if streak else "Belum tercatat"
        return aktif,selesai,rupiah(saldo),streak,saldo_teks,streak_teks,saldo

    def buat_statistik(self):
        bar=self.F(self.area,bg="#DCEBFA"); bar.pack(fill="x",padx=25,pady=(0,12))
        d=self.ambil_statistik(); self.stat_labels=[]; self.stat_subs=[]; self.stat_bars=[]
        for i,(ikon,angka,nama,w,fg) in enumerate([("📋",d[0],"Tugas Aktif","#EAF3FF","#1D4ED8"),("✅",d[1],"Tugas Selesai","#E5FAF4","#059669"),("💰",d[2],"Sisa Saldo","#FFF2E8","#D97706"),("🔥",d[3],"Streak Sehat (hari)","#FCE7F3","#DB2777")]):
            card=self.panel_kaca(bar,w); card.grid(row=0,column=i,sticky="nsew",padx=6)
            self.L(card,ikon,font=("Segoe UI Emoji",23),bg=w).pack(side="left",padx=(15,8),pady=12)
            kol=self.F(card,bg=w); kol.pack(side="left",fill="x",expand=True,padx=5,pady=8)
            lb=self.L(kol,str(angka),font=("Arial",19,"bold"),bg=w,fg="#123B73"); lb.pack(anchor="w")
            self.L(kol,nama,font=("Arial",9),bg=w,fg="#45617F").pack(anchor="w")
            sub=self.L(kol,"",font=("Arial",8),bg=w,fg="#64748B"); sub.pack(anchor="w")
            bb=self.F(kol,bg="#E2E8F0",height=5); bb.pack(fill="x",pady=(4,0)); bb.pack_propagate(False)
            pb=self.F(bb,bg=fg); pb.place(relheight=1,relwidth=0)
            self.stat_labels.append(lb); self.stat_subs.append(sub); self.stat_bars.append(pb); bar.grid_columnconfigure(i,weight=1)
        self.perbarui_statistik_tampilan(d)

    def perbarui_statistik_tampilan(self,d):
        total=d[0]+d[1]; persen=int(d[1]/total*100) if total else 0
        for lb,v in zip(self.stat_labels,(str(d[0]),str(d[1]),d[2],str(d[3]))): lb.config(text=v)
        self.stat_subs[0].config(text=f"{total} total tugas"); self.stat_subs[1].config(text=f"{persen}% selesai")
        self.stat_subs[2].config(text=d[4]); self.stat_subs[3].config(text=d[5])
        self.stat_bars[0].place(relwidth=(d[0]/total if total else 0))
        self.stat_bars[1].place(relwidth=persen/100); self.stat_bars[2].place(relwidth=0.7 if d[6]>=0 else 0.3); self.stat_bars[3].place(relwidth=min(1,d[3]/7))
        self.lbl_ringkas.config(text=f"Hari ini: {d[0]} tugas aktif • {d[1]} selesai • Sisa saldo {d[2]}")
    def buat_statistik_refresh(self): self.perbarui_statistik_tampilan(self.ambil_statistik())

    def hitung_sisa(self,dl):
        try:
            dt=datetime.strptime(dl,"%Y-%m-%d %H:%M"); s=(dt-datetime.now()).total_seconds()
            if s<0: return "⛔ TERLAMBAT"
            h,j=int(s//86400),int((s%86400)//3600); return f"⏳ Sisa {h} hari {j} jam" if h else f"⏳ Sisa {j} jam"
        except: return ""
    def refresh_dashboard(self):
        self.buat_statistik_refresh(); self.update_panel_bawah()

    def buat_menu_grid(self):
        grid=self.F(self.area,bg="#DCEBFA"); grid.pack(fill="x",padx=24,pady=(0,15))
        for i,(ikon,nama,desc,w,aksi) in enumerate([
            ("📝","Notes","Catat materi dan ide kuliah","#2563EB",self.on_notes),
            ("✅","To-Do List","Atur tugas dan deadline","#16A34A",self.on_todo),
            ("💰","Finance Tracker","Catat pemasukan dan pengeluaran","#D97706",self.on_finance),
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

    def buat_panel_bawah(self):
        bawah=self.F(self.area,bg="#DCEBFA"); bawah.pack(fill="both",expand=True,padx=24,pady=(0,20)); self.panel_frames=[]
        for i in range(3):
            p=self.panel_kaca(bawah,"#FFF4F5" if i==1 else "#F4F8FF"); p.grid(row=0,column=i,sticky="nsew",padx=6,pady=4); bawah.grid_columnconfigure(i,weight=1,uniform="panel"); self.panel_frames.append(p)
        self.update_panel_bawah()
    def update_panel_bawah(self):
        for p in self.panel_frames:
            for w in p.winfo_children(): w.destroy()
        self.panel_jadwal(self.panel_frames[0]); self.panel_deadline(self.panel_frames[1]); self.panel_aktivitas(self.panel_frames[2])
    def _judul(self,p,t,c): self.L(p,t,font=("Segoe UI Emoji",12,"bold"),bg=p["bg"],fg=c).pack(anchor="w",padx=13,pady=(12,8))
    def _isi(self,p,t,c="#475569"): self.L(p,t,bg=p["bg"],fg=c,font=("Segoe UI Emoji",9),justify="left",wraplength=270).pack(anchor="w",padx=14,pady=3)

    def panel_jadwal(self,p):
        self._judul(p,"📅 Jadwal Kuliah Hari Ini","#123B73")
        hari={"Monday":"Senin","Tuesday":"Selasa","Wednesday":"Rabu","Thursday":"Kamis","Friday":"Jumat","Saturday":"Sabtu","Sunday":"Minggu"}.get(datetime.now().strftime("%A"))
        rows=self.q("SELECT jam_mulai,jam_selesai,mata_kuliah,ruangan FROM jadwal_kuliah WHERE username=? AND hari=? ORDER BY jam_mulai LIMIT 4",(self.username,hari))
        if not rows: self._isi(p,"Tidak ada kuliah hari ini.\nSantai dulu! 🎉","#64748B"); return
        now=datetime.now().strftime("%H:%M")
        for m,s,mk,ru in rows:
            ikon="✅" if s<now else "🔵 SEDANG JALAN" if m<=now<=s else "⏳"
            self._isi(p,f"{ikon} {m} – {s} {mk}\n📍 {ru or '-'}","#243B5A")
    def panel_deadline(self,p):
        self._judul(p,"⏰ Deadline Terdekat","#9D3447")
        rows=self.q("SELECT nama_tugas,mata_kuliah,deadline FROM tugas WHERE username=? AND selesai=0 ORDER BY deadline LIMIT 3",(self.username,))
        if not rows: self._isi(p,"Belum ada tugas aktif.\nTambahkan tugas melalui To-Do List.","#713744"); return
        for n,mk,dl in rows: self._isi(p,f"• {n} ({mk})\n📅 {dl} • {self.hitung_sisa(dl)}","#713744")
    def panel_aktivitas(self,p):
        self._judul(p,"🕘 Aktivitas Terbaru","#123B73"); items=[]; t=self.tables()
        if "tugas" in t:
            r=self.q("SELECT nama_tugas,deadline FROM tugas WHERE username=? ORDER BY id DESC LIMIT 1",(self.username,),1)
            if r: items.append(f"📋 Tugas terbaru: {r[0]}\nDeadline {r[1]}")
        if "health_daily" in t:
            r=self.q("SELECT tanggal,mood FROM health_daily WHERE username=? ORDER BY tanggal DESC LIMIT 1",(self.username,),1)
            if r: items.append(f"💚 Kesehatan terakhir: {r[0]} (mood {r[1] or '-'})")
        for tbl,lb in [("keuangan","Keuangan"),("finance","Keuangan"),("notes","Notes"),("catatan","Notes")]:
            if tbl in t:
                n=self.q(f"SELECT COUNT(*) FROM {tbl} WHERE username=?",(self.username,),1)[0]
                if n: items.append(f"📝 {lb}: {n} data tercatat"); break
        if not items: items=["Belum ada aktivitas.\nCoba tambah tugas / isi kesehatan dulu ya! 🌱"]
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
