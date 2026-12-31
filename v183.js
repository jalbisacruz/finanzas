// v183 (Joe): un EarlyPay/OnePay se puede aplicar al cheque de su fecha o al PRÓXIMO.
// Por defecto sigue la regla de siempre (si cae en un jueves de cobro, va a ese cheque;
// si no, al siguiente). Si elige «Al próximo cheque» (applyTo:'next'), baja el estimado
// del próximo, «Cobrado con OnePay» y «A cobrar» en la caja azul, y la línea de ese
// cheque en Plan del mes. El dinero sigue en Real cobrado y en Disponible el día en
// que entró, una sola vez. Lo elige al crear o al editar el ingreso.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "¿A qué cheque se aplica?":"Which check does this apply to?",
  "Al cheque de esta fecha":"To the check on this date",
  "Al próximo cheque":"To the next check",
  "Este día ya tiene un cheque de Walmart cobrado. Si el adelanto es del próximo cheque, elige esa opción.":"This date already has a collected Walmart check. If the advance is for the next check, choose that option.",
  "Aún no hay un monto para el cheque de este período. Si sacaste el adelanto para el próximo cheque, elige esa opción.":"There is no amount yet for this period’s check. If the advance is for the next check, choose that option.",
  "ya incluido en el cheque del {0}":"already included in the {0} check"
});

function epPaydayOnOrBefore(d){
  if(typeof epWmPaydayOnOrBefore==='function')return epWmPaydayOnOrBefore(d);
  const from=(S.wm&&S.wm.anchor)||(typeof WM_ANCHOR!=='undefined'?WM_ANCHOR:null);
  if(!d||!from||d<from)return null;
  let p=from;while(typeof addD==='function'&&addD(p,14)<=d)p=addD(p,14);return p;
}
function epDefaultPayday(d){
  if(!d)return null;
  if(typeof v138Payday==='function'&&!v138Payday._v183)return v138Payday(d);
  const p=epPaydayOnOrBefore(d);
  if(!p)return (S.wm&&S.wm.anchor)||(typeof WM_ANCHOR!=='undefined'?WM_ANCHOR:d);
  return p===d?p:addD(p,14);
}
function epAssignedPayday(e){
  const d=e&&e.date||'';if(!d)return null;
  if(typeof window.v185Assign==='function'){const r=window.v185Assign(e);if(r)return r}   // v185: una sola regla
  const p=epPaydayOnOrBefore(d);
  if(e.applyTo==='next'){
    if(!p)return typeof addD==='function'&&((S.wm&&S.wm.anchor)||WM_ANCHOR)?addD((S.wm&&S.wm.anchor)||WM_ANCHOR,0):null;
    return addD(p,14);
  }
  if(e.applyTo==='same'){
    if(p&&p===d)return d;
    return p||epDefaultPayday(d);
  }
  return epDefaultPayday(d);
}
function epSuggestNext(d){
  if(!d)return false;
  if(typeof window.v185Suggest==='function'&&window.v185Suggest(d))return true;
  const p=epPaydayOnOrBefore(d),payday=p===d?d:null;
  const collected=typeof epCollectedPaydays==='function'?epCollectedPaydays():null;
  if(payday&&collected&&collected.has&&collected.has(payday))return true;
  if(payday){
    const paid=((S.wm||{}).paid||{})[payday];
    const gross=typeof wmGross==='function'?+wmGross(payday)||0:typeof wmAmt==='function'?+wmAmt(payday)||0:0;
    if(!(+paid>0)&&!(gross>0.004))return true;
  }
  return false;
}

if(typeof epCycleSum==='function'){
  epCycleSum=function(pd){
    const nx=pd||(typeof wmNext==='function'?wmNext():null);
    if(!nx||typeof epAll!=='function')return 0;
    return r2(sum(epAll().filter(e=>epAssignedPayday(e)===nx),e=>+e.amount||0));
  };
}

if(typeof v138Data==='function'){
  const prev=v138Data;
  v138Data=function(P){
    const D=prev.apply(this,arguments);
    try{
      const k=P&&P.k,G={},g=p=>G[p]=G[p]||{ep:[],r:null,e:null};
      (D.wm||[]).filter(x=>x&&x.t!=='p').forEach(x=>{
        if(x.t==='r'){const p=epPaydayOnOrBefore(x.d)||x.d;g(p).r=x}
        else if(x.t==='e')g(x.d).e=x;
      });
      if(typeof epAll==='function')epAll().filter(e=>(e.date||'').startsWith(k||'')).forEach(e=>{
        const p=epAssignedPayday(e);if(!p)return;
        g(p).ep.push({d:e.date,a:r2(+e.amount||0),t:'p',id:e.id});
      });
      const wm=[];Object.keys(G).sort().forEach(p=>{const x=G[p];(x.ep||[]).sort((a,b)=>(a.d||'').localeCompare(b.d||'')).forEach(z=>wm.push(z));if(x.r)wm.push(x.r);else if(x.e)wm.push(x.e)});
      const tot=L2=>r2(sum(L2,x=>x.a)),real=r2(sum([...(D.yw||[]),...wm].filter(x=>x.t!=='e'),x=>x.a));
      return Object.assign({},D,{wm,wmT:tot(wm),real});
    }catch(e){return D}
  };
}

