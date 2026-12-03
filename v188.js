// v188 (Joe): en Por hacer, el crédito «Por cobrar Tony» (compras de un mes anterior)
// se muestra como una fila propia, al estilo de «Cobrar a Carlos» (mes de origen +
// «Pendientes de meses anteriores» + «se resta en el cierre»). El cierre no cambia
// de cifra (cuentas − crédito = a transferir) ni cuenta dos veces. En informes,
// PDFs y textos se ve de dónde sale cada número; lo que Carlos debe de meses
// anteriores se suma al total, pero desglosado (Pendiente de Nov + Este mes).
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "Por cobrar a Tony":"To collect from Tony",
  "se resta en el cierre de {0}":"it is subtracted in the {0} closing",
  "Cuentas {0} − por cobrar Tony (compras de {1}) {2}":"Bills {0} − owed by Tony ({1} purchases) {2}",
  "Cuentas {0} − compras de este mes {1} − por cobrar Tony (compras de {2}) {3}":"Bills {0} − purchases this month {1} − owed by Tony ({2} purchases) {3}",
  "Este mes {0} + Pendiente de {1} {2} = {3}":"This month {0} + pending from {1} {2} = {3}",
  "Pendiente de {0}":"Pending from {0}",
  "Este mes":"This month",
  "Total (con meses anteriores)":"Total (including prior months)",
  "Cuentas de Tony {0}":"Tony's bills {0}",
  "− Por cobrar Tony (compras de {0}) {1}":"− Owed by Tony ({0} purchases) {1}",
  "− Compras de este mes {0}":"− Purchases this month {0}",
  "Total a transferir {0}":"Total to transfer {0}",
  "En {0} se pagó la letra completa ({1}); {2} de compras de ese mes quedaron por cobrar este mes.":"In {0} the car letter was paid in full ({1}); {2} of that month's purchases stayed as an amount owed by Tony this month.",
  "De dónde sale lo de Tony":"Where Tony's total comes from",
  "De dónde sale lo de Carlos":"Where Carlos's total comes from"
});
const rr=n=>typeof r2==='function'?r2(n):Math.round((+n||0)*100)/100;
const ff=n=>typeof f==='function'?f(n):'$'+(+n||0).toFixed(2);
const tt=(k,...a)=>{let s=typeof T==='function'?T(k,...a):k;if(typeof T!=='function')a.forEach((v,i)=>s=s.replace('{'+i+'}',v));return s};
const mes=k=>typeof lbl==='function'?lbl(k):k;
const esc2=s=>typeof esc==='function'?esc(s):String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

