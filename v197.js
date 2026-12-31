// v197 (Joe): estimador compartido de próximos salarios (estPay) a partir de los turnos del calendario
// y las tarifas de cada compañía. Prioridad:
//   1) Ya depositado (monto real)
//   2) Monto que pusiste manualmente para ese cheque
//   3) Turnos del calendario (v176) cuando el período de pago está completo (maneja días libres, p. ej. mar/mié en YoWash)
//   4) Respaldo (último cheque ajustado por tarifa v194 / último depósito de Walmart), avisando si el calendario está incompleto.
// Se conecta en: Plan del mes (Ingresos esperados + desglose), Disponible proyectado, Saldo en los próximos cobros (v192,
// corrigiendo además el caso de YoWash «Pendiente» con monto 0), y Cheques por confirmar (v147, sugerencia editable).
// También refresca el calendario en segundo plano al abrir la app si ya hay permiso activo en esta sesión (sin popup).
(function(){
if(typeof EN!=='object'||!EN||!window._v176)return;
Object.assign(EN,{
  "Ya depositado":"Already deposited",
  "monto que pusiste":"amount you entered",
  "monto que pusiste ({0}) menos OnePay ({1})":"amount you entered ({0}) minus OnePay ({1})",
  "según calendario · {0} h":"from calendar · {0} h",
  "según calendario · {0} h (menos OnePay {1})":"from calendar · {0} h (minus OnePay {1})",
  "estimado: último cheque ({0})":"estimated: last check ({0})",
  "estimado: último cheque ({0}) ajustado a ${1}/h":"estimated: last check ({0}) adjusted to ${1}/h",
  "estimado: tu estimado de Walmart ({0})":"estimated: your Walmart estimate ({0})",
  "estimado: tu estimado de Walmart ({0}) menos OnePay ({1})":"estimated: your Walmart estimate ({0}) minus OnePay ({1})",
  "estimado: último depósito de Walmart ({0})":"estimated: last Walmart deposit ({0})",
  "estimado: último depósito de Walmart ({0}) menos OnePay ({1})":"estimated: last Walmart deposit ({0}) minus OnePay ({1})",
  "calendario incompleto":"incomplete calendar",
  "Incluye {0}":"Includes {0}"
});

const W=window._v176;
const CAL_K='finanzas-cal-cache',TOK_K='finanzas-cal-tok';
const rr=x=>Math.round(((+x||0)+1e-9)*100)/100;
const tt=(k,...a)=>typeof T==='function'?T(k,...a):k.replace(/\{(\d+)\}/g,(_,i)=>a[i]??'');
const ff=v=>typeof f==='function'?f(v):'$'+rr(v).toFixed(2);
const addDays=(d,n)=>{const x=new Date(d+'T12:00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)};
const nyToday=()=>{try{return new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date())}catch(e){return typeof today==='function'?today():new Date().toISOString().slice(0,10)}};
const calCache=()=>{try{return JSON.parse(localStorage.getItem(CAL_K)||'null')||{items:[],at:0,ranges:[]}}catch(e){return {items:[],at:0,ranges:[]}}};
const fmtH=h=>{const v=Math.round((+h||0)*10)/10;return Number.isInteger(v)?String(v):v.toFixed(1)};

function paidMin(x){
  if(x.hol)return (+x.ph||0)*60;   // v198: feriado pagado de YoWash (día completo)
  const P=W.PAY(),m=(x.e||0)-(x.s||0);
  // v197 (Joe / OneWalmart): almuerzo sin pago de 1 h en turnos de Walmart de 6 h o más (>= 6 h)
  return x.job==='wm'&&m>=P.lunchOver*60?m-P.lunch:m;
}

function periodOf(job,payday){
  return job==='wm'
    ?{pa:addDays(payday,-19),pb:addDays(payday,-6)}
    :{pa:addDays(payday,-14),pb:addDays(payday,-8)};
}

function epFor(payday){
  if(!payday)return 0;
  try{return rr(W.epIn(addDays(payday,-14),payday))}catch(e){}
  if(typeof epCycleSum==='function')return rr(epCycleSum(payday));
  return 0;
}

function isComplete(job,pa,pb,C,sh,now){
  const items=(C&&C.items)||[],ranges=(C&&C.ranges)||[];
  const cov=ranges.some(([x,y])=>x<=pa&&y>=pb);
  if(!cov||!sh.length)return {ok:false,partial:false};
  const t=now||nyToday();
  if(pb<=t)return {ok:true,partial:false};
  let latestAny='',latestJob='';
  for(let i=0;i<items.length;i++){const d=items[i]&&items[i].day;if(d&&d>latestAny)latestAny=d}
  for(let i=0;i<sh.length;i++){const d=sh[i]&&sh[i].day;if(d&&d>latestJob)latestJob=d}
  // Completo si ya hay turnos hasta/después del cierre del período, o si el último turno del trabajo está dentro de los 2 días previos al cierre (p. ej. lunes en semana jue–mié cuando mar/mié son libres)
  if(latestAny>=pb||latestJob>=addDays(pb,-2))return {ok:true,partial:false};
  return {ok:false,partial:true};
}

function calCheck(job,payday,now){
  const {pa,pb}=periodOf(job,payday),C=calCache(),items=C.items||[];
  const inP=items.filter(x=>x&&x.job===job&&x.day>=pa&&x.day<=pb);
  const sh=typeof W.payItems==='function'?W.payItems(inP):inP;   // v198: suma feriados pagados (sin duplicar si hay turno ese día)
  const h=sh.reduce((t,x)=>t+paidMin(x)/60,0);
  const st=isComplete(job,pa,pb,C,sh,now);
  if(!st.ok)return {ok:false,partial:st.partial,h:rr(h),pa,pb};
  if(job==='yw'){
    const gross=W.ywGross(h,pa),net=W.ywNet(gross);
    return {ok:true,partial:false,h:rr(h),gross,a:net,pa,pb};
  }
  const P=W.PAY(),w1End=addDays(pa,6),w2Start=addDays(pa,7);
  const h1=sh.filter(x=>x.day<=w1End).reduce((t,x)=>t+paidMin(x)/60,0);
  const h2=sh.filter(x=>x.day>=w2Start).reduce((t,x)=>t+paidMin(x)/60,0);
  const g=rr(W.wmG(h1)+W.wmG(h2)),tx=W.wmTax(g),dd=rr(g*(+P.wmSavePct||0)/100+(+P.wmMbr||0));
  const tot=rr(Math.max(0,g-tx-dd)),ep=epFor(payday),bank=rr(Math.max(0,tot-ep));
  return {ok:true,partial:false,h:rr(h),rawGross:g,gross:tot,tax:tx,ded:dd,ep,a:bank,pa,pb};
}

function estPay(job,payday,opts){
  opts=opts||{};
  const {pa,pb}=periodOf(job,payday);
  if(!payday)return {job,d:payday,a:0,src:'none',est:true,partial:false,label:'',pa,pb};
  const S0=typeof S==='object'&&S?S:{};

  // 1) Ya depositado (real)
  if(job==='yw'){
    const dep=(S0.checks||[]).find(c=>c&&c.status==='deposited'&&+c.amount>0&&(c.date===payday||c.depositedOn===payday));
    if(dep)return {job:'yw',d:payday,a:rr(+dep.amount),src:'real',est:false,partial:false,label:tt('Ya depositado'),pa,pb};
  }else{
    const rv=((S0.wm&&S0.wm.paid)||{})[payday];
    if(+rv>0)return {job:'wm',d:payday,a:rr(+rv),gross:rr(+rv),ep:0,src:'real',est:false,partial:false,label:tt('Ya depositado'),pa,pb};
  }

  // 2) Monto puesto manualmente por Joe para ESE cheque
  if(job==='yw'){
    const pc=(S0.checks||[]).find(c=>c&&c.status==='pending'&&c.date===payday&&!c.amtPending&&+c.amount>0);
    if(pc)return {job:'yw',d:payday,a:rr(+pc.amount),src:'manual',est:false,partial:false,label:tt('monto que pusiste'),pa,pb};
  }else{
    const w=S0.wm||{};
    const hasChk=w.chk&&Object.prototype.hasOwnProperty.call(w.chk,payday)&&+w.chk[payday]>0;
    const zeroed=w.chk&&Object.prototype.hasOwnProperty.call(w.chk,payday)&&!(+w.chk[payday]>0);
    const hasCleared=w.pendCleared===payday&&+w.est>0&&!zeroed;
    if(hasChk||hasCleared){
      const gross=rr(hasChk?+w.chk[payday]:+w.est),ep=epFor(payday),a=rr(Math.max(0,gross-ep));
      const label=ep>0.004?tt('monto que pusiste ({0}) menos OnePay ({1})',ff(gross),ff(ep)):tt('monto que pusiste');
      return {job:'wm',d:payday,a,gross,ep,cy:ep,src:'manual',est:false,partial:false,label,pa,pb};
    }
  }

  // 3) Turnos del calendario (si el período está completo)
  const cal=calCheck(job,payday,opts.now);
  if(cal.ok){
    const hLbl=fmtH(cal.h);
    if(job==='yw'){
      return {job:'yw',d:payday,a:cal.a,gross:cal.gross,h:cal.h,src:'cal',est:true,partial:false,label:tt('según calendario · {0} h',hLbl),pa,pb};
    }
    const label=cal.ep>0.004?tt('según calendario · {0} h (menos OnePay {1})',hLbl,ff(cal.ep)):tt('según calendario · {0} h',hLbl);
    return {job:'wm',d:payday,a:cal.a,gross:cal.gross,rawGross:cal.rawGross,ep:cal.ep,cy:cal.ep,h:cal.h,src:'cal',est:true,partial:false,label,pa,pb};
  }

  // v207: calendario incompleto → completar los días que faltan repitiendo la última semana programada del trabajo
  // (solo si ese trabajo tiene turnos en el calendario; si no, respaldo de siempre).
  if(window._v207&&typeof window._v207.fill==='function'){
    try{const rep=window._v207.fill(job,payday,opts,cal);if(rep&&rep.a>0)return rep}catch(e){console.warn('v207 fill',e)}
  }

  // 4) Respaldo (último cheque / último depósito de Walmart)
  const partial=!!cal.partial,pNote=partial?' · '+tt('calendario incompleto'):'';
  if(job==='yw'){
    const all=(S0.checks||[]).filter(c=>c&&c.date&&!c.amtPending&&+c.amount>0);
    const nonLeg=all.filter(c=>!c.legacy),pool=nonLeg.length?nonLeg:all;
    const base=pool.slice().sort((a,b)=>a.date<b.date?-1:1).at(-1);
    if(!base)return {job:'yw',d:payday,a:0,src:'none',est:true,partial,h:partial?cal.h:0,label:'',pa,pb};
    const fx=window._v194&&base.date?window._v194.scale(payday,base.date):1;
    const rate=window._v194?window._v194.rateFor(payday):0;
    const a=rr(+base.amount*fx);
    const lbl=Math.abs(fx-1)>1e-9?tt('estimado: último cheque ({0}) ajustado a ${1}/h',ff(base.amount),+(+rate).toFixed(2)):tt('estimado: último cheque ({0})',ff(base.amount));
    return {job:'yw',d:payday,a,last:rr(+base.amount),fx,rate,src:'last',est:true,partial,h:partial?cal.h:0,label:lbl+pNote,pa,pb};
  }else{
    const w=S0.wm||{},paid=w.paid||{},ks=Object.keys(paid).filter(d=>+paid[d]>0).sort();
    const lastWM=ks.length?rr(+paid[ks.at(-1)]):0,ep=epFor(payday);
    if(lastWM>0){
      const a=rr(Math.max(0,lastWM-ep));
      const lbl=ep>0.004?tt('estimado: último depósito de Walmart ({0}) menos OnePay ({1})',ff(lastWM),ff(ep)):tt('estimado: último depósito de Walmart ({0})',ff(lastWM));
      return {job:'wm',d:payday,a,gross:lastWM,ep,cy:ep,src:'last',est:true,partial,h:partial?cal.h:0,label:lbl+pNote,pa,pb};
    }
    if(+w.est>0){
      const g=rr(+w.est),a=rr(Math.max(0,g-ep));
      const lbl=ep>0.004?tt('estimado: tu estimado de Walmart ({0}) menos OnePay ({1})',ff(g),ff(ep)):tt('estimado: tu estimado de Walmart ({0})',ff(g));
      return {job:'wm',d:payday,a,gross:g,ep,cy:ep,src:'app',est:true,partial,h:partial?cal.h:0,label:lbl+pNote,pa,pb};
    }
    return {job:'wm',d:payday,a:0,gross:0,ep,cy:ep,src:'none',est:true,partial,h:partial?cal.h:0,label:'',pa,pb};
  }
}

// ---------- 1) Plan del mes: Ingresos esperados + etiquetas en el desglose ----------
if(typeof planNums==='function'){
  const _p=planNums;
  planNums=function(){
    const P=_p.apply(this,arguments);
    try{
      if(!P)return P;
      const ywLines=(P.ywLines||[]).map(x=>{
        const e=estPay('yw',x.d);
        return e.a>0?{d:x.d,a:e.a,src:e.src,label:e.label,h:e.h,partial:e.partial}:x;
      });
      const wmLines=(P.wmLines||[]).map(x=>{
        const e=estPay('wm',x.d);
        return e.a>0?{d:x.d,a:e.a,src:e.src,label:e.label,h:e.h,partial:e.partial}:x;
      });
      const ywEst=rr(ywLines.reduce((t,x)=>t+(+x.a||0),0));
      const wmEst=rr(wmLines.reduce((t,x)=>t+(+x.a||0),0));
      const inc=rr((P.real||0)+ywEst+wmEst);
      return {...P,ywLines,wmLines,ywEst,wmEst,inc,plan:rr(inc-(P.bud||0))};
    }catch(e){console.warn('v197 planNums',e);return P}
  };
}

// Propagar src/label en v138Data y mostrar la fuente en cada línea estimada del Plan del mes
if(typeof v138Data==='function'){
  const _d=v138Data;
  v138Data=function(P){
    const D=_d.apply(this,arguments);
    try{
      const ym=new Map((P&&P.ywLines||[]).map(x=>[x.d,x]));
      const wm=new Map((P&&P.wmLines||[]).map(x=>[x.d,x]));
      const tag=(arr,mp)=>(arr||[]).map(x=>{
        if(x.t!=='e')return x;
        const m=mp.get(x.d);
        return m?{...x,a:rr(m.a),src:m.src,label:m.label,partial:m.partial}:x;
      });
      const yw=tag(D.yw,ym),wml=tag(D.wm,wm),tot=L2=>rr(L2.reduce((t,x)=>t+(+x.a||0),0));
      return {...D,yw,wm:wml,ywT:tot(yw),wmT:tot(wml)};
    }catch(e){console.warn('v197 v138Data',e);return D}
  };
}

if(typeof v138Html==='function'){
  const _h=v138Html;
  v138Html=function(P){
    const html=_h.apply(this,arguments);
    if(!html)return html;
    try{
      const D=v138Data(P);
      const t=document.createElement('template');t.innerHTML=html;
      const rows=[...t.content.querySelectorAll('.row.pl-ib.d.est')];
      const ests=[...(D.yw||[]),...(D.wm||[])].filter(x=>x.t==='e');
      let ei=0;
      rows.forEach(r=>{
        // Saltar filas de subtotal «Con estimados, mes» (no tienen data-t="e")
        if(r.dataset.t!=='e')return;
        const item=ests[ei++];if(!item||!item.label)return;
        const n=r.querySelector('.n');if(!n)return;
        const sub=document.createElement('div');
        sub.className='muted v197-src';
        sub.style.cssText='font-size:11px;margin-top:1px';
        sub.textContent=item.label;
        n.appendChild(sub);
      });
      return t.innerHTML;
    }catch(e){console.warn('v197 v138Html',e);return html}
  };
}

// ---------- 2) Disponible proyectado: usar estPay para YoWash y Walmart ----------
if(typeof planV78==='function'){
  const _pv=planV78;
  planV78=function(){
    const html=_pv.apply(this,arguments);
    try{
      const m=typeof L==='function'?L():null;if(!m||typeof calc!=='function')return html;
      const c=calc(m),pc=typeof pendingCheck==='function'?pendingCheck():null;
      const ywE=pc?estPay('yw',pc.date):null;
      const wn=typeof wmNext==='function'?wmNext():null;
      const wmE=wn?estPay('wm',wn):null;
      const ywA=ywE&&ywE.a>0?ywE.a:0,wmA=wmE&&wmE.a>0?wmE.a:0;
      const held=typeof window.heldPend==='function'?window.heldPend():0;
      const oldT=typeof prevPend==='function'?sum(prevPend(),p=>p.c.tonyDue):0;
      const proj=rr(sum(m.income,x=>x.amount)-held+ywA+wmA-c.tonyDue-oldT-c.credit);
      const t=document.createElement('template');t.innerHTML=html;
      const row=t.content.querySelector('#pl-proj');if(!row)return html;
      const b=row.querySelector('b');
      if(b){b.textContent=ff(proj);b.className=proj>=-0.004?'':'neg'}
      const oldSub=row.querySelector('#pl-wm');if(oldSub)oldSub.remove();
      const parts=[];
      if(ywA>0)parts.push('YoWash '+(ywE.est?'~':'')+ff(ywA)+(ywE.label?' ('+ywE.label+')':''));
      if(wmA>0)parts.push('Walmart '+(wmE.est?'~':'')+ff(wmA)+(wmE.label?' ('+wmE.label+')':''));
      if(parts.length){
        const n=row.querySelector('.n');
        if(n){
          const sub=document.createElement('div');
          sub.className='muted';sub.id='pl-wm';sub.style.cssText='font-size:12px;margin-top:2px';
          sub.textContent=tt('Incluye {0}',parts.join(' · '));
          n.appendChild(sub);
        }
      }
      return t.innerHTML;
    }catch(e){console.warn('v197 planV78',e);return html}
  };
}

// ---------- 3) Refresco silencioso del calendario al abrir la app (solo si ya hay token activo) ----------
let refreshedOnce=false;
async function autoRefresh(force){
  if(refreshedOnce&&!force)return false;
  let tok=null;
  try{const t=JSON.parse(sessionStorage.getItem(TOK_K)||'null');tok=t&&t.exp>Date.now()?t.token:null}catch(e){}
  if(!tok||typeof W.fetchRange!=='function')return false;
  const now=nyToday(),from=addDays(now,-35),to=addDays(now,42);
  const C=calCache(),fresh=C.at>0&&(Date.now()-C.at)<15*60*1000&&(C.ranges||[]).some(([x,y])=>x<=from&&y>=to);
  if(fresh&&!force)return false;
  refreshedOnce=true;
  try{
    await W.fetchRange(from,to);
    if(typeof unlocked!=='undefined'&&unlocked&&typeof render==='function')render();
    return true;
  }catch(e){return false}
}
if(typeof render==='function'){
  const _r=render;
  render=function(){
    const out=_r.apply(this,arguments);
    if(!refreshedOnce&&typeof unlocked!=='undefined'&&unlocked){setTimeout(()=>autoRefresh(false),50)}
    return out;
  };
}

window._v197={estPay,calCheck,periodOf,isComplete,paidMin,autoRefresh};
})();
