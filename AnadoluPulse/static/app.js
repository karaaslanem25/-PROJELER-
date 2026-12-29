const el=id=>document.getElementById(id);
const token=globalThis.crypto?.randomUUID?.() || Date.now().toString(36)+Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2);
const stamp=s=>s ? new Date(s).toLocaleString('tr-TR',{timeZone:'UTC'})+' UTC' : 'Henüz veri alınamadı';
async function presence(){try{const r=await fetch('/api/presence',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token})});if(!r.ok)throw Error();const d=await r.json();el('views').textContent=d.views.toLocaleString('tr-TR');el('active').textContent=d.active.toLocaleString('tr-TR')}catch{el('active').textContent='—'}}
function cell(row,text){const c=document.createElement('td');c.textContent=text??'—';row.append(c)}
let busy=false;
let cities=[];
function chart(){
const series=cities.find(x=>x.city===el('citySelect').value)?.forecast||[];
const box=el('chart');box.replaceChildren();if(series.length<2){box.textContent='Tahmin verisi bekleniyor';return}
const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 800 190');
const values=series.map(x=>x.value),lo=Math.min(...values)-1,hi=Math.max(...values)+1;
const pts=values.map((v,i)=>[42+i*720/(values.length-1),145-(v-lo)/(hi-lo)*125]);
const line=document.createElementNS(ns,'polyline');line.setAttribute('points',pts.map(p=>p.join(',')).join(' '));line.setAttribute('fill','none');line.setAttribute('stroke','#58e2d0');line.setAttribute('stroke-width','3');svg.append(line);
function label(x,y,t){const s=document.createElementNS(ns,'text');s.setAttribute('x',x);s.setAttribute('y',y);s.setAttribute('fill','#9bb0c4');s.setAttribute('font-size','13');s.textContent=t;svg.append(s)}
label(0,20,hi.toFixed(0)+'°');label(0,145,lo.toFixed(0)+'°');
for(const i of [0,Math.floor((series.length-1)/2),series.length-1])label(Math.min(pts[i][0],720),177,series[i].time.slice(11,16));
box.append(svg)}
el('citySelect').addEventListener('change',chart);
async function refresh(){if(busy)return;busy=true;el('status').textContent='Kaynaklar sorgulanıyor';
try{const r=await fetch('/api/overview');if(!r.ok)throw Error();const d=await r.json();
const w=d.weather,q=d.quakes;el('weatherTime').textContent=stamp(w.updated)+(w.error?' · Kaynak hatası, varsa önceki veri':'');
const selected=el('citySelect').value;cities=w.data;el('citySelect').replaceChildren();for(const x of cities){const opt=document.createElement('option');opt.value=x.city;opt.textContent=x.city;el('citySelect').append(opt)}if(cities.some(x=>x.city===selected))el('citySelect').value=selected;chart();
el('quakeTime').textContent=stamp(q.updated)+(q.error?' · Kaynak hatası, varsa önceki veri':'');
el('weather').replaceChildren();el('temp').textContent=w.data[0]?.temperature_2m!=null?w.data[0].temperature_2m+' °C':'—';
const max=Math.max(1,...w.data.map(x=>Math.abs(x.temperature_2m||0)));
for(const x of w.data){const row=document.createElement('div');row.className='barrow';const name=document.createElement('span');name.textContent=x.city;const track=document.createElement('div');track.className='track';const fill=document.createElement('div');fill.className='fill';fill.style.width=(Math.abs(x.temperature_2m||0)/max*100)+'%';track.append(fill);const val=document.createElement('span');val.textContent=x.temperature_2m+' °C';row.append(name,track,val);el('weather').append(row)}
el('quakeCount').textContent=q.updated?q.data.length:'—';el('quakes').replaceChildren();
for(const x of q.data.slice(0,30)){const row=document.createElement('tr');cell(row,x.place);cell(row,x.magnitude);cell(row,stamp(x.time));el('quakes').append(row)}
if(!q.data.length){const row=document.createElement('tr');cell(row,q.error?'Kaynağa erişilemedi':'Bu aralıkta kayıt yok');el('quakes').append(row)}
el('status').textContent=w.error||q.error?'Bazı kaynaklara erişilemedi':'Kaynaklar güncellendi';
}catch{el('status').textContent='Sunucuya erişilemedi'}finally{busy=false}}
el('refresh').addEventListener('click',refresh);presence();refresh();setInterval(presence,30000);setInterval(refresh,120000);
