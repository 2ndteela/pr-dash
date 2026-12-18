// pr-dash page behaviour. Server-side values arrive in the PD object defined just before this file.
const rows=[...document.querySelectorAll('.rows tr[data-repo]')];
function apply(){const r=document.getElementById('repo').value,q=document.getElementById('q').value.toLowerCase();
rows.forEach(t=>{t.hidden=(r&&t.dataset.repo!==r)||(q&&!t.textContent.toLowerCase().includes(q))})}
document.getElementById('repo').onchange=apply;document.getElementById('q').oninput=apply;
let dir={};document.querySelectorAll('th[data-sort]').forEach(th=>th.onclick=()=>{const k=th.dataset.sort;dir[k]=-(dir[k]||-1);
const tb=th.closest('table').querySelector('tbody');[...tb.querySelectorAll('tr[data-repo]')].sort((a,b)=>{const x=a.dataset[k],y=b.dataset[k];
return (k==='size'?(x-y):x.localeCompare(y))*dir[k]}).forEach(t=>tb.appendChild(t))});
addEventListener('keydown',e=>{if(e.target.matches('input,select'))return;
  if(e.key==='/'){e.preventDefault();document.getElementById('q').focus()}
  if(e.key==='r'&&PD.live){saveState();location.reload()}});

// --serve: keep filter/search/scroll across reloads; auto-refresh every refresh_minutes (paused while hidden or typing)
const STATE='prdash.state';
function saveState(){sessionStorage.setItem(STATE,JSON.stringify({repo:document.getElementById('repo').value,
  q:document.getElementById('q').value,y:scrollY}))}
try{const st=JSON.parse(sessionStorage.getItem(STATE)||'null');if(st){sessionStorage.removeItem(STATE);
  const sel=document.getElementById('repo');if([...sel.options].some(o=>o.value===st.repo||o.text===st.repo))sel.value=st.repo;
  document.getElementById('q').value=st.q;apply();scrollTo(0,st.y)}}catch(e){}
(function(){const ms=PD.every*60e3,el=document.getElementById('next');if(!ms||!el)return;let due=Date.now()+ms;
  const busy=()=>document.hidden||document.activeElement&&document.activeElement.matches('input,select');
  setInterval(()=>{let s=Math.max(0,Math.ceil((due-Date.now())/1e3));
    if(!s){if(busy()){due=Date.now()+15e3;s=15}else{saveState();location.reload();return}}
    el.textContent=`${s/60|0}:${String(s%60).padStart(2,'0')}`},1000);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden&&Date.now()>=due){saveState();location.reload()}})})();

// date + clock
const pad=n=>String(n).padStart(2,'0');
function tick(){const d=new Date();
  document.getElementById('clock').textContent=`${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
  document.getElementById('date').textContent=d.toLocaleDateString(undefined,{weekday:'short',year:'numeric',month:'short',day:'2-digit'}).toUpperCase()}
tick();setInterval(tick,1000);

// weather: Open-Meteo (no key). Location from --weather / PR_DASH_LATLON, else the browser; cached 15 min per location.
const WX={0:['clear','good'],1:['mostly clear','good'],2:['partly cloudy',''],3:['overcast','muted'],45:['fog','muted'],48:['rime fog','muted'],
  51:['drizzle','warn'],53:['drizzle','warn'],55:['heavy drizzle','warn'],56:['freezing drizzle','bad'],57:['freezing drizzle','bad'],
  61:['light rain','warn'],63:['rain','warn'],65:['heavy rain','bad'],66:['freezing rain','bad'],67:['freezing rain','bad'],
  71:['light snow','warn'],73:['snow','warn'],75:['heavy snow','bad'],77:['snow grains','warn'],80:['showers','warn'],81:['showers','warn'],
  82:['violent showers','bad'],85:['snow showers','warn'],86:['heavy snow showers','bad'],95:['thunderstorm','bad'],96:['t-storm + hail','bad'],99:['t-storm + hail','bad']};
const wxEl=document.getElementById('wx');
const WX_ON=PD.wx.on,WX_C=PD.wx.celsius;
const WX_KEY='prdash.wx:'+PD.wx.latlon+':'+(WX_C?'c':'f');
function showWx(w){const [label,cls]=WX[w.code]||['?',''];
  wxEl.innerHTML=`<span class="t ${cls}">${Math.round(w.temp)}°${WX_C?'C':'F'}</span> <span class="${cls}">${label}</span> <span class="dim">H</span> ${Math.round(w.hi)} <span class="dim">L</span> ${Math.round(w.lo)} <span class="dim">wind</span> ${Math.round(w.wind)}${WX_C?'km/h':'mph'}`}
async function loadWx(lat,lon){
  const u=`https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=temperature_2m,weather_code,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min&temperature_unit=${WX_C?'celsius':'fahrenheit'}&wind_speed_unit=${WX_C?'kmh':'mph'}&timezone=auto&forecast_days=1`;
  const j=await (await fetch(u)).json();
  const w={temp:j.current.temperature_2m,code:j.current.weather_code,wind:j.current.wind_speed_10m,hi:j.daily.temperature_2m_max[0],lo:j.daily.temperature_2m_min[0],at:Date.now()};
  localStorage.setItem(WX_KEY,JSON.stringify(w));showWx(w)}
(function(){
  if(!WX_ON)return wxEl.remove();
  try{const c=JSON.parse(localStorage.getItem(WX_KEY)||'null');if(c&&Date.now()-c.at<9e5){showWx(c);return}}catch(e){}
  const fixed=PD.wx.latlon.split(',').map(Number);
  const fail=()=>{wxEl.innerHTML='<span class="dim">wx: offline</span>'};
  if(fixed.length===2&&fixed.every(isFinite))return loadWx(...fixed).catch(fail);
  if(!navigator.geolocation)return fail();
  navigator.geolocation.getCurrentPosition(p=>loadWx(p.coords.latitude.toFixed(2),p.coords.longitude.toFixed(2)).catch(fail),fail,{maximumAge:36e5,timeout:1e4});
})();
