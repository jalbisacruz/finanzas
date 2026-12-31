// v202 (Joe): el enlace compartido ofrece la lista de tiendas.
// Solo se comparten los nombres de Configuración › Tiendas: nunca tarjetas, montos ni conteos.
(function(){
if(typeof S==='undefined'||typeof snapFor0!=='function')return;
const clean=s=>String(s??'').trim().replace(/\s+/g,' ');
const norm=s=>clean(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
function visible(s){
  const I=(S.catalog&&S.catalog.items)||{};
  const it=Object.values(I).find(x=>x&&x.t==='store'&&x.key===s);
  if(it&&it.name!==undefined){
    const n=typeof v122Name==='function'?v122Name(it.name):it.name;
    if(clean(n))return clean(n);
  }
  return clean(s);
}
function resolve(name){
  const raw=String(name??''),n=norm(raw);
  if(!n)return raw;
  const stores=(Array.isArray(S.stores)?S.stores:[]).filter(s=>typeof s==='string'&&s);
  const exact=stores.find(s=>s===raw);if(exact!==undefined)return exact;
  const shown=stores.find(s=>norm(visible(s))===n);if(shown!==undefined)return shown;
  const same=stores.find(s=>norm(s)===n);
  return same!==undefined?same:raw;
}
function list(){
  const stores=(Array.isArray(S.stores)?S.stores:[]).filter(s=>typeof s==='string'&&clean(s));
  const counts=new Map();
  const byName=new Map();
  stores.forEach(s=>{
    if(!byName.has(norm(s)))byName.set(norm(s),s);
  });
  stores.forEach(s=>{const n=norm(visible(s));if(!byName.has(n))byName.set(n,s)});
  Object.values(S.months||{}).forEach(m=>{
    if(!m)return;
    [...(m.purchases||[]),...(m.personal||[])].forEach(p=>{
      if(!p||typeof p.store!=='string')return;
      const s=byName.get(norm(p.store));if(s===undefined)return;
      counts.set(s,(counts.get(s)||0)+1);
    });
  });
  const rows=[],seen=new Set();
  stores.forEach((s,i)=>{
    const name=visible(s);
    if(!name||name.length>60)return;
    if(typeof v115Junk==='function'&&(v115Junk(s)||v115Junk(name)))return;
    const k=norm(name);if(seen.has(k))return;seen.add(k);
    rows.push({name,count:counts.get(s)||0,i});
  });
  rows.sort((a,b)=>b.count-a.count||a.i-b.i);
  return rows.slice(0,60).map(r=>r.name);
}
const prev=snapFor0;
snapFor0=function(who){
  const d=prev.apply(this,arguments);
  d.stores=list();
  return d;
};

// Si los datos o los enlaces llegan de la nube después de abrir, o Joe inicia sesión más tarde,
// se actualizan los enlaces existentes. linksWrite solo escribe si algo cambió.
function refresh(){
  try{
    if(typeof window.fbUser==='function'&&window.fbUser()&&typeof window.fbShareSet==='function'&&typeof window.linksSync==='function')window.linksSync(false);
  }catch(e){console.warn('v202 links',e)}
}
window._v202={list,resolve,refresh};
})();
