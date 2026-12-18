// New Year's countdown and pixel fireworks (also used by Guy Fawkes Night).
(function(){const el=document.getElementById('nycd');if(el){const tgt=new Date(+el.dataset.year,0,1);
const t=()=>{let s=Math.max(0,(tgt-new Date())/1e3|0);if(!s){el.textContent='HAPPY NEW YEAR '+el.dataset.year;return}
const p=n=>String(n).padStart(2,'0'),dd=s/86400|0;el.textContent=`T-MINUS ${dd?dd+'d ':''}${p(s/3600%24|0)}:${p(s/60%60|0)}:${p(s%60)} TO ${el.dataset.year}`};
t();setInterval(t,1000)}
const cv=document.getElementById('fw');if(!cv||!THEME.anim||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
const cx=cv.getContext('2d'),C=['#f85149','#3fb950','#e3b341','#4493f8','#db61a2','#a371f7','#f0f3f6'];let P=[];
const size=()=>{cv.width=cv.offsetWidth;cv.height=cv.offsetHeight};size();addEventListener('resize',size);
function burst(){const x=Math.random()*cv.width,y=cv.height*(.2+Math.random()*.4),c=C[Math.random()*C.length|0],n=28+Math.random()*20|0;
for(let i=0;i<n;i++){const a=i/n*6.283,v=.8+Math.random()*1.6;P.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:1,c})}}
function f(){cx.clearRect(0,0,cv.width,cv.height);if(Math.random()<+cv.dataset.rate)burst();
P=P.filter(p=>(p.l-=.012)>0);for(const p of P){p.x+=p.vx;p.y+=p.vy;p.vy+=.025;cx.globalAlpha=p.l;cx.fillStyle=p.c;
cx.fillRect(Math.round(p.x/3)*3,Math.round(p.y/3)*3,3,3)}requestAnimationFrame(f)}f()})();
