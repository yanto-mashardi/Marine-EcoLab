"""Marine EcoLab desktop; Python 3 + standard tkinter. Educational, independent prototype."""
import csv
import json
import math
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from model import PRESETS, DEFAULT, solve
from motion_view import MotionView
from validation import validate

BG='#edf3f5'; INK='#173449'; TEAL='#078b83'; A='#71869e'
FIELDS=[
 ('distance','Jarak (NM)',1,5000),('deadline','Batas ETA (jam)',.1,1000),
 ('rpm','RPM manual',100,2000),('load','Muatan (%)',0,100),
 ('hs','Hs (m)',0,5),('wind','Angin (kn)',0,60),('current','Arus sejajar (kn)',-4,4),
 ('price','BBM (Rp/L)',0,1e9),('prior_co2','CO₂ historis (ton)',0,1e9),
 ('prior_nm','Jarak historis (NM)',0,1e9),('remaining_nm','Sisa tahun di luar voyage (NM)',0,1e9),('target','Target indeks penelitian',1,1e9)]
ROWS=[('RPM','rpm','',0),('STW','stw',' kn',2),('SOG','sog',' kn',2),('Daya poros','power',' kW',1),('Beban MCR','load','%',1),('Hambatan ekuivalen','resistance',' kN',1),('Laju BBM','fuel_h',' L/h',1),('Total BBM','fuel',' L',1),('Total CO₂','co2',' kg',1),('Durasi','hours',' h',2),('Biaya','cost',' Rp',0),('Indeks voyage','intensity','',2),('Indeks tahunan*','projected','',2)]
def f(v,d=1):
    return f'{v:,.{d}f}'.replace(',','_').replace('.',',').replace('_','.') if math.isfinite(v) else '—'
