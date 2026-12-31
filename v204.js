// v204 (Joe): más contraste, un solo beneficiario siempre igual al monto del movimiento
// y todas las secciones plegables cerradas cada vez que se abre la app.
(function(){
if(!document.getElementById('v'))return;

// ---------- contraste: la hoja queda al final ----------
function lastStyle(){
 const l=document.getElementById('v204css');
 const n=document.getElementById('v205css');
 if(!n){if(l&&document.head.lastElementChild!==l)document.head.appendChild(l);return;}
 const last=document.head.lastElementChild;
 if(l&&last===n&&n.previousElementSibling===l)return;
 if(l)document.head.appendChild(l);
 document.head.appendChild(n);
}
lastStyle();

// ---------- beneficiario único ----------
const hasRate=p=>p.rate!=null&&p.rate!==''&&!(Number(p.rate)===0);
function eligible(p){
 if(!p||!Array.isArray(p.benef)||p.benef.length!==1||hasRate(p))return false;
 const b=p.benef[0];
 return !!b&&typeof b==='object'&&p.amount!=null&&p.amount!==''&&Number.isFinite(Number(p.amount));
}
function syncOne(st,mode){
 // mode: 'repair' (al abrir), 'save' (al guardar), 'dry' (solo informa)
 const out=[];
 Object.entries((st&&st.months)||{}).forEach(([k,m])=>{
  if(!m||!Array.isArray(m.personal))return;
  m.personal.forEach(p=>{
   if(!eligible(p))return;
   const b=p.benef[0],a=Number(p.amount);
   if(b.a!=null&&b.a!==''&&Number(b.a)===a)return;
   if(mode==='repair'&&p._v204fix)return;
   out.push({k,id:p.id,amount:a,before:b.a,after:a});
   if(mode!=='dry'){b.a=a;if(mode==='repair')p._v204fix=true}
  });
 });
 return out;
}

// ---------- secciones plegadas al abrir ----------
const legacy=()=>!!window.V114_LEGACY_OPEN;
const details=new Map(),seen=new WeakSet();
function excluded(e){return !e||!!e.closest('dialog,.hero,#herocard')}
function detailKey(d){
 const path=[];let e=d;
 while(e&&e.id!=='v'){
  if(e.tagName==='DETAILS'){
   const s=e.querySelector(':scope>summary');
   const label=e.id||(s?[...s.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').replace(/\s+/g,' ').trim()||s.textContent.trim():'');
   path.unshift(label);
  }
  e=e.parentElement;
 }
 const c=d.closest('.card[id]');
 return (typeof tab!=='undefined'?tab:'')+'|'+(c?c.id:'')+'|'+path.join('/');
}
function applyDetails(){
 if(legacy())return;
 const v=document.getElementById('v');if(!v)return;
 v.querySelectorAll('details').forEach(d=>{
  if(excluded(d)||seen.has(d))return;
  seen.add(d);
  const open=details.get(detailKey(d))===true;
  if(d.open!==open)d.open=open;
 });
}
function applyCards(){
 if(legacy()||typeof navCol!=='object'||!navCol)return;
 const v=document.getElementById('v');if(!v)return;
 v.querySelectorAll('.card.colb').forEach(c=>{
  if(excluded(c)||!c.dataset.ck)return;
  const closed=c.dataset.ck in navCol?!!navCol[c.dataset.ck]:true;
  c.classList.toggle('col',closed);
 });
 v.querySelectorAll('.v168cf').forEach(list=>{
  if(excluded(list))return;
  const row=list.previousElementSibling;
  if(!row||!row.classList.contains('v170ch'))return;
  const k='mov:'+(list.id||'cf');
  const closed=k in navCol?!!navCol[k]:true;
  list.classList.toggle('v170col',closed);
  row.classList.toggle('v170shut',closed);
 });
 applyDetails();
}
function reset(){
 if(legacy())return;
 for(const k of Object.keys(navCol))delete navCol[k];
 navCol['ini:fccard']=1;navCol['rep:v199bal']=1;
 try{localStorage.setItem(NAV_COL,JSON.stringify(navCol))}catch(e){}
 details.clear();
 if(typeof BAL_OPEN!=='undefined')BAL_OPEN=false;
 const v=document.getElementById('v');
 if(v)v.querySelectorAll('details').forEach(d=>{if(!excluded(d)){seen.delete(d)}});
}
document.addEventListener('toggle',e=>{
 const d=e.target;
 if(!d||d.tagName!=='DETAILS'||legacy()||!d.isConnected||!d.closest('#v')||excluded(d)||!seen.has(d))return;
 details.set(detailKey(d),!!d.open);
},true);

window._v204={syncOne,eligible,applyCards,reset};

function install(){
 lastStyle();
 window.v204Normalize=st=>syncOne(st,'save');
 const out=syncOne(S,'repair');
 if(out.length&&typeof save==='function')save();

 if(typeof window.setState==='function'){
  const prev=window.setState;
  window.setState=function(o){
   // Corrige antes de aplicar: así el estado guardado y el que se muestra son iguales.
   let repaired=[];
   try{repaired=syncOne(o,'repair')}catch(e){console.warn('v204',e)}
   const r=prev.apply(this,arguments);
   try{
    const more=syncOne(S,'repair');
    if(repaired.length||more.length){
     if(window.__syncApplying){
       localStorage.setItem(K,JSON.stringify(S));
     }else if(typeof save==='function')save();
    }
    applyCards();
   }catch(e){console.warn('v204',e)}
   return r;
  };
 }
 if(typeof mvSave==='function'){
  const prev=mvSave;
  mvSave=function(){
   const r=prev.apply(this,arguments);
   // Otros editores cambian el monto después del guardado inicial.
   if(syncOne(S,'save').length){save();if(typeof render==='function')render()}
   return r;
  };
 }
 if(typeof render==='function'){
  const prev=render;
  render=function(){
   const r=prev.apply(this,arguments);
   try{applyCards()}catch(e){console.error(e)}
   return r;
  };
 }
 applyCards();
 if(out.length)setTimeout(()=>{try{render()}catch(e){}},0);
 const v=document.getElementById('v');
 if(v&&window.MutationObserver&&!legacy()){
  new MutationObserver(ms=>{
   if(ms.some(m=>[...m.addedNodes].some(n=>n.nodeType===1&&(n.tagName==='DETAILS'||(n.querySelector&&n.querySelector('details'))))))applyDetails();
  }).observe(v,{childList:true,subtree:true});
 }
}
window.addEventListener('pageshow',e=>{
 if(e.persisted&&!legacy()){reset();applyCards();if(typeof render==='function')render()}
});
window.addEventListener('load',lastStyle);
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install);
else install();
})();
