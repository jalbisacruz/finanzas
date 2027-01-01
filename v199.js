
// v199 (Joe): «🏦 Balance financiero» en Reportes, como un estado de cuenta del banco.
// Solo se AGREGA: una tarjeta arriba de Reportes (5 bloques) y un PDF «Balance financiero».
// Las tarjetas y los PDF que ya existían (Mi resumen, Tony, Carlos) no cambian.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "Balance financiero":"Financial statement",
  "Balance":"Statement",
  "Año {0}":"Year {0}",
  "Todo":"All",
  "Todo el historial":"All history",
  "Resumen del mes y acumulado":"Month summary and cumulative",
  "Posición actual (foto de cierre)":"Current position (closing snapshot)",
  "Flujo neto":"Net cash flow",
  "% ahorrado":"% saved",
  "Activos (lo que tienes)":"Assets (what you have)",
  "Pasivos (lo que debes)":"Liabilities (what you owe)",
  "Total activos":"Total assets",
  "Total pasivos":"Total liabilities",
  "Balance neto real":"Real net balance",
  "Activos − pasivos":"Assets − liabilities",
  "Ahorros":"Savings",
  "Cuentas de Tony (pendiente)":"Tony's bills (pending)",
  "Cuentas de Carlos":"Carlos's bills",
  "Cuota pendiente":"Payment due",
  "Concepto":"Source",
  "Acum.":"Cumul.",
  "Sin datos.":"No data.",
  "vs {0}":"vs {0}",
  "Otros":"Other",
  "Saldos actuales ({0}), iguales a «Mi balance» de Hoy.":"Current balances ({0}), same as “My balance” on Today.",
  "Los ahorros (metas) se suman aquí; «Mi balance» de Hoy no los incluye ({0}).":"Savings (goals) are added here; “My balance” on Today does not include them ({0}).",
  "Compras compartidas: solo tu parte. Transferencias entre tus cuentas y pagos de tarjeta no cuentan como ingreso ni gasto.":"Shared purchases: only your share. Transfers between your accounts and card payments are not income or spending.",
  "Del más antiguo al más reciente. «Acum.» = neto sumado hasta ese mes.":"Oldest to newest. “Cumul.” = net added up to that month.",
  "Acumulado: {0} · meses hasta {1}":"Cumulative: {0} · months up to {1}",
  "Generado el {0}":"Generated on {0}"
});

