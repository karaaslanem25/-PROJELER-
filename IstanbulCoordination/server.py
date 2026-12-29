"""İstanbul sivil koordinasyon prototipi. Python standart kütüphanesi."""
import argparse, json, sqlite3, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parent
DB=ROOT/'coordination.sqlite3'
# Yaklaşık ilçe merkezleri, idari sınır geometrisi değildir.
DISTRICTS={
 'Adalar':(40.88,29.09),'Arnavutköy':(41.18,28.74),'Ataşehir':(40.98,29.12),
 'Avcılar':(40.98,28.72),'Bağcılar':(41.04,28.86),'Bahçelievler':(41.00,28.86),
 'Bakırköy':(40.98,28.87),'Başakşehir':(41.10,28.80),'Bayrampaşa':(41.05,28.90),
 'Beşiktaş':(41.04,29.01),'Beykoz':(41.13,29.09),'Beylikdüzü':(41.00,28.64),
 'Beyoğlu':(41.03,28.97),'Büyükçekmece':(41.02,28.58),'Çatalca':(41.14,28.46),
 'Çekmeköy':(41.04,29.18),'Esenler':(41.04,28.88),'Esenyurt':(41.03,28.68),
 'Eyüpsultan':(41.05,28.93),'Fatih':(41.02,28.95),'Gaziosmanpaşa':(41.06,28.91),
 'Güngören':(41.02,28.87),'Kadıköy':(40.99,29.03),'Kağıthane':(41.08,28.97),
 'Kartal':(40.89,29.19),'Küçükçekmece':(41.00,28.78),'Maltepe':(40.94,29.13),
 'Pendik':(40.88,29.23),'Sancaktepe':(41.00,29.23),'Sarıyer':(41.17,29.05),
 'Silivri':(41.07,28.25),'Sultanbeyli':(40.96,29.27),'Sultangazi':(41.10,28.89),
 'Şile':(41.18,29.61),'Şişli':(41.06,28.99),'Tuzla':(40.82,29.30),
 'Ümraniye':(41.02,29.09),'Üsküdar':(41.02,29.02),'Zeytinburnu':(41.00,28.90)}
lock=threading.Lock()
feeds={}
stop=threading.Event()
def stamp(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def db():
    conn=sqlite3.connect(DB,timeout=10)
    conn.row_factory=sqlite3.Row
    conn.execute('CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, district TEXT NOT NULL, category TEXT NOT NULL, note TEXT NOT NULL, status TEXT NOT NULL, created TEXT NOT NULL)')
    return conn
def fetch(url,params):
    with urlopen(Request(url+'?'+urlencode(params),headers={'User-Agent':'IstanbulCoordination/1.0'}),timeout=20) as r:
        return json.load(r)
def weather():
    r=fetch('https://api.open-meteo.com/v1/forecast',{'latitude':'41.01','longitude':'28.97',
      'current':'temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m','timezone':'UTC'})
    return r['current']
def quakes():
    r=fetch('https://servisnet.afad.gov.tr/apigateway/deprem/apiv2/event/filter',
            {'format':'json','minlat':39.5,'maxlat':42,'minlon':26.5,'maxlon':31.5,'limit':100})
    if not isinstance(r,list): raise ValueError('AFAD yanıtı liste değil')
    return [{k:x.get(k) for k in ('eventID','location','magnitude','type','depth','date','latitude','longitude')} for x in r]
def air():
    return fetch('https://air-quality-api.open-meteo.com/v1/air-quality',
       {'latitude':'41.01','longitude':'28.97','current':'pm2_5,pm10,european_aqi','timezone':'UTC'})['current']
SOURCES={'weather':(weather,300),'quakes':(quakes,15),'air':(air,900)}
def update(name):
    fn,interval=SOURCES[name]
    while not stop.is_set():
        try:
            data=fn()
            with lock: feeds[name]={'data':data,'updated':stamp(),'error':None}
        except Exception as exc:
            with lock:
                old=feeds.get(name,{})
                feeds[name]={'data':old.get('data'),'updated':old.get('updated'),'error':type(exc).__name__}
        stop.wait(interval)
def snapshot():
    with lock:
        result={k:feeds.get(k,{'data':None,'updated':None,'error':None}) for k in SOURCES}
    with db() as conn: reports=[dict(r) for r in conn.execute('SELECT * FROM reports ORDER BY id DESC LIMIT 300')]
    return {'clock':stamp(),'feeds':result,'reports':reports,'districts':DISTRICTS}
CATEGORIES=('Yangın bildirimi','Su baskını','Ulaşım kesintisi','Altyapı','Diğer')
def create_report(data):
    district=data.get('district');category=data.get('category');note=data.get('note','')
    if district not in DISTRICTS or category not in CATEGORIES or not isinstance(note,str) or not 1<=len(note.strip())<=500:
        raise ValueError('İlçe, tür ve 1–500 karakterlik açıklama gerekli.')
    with db() as conn:
        return conn.execute('INSERT INTO reports(district,category,note,status,created) VALUES(?,?,?,?,?)',
                            (district,category,note.strip(),'Açık',stamp())).lastrowid
def close_report(id):
    with db() as conn: return conn.execute("UPDATE reports SET status='Kapalı' WHERE id=? AND status='Açık'",(id,)).rowcount
class Handler(BaseHTTPRequestHandler):
    def send(self,body,mime='application/json; charset=utf-8',status=200):
        if not isinstance(body,(str,bytes)): body=json.dumps(body,ensure_ascii=False)
        if isinstance(body,str): body=body.encode('utf-8')
        self.send_response(status);self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store')
        self.end_headers();self.wfile.write(body)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/api/snapshot':return self.send(snapshot())
        files={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css')}
        if path in files:
            name,mime=files[path]
            return self.send((ROOT/'web'/name).read_bytes(),mime+'; charset=utf-8')
        self.send({'error':'Bulunamadı'},status=404)
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=4096: raise ValueError('Geçersiz kayıt')
            data=json.loads(self.rfile.read(size))
            if self.path=='/api/reports': return self.send({'id':create_report(data)},status=201)
            if self.path=='/api/close': return self.send({'changed':close_report(int(data['id']))})
            self.send({'error':'Bulunamadı'},status=404)
        except (ValueError,KeyError,TypeError) as e: self.send({'error':str(e)},status=400)
    def log_message(self,*args): pass
def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);args=p.parse_args()
    try: http=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    except OSError: http=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    for name in SOURCES: threading.Thread(target=update,args=(name,),daemon=True).start()
    print('Panel: http://127.0.0.1:'+str(http.server_port),flush=True)
    try: http.serve_forever()
    except KeyboardInterrupt: pass
    finally: stop.set();http.server_close()
if __name__=='__main__':main()
