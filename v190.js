// v190 (Joe): el beneficiario de «💸 Envíos a familia» no se quedaba al editar
// una compra (al cuadrar descuentos se perdía el campo «Para:»). Ahora se
// conserva. Si un gasto o una compra tiene algún ítem (o el gasto entero) en
// esa categoría, hay que elegir beneficiario al crear y al editar, y se guarda.
// En un gasto suelto, el diálogo de editar ya deja poner o cambiar el destinatario.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "Cada ítem de Envíos a familia necesita un beneficiario":"Each Remittances to family item needs a beneficiary",
  "Elige el beneficiario":"Pick the beneficiary"
});

function remCat(it,P){
  if(typeof itCat==='function')return itCat(it,P);
  return (it&&it.c)||(P&&(P.cat||''))||'';
}
function isRemRow(it,P){
  return typeof isRem==='function'&&isRem(remCat(it,P));
}
function lineHasAmt(x){
  if(typeof lineOk==='function')return lineOk(x);
  return Math.abs(+((x&&x.a)||0))>0.004;
}
function snapParas(P){
  return ((P&&P.list)||[]).filter(lineHasAmt).map((x,i)=>({i,n:String(x.n||''),a:+x.a||0,para:x.para||'',rem:isRemRow(x,P)}));
}
function syncParaDom(P){
  if(!P||!Array.isArray(P.list))return;
  document.querySelectorAll('#dlg select[data-para]').forEach(s=>{
    const i=+s.dataset.para,x=P.list[i];
    if(x)x.para=s.value||undefined;
  });
}
function missingRem(P){
  return ((P&&P.list)||[]).filter(x=>lineHasAmt(x)&&isRemRow(x,P)&&!String(x.para||'').trim());
}
function stampParas(list,P,snap){
  if(!list||!snap||!snap.length)return false;
  let ch=false;
  const used=new Set();
  const take=pred=>{
    const j=snap.findIndex((s,k)=>!used.has(k)&&s.para&&pred(s));
    if(j<0)return null;used.add(j);return snap[j];
  };
  list.forEach((it,i)=>{
    if(!isRemRow(it,P)||String(it.para||'').trim())return;
    const n=String(it.n||''),a=+it.a||0;
    const hit=take(s=>s.n===n&&Math.abs(s.a-a)<0.005)||take(s=>s.n===n)||take(s=>s.i===i);
    if(!hit)return;
    it.para=hit.para;ch=true;
  });
  return ch;
}
function findP(id){
  if(!id||typeof S==='undefined')return null;
  let found=null;
  Object.keys(S.months||{}).forEach(k=>((S.months[k].purchases)||[]).forEach(p=>{if(p.id===id)found=p}));
  return found;
}
function pickRec(){
  const sel=document.getElementById('mvrec'),neu=document.getElementById('mvrecn');
  if(!sel)return '';
  const n=sel.value==='__new'?String((neu&&neu.value)||'').trim().replace(/\s+/g,' '):String(sel.value||'').trim();
  return n;
}
function showRec(){
  const p=document.getElementById('mvc'),w=document.getElementById('mvrecw');
  if(w)w.hidden=!(typeof isRem==='function'&&isRem(p&&p.value));
  const sel=document.getElementById('mvrec'),neu=document.getElementById('mvrecn');
  if(neu)neu.hidden=!(sel&&sel.value==='__new');
}
function recHtml(cur){
  const recs=S.recipients||[];
  const known=cur&&recs.some(r=>r===cur);
  const opts=[...recs,...(!cur||known?[]:[cur])];
  return `<div id="mvrecw"><p style="margin:8px 0 0"><label class="muted" for="mvrec">${T('Beneficiario')}</label>
    <select id="mvrec" class="name" style="width:100%" onchange="window._v190&&window._v190.showRec()">
      <option value="">${T('Elige…')}</option>
      ${opts.map(r=>`<option value="${esc(r)}"${r===cur?' selected':''}>${esc(typeof DN==='function'?DN(r):r)}</option>`).join('')}
      <option value="__new">${T('+ Nuevo beneficiario…')}</option>
    </select>
    <input id="mvrecn" class="name" style="width:100%;margin-top:6px" hidden placeholder="${T('Nombre del beneficiario')}">
  </p></div>`;
}

