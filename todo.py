import tkinter as tk, sqlite3, os, calendar
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

JADWAL_AWAL=[("PD_SENIN","Pemrograman Dasar",3,"semester 1","E2.01.04","Senin","13:00","15:30"),("PD_KAMIS","Pemrograman Dasar",3,"semester 1","E2.01.04","Kamis","13:00","14:40"),("MD_SEL","Matematika Diskrit",3,"semester 1","E2.01.02","Selasa","07:00","09:30"),("AKSO_JUMAT","Arsitektur Komputer dan Sistem Operasi",3,"semester 1","E2.01.09","Jumat","07:00","09:30"),("AM_RABU","Aljabar Matriks",3,"semester 1","E2.01.08","Rabu","13:00","15:30"),("MTK_KAMIS","Matematika Dasar",3,"semester 1","E2.01.06","Kamis","15:30","18:00"),("ING_SEL","Bahasa Inggris",2,"semester 1","VIRTUAL","Selasa","14:40","16:10"),("AGAMA_SENIN","Agama Islam",2,"semester 1","VIRTUAL","Senin","16:20","18:00")]
HARI=["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
BULAN=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
WARNA={"Pemrograman Dasar":"#DBEAFE","Matematika Diskrit":"#FEF3C7","Arsitektur Komputer dan Sistem Operasi":"#FCE7F3","Aljabar Matriks":"#DCFCE7","Matematika Dasar":"#E0E7FF","Bahasa Inggris":"#FFEDD5","Agama Islam":"#D1FAE5"}

def db(): return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)),"database.db"))
def buat_tabel():
    c=db(); c.execute("CREATE TABLE IF NOT EXISTS tugas(id INTEGER PRIMARY KEY AUTOINCREMENT,username TEXT,nama_tugas TEXT,mata_kuliah TEXT,deadline TEXT,selesai INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS jadwal_kuliah(id_jadwal TEXT,username TEXT,mata_kuliah TEXT,sks INTEGER,semester TEXT,ruangan TEXT,hari TEXT,jam_mulai TEXT,jam_selesai TEXT,PRIMARY KEY(id_jadwal,username))")
    cols={r[1] for r in c.execute("PRAGMA table_info(jadwal_kuliah)")}
    if "kelas" in cols and "semester" not in cols: c.execute("ALTER TABLE jadwal_kuliah RENAME COLUMN kelas TO semester")
    c.execute("UPDATE jadwal_kuliah SET semester='semester 1' WHERE semester IN ('2026','2026C')"); c.commit(); c.close()

