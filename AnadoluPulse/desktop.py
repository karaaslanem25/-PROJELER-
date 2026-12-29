"""Masaüstü istemcisi. Önce web sunucusunu başlatın."""
import tkinter as tk
from tkinter import ttk
from urllib.request import urlopen
from datetime import datetime
import json, threading, os

root = tk.Tk()
root.title('Anadolu Pulse | Masaüstü')
root.geometry('820x600')
root.configure(bg='#081321')
url = tk.StringVar(value=os.environ.get('PULSE_URL','http://127.0.0.1:8000'))
status = tk.StringVar(value='Sunucu bekleniyor')
tk.Label(root,text='ANADOLU PULSE',font=('Segoe UI',24,'bold'),bg='#081321',fg='#58e2d0').pack(anchor='w',padx=24,pady=(20,4))
tk.Label(root,text='Çevresel veri analitiği',font=('Segoe UI',13),bg='#081321',fg='#a9bfd4').pack(anchor='w',padx=24)
bar=ttk.Frame(root);bar.pack(fill='x',padx=24,pady=16)
ttk.Entry(bar,textvariable=url,width=55).pack(side='left',fill='x',expand=True)
busy=False
def refresh():
    global busy
    if busy: return
    busy=True
    endpoint=url.get().rstrip('/')+'/api/overview'
    status.set('Kaynaklar sorgulanıyor')
    def worker():
        try:
            with urlopen(endpoint,timeout=25) as r: data=json.load(r)
            root.after(0,lambda: display(data))
        except Exception as e:
            msg=type(e).__name__
            root.after(0,lambda: failure(msg))
    threading.Thread(target=worker,daemon=True).start()
def failure(msg):
    global busy
    busy=False
    status.set('Sunucuya erişilemedi · '+msg)
def display(data):
    global busy
    busy=False
    weather.delete(*weather.get_children())
    quake.delete(*quake.get_children())
    for x in data['weather']['data']:
        weather.insert('', 'end', values=(x['city'],x.get('temperature_2m'),x.get('relative_humidity_2m'),x.get('wind_speed_10m')))
    for x in data['quakes']['data'][:50]:
        t=datetime.utcfromtimestamp(x['time']/1000).strftime('%d.%m %H:%M')
        quake.insert('','end',values=(x['place'],x['magnitude'],t))
    status.set('Kaynak zamanı: '+str(data['weather']['updated'] or 'yok')+(' · Kaynak hatası' if any(v['error'] for v in data.values()) else ''))
ttk.Button(bar,text='Yenile',command=refresh).pack(side='left',padx=8)
def table(title,cols):
    ttk.Label(root,text=title,font=('Segoe UI',12,'bold')).pack(anchor='w',padx=24,pady=(8,4))
    t=ttk.Treeview(root,columns=cols,show='headings',height=6)
    for c in cols: t.heading(c,text=c);t.column(c,width=110)
    t.pack(fill='both',expand=True,padx=24)
    return t
weather=table('Meteoroloji · Open-Meteo',('Şehir','°C','Nem %','Rüzgâr km/sa'))
quake=table('Son depremler · USGS',('Konum','Büyüklük','UTC'))
tk.Label(root,textvariable=status,bg='#081321',fg='#a9bfd4',wraplength=760).pack(anchor='w',padx=24,pady=8)
tk.Label(root,text='Hazırlayan Data ANALYTCS Emirhan KARAASLAN',bg='#081321',fg='#58e2d0').pack(anchor='w',padx=24,pady=(0,12))
def tick():
    refresh()
    root.after(120000,tick)
root.after(300,tick)
root.mainloop()
