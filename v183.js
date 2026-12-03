// v183 (Joe): la caja azul («Disponible ahora») solo mira el OnePay del PRÓXIMO cheque de Walmart.
// Un EarlyPay del mismo día que un cheque ya cobrado (p. ej. 3/12) pertenece a ESE cheque — ya está
// en Real cobrado y en Plan del mes — y no debe bajar el siguiente (17/12) ni «A cobrar».
// La caja decía «Cobrado con OnePay $0.00» y parecía que no lo tenía en cuenta. Ahora, si hay un
// EarlyPay ya usado en el último cheque cobrado, se explica en una línea, sin cambiar los montos.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "ya incluido en el cheque del {0}":"already included in the {0} check"
});

function epPaydayOf(d){
  if(typeof v138Payday==='function')return v138Payday(d);
  const p=typeof epWmPaydayOnOrBefore==='function'?epWmPaydayOnOrBefore(d):null;
  if(!p)return (S.wm&&S.wm.anchor)||(typeof WM_ANCHOR!=='undefined'?WM_ANCHOR:d);
  return p===d?p:addD(p,14);
}
function epSettledLast(){
  if(typeof epAll!=='function'||typeof epLastPaid!=='function')return [];
  const last=epLastPaid();if(!last)return [];
  const collected=typeof epCollectedPaydays==='function'?epCollectedPaydays():null;
  return epAll().filter(e=>{
    const d=e.date||'';if(!d)return false;
    const p=epPaydayOf(d);
    if(!p||p!==last)return false;
    if(collected&&typeof collected.has==='function'&&!collected.has(p))return false;
    return +e.amount>0;
  }).sort((a,b)=>(a.date||'').localeCompare(b.date||''));
}
function paintSettled(root){
  const w=(root||document).querySelector&&(root||document).querySelector('#wmhero');
  if(!w)return;
  w.querySelectorAll('#epsettled').forEach(x=>x.remove());
  const L=epSettledLast();if(!L.length)return;
  const box=w.querySelector('#ephero')||w;
  const last=epLastPaid();
  const chk=typeof wd==='function'?wd(last):last;
  const lines=L.map(e=>{
    const when=typeof wd==='function'?wd(e.date):e.date;
    const amt=typeof f==='function'?f(+e.amount):e.amount;
    return `⚡ ${T('EarlyPay')} ${when}: ${amt} <span style="color:#94a3b8">(${T('ya incluido en el cheque del {0}',chk)})</span>`;
  });
  const div=document.createElement('div');
  div.id='epsettled';
  div.style.cssText='font-size:12px;color:#fbbf24;margin-top:6px;line-height:1.4';
  div.innerHTML=lines.join('<br>');
  box.appendChild(div);
}

if(typeof paintWm==='function'){
  const prev=paintWm;
  paintWm=function(root){
    const r=prev.apply(this,arguments);
    try{paintSettled(root||document)}catch(e){}
    return r;
  };
}else if(typeof chkBox==='function'){
  const prev=chkBox;
  chkBox=function(){
    const h=prev.apply(this,arguments);
    const t=document.createElement('template');t.innerHTML=h;
    try{paintSettled(t.content)}catch(e){}
    return t.innerHTML;
  };
}

if(typeof render==='function'){
  const prev=render;
  render=function(){
    const r=prev.apply(this,arguments);
    try{if(typeof tab==='undefined'||tab==='ini')paintSettled(document)}catch(e){}
    return r;
  };
}

window._v183={epPaydayOf,epSettledLast,paintSettled};
})();
