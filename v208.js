// v208 (Joe): la deuda pendiente de Carlos de meses anteriores se arrastra a cualquier mes,
// también al pasar de año (Dic 2026 → Ene 2027), y se calcula según el mes del informe, no según el mes
// seleccionado en la app. Antes «explainCarlos» solo sumaba meses anteriores si el mes pedido era el
// mes seleccionado (S.cur): con Ene 2027 seleccionado, el PDF/mensaje de Dic 2026 perdía «Pendiente de Nov 2026».
// Además «Mi balance» (Hoy), el Balance financiero y las secciones del PDF mostraban solo lo de Carlos de ese mes.
// Ahora todos usan el mismo cálculo de la tarjeta «De dónde sale lo de Carlos»:
//   Este mes + Pendiente de <meses anteriores> = Total.
// No se tocan los datos: cada deuda sigue en su mes, y un pago de Carlos aplicado a ese mes la baja.
(function(){
if(!window._v188||typeof calc!=='function')return;
const rr=n=>typeof r2==='function'?r2(n):Math.round((+n||0)*100)/100;
const ff=n=>typeof f==='function'?f(n):'$'+(+n||0).toFixed(2);
const tt=(k,...a)=>{let s=typeof T==='function'?T(k,...a):k;if(typeof T!=='function')a.forEach((v,i)=>s=s.replace('{'+i+'}',v));return s};
const mes=k=>typeof lbl==='function'?lbl(k):k;
const KS=()=>typeof keys==='function'?keys():Object.keys((S&&S.months)||{}).sort();
const esc2=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

// ===== Fuente única: cuentas pendientes por persona, mes por mes =====
// pendingLedger(who, k) → libro hasta el mes k (incluido), en orden de mes (antiguo → reciente):
//   who 'carlos': Carlos → Joe.  charged = lo que Carlos debía de ese mes antes de pagar, paid = lo que pagó, pending = lo que falta.
//   who 'tony':   Joe ↔ Tony.   charged = cuentas − parte de Tony en compras, paid = ya transferido, pending = tonyDue (>0 Joe debe a Tony),
//                 credit = si es negativo, Tony le debe a Joe (tonyRecv).
//   total = suma de pending de todos los meses hasta k. Solo lectura: no cambia datos.
function monthRow(who,x){
  const m=S.months[x];if(!m)return null;
  let c;try{c=calc(m)}catch(e){return null}
  if(who==='tony'){
    const charged=rr((+c.bills||0)-(+c.tony||0)),paid=rr(+c.xfer||0);
    return {k:x,charged,paid,pending:rr(+c.tonyDue||0),credit:rr(+c.tonyRecv||0)};
  }
  const pending=rr(+c.carlosDue||0),paid=rr(+c.recv||0);
  const charged=rr(c.carlosOwes!=null?+c.carlosOwes:pending+paid);
  return {k:x,charged,paid,pending};
}
function pendingLedger(who,k){
  who=who==='tony'?'tony':'carlos';
  k=k||(typeof S!=='undefined'?S.cur:'');
  if(!S||!S.months||!S.months[k])return null;
  const months=KS().filter(x=>x<=k).map(x=>monthRow(who,x)).filter(Boolean);
  const cur=months.find(r=>r.k===k)||{k,charged:0,paid:0,pending:0};
  // pendientes de meses anteriores, del más reciente al más antiguo (Dic antes que Nov)
  const prev=months.filter(r=>r.k<k&&r.pending>0.005).map(r=>({k:r.k,a:r.pending})).reverse();
  const here=rr(cur.pending);
  return {who,k,months,here,prev,tot:rr(here+prev.reduce((s,p)=>s+p.a,0))};
}
function prevCarlos(k){const L=pendingLedger('carlos',k);return L?L.prev:[]}
function explainCarlos(k){
  const L=pendingLedger('carlos',k);if(!L)return null;
  return {k,here:L.here,prev:L.prev,tot:L.tot,ledger:L.months};
}

function carlosText(k){
  const ex=explainCarlos(k);if(!ex||!ex.prev.length)return '';
  const L=[tt('Este mes')+' '+ff(ex.here)];
  ex.prev.forEach(p=>L.push(tt('Pendiente de {0}',mes(p.k))+' '+ff(p.a)));
  L.push(tt('Total (con meses anteriores)')+' '+ff(ex.tot));
  return L.join('\n');
}
function carlosLine(ex){
  if(!ex||!ex.prev.length)return '';
  // «Este mes $0.00 + Pendiente de Dic 2026 $165.08 + Pendiente de Nov 2026 $23.48 = $188.56»
  return tt('Este mes')+' '+ff(ex.here)+ex.prev.map(p=>' + '+tt('Pendiente de {0}',mes(p.k))+' '+ff(p.a)).join('')+' = '+ff(ex.tot);
}
Object.assign(window._v188,{prevCarlos,explainCarlos,carlosText,carlosLine});

// ---------- Mi balance (Hoy): «Por cobrar Carlos» = este mes + meses anteriores ----------
const liveK=()=>{const ks=KS();return ks.at(-1)||''};
function fixBal(h){
  if(!h)return h;
  const ex=explainCarlos(liveK());if(!ex||!ex.prev.length)return h;
  const add=rr(ex.tot-ex.here);if(!(add>0.004))return h;
  const c=calc(L());
  const money=rr((+c.money||0)+add),bal=rr((+c.bal||0)+add);
  const setAfter=(key,val)=>{
    let i=h.indexOf(key);if(i<0)return;
    i+=key.length;const j=h.indexOf('</div>',i);if(j<0)return;
    const bold=h.slice(i,i+3)==='<b>';
    h=h.slice(0,i)+(bold?'<b>':'')+ff(val)+(bold?'</b>':'')+h.slice(j);
  };
  const bv=h.indexOf('id="balv"');
  if(bv>=0){const a=h.indexOf('>',bv)+1,b=h.indexOf('</b>',a);
    const seg=h.slice(bv,a).replace(/class="(pos|neg)"/,`class="${bal>=-0.004?'pos':'neg'}"`);
    h=h.slice(0,bv)+seg+ff(bal)+h.slice(b)}
  setAfter(`<span class="n">${T('💰 A mi favor')}</span>`,money);
  setAfter(`<span class="n"><b>${T('💰 A mi favor')}</b></span>`,money);
  const key=`<span class="n">${T('Por cobrar Carlos')}</span>`;
  let i=h.indexOf(key);
  if(i>=0){
    i+=key.length;const j=h.indexOf('</span>',i);
    if(j>0)h=h.slice(0,i)+ff(ex.tot)+h.slice(j);
    const close=h.indexOf('</div>',i);
    if(close>0)h=h.slice(0,close+6)+`<div class="row bsub" id="v208carlosbrk" style="border:0;padding-top:0"><span class="n muted" style="font-size:12px">${esc2(carlosLine(ex))}</span></div>`+h.slice(close+6);
  }
  return h;
}
if(typeof balBox==='function'){const prev=balBox;balBox=function(){const h=prev.apply(this,arguments);try{return fixBal(h)}catch(e){return h}}}

// ---------- Mensajes a Carlos ----------
function fixCarlosMsg(k,s){
  const ex=explainCarlos(k);if(!ex||!ex.prev.length||typeof s!=='string')return s;
  if(s.includes(tt('Total (con meses anteriores)'))){
    if(ex.here<=0.004)s=s.split('\n').filter(x=>!/^\s*(Todo al día|All settled)/.test(x)).join('\n');
    return s;
  }
  const tx=carlosText(k);
  let L=s.split('\n');
  const i=L.findIndex(x=>/^TOTAL:\s*CARLOS\s+(LE TRANSFIERE A|TRANSFERS TO)\s+JOE/i.test(x));
  if(i>=0){
    L[i]=L[i].replace(/\$[\d,]+\.\d{2}\s*$/,ff(ex.tot));
    L.splice(i,0,'',tx,'');
  }else{
    L.push('',tx,'',tt('TOTAL: CARLOS LE TRANSFIERE A JOE')+'  '+ff(ex.tot));
  }
  if(ex.here<=0.004){const ok=T('Todo al día ✅');L=L.filter(x=>!x.trim().startsWith('Todo al día')&&!x.trim().startsWith('All settled')&&x.trim()!==ok)}
  const top=tt('{0} le transfiere a {1} {2}','Carlos','Joe',ff(ex.here));
  L=L.map(x=>x.trim()===top?x.replace(top,tt('{0} le transfiere a {1} {2}','Carlos','Joe',ff(ex.tot))):x);
  return L.join('\n').replace(/\n{3,}/g,'\n\n');
}
if(typeof msgShort==='function'){const prev=msgShort;msgShort=function(who,k){const s=prev.apply(this,arguments);try{return who==='carlos'?fixCarlosMsg(k,s):s}catch(e){return s}}}

// ---------- PDF: «Quién transfiere a quién» y «Carlos y Joe» con meses anteriores ----------
function adjR(R){
  if(!R||typeof R!=='object')return R;
  let k=R.k;
  if(!k||!S.months[k])k=Object.keys(S.months||{}).find(x=>(typeof lbl==='function'&&lbl(x)===R.label)||(typeof lblL==='function'&&lblL(x)===R.label))||'';
  const ex=k?explainCarlos(k):null;if(!ex||!ex.prev.length)return R;
  const add=rr(ex.tot-ex.here);if(!(add>0.004))return R;
  const o={...R};
  o.pairs=(R.pairs||[]).map(p=>({...p,lines:(p.lines||[]).map(l=>({...l}))}));
  const pr=o.pairs.find(p=>p.a==='Carlos'&&p.b==='Yo');
  if(pr){
    ex.prev.forEach(p=>pr.lines.push({l:tt('Pendiente de {0}',mes(p.k)),v:p.a}));
    if((+pr.pend||0)>=-0.004){pr.pend=rr((+pr.pend||0)+add);pr.net=rr((+pr.net||0)+add)}
    else{pr.pend=rr(ex.tot);pr.net=rr(ex.tot)}
  }
  o.transfers=(R.transfers||[]).map(x=>({...x}));
  const tr=o.transfers.find(x=>x.from==='Carlos'&&x.to==='Yo');
  if(tr)tr.amount=rr(tr.amount+add);
  else if(ex.tot>0.004&&!o.transfers.some(x=>x.from==='Yo'&&x.to==='Carlos'))o.transfers.push({from:'Carlos',to:'Yo',amount:rr(ex.tot)});
  if(R.people){o.people={};Object.entries(R.people).forEach(([p,v])=>o.people[p]={...v});
    if(o.people.Carlos)o.people.Carlos.pays=rr((+o.people.Carlos.pays||0)+add);
    if(o.people.Yo)o.people.Yo.gets=rr((+o.people.Yo.gets||0)+add)}
  o._v208={k,ex};
  return o;
}
if(typeof rep3PDF==='function'){
  const prev=rep3PDF;
  const wrapped=function(R,extra){
    let A=R;try{A=adjR(R)}catch(e){A=R}
    if(!A||!A._v208||!window.jspdf||!window.jspdf.jsPDF)return prev.call(this,A,extra);
    const J=window.jspdf,Orig=J.jsPDF,{ex}=A._v208;
    const money=n=>'$'+Math.abs(rr(n)).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
    J.jsPDF=function(){const d=new Orig(...arguments),tx=d.text;
      d.text=function(s,x,y,o){
        try{
          if(typeof s==='string'&&y===30&&/Carlos/.test(s)&&/Joe/.test(s)&&!/Tony/.test(s)&&s.includes(money(ex.here))&&ex.here>0.004)
            s=s.replace(money(ex.here),money(ex.tot));
        }catch(e){}
        return tx.call(this,s,x,y,o)};
      return d};
    Object.setPrototypeOf(J.jsPDF,Orig);J.jsPDF.prototype=Orig.prototype;
    try{return prev.call(this,A,extra)}finally{J.jsPDF=Orig}
  };
  rep3PDF=wrapped;window.rep3PDF=wrapped;
}

// PDF «Mis finanzas»: «Por cobrar Carlos», «Total a mi favor» y balance con meses anteriores
function patchDoc(D2,k){
  // cualquier mes del informe: suma lo pendiente de los meses anteriores a ese mes
  const ex=explainCarlos(k);if(!ex||!ex.prev.length||!D2||typeof D2.row!=='function')return null;
  const add=rr(ex.tot-ex.here);if(!(add>0.004))return null;
  const row=D2.row,c=calc(S.months[k]);
  const labC=T('Por cobrar Carlos'),labM=T('Total a mi favor'),labB=T('Lo que tengo − lo que debo');
  D2.row=function(l,v,o){
    try{
      if(l===labC)return row.call(this,l,ff(rr((+c.carlosDue||0)+add)),o);
      if(l===labM)return row.call(this,l,ff(rr((+c.money||0)+add)),o);
      if(l===labB)return row.call(this,l,ff(rr((+c.bal||0)+add)),o);
    }catch(e){}
    return row.apply(this,arguments);
  };
  return ()=>{D2.row=row};
}
if(typeof pdfMine==='function'){
  const prev=pdfMine;
  pdfMine=function(D2,k){
    let undo=null;try{undo=patchDoc(D2,k)}catch(e){}
    try{return prev.apply(this,arguments)}finally{try{undo&&undo()}catch(e){}}
  };
}

window._v208={pendingLedger,prevCarlos,explainCarlos,carlosText,carlosLine,adjR,fixBal};
})();
