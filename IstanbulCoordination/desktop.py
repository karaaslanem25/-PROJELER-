import json, threading, tkinter as tk
from tkinter import ttk
from urllib.request import urlopen

root=tk.Tk()
root.title('İstanbul Koordinasyon | Masaüstü')
root.geometry('850x580')
root.configure(bg='#091522')
tk.Label(root,text='İSTANBUL KOORDİNASYON',font=('Segoe UI',22,'bold'),bg='#091522',fg='#55d9cf').pack(anchor='w',padx=20,pady=(16,0))
tk.Label(root,text='Sivil bildirim ve kaynak görünümü',bg='#091522',fg='#9eb4c7').pack(anchor='w',padx=20)
bar=ttk.Frame(root);bar.pack(fill='x',padx=20,pady=12)
address=tk.StringVar(value='http://127.0.0.1:8765')
ttk.Entry(bar,textvariable=address).pack(side='left',fill='x',expand=True)
cols=('İlçe','Tür','Durum','UTC','Açıklama')
tree=ttk.Treeview(root,columns=cols,show='headings',height=12)
for c in cols:tree.heading(c,text=c);tree.column(c,width=120)
tree.column('Açıklama',width=230)
tree.pack(fill='both',expand=True,padx=20,pady=8)
status=tk.StringVar(value='Sunucu bekleniyor')
tk.Label(root,textvariable=status,bg='#091522',fg='#9eb4c7',justify='left',wraplength=800).pack(anchor='w',padx=20,pady=8)
tk.Label(root,text='Hazırlayan Data ANALYTCS Emirhan KARAASLAN',bg='#091522',fg='#55d9cf').pack(anchor='w',padx=20,pady=10)
busy=False
def show(data):
    global busy
    busy=False
    for i in tree.get_children():tree.delete(i)
    for r in data['reports']:
        tree.insert('','end',values=(r['district'],r['category'],r['status'],r['created'],r['note']))
    status.set('\n'.join(k+' · '+('Hata · ' if v['error'] else '')+(v['updated'] or 'Bekleniyor')
                         for k,v in data['feeds'].items()))
def fail():
    global busy
    busy=False
    status.set('Sunucuya erişilemedi. server.py adresini kontrol edin.')
def refresh():
    global busy
    if busy:return
    busy=True
    url=address.get().rstrip('/')+'/api/snapshot'
    def worker():
        try:
            with urlopen(url,timeout=8) as r:data=json.load(r)
            root.after(0,lambda:show(data))
        except Exception:root.after(0,fail)
    threading.Thread(target=worker,daemon=True).start()
ttk.Button(bar,text='Yenile',command=refresh).pack(side='left',padx=8)
def tick():
    refresh()
    root.after(5000,tick)
root.after(100,tick)
root.mainloop()
