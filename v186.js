// v186 (Joe): en «Nueva transferencia», la tasa de cambio (CUP por USD) solo se pide y se
// comprueba si la categoría es «💸 Envíos a familia». En Donaciones (u otra) basta el total
// en USD, el reparto por beneficiario (✅ Cuadra) y la fecha; no se exige ni se guarda tasa.
// La ventana ya no abre por defecto en Envíos a familia (recuerda la última categoría, o
// Donaciones/Otros). En esas categorías el selector incluye a Tony y a quienes comparten
// compras, no solo a los destinatarios de remesas.
(function(){
function xNeedRate(cat){
  const c=cat!=null?cat:(document.getElementById('xc')||{}).value||'';
  return typeof isRem==='function'&&isRem(c);
}
function xPayees(){
  const seen=new Set(),out=[];
  const add=n=>{if(!n)return;const k=String(n).toLowerCase().replace(/\s+/g,' ').trim();
    if(!k||k==='yo'||k==='me')return;if(seen.has(k))return;seen.add(k);out.push(n)};
  if(!xNeedRate())(S.people||[]).forEach(add);
  (S.recipients||[]).forEach(add);
  return out;
}
function xPickCat(){
  const cats=typeof xCats==='function'?xCats():(S.cats||[]).filter(c=>c!=='🤝 Tony');
  if(S.xLastCat&&cats.includes(S.xLastCat))return S.xLastCat;
  return cats.find(c=>typeof isDon==='function'&&isDon(c))||cats.find(c=>/otros/i.test(c))||cats.find(c=>!xNeedRate(c))||cats[0];
}
function xHideRate(){
  const need=xNeedRate(),w=document.getElementById('xrtw');
  if(w){w.hidden=!need;w.style.display=need?'':'none';w.setAttribute('aria-hidden',need?'false':'true')}
  if(!need){const t=document.getElementById('xcupt');if(t)t.textContent=''}
  document.querySelectorAll('#xbl .xba').forEach(e=>e.placeholder=need?'CUP':'$');
}

if(typeof xbOpts==='function'){
  xbOpts=function(sel){
    return `<option value="">${T('Elige…')}</option>`+xPayees().map(r=>`<option value="${esc(r)}"${r===sel?' selected':''}>${esc(typeof DN==='function'?DN(r):r)}</option>`).join('')+`<option value="__new">${T('+ Nuevo beneficiario…')}</option>`;
  };
}
if(typeof xbMode==='function'){
  const prev=xbMode;
  xbMode=function(){
    xHideRate();
    const r=prev.apply(this,arguments);
    xHideRate();
    if(typeof xbDraw==='function')xbDraw();
    return r;
  };
}
if(typeof xferDlg==='function'){
  const prev=xferDlg;
  xferDlg=function(){
    const r=prev.apply(this,arguments);
    try{
      const xc=document.getElementById('xc'),pick=xPickCat();
      if(xc&&pick)xc.value=pick;
      if(typeof xbMode==='function')xbMode();
    }catch(e){}
    return r;
  };
}
if(typeof saveXfer==='function'){
  const prev=saveXfer;
  saveXfer=function(){
    const cat=(document.getElementById('xc')||{}).value||'';
    const d0=(document.getElementById('xf')||{}).value||(typeof today==='function'?today():'');
    const mk=typeof monthFor==='function'?monthFor(d0):String(d0||'').slice(0,7);
    const id0=((S.months[mk]||{}).personal||[])[0]&&S.months[mk].personal[0].id;
    const r=prev.apply(this,arguments);
    try{
      const ev=((S.months[mk]||{}).personal||[])[0];
      if(!ev||!ev.xfer||ev.id===id0)return r;               // solo el que se acaba de guardar
      if(cat)S.xLastCat=ev.cat||cat;
      if(!xNeedRate(ev.cat)){delete ev.rate;(ev.benef||[]).forEach(b=>{if(b&&'cup' in b)delete b.cup})}
      if(typeof save==='function')save();
    }catch(e){}
    return r;
  };
}

window._v186={xNeedRate,xPayees,xPickCat,xHideRate};
})();
