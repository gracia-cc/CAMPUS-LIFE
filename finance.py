import tkinter as tk, sqlite3, os, random
from tkinter import ttk, messagebox
from datetime import datetime

HARI=["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
BULAN=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]

def koneksi_database():
    return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db"))
def buat_tabel_finance():
    c=koneksi_database(); c.execute("CREATE TABLE IF NOT EXISTS finance (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, tanggal TEXT, jenis TEXT, kategori TEXT, keterangan TEXT, jumlah REAL)"); c.commit(); c.close()

class FinancePage(tk.Frame):
    WARNA={"bg":"#F7F5EF","hijau":"#28736B","teks":"#173F3C","abu":"#71827B","border":"#DADFD7"}
    IKON_KAT={"Makanan":"🍔","Transportasi":"🚌","Pendidikan":"📚","Hiburan":"🎬","Kebutuhan":"🛒","Uang Saku":"💰","Lainnya":"✨"}
    TIPS=[("Bijak Mengelola Uang!","Sebelum membeli, pikirkan apakah barang itu benar-benar kamu butuhkan.","Mulai dari langkah kecil, tujuan besar akan tercapai!"),("Sisihkan Uang di Awal","Sisihkan sebagian uang saku sebelum dipakai untuk kebutuhan lain.","Menabung sedikit demi sedikit tetap berarti."),("Catat Pengeluaranmu","Mencatat transaksi membantu kamu tahu ke mana uangmu pergi.","Catatan kecil, kendali keuangan lebih baik."),("Bedakan Kebutuhan & Keinginan","Dahulukan kebutuhan penting sebelum membeli yang hanya kamu inginkan.","Belanja lebih bijak, hati pun lebih tenang."),("Tetapkan Batas Belanja","Tentukan anggaran tiap kebutuhan agar pengeluaran tetap terkontrol.","Rencana sederhana membantu mencapai tujuan.")]

    def __init__(self,master,username,on_back=None):
        super().__init__(master,bg=self.WARNA["bg"])
        buat_tabel_finance(); self.username,self.on_back=username,on_back
        self.buat_tampilan(); self.tampilkan_dashboard()

    def L(self,p,t="",**kw): return tk.Label(p,text=t,**kw)
    def B(self,p,t="",cmd=None,**kw): return tk.Button(p,text=t,command=cmd,relief="flat",cursor="hand2",**kw)
    def F(self,p,**kw): return tk.Frame(p,**kw)
    def tambah_transaksi(self,tanggal,jenis,kategori,keterangan,jumlah):
        c=koneksi_database(); c.execute("INSERT INTO finance (username,tanggal,jenis,kategori,keterangan,jumlah) VALUES (?,?,?,?,?,?)",(self.username,tanggal,jenis,kategori,keterangan,jumlah)); c.commit(); c.close()
    def ambil_transaksi(self):
        c=koneksi_database(); d=c.execute("SELECT id,tanggal,jenis,kategori,keterangan,jumlah FROM finance WHERE username=? ORDER BY id DESC",(self.username,)).fetchall(); c.close(); return d
    def hapus_data_transaksi(self,tid):
        c=koneksi_database(); c.execute("DELETE FROM finance WHERE id=? AND username=?",(tid,self.username)); c.commit(); c.close()
    def hitung_ringkasan(self):
        c=koneksi_database(); r=c.execute("SELECT SUM(CASE WHEN jenis='Pemasukan' THEN jumlah ELSE 0 END), SUM(CASE WHEN jenis='Pengeluaran' THEN jumlah ELSE 0 END) FROM finance WHERE username=?",(self.username,)).fetchone(); c.close()
        masuk,keluar=r[0] or 0,r[1] or 0; return masuk-keluar,masuk,keluar
    def laporan_kategori(self):
        c=koneksi_database(); d=c.execute("SELECT kategori,SUM(jumlah) FROM finance WHERE username=? AND jenis='Pengeluaran' GROUP BY kategori ORDER BY SUM(jumlah) DESC",(self.username,)).fetchall(); c.close(); return d
    def data_grafik_bulanan(self):
        c=koneksi_database(); d=c.execute("SELECT strftime('%m',tanggal),SUM(CASE WHEN jenis='Pemasukan' THEN jumlah ELSE 0 END),SUM(CASE WHEN jenis='Pengeluaran' THEN jumlah ELSE 0 END) FROM finance WHERE username=? AND strftime('%Y',tanggal)=? GROUP BY 1 ORDER BY 1",(self.username,datetime.now().strftime("%Y"))).fetchall(); c.close(); return d
    def format_rupiah(self,a): return f"Rp {a:,.0f}".replace(",",".")

    def buat_tampilan(self):
        hdr=self.F(self,bg="white",height=82); hdr.pack(fill="x"); hdr.pack_propagate(False)
        logo=self.F(hdr,bg="white"); logo.pack(side="left",padx=(18,12))
        self.L(logo,"🎓",font=("Segoe UI Emoji",29,"bold"),bg="#28736B",fg="white").pack(side="left",padx=(0,8))
        self.L(logo,"CAMPUS LIFE",font=("Arial",11,"bold"),bg="white",fg="#173F3C").pack(side="left")
        self.F(hdr,bg="#D9E2DA",width=2,height=48).pack(side="left",padx=12)
        jud=self.F(hdr,bg="white"); jud.pack(side="left",fill="y",pady=12)
        self.L(jud,"💰  Finance Tracker",font=("Segoe UI Emoji",17,"bold"),bg="white",fg="#173F3C").pack(anchor="w")
        self.L(jud,"Atur uangmu, raih tujuanmu! ✨",font=("Segoe UI Emoji",9),bg="white",fg="#71827B").pack(anchor="w",pady=(2,0))
        now=datetime.now(); tgl=f"{HARI[now.weekday()]}, {now.day} {BULAN[now.month-1]} {now.year}"
        self.L(hdr,f"📅  {tgl}",font=("Segoe UI Emoji",9,"bold"),bg="#E5F0E8",fg="#28736B",padx=15,pady=10).pack(side="right",padx=18)
        self.B(hdr,"← Kembali",self.kembali,bg="#E8F0E9",fg="#28736B",font=("Arial",9,"bold"),padx=10,pady=7).pack(side="right",padx=(0,10))
        self.wadah=self.F(self,bg=self.WARNA["bg"]); self.wadah.pack(fill="both",expand=True)
        self.canvas_scroll=tk.Canvas(self.wadah,bg=self.WARNA["bg"],highlightthickness=0)
        self.canvas_scroll.pack(side="left",fill="both",expand=True)
        self.canvas_scroll.bind_all("<MouseWheel>",lambda e: self.canvas_scroll.yview_scroll(int(-1*(e.delta/120)),"units"))
        self.frame_scroll=self.F(self.canvas_scroll,bg=self.WARNA["bg"])
        win=self.canvas_scroll.create_window((0,0),window=self.frame_scroll,anchor="nw")
        self.frame_scroll.bind("<Configure>",lambda e: self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all")))
        self.canvas_scroll.bind("<Configure>",lambda e: self.canvas_scroll.itemconfigure(win,width=e.width))
        tab=self.F(self.frame_scroll,bg=self.WARNA["bg"]); tab.pack(fill="x",padx=18,pady=(14,10))
        self.tab_btn={}
        for teks,cmd in [("📊  Dashboard",self.tampilkan_dashboard),("➕  Tambah Transaksi",self.dialog_tambah),("📜  Riwayat Transaksi",self.tampilkan_riwayat),("📈  Laporan Keuangan",self.tampilkan_laporan)]:
            b=self.B(tab,teks,lambda c=cmd,t=teks: self._klik_tab(t,c),bg="white",fg="#173F3C",font=("Segoe UI Emoji",10,"bold"),padx=14,pady=8)
            b.pack(side="left",padx=(0,8)); self.tab_btn[teks]=b
        self.content=self.F(self.frame_scroll,bg=self.WARNA["bg"]); self.content.pack(fill="both",expand=True)

    def _klik_tab(self,teks,cmd):
        for t,b in self.tab_btn.items(): b.config(bg="white",fg="#173F3C")
        self.tab_btn[teks].config(bg="#28736B",fg="white"); cmd()
    def bersihkan_content(self):
        for w in self.content.winfo_children(): w.destroy()
    def buat_judul(self,judul,deskripsi):
        self.L(self.content,judul,font=("Segoe UI Emoji",20,"bold"),bg=self.WARNA["bg"],fg=self.WARNA["teks"]).pack(anchor="w",padx=18,pady=(4,2))
        self.L(self.content,deskripsi,font=("Arial",10),bg=self.WARNA["bg"],fg="#64748B").pack(anchor="w",padx=18,pady=(0,16))
    def buat_card(self,parent,judul,nilai,warna):
        card=self.F(parent,bg="white",highlightbackground=self.WARNA["border"],highlightthickness=1,padx=20,pady=15)
        card.pack(side="left",fill="both",expand=True,padx=6)
        self.L(card,judul,font=("Segoe UI Emoji",10,"bold"),bg="white",fg="#64748B").pack(anchor="w")
        self.L(card,nilai,font=("Arial",18,"bold"),bg="white",fg=warna).pack(anchor="w",pady=(5,0))

    def tampilkan_dashboard(self):
        self.bersihkan_content()
        for t,b in self.tab_btn.items(): b.config(bg="white",fg="#173F3C")
        self.tab_btn["📊  Dashboard"].config(bg="#28736B",fg="white")
        now=datetime.now()
        self.buat_judul(f"Halo, {self.username} 👋",f"{HARI[now.weekday()]}, {now.day} {BULAN[now.month-1]} {now.year} • Pantau uangmu hari ini.")
        saldo,masuk,keluar=self.hitung_ringkasan()
        hero=self.F(self.content,bg="white",highlightbackground=self.WARNA["border"],highlightthickness=1,padx=25,pady=20); hero.pack(fill="x",padx=18,pady=(0,14))
        self.L(hero,"TOTAL SALDO KAMU",font=("Arial",10,"bold"),bg="white",fg="#64748B").pack(anchor="w")
        self.L(hero,self.format_rupiah(saldo),font=("Arial",28,"bold"),bg="white",fg="#28736B").pack(anchor="w",pady=(5,10))
        persen=int(keluar/masuk*100) if masuk else 0
        self.L(hero,f"Terpakai {persen}% dari pemasukan  •  Sisa {self.format_rupiah(masuk-keluar)}",font=("Arial",9),bg="white",fg="#475569").pack(anchor="w")
        bar=self.F(hero,bg="#E2E8F0",height=8); bar.pack(fill="x",pady=(8,0)); bar.pack_propagate(False)
        self.F(bar,bg="#FACC15" if persen<70 else "#F87171").place(relwidth=min(persen,100)/100,relheight=1)
        f=self.F(self.content,bg=self.WARNA["bg"]); f.pack(fill="x",padx=12)
        self.buat_card(f,"📈  Pemasukan",self.format_rupiah(masuk),"#16A34A")
        self.buat_card(f,"📉  Pengeluaran",self.format_rupiah(keluar),"#DC2626")
        self.L(self.content,"🔥  Paling Boros Bulan Ini",font=("Segoe UI Emoji",14,"bold"),bg=self.WARNA["bg"],fg=self.WARNA["teks"]).pack(anchor="w",padx=18,pady=(22,10))
        kat=self.laporan_kategori()
        if kat: self.L(self.content,f"{self.IKON_KAT.get(kat[0][0],'✨')}  {kat[0][0]} — {self.format_rupiah(kat[0][1])}",font=("Segoe UI Emoji",11,"bold"),bg="#FEF2F2",fg="#DC2626",padx=15,pady=10).pack(anchor="w",padx=18)
        else: self.L(self.content,"Belum ada pengeluaran. Aman! 🎉",font=("Segoe UI Emoji",11),bg="#F0FDF4",fg="#16A34A",padx=15,pady=10).pack(anchor="w",padx=18)
        self.L(self.content,"Transaksi Terbaru",font=("Arial",14,"bold"),bg=self.WARNA["bg"],fg=self.WARNA["teks"]).pack(anchor="w",padx=18,pady=(22,10))
        self.buat_tabel(self.content,expand=False,height=10); self.isi_tabel(self.ambil_transaksi()[:10])
        self.buat_financial_tip()

    def buat_financial_tip(self):
        j,d,p=random.choice(self.TIPS)
        b=self.F(self.content,bg="#EAF8E8",highlightbackground="#D3EBD0",highlightthickness=1,height=140); b.pack(fill="x",padx=18,pady=(16,18)); b.pack_propagate(False)
        t=self.F(b,bg="#EAF8E8"); t.pack(side="left",fill="both",expand=True,padx=16,pady=12)
        self.L(t,"Financial Tips  •  Daily Advice",bg="#EAF8E8",fg="#397344",font=("Arial",9,"bold")).pack(anchor="w")
        self.L(t,j,bg="#EAF8E8",fg="#263A29",font=("Arial",14,"bold")).pack(anchor="w",pady=(5,1))
        self.L(t,d,bg="#EAF8E8",fg="#526454",font=("Arial",10),wraplength=650,justify="left").pack(anchor="w")
        self.L(t,f"✓  {p}",bg="#EAF8E8",fg="#397344",font=("Arial",9,"bold")).pack(anchor="w",pady=(4,0))
        self.L(b,"💰",bg="#EAF8E8",font=("Segoe UI Emoji",48)).pack(side="right",padx=18)

    def buat_tabel(self,parent,expand=True,height=10):
        fr=self.F(parent,bg="white",highlightbackground=self.WARNA["border"],highlightthickness=1)
        fr.pack(fill="both" if expand else "x",expand=expand,padx=18,pady=5)
        lebar_kolom=[110,110,140,200,150]
        judul_kolom=["Tanggal","Jenis","Kategori","Keterangan","Jumlah"]
        anchor_kolom=["center","center","center","w","e"]
        hdr=self.F(fr,bg="#28736B"); hdr.pack(fill="x")
        for i,leb in enumerate(lebar_kolom):
            hdr.grid_columnconfigure(i,minsize=leb)
        for i,teks in enumerate(judul_kolom):
            self.L(hdr,teks,bg="#28736B",fg="white",font=("Arial",10,"bold"),anchor=anchor_kolom[i],padx=8,pady=8).grid(row=0,column=i,sticky="ew")
        s=ttk.Style()
        s.configure("Treeview",font=("Arial",10),rowheight=36,background="white",fieldbackground="white",foreground="#173F3C")
        s.map("Treeview",background=[("selected","#C6DDD1")],foreground=[("selected","#173F3C")])
        self.tabel=ttk.Treeview(fr,columns=("Tanggal","Jenis","Kategori","Keterangan","Jumlah"),show="",height=height)
        for i,col in enumerate(("Tanggal","Jenis","Kategori","Keterangan","Jumlah")):
            self.tabel.column(col,width=lebar_kolom[i],anchor=anchor_kolom[i],stretch=False)
        sb=ttk.Scrollbar(fr,orient="vertical",command=self.tabel.yview); self.tabel.configure(yscrollcommand=sb.set)
        self.tabel.pack(side="left",fill="both",expand=True); sb.pack(side="right",fill="y")

    def isi_tabel(self,data):
        for i in self.tabel.get_children(): self.tabel.delete(i)
        for tid,tgl,jenis,kat,ket,jml in data:
            ikon=self.IKON_KAT.get(kat,"✨")
            self.tabel.insert("","end",iid=str(tid),values=(tgl,"🟢 "+jenis if jenis=="Pemasukan" else "🔴 "+jenis,f"{ikon} {kat}",ket,self.format_rupiah(jml)))

    def dialog_tambah(self):
        form=tk.Toplevel(self); form.title("Tambah Transaksi"); form.geometry("430x520"); form.configure(bg="white"); form.resizable(False,False); form.transient(self.winfo_toplevel()); form.grab_set()
        self.L(form,"Tambah Transaksi",font=("Arial",19,"bold"),bg="white",fg=self.WARNA["teks"]).pack(pady=(25,20))
        def field(lbl,values,default):
            self.L(form,lbl,bg="white",font=("Arial",10,"bold")).pack(anchor="w",padx=35)
            cb=ttk.Combobox(form,values=values,state="readonly"); cb.pack(fill="x",padx=35,pady=(5,15)); cb.set(default); return cb
        jenis=field("Jenis Transaksi",["Pemasukan","Pengeluaran"],"Pengeluaran")
        kategori=field("Kategori",list(self.IKON_KAT),"Makanan")
        self.L(form,"Keterangan",bg="white",font=("Arial",10,"bold")).pack(anchor="w",padx=35)
        ket=tk.Entry(form,font=("Arial",10)); ket.pack(fill="x",padx=35,pady=(5,15))
        self.L(form,"Jumlah (Rupiah)",bg="white",font=("Arial",10,"bold")).pack(anchor="w",padx=35)
        jml=tk.Entry(form,font=("Arial",10)); jml.pack(fill="x",padx=35,pady=(5,20))
        def simpan():
            if not jml.get().strip(): return messagebox.showwarning("Peringatan","Lengkapi jumlah transaksi.",parent=form)
            try:
                nom=int(jml.get().replace(".","").replace(",","").strip())
                if nom<=0: raise ValueError
            except ValueError: return messagebox.showerror("Kesalahan","Jumlah harus angka positif.",parent=form)
            self.tambah_transaksi(datetime.now().strftime("%Y-%m-%d"),jenis.get(),kategori.get(),ket.get(),nom)
            messagebox.showinfo("Berhasil","Transaksi berhasil disimpan.",parent=form); form.destroy(); self.tampilkan_dashboard()
        tk.Button(form,text="Simpan Transaksi",font=("Arial",11,"bold"),bg=self.WARNA["hijau"],fg="white",relief="flat",cursor="hand2",command=simpan).pack(fill="x",padx=35,pady=10,ipady=9)

    def tampilkan_riwayat(self):
        self.bersihkan_content(); self.buat_judul("Riwayat Transaksi","Lihat seluruh pemasukan dan pengeluaran kamu.")
        self.buat_tabel(self.content,height=14); self.isi_tabel(self.ambil_transaksi())
        tk.Button(self.content,text="🗑️  Hapus Transaksi Terpilih",font=("Segoe UI Emoji",10,"bold"),bg="#DC2626",fg="white",relief="flat",cursor="hand2",command=self.hapus_transaksi).pack(anchor="e",padx=18,pady=15)
    def hapus_transaksi(self):
        pil=self.tabel.selection()
        if not pil: return messagebox.showwarning("Peringatan","Pilih transaksi yang ingin dihapus.")
        if messagebox.askyesno("Konfirmasi","Yakin hapus transaksi ini?"):
            self.hapus_data_transaksi(int(pil[0])); messagebox.showinfo("Berhasil","Transaksi berhasil dihapus."); self.tampilkan_riwayat()

    def tampilkan_laporan(self):
        self.bersihkan_content(); self.buat_judul("Laporan Keuangan","Ringkasan pemasukan dan pengeluaran kamu.")
        saldo,masuk,keluar=self.hitung_ringkasan()
        fr=self.F(self.content,bg="white"); fr.pack(fill="x",padx=18,pady=10)
        for txt,warna in [(f"Total Pemasukan  :  {self.format_rupiah(masuk)}","#16A34A"),(f"Total Pengeluaran  :  {self.format_rupiah(keluar)}","#DC2626"),(f"Total Saldo  :  {self.format_rupiah(saldo)}",self.WARNA["hijau"])]:
            self.L(fr,txt,font=("Arial",12,"bold"),bg="white",fg=warna).pack(anchor="w",padx=20,pady=5)
        self.L(self.content,"Pengeluaran Berdasarkan Kategori",font=("Arial",15,"bold"),bg=self.WARNA["bg"],fg=self.WARNA["teks"]).pack(anchor="w",padx=18,pady=(30,15))
        ft=self.F(self.content,bg="white"); ft.pack(fill="x",padx=18)
        hdr2=self.F(ft,bg="#28736B"); hdr2.pack(fill="x")
        self.L(hdr2,"Kategori",bg="#28736B",fg="white",font=("Arial",10,"bold"),width=28,anchor="w",padx=10,pady=7).pack(side="left")
        self.L(hdr2,"Total Pengeluaran",bg="#28736B",fg="white",font=("Arial",10,"bold"),width=28,anchor="e",padx=10,pady=7).pack(side="left")
        tab=ttk.Treeview(ft,columns=("Kategori","Total"),show="",height=4)
        tab.column("Kategori",width=250); tab.column("Total",width=250,anchor="e"); tab.pack(fill="x",padx=10,pady=10)
        data_kat=self.laporan_kategori()
        for k,t in data_kat: tab.insert("","end",values=(f"{self.IKON_KAT.get(k,'✨')} {k}",self.format_rupiah(t)))
        if not data_kat: tab.insert("","end",values=("Belum ada pengeluaran","-"))
        self.L(self.content,"Grafik Keuangan Bulanan",font=("Arial",15,"bold"),bg=self.WARNA["bg"],fg=self.WARNA["teks"]).pack(anchor="w",padx=18,pady=(30,15))
        self._gambar_grafik()

    def _gambar_grafik(self):
        data=self.data_grafik_bulanan(); bulan_nama=["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]
        masuk_b,keluar_b=[0]*12,[0]*12
        for b,m,k in data: masuk_b[int(b)-1],keluar_b[int(b)-1]=m or 0,k or 0
        g=tk.Canvas(self.content,height=260,bg="white",highlightthickness=0); g.pack(fill="x",padx=18,pady=(5,30))
        def gambar(_e=None):
            g.delete("all"); W,H=g.winfo_width(),g.winfo_height()
            if W<=1 or H<=1: return
            kiri,kanan,atas,bawah=100,W-30,25,H-35; hp=bawah-atas
            maks=max(max(masuk_b,default=0),max(keluar_b,default=0),1)
            for i in range(4):
                y=bawah-(hp*i/3); g.create_line(kiri,y,kanan,y,fill="#E2E8F0"); g.create_text(kiri-10,y,text=f"{maks*i/3/1000:.0f} rb",anchor="e",fill="#64748B",font=("Arial",8))
            jx=(kanan-kiri)/11; xs=[kiri+i*jx for i in range(12)]
            for x,b in zip(xs,bulan_nama): g.create_text(x,bawah+20,text=b,fill="#64748B",font=("Arial",8))
            def garis(data,warna):
                pts=[]
                for x,v in zip(xs,data): pts.extend((x,bawah-(v/maks)*hp))
                g.create_line(*pts,fill=warna,width=3)
                for i in range(0,len(pts),2): g.create_oval(pts[i]-4,pts[i+1]-4,pts[i]+4,pts[i+1]+4,fill=warna,outline=warna)
            garis(masuk_b,"#16A34A"); garis(keluar_b,"#DC2626")
            g.create_line(kanan-205,17,kanan-180,17,fill="#16A34A",width=3); g.create_text(kanan-175,17,text="Pemasukan",anchor="w",fill="#334155",font=("Arial",9))
            g.create_line(kanan-90,17,kanan-65,17,fill="#DC2626",width=3); g.create_text(kanan-60,17,text="Pengeluaran",anchor="w",fill="#334155",font=("Arial",9))
        g.bind("<Configure>",gambar); self.after(100,gambar)
    def kembali(self):
        self.destroy()
        if self.on_back: self.on_back()