window.v183EpIn=function(a,b){
  if(typeof epAll!=='function')return 0;
  // v176 llama epIn(pagoAnterior, estePago): sumar lo asignado a este pago
  if(b&&typeof epAssignedPayday==='function'){
    return r2((epAll()||[]).filter(e=>epAssignedPayday(e)===b).reduce((t,e)=>t+(+e.amount||0),0));
  }
  return r2((epAll()||[]).filter(e=>e.date>a&&e.date<=b).reduce((t,e)=>t+(+e.amount||0),0));
};

function epApplyHtml(cur,date){
  const suggest=epSuggestNext(date);
  const on=cur||(suggest?'next':'same');
  let hint='';
  if(suggest){
    const p=epPaydayOnOrBefore(date);
    const collected=typeof epCollectedPaydays==='function'&&epCollectedPaydays();
    hint=(p&&p===date&&collected&&collected.has&&collected.has(p))
      ?T('Este día ya tiene un cheque de Walmart cobrado. Si el adelanto es del próximo cheque, elige esa opción.')
      :T('Aún no hay un monto para el cheque de este período. Si sacaste el adelanto para el próximo cheque, elige esa opción.');
  }
  const tg=typeof window.v185Hint==='function'?window.v185Hint(date):'';
  if(tg)hint=tg;
  return `<div id="epapply" style="margin-top:10px">
    <div class="muted">${T('¿A qué cheque se aplica?')}</div>
    <div class="chips" id="epchips" style="margin-top:4px">
      <button type="button" class="chip ${on==='same'?'on':''}" data-v="same">${T('Al cheque de esta fecha')}</button>
      <button type="button" class="chip ${on==='next'?'on':''}" data-v="next">${T('Al próximo cheque')}</button>
    </div>
    ${hint?(hint.startsWith('<div')?hint:`<div class="muted" id="ephint" style="margin-top:6px;line-height:1.35">${hint}</div>`):''}
  </div>`;
}
function epBindChips(box){
  const root=box||(typeof dlg==='function'?dlg():null);if(!root)return;
  const chips=root.querySelector('#epchips');if(!chips||chips.dataset.v183)return;
  chips.dataset.v183='1';
  chips.addEventListener('click',ev=>{
    const b=ev.target.closest('[data-v]');if(!b)return;
    ev.preventDefault();
    chips.querySelectorAll('.chip').forEach(x=>x.classList.toggle('on',x===b));
    chips.dataset.picked='1';   // v185: solo lo elegido a mano queda guardado y manda sobre la regla automática
  });
}
function epShowApply(which,date,cur){
  const d=typeof dlg==='function'?dlg():null;if(!d)return;
  const host=d.querySelector(which==='edit'?'#ecats':'#icats');
  const box=d.querySelector('#epapply');
  const cat=d.querySelector((which==='edit'?'#ecats':'#icats')+' .chip.on')?.dataset.c;
  const on=typeof epIs==='function'&&epIs(cat);
  if(!on){if(box)box.remove();return}
  const dt=date||(d.querySelector(which==='edit'?'#ef_':'#if_')||{}).value||(typeof today==='function'?today():'');
  if(box){
    const wasPicked=!!box.querySelector('#epchips[data-picked]');
    const keep=wasPicked?(box.querySelector('.chip.on')||{}).dataset.v:(cur||null);
    box.outerHTML=epApplyHtml(keep,dt);
    if(wasPicked){const c2=d.querySelector('#epchips');if(c2)c2.dataset.picked='1'}
  }else{
    const after=d.querySelector(which==='edit'?'#ef_':'#if_');
    const wrap=after&&after.closest('.grid')||d.querySelector('#isave,#esave');
    if(wrap)wrap.insertAdjacentHTML('beforebegin',epApplyHtml(cur,dt));
    else d.querySelector('#isave,#esave')?.parentElement.insertAdjacentHTML('beforebegin',epApplyHtml(cur,dt));
  }
  epBindChips(d);
}
function epWatch(which,cur){
  const d=typeof dlg==='function'?dlg():null;if(!d)return;
  epShowApply(which,(d.querySelector(which==='edit'?'#ef_':'#if_')||{}).value,cur);
  const cats=d.querySelector(which==='edit'?'#ecats':'#icats');
  if(cats&&!cats.dataset.v183){cats.dataset.v183='1';cats.addEventListener('click',()=>setTimeout(()=>epShowApply(which,null,cur),0))}
  const dt=d.querySelector(which==='edit'?'#ef_':'#if_');
  if(dt&&!dt.dataset.v183){dt.dataset.v183='1';dt.addEventListener('change',()=>epShowApply(which,dt.value,cur))}
}
function epReadApply(){
  const c=document.getElementById('epchips'),b=c&&c.querySelector('.chip.on');
  return b?{v:b.dataset.v||null,picked:!!c.dataset.picked}:null;
}
function epWriteApply(e,a){
  if(!e||!a)return;
  const v=a.v;
  if(a.picked&&(v==='next'||v==='same')){e.applyTo=v;e.applyPick=1;return}      // elección manual
  // sin elegir: automático (v185). Solo se guarda «next» si la regla automática no lo cubre ya (p. ej. aún sin monto)
  if(v==='next'&&!e.applyTo&&!(typeof window.v185Flips==='function'&&window.v185Flips(e.date)))e.applyTo='next';
}