class TodoPage(tk.Frame):
    def __init__(self,master,username,on_back=None,notifikasi_aktif=True):
        super().__init__(master,bg="#F4F7FC"); self.username,self.on_back,self.notifikasi_aktif=username,on_back,notifikasi_aktif
        self.after_jam=self.after_notifikasi=self.popup_jadwal=self.popup_tugas=self.popup_tugas_tanggal=self.toast_aktif=self.jadwal_terpilih_id=None
        self.peta_tugas_row={}; self.daftar_matkul=[]; self.sudah_diberi_notifikasi=set()
        buat_tabel(); self.siapkan_jadwal_awal()
        now=datetime.now(); self.bulan_kalender,self.tahun_kalender=now.month,now.year; self.tanggal_terpilih=now.strftime("%Y-%m-%d"); self.tampilkan_selesai_var=tk.BooleanVar(value=False)
        self.buat_tampilan(); self.tampilkan_jadwal(); self.tampilkan_tugas(); self.tampilkan_kalender(); self.perbarui_jam()
        self.bind("<Destroy>",self.bersihkan_timer); self.after_notifikasi=self.after(1200,self.cek_notifikasi)
    def L(self,p,t="",**kw): return tk.Label(p,text=t,**kw)
    def B(self,p,t="",cmd=None,**kw): return tk.Button(p,text=t,command=cmd,relief="flat",cursor="hand2",**kw)
    def F(self,p,**kw): return tk.Frame(p,**kw)
    def bersihkan_timer(self,event=None):
        if event and event.widget is not self: return
        for t in (self.after_jam,self.after_notifikasi):
            if t:
                try: self.after_cancel(t)
                except tk.TclError: pass
        if self.toast_aktif and self.toast_aktif.winfo_exists():
            try: self.toast_aktif.destroy()
            except tk.TclError: pass
    def siapkan_jadwal_awal(self):
        c=db(); n=c.execute("SELECT COUNT(*) FROM jadwal_kuliah WHERE username=?",(self.username,)).fetchone()[0]
        if n==0:
            for j in JADWAL_AWAL: c.execute("INSERT OR IGNORE INTO jadwal_kuliah VALUES(?,?,?,?,?,?,?,?,?)",(j[0],self.username,*j[1:]))
            c.commit()
        c.close()
    def kembali(self):
        if self.on_back: self.on_back()
        else: self.destroy()
    def buat_tampilan(self):
        s=ttk.Style(); s.theme_use("clam"); s.configure("Treeview.Heading",font=("Arial",10,"bold"),background="#DCEAE2",foreground="#173F3C",relief="flat"); s.configure("Treeview",font=("Arial",10),rowheight=35,background="#FFFEFA",foreground="#263C39",fieldbackground="#FFFEFA",borderwidth=0); s.map("Treeview",background=[("selected","#C6DDD1")],foreground=[("selected","#173F3C")])
        self.configure(bg="#F7F5EF")
        hdr=self.F(self,bg="white",height=82); hdr.pack(fill="x"); hdr.pack_propagate(False)
        logo=self.F(hdr,bg="#FFFEFA"); logo.pack(side="left",padx=(18,12))
        self.L(logo,"🎓",font=("Arial",29,"bold"),bg="#28736B",fg="#FFFEFA").pack(side="left",padx=(0,8)); self.L(logo,"CAMPUS LIFE",font=("Arial",11,"bold"),bg="#FFFEFA",fg="#173F3C").pack(side="left")
        self.F(hdr,bg="#D9E2DA",width=2,height=48).pack(side="left",padx=12)
        jud=self.F(hdr,bg="#FFFEFA"); jud.pack(side="left",fill="y",pady=12)
        self.L(jud,"☑  To-Do & Jadwal Kuliah",font=("Arial",17,"bold"),bg="#FFFEFA",fg="#173F3C").pack(anchor="w"); self.L(jud,"Atur tugasmu, kelola jadwalmu, raih prestasimu! ✨",font=("Arial",9),bg="#FFFEFA",fg="#71827B").pack(anchor="w",pady=(2,0))
        self.label_ringkasan=self.L(hdr,"",font=("Arial",9,"bold"),bg="#E5F0E8",fg="#28736B",padx=15,pady=10); self.label_ringkasan.pack(side="right",padx=18)
        self.B(hdr,"← Kembali",self.kembali,bg="#E8F0E9",fg="#28736B",font=("Arial",9,"bold"),padx=10,pady=7).pack(side="right",padx=(0,10))
        self.banner_notif=self.F(self,bg="#FFF0D9",highlightbackground="#F2C77C",highlightthickness=1); self.label_banner_notif=self.L(self.banner_notif,"",bg="#FFF0D9",fg="#986019",font=("Arial",10,"bold"),anchor="w",justify="left"); self.label_banner_notif.pack(side="left",fill="x",expand=True,padx=14,pady=8); self.B(self.banner_notif,"✕",lambda: self.banner_notif.pack_forget(),bg="#FFF0D9",fg="#986019",font=("Arial",10,"bold")).pack(side="right",padx=10)
        self.wadah=self.F(self,bg="#F7F5EF"); self.wadah.pack(fill="both",expand=True)
        # --- PERBAIKAN: scrollbar dihapus, scroll pake mouse aja ---
        self.canvas_scroll=tk.Canvas(self.wadah,bg="#F7F5EF",highlightthickness=0)
        self.canvas_scroll.pack(side="left",fill="both",expand=True)
        self.canvas_scroll.bind_all("<MouseWheel>",lambda e: self.canvas_scroll.yview_scroll(int(-1*(e.delta/120)),"units"))
        self.frame_scroll=self.F(self.canvas_scroll,bg="#F7F5EF"); win=self.canvas_scroll.create_window((0,0),window=self.frame_scroll,anchor="nw")
        self.frame_scroll.bind("<Configure>",lambda e: self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all"))); self.canvas_scroll.bind("<Configure>",lambda e: self.canvas_scroll.itemconfigure(win,width=e.width))
        hero=self.F(self.frame_scroll,bg="#F7F5EF"); hero.pack(fill="x",padx=14,pady=14)
        kiri=self.F(hero,bg="#28736B",highlightbackground="#DADFD7",highlightthickness=1); kiri.pack(side="left",fill="both",expand=True,padx=4)
        self.L(kiri,"◷  WAKTU SEKARANG",bg="#28736B",fg="white",font=("Arial",10,"bold")).pack(anchor="w",padx=17,pady=(16,8))
        self.label_jam=self.L(kiri,"00:00:00",bg="#28736B",fg="white",font=("Arial",31,"bold")); self.label_jam.pack(anchor="w",padx=17)
        self.label_tanggal=self.L(kiri,"",bg="#28736B",fg="#E1F2E8",font=("Arial",9)); self.label_tanggal.pack(anchor="w",padx=17,pady=(4,13))
        f=self.F(kiri,bg="#E5F0E8"); f.pack(fill="x",padx=10,pady=(0,10)); self.frame_tugas_hari_ini=f
        self.L(f,"🔥 Tugas Hari Ini",bg="#E5F0E8",fg="#28736B",font=("Arial",9,"bold")).pack(anchor="w",padx=9,pady=(6,2)); self.label_tugas_hari_ini=self.L(f,"",bg="#E5F0E8",fg="#365B50",font=("Arial",8),anchor="w",justify="left",wraplength=210); self.label_tugas_hari_ini.pack(anchor="w",padx=9,pady=(0,6))
        prog=self.F(hero,bg="white",highlightbackground="#DADFD7",highlightthickness=1); prog.pack(side="left",fill="both",expand=True,padx=4)
        self.L(prog,"▥  PROGRESS TUGAS",bg="white",fg="#28736B",font=("Arial",10,"bold")).pack(anchor="w",padx=16,pady=(19,12))
        self.label_progress_persen=self.L(prog,"0%",bg="white",fg="#205D55",font=("Arial",32,"bold")); self.label_progress_persen.pack(anchor="w",padx=16)
        bb=self.F(prog,bg="#E5E9E4",height=14); bb.pack(fill="x",padx=16,pady=13); bb.pack_propagate(False); self.bar_progress=self.F(bb,bg="#398C78"); self.bar_progress.place(relx=0,rely=0,relheight=1,relwidth=0)
        self.label_progress=self.L(prog,"0 dari 0 tugas selesai",bg="white",fg="#64766D",font=("Arial",9)); self.label_progress.pack(anchor="w",padx=16,pady=(0,20))
        kal=self.F(hero,bg="white",highlightbackground="#DADFD7",highlightthickness=1); kal.pack(side="left",fill="both",expand=True,padx=4)
        self.L(kal,"▦  KALENDER",bg="white",fg="#28736B",font=("Arial",10,"bold")).pack(anchor="w",padx=12,pady=(13,6))
        nav=self.F(kal,bg="white"); nav.pack(fill="x",padx=9)
        self.B(nav,"‹",self.bulan_sebelumnya,bg="#E8F0E9",fg="#28736B",font=("Arial",12,"bold"),width=2).pack(side="left"); self.label_bulan=self.L(nav,"",bg="white",fg="#173F3C",font=("Arial",10,"bold")); self.label_bulan.pack(side="left",expand=True); self.B(nav,"›",self.bulan_berikutnya,bg="#E8F0E9",fg="#28736B",font=("Arial",12,"bold"),width=2).pack(side="left")
        self.B(kal,"Hari Ini",self.lompat_hari_ini,bg="#E5F0E8",fg="#28736B",font=("Arial",8,"bold")).pack(anchor="e",padx=10,pady=(5,0))
        self.frame_kalender=self.F(kal,bg="white"); self.frame_kalender.pack(padx=7,pady=(3,13))
        kan=self.F(hero,bg="white",highlightbackground="#DADFD7",highlightthickness=1); kan.pack(side="left",fill="both",expand=True,padx=4)
        self.L(kan,"♟  DEADLINE TERDEKAT",bg="white",fg="#B85B52",font=("Arial",10,"bold")).pack(anchor="w",padx=12,pady=(13,7)); self.label_deadline_terdekat=self.L(kan,"Tidak ada tugas aktif.",bg="#FCEAE5",fg="#714D43",font=("Arial",9),justify="left",anchor="w",padx=10,pady=9,wraplength=210); self.label_deadline_terdekat.pack(fill="x",padx=9)
        self.F(kan,bg="#E8E5DB",height=1).pack(fill="x",padx=10,pady=8); self.L(kan,"▣  JADWAL BESOK",bg="white",fg="#28736B",font=("Arial",10,"bold")).pack(anchor="w",padx=12,pady=(0,6)); self.label_jadwal_besok=self.L(kan,"Tidak ada kuliah besok.",bg="#E8F0E9",fg="#365B50",font=("Arial",9),justify="left",anchor="w",padx=10,pady=8,wraplength=210); self.label_jadwal_besok.pack(fill="x",padx=9)
        self.frame_hari_ini=self.F(kan,bg="#FFF2D9"); self.frame_hari_ini.pack(fill="x",padx=9,pady=9); self.L(self.frame_hari_ini,"📚 Kuliah Hari Ini",bg="#FFF2D9",fg="#916B2E",font=("Arial",9,"bold")).pack(anchor="w",padx=9,pady=(6,2)); self.label_hari_ini=self.L(self.frame_hari_ini,"",bg="#FFF2D9",fg="#6E5B3E",font=("Arial",8),anchor="w",justify="left",wraplength=210); self.label_hari_ini.pack(anchor="w",padx=9,pady=(0,6))
        konten=self.F(self.frame_scroll,bg="#F7F5EF"); konten.pack(fill="both",expand=True,padx=18,pady=(0,15))
        pt=self.F(konten,bg="white",highlightbackground="#DADFD7",highlightthickness=1); pt.pack(fill="x",pady=(0,14)); tb=self.F(pt,bg="#28736B"); tb.pack(fill="x"); self.L(tb,"☑  TO-DO LIST",bg="#28736B",fg="white",font=("Arial",12,"bold")).pack(side="left",padx=15,pady=11)
        for teks,fn,warn,wt in [("＋ Tambah Tugas",self.buka_popup_tambah_tugas,"#205D55","white"),("✓ Selesaikan",self.selesaikan_tugas_terpilih,"#D6EBDD","#365B50"),("▤ Hapus",self.hapus_tugas,"#F8DDDA","#8F4540")]: self.B(tb,teks,fn,bg=warn,fg=wt,font=("Arial",9,"bold"),padx=10,pady=7).pack(side="left",padx=4,pady=6)
        tk.Checkbutton(tb,text="Tampilkan yang selesai",variable=self.tampilkan_selesai_var,command=self.tampilkan_tugas,bg="#28736B",fg="white",activebackground="#28736B",activeforeground="white",selectcolor="#205D55",font=("Arial",8)).pack(side="right",padx=10)
        self.L(pt,"Pilih tugas, lalu gunakan tombol aksi atau klik dua kali untuk mengubah status.",bg="white",fg="#84918A",font=("Arial",8)).pack(anchor="w",padx=13,pady=(10,5))
        self.tabel_tugas=ttk.Treeview(pt,columns=("nama","matkul","deadline","status"),show="headings",height=7)
        for col,jud,leb,pos in [("nama","Nama Tugas",260,"w"),("matkul","Mata Kuliah",230,"w"),("deadline","Deadline",160,"center"),("status","Status & Sisa Waktu",270,"w")]: self.tabel_tugas.heading(col,text=jud); self.tabel_tugas.column(col,width=leb,anchor=pos)
        self.tabel_tugas.pack(fill="x",padx=12,pady=(0,13)); self.tabel_tugas.bind("<Double-1>",self.double_klik_tugas)
        pj=self.F(konten,bg="white",highlightbackground="#DADFD7",highlightthickness=1); pj.pack(fill="both",expand=True); tj=self.F(pj,bg="#28736B"); tj.pack(fill="x"); self.L(tj,"▦  JADWAL KULIAH",bg="#28736B",fg="white",font=("Arial",12,"bold")).pack(side="left",padx=15,pady=11); self.B(tj,"✎ Edit Jadwal",self.buka_popup_jadwal,bg="#F4F0E5",fg="#28736B",font=("Arial",9,"bold"),padx=13,pady=7).pack(side="right",padx=10,pady=6)
        self.L(pj,"Pilih salah satu jadwal untuk melihat atau mengubah informasi kuliah.",bg="white",fg="#84918A",font=("Arial",8)).pack(anchor="w",padx=13,pady=(10,6))
        self.tabel_jadwal=ttk.Treeview(pj,columns=("matkul","sks","semester","ruangan","hari","waktu"),show="headings",height=8)
        for col,jud,leb,pos in [("matkul","Mata Kuliah",290,"w"),("sks","SKS",55,"center"),("semester","semester",85,"center"),("ruangan","Ruangan",110,"center"),("hari","Hari",100,"center"),("waktu","Jam Kuliah",150,"center")]: self.tabel_jadwal.heading(col,text=jud); self.tabel_jadwal.column(col,width=leb,anchor=pos)
        self.tabel_jadwal.pack(fill="both",expand=True,padx=12,pady=(0,7)); self.tabel_jadwal.bind("<<TreeviewSelect>>",self.pilih_jadwal); self.tabel_jadwal.bind("<Double-1>",lambda e: self.buka_popup_jadwal())
        self.label_pesan_jadwal=self.L(pj,"Pilih salah satu baris jadwal untuk mengedit.",bg="white",fg="#71827B",font=("Arial",9)); self.label_pesan_jadwal.pack(anchor="w",padx=13,pady=(0,11))
    def perbarui_jam(self):
        if not self.winfo_exists(): return
        now=datetime.now(); self.label_jam.config(text=now.strftime("%H:%M:%S")); self.label_tanggal.config(text=f"{HARI[now.weekday()]}, {now.day} {BULAN[now.month-1]} {now.year}")
        if now.second==0: self.tampilkan_tugas()
        self.after_jam=self.after(1000,self.perbarui_jam)
    def ambil_tanggal_bertugas(self):
        c=db(); rows=c.execute("SELECT deadline FROM tugas WHERE username=?",(self.username,)).fetchall(); c.close(); hasil={}; now=datetime.now()
        for (d,) in rows:
            try: w=datetime.strptime(d,"%Y-%m-%d %H:%M")
            except ValueError: continue
            t=w.strftime("%Y-%m-%d"); hasil[t]="terlambat" if w<now else "dekat" if w-now<=timedelta(days=2) else "segera" if w-now<=timedelta(days=5) else hasil.get(t)
            if t in hasil and hasil[t] is None: del hasil[t]
        return {k:v for k,v in hasil.items() if v}
    def tampilkan_kalender(self):
        for w in self.frame_kalender.winfo_children(): w.destroy()
        self.label_bulan.config(text=f"{BULAN[self.bulan_kalender-1]} {self.tahun_kalender}")
        for col,n in enumerate(["Sen","Sel","Rab","Kam","Jum","Sab","Min"]): self.L(self.frame_kalender,n,bg="white",fg="#DC2626" if col==6 else "#475569",font=("Arial",8,"bold"),width=5).grid(row=0,column=col,padx=1,pady=2)
        today=datetime.now().strftime("%Y-%m-%d"); peta=self.ambil_tanggal_bertugas()
        for baris,minggu in enumerate(calendar.monthcalendar(self.tahun_kalender,self.bulan_kalender),1):
            for col,tgl in enumerate(minggu):
                if tgl==0: continue
                tl=f"{self.tahun_kalender:04d}-{self.bulan_kalender:02d}-{tgl:02d}"; st=peta.get(tl)
                bg,fg=("#28736B","white") if tl in (self.tanggal_terpilih,today) else ("#FEE2E2","#B91C1C") if st in ("terlambat","dekat") else ("#FEF3C7","#B45309") if st=="segera" else ("#F8FAFC","#DC2626" if col==6 else "#1E293B")
                self.B(self.frame_kalender,f"{tgl}•" if st else str(tgl),lambda t=tl: self.pilih_tanggal_kalender(t),bg=bg,fg=fg,font=("Arial",8,"bold" if tl in (today,self.tanggal_terpilih) or st else "normal"),width=5).grid(row=baris,column=col,padx=1,pady=1)
    def pilih_tanggal_kalender(self,t): self.tanggal_terpilih=t; self.tampilkan_kalender(); self.tampilkan_tugas_tanggal(t)
    def lompat_hari_ini(self):
        now=datetime.now(); self.bulan_kalender,self.tahun_kalender=now.month,now.year; self.pilih_tanggal_kalender(now.strftime("%Y-%m-%d"))
    def bulan_sebelumnya(self):
        self.bulan_kalender,self.tahun_kalender=(12,self.tahun_kalender-1) if self.bulan_kalender==1 else (self.bulan_kalender-1,self.tahun_kalender); self.tampilkan_kalender()
    def bulan_berikutnya(self):
        self.bulan_kalender,self.tahun_kalender=(1,self.tahun_kalender+1) if self.bulan_kalender==12 else (self.bulan_kalender+1,self.tahun_kalender); self.tampilkan_kalender()
    def tampilkan_tugas_tanggal(self,tanggal):
        c=db(); rows=c.execute("SELECT nama_tugas,mata_kuliah,deadline,COALESCE(selesai,0) FROM tugas WHERE username=? AND substr(deadline,1,10)=? ORDER BY deadline",(self.username,tanggal)).fetchall(); c.close()
        if self.popup_tugas_tanggal and self.popup_tugas_tanggal.winfo_exists(): self.popup_tugas_tanggal.destroy()
        p=tk.Toplevel(self); self.popup_tugas_tanggal=p; p.title(f"Tugas - {tanggal}"); p.configure(bg="white"); p.resizable(False,False); p.transient(self.winfo_toplevel()); p.grab_set(); p.geometry(f"580x390+{max(0,self.winfo_rootx()+(self.winfo_width()-580)//2)}+{max(0,self.winfo_rooty()+(self.winfo_height()-390)//2)}")
        hdr=self.F(p,bg="#28736B"); hdr.pack(fill="x"); self.L(hdr,f"📋  Tugas pada {tanggal}",bg="#28736B",fg="white",font=("Arial",13,"bold"),padx=18,pady=12).pack(anchor="w")
        isi=self.F(p,bg="white",padx=14,pady=12); isi.pack(fill="both",expand=True); tab=ttk.Treeview(isi,columns=("nama","matkul","waktu","status"),show="headings",height=11)
        for cid,jud,leb in [("nama","Nama Tugas",210),("matkul","Mata Kuliah",160),("waktu","Waktu",80),("status","Status",100)]: tab.heading(cid,text=jud); tab.column(cid,width=leb,anchor="w")
        tab.pack(fill="both",expand=True); tab.tag_configure("selesai",background="#DCFCE7",foreground="#166534"); tab.tag_configure("aktif",background="#FECACA",foreground="#991B1B")
        for nama,matkul,dl,sl in rows: tab.insert("","end",values=(nama,matkul,dl[11:] if len(dl)>=16 else "-", "Selesai" if sl else "Belum selesai"),tags=("selesai" if sl else "aktif",))
        if not rows: tab.insert("","end",values=("Tidak ada tugas pada tanggal ini","","",""))
        self.B(p,"Tutup",p.destroy,bg="#E2E8F0",fg="#243247",font=("Arial",9,"bold"),padx=14,pady=7).pack(pady=(10,0))
    def format_sisa(self,sel):
        tot=int(abs(sel.total_seconds())); h,mm=tot//86400,(tot%86400)//3600; mnt=(tot%3600)//60
        return f"{h} hari {mm} jam" if h else f"{mm} jam {mnt} mnt" if mm else f"{max(1,mnt)} menit"
    def evaluasi_status(self,deadline,selesai,now):
        if selesai: return "selesai","✔ Selesai"
        try: w=datetime.strptime(deadline,"%Y-%m-%d %H:%M")
        except ValueError: return "aman","Format deadline tidak standar"
        s=(w-now).total_seconds(); teks=self.format_sisa(w-now)
        return ("terlambat",f"⛔ TERLAMBAT {teks}") if s<0 else ("mendesak",f"🔴 {teks} lagi") if s<=2*86400 else ("segera",f"🟡 {teks} lagi") if s<=5*86400 else ("aman",f"{teks} lagi")
    def tampilkan_tugas(self):
        for i in self.tabel_tugas.get_children(): self.tabel_tugas.delete(i)
        self.peta_tugas_row.clear(); c=db(); kond="" if self.tampilkan_selesai_var.get() else "AND COALESCE(selesai,0)=0"
        rows=c.execute(f"SELECT id,nama_tugas,mata_kuliah,deadline,COALESCE(selesai,0) FROM tugas WHERE username=? {kond} ORDER BY deadline",(self.username,)).fetchall()
        aktif=c.execute("SELECT id,nama_tugas,mata_kuliah,deadline FROM tugas WHERE username=? AND COALESCE(selesai,0)=0 ORDER BY deadline",(self.username,)).fetchall(); total=c.execute("SELECT COUNT(*) FROM tugas WHERE username=?",(self.username,)).fetchone()[0]; done=c.execute("SELECT COUNT(*) FROM tugas WHERE username=? AND COALESCE(selesai,0)=1",(self.username,)).fetchone()[0]; c.close(); now=datetime.now()
        warna={"selesai":("#DCFCE7","#166534"),"terlambat":("#FECACA","#991B1B"),"mendesak":("#FCA5A5","#7F1D1D"),"segera":("#FEF3C7","#854D0E"),"aman":("#FFFEFA","#263C39")}
        for idt,nama,mk,dl,sl in rows:
            tag,st=self.evaluasi_status(dl,sl,now); bg,fg=warna.get(tag,warna["aman"]); nm=f"status_{tag}_{idt}"; self.tabel_tugas.tag_configure(nm,background=bg,foreground=fg); iid=self.tabel_tugas.insert("","end",values=(nama,mk,dl,st),tags=(nm,)); self.peta_tugas_row[iid]={"id":idt,"nama":nama,"matkul":mk,"deadline":dl,"selesai":sl}
        persen=int(done/total*100) if total else 0; self.label_progress_persen.config(text=f"{persen}%"); self.label_progress.config(text=f"{done} dari {total} tugas selesai"); self.bar_progress.place(relx=0,rely=0,relheight=1,relwidth=persen/100)
        if not rows and not self.tampilkan_selesai_var.get(): self.tabel_tugas.insert("","end",values=("🎉 Semua tugas beres!","","",""))
        mend=sum(1 for t in aktif if self.evaluasi_status(t[3],0,now)[0] in ("mendesak","dekat","segera")); terl=sum(1 for t in aktif if self.evaluasi_status(t[3],0,now)[0]=="terlambat")
        hari_ini=[t for t in aktif if t[3].startswith(now.strftime("%Y-%m-%d"))]; self.label_tugas_hari_ini.config(text="  •  ".join(f"{t[1]} ({t[3][11:]})" for t in hari_ini) if hari_ini else "Tidak ada tugas hari ini.")
        self.label_ringkasan.config(text=f"Aktif: {len(aktif)}  |  Mendekati: {mend}  |  Terlewat: {terl}")
        if aktif:
            nama,dl=aktif[0][1],aktif[0][3]
            try:
                w=datetime.strptime(dl,"%Y-%m-%d %H:%M"); sel=w-now; st="Sudah lewat" if sel.total_seconds()<0 else "Deadline mendesak (0-2 hari)" if sel<=timedelta(days=2) else "Segera dikerjakan (3-5 hari)" if sel<=timedelta(days=5) else "Masih ada waktu"; teks=f"{nama}\n{dl}\n{st}"
            except ValueError: teks=f"{nama}\n{dl}"
            self.label_deadline_terdekat.config(text=teks)
        else: self.label_deadline_terdekat.config(text="Tidak ada tugas aktif.\nSantai! 🎉")
        if terl or mend:
            self.label_banner_notif.config(text=f"PENGINGAT: ⛔ {terl} tugas TERLAMBAT • ⚠ {mend} tugas MENDEKATI DEADLINE")
            if not self.banner_notif.winfo_ismapped(): self.banner_notif.pack(fill="x",before=self.wadah)
        elif self.banner_notif.winfo_ismapped(): self.banner_notif.pack_forget()
    def _popup(self,judul,lebar,tinggi):
        p=tk.Toplevel(self); p.title(judul); p.configure(bg="white"); p.resizable(False,False); p.transient(self.winfo_toplevel()); p.grab_set(); p.geometry(f"{lebar}x{tinggi}+{max(0,self.winfo_rootx()+(self.winfo_width()-lebar)//2)}+{max(0,self.winfo_rooty()+(self.winfo_height()-tinggi)//2)}")
        hdr=self.F(p,bg="#28736B"); hdr.pack(fill="x"); self.L(hdr,judul,bg="#28736B",fg="white",font=("Arial",13,"bold"),padx=18,pady=14).pack(anchor="w"); return p
    def buka_popup_tambah_tugas(self):
        if self.popup_tugas and self.popup_tugas.winfo_exists(): self.popup_tugas.lift(); self.popup_tugas.focus_force(); return
        p=self._popup("＋  Tambah Tugas",480,340); self.popup_tugas=p; isi=self.F(p,bg="white",padx=22,pady=16); isi.pack(fill="both",expand=True)
        self.L(isi,"Nama tugas",bg="white",font=("Arial",9,"bold")).grid(row=0,column=0,sticky="w",pady=5); self.input_tugas=ttk.Entry(isi,width=35); self.input_tugas.grid(row=0,column=1,sticky="ew",pady=5)
        self.L(isi,"Mata kuliah",bg="white",font=("Arial",9,"bold")).grid(row=1,column=0,sticky="w",pady=5); self.pilihan_matkul=ttk.Combobox(isi,values=self.daftar_matkul or ["Umum / Lainnya"],state="readonly",width=32); self.pilihan_matkul.grid(row=1,column=1,sticky="ew",pady=5); self.pilihan_matkul.set(self.daftar_matkul[0] if self.daftar_matkul else "Umum / Lainnya")
        self.L(isi,"Deadline (YYYY-MM-DD)",bg="white",font=("Arial",9,"bold")).grid(row=2,column=0,sticky="w",pady=5); self.input_tanggal=ttk.Entry(isi,width=35); self.input_tanggal.grid(row=2,column=1,sticky="ew",pady=5); self.input_tanggal.insert(0,datetime.now().strftime("%Y-%m-%d"))
        self.L(isi,"Jam (HH:MM)",bg="white",font=("Arial",9,"bold")).grid(row=3,column=0,sticky="w",pady=5); fj=self.F(isi,bg="white"); fj.grid(row=3,column=1,sticky="w",pady=5); self.input_jam=ttk.Entry(fj,width=10); self.input_jam.pack(side="left"); self.input_jam.insert(0,"23:59")
        for j in ("09:00","13:00","23:59"): self.B(fj,j,lambda n=j:(self.input_jam.delete(0,tk.END),self.input_jam.insert(0,n)),bg="#F1F5F9",font=("Arial",8),padx=5).pack(side="left",padx=(5,0))
        isi.grid_columnconfigure(1,weight=1); tb=self.F(isi,bg="white"); tb.grid(row=4,column=0,columnspan=2,sticky="e",pady=(18,0)); self.B(tb,"Batal",p.destroy,bg="#E2E8F0",fg="#243247",font=("Arial",9,"bold"),padx=14,pady=7).pack(side="right",padx=(8,0)); self.B(tb,"＋ Simpan Tugas",self.tambah_tugas,bg="#28736B",fg="white",font=("Arial",9,"bold"),padx=14,pady=7).pack(side="right")
        p.bind("<Return>",lambda e: self.tambah_tugas()); self.input_tugas.focus_set()
    def tambah_tugas(self):
        nama=self.input_tugas.get().strip(); mk=self.pilihan_matkul.get().strip() or "Umum / Lainnya"; dl=f"{self.input_tanggal.get().strip()} {self.input_jam.get().strip()}"
        if not nama: messagebox.showwarning("Input Kurang","Nama tugas tidak boleh kosong!",parent=self.popup_tugas); self.input_tugas.focus_set(); return
        try: datetime.strptime(dl,"%Y-%m-%d %H:%M")
        except ValueError: messagebox.showwarning("Format Salah","Gunakan format YYYY-MM-DD dan HH:MM.\nContoh: semester 1-12-09 23:59",parent=self.popup_tugas); return
        c=db(); c.execute("INSERT INTO tugas(username,nama_tugas,mata_kuliah,deadline,selesai) VALUES(?,?,?,?,0)",(self.username,nama,mk,dl)); c.commit(); c.close()
        if self.popup_tugas.winfo_exists(): self.popup_tugas.destroy()
        self.tampilkan_tugas(); self.tampilkan_kalender(); self.cek_notifikasi(paksa_satu_kali=True)
    def double_klik_tugas(self,e):
        iid=self.tabel_tugas.identify_row(e.y)
        if iid: self.toggle_selesai(iid)
    def toggle_selesai(self,iid):
        info=self.peta_tugas_row.get(iid)
        if not info: return
        c=db(); c.execute("UPDATE tugas SET selesai=? WHERE id=? AND username=?",(0 if info["selesai"] else 1,info["id"],self.username)); c.commit(); c.close(); self.tampilkan_tugas(); self.tampilkan_kalender()
    def _aksi_massal(self,aksi,pesan="Pilih tugas dulu."):
        pil=self.tabel_tugas.selection()
        if not pil: messagebox.showinfo("Info",pesan); return None
        if aksi=="hapus" and not messagebox.askyesno("Konfirmasi","Hapus tugas yang dipilih?"): return None
        return pil
    def selesaikan_tugas_terpilih(self):
        pil=self._aksi_massal("selesai")
        if pil is None: return
        c=db()
        for iid in pil:
            if iid in self.peta_tugas_row: c.execute("UPDATE tugas SET selesai=1 WHERE id=? AND username=?",(self.peta_tugas_row[iid]["id"],self.username))
        c.commit(); c.close(); self.tampilkan_tugas(); self.tampilkan_kalender()
    def hapus_tugas(self):
        pil=self._aksi_massal("hapus","Pilih tugas yang ingin dihapus dulu.")
        if pil is None: return
        c=db()
        for iid in pil:
            if iid in self.peta_tugas_row: c.execute("DELETE FROM tugas WHERE id=? AND username=?",(self.peta_tugas_row[iid]["id"],self.username))
        c.commit(); c.close(); self.tampilkan_tugas(); self.tampilkan_kalender()
    def cek_notifikasi(self,paksa_satu_kali=False):
        if not self.winfo_exists(): return
        if self.notifikasi_aktif:
            c=db(); rows=c.execute("SELECT id,nama_tugas,mata_kuliah,deadline FROM tugas WHERE username=? AND COALESCE(selesai,0)=0 ORDER BY deadline",(self.username,)).fetchall(); c.close(); now=datetime.now(); pesan=[]
            for idt,nama,mk,dl in rows:
                tag,st=self.evaluasi_status(dl,0,now); kunci=(idt,tag)
                if tag in ("terlambat","mendesak","dekat","segera") and kunci not in self.sudah_diberi_notifikasi: self.sudah_diberi_notifikasi.add(kunci); pesan.append(f"• {nama} ({mk})\n  {st}")
            if pesan:
                self.tampilkan_tugas()
                try: self.bell()
                except tk.TclError: pass
                self.tampilkan_toast("\n".join(pesan[:4]))
        if not paksa_satu_kali: self.after_notifikasi=self.after(30000,self.cek_notifikasi)
    def tampilkan_toast(self,isi):
        if self.toast_aktif and self.toast_aktif.winfo_exists(): self.toast_aktif.destroy()
        t=tk.Toplevel(self); self.toast_aktif=t; t.title("Notifikasi Deadline"); t.configure(bg="#FFFBEB"); t.resizable(False,False); t.attributes("-topmost",True); t.geometry(f"400x210+{t.winfo_screenwidth()-430}+{t.winfo_screenheight()-280}")
        hdr=self.F(t,bg="#D97706",height=36); hdr.pack(fill="x"); hdr.pack_propagate(False); self.L(hdr,"⏰ Pengingat Deadline Tugas",bg="#D97706",fg="white",font=("Arial",10,"bold")).pack(side="left",padx=12)
        self.L(t,isi,bg="#FFFBEB",fg="#78350F",font=("Arial",9),justify="left",anchor="nw",wraplength=370).pack(fill="both",expand=True,padx=14,pady=10); self.B(t,"Mengerti",t.destroy,bg="#D97706",fg="white",font=("Arial",9,"bold"),padx=14,pady=4).pack(pady=(0,10)); t.after(10000,lambda: t.destroy() if t.winfo_exists() else None)
    def tampilkan_jadwal(self):
        for i in self.tabel_jadwal.get_children(): self.tabel_jadwal.delete(i)
        c=db(); rows=c.execute("SELECT id_jadwal,mata_kuliah,sks,semester,ruangan,hari,jam_mulai,jam_selesai FROM jadwal_kuliah WHERE username=?",(self.username,)).fetchall(); c.close(); rows.sort(key=lambda r:(HARI.index(r[5]) if r[5] in HARI else 99,r[6]))
        self.tabel_jadwal.tag_configure("hari_ini",background="#BFDBFE",foreground="#1E293B",font=("Arial",10,"bold")); hari_ini=HARI[datetime.now().weekday()]
        daftar=[]
        for idj,mk,sks,sem,ruang,hari,jm,js in rows:
            tag="hari_ini" if hari==hari_ini else "jadwal_"+mk.replace(" ","_")
            if hari!=hari_ini: self.tabel_jadwal.tag_configure(tag,background=WARNA.get(mk,"white"),foreground="#1E293B")
            self.tabel_jadwal.insert("","end",iid=idj,values=(mk,sks,sem,ruang,hari,f"{jm} - {js}"),tags=(tag,))
            if mk not in daftar: daftar.append(mk)
        if "Umum / Lainnya" not in daftar: daftar.append("Umum / Lainnya")
        self.daftar_matkul=daftar
        self.label_hari_ini.config(text="  •  ".join(f"{r[1]} ({r[6]}-{r[7]}, {r[4]})" for r in rows if r[5]==hari_ini) or "Tidak ada kuliah hari ini.")
        besok=HARI[(datetime.now().weekday()+1)%7]; self.label_jadwal_besok.config(text="\n".join(f"{r[1]} ({r[6]}-{r[7]})" for r in rows if r[5]==besok) or "Tidak ada kuliah besok. 🎉")
    def pilih_jadwal(self,event=None):
        pil=self.tabel_jadwal.selection()
        if not pil: return
        self.jadwal_terpilih_id=pil[0]; self.label_pesan_jadwal.config(text=f"Jadwal terpilih: {self.tabel_jadwal.item(pil[0],'values')[0]}",fg="#28736B")
    def buka_popup_jadwal(self):
        pil=self.tabel_jadwal.selection()
        if not pil: messagebox.showinfo("Info","Pilih baris jadwal yang ingin diedit dulu."); return
        if self.popup_jadwal and self.popup_jadwal.winfo_exists(): self.popup_jadwal.lift(); self.popup_jadwal.focus_force(); return
        self.jadwal_terpilih_id=pil[0]; nilai=self.tabel_jadwal.item(self.jadwal_terpilih_id,"values"); mk,ruang,hari=nilai[0],nilai[3],nilai[4]; jm,js=[x.strip() for x in nilai[5].split("-")]
        p=self._popup("✏️  Edit Jadwal Kuliah",460,300); self.popup_jadwal=p; isi=self.F(p,bg="white",padx=22,pady=16); isi.pack(fill="both",expand=True)
        self.L(isi,f"Mata kuliah: {mk}",bg="white",fg="#243247",font=("Arial",10,"bold")).grid(row=0,column=0,columnspan=2,sticky="w",pady=(0,12))
        for i,(label,isi_awal) in enumerate([("Ruangan",ruang),("Hari",hari),("Jam mulai (HH:MM)",jm),("Jam selesai (HH:MM)",js)]):
            self.L(isi,label,bg="white",font=("Arial",9,"bold")).grid(row=i+1,column=0,sticky="w",pady=5)
        self.edit_ruangan=ttk.Entry(isi,width=30); self.edit_ruangan.grid(row=1,column=1,sticky="ew",pady=5); self.edit_ruangan.insert(0,ruang)
        self.edit_hari=ttk.Combobox(isi,values=HARI,state="readonly",width=27); self.edit_hari.grid(row=2,column=1,sticky="ew",pady=5); self.edit_hari.set(hari)
        self.edit_mulai=ttk.Entry(isi,width=30); self.edit_mulai.grid(row=3,column=1,sticky="ew",pady=5); self.edit_mulai.insert(0,jm)
        self.edit_selesai=ttk.Entry(isi,width=30); self.edit_selesai.grid(row=4,column=1,sticky="ew",pady=5); self.edit_selesai.insert(0,js)
        isi.grid_columnconfigure(1,weight=1); tb=self.F(isi,bg="white"); tb.grid(row=5,column=0,columnspan=2,sticky="e",pady=(18,0)); self.B(tb,"Batal",p.destroy,bg="#E2E8F0",fg="#243247",font=("Arial",9,"bold"),padx=14,pady=7).pack(side="right",padx=(8,0)); self.B(tb,"💾 Simpan Perubahan",self.simpan_perubahan_jadwal,bg="#28736B",fg="white",font=("Arial",9,"bold"),padx=14,pady=7).pack(side="right")
    def simpan_perubahan_jadwal(self):
        ruangan=self.edit_ruangan.get().strip(); hari=self.edit_hari.get().strip(); jam_mulai=self.edit_mulai.get().strip(); jam_selesai=self.edit_selesai.get().strip()
        if not all([ruangan,hari,jam_mulai,jam_selesai]): messagebox.showwarning("Peringatan","Semua kolom harus diisi!",parent=self.popup_jadwal); return
        try:
            mulai=datetime.strptime(jam_mulai,"%H:%M"); selesai=datetime.strptime(jam_selesai,"%H:%M")
            if selesai<=mulai: messagebox.showwarning("Waktu Tidak Valid","Jam selesai harus lebih besar dari jam mulai!",parent=self.popup_jadwal); return
        except ValueError: messagebox.showwarning("Format Salah","Gunakan format HH:MM, contoh 13:00.",parent=self.popup_jadwal); return
        c=db(); c.execute("UPDATE jadwal_kuliah SET ruangan=?,hari=?,jam_mulai=?,jam_selesai=? WHERE id_jadwal=? AND username=?",(ruangan,hari,jam_mulai,jam_selesai,self.jadwal_terpilih_id,self.username)); c.commit(); c.close()
        if self.popup_jadwal.winfo_exists(): self.popup_jadwal.destroy()
        self.tampilkan_jadwal(); self.label_pesan_jadwal.config(text="Perubahan jadwal berhasil disimpan!",fg="#15803D")