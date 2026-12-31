// v203 (Joe): la compra de Amazon del 18 dic con «Promoción aplicada» −$3.40 (solo de Joe)
// guardaba bien el reparto al pulsar Guardar, pero al volver a abrir la app la reparación
// automática de v92 recalculaba las partes sin las líneas negativas: el descuento de Joe
// pasaba al «resto» y se repartía 50/25/25 (Tony −1.82, Carlos −0.91, Joe 98.15), mientras
// la ventana de edición seguía mostrando lo correcto (Joe 95.42). Aquí la revisión de partes
// usa la misma lista que la ventana (incluye los descuentos negativos con su dueño) y una
// reparación única corrige las compras ya guardadas con ese fallo.
(function(){
const TOL=0.004;
const rr=n=>typeof r2==='function'?r2(n):Math.round((+n)*100)/100;
const lines=p=>(typeof pList==='function'?pList(p):(Array.isArray(p&&p.list)?p.list:[])).filter(x=>Math.abs(+x.a||0)>TOL);
const hasNeg=p=>Array.isArray(p&&p.list)&&p.list.some(x=>+x.a<-TOL);

// Misma regla que v92, pero con las líneas negativas (descuentos) incluidas, como hace el diálogo.
function shareFix203(p){
 if(!p||p.mode==='manual'||!(+p.total>0)||typeof computeShares!=='function')return null;
 const L2=lines(p),c=computeShares(p,L2),s=p.shares||{};
 const ws=[...new Set([...Object.keys(s),...Object.keys(c)])],sum=rr(Object.values(s).reduce((a,v)=>a+(+v||0),0)),off=Math.abs(sum-rr(+p.total))>0.011,diff=ws.some(w=>Math.abs((+s[w]||0)-(+c[w]||0))>0.011);
 return (off||(L2.length&&diff))?c:null;
}

// ¿El recálculo es claro? Hay ítems, cada línea tiene dueño, y los ítems + impuesto cuadran con el total.
function clearCut(p){
 if(!p||p.mode==='manual'||!(+p.total>0)||!hasNeg(p))return false;
 const L=p.list.filter(x=>Math.abs(+x.a||0)>TOL);
 if(!L.length)return false;
 if(!L.every(x=>Array.isArray(x.own)&&x.own.filter(Boolean).length))return false;
 const tax=typeof ptax==='function'?ptax(p):(+p.tax||0);
 const sum=rr(L.reduce((a,x)=>a+(+x.a||0),0)+tax);
 return Math.abs(sum-rr(+p.total))<=0.011;
}
function same(a,b){const ws=[...new Set([...Object.keys(a||{}),...Object.keys(b||{})])];return ws.every(w=>Math.abs((+(a||{})[w]||0)-(+(b||{})[w]||0))<=0.011)}

// Reparación única: solo compras con descuentos negativos cuyo reparto guardado no coincide con el del diálogo.
function repair203(st,dry){
 const out=[];
 Object.entries((st&&st.months)||{}).forEach(([k,m])=>(m.purchases||[]).forEach(p=>{
  if(!clearCut(p))return;
  const c=computeShares(p,lines(p));
  if(Math.abs(rr(Object.values(c).reduce((a,v)=>a+(+v||0),0))-rr(+p.total))>0.011)return;
  if(same(p.shares,c))return;
  out.push({k,id:p.id,store:p.store,date:p.date,total:p.total,before:{...(p.shares||{})},after:{...c}});
  if(!dry){p.shares={...c};p._v203fix=true}
 }));
 return out;
}

function install(){
 if(window._v203||typeof shareFix!=='function'||typeof healShares!=='function')return;
 window._v203={shareFix203,repair203,clearCut,lines};
 shareFix=shareFix203;
 const out=repair203(S);
 if(out.length){
  try{const old=JSON.parse(localStorage.getItem('finanzas-v203-fixed')||'[]');localStorage.setItem('finanzas-v203-fixed',JSON.stringify(old.concat(out.map(o=>({...o,at:Date.now()}))).slice(-100)))}catch(e){}
  console.info('v203: repartos con descuento corregidos',out);
  if(typeof save==='function')save();
  setTimeout(()=>{try{render()}catch(e){}},0);
 }
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install);
else install();
})();