const rr=n=>typeof r2==='function'?r2(n):Math.round((+n||0)*100)/100;
const tt=(k,...a)=>typeof T==='function'?T(k,...a):k;
const ff=n=>typeof f==='function'?f(n):((n<0?'−':'')+'$'+Math.abs(+n||0).toFixed(2));
const ee=s=>(typeof esc==='function'?esc(s):String(s??'')).replace(/\//g,'/<wbr>');
const dn=s=>typeof DN==='function'?DN(s):s;
const loc=()=>typeof LOC==='function'?LOC():'es-US';
const pctTxt=p=>p==null?'—':(p<0?'−':'')+Math.abs(p).toLocaleString(loc(),{minimumFractionDigits:1,maximumFractionDigits:1})+'%';
const pct0=p=>p==null?'—':Math.round(p)+'%';

let SCOPE='ytd'; // 'ytd' | 'all' (solo en memoria; no se guarda nada)

function scopeMonths(scope,cur){
  const ks=(typeof keys==='function'?keys():[]).filter(k=>k<=cur);
  return scope==='all'?ks:ks.filter(k=>k.slice(0,4)===cur.slice(0,4));
}
function scopeLabel(scope,cur){return scope==='all'?tt('Todo el historial'):tt('Año {0}',cur.slice(0,4))}
function addBy(dst,by){Object.entries(by||{}).forEach(([k,v])=>{dst[k]=rr((dst[k]||0)+(+v||0))})}
function catRows(monthBy,cumBy,mTot){
  const names=[...new Set([...Object.keys(monthBy||{}),...Object.keys(cumBy||{})])];
  return names.map(k=>({k,name:dn(k),month:rr((monthBy||{})[k]||0),cum:rr((cumBy||{})[k]||0)}))
    .filter(x=>Math.abs(x.month)>0.004||Math.abs(x.cum)>0.004)
    .map(x=>({...x,pct:mTot>0.004?x.month/mTot*100:null}))
    .sort((a,b)=>b.month-a.month||b.cum-a.cum||String(a.name).localeCompare(String(b.name)));
}

// Posición actual: mismas cifras que «Mi balance» de Hoy (calc del mes vivo)
function position(){
  const live=typeof L==='function'?L():null;
  let c=live?calc(live):{};
  const liveK=(typeof keys==='function'?keys().at(-1):'')||'';
  // v208: «Por cobrar Carlos» incluye lo pendiente de meses anteriores (misma fuente que Mi balance y Por hacer)
  if(live&&typeof window!=='undefined'&&window._v208){
    const Lg=_v208.pendingLedger('carlos',liveK);
    if(Lg&&Lg.prev.length){const add=rr(Lg.tot-Lg.here);c={...c,carlosDue:Lg.tot,money:rr((+c.money||0)+add),bal:rr((+c.bal||0)+add)}}
  }
  const A=[],P=[];
  A.push({k:'deb',label:tt('Débito, efectivo y cheques'),v:rr(c.inc)});
  let sav=0;
  ((typeof S!=='undefined'&&S.goals)||[]).forEach(g=>{const b=rr(g&&g.bal);if(Math.abs(b)>0.004){sav=rr(sav+b);A.push({k:'sav',label:tt('Ahorros')+' · '+String(g.name||''),v:b})}});
  if(+c.tonyRecv>0.004)A.push({k:'tony',label:tt('Por cobrar Tony'),v:rr(c.tonyRecv)});
  if(+c.carlosDue>0.004)A.push({k:'carlos',label:tt('Por cobrar Carlos'),v:rr(c.carlosDue)});
  ((live&&live.cards)||[]).forEach(x=>{const v=rr(x.amount);if(Math.abs(v)>0.004)P.push({k:'card',label:'💳 '+dn(x.name),v})});
  const tO=c.tonyOwe!=null?+c.tonyOwe:+c.tonyDue||0;
  if(tO>0.004)P.push({k:'tony',label:tt('Cuentas de Tony (pendiente)'),v:rr(tO)});
  if(+c.joeOwesCarlos>0.004)P.push({k:'carlos',label:tt('Cuentas de Carlos'),v:rr(c.joeOwesCarlos)});
  (c.loanBy||[]).forEach(x=>{if(+x.amt>0.004)P.push({k:'loan',label:'🏦 '+x.name+' · '+tt('Cuota pendiente'),v:rr(x.amt)})});
  if(+c.held>0.004)P.push({k:'held',label:tt('Dinero de terceros'),v:rr(c.held)});
  // Si alguna línea de «Mi balance» no está desglosada aquí, sale como «Otros» para cuadrar al centavo.
  const aSum=rr(A.filter(x=>x.k!=='sav').reduce((s,x)=>s+x.v,0)),pSum=rr(P.reduce((s,x)=>s+x.v,0));
  const aDiff=rr((+c.money||0)-aSum),pDiff=rr((+c.debt||0)-pSum);
  if(Math.abs(aDiff)>0.004)A.push({k:'otros',label:tt('Otros'),v:aDiff});
  if(Math.abs(pDiff)>0.004)P.push({k:'otros',label:tt('Otros'),v:pDiff});
  const assets=rr(A.reduce((s,x)=>s+x.v,0)),liab=rr(P.reduce((s,x)=>s+x.v,0));
  return {liveK,assets:A,liab:P,assetsTotal:assets,liabTotal:liab,net:rr(assets-liab),savings:sav,hoyBal:rr(c.bal)};
}

function data(scope){
  scope=scope||SCOPE;
  const cur=S.cur,m=S.months[cur];
  const ks=scopeMonths(scope,cur);
  const er=m?earned(m):{by:{},total:0},sp=m?spent(m):{by:{},total:0};
  const inc=rr(er.total),exp=rr(sp.total),net=rr(inc-exp);
  const cumI={},cumS={};let cI=0,cS=0,run=0;
  const evo=ks.map(k=>{const mm=S.months[k],e=earned(mm),s=spent(mm);addBy(cumI,e.by);addBy(cumS,s.by);
    const i=rr(e.total),g=rr(s.total),n=rr(i-g);cI=rr(cI+i);cS=rr(cS+g);run=rr(run+n);
    return {k,label:lbl(k),inc:i,exp:g,net:n,cum:run}});
  const cNet=rr(cI-cS);
  const all=(typeof keys==='function'?keys():[]),ix=all.indexOf(cur),pk=ix>0?all[ix-1]:null;
  let prev=null;
  if(pk&&S.months[pk]){const pi=rr(earned(S.months[pk]).total),pg=rr(spent(S.months[pk]).total);prev={k:pk,label:lbl(pk),inc:pi,exp:pg,net:rr(pi-pg)}}
  return {scope,cur,label:lbl(cur),scopeLabel:scopeLabel(scope,cur),months:ks,
    month:{inc,exp,net,pct:inc>0.004?net/inc*100:null},
    cum:{inc:cI,exp:cS,net:cNet,pct:cI>0.004?cNet/cI*100:null},
    prev,pos:position(),
    incRows:catRows(er.by,cumI,inc),expRows:catRows(sp.by,cumS,exp),evo};
}

function delta(cur,old,kind){
  const d=rr(cur-old);if(Math.abs(d)<0.005)return '<span class="v199d">= '+ff(0)+'</span>';
  const good=kind==='exp'?d<0:d>0;
  return '<span class="v199d '+(good?'pos':'neg')+'">'+(d>0?'+':'−')+ff(Math.abs(d)).replace('−','')+'</span>';
}
function vsPrev(pv,a,b,kind){return pv?'<div class="muted v199s">'+ee(tt('vs {0}',pv.label))+' '+delta(a,b,kind)+'</div>':''}
function sumTable(D){
  const M0=D.month,C=D.cum,pv=D.prev;
  return '<table class="v199t" id="v199sum"><thead><tr><th></th><th class="num">'+ee(tt('Este mes'))+'</th><th class="num">'+ee(tt('Acumulado'))+'</th></tr></thead><tbody>'
   +'<tr><td>'+ee(tt('Ingresos'))+vsPrev(pv,M0.inc,pv&&pv.inc,'inc')+'</td><td class="num pos">'+ff(M0.inc)+'</td><td class="num">'+ff(C.inc)+'</td></tr>'
   +'<tr><td>'+ee(tt('Gastos'))+vsPrev(pv,M0.exp,pv&&pv.exp,'exp')+'</td><td class="num">'+ff(M0.exp)+'</td><td class="num">'+ff(C.exp)+'</td></tr>'
   +'<tr class="v199b"><td>'+ee(tt('Flujo neto'))+vsPrev(pv,M0.net,pv&&pv.net,'net')+'</td><td class="num '+(M0.net<0?'neg':'pos')+'">'+ff(M0.net)+'</td><td class="num '+(C.net<0?'neg':'pos')+'">'+ff(C.net)+'</td></tr>'
   +'<tr><td>'+ee(tt('% ahorrado'))+'</td><td class="num">'+pctTxt(M0.pct)+'</td><td class="num">'+pctTxt(C.pct)+'</td></tr>'
   +'</tbody></table>';
}
function posNote(P){return tt('Saldos actuales ({0}), iguales a «Mi balance» de Hoy.',lbl(P.liveK))+(P.savings>0.004?' '+tt('Los ahorros (metas) se suman aquí; «Mi balance» de Hoy no los incluye ({0}).',ff(P.hoyBal)):'')}
function posTable(D){
  const P=D.pos,ln=(x,cls)=>'<tr><td>'+ee(x.label)+'</td><td class="num '+(cls||'')+'">'+ff(x.v)+'</td></tr>';
  return '<table class="v199t" id="v199pos"><tbody>'
   +'<tr class="v199g"><td colspan="2">'+ee(tt('Activos (lo que tienes)'))+'</td></tr>'+P.assets.map(x=>ln(x,'pos')).join('')
   +'<tr class="v199b"><td>'+ee(tt('Total activos'))+'</td><td class="num">'+ff(P.assetsTotal)+'</td></tr>'
   +'<tr class="v199g"><td colspan="2">'+ee(tt('Pasivos (lo que debes)'))+'</td></tr>'+(P.liab.map(x=>ln(x)).join('')||'<tr><td class="muted">'+ee(tt('Sin datos.'))+'</td><td></td></tr>')
   +'<tr class="v199b"><td>'+ee(tt('Total pasivos'))+'</td><td class="num">'+ff(P.liabTotal)+'</td></tr>'
   +'<tr class="v199tot"><td>'+ee(tt('Balance neto real'))+'<div class="muted v199s">'+ee(tt('Activos − pasivos'))+'</div></td><td class="num '+(P.net<0?'neg':'pos')+'">'+ff(P.net)+'</td></tr>'
   +'</tbody></table><div class="muted v199n">'+ee(posNote(P))+'</div>';
}
function catTable(rows,first,id,tot,cls){
  return '<table class="v199t v199c" id="'+id+'"><thead><tr><th>'+ee(first)+'</th><th class="num">'+ee(tt('Mes'))+'</th><th class="num">%</th><th class="num">'+ee(tt('Acum.'))+'</th></tr></thead><tbody>'
   +(rows.map(x=>'<tr><td>'+ee(x.name)+'</td><td class="num '+(cls||'')+'">'+ff(x.month)+'</td><td class="num muted">'+pct0(x.pct)+'</td><td class="num">'+ff(x.cum)+'</td></tr>').join('')||'<tr><td class="muted" colspan="4">'+ee(tt('Sin datos.'))+'</td></tr>')
   +'<tr class="v199b"><td>'+ee(tt('Total'))+'</td><td class="num">'+ff(tot.month)+'</td><td class="num muted">'+(tot.month>0.004?'100%':'—')+'</td><td class="num">'+ff(tot.cum)+'</td></tr></tbody></table>';
}
function evoTable(D){
  return '<table class="v199t v199e" id="v199evo"><thead><tr><th>'+ee(tt('Mes'))+'</th><th class="num">'+ee(tt('Ingresos'))+'</th><th class="num">'+ee(tt('Gastos'))+'</th><th class="num">'+ee(tt('Neto'))+'</th><th class="num">'+ee(tt('Acum.'))+'</th></tr></thead><tbody>'
   +(D.evo.map(x=>'<tr'+(x.k===D.cur?' class="v199cur"':'')+'><td>'+ee(x.label)+'</td><td class="num">'+ff(x.inc)+'</td><td class="num">'+ff(x.exp)+'</td><td class="num '+(x.net<0?'neg':'')+'">'+ff(x.net)+'</td><td class="num">'+ff(x.cum)+'</td></tr>').join('')||'<tr><td class="muted" colspan="5">'+ee(tt('Sin datos.'))+'</td></tr>')
   +'</tbody></table><div class="muted v199n">'+ee(tt('Del más antiguo al más reciente. «Acum.» = neto sumado hasta ese mes.'))+'</div>';
}
function card(){
  if(typeof S==='undefined'||!S.months||!S.months[S.cur])return '';
  const D=data(SCOPE),yr=S.cur.slice(0,4);
  const h=(n,t)=>'<div class="v199h" id="v199h'+n+'"><span>'+n+'</span>'+ee(t)+'</div>';
  return '<div class="card" id="v199bal">'
   +'<h2>🏦 '+ee(tt('Balance financiero'))+'<span class="v199hv '+(D.pos.net<0?'neg':'pos')+'">'+ff(D.pos.net)+'</span></h2>'
   +'<div class="v199top"><span class="muted">'+ee(D.label)+'</span>'
   +'<span class="v199seg" role="group"><button type="button" id="v199ytd" class="'+(SCOPE==='ytd'?'on':'')+'" onclick="v199Scope(\'ytd\')">'+ee(tt('Año {0}',yr))+'</button><button type="button" id="v199all" class="'+(SCOPE==='all'?'on':'')+'" onclick="v199Scope(\'all\')">'+ee(tt('Todo'))+'</button></span>'
   +'<button type="button" class="sec v199pdf" id="v199pdf" onclick="pdfAbrir(\'balance\')">📄 '+ee(tt('PDF'))+'</button></div>'
   +'<div class="muted v199n">'+ee(tt('Acumulado: {0} · meses hasta {1}',D.scopeLabel,D.label))+'</div>'
   +h(1,tt('Resumen del mes y acumulado'))+sumTable(D)
   +h(2,tt('Posición actual (foto de cierre)'))+posTable(D)
   +h(3,tt('Ingresos por concepto'))+catTable(D.incRows,tt('Concepto'),'v199inc',{month:D.month.inc,cum:D.cum.inc},'pos')
   +h(4,tt('Gastos por categoría'))+catTable(D.expRows,tt('Categoría'),'v199exp',{month:D.month.exp,cum:D.cum.exp})
   +h(5,tt('Evolución mes a mes'))+evoTable(D)
   +'<div class="muted v199n">'+ee(tt('Compras compartidas: solo tu parte. Transferencias entre tus cuentas y pagos de tarjeta no cuentan como ingreso ni gasto.'))+'</div>'
   +'</div>';
}
window.v199Scope=function(s){SCOPE=s==='all'?'all':'ytd';render()};

if(typeof rep==='function'){const prev=rep;rep=function(){let h=prev.apply(this,arguments);try{h=card()+h}catch(e){console.error('v199',e)}return h}}

if(typeof V114SC==='object'&&V114SC&&Array.isArray(V114SC.rep)&&!V114SC.rep.some(x=>x&&x[2]==="pdfAbrir('balance')"))
  V114SC.rep.push(['🏦','Balance',"pdfAbrir('balance')"]);

// La tarjeta empieza abierta (las demás siguen cerradas como siempre); si Joe la pliega, se respeta.
if(typeof render==='function'){const _r=render;render=function(){const r=_r.apply(this,arguments);try{
  const c=document.getElementById('v199bal');
  if(c&&typeof tab!=='undefined'&&tab==='rep'){let nc=null;try{nc=typeof navCol==='object'&&navCol?navCol:null}catch(e){}
    if(!nc){try{nc=JSON.parse(localStorage.getItem('finanzas-collapsed')||'{}')}catch(e){nc={}}}
    if(window.V114_LEGACY_OPEN&&!('rep:v199bal' in nc))c.classList.remove('col')}
}catch(e){}return r}}

// ---------- PDF ----------
function pdfBalance(scope){
  const D=data(scope),gen=new Date().toLocaleDateString(loc(),{day:'numeric',month:'short',year:'numeric'});
  const o=R3Doc(tt('Balance financiero')+' · '+D.label,tt('Acumulado: {0} · meses hasta {1}',D.scopeLabel,D.label)+' · '+tt('Generado el {0}',gen));
  const d=o.d,X=o.X,R=o.R;
  const kpis=[[tt('Ingresos'),D.month.inc],[tt('Gastos'),D.month.exp],[tt('Flujo neto'),D.month.net],[tt('Acumulado'),D.cum.net],[tt('Balance neto real'),D.pos.net]];
  const w=(R-X)/kpis.length;
  d.setFillColor(248,250,252);d.setDrawColor(203,213,225);d.setLineWidth(0.8);d.roundedRect(X,o.y-12,R-X,46,6,6,'FD');
  kpis.forEach(([lab,v],i)=>{const cx=X+w*i+w/2;d.setFont('helvetica','normal');d.setFontSize(8);d.setTextColor(71,85,105);d.text(lab,cx,o.y+2,{align:'center'});
    d.setFont('helvetica','bold');d.setFontSize(11);d.setTextColor(...(v<-0.004?[185,28,28]:i>=3?[30,58,138]:[15,23,42]));d.text(ff(v).replace('−','-'),cx,o.y+20,{align:'center'});
    if(i){d.setDrawColor(226,232,240);d.line(X+w*i,o.y-6,X+w*i,o.y+28)}});
  d.setTextColor(15,23,42);o.y+=50;
  const H=(n,t)=>o.h(n+'. '+t);
  const pv=D.prev,dl=(a,b)=>{if(!pv)return '';const x=rr(a-b);return (x>0.004?'+':x<-0.004?'-':'')+ff(Math.abs(x)).replace('−','')};
  H(1,tt('Resumen del mes y acumulado'));
  const cols1=['',tt('Este mes'),tt('Acumulado')].concat(pv?[tt('vs {0}',pv.label)]:[]);
  const rows1=[
    [tt('Ingresos'),ff(D.month.inc),ff(D.cum.inc)].concat(pv?[dl(D.month.inc,pv.inc)]:[]),
    [tt('Gastos'),ff(D.month.exp),ff(D.cum.exp)].concat(pv?[dl(D.month.exp,pv.exp)]:[]),
    [tt('% ahorrado'),pctTxt(D.month.pct),pctTxt(D.cum.pct)].concat(pv?['']:[])];
  o.table(cols1,rows1,{ws:pv?[176,110,110,120]:[216,150,150],
    tot:[tt('Flujo neto'),ff(D.month.net),ff(D.cum.net)].concat(pv?[dl(D.month.net,pv.net)]:[])});
  H(2,tt('Posición actual (foto de cierre)'));
  const P=D.pos;
  o.table([tt('Activos (lo que tienes)'),''],P.assets.map(x=>[x.label,ff(x.v)]),{ws:[396,120],tot:[tt('Total activos'),ff(P.assetsTotal)]});
  o.table([tt('Pasivos (lo que debes)'),''],P.liab.length?P.liab.map(x=>[x.label,ff(x.v)]):[[tt('Sin datos.'),'']],{ws:[396,120],tot:[tt('Total pasivos'),ff(P.liabTotal)]});
  o.table(['',''],[],{ws:[396,120],tot:[tt('Balance neto real')+' ('+tt('Activos − pasivos')+')',ff(P.net)]});
  o.note(posNote(P));
  const ctab=(rows,first,tot)=>o.table([first,tt('Este mes'),'% ',tt('Acumulado')].map(s=>s.trim()),rows.map(x=>[x.name,ff(x.month),x.pct==null?'-':Math.round(x.pct)+'%',ff(x.cum)]),
    {ws:[246,100,60,110],tot:[tt('Total'),ff(tot.month),tot.month>0.004?'100%':'-',ff(tot.cum)]});
  H(3,tt('Ingresos por concepto'));
  if(!D.incRows.length)o.note(tt('Sin datos.'));
  ctab(D.incRows,tt('Concepto'),{month:D.month.inc,cum:D.cum.inc});
  H(4,tt('Gastos por categoría'));
  if(!D.expRows.length)o.note(tt('Sin datos.'));
  ctab(D.expRows,tt('Categoría'),{month:D.month.exp,cum:D.cum.exp});
  o.note(tt('Compras compartidas: solo tu parte. Transferencias entre tus cuentas y pagos de tarjeta no cuentan como ingreso ni gasto.'));
  H(5,tt('Evolución mes a mes'));
  o.table([tt('Mes'),tt('Ingresos'),tt('Gastos'),tt('Neto'),tt('Acum.')],D.evo.map(x=>[x.label+(x.k===D.cur?' *':''),ff(x.inc),ff(x.exp),ff(x.net),ff(x.cum)]),
    {ws:[136,95,95,95,95],tot:[tt('Total'),ff(D.cum.inc),ff(D.cum.exp),ff(D.cum.net),ff(D.cum.net)]});
  o.note(tt('Del más antiguo al más reciente. «Acum.» = neto sumado hasta ese mes.'));
  const doc=o.out();
  // marca de agua SOLO para capturas de prueba (nunca en producción)
  if(window.V199_WM){const p=doc.getNumberOfPages();for(let i=1;i<=p;i++){doc.setPage(i);doc.setFont('helvetica','bold');doc.setFontSize(46);
    try{if(doc.setGState&&doc.GState){doc.saveGraphicsState();doc.setGState(new doc.GState({opacity:0.18}))}}catch(e){}
    doc.setTextColor(220,38,38);doc.text('DATOS DE EJEMPLO',306,430,{align:'center',angle:35});
    try{doc.restoreGraphicsState&&doc.restoreGraphicsState()}catch(e){}
    doc.setTextColor(15,23,42)}}
  return doc;
}
window.pdfBalance=pdfBalance;

if(typeof makePDF==='function'){const _m=makePDF;makePDF=async function(kind,k){
  if(kind!=='balance')return _m.apply(this,arguments);
  if(typeof loadPDF==='function')await loadPDF();
  const doc=pdfBalance(SCOPE),na=s=>typeof noAcc==='function'?noAcc(s):s;
  const mon=na(lbl(S.cur)).replace(/\s+/g,'-'),st=typeof pdfStamp==='function'?'-'+pdfStamp():'';
  return new File([doc.output('blob')],na(tt('Balance financiero')).replace(/\s+/g,'-')+'-'+mon+st+'.pdf',{type:'application/pdf'})}}

document.head.insertAdjacentHTML('beforeend','<style>'
+'#v199bal{overflow:hidden}'
+'#v199bal>h2{align-items:center}'
+'#v199bal .v199hv{font-weight:800;font-size:18px;margin-left:auto}'
+'#v199bal .v199hv.pos{color:#16a34a}#v199bal .v199hv.neg{color:#dc2626}'
+'#v199bal .v199top{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:2px 0 4px}'
+'#v199bal .v199top>.muted{flex:1 1 auto;font-weight:600}'
+'#v199bal .v199seg{display:inline-flex;background:#e2e8f0;border-radius:18px;padding:2px}'
+'#v199bal .v199seg button{min-height:32px;padding:2px 12px;border-radius:16px;background:transparent;color:#0f172a;font-size:13px;font-weight:600}'
+'#v199bal .v199seg button.on{background:#2563eb;color:#fff}'
+'#v199bal .v199pdf{min-height:34px;padding:2px 12px;font-size:13px}'
+'#v199bal .v199h{display:flex;align-items:center;gap:8px;margin:14px 0 4px;font-weight:700;font-size:14px;color:#1e3a8a}'
+'#v199bal .v199h span{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:10px;background:#1e3a8a;color:#fff;font-size:12px}'
+'#v199bal table.v199t{width:100%;border-collapse:collapse;table-layout:fixed;font-size:13px}'
+'#v199bal .v199t th{font-size:11px;color:#64748b;font-weight:700;text-align:left;padding:4px 3px;border-bottom:1px solid #cbd5e1;text-transform:uppercase;letter-spacing:.02em}'
+'#v199bal .v199t td{padding:5px 3px;border-bottom:1px solid #f1f5f9;vertical-align:top;overflow-wrap:break-word}'
+'#v199bal .v199t .num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums;overflow-wrap:normal}'
+'#v199bal .v199t th.num{text-align:right}'
+'#v199bal .v199c th:first-child,#v199bal .v199c td:first-child{width:40%}'
+'#v199bal .v199c th:nth-child(3),#v199bal .v199c td:nth-child(3){width:13%}'
+'#v199bal .v199e{font-size:12px}'
+'#v199bal .v199e th:first-child,#v199bal .v199e td:first-child{width:22%}'
+'#v199bal .v199b td{font-weight:700;background:#f1f5f9;border-top:1px solid #cbd5e1}'
+'#v199bal .v199tot td{font-weight:800;background:#eff6ff;border-top:2px solid #1e3a8a;font-size:14px}'
+'#v199bal .v199g td{font-weight:700;color:#475569;font-size:11.5px;text-transform:uppercase;letter-spacing:.03em;padding-top:8px;border-bottom:0}'
+'#v199bal tr.v199cur td{background:#eff6ff;font-weight:600}'
+'#v199bal .pos{color:#16a34a}#v199bal .neg{color:#dc2626}'
+'#v199bal .v199s{font-size:11px;font-weight:400;margin-top:1px}'
+'#v199bal .v199d{font-weight:600}'
+'#v199bal .v199n{font-size:11.5px;margin-top:4px}'
+'</style>');

window._v199={data,position,scopeMonths,card,pdfBalance,get scope(){return SCOPE},set scope(s){SCOPE=s==='all'?'all':'ytd'}};
})();