function creditEv(m){return ((m&&m.events)||[]).filter(e=>e&&e.type==='tonyCredit'&&+e.amount>0.004)}
function prevCarlos(exceptK){
  return (typeof prevPend==='function'?prevPend():[]).filter(p=>p.k!==exceptK&&p.c&&+p.c.carlosDue>0.005)
    .map(p=>({k:p.k,a:rr(p.c.carlosDue)}));
}
function letraNote(fromK,amt){
  const m=S.months[fromK];if(!m)return '';
  const ev=(m.events||[]).find(e=>e&&e.type==='tony'&&+e.carryAmt>0.004);
  if(!ev)return '';
  const paidLetra=(ev.bills||[]).some(p=>{
    const b=(m.bills||[]).find(x=>x.id===p.id);
    return b&&/letra|carro|auto|car\s*(letter|loan|payment)?/i.test(String(b.name||'')+' '+(b.sheetKey||''));
  });
  if(!paidLetra)return '';
  return tt('En {0} se pagó la letra completa ({1}); {2} de compras de ese mes quedaron por cobrar este mes.',mes(fromK),ff(+ev.amount||0),ff(amt||ev.carryAmt));
}
function explainTony(k){
  const m=S.months[k];if(!m||typeof calc!=='function')return null;
  const c=calc(m),cr=creditEv(m),carry=rr(sum(cr,e=>+e.amount));
  const purchThis=rr(Math.max(0,(+c.tony||0)-carry));
  return {k,bills:rr(c.bills||0),purchThis,carry,carries:cr.map(e=>({from:e.from||k,a:rr(+e.amount),desc:e.desc||''})),
    xfer:rr(c.xfer||0),due:rr(c.tonyDue||0),letraNote:cr.map(e=>letraNote(e.from,e.amount)).filter(Boolean)[0]||''};
}
function explainCarlos(k){
  const m=S.months[k];if(!m||typeof calc!=='function')return null;
  const here=rr(calc(m).carlosDue||0);
  const prev=(k===(typeof S!=='undefined'?S.cur:k))?prevCarlos(k):[];
  const tot=rr(here+sum(prev,p=>p.a));
  return {k,here,prev,tot};
}
function carlosLine(ex){
  if(!ex||!ex.prev.length)return '';
  const first=ex.prev[0];
  let line=tt('Este mes {0} + Pendiente de {1} {2} = {3}',ff(ex.here),mes(first.k),ff(first.a),ff(ex.tot));
  if(ex.prev.length>1)line+=' · '+ex.prev.slice(1).map(p=>tt('Pendiente de {0}',mes(p.k))+' '+ff(p.a)).join(' · ');
  return line;
}
function creditRows(k){
  const m=S.months[k];if(!m)return '';
  const cur=typeof S!=='undefined'?S.cur:k;
  return creditEv(m).map(e=>{
    const from=e.from||k;
    return `<div class="row" id="v188tonycr" data-from="${esc2(from)}"><span class="n">🤝 ${esc2(tt('Por cobrar a Tony'))}<div class="muted">${esc2(mes(from))} · ${esc2(tt('Pendientes de meses anteriores'))}</div><div class="muted">${esc2(tt('se resta en el cierre de {0}',mes(cur)))}</div></span><b>${esc2(ff(+e.amount))}</b></div>`;
  }).join('');
}
function tonyCierreSub(k){
  const ex=explainTony(k);if(!ex)return '';
  let s='';
  if(ex.carry>0.004&&ex.purchThis>0.004&&ex.carries[0])
    s=tt('Cuentas {0} − compras de este mes {1} − por cobrar Tony (compras de {2}) {3}',ff(ex.bills),ff(ex.purchThis),mes(ex.carries[0].from),ff(ex.carry));
  else if(ex.carry>0.004&&ex.carries[0])
    s=tt('Cuentas {0} − por cobrar Tony (compras de {1}) {2}',ff(ex.bills),mes(ex.carries[0].from),ff(ex.carry));
  if(s&&ex.xfer>0.004)s+=(typeof T==='function'?T(' − ya transferido {0}',ff(ex.xfer)):' − ya transferido '+ff(ex.xfer));
  return s;
}
function tonyText(k){
  const ex=explainTony(k);if(!ex||!(ex.carry>0.004||ex.letraNote))return '';
  const L=[];
  L.push(tt('Cuentas de Tony {0}',ff(ex.bills)));
  if(ex.purchThis>0.004)L.push(tt('− Compras de este mes {0}',ff(ex.purchThis)));
  (ex.carries||[]).forEach(c=>L.push(tt('− Por cobrar Tony (compras de {0}) {1}',mes(c.from),ff(c.a))));
  if(ex.xfer>0.004)L.push((typeof T==='function'?T('− Ya transferido a Tony'):'− Ya transferido a Tony')+' '+ff(ex.xfer));
  L.push(tt('Total a transferir {0}',ff(ex.due)));
  if(ex.letraNote)L.push(ex.letraNote);
  return L.join('\n');
}
function carlosText(k){
  const ex=explainCarlos(k);if(!ex||!ex.prev.length)return '';
  const L=[tt('Este mes')+' '+ff(ex.here)];
  ex.prev.forEach(p=>L.push(tt('Pendiente de {0}',mes(p.k))+' '+ff(p.a)));
  L.push(tt('Total (con meses anteriores)')+' '+ff(ex.tot));
  return L.join('\n');
}
function paintLines(o,title,tx){
  if(!o||!tx)return;
  if(title&&typeof o.h==='function')o.h(title);
  tx.split('\n').forEach(line=>{
    if(!line)return;
    const m=line.match(/^(.*?)(\$[0-9,]+\.\d{2})$/);
    if(m&&typeof o.row==='function')o.row(m[1].trim(),m[2]);
    else if(typeof o.note==='function')o.note(line);
    else if(typeof o.row==='function')o.row(line,'');
  });
}

