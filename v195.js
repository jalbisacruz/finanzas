// v195 (Joe): tarjeta predeterminada y tarjeta habitual por tienda (opcional).
// · Configuración › Ajustes › «💳 Tarjeta predeterminada»: una de tus tarjetas, o «Ninguna» (= como antes).
// · Configuración › Listas › Tiendas › ✏️ › (tienda): «Tarjeta habitual (opcional)».
// · Compra NUEVA (compartida, recibo escaneado) y gasto NUEVO (Compra manual › Solo mía): al abrir se pone la
//   predeterminada; al elegir tienda, la tarjeta de esa tienda si tiene, si no la predeterminada.
//   Prioridad: tarjeta de la tienda › predeterminada › comportamiento de antes (memoria de la tienda / débito).
//   Si cambias la forma de pago a mano en ese formulario, ya no se toca. Editar un registro no cambia su forma de pago.
// · Se guarda por id estable de la tarjeta (cid); si la tarjeta ya no existe en el mes, se ignora.
// · Los ajustes van en S.payPref (se guarda y sincroniza con el resto de tus datos). No se modifica nada ya registrado.
(function(){
if(typeof S==='undefined'||typeof EN!=='object'||!EN)return;
Object.assign(EN,{
 "Tarjeta predeterminada":"Default card",
 "Ninguna":"None",
 "Se pone sola al anotar una compra o un gasto nuevo. Puedes cambiarla antes de guardar.":"It is filled in when you add a new purchase or expense. You can change it before saving.",
 "Tarjeta habitual (opcional)":"Usual card (optional)",
 "💳 Tarjeta habitual: {0}":"💳 Usual card: {0}",
 "Si la tienda tiene tarjeta habitual, esa manda sobre la predeterminada.":"If a store has a usual card, it overrides the default."
});
const P=()=>{if(!S.payPref||typeof S.payPref!=='object')S.payPref={};if(!S.payPref.stores||typeof S.payPref.stores!=='object')S.payPref.stores={};return S.payPref};
const cardsNow=()=>{try{return ((typeof L==='function'?L():M()).cards||[]).filter(c=>c&&c.name)}catch(e){return []}};
const keyOf=c=>c.cid?('cid:'+c.cid):('name:'+c.name);
const refOf=c=>({cid:c.cid||null,name:c.name});
function findCard(ref){
  if(!ref||typeof ref!=='object')return null;
  const C=cardsNow();
  let c=ref.cid?C.find(x=>x.cid===ref.cid):null;
  if(!c&&ref.name)c=C.find(x=>x.name===ref.name);
  return c||null;
}
const methOf=c=>'card:'+c.name;
function storeIdOf(name){
  if(!name)return null;
  const I=(S.catalog&&S.catalog.items)||{};
  const hit=Object.keys(I).find(id=>I[id]&&I[id].t==='store'&&I[id].key===name);
  if(hit)return hit;
  return typeof idFor==='function'?idFor('store',name):('n:'+String(name).trim().toLowerCase());
}
function storeRef(name){const id=storeIdOf(name);return id?(P().stores[id]||null):null}
function want(store){
  const sc=findCard(storeRef(store));if(sc)return methOf(sc);
  const dc=findCard(P().def);if(dc)return methOf(dc);
  return null;
}
const hasOpt=(sel,v)=>sel&&[...sel.options].some(o=>o.value===v);
const cardOpts=sel=>`<option value="">${T('Ninguna')}</option>`+cardsNow().map(c=>`<option value="${esc(keyOf(c))}"${sel&&keyOf(sel)===keyOf(c)?' selected':''}>${esc('💳 '+DN(c.name))}</option>`).join('');
const refByKey=k=>cardsNow().find(c=>keyOf(c)===k)||null;

// ---------- Ajustes: tarjeta predeterminada ----------
window._v195setDef=function(k){const c=refByKey(k);if(c)P().def=refOf(c);else delete P().def;save();render()};
function defCardHtml(){
  const d=findCard(P().def);
  return `<div class="card" id="v195def"><h2>💳 ${T('Tarjeta predeterminada')}</h2>
  <div class="muted">${T('Se pone sola al anotar una compra o un gasto nuevo. Puedes cambiarla antes de guardar.')}</div>
  <select id="v195defsel" style="margin-top:8px" onchange="_v195setDef(this.value)">${cardOpts(d)}</select>
  <div class="muted" style="margin-top:6px">${T('Si la tienda tiene tarjeta habitual, esa manda sobre la predeterminada.')}</div></div>`;
}
if(typeof cfg==='function'){const _c=cfg;cfg=function(){const h=_c.apply(this,arguments);try{
  const w=document.createElement('div');w.innerHTML=h;
  const card=defCardHtml();
  const sec=w.querySelector('#cfgajustes');
  if(sec){
    const listas=w.querySelector('#cfglistas');
    if(listas){listas.insertAdjacentHTML('beforebegin',card);return w.innerHTML}
    let last=sec;while(last.nextElementSibling&&!last.nextElementSibling.classList.contains('v169sec'))last=last.nextElementSibling;
    last.insertAdjacentHTML('afterend',card);return w.innerHTML;
  }
  const lang=w.querySelector('#s-cfg-idioma');
  if(lang){lang.insertAdjacentHTML('afterend',card);return w.innerHTML}
  return h+card;
}catch(e){console.warn('v195 cfg',e);return h}}}

// ---------- Tiendas: tarjeta habitual ----------
if(typeof CTL==='object'&&CTL&&CTL.stores&&typeof CTL.stores.edit==='function'){
  const _e=CTL.stores.edit;
  CTL.stores.edit=function(i){
    const r=_e.apply(this,arguments);
    try{
      const s=(S.stores||[])[i];if(s===undefined)return r;
      const ok=document.getElementById('ndok');if(!ok||document.getElementById('v195st'))return r;
      const cur=findCard(storeRef(s));
      ok.parentElement.insertAdjacentHTML('beforebegin',`<div class="lbl" style="margin-top:8px">${T('Tarjeta habitual (opcional)')}</div><select id="v195st" data-store="${esc(s)}">${cardOpts(cur)}</select>`);
    }catch(e){console.warn('v195 store',e)}
    return r;
  };
  if(typeof ctlCard==='function'){const _cc=ctlCard;ctlCard=function(id){const h=_cc.apply(this,arguments);if(id!=='stores')return h;try{
    const w=document.createElement('div');w.innerHTML=h;
    const rows=[...w.querySelectorAll('.row')];(S.stores||[]).forEach((s,i)=>{const c=findCard(storeRef(s)),n=rows[i]&&rows[i].querySelector('.n');
      if(c&&n)n.insertAdjacentHTML('beforeend',`<div class="muted">${T('💳 Tarjeta habitual: {0}',esc(DN(c.name)))}</div>`)});
    return w.innerHTML}catch(e){return h}}}
}
if(typeof _ndGo==='function'){const _g=_ndGo;_ndGo=function(){
  let pend=null;try{const sel=document.getElementById('v195st');if(sel)pend={store:sel.dataset.store,key:sel.value,name:document.getElementById('ndn')?document.getElementById('ndn').value.trim().replace(/\s+/g,' '):''}}catch(e){}
  const r=_g.apply(this,arguments);
  try{if(pend){
    let st=pend.store;
    if(pend.name&&!(S.stores||[]).includes(st)){const hit=(S.stores||[]).find(x=>typeof DN==='function'&&DN(x)===pend.name)||(S.stores||[]).find(x=>x===pend.name);if(hit)st=hit}
    const id=storeIdOf(st);if(!id)return r;
    const c=refByKey(pend.key);if(c)P().stores[id]=refOf(c);else delete P().stores[id];
    save();render();
  }}catch(e){console.warn('v195 save store',e)}
  return r;
}}

// ---------- compra compartida / recibo (D) ----------
const isNewP=()=>typeof D!=='undefined'&&D&&D.isNew&&!D.paidBy&&!D._inbox;
function applyP(){
  if(!isNewP()||D._v195m)return;
  const w=want(D.store);if(!w)return;
  const sel=[...dlg().querySelectorAll('select')].find(x=>(x.getAttribute('onchange')||'').includes('D.method'));
  if(sel&&!hasOpt(sel,w))return;
  if(D.method!==w){D.method=w;drawP()}
}
// si el usuario ya eligió la forma de pago a mano, la memoria de la tienda tampoco la cambia
function keepP(){if(!isNewP()||!D._v195m||D._v195v===undefined)return;if(D.method!==D._v195v){D.method=D._v195v;drawP()}}
// listener delegado en fase de captura (el change sintético no siempre burbujea, y los <select> se recrean en cada dibujo)
if(!window._v195deleg){window._v195deleg=true;
  document.addEventListener('change',e=>{const t=e.target;if(!t||t.tagName!=='SELECT')return;try{
    const oc=t.getAttribute('onchange')||'';
    if(oc.startsWith('D.store')){setTimeout(()=>{if(typeof D==='undefined'||!D)return;if(D._v195m){keepP();return}applyP()},0)}
    else if(oc.includes('D.method')&&isNewP()){D._v195m=true;D._v195v=t.value}
  }catch(z){console.warn('v195 change',z)}},true);
}
if(typeof editP==='function'){const _p=editP;editP=function(id){const r=_p.apply(this,arguments);try{if(isNewP()){delete D._v195m;applyP()}}catch(e){console.warn('v195 editP',e)}return r}}
if(typeof drawP==='function'){const _d=drawP;drawP=function(){const r=_d.apply(this,arguments);try{
  if(typeof D==='undefined'||!D||!isNewP())return r;
  // recibo escaneado: la tienda se pone después de abrir → se revisa en cada dibujo
  if(D._scan)applyP();
}catch(e){console.warn('v195 drawP',e)}return r}}

// ---------- gasto / Compra manual › Solo mía ----------
let QM=false,QV=null;
function qStore(){try{const s=document.getElementById('qst');if(s){if(s.value==='__new')return (document.getElementById('qstn')||{}).value||'';return s.value||''}}catch(e){}return ''}
function applyQ(){
  if(QM)return;
  const q=document.getElementById('qm');if(!q||!document.getElementById('qa'))return;
  const w=want(qStore());if(!w||!hasOpt(q,w))return;
  q.value=w;
}
function hookQ(){
  const q=document.getElementById('qm');if(!q||!document.getElementById('qa'))return;
  if(!q.dataset.v195){q.dataset.v195='1';q.addEventListener('change',()=>{QM=true;QV=q.value})}
  ['qst','qstn'].forEach(id=>{const el=document.getElementById(id);if(el&&!el.dataset.v195){el.dataset.v195='1';
    el.addEventListener(id==='qst'?'change':'input',()=>setTimeout(()=>{if(QM){const q=document.getElementById('qm');if(q&&QV!==null&&q.value!==QV&&hasOpt(q,QV))q.value=QV;return}applyQ()},0))}});
  applyQ();
}
if(typeof quick==='function'){const _q=quick;quick=function(){const r=_q.apply(this,arguments);try{QM=false;hookQ()}catch(e){console.warn('v195 quick',e)}return r}}

window._v195={want,findCard,storeIdOf,P};
})();
