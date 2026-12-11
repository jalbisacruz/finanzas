// v193 (Joe): 📅 Calendario ahora también MUESTRA los otros eventos con hora de tu calendario principal de Google
// (por ejemplo «Maharaja Restaurant 11:00–13:00»), además de los turnos Walmart y YoWash.
// Solo se muestran: NO cuentan para salario, cheques, horas de trabajo, sueño, horas libres ni conflictos.
// shifts()/pay()/checksIn() de v176 no se tocan: los extras viven aparte, en finanzas-cal-cache → extras.
// Se ignoran los eventos de todo el día, los cancelados y los rechazados. Nada se escribe en Google Calendar.
// Caché con versión (v:2): si el caché viene de una versión vieja (sin extras), al abrir Calendario con permiso
// activo se vuelve a leer solo, sin tocar «Actualizar».
(function(){
if(typeof render!=='function'||typeof EN!=='object'||!window._v176||typeof window.calRefresh!=='function')return; // enlace de Tony (v.html): no aplica
Object.assign(EN,{"Otros eventos":"Other events","(sin título)":"(no title)","otro evento":"other event","otros eventos":"other events","solo se muestran. No cuentan para salario, sueño ni horas libres.":"display only. They do not count for pay, sleep or free hours."});
const CAL_K='finanzas-cal-cache',TOK_K='finanzas-cal-tok',UI_K='finanzas-cal-ui',VER=2,COL='#d97706';
const pad=n=>String(n).padStart(2,'0');
const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const pd=s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d)};
const add=(s,n)=>{const d=pd(s);d.setDate(d.getDate()+n);return iso(d)};
const tday=()=>typeof today==='function'?today():iso(new Date());
const hm=m=>{m=((Math.round(m)%1440)+1440)%1440;return Math.floor(m/60)+':'+pad(m%60)};
const E=s=>typeof esc==='function'?esc(s):String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const ls=(k,d)=>{try{const v=JSON.parse(localStorage.getItem(k)||'null');return v==null?d:v}catch(e){return d}};
const cache=()=>ls(CAL_K,{items:[],at:0,ranges:[]});
const DOW=['Dom','Lun','Mar','Mié','Jue','Vie','Sáb'],MES=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];
// ---------- 1) leer: un evento con hora que NO es Walmart/YoWash ----------
function normX(ev){
  if(!ev||ev.status==='cancelled'||!ev.start||!ev.start.dateTime||!ev.end||!ev.end.dateTime)return null;   // todo el día / cancelado
  const sm=String(ev.summary||'');if(/^\s*(walmart|yowash)/i.test(sm))return null;                        // esos son turnos (v176)
  if(ev.eventType==='workingLocation'||ev.eventType==='birthday')return null;
  const me=(ev.attendees||[]).find(a=>a&&a.self);if(me&&me.responseStatus==='declined')return null;     // rechazado
  const a=new Date(ev.start.dateTime),b=new Date(ev.end.dateTime);if(isNaN(a)||isNaN(b))return null;
  const s=a.getHours()*60+a.getMinutes();let e=s+Math.round((b-a)/60000);if(e<=s)e=s+30;
  return {id:ev.id,job:'otro',day:iso(a),s,e,t:sm.trim()||'(sin título)',loc:String(ev.location||'')};
}
// v176 hace la petición; aquí solo se «escucha» la misma respuesta (una sola llamada a Google, sin permisos nuevos)
const PEND={};
async function tap(url,rc){
  const j=await rc.json(),q=new URL(url).searchParams,k=q.get('timeMin')+'|'+q.get('timeMax');
  if(!q.get('pageToken'))PEND[k]=[];
  (PEND[k]=PEND[k]||[]);(j.items||[]).forEach(x=>{const n=normX(x);if(n)PEND[k].push(n)});
  if(j.nextPageToken)return;
  const from=iso(new Date(q.get('timeMin'))),to=add(iso(new Date(q.get('timeMax'))),-1),C=cache();
  const keep=C.v===VER?(C.extras||[]):[],xr=C.v===VER?(C.xr||[]):[];
  C.extras=keep.filter(x=>x.day<from||x.day>to).concat(PEND[k]).sort((a,b)=>a.day<b.day?-1:a.day>b.day?1:a.s-b.s);
  C.xr=xr.concat([[from,to]]).slice(-12);C.v=VER;delete PEND[k];
  localStorage.setItem(CAL_K,JSON.stringify(C));
}
const _f=window.fetch.bind(window);
window.fetch=async function(input,init){
  const r=await _f(input,init);
  try{const u=typeof input==='string'?input:(input&&input.url)||String(input);
    if(r.ok&&/googleapis\.com\/calendar\/v3\/calendars\/primary\/events/.test(u))await tap(u,r.clone())}catch(e){console.warn('v193',e)}
  return r};