if(typeof opsTodo==='function'){
  const prev=opsTodo;
  opsTodo=function(){
    const h=prev.apply(this,arguments);
    try{
      const t=document.createElement('template');t.innerHTML=h;
      const card=t.content.querySelector('#todocard');if(!card)return h;
      card.querySelectorAll('#v187note').forEach(x=>x.remove());
      const rows=creditRows(typeof S!=='undefined'?S.cur:'');
      if(rows){
        const cierre=[...card.querySelectorAll('div.muted')].find(x=>/Cierre|closing/i.test(x.textContent||''));
        if(cierre)cierre.insertAdjacentHTML('beforebegin',rows);
        else card.insertAdjacentHTML('beforeend',rows);
      }
      return t.innerHTML;
    }catch(e){return h}
  };
}
if(typeof cierreRows==='function'){
  const prev=cierreRows;
  cierreRows=function(k){
    const h=prev.apply(this,arguments);
    try{
      const t=document.createElement('template');t.innerHTML=h;
      const rows=[...t.content.querySelectorAll('.row')];
      const tonyRow=rows.find(r=>/Transferir a Tony|Transfer to Tony/i.test(r.textContent||''));
      const sub=tonyCierreSub(k);
      if(tonyRow&&sub){const mut=tonyRow.querySelector('.muted');if(mut)mut.textContent=sub}
      const carlosRow=rows.find(r=>/Carlos te debe|Carlos owes you/i.test(r.textContent||''));
      const line=carlosLine(explainCarlos(k));
      if(carlosRow&&line){
        const n=carlosRow.querySelector('.n')||carlosRow;
        const div=document.createElement('div');div.className='muted';div.id='v188carlosbrk';div.textContent=line;
        n.appendChild(div);
      }
      return t.innerHTML;
    }catch(e){return h}
  };
}

if(typeof msgShort==='function'){
  const prev=msgShort;
  msgShort=function(who,k){
    let s=prev.apply(this,arguments);
    try{
      if(who==='tony'){
        const tx=tonyText(k);if(tx){
          const L=s.split('\n'),i=L.findIndex(x=>/^TOTAL:/.test(x)||x===T('El detalle está en el PDF.'));
          if(i>=0)L.splice(i,0,'',tx,'');else L.push('',tx);
          s=L.join('\n').replace(/\n{3,}/g,'\n\n');
        }
      }else if(who==='carlos'){
        const ex=explainCarlos(k),tx=carlosText(k);
        if(tx){
          const L=s.split('\n'),i=L.findIndex(x=>/^TOTAL:\s*CARLOS\s+(LE TRANSFIERE A|TRANSFERS TO)\s+JOE/i.test(x));
          if(i>=0){
            L[i]=L[i].replace(/\$[\d,]+\.\d{2}\s*$/,ff(ex.tot));
            L.splice(i,0,'',tx,'');
          }else L.push('',tx);
          s=L.join('\n').replace(/\n{3,}/g,'\n\n');
        }
      }
    }catch(e){}
    return s;
  };
}

