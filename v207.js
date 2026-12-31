// v207 (Joe): cuando el calendario todavía no tiene completo el período de un cheque, ya no se estima con el
// último cheque/depósito. Se conservan los turnos reales de los días ya programados y los días que faltan se rellenan
// repitiendo la última semana programada de ese trabajo (sáb–vie en Walmart, jue–mié en YoWash). Luego se calcula con la
// fórmula normal (almuerzo, extra por semana, impuestos, W+, OnePay). Solo si el trabajo no tiene ningún turno en el
// calendario se usa el respaldo anterior (último cheque / último depósito).
// Etiqueta: «según calendario + última semana repetida · X h».
// Se engancha en v197 (estPay), así que vale en Plan del mes, Disponible proyectado, Saldo en los próximos cobros,
// Cheques por confirmar y el estimado del cheque pendiente.
(function(){
if(!window._v197||!window._v176||typeof EN!=='object'||!EN)return;
Object.assign(EN,{
  "según calendario + última semana repetida · {0} h":"from calendar + last scheduled week repeated · {0} h",
  "según calendario + última semana repetida · {0} h (menos OnePay {1})":"from calendar + last scheduled week repeated · {0} h (minus OnePay {1})"
});
const W=window._v176,V=window._v197,CAL_K='finanzas-cal-cache';
const rr=x=>Math.round(((+x||0)+1e-9)*100)/100;
const tt=(k,...a)=>typeof T==='function'?T(k,...a):k.replace(/\{(\d+)\}/g,(_,i)=>a[i]??'');
const ff=v=>typeof f==='function'?f(v):'$'+rr(v).toFixed(2);
const addDays=(d,n)=>{const x=new Date(d+'T12:00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)};
const dow=d=>new Date(d+'T12:00:00Z').getUTCDay();
const diff=(a,b)=>Math.round((new Date(b+'T12:00:00Z')-new Date(a+'T12:00:00Z'))/864e5);
const nyToday=()=>{try{return new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date())}catch(e){return typeof today==='function'?today():new Date().toISOString().slice(0,10)}};
const calCache=()=>{try{return JSON.parse(localStorage.getItem(CAL_K)||'null')||{items:[],at:0,ranges:[]}}catch(e){return {items:[],at:0,ranges:[]}}};
const fmtH=h=>{const v=Math.round((+h||0)*10)/10;return Number.isInteger(v)?String(v):v.toFixed(1)};
const weekOf=(job,d)=>job==='wm'?addDays(d,-((dow(d)-6+7)%7)):addDays(d,-((dow(d)-4+7)%7));
const paidMin=x=>V.paidMin(x);
const payItems=L=>typeof W.payItems==='function'?W.payItems(L):(L||[]);

function epFor(payday){
  if(!payday)return 0;
  try{return rr(W.epIn(addDays(payday,-14),payday))}catch(e){}
  if(typeof epCycleSum==='function')return rr(epCycleSum(payday));
  return 0;
}

// Última semana programada del trabajo: la semana (alineada a su semana de trabajo) más reciente que tiene turnos
// y que ya está programada hasta el final (o hasta 2 días antes del final, p. ej. mar/mié libres en YoWash).
// Si ninguna semana cumple eso, se usa la más reciente con turnos.
function lastWeek(job,jobItems,K){
  const weeks=[...new Set(jobItems.map(x=>weekOf(job,x.day)))].sort();
  if(!weeks.length)return null;
  for(let i=weeks.length-1;i>=0;i--){if(K>=addDays(weeks[i],4))return weeks[i]}
  return weeks[weeks.length-1];
}

function fill(job,payday,opts,cal){
  opts=opts||{};
  if(!payday||(job!=='wm'&&job!=='yw'))return null;
  const {pa,pb}=V.periodOf(job,payday),C=calCache(),items=(C.items||[]).filter(x=>x&&x.day);
  const jobItems=payItems(items.filter(x=>x.job===job));
  if(!jobItems.length)return null;                       // sin turnos de ese trabajo → respaldo anterior
  let latestAny='',latestJob='';
  items.forEach(x=>{if(x.day>latestAny)latestAny=x.day});
  jobItems.forEach(x=>{if(x.day>latestJob)latestJob=x.day});
  // Hasta qué día está programado el calendario (igual criterio que isComplete de v197: 2 días de margen por días libres)
  // Por trabajo: un día libre de este trabajo no deja evento, así que los eventos del otro trabajo no cuentan como «programado».
  const K=latestAny>=pb?pb:(latestJob>=addDays(pb,-2)?pb:latestJob);
  if(K>=pb)return null;                                  // el período ya está cubierto; si aun así no es «completo», respaldo anterior
  const tw=lastWeek(job,jobItems,K);
  if(!tw)return null;
  const real=payItems(items.filter(x=>x.job===job&&x.day>=pa&&x.day<=pb&&x.day<=K));
  const filled=[];
  for(let d=addDays(K,1)>pa?addDays(K,1):pa;d<=pb;d=addDays(d,1)){
    const src=addDays(tw,diff(weekOf(job,d),d));
    jobItems.filter(x=>x.day===src).forEach(x=>filled.push({...x,day:d,rep:1}));
  }
  const sh=payItems(real.concat(filled));
  const h=rr(sh.reduce((t,x)=>t+paidMin(x)/60,0));
  if(!(h>0))return null;
  const base={job,d:payday,h,src:'repeat',est:true,partial:true,repWeek:tw,knownTo:K,pa,pb};
  const hLbl=fmtH(h);
  if(job==='yw'){
    const gross=W.ywGross(h,pa),net=W.ywNet(gross);
    return {...base,a:rr(net),gross,label:tt('según calendario + última semana repetida · {0} h',hLbl)};
  }
  const P=W.PAY(),w1End=addDays(pa,6),w2Start=addDays(pa,7);
  const h1=sh.filter(x=>x.day<=w1End).reduce((t,x)=>t+paidMin(x)/60,0);
  const h2=sh.filter(x=>x.day>=w2Start).reduce((t,x)=>t+paidMin(x)/60,0);
  const g=rr(W.wmG(h1)+W.wmG(h2)),tx=W.wmTax(g),dd=rr(g*(+P.wmSavePct||0)/100+(+P.wmMbr||0));
  const tot=rr(Math.max(0,g-tx-dd)),ep=epFor(payday),bank=rr(Math.max(0,tot-ep));
  const label=ep>0.004?tt('según calendario + última semana repetida · {0} h (menos OnePay {1})',hLbl,ff(ep)):tt('según calendario + última semana repetida · {0} h',hLbl);
  return {...base,a:bank,gross:tot,rawGross:g,tax:tx,ded:dd,ep,cy:ep,h1:rr(h1),h2:rr(h2),label};
}

window._v207={fill,lastWeek,weekOf};
})();