if(typeof saveP==='function'){
  const prev=saveP;
  saveP=function(){
    try{
      if(typeof D!=='undefined'&&D&&D.mode!=='manual'){
        if(typeof liveItems==='function')liveItems();
        syncParaDom(D);
        if(missingRem(D).length){
          alert(T('Cada ítem de Envíos a familia necesita un beneficiario'));
          return;
        }
      }
    }catch(e){}
    const id=typeof D!=='undefined'&&D&&D.id,snap=typeof D!=='undefined'&&D&&D.mode!=='manual'?snapParas(D):[];
    const r=prev.apply(this,arguments);
    try{
      if(id&&snap.some(s=>s.para)){
        const p=findP(id);
        if(p&&Array.isArray(p.list)&&stampParas(p.list,p,snap)){
          if(p.items&&typeof ownOf==='function'){
            Object.keys(p.items).forEach(w=>(p.items[w]||[]).forEach(it=>{
              const hit=p.list.find(x=>ownOf(x).length===1&&ownOf(x)[0]===w&&String(x.n||'')===String(it.n||'')&&Math.abs((+x.a||0)-(+it.a||0))<0.005);
              if(hit&&hit.para)it.para=hit.para;
            }));
          }
          if(typeof save==='function')save();
        }
      }
    }catch(e){}
    return r;
  };
}

if(typeof mvEdit==='function'){
  const prev=mvEdit;
  mvEdit=function(id){
    const r=prev.apply(this,arguments);
    try{
      const m=typeof findMonth==='function'&&findMonth('personal',id);
      const p=m&&(m.personal||[]).find(x=>x.id===id);
      if(!p||p.loan||p.xfer||(Array.isArray(p.benef)&&p.benef.length))return r;
      const d=typeof dlg==='function'?dlg():document.getElementById('dlg');
      if(!d||d.querySelector('#mvrec'))return r;
      const cat=d.querySelector('#mvc');
      const host=cat&&cat.closest('p')||cat;
      if(!host)return r;
      host.insertAdjacentHTML('afterend',recHtml(p.recipient||''));
      if(cat&&!cat.dataset.v190){cat.dataset.v190='1';cat.addEventListener('change',showRec)}
      showRec();
    }catch(e){}
    return r;
  };
}
if(typeof mvSave==='function'){
  const prev=mvSave;
  mvSave=function(id){
    let rec,cat;
    try{
      const m=typeof findMonth==='function'&&findMonth('personal',id);
      const p0=m&&(m.personal||[]).find(x=>x.id===id);
      cat=(document.getElementById('mvc')||{}).value||(p0&&p0.cat)||'';
      if(p0&&!p0.loan&&!p0.xfer&&!(Array.isArray(p0.benef)&&p0.benef.length)&&typeof isRem==='function'&&isRem(cat)){
        rec=pickRec();
        if(!rec){alert(T('Elige el beneficiario'));return}
      }
    }catch(e){}
    const r=prev.apply(this,arguments);
    try{
      const m=typeof findMonth==='function'?findMonth('personal',id):null;
      const p=m&&(m.personal||[]).find(x=>x.id===id);if(!p)return r;
      if(p.cat&&typeof catIdOf==='function'){const cid=catIdOf(p.cat);if(cid)p.catId=cid}
      if(rec){
        p.recipient=rec;
        S.recipients=S.recipients||[];
        if(!S.recipients.includes(rec))S.recipients.push(rec);
        if(typeof idFor==='function')p.recId=idFor('rec',rec);
        if(typeof save==='function')save();
        if(typeof render==='function')render();
      }else if(p.recipient&&typeof isRem==='function'&&!isRem(p.cat)&&!p.xfer){
        delete p.recipient;delete p.recId;
        if(typeof save==='function')save();
      }
    }catch(e){}
    return r;
  };
}

window._v190={remCat,isRemRow,snapParas,stampParas,missingRem,showRec,pickRec};
})();
