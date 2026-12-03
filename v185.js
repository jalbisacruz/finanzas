// v185 (Joe): «No aparecen los 87 en la caja azul». Un EarlyPay/OnePay del 1/12 con el cheque del 3/12
// ya cobrado debe bajar el PRÓXIMO cheque (17/12) de forma automática.
// Causa: la regla por fecha manda el 1/12 al jueves 3/12, que ya está cobrado y por eso no baja nada;
// «Al cheque de esta fecha» lo mandaba al 19/11 y «Al próximo cheque» (v183) lo dejaba también en el 3/12
// (el «próximo» se contaba desde el jueves ANTERIOR a la fecha, no desde el que le toca).
// Ahora, sin elegir nada: si el adelanto se sacó después del cierre del período de ese cheque (viernes
// anterior al jueves) y ese cheque ya está cobrado, va al cheque siguiente. Los sacados antes del cierre
// (EarlyPay del 21 y 23/11, dentro del cheque del 3/12) no cambian. Lo que elija Joe a mano («Al cheque de esta fecha» /
// «Al próximo cheque») manda siempre. Mismo cálculo en caja azul, Plan del mes, Calendario y Disponible
// proyectado: nada se toca en los datos guardados; solo cambia la lógica.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "El cheque del {0} ya está cobrado y este adelanto es posterior a su cierre ({2}): baja el próximo cheque ({1}).":"The {0} check is already collected and this advance is after its cutoff ({2}): it lowers the next check ({1}).",
  "Cheque de esta fecha: {0}":"Check for this date: {0}",
  "Próximo cheque: {0}":"Next check: {0}",
  "ya cobrado":"already collected",
  "baja el cheque del {0}":"lowers the {0} check",
  "de meses anteriores":"from earlier months"
});
const t=(k,...a)=>{let s=typeof T==='function'?T(k,...a):k;if(typeof T!=='function')a.forEach((v,i)=>s=s.replace('{'+i+'}',v));return s};

function rawPayday(d){
  if(!d)return null;
  const p=typeof epWmPaydayOnOrBefore==='function'?epWmPaydayOnOrBefore(d):null;
  if(!p)return (S.wm&&S.wm.anchor)||(typeof WM_ANCHOR!=='undefined'?WM_ANCHOR:d);
  return p===d?p:addD(p,14);
}
function collected(){return typeof epCollectedPaydays==='function'?epCollectedPaydays():new Set()}
// ¿este adelanto, sin elección manual, se pasa al cheque siguiente?
// El cheque de un jueves paga las horas hasta el viernes anterior (6 días antes: así lo calcula el Calendario).
// Un adelanto sacado DESPUÉS de ese cierre ya es del período siguiente; si el cheque de ese jueves ya está
// cobrado, baja el próximo. Los sacados antes del cierre (EarlyPay del 21 y 23/11, cheque del 3/12) ya iban
// dentro de ese cheque y no cambian.
function periodEnd(raw){return addD(raw,-6)}
function flips(date){
  if(!date)return false;
  const raw=rawPayday(date);if(!raw)return false;
  if(!(date>periodEnd(raw)))return false;                    // dentro del período del cheque: se queda
  if(!collected().has(raw))return false;                     // ese cheque aún no se cobra: regla de siempre
  const tgt=addD(raw,14),last=typeof epLastPaid==='function'?epLastPaid():null;
  return !last||tgt>=last;                                   // solo el cheque actual o los que faltan (no reescribe el pasado)
}
function assign(e){
  const d=e&&e.date||'';if(!d)return null;
  const raw=rawPayday(d);
  if(e.applyTo==='next')return addD(raw,14);
  if(e.applyTo==='same'&&e.applyPick)return raw;
  return flips(d)?addD(raw,14):raw;
}
window.v185Assign=assign;
window.v185Flips=flips;
window.v185Suggest=flips;
window.v185Hint=function(date){
  if(!date)return '';
  const raw=rawPayday(date);if(!raw)return '';
  const tgt=addD(raw,14),C=collected(),w=typeof wd==='function'?wd:x=>x;
  const first=t('Cheque de esta fecha: {0}',w(raw)+(C.has(raw)?' · '+t('ya cobrado'):''));
  const second=t('Próximo cheque: {0}',w(tgt));
  const why=flips(date)?`<div style="margin-top:4px">${esc(t('El cheque del {0} ya está cobrado y este adelanto es posterior a su cierre ({2}): baja el próximo cheque ({1}).',w(raw),w(tgt),w(periodEnd(raw))))}</div>`:'';
  return `<div id="eptargets" class="muted" style="margin-top:6px;line-height:1.35">${esc(first)}<br>${esc(second)}${why}</div>`;
};

// ---------- caja azul: lista de EarlyPay/OnePay del mes que bajan el próximo cheque ----------
function calMonth(){return typeof _v184==='object'&&_v184.epCalMonth?_v184.epCalMonth():(typeof today==='function'?today():new Date().toISOString().slice(0,10)).slice(0,7)}
function nextList(){
  const nx=typeof wmNext==='function'?wmNext():null;if(!nx||typeof epAll!=='function')return {nx:null,list:[],other:0};
  const all=epAll().filter(e=>assign(e)===nx&&+e.amount>0);
  const m=calMonth(),list=all.filter(e=>(e.date||'').startsWith(m)).sort((a,b)=>(a.date||'').localeCompare(b.date||''));
  const other=r2(sum(all.filter(e=>!(e.date||'').startsWith(m)),e=>+e.amount));
  return {nx,list,other};
}
function paintNext(root){
  const w=(root||document).querySelector&&(root||document).querySelector('#wmhero');
  if(!w)return;
  w.querySelectorAll('#epnext').forEach(x=>x.remove());
  const {nx,list,other}=nextList();
  if(!nx||(!list.length&&!(other>0.004)))return;
  const box=w.querySelector('#ephero');if(!box)return;
  const rows=box.children,first=rows[0];if(!first)return;
  const wdf=typeof wd==='function'?wd:x=>x,ff=typeof f==='function'?f:x=>x;
  const lines=list.map(e=>`⚡ ${esc(t('EarlyPay'))} ${esc(wdf(e.date))}: ${esc(ff(+e.amount))} <span style="color:#94a3b8">(${esc(t('baja el cheque del {0}',wdf(nx)))})</span>`);
  if(other>0.004)lines.push(`⚡ ${esc(ff(other))} <span style="color:#94a3b8">(${esc(t('de meses anteriores'))})</span>`);
  const div=document.createElement('div');
  div.id='epnext';
  div.style.cssText='font-size:12px;color:#fbbf24;margin:2px 0 2px 10px;line-height:1.4';
  div.innerHTML=lines.join('<br>');
  first.insertAdjacentElement('afterend',div);
}
if(typeof paintWm==='function'){
  const prev=paintWm;
  paintWm=function(root){
    const r=prev.apply(this,arguments);
    try{paintNext(root||document)}catch(e){}
    return r;
  };
}
if(typeof render==='function'){
  const prev=render;
  render=function(){
    const r=prev.apply(this,arguments);
    try{if(typeof tab==='undefined'||tab==='ini')paintNext(document)}catch(e){}
    return r;
  };
}
window._v185={rawPayday,flips,assign,nextList,paintNext};
})();
