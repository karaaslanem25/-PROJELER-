from flask import Flask, jsonify, render_template, request, Response
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json, sqlite3, threading, time, os
from xml.sax.saxutils import escape

BASE = Path(__file__).resolve().parent
DB = BASE / 'pulse.sqlite3'
app = Flask(__name__)
lock = threading.Lock()
cache = {}
CITIES = {'Ankara': (39.93, 32.85), 'İstanbul': (41.01, 28.98),
          'İzmir': (38.42, 27.14), 'Diyarbakır': (37.91, 40.22),
          'Erzurum': (39.90, 41.27), 'Antalya': (36.90, 30.70)}

def database():
    conn = sqlite3.connect(DB, timeout=15)
    conn.execute('CREATE TABLE IF NOT EXISTS stats (id INTEGER PRIMARY KEY, views INTEGER NOT NULL)')
    conn.execute('INSERT OR IGNORE INTO stats VALUES (1,0)')
    conn.execute('CREATE TABLE IF NOT EXISTS presence (token TEXT PRIMARY KEY, seen REAL NOT NULL)')
    return conn

@app.template_filter('utcstamp')
def utcstamp(value):
    return datetime.fromtimestamp(value / 1000, timezone.utc).strftime('%d.%m.%Y %H:%M')

def fetch(url):
    with urlopen(Request(url, headers={'User-Agent': 'AnadoluPulse/1.0'}), timeout=15) as r:
        return json.load(r)

def weather():
    params = {'latitude': ','.join(str(v[0]) for v in CITIES.values()),
              'longitude': ','.join(str(v[1]) for v in CITIES.values()),
              'current': 'temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m',
              'hourly': 'temperature_2m', 'forecast_days': 2, 'timezone': 'UTC'}
    raw = fetch('https://api.open-meteo.com/v1/forecast?' + urlencode(params))
    if isinstance(raw, dict):
        raw = [raw]
    results = []
    for name, item in zip(CITIES, raw):
        hourly = item['hourly']
        current_hour = item['current']['time'][:13]
        series = [{'time': t, 'value': v} for t, v in zip(hourly['time'], hourly['temperature_2m'])
                  if t[:13] >= current_hour and v is not None][:24]
        results.append({'city': name, **item['current'], 'forecast': series})
    return results

def quakes():
    start = (datetime.now(timezone.utc) - timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%S')
    params = {'format':'geojson','starttime':start,'minlatitude':35,'maxlatitude':43,
              'minlongitude':25,'maxlongitude':46,'eventtype':'earthquake',
              'orderby':'time','limit':2000}
    data = fetch('https://earthquake.usgs.gov/fdsnws/event/1/query?' + urlencode(params))
    return [{'place': f['properties'].get('place'), 'magnitude': f['properties'].get('mag'),
             'time': f['properties']['time'], 'depth_km': f['geometry']['coordinates'][2]}
            for f in data['features']]

def collect(key, fn):
    now = time.time()
    with lock:
        old = cache.get(key)
    if old and now - old['attempt'] < 90:
        return old
    try:
        result = {'data': fn(), 'updated': datetime.now(timezone.utc).isoformat(),
                  'attempt': now, 'error': None}
    except Exception as exc:
        result = {'data': old['data'] if old else [], 'updated': old['updated'] if old else None,
                  'attempt': now, 'error': type(exc).__name__}
    with lock:
        cache[key] = result
    return result

@app.get('/')
def index():
    with database() as db:
        db.execute('UPDATE stats SET views=views+1 WHERE id=1')
    return render_template('index.html')

@app.get('/api/overview')
def overview():
    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(collect, 'weather', weather)
        b = pool.submit(collect, 'quakes', quakes)
        return jsonify(weather=a.result(), quakes=b.result())

@app.post('/api/presence')
def presence():
    token = (request.get_json(silent=True) or {}).get('token', '')
    if not isinstance(token, str) or not 16 <= len(token) <= 80:
        return jsonify(error='Geçersiz oturum'), 400
    now = time.time()
    with database() as db:
        db.execute('DELETE FROM presence WHERE seen < ?', (now-90,))
        db.execute('INSERT OR REPLACE INTO presence VALUES (?,?)', (token, now))
        views = db.execute('SELECT views FROM stats WHERE id=1').fetchone()[0]
        active = db.execute('SELECT COUNT(*) FROM presence').fetchone()[0]
    return jsonify(views=views, active=active)

@app.get('/hakkinda')
def about():
    return render_template('about.html')

@app.get('/meteoroloji')
def meteorology():
    result = collect('weather', weather)
    return render_template('bulletin.html', title='Türkiye meteoroloji göstergeleri',
                           kind='weather', result=result)

@app.get('/deprem')
def earthquake():
    result = collect('quakes', quakes)
    return render_template('bulletin.html', title='Bölgesel deprem kayıtları',
                           kind='quakes', result=result)

@app.get('/robots.txt')
def robots():
    base = os.environ.get('PUBLIC_BASE_URL','').rstrip('/')
    sitemap = '\nSitemap: ' + base + '/sitemap.xml\n' if base else ''
    return Response('User-agent: *\nAllow: /\nDisallow: /api/\n' + sitemap, mimetype='text/plain')

@app.get('/sitemap.xml')
def sitemap():
    base = os.environ.get('PUBLIC_BASE_URL','').rstrip('/')
    urls = ''.join('<url><loc>' + escape(base + p) + '</loc></url>' for p in ['/', '/hakkinda', '/meteoroloji', '/deprem']) if base else ''
    return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + '</urlset>', mimetype='application/xml')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5055, threaded=True)
