// Pi Day: stream digits of pi from Gibbons' unbounded spigot (BigInt).
(function(){const el=document.getElementById('pi');if(!el)return;
function* D(){let q=1n,r=0n,t=1n,k=1n,n=3n,l=3n;for(;;){if(4n*q+r-t<n*t){yield Number(n);const nr=10n*(r-n*t);
n=(10n*(3n*q+r))/t-10n*n;q*=10n;r=nr}else{const nr=(2n*q+r)*l,nn=(q*(7n*k)+2n+r*l)/(t*l);q*=k;t*=l;l+=2n;k+=1n;n=nn;r=nr}}}
const g=D(),cnt=document.getElementById('pin');let s='',i=0;const step=()=>{const d=g.next().value;s+=i===0?d+'.':d;i++;
if(s.length>160)s=s.slice(-160);el.textContent=s;cnt.textContent=i};
if(!THEME.anim||matchMedia('(prefers-reduced-motion: reduce)').matches){for(let j=0;j<101;j++)step();return}
const iv=setInterval(()=>{step();if(i>=3141)clearInterval(iv)},90)})();
