// v201 (Joe): el beneficiario de cada ítem de «💸 Envíos a familia» se perdía al guardar
// una compra con descuentos (v160 ahora lo conserva). Aquí se copia también al formato
// antiguo de ítems y se avisa siempre que una compra no se pudo guardar.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
 "No se guardó la compra. Elige un beneficiario para: {0}":"The purchase was not saved. Choose a beneficiary for: {0}",
 "No se guardó la compra. Revisa los datos e inténtalo de nuevo.":"The purchase was not saved. Check the details and try again.",
 "Ocurrió un error al guardar la compra. Revisa los datos antes de intentarlo de nuevo.":"An error occurred while saving the purchase. Check the details before trying again."
});
function findP(id,state){
 let found=null;
 Object.values((state||S).months||{}).forEach(m=>(m.purchases||[]).forEach(p=>{if(p&&p.id===id)found=p}));
 return found;
}
// El formato antiguo p.items guarda los importes con el descuento aplicado; el orden es el mismo.
function syncLegacy(p){
 if(!p||!Array.isArray(p.list)||!p.items)return false;
 let ch=false;
 Object.keys(p.items).forEach(w=>{
  const legacy=p.items[w]||[];
  const src=p.list.filter(x=>+x.a>0&&ownOf(x).length===1&&ownOf(x)[0]===w);
  if(legacy.length!==src.length)return;
  legacy.forEach((it,i)=>{
   const x=src[i];
   if(String(it.n||'')!==String(x.n||''))return;
   const para=x.para&&isRem(itCat(x,p))?x.para:'';
   if(para&&it.para!==para){it.para=para;ch=true}
   else if(!para&&it.para){delete it.para;ch=true}
  });
 });
 return ch;
}
function install(){
 if(window._v160&&typeof window._v160.install==='function')window._v160.install();
 if(typeof saveP!=='function')return;
 const prev=saveP;
 saveP=function(){
  if(typeof D==='undefined'||!D||!dlg()||!dlg().open)return prev.apply(this,arguments);
  const draft=D,id=D.id;
  let notified=false;
  const origAlert=window.alert;
  window.alert=function(){notified=true;return origAlert.apply(window,arguments)};
  try{
   if(D.mode!=='manual'){
    if(typeof liveItems==='function')liveItems();
    document.querySelectorAll('#dlg select[data-para]').forEach(s=>{
     const x=(D.list||[])[+s.dataset.para];
     if(x){if(s.value)x.para=s.value;else delete x.para}
    });
    const missing=(D.list||[]).map((x,i)=>({x,i})).filter(({x})=>Math.abs(+x.a||0)>0.004&&isRem(itCat(x,D))&&!String(x.para||'').trim());
    if(missing.length){
     const names=missing.map(({x})=>'«'+(x.n||DN(itCat(x,D)))+'»').join(', ');
     alert(T('No se guardó la compra. Elige un beneficiario para: {0}',names));
     const sel=document.querySelector('#dlg select[data-para="'+missing[0].i+'"]');
     if(sel)sel.scrollIntoView({block:'center'});
     return;
    }
   }
   const before=findP(id);
   const r=prev.apply(this,arguments);
   if(dlg().open){
    if(!notified)alert(T('No se guardó la compra. Revisa los datos e inténtalo de nuevo.'));
    return r;
   }
   const p=findP(id);
   if(draft.mode!=='manual'&&p&&p!==before){
    if(syncLegacy(p))save();
    const stored=findP(id,JSON.parse(localStorage.getItem(K)||'{}'));
    if(!stored||JSON.stringify(stored.list||[])!==JSON.stringify(p.list||[]))
     alert(T('Ocurrió un error al guardar la compra. Revisa los datos antes de intentarlo de nuevo.'));
   }else if(!p){
    alert(T('No se guardó la compra. Revisa los datos e inténtalo de nuevo.'));
   }
   return r;
  }catch(e){
   console.error('v201 saveP',e);
   alert(T('Ocurrió un error al guardar la compra. Revisa los datos antes de intentarlo de nuevo.'));
  }finally{
   window.alert=origAlert;
  }
 };
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install);
else install();
})();
