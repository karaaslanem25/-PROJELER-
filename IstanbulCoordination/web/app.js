const el=id=>document.getElementById(id);
let data=null, selected='', known=null, audioCtx=null, soundOn=false, pending=false;
const labels={weather:'Meteoroloji · Open-Meteo',air:'Hava kalitesi · Open-Meteo',quakes:'Deprem · AFAD Deprem Dairesi'};
function make(tag,txt,cls){const n=document.createElement(tag);if(txt!=null)n.textContent=txt;if(cls)n.className=cls;return n;}
function beep(){
  if(!soundOn||!audioCtx)return;
  const osc=audioCtx.createOscillator(),gain=audioCtx.createGain(),t=audioCtx.currentTime;
  osc.type='sine';osc.frequency.setValueAtTime(720,t);osc.frequency.setValueAtTime(960,t+.15);
  gain.gain.setValueAtTime(.06,t);gain.gain.exponentialRampToValueAtTime(.001,t+.4);
  osc.connect(gain);gain.connect(audioCtx.destination);osc.start(t);osc.stop(t+.4);
}
el('sound').onclick=async()=>{
  try{
    audioCtx=audioCtx||new AudioContext();await audioCtx.resume();soundOn=!soundOn;
    el('sound').textContent=soundOn?'Sesli bildirimi kapat':'Sesli bildirimi aç';
    if(soundOn)beep();
  }catch{el('message').textContent='Tarayıcı ses çıkışını başlatamadı.';}
};
function initDistricts(){
  if(el('reportDistrict').options.length)return;
  el('district').append(new Option('Tüm ilçeler',''));
  for(const name of Object.keys(data.districts)){
    el('district').append(new Option(name,name));el('reportDistrict').append(new Option(name,name));
  }
}
function position(lat,lon){
  const canvas=el('map'),pad=34;
  return [pad+(lon-28.15)/(29.75-28.15)*(canvas.width-2*pad),
          canvas.height-pad-(lat-40.75)/(41.35-40.75)*(canvas.height-2*pad)];
}
function drawMap(){
  if(!data)return;
  const canvas=el('map'),ctx=canvas.getContext('2d');
  ctx.clearRect(0,0,canvas.width,canvas.height);ctx.strokeStyle='#233b4d';ctx.lineWidth=1;
  for(let x=28.2;x<=29.7;x+=.1){
    const [px]=position(40.75,x);ctx.beginPath();ctx.moveTo(px,10);ctx.lineTo(px,canvas.height-25);ctx.stroke();
  }
  for(let y=40.8;y<=41.3;y+=.1){
    const [,py]=position(y,28.15);ctx.beginPath();ctx.moveTo(25,py);ctx.lineTo(canvas.width-15,py);ctx.stroke();
  }
  ctx.font='15px Segoe UI';ctx.fillStyle='#8ea8bc';ctx.fillText('Yaklaşık merkezler · boylam / enlem',20,22);
  const open=new Set(data.reports.filter(r=>r.status==='Açık').map(r=>r.district));
  for(const [name,[lat,lon]] of Object.entries(data.districts)){
    const [x,y]=position(lat,lon);ctx.beginPath();ctx.arc(x,y,name===selected?9:5,0,Math.PI*2);
    ctx.fillStyle=open.has(name)?'#f5bc70':name===selected?'#ffffff':'#55d9cf';ctx.fill();
  }
  if(selected&&data.districts[selected]){
    const [x,y]=position(...data.districts[selected]);ctx.fillStyle='#eaf4fb';ctx.font='bold 18px Segoe UI';
    ctx.fillText(selected,Math.min(x+12,canvas.width-145),Math.max(y-10,40));
  }
}
function selectDistrict(name){
  selected=name;el('district').value=name;
  el('selected').textContent=name?name+' · Yerel bildirim filtresi':'Tüm ilçeler';
  if(name)el('reportDistrict').value=name;
  drawMap();if(data)renderReports();
}
el('map').onclick=e=>{
  if(!data)return;
  const rect=e.currentTarget.getBoundingClientRect(),x=(e.clientX-rect.left)*e.currentTarget.width/rect.width,
        y=(e.clientY-rect.top)*e.currentTarget.height/rect.height;
  let nearest='',dist=22;
  for(const [name,coords] of Object.entries(data.districts)){
    const [px,py]=position(...coords),d=Math.hypot(px-x,py-y);
    if(d<dist){dist=d;nearest=name;}
  }
  if(nearest)selectDistrict(nearest);
};
el('district').onchange=e=>selectDistrict(e.target.value);
el('all').onclick=()=>selectDistrict('');
async function post(path,body){
  const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const result=await r.json();if(!r.ok)throw Error(result.error||'İşlem başarısız');return result;
}
el('form').onsubmit=async e=>{
  e.preventDefault();
  try{
    await post('/api/reports',{district:el('reportDistrict').value,category:el('category').value,note:el('note').value});
    el('note').value='';el('message').textContent='Bildirim kaydedildi.';await refresh();
  }catch(err){el('message').textContent=err.message;}
};
function renderReports(){
  const box=el('reports');box.replaceChildren();
  const rows=data.reports.filter(r=>!selected||r.district===selected);
  if(!rows.length)box.append(make('p','Bu görünümde kayıt yok.'));
  for(const r of rows){
    const item=make('div',null,'entry');
    item.append(make('b','#'+r.id+' · '+r.district+' · '+r.category),
      make('p',r.note),make('p',r.created+' · '+r.status));
    if(r.status==='Açık'){
      const b=make('button','Kapat');b.onclick=async()=>{
        try{await post('/api/close',{id:r.id});await refresh();}catch(e){el('message').textContent=e.message;}
      };item.append(b);
    }
    box.append(item);
  }
}
function render(){
  initDistricts();
  const w=data.feeds.weather.data,a=data.feeds.air.data,q=data.feeds.quakes.data;
  el('temp').textContent=w?.temperature_2m!=null?w.temperature_2m+' °C':'—';
  el('pm').textContent=a?.pm2_5??'—';
  const recent=Array.isArray(q)?q.filter(x=>Date.parse(x.date+'Z')>=Date.now()-86400000):[];
  el('quakeCount').textContent=Array.isArray(q)?recent.length:'—';
  el('openCount').textContent=data.reports.filter(r=>r.status==='Açık').length;
  const ids=new Set(data.reports.map(r=>r.id));
  if(known&&[...ids].some(id=>!known.has(id)))beep();
  known=ids;drawMap();renderReports();
  const qb=el('quakes');qb.replaceChildren();
  if(!recent.length)qb.append(make('p',Array.isArray(q)?'Son 24 saatte kayıt yok.':'Kaynak bekleniyor.'));
  for(const r of recent.slice(0,20)){
    const item=make('div',null,'entry');
    item.append(make('b',(r.location||'Konum yok')+' · '+(r.magnitude??'—')+' '+(r.type||'')),
      make('p',r.date+' UTC · '+(r.depth??'—')+' km'));qb.append(item);
  }
  const sb=el('sources');sb.replaceChildren();
  for(const [k,v] of Object.entries(data.feeds)){
    const row=make('div',null,'source');row.append(make('span',labels[k]),
      make('span',v.error?'Hata · '+(v.updated||'veri yok'):(v.updated||'Bekleniyor'),v.error?'warn':''));
    sb.append(row);
  }
}
async function refresh(){
  if(pending)return;pending=true;
  try{const r=await fetch('/api/snapshot');if(!r.ok)throw Error();data=await r.json();render();}
  catch{el('message').textContent='Yerel sunucuya erişilemiyor.';}finally{pending=false;}
}
function clock(){el('clock').textContent=new Date().toISOString().slice(11,19);}
clock();setInterval(clock,1000);refresh();setInterval(refresh,5000);
