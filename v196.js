// v196 (Joe): filtro por quién compró en Operaciones › Compras.
// · Fila de botones con Todos · Yo · Tony / Arianna · Carlos, justo debajo de «+ Nueva compra».
//   Se ve siempre, también en la vista corta (las 3 últimas), sin tener que tocar «Ver todas las compras».
// · Al elegir un comprador, la lista muestra todas las compras de ese comprador (del rango de fechas elegido:
//   «Este mes», «Meses anteriores» o «Todos», como siempre). La línea «N compras · $X» cuenta solo esas compras.
// · «Yo» = compras que pagaste tú (sin paidBy). «Tony / Arianna» = paidBy Tony o Arianna (TFAM). «Carlos» = paidBy Carlos.
// · «‹ Ver menos» vuelve a la vista corta y a «Todos». Solo interfaz: no cambia datos ni cálculos.
(function(){
if(typeof com!=='function'||typeof opsCompras!=='function'||typeof hList!=='function')return;
if(typeof EN==='object'&&EN){if(!EN['Yo'])EN['Yo']='Me';if(!EN['Todos'])EN['Todos']='All';if(!EN['Compró:'])EN['Compró:']='Bought by:'}
const FAM=()=>typeof TFAM!=='undefined'&&Array.isArray(TFAM)?TFAM:['Tony','Arianna'];
const OPTS=[['all','Todos'],['yo','Yo'],['tony','Tony / Arianna'],['carlos','Carlos']];
window.hBuyer='all';
function match(p){const b=window.hBuyer;if(!b||b==='all')return true;const by=p&&p.paidBy;
  if(b==='yo')return !by;if(b==='tony')return FAM().includes(by);if(b==='carlos')return by==='Carlos';return true}
const on=()=>window.hBuyer&&window.hBuyer!=='all';
{const prev=hList;hList=function(){const L=prev.apply(this,arguments);try{return on()?L.filter(o=>match(o.p)):L}catch(e){console.warn('v196 hList',e);return L}}}
function chips(){return '<div class="chips" id="hbuyer" role="group" aria-label="'+T('Compró:')+'" style="gap:5px">'+
  OPTS.map(([v,l])=>'<button type="button" class="chip '+(window.hBuyer===v?'on':'')+'" style="padding:6px 10px" data-hb="'+v+'" onclick="hBuyer=\''+v+'\';render()">'+T(l)+'</button>').join('')+'</div>'}
function tidy(h){
  if(typeof h!=='string'||h.indexOf('id="comcard"')<0||h.indexOf('id="hbuyer"')>=0)return h;
  const t=document.createElement('template');t.innerHTML=h;const card=t.content.querySelector('#comcard');if(!card)return h;
  const nb=[...card.querySelectorAll(':scope>button')].find(b=>(b.getAttribute('onclick')||'')==='editP()');
  const row=document.createElement('template');row.innerHTML=chips();
  if(nb)nb.after(row.content);else card.querySelector('h2')?card.querySelector('h2').after(row.content):card.prepend(row.content);
  if(on()){
    // vista corta + filtro: mostrar la línea de cantidad y total (como en «Ver todas») y «‹ Ver menos»
    const hr=card.querySelector('#hrange');
    if(!hr){const fr=document.createElement('template');fr.innerHTML=com();const head=fr.content.firstElementChild;
      const info=head&&head.querySelector(':scope>.muted');if(info)card.querySelector('#hbuyer').after(info)}
    const less=card.querySelector('#comless');
    if(less)less.setAttribute('onclick',"OPS_ALLP=false;hRange='cur';hBuyer='all';render()");
    else{const all=card.querySelector('#comall');if(all)all.outerHTML='<button class="lnk opsl" id="comless" onclick="OPS_ALLP=false;hRange=\'cur\';hBuyer=\'all\';render()">'+T('‹ Ver menos')+'</button>'}
    if(!card.querySelector('#comlist .hrow')&&!card.querySelector('#comlist .card')){const l=card.querySelector('#comlist');if(l)l.innerHTML='<div class="card muted">'+T(hRange==='cur'?'Sin compras este mes.':'Sin compras compartidas.')+'</div>'}
  }
  const d=document.createElement('div');d.appendChild(t.content);return d.innerHTML}
const prev=opsCompras;
opsCompras=function(){const act=on(),was=OPS_ALLP;if(act)OPS_ALLP=true;let h;
  try{h=prev.apply(this,arguments)}finally{OPS_ALLP=was}
  try{return tidy(h)}catch(e){console.warn('v196 opsCompras',e);return h}};
window._v196={match,OPTS,on};
})();