// ---------- 2) datos aparte de los turnos ----------
const extras=d=>{const C=cache();return C.v===VER?(C.extras||[]).filter(x=>x.day===d).sort((a,b)=>a.s-b.s):[]};
const extrasIn=(a,b)=>{const C=cache();return C.v===VER?(C.extras||[]).filter(x=>x.day>=a&&x.day<=b).sort((x,y)=>x.day<y.day?-1:x.day>y.day?1:x.s-y.s):[]};
// ---------- 3) caché viejo → volver a leer solo (si el permiso de Google está activo) ----------
const tok=()=>{try{const t=JSON.parse(sessionStorage.getItem(TOK_K)||'null');return t&&t.exp>Date.now()?t.token:null}catch(e){return null}};
const span=()=>{const a=ls(UI_K,{}).d||tday(),y=+a.slice(0,4),m=+a.slice(5,7);return [add(iso(new Date(y,m-1,1)),-70),add(iso(new Date(y,m,0)),7)]};
const xcov=(a,b)=>{const C=cache();return C.v===VER&&(C.xr||[]).some(([x,y])=>x<=a&&y>=b)};
const tried=new Set();
function ensure(){const C=cache();if(!(C.at>0)||!tok())return;const [a,b]=span(),k=a+'|'+b;
  if(xcov(a,b)||tried.has(k))return;tried.add(k);window.calRefresh()}
