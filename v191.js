// v191 (Joe): la tarjeta «💸 Envíos a familia» de Reportes sumaba todas las
// transferencias (también Donaciones, p. ej. a Tony o a un cliente), no solo
// los envíos. El filtro de Movimientos solo listaba las categorías que había
// este mes, así que Envíos a familia no salía si no había ninguna, y sí
// salían conceptos de ingreso (p. ej. un cheque «🏪 Walmart»). Ahora la
// tarjeta solo cuenta envíos, y el filtro siempre incluye las categorías de gasto.
(function(){
if(typeof xHist==='function'){
  const prev=xHist;
  xHist=function(k){
    const H=prev.apply(this,arguments)||[];
    try{
      return H.filter(h=>h&&(h.fromP||(typeof isRem==='function'&&isRem(h.cat))));
    }catch(e){return H}
  };
}

function movFiltCats(m){
  const seen=new Set(),out=[];
  const add=c=>{if(!c||seen.has(c))return;seen.add(c);out.push(c)};
  (S.cats||[]).forEach(add);
  try{
    (typeof moves==='function'&&m?moves(m):[]).forEach(x=>{
      if(!x||x.kind==='income'||x.kind==='check')return;
      add(x.cat);
    });
  }catch(e){}
  return out;
}
function fillMovFilt(root){
  const card=root.querySelector('#movcard');if(!card)return;
  const s=card.querySelector('select');if(!s)return;
  const cats=movFiltCats(typeof M==='function'?M():null);
  const cur=typeof filt==='string'?filt:'';
  s.innerHTML=`<option value="">${T('Todas las categorías')}</option>`+cats.map(c=>`<option value="${esc(c)}"${c===cur?' selected':''}>${esc(typeof DN==='function'?DN(c):c)}</option>`).join('');
}
if(typeof movList==='function'){
  const prev=movList;
  movList=function(){
    const h=prev.apply(this,arguments);
    try{
      const box=document.createElement('div');box.innerHTML=h;
      fillMovFilt(box);
      return box.innerHTML;
    }catch(e){return h}
  };
}

window._v191={movFiltCats,fillMovFilt};
})();
