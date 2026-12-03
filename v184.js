// v184 (Joe): en la caja azul de Inicio, las notas de EarlyPay/OnePay (y cualquier
// total que se liste ahí) solo muestran lo cobrado en el mes calendario actual
// (America/New_York). Un EarlyPay de noviembre no debe aparecer en diciembre.
// Lo que se descuenta del próximo cheque («A cobrar») no cambia: si ya iba en un
// cheque depositado, sigue sin bajar el del 17/12.
(function(){
function epCalMonth(){
  try{return new Date().toLocaleDateString('en-CA',{timeZone:'America/New_York'}).slice(0,7)}
  catch(e){return (typeof today==='function'?today():new Date().toISOString().slice(0,10)).slice(0,7)}
}
function epInCurMonth(e){return !!(e&&(e.date||'').startsWith(epCalMonth()))}

function paintSettledMonth(root){
  const w=(root||document).querySelector&&(root||document).querySelector('#wmhero');
  if(!w)return;
  w.querySelectorAll('#epsettled').forEach(x=>x.remove());
  const all=typeof _v183==='object'&&typeof _v183.epSettledLast==='function'?_v183.epSettledLast():[];
  const L=all.filter(epInCurMonth);
  if(!L.length)return;
  const box=w.querySelector('#ephero')||w;
  const last=typeof epLastPaid==='function'?epLastPaid():'';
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
    try{paintSettledMonth(root||document)}catch(e){}
    return r;
  };
}
if(typeof render==='function'){
  const prev=render;
  render=function(){
    const r=prev.apply(this,arguments);
    try{if(typeof tab==='undefined'||tab==='ini')paintSettledMonth(document)}catch(e){}
    return r;
  };
}

window._v184={epCalMonth,epInCurMonth,paintSettledMonth};
})();
