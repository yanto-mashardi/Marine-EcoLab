import math,tkinter as tk
from tkinter import ttk
from motion import initial,step,NAMES
from mesh import polygons
class MotionView(tk.Toplevel):
 def __init__(self,app):
  super().__init__(app);self.app=app;self.title('Marine EcoLab — 3D / 6DOF');self.geometry('760x480');self.state6=initial();self.t=0.;self.running=False
  bar=ttk.Frame(self,padding=8);bar.pack(fill='x')
  self.sel=tk.StringVar(value='B DSS');ttk.Combobox(bar,textvariable=self.sel,values=['A Manual','B DSS'],state='readonly',width=12).pack(side='left')
  self.period=tk.DoubleVar(value=6);self.rudder=tk.DoubleVar(value=0);self.az=tk.DoubleVar(value=35)
  for title,var,lo,hi in [('Periode (s)',self.period,2,20),('Kemudi (°)',self.rudder,-35,35),('Orbit (°)',self.az,-180,180)]:
   ttk.Label(bar,text=title).pack(side='left',padx=4);ttk.Scale(bar,variable=var,from_=lo,to=hi,length=95).pack(side='left')
  controls=ttk.Frame(self);controls.pack(fill='x')
  ttk.Button(controls,text='Mulai',command=lambda:setattr(self,'running',True)).pack(side='left');ttk.Button(controls,text='Jeda',command=lambda:setattr(self,'running',False)).pack(side='left');ttk.Button(controls,text='Reset',command=self.reset).pack(side='left')
  self.cv=tk.Canvas(self,bg='#dbeef3',highlightthickness=0);self.cv.pack(fill='both',expand=True,padx=8,pady=8)
  self.l=ttk.Label(self,wraplength=700);self.l.pack(fill='x',padx=8);ttk.Label(self,text='Gerak linear ilustratif | waktu gerak 1× terpisah dari percepatan voyage').pack(pady=5)
  self.after(50,self.tick)
 def reset(self):self.state6=initial();self.t=0.;self.running=False
 def tick(self):
  if self.running:
   m=self.app.a if self.sel.get().startswith('A') else self.app.b
   self.state6=step(self.state6,self.t,m['stw'],self.app.c['hs'],self.period.get(),self.rudder.get());self.t+=.05
  q=self.state6[0];w=max(10,self.cv.winfo_width());h=max(10,self.cv.winfo_height());self.cv.delete('all')
  for y in range(20,h,24):self.cv.create_line(0,y,w,y,fill='#b4d4df')
  for col,pts in polygons(q,w,h,self.az.get()):self.cv.create_polygon(*pts,fill=col,outline='#587488')
  vals=[f'{k}: {v:.2f} m' if i<3 else f'{k}: {math.degrees(v):.2f}°' for i,(k,v) in enumerate(zip(NAMES,q))]
  self.l.configure(text=f't = {self.t:.2f} s | '+' | '.join(vals));self.after(50,self.tick)
