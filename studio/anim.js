const cl=x=>Math.max(0,Math.min(1,x)),e=x=>1-Math.pow(1-cl(x),3);
function setT(t){document.querySelector('.bar i').style.width=t/T[5]*100+'%';document.querySelectorAll('.s').forEach((s,i)=>{const on=t>=T[i]&&t<T[i+1];s.style.opacity=on?1:0;if(!on)return;const u=t-T[i],d=Math.min(T[i+1],V)-T[i];
s.querySelectorAll('.h,.sub,.card').forEach((n,j)=>{const k=i==0&&j==0?1:e((u-j*.16)/.4);n.style.opacity=k;n.style.transform=`translateY(${(1-k)*60}px)`});
s.querySelectorAll('[data-a]').forEach(n=>{const k=e((u-n.dataset.a*d)/.35);n.style.opacity=k;n.style.transform=`scale(${.85+.15*k})`});
s.querySelectorAll('[data-hl]').forEach(n=>{n.style.background=u>n.dataset.hl*d?getComputedStyle(n).getPropertyValue('--c'):'transparent'});
s.querySelectorAll('[data-off]').forEach(n=>{const f=u>n.dataset.off*d;n.textContent=f?'مقفول':'مفتوح';n.style.background=f?'#1C8A4B':'#D03434'})})}