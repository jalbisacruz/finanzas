// v198 (Joe): feriados pagados de YoWash guardados como eventos de DÍA COMPLETO en Google Calendar
// (p. ej. vie 25 dic 2026 «YoWash cerrado (Navidad) – pago 8 h»). v176 ahora los lee (norm) y los suma como horas
// pagadas de YoWash a tarifa normal; v197 (estPay) y la pestaña Calendario usan esas mismas horas.
// Aquí: se muestran en Calendario («🎄 … · 8 h pagadas»), se vuelven a leer los calendarios guardados antes de v198
// (caché sin hv=198, que no tenía los eventos de día completo) y se sube la versión. Nada se escribe en Google Calendar.
(function(){
if(typeof render!=='function'||typeof EN!=='object'||!window._v176||typeof window.calRefresh!=='function')return; // enlace de Tony (v.html): no aplica
Object.assign(EN,{"h pagadas":"paid h","Sin turnos · día libre":"No shifts · day off"});
const W=window._v176,CAL_K='finanzas-cal-cache',TOK_K='finanzas-cal-tok',UI_K='finanzas-cal-ui',HV=198;
const tt=(k,...a)=>typeof T==='function'?T(k,...a):k.replace(/\{(\d+)\}/g,(_,i)=>a[i]??'');
const E=s=>typeof esc==='function'?esc(s):String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pad=n=>String(n).padStart(2,'0');
const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const pd=s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d)};
const add=(s,n)=>{const d=pd(s);d.setDate(d.getDate()+n);return iso(d)};
const tday=()=>typeof today==='function'?today():iso(new Date());
const ls=(k,d)=>{try{const v=JSON.parse(localStorage.getItem(k)||'null');return v==null?d:v}catch(e){return d}};
const cache=()=>ls(CAL_K,{items:[],at:0,ranges:[]});
const tok=()=>{try{const t=JSON.parse(sessionStorage.getItem(TOK_K)||'null');return t&&t.exp>Date.now()?t.token:null}catch(e){return null}};
const fmtH=h=>{const v=Math.round((+h||0)*10)/10;return Number.isInteger(v)?String(v):v.toFixed(1)};
const hols=d=>{try{return W.holsOn(d)}catch(e){return []}};
const skipped=d=>{const L=cache().items.filter(x=>x.day===d);return L.some(x=>x.hol)&&!hols(d).length?L.filter(x=>x.hol):[]};
const lbl=x=>'🎄 <b>'+E(x.t||'YoWash')+'</b>';
const css=document.createElement('style');css.textContent='.csh.hol{background:#ecfdf5;border:1px solid #16a34a;color:#14532d}.csh.hol.skip{opacity:.6;border-style:dashed}.cbar.bH{background:#15803d}';document.head.appendChild(css);
// ---------- mostrar en Calendario ----------
const dateOf=el=>{const m=/calGo\('dia','(\d{4}-\d\d-\d\d)'\)/.exec(el.getAttribute('onclick')||'');return m&&m[1]};
function rows(d){return hols(d).map(x=>'<div class="csh hol" data-h198="1"><span>'+lbl(x)+'</span><span>'+fmtH(x.ph)+' '+tt('h pagadas')+'</span></div>').join('')
  +skipped(d).map(x=>'<div class="csh hol skip" data-h198="1"><span>'+lbl(x)+'</span><span class="muted">—</span></div>').join('')}
function decorate(){
  const cal=document.getElementById('cal');if(!cal)return;cal.querySelectorAll('[data-h198]').forEach(n=>n.remove());
  const dv=cal.querySelector('#calday');
  if(dv){const p=W.period(),h=rows(p.a);if(h){const box=document.createElement('div');box.dataset.h198='1';box.innerHTML=h;const tl=dv.querySelector('.ctl');tl?dv.insertBefore(box,tl):dv.appendChild(box)}}
  cal.querySelectorAll('.cdc').forEach(c=>{const d=dateOf(c);if(!d)return;const h=rows(d);if(!h)return;const box=document.createElement('div');box.dataset.h198='1';box.innerHTML=h;
    const free=[...c.children].find(n=>/🌿/.test(n.textContent));free?c.insertBefore(box,free):c.appendChild(box);
    const none=[...c.children].find(n=>n.classList.contains('muted')&&n.textContent.trim()===tt('Sin turnos · día libre'));if(none&&hols(d).length)none.style.display='none'});
  cal.querySelectorAll('.cmd').forEach(c=>{const d=dateOf(c);if(!d)return;hols(d).forEach(x=>{const b=document.createElement('div');b.className='cbar bH';b.dataset.h198='1';b.title=(x.t||'')+' · '+fmtH(x.ph)+' h';
    b.innerHTML='<span>🎄 '+fmtH(x.ph)+' h</span>';const sp=[...c.children].find(n=>n.tagName==='SPAN'&&/flex:\s*1/.test(n.getAttribute('style')||''));sp?c.insertBefore(b,sp):c.appendChild(b)})});
}
// ---------- caché anterior a v198 (sin eventos de día completo) → volver a leer, solo lectura ----------
let busy=false;const tried=new Set();
async function refreshOld(force){
  const C=cache();if(C.hv===HV||busy||!(C.at>0)||!tok())return false;
  const a=ls(UI_K,{}).d||tday(),y=+a.slice(0,4),m=+a.slice(5,7),now=tday();
  const from=[add(iso(new Date(y,m-1,1)),-70),add(now,-35)].sort()[0],to=[add(iso(new Date(y,m,0)),7),add(now,42)].sort().pop();
  const k=from+'|'+to;if(tried.has(k)&&!force)return false;tried.add(k);busy=true;
  try{await W.fetchRange(from,to);busy=false;if(typeof unlocked!=='undefined'&&unlocked)render();return true}catch(e){busy=false;return false}
}
const _r=render;render=function(){const out=_r.apply(this,arguments);try{if(typeof tab!=='undefined'&&tab==='cal')decorate();if(typeof unlocked!=='undefined'&&unlocked)setTimeout(()=>refreshOld(false),120)}catch(e){console.error('v198',e)}return out};
window._v198={decorate,refreshOld,hols,HV};
})();