function hookSplit(){
  const pack=window._v175||window._v173;if(!pack)return;
  if(pack.buildTonySplit){
    const prev=pack.buildTonySplit;
    pack.buildTonySplit=function(k){
      const Splt=prev.apply(this,arguments);if(!Splt)return Splt;
      try{
        const ex=explainTony(k);if(!ex)return Splt;
        Splt.tonyPurch=ex.purchThis;Splt.carries=ex.carries;Splt.letraNote=ex.letraNote;Splt.due=ex.due;Splt.joeBills=ex.bills;
      }catch(e){}
      return Splt;
    };
    if(typeof buildTonySplit==='function')buildTonySplit=pack.buildTonySplit;
  }
  if(pack.drawTonySplit){
    const prev=pack.drawTonySplit;
    pack.drawTonySplit=function(o,R){
      const Splt=R&&R.tonySplit;
      if(Splt&&!(Splt.carries&&Splt.carries.length)&&R&&R.k){
        const ex=explainTony(R.k);if(ex){Splt.tonyPurch=ex.purchThis;Splt.carries=ex.carries;Splt.letraNote=ex.letraNote;Splt.due=ex.due}
      }
      const orig=o&&o.row;
      if(orig&&Splt){
        o.row=function(l,v,opt){
          try{
            const lab=String(l||'');
            if(Splt.carries&&Splt.carries.length&&!o._v188c && /Ya transferido|Already transferred/i.test(lab)){
              Splt.carries.forEach(c=>orig.call(this,tt('− Por cobrar Tony (compras de {0}) {1}',mes(c.from),'').replace(/\s+$/,''),'- '+ff(c.a),{muted:true}));
              o._v188c=1;
            }
          }catch(e){}
          const r=orig.apply(this,arguments);
          try{
            if(Splt.carries&&Splt.carries.length&&!o._v188c&&/parte de Tony en las compras|Tony's share of purchases/i.test(String(l||''))){
              Splt.carries.forEach(c=>orig.call(this,tt('− Por cobrar Tony (compras de {0}) {1}',mes(c.from),'').replace(/\s+$/,''),'- '+ff(c.a),{muted:true}));
              o._v188c=1;
            }
          }catch(e){}
          return r;
        };
      }
      const r=prev.apply(this,arguments);
      try{if(orig)o.row=orig;if(Splt&&Splt.letraNote&&o&&typeof o.note==='function')o.note(Splt.letraNote)}catch(e){}
      return r;
    };
    if(typeof drawTonySplit==='function')drawTonySplit=pack.drawTonySplit;
  }
  if(window._v173){
    if(pack.drawTonySplit)_v173.drawTonySplit=pack.drawTonySplit;
    if(pack.buildTonySplit)_v173.buildTonySplit=pack.buildTonySplit;
  }
}
hookSplit();

if(typeof pdfMine==='function'){
  const prev=pdfMine;
  pdfMine=function(D2,k){
    const r=prev.apply(this,arguments);
    try{
      paintLines(D2,tt('De dónde sale lo de Tony'),tonyText(k));
      paintLines(D2,tt('De dónde sale lo de Carlos'),carlosText(k));
    }catch(e){}
    return r;
  };
}
function wrapPdf(fn,who){
  if(typeof fn!=='function')return fn;
  return function(k){
    const R=typeof r3Data==='function'?r3Data(k,who==='tony'?'Tony':'Carlos'):null;
    if(!R||typeof rep3PDF!=='function')return fn.apply(this,arguments);
    return rep3PDF(R,o=>{
      if(typeof r3DetInto==='function')r3DetInto(o,R);
      try{
        if(who==='tony')paintLines(o,tt('De dónde sale lo de Tony'),tonyText(k));
        if(who==='carlos')paintLines(o,tt('De dónde sale lo de Carlos'),carlosText(k));
      }catch(e){}
    });
  };
}
if(typeof pdfTony==='function')pdfTony=wrapPdf(pdfTony,'tony');
if(typeof pdfCarlos==='function')pdfCarlos=wrapPdf(pdfCarlos,'carlos');

if(typeof rep==='function'){
  const prev=rep;
  rep=function(){
    const h=prev.apply(this,arguments);
    try{
      const k=typeof S!=='undefined'?S.cur:'';
      const tx=tonyText(k),cx=carlosText(k);
      if(!tx&&!cx)return h;
      const card=`<div class="card" id="v188rep"><h2>🧾 ${esc2(tt('De dónde sale lo de Tony'))}<span class="muted" style="font-size:13px">${esc2(mes(k))}</span></h2>
        ${tx?`<div id="v188tony" style="font-size:15px;line-height:1.5;margin:6px 0">${esc2(tx).replace(/\n/g,'<br>')}</div>`:''}
        ${cx?`<h3 style="margin:12px 0 4px;font-size:16px">${esc2(tt('De dónde sale lo de Carlos'))}</h3><div id="v188carlos" style="font-size:15px;line-height:1.5">${esc2(cx).replace(/\n/g,'<br>')}</div>`:''}
      </div>`;
      const i=h.indexOf('<div class="card" id="rescard">');
      if(i>=0){const end=h.indexOf('</div>',h.indexOf('</div>',i)+1);return h.slice(0,end+6)+card+h.slice(end+6)}
      const g=h.indexOf('<div class="card"');
      return g>=0?h.slice(0,g)+card+h.slice(g):h+card;
    }catch(e){return h}
  };
}

window._v188={creditEv,prevCarlos,explainTony,explainCarlos,tonyText,carlosText,letraNote,creditRows,tonyCierreSub,carlosLine};
})();