if(typeof incDlg==='function'){
  const prev=incDlg;
  incDlg=function(){
    const r=prev.apply(this,arguments);
    try{epWatch('new')}catch(e){}
    return r;
  };
}
if(typeof saveInc==='function'){
  const prev=saveInc;
  saveInc=function(){
    let apply,date,concept;
    try{
      apply=epReadApply();
      date=(document.getElementById('if_')||{}).value;
      concept=document.querySelector('#icats .chip.on')?.dataset.c;
    }catch(e){}
    const r=prev.apply(this,arguments);
    try{
      if(typeof epIs==='function'&&epIs(concept)&&date){
        const m=S.months[monthFor(date)],ev=(m&&m.events||[]).at(-1);
        if(ev&&ev.type==='income'&&epIs(ev.concept)){epWriteApply(ev,apply);if(typeof save==='function')save();if(typeof render==='function')render()}
      }
    }catch(e){}
    return r;
  };
}
if(typeof incEdit==='function'){
  const prev=incEdit;
  incEdit=function(id){
    const r=prev.apply(this,arguments);
    try{
      const m=typeof findMonth==='function'&&findMonth('events',id),e=m&&m.events.find(x=>x.id===id);
      const cur=e?(e.applyTo==='next'?'next':(e.applyTo==='same'&&e.applyPick?'same':null)):null;
      if(e&&typeof epIs==='function'&&epIs(e.concept))epWatch('edit',cur);
    }catch(e){}
    return r;
  };
}
if(typeof incEditSave==='function'){
  const prev=incEditSave;
  incEditSave=function(id){
    let apply;
    try{apply=epReadApply()}catch(e){}
    const r=prev.apply(this,arguments);
    try{
      const m=typeof findMonth==='function'&&findMonth('events',id),e=m&&m.events.find(x=>x.id===id);
      if(e&&typeof epIs==='function'&&epIs(e.concept)){epWriteApply(e,apply);if(typeof save==='function')save();if(typeof render==='function')render()}
    }catch(e){}
    return r;
  };
}

// nota «ya incluido» solo si el EarlyPay pertenece de verdad a un cheque ya cobrado (no al próximo)
function epSettledLast(){
  if(typeof epAll!=='function'||typeof epLastPaid!=='function')return [];
  const last=epLastPaid();if(!last)return [];
  const collected=typeof epCollectedPaydays==='function'?epCollectedPaydays():null;
  return epAll().filter(e=>{
    if(e.applyTo==='next')return false;
    const p=epAssignedPayday(e);
    if(!p||p!==last)return false;
    if(collected&&collected.has&&!collected.has(p))return false;
    return +e.amount>0;
  }).sort((a,b)=>(a.date||'').localeCompare(b.date||''));
}
function paintSettled(root){
  const w=(root||document).querySelector&&(root||document).querySelector('#wmhero');
  if(!w)return;
  w.querySelectorAll('#epsettled').forEach(x=>x.remove());
  const L=epSettledLast();if(!L.length)return;
  const box=w.querySelector('#ephero')||w;
  const last=epLastPaid();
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
    try{paintSettled(root||document)}catch(e){}
    return r;
  };
}
function hookPlanEp(){
  const card=document.getElementById('plancard');if(!card||typeof incEdit!=='function'||typeof v138Data!=='function'||typeof planNums!=='function')return;
  const D=v138Data(planNums()),eps=(D.wm||[]).filter(x=>x.t==='p'&&x.id);
  const rows=[...card.querySelectorAll('.row[data-t="p"]')];
  rows.forEach((row,i)=>{
    const id=eps[i]&&eps[i].id;if(!id)return;
    row.style.cursor='pointer';
    row.setAttribute('role','button');
    row.setAttribute('data-epid',id);
    row.title=T('Editar ingreso');
    row.onclick=()=>incEdit(id);
  });
}
if(typeof render==='function'){
  const prev=render;
  render=function(){
    const r=prev.apply(this,arguments);
    try{
      if(typeof tab==='undefined'||tab==='ini'){paintSettled(document);hookPlanEp()}
    }catch(e){}
    return r;
  };
}

window._v183={epAssignedPayday,epSuggestNext,epCycleSum:typeof epCycleSum==="function"?epCycleSum:undefined,epApplyHtml,epSettledLast,paintSettled};
})();