class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('Marine EcoLab | Simulator Energi Kapal'); self.geometry('1200x850'); self.minsize(870,650); self.configure(bg=BG)
        style=ttk.Style(self); style.theme_use('clam'); style.configure('TFrame',background=BG); style.configure('TLabel',background=BG,foreground=INK,font=('Segoe UI',10)); style.configure('Treeview',rowheight=25,font=('Segoe UI',10)); style.configure('Treeview.Heading',font=('Segoe UI',10,'bold')); style.configure('Accent.TButton',background=TEAL,foreground='white',padding=8)
        head=tk.Frame(self,bg='#123047');head.pack(fill='x');tk.Label(head,text='Marine EcoLab',font=('Segoe UI',23,'bold'),fg='white',bg='#123047').pack(anchor='w',padx=20,pady=(12,0));tk.Label(head,text='Simulator desktop • Model edukasi independen • Offline',fg='#d0e4eb',bg='#123047').pack(anchor='w',padx=20,pady=(0,12))
        body=ttk.Frame(self,padding=14);body.pack(fill='both',expand=True)
        side=tk.Frame(body,bg='white',padx=14,pady=10);side.pack(side='left',fill='y',padx=(0,14));right=ttk.Frame(body);right.pack(side='right',fill='both',expand=True)
        self.vars={k:tk.StringVar(value=str(v)) for k,v in DEFAULT.items()}
        def label(parent,text,bold=False):
            return tk.Label(parent,text=text,bg='white',fg=INK,font=('Segoe UI',10,'bold' if bold else 'normal'),anchor='w')
        label(side,'SKENARIO EKSPERIMEN',True).pack(fill='x',pady=(0,6))
        self.box=ttk.Combobox(side,state='readonly',textvariable=self.vars['ship'],values=list(PRESETS),width=24);self.box.pack(fill='x');self.box.bind('<<ComboboxSelected>>',self.preset)
        self.info=label(side,'');self.info.pack(fill='x',pady=(4,8))
        for k,l,lo,hi in FIELDS:
            row=tk.Frame(side,bg='white');row.pack(fill='x',pady=2);label(row,l).pack(side='left');ttk.Entry(row,textvariable=self.vars[k],width=10).pack(side='right',padx=(5,0))
        ttk.Button(side,text='Hitung & terapkan',style='Accent.TButton',command=self.apply).pack(fill='x',pady=(12,6))
        ttk.Button(side,text='Ekspor CSV',command=self.export).pack(fill='x')
        ttk.Button(side,text='3D / Gerak 6DOF',command=lambda:MotionView(self)).pack(fill='x',pady=6)
        ttk.Button(side,text='Validasi CSV kapal',command=self.validate_data).pack(fill='x',pady=6)
        ttk.Button(side,text='Asumsi model',command=self.help).pack(fill='x',pady=6)
        self.summary=tk.Label(right,bg='white',fg=INK,font=('Segoe UI',14,'bold'),anchor='w',justify='left',padx=12,pady=12);self.summary.pack(fill='x')
        self.notice=tk.Label(right,bg='#eaf7f5',fg=INK,anchor='w',justify='left',wraplength=620,padx=10,pady=8);self.notice.pack(fill='x',pady=8)
        controls=ttk.Frame(right);controls.pack(fill='x');ttk.Button(controls,text='Mulai A/B',style='Accent.TButton',command=self.start).pack(side='left');ttk.Button(controls,text='Jeda',command=self.pause).pack(side='left',padx=5);ttk.Button(controls,text='Reset',command=self.reset).pack(side='left')
        self.rate=tk.StringVar(value='600');ttk.Combobox(controls,state='readonly',textvariable=self.rate,values=['60','600','1800'],width=7).pack(side='left',padx=8);ttk.Label(controls,text='× laju waktu').pack(side='left')
        self.route=tk.Canvas(right,height=166,bg='#edf7fa',highlightthickness=0);self.route.pack(fill='x',pady=8);self.route.bind('<Configure>',lambda e:self.draw())
        self.live=ttk.Label(right,text='');self.live.pack(fill='x')
        tableframe=ttk.Frame(right);tableframe.pack(fill='both',expand=True,pady=8)
        self.table=ttk.Treeview(tableframe,columns=('p','a','b'),show='headings',height=9);scroll=ttk.Scrollbar(tableframe,orient='vertical',command=self.table.yview);self.table.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');self.table.pack(side='left',fill='both',expand=True)
        for k,title,w in [('p','Parameter',200),('a','A — Manual',140),('b','B — DSS',140)]: self.table.heading(k,text=title);self.table.column(k,width=w,anchor='w' if k=='p' else 'e')
        self.bar=tk.Canvas(right,height=104,bg='white',highlightthickness=0);self.bar.pack(fill='x');self.bar.bind('<Configure>',lambda e:self.drawbars())
        ttk.Label(right,text='* Indeks proyeksi untuk penelitian, bukan rating IMO. Tidak untuk navigasi.',wraplength=620).pack(anchor='w',pady=6)
        self.sim=0;self.active=False;self.c=DEFAULT.copy();self.preset();self.apply();self.last=time.monotonic();self.after(90,self.tick)
    def preset(self,e=None):
        p=PRESETS[self.vars['ship'].get()];self.info.configure(text=f"{p['gt']} GT | {p['dwt']} DWT | {p['mcr']} kW")
        try:r=float(self.vars['rpm'].get())
        except ValueError:r=p['rref']*.8
        self.vars['rpm'].set(str(int(max(math.ceil(p['rref']*.3),min(math.floor(p['rref']*1.02),r)))))
    def apply(self):
        try:
            c={'ship':self.vars['ship'].get()}
            for k,l,lo,hi in FIELDS:
                v=float(self.vars[k].get())
                if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(l+' di luar batas')
                c[k]=v
            p=PRESETS[c['ship']]
            if not math.ceil(p['rref']*.3)<=c['rpm']<=math.floor(p['rref']*1.02):raise ValueError('RPM di luar rentang kapal latihan')
            a,b,n,total=solve(c)
        except (ValueError,KeyError) as e:messagebox.showerror('Input tidak valid',str(e));return
        self.c,self.a,self.b,self.n,self.total=c,a,b,n,total;self.reset()
        self.summary.configure(text=f"RPM DSS: {f(b['rpm'],0)}   |   Δ BBM: {f(a['fuel']-b['fuel'])} L   |   ETA: {f(b['hours'],2)} jam")
        msg=(f'{n}/{total} alternatif memenuhi batas model. ' if b['feasible'] else 'ETA tidak layak; ditampilkan alternatif tercepat. ')
        if not a['feasible']:msg+='Baseline manual melanggar batas model. '
        msg+=('Target indeks tercapai.' if b['projected']<=c['target'] else 'Target indeks penelitian belum tercapai.')
        self.notice.configure(text=msg,bg='#eaf7f5' if b['feasible'] and a['feasible'] else '#fff4df')
        for i in self.table.get_children():self.table.delete(i)
        for l,k,u,d in ROWS:self.table.insert('','end',values=(l,f(a[k],d)+u,f(b[k],d)+u))
        self.draw();self.drawbars()
    def draw(self):
        if not hasattr(self,'a'):return
        cv=self.route;cv.delete('all');w=max(cv.winfo_width(),300);left=45;end=w-45;cv.create_text(left,13,text='BERANGKAT',anchor='w',fill=INK);cv.create_text(end,13,text='TUJUAN',anchor='e',fill=INK)
        for i,m,col in [(0,self.a,A),(1,self.b,TEAL)]:
            y=48+i*65;dist=min(self.c['distance'],max(0,m['sog'])*self.sim);x=left+(end-left)*dist/self.c['distance'];cv.create_line(left,y,end,y,fill='#b6ced5',dash=(5,5));cv.create_polygon(x-16,y-6,x+18,y-6,x+11,y+5,x-13,y+5,fill=col);cv.create_rectangle(x-9,y-11,x+1,y-6,fill='white',outline='');cv.create_text(min(end-16,max(left+16,x)),y+23,text=f"{'B' if i else 'A'} · {f(dist)} NM",fill=col)
        self.live.configure(text=f"Waktu {f(self.sim,2)} jam | BBM aktual A {f(self.a['fuel_h']*min(self.sim,self.a['hours']))} L | B {f(self.b['fuel_h']*min(self.sim,self.b['hours']))} L")
    def drawbars(self):
        if not hasattr(self,'a'):return
        cv=self.bar;cv.delete('all');w=max(cv.winfo_width(),300)
        for i,(k,l) in enumerate([('fuel','BBM (L)'),('co2','CO₂ (kg)'),('hours','ETA (jam)')]):
            x=i*w/3+9;bw=w/3-85;cv.create_text(x,12,text=l,fill=INK,anchor='w');mx=max(*[m[k] for m in [self.a,self.b] if math.isfinite(m[k])],1)
            for j,(m,col) in enumerate([(self.a,A),(self.b,TEAL)]):
                y=29+j*28;cv.create_rectangle(x,y,x+bw,y+12,fill='#edf3f5',outline='');v=m[k];cv.create_rectangle(x,y,x+bw*(v/mx if math.isfinite(v) else 0),y+12,fill=col,outline='');cv.create_text(x+bw+5,y+7,text=f(v),anchor='w',fill=INK)
    def start(self):
        if not math.isfinite(self.a['hours']):messagebox.showwarning('Baseline','Baseline tidak dapat maju. Periksa arus dan RPM.');return
        if self.sim>=max(self.a['hours'],self.b['hours']):self.sim=0
        self.active=True;self.last=time.monotonic()
    def pause(self):self.active=False
    def reset(self):self.active=False;self.sim=0;self.draw()
    def tick(self):
        now=time.monotonic()
        if self.active:
            self.sim=min(max(self.a['hours'],self.b['hours']),self.sim+min(now-self.last,.2)*float(self.rate.get())/3600);self.draw()
            if self.sim>=max(self.a['hours'],self.b['hours']):self.active=False
        self.last=now;self.after(90,self.tick)
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],initialfile='MarineEcoLab_experiment.csv')
        if not path:return
        with open(path,'w',newline='',encoding='utf-8-sig') as file:
            writer=csv.writer(file);writer.writerow(['skenario','parameter','nilai'])
            for s,m in [('input',self.c),('A_manual',self.a),('B_DSS',self.b),('optimizer',{'feasible_candidates':self.n,'all_candidates':self.total})]:
                for k,v in m.items():writer.writerow([s,k,v])
    def validate_data(self):
        csvpath=filedialog.askopenfilename(title='Pilih CSV telemetri',filetypes=[('CSV','*.csv')])
        if not csvpath:return
        profile=None
        if messagebox.askyesno('Profil kapal','Gunakan profil kapal nyata (JSON)? Untuk contoh sintetis pilih Tidak.'):
            profile=filedialog.askopenfilename(title='Pilih JSON profil kapal',filetypes=[('JSON','*.json')])
            if not profile:return
        try:r=validate(csvpath,profile)
        except (OSError,ValueError,KeyError) as e:messagebox.showerror('Validasi gagal',str(e));return
        win=tk.Toplevel(self);win.title('Laporan validasi');win.geometry('680x540')
        report=tk.Text(win,wrap='word');report.pack(fill='both',expand=True)
        report.insert('1.0',json.dumps(r,indent=2));report.configure(state='disabled')
        def save():
            name=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json')])
            if name:
                with open(name,'w',encoding='utf8') as f:json.dump(r,f,indent=2,allow_nan=False)
        ttk.Button(win,text='Simpan laporan JSON',command=save).pack(pady=8)
    def help(self):
        messagebox.showinfo('Asumsi model','Daya ∝ RPM³; STW dikoreksi oleh faktor muatan, gelombang, angin. SOG = STW + arus. BBM dari daya, SFOC ilustratif, dan BBM bantu. CO₂ = liter × 0,84 × 3,206. Optimasi grid 5 RPM meminimalkan BBM dengan STW ≥ 3 kn, daya ≤ 90% MCR, dan ETA sesuai batas. Jika tidak layak, pilih alternatif tercepat dalam batas daya dan STW. Indeks tahunan adalah proyeksi berdasarkan riwayat dan intensitas pelayaran berulang; bukan rating IMO. Model belum dikalibrasi, Gerak 6DOF linear ilustratif pada panel terpisah; gateway sensor read-only; AI belum tersedia.')
if __name__=='__main__':App().mainloop()
