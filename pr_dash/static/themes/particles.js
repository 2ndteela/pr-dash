// Shared by all holiday themes: falling/rising particles and the banner's [x] (hide for today).
(function(){const P=THEME.particles;if(!P||!THEME.anim||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
const box=document.createElement('div');box.className='fx';document.body.appendChild(box);
for(let i=0;i<P.count;i++){const s=document.createElement('i'),d=P.min+Math.random()*(P.max-P.min);
s.className=P.dir;s.style.backgroundImage=`url("${P.urls[i%P.urls.length]}")`;s.style.left=(Math.random()*100)+'vw';
s.style.animationDuration=d+'s';s.style.animationDelay=(-Math.random()*d)+'s';
s.style.setProperty('--s',(.7+Math.random()*.8).toFixed(2));s.style.setProperty('--dx',(Math.random()*160-80|0)+'px');
s.style.setProperty('--r',(Math.random()*720-360|0)+'deg');box.appendChild(s)}})();
(function(){const h=document.getElementById('holiday');if(!h)return;const k='prdash.hide:'+THEME.name+':'+THEME.day;
if(localStorage.getItem(k))h.remove();else h.querySelector('.hx').onclick=e=>{e.preventDefault();localStorage.setItem(k,1);h.remove()}})();