// ---------- 4) mostrar ----------
const css=document.createElement('style');css.textContent=`.cbx{background:#fef3c7;border:2px solid ${COL};color:#78350f;z-index:2}.csh.ex{background:#fef3c7}.csh.ex .muted{font-size:12px;color:#92400e}.bX{background:${COL}}
.cnote{font-size:12px;color:#92400e;background:#fffbeb;border-radius:8px;padding:6px 8px;margin-top:10px}`;document.head.appendChild(css);
const PH='var(--ph)',topc=m=>`calc(${(m-240)/60} * ${PH})`,hgtc=m=>`calc(${m/60} * ${PH} - 2px)`;
const ttl=x=>`${x.t} ${hm(x.s)}–${hm(x.e)}${x.loc?' · '+x.loc:''}`;
function dayBlocks(d,ctl){
  const L=extras(d);if(!L.length)return;let sh=[];try{sh=_v176.shifts(d)}catch(e){}
  const lanes=[];L.forEach(x=>{let i=lanes.findIndex(e=>e<=x.s);if(i<0){i=lanes.length;lanes.push(0)}lanes[i]=x.e;x.__l=i});
  const n=Math.max(1,lanes.length);
  L.forEach(x=>{const a=Math.max(240,x.s),b=Math.min(1440,x.e);if(b<=a)return;
    const over=sh.some(y=>y.s<b&&y.e>a),L0=over?50:0,W=100-L0,sm=b-a<35,div=document.createElement('div');
    div.className='cblk cbx'+(sm?' csm':'');div.dataset.cx='1';div.dataset.id=x.id;div.title=ttl(x);
    div.style.cssText=`top:${topc(a)};height:${hgtc(b-a)};left:calc(${L0+W*x.__l/n}% + 5px);right:auto;width:calc(${W/n}% - 10px)`;
    div.innerHTML=`🗓️ <b>${E(x.t)}</b> ${hm(x.s)} – ${hm(x.e)}${x.loc&&!sm?`<br><span class="cmut">${E(x.loc)}</span>`:''}`;ctl.appendChild(div)});
}
function cardRows(card,d){
  const L=extras(d);if(!L.length)return;const last=[...card.children].reverse().find(c=>c.classList.contains('muted')&&/🌿/.test(c.textContent));
  L.forEach(x=>{const r=document.createElement('div');r.className='csh ex';r.dataset.cx='1';r.dataset.id=x.id;r.title=ttl(x);
    r.innerHTML=`<span>🗓️ <b>${E(x.t)}</b>${x.loc?`<div class="muted">${E(x.loc)}</div>`:''}</span><span>${hm(x.s)} – ${hm(x.e)}</span>`;
    last?card.insertBefore(r,last):card.appendChild(r)});
}
function monthBars(cell,d){
  const L=extras(d);if(!L.length)return;const sp=[...cell.children].find(c=>c.tagName==='SPAN'&&/flex:\s*1/.test(c.getAttribute('style')||''));
  L.forEach(x=>{const b=document.createElement('div');b.className='cbar bX';b.dataset.cx='1';b.dataset.id=x.id;b.title=ttl(x);
    b.innerHTML=`<span>${hm(x.s)}–${hm(x.e)} ${E(x.t)}</span>`;sp?cell.insertBefore(b,sp):cell.appendChild(b)});
}
const dateOf=el=>{const m=/calGo\('dia','(\d{4}-\d\d-\d\d)'\)/.exec(el.getAttribute('onclick')||'');return m&&m[1]};
function decorate(){
  const cal=document.getElementById('cal');if(!cal)return;cal.querySelectorAll('[data-cx]').forEach(n=>n.remove());
  const cn=cal.querySelector('#calconnect .muted');if(cn&&!/otros eventos/.test(cn.innerHTML))cn.innerHTML=cn.innerHTML.replace('de tu calendario principal','de tu calendario principal (y tus otros eventos con hora, solo para mostrarlos)');
  const C=cache();if(C.v!==VER)return;
  cal.querySelectorAll('.cleg').forEach(l=>{const s=document.createElement('span');s.dataset.cx='1';s.innerHTML=`<i style="background:${COL}"></i>${T('Otros eventos')}`;l.appendChild(s)});
  const p=_v176.period(),per=extrasIn(p.a,p.b);if(!per.length)return;
  const dv=cal.querySelector('#calday .ctl');if(dv)dayBlocks(p.a,dv);
  cal.querySelectorAll('.cdc').forEach(c=>{const d=dateOf(c);if(d)cardRows(c,d)});
  cal.querySelectorAll('.cmd').forEach(c=>{const d=dateOf(c);if(d)monthBars(c,d)});
  const sum=cal.querySelector('#calsum');if(sum){const n=document.createElement('div');n.className='cnote';n.dataset.cx='1';
    n.textContent=`🗓️ ${per.length} ${per.length===1?T('otro evento'):T('otros eventos')}: ${T('solo se muestran. No cuentan para salario, sueño ni horas libres.')}`;sum.appendChild(n)}
}
const _r=render;render=function(){const out=_r.apply(this,arguments);try{if(tab==='cal'){decorate();ensure()}}catch(e){console.error(e)}return out};
// ---------- 5) PDF: el PDF de v176 queda igual; si hay extras se agrega al final «Otros eventos» ----------
function pdfExtras(d,L,p){
  const pt=x=>String(x??'').replace(/[–—]/g,'-').replace(/[^\x00-\xff]/g,'').trim(),X=48,R=564;
  d.addPage();let y=52;d.setFillColor(180,83,9);d.rect(0,0,612,40,'F');d.setTextColor(255);d.setFont('helvetica','bold');d.setFontSize(14);d.text(pt('Otros eventos · '+p.lbl),X,26);
  d.setTextColor(15,23,42);y=64;d.setFont('helvetica','italic');d.setFontSize(8.5);d.setTextColor(100,116,139);
  d.text(pt('Solo se muestran: no cuentan para salario, sueno ni horas libres.'),X,y);y+=18;d.setTextColor(15,23,42);
  L.forEach((x,i)=>{if(y>740){d.addPage();y=52}
    if(i%2){d.setFillColor(254,243,199);d.rect(X,y-11,R-X,16,'F')}d.setFont('helvetica','normal');d.setFontSize(9.5);
    d.text(pt(DOW[pd(x.day).getDay()]+' '+pd(x.day).getDate()+' '+MES[pd(x.day).getMonth()]),X+3,y);d.text(pt(hm(x.s)+'-'+hm(x.e)),X+80,y);
    d.text(d.splitTextToSize(pt(x.t+(x.loc?' · '+x.loc:'')),R-X-170)[0]||'',X+150,y);y+=16});
}
const _pdf=window.calPDF;
window.calPDF=async function(){
  const p0=_v176.period(),L=extrasIn(p0.a,p0.b);
  if(!L.length||typeof loadPDF!=='function')return _pdf.apply(this,arguments);
  await loadPDF();const O=window.jspdf&&jspdf.jsPDF,p=_v176.period();if(!O)return _pdf.apply(this,arguments);
  const W=function(){const d=new O(...arguments),g=d.getNumberOfPages;
    d.getNumberOfPages=function(){d.getNumberOfPages=g;try{pdfExtras(d,L,p)}catch(e){console.error('v193 pdf',e)}return g.apply(d,arguments)};return d};
  W.prototype=O.prototype;
  try{jspdf.jsPDF=W}catch(e){return _pdf.apply(this,arguments)}
  try{return await _pdf.apply(this,arguments)}finally{jspdf.jsPDF=O}
};
window._v193={normX,extras,extrasIn,decorate,xcov,VER,tap};
})();
