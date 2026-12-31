// v192 (Joe): «Saldo en los próximos cobros» en Hoy, debajo de la caja azul.
// Método A, todo calculado en vivo con los datos de la app (nada se guarda):
//   saldo en un cobro = débito de hoy + cheques hasta esa fecha − tarjetas por pagar
//     − gasto de rutina (mediana diaria de tus períodos entre cobros × días que faltan)
//     − Envíos a familia (lo que queda del presupuesto, repartido por día)
//     − cuotas con fecha (p. ej. Affirm) − Pendiente a Tony (entero, el último cobro del mes).
// La mediana no cuenta donaciones, Envíos a familia, préstamos ni pagos a Tony.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "Saldo en los próximos cobros":"Balance on your next paydays",
  "Saldo en el cobro":"Balance on payday",
  "Ver cobros y cómo se calcula":"See paydays and how it's calculated",
  "Ocultar el detalle":"Hide details",
  "Pasas de {0} el {1}":"You pass {0} on {1}",
  "Pasas de {0}: aún no en los próximos cobros":"You pass {0}: not yet within the next paydays",
  "Meta de inicio de mes ({0}): te faltan {1}":"Start-of-month goal ({0}): you're {1} short",
  "Terminas {0} con ~{1} después de pagar a Tony.":"You end {0} with ~{1} after paying Tony.",
  "Para llegar: gastar ~{0}/día menos (de {1} a {2}).":"To get there: spend ~{0}/day less (from {1} to {2}).",
  "Aun sin gastos de rutina faltarían {0}.":"Even with no routine spending you'd still be {0} short.",
  "✅ ¡Meta de inicio de mes cumplida! Terminas {0} con ~{1} ({2} sobre la meta).":"✅ Start-of-month goal met! You end {0} with ~{1} ({2} above the goal).",
  "Si te ciñes al presupuesto que queda: ~{0}/día":"If you stick to the budget that's left: ~{0}/day",
  "Si te ciñes al presupuesto que queda: ya no queda para el día a día":"If you stick to the budget that's left: nothing is left for day-to-day",
  "Partiendo de":"Starting from",
  "Tu débito de hoy":"Your debit today",
  "Tu débito de hoy menos dinero de otros por enviar ({0})":"Your debit today minus other people's money to send ({0})",
  "Saldo estimado del cobro anterior":"Estimated balance from the previous payday",
  "+ Cheque YoWash":"+ YoWash check",
  "+ Walmart":"+ Walmart",
  "Cheque pendiente que ya tienes en la app":"Pending check already in the app",
  "estimado: repite el último cheque ({0})":"estimated: repeats the last check ({0})",
  "estimado de la app ({0}) menos OnePay ya cobrado ({1})":"app estimate ({0}) minus OnePay already collected ({1})",
  "estimado de la app ({0})":"app estimate ({0})",
  "estimado: tu último depósito real de Walmart":"estimated: your last real Walmart deposit",
  "− Tarjetas por pagar":"− Cards to pay",
  "Lo que debes hoy en tus tarjetas; el banco lo cobra ~2–3 días después de cada compra":"What you owe on your cards today; the bank takes it ~2–3 days after each purchase",
  "− Gasto de rutina":"− Routine spending",
  "{0} días × {1}/día · mediana de tus {2} períodos entre cobros desde el {3} (sin donaciones, envíos a familia, préstamos ni pagos a Tony)":"{0} days × {1}/day · median of your {2} periods between paydays since {3} (no donations, remittances, loans or Tony payments)",
  "− Envíos a familia (presupuesto que queda)":"− Remittances (budget that's left)",
  "{0}: presupuesto {1} − ya enviado {2} = {3}, repartido en {4} días ({5}/día × {6} días)":"{0}: budget {1} − already sent {2} = {3}, spread over {4} days ({5}/day × {6} days)",
  "{0}: presupuesto del mes {1}, repartido por día ({2}/día × {3} días)":"{0}: monthly budget {1}, spread per day ({2}/day × {3} days)",
  "− {0} ({1})":"− {0} ({1})",
  "cuota mensual; el último pago fue el {0}":"monthly payment; the last one was {0}",
  "− Pendiente a Tony":"− Pending to Tony",
  "− Pendiente a Tony de {0}":"− Pending to Tony for {0}",
  "cuentas del mes menos tu parte de las compras compartidas; se toma entero el último cobro del mes":"bills of the month minus your share of shared purchases; taken whole on the last payday of the month",
  "estimado: igual que el mes anterior":"estimated: same as last month",
  "meses anteriores sin transferir; ya vencido":"unpaid earlier months; already due",
  "= Saldo estimado":"= Estimated balance",
  "Cada compra con tarjeta se cuenta el día de la compra aunque el banco la cobre 2–3 días después; por eso el saldo sale algo prudente. Los cheques marcados «estimado» pueden variar.":"Each card purchase counts on the day you buy it even though the bank takes it 2–3 days later, so the balance is a bit cautious. Checks marked “estimated” may vary.",
  "Aún no hay suficientes cobros pasados para calcular tu gasto típico (hacen falta al menos 3 períodos).":"Not enough past paydays yet to work out your typical spending (at least 3 periods are needed).",
  "con el cheque YoWash pendiente":"with the pending YoWash check",
  "con cheques estimados":"with estimated checks",
  "YoWash":"YoWash","Walmart":"Walmart"
});
const rr=n=>typeof r2==='function'?r2(n):Math.round((+n||0)*100)/100;
const ff=n=>typeof f==='function'?f(n):'$'+(+n||0).toFixed(2);
const tt=(k,...a)=>typeof T==='function'?T(k,...a):k.replace(/\{(\d)\}/g,(_,i)=>a[i]);
const sm=(a,fn)=>a.reduce((s,x)=>s+(+fn(x)||0),0);
const iso=d=>d.toLocaleDateString('en-CA');
const addDays=(s,n)=>{const x=new Date(s+'T12:00');x.setDate(x.getDate()+n);return iso(x)};
const diffDays=(a,b)=>Math.round((new Date(b+'T12:00')-new Date(a+'T12:00'))/864e5);
const dow=s=>new Date(s+'T12:00').getDay();
const ym=s=>String(s).slice(0,7);
const dim=(y,m)=>new Date(y,m,0).getDate();
const monthEnd=k=>{const[y,m]=k.split('-').map(Number);return k+'-'+String(dim(y,m)).padStart(2,'0')};
const addMonths=(s,n)=>{const[y,m,d]=s.split('-').map(Number),t=new Date(y,m-1+n,1);return iso(new Date(t.getFullYear(),t.getMonth(),Math.min(d,dim(t.getFullYear(),t.getMonth()+1)),12))};
const fcDate=d=>new Date(d+'T12:00').toLocaleDateString(typeof LOC==='function'?LOC():'es-US',{weekday:'short',day:'numeric',month:'short'}).replace(/[.,]/g,'');
const isLastOfMonth=d=>ym(addDays(d,7))!==ym(d);
const GOALS=[500,1000],START_GOAL=1000,MIN_ETAPAS=3,HORIZON=6;
const mname=k=>{const[y,m]=k.split('-');return new Date(+y,m-1,15).toLocaleDateString(typeof LOC==='function'?LOC():'es-US',{month:'long'})};

const outCat=c=>{if(!c)return false;const n=(typeof DN==='function'?DN(c):c)||'';
  return c==='🤝 Tony'||/donaci|donation/i.test(c+' '+n)||(typeof isRem==='function'&&isRem(c))||/pr[eé]stamo|loan/i.test(c+' '+n)||(typeof loanCat==='function'&&c===loanCat())};
const cashMeth=m=>m==='deb'||/^card:/.test(m||'');

// gasto de rutina: lo que salió del débito o de tarjetas, sin donaciones, envíos, préstamos ni Tony
function routineRows(){
  const rows=[];
  keys().forEach(mk=>{const m=S.months[mk];
    const dayOf=raw=>{const d=typeof dKey==='function'?dKey(raw):String(raw||'').slice(0,10);return d&&ym(d)===mk?d:mk+'-01'};
    (m.personal||[]).forEach(x=>{
      if(!(+x.amount>0)||!cashMeth(x.method)||x.loan||outCat(x.cat||'📦 Otros'))return;
      rows.push({d:dayOf(x.date),a:+x.amount})});
    (m.purchases||[]).forEach(p=>{
      if(['Tony','Arianna','Carlos'].includes(p.paidBy)||!cashMeth(p.method))return;
      const tot=Math.max(+p.total||0,sm(Object.values(p.shares||{}),v=>v));if(!(tot>0))return;
      let out=0;const list=Array.isArray(p.list)?p.list:[];
      if(list.length)list.forEach(it=>{if(outCat(typeof itCat==='function'?itCat(it,p):p.cat))out+=+it.a||0});
      else if(outCat(typeof pCat==='function'?pCat(p):p.cat))out=tot;
      const a=Math.max(0,tot-out);if(a>0)rows.push({d:dayOf(p.date),a})});
  });
  return rows;
}
function paydayHist(now){
  const s=new Set();
  (S.checks||[]).forEach(c=>{if(c&&c.status==='deposited'&&!c.legacy&&c.date){const d=c.early&&c.depositedOn?c.depositedOn:c.date;if(d<=now)s.add(d)}});
  const pd=(S.wm&&S.wm.paid)||{};Object.keys(pd).forEach(d=>{if(d<=now&&+pd[d]>0)s.add(d)});
  return [...s].sort();
}
function medianOf(a){const s=a.slice().sort((x,y)=>x-y),n=s.length;return !n?0:n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2}
function routineStats(now){
  const P=paydayHist(now),rows=routineRows(),et=[];
  for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],days=diffDays(a,b);if(!(days>0))continue;
    const spend=rr(sm(rows.filter(x=>x.d>a&&x.d<=b),x=>x.a));et.push({a,b,days,spend,perDay:spend/days})}
  return {et,n:et.length,perDay:et.length?rr(medianOf(et.map(x=>x.perDay))):0,since:P[0]||now};
}
function envInfo(now){
  const cats=(S.cats||[]).filter(c=>typeof isRem==='function'&&isRem(c)),B=rr(sm(cats,c=>+(S.budgets||{})[c]>0?+S.budgets[c]:0));
  const mk=ym(now),m=S.months&&S.months[mk];let sent=0;
  if(m&&typeof spent==='function'){const by=spent(m).by||{};sent=rr(sm(cats,c=>by[c]||0))}
  const rem=rr(Math.max(0,B-sent)),dl=diffDays(now,monthEnd(mk));
  return {B,sent,rem,dl,mk,cat:cats[0]||''};
}
function loanItems(now,last){
  const out=[];
  (S.loans||[]).forEach(l=>{
    if(!l||l.active===false||typeof loanSt!=='function')return;
    const st=loanSt(l),cu=+l.cuota||0;if(!(st.left>0.004)||!(cu>0))return;
    const lp=(st.ps||[]).map(x=>typeof dKey==='function'?dKey(x.date):x.date).filter(Boolean).sort().at(-1);if(!lp)return;
    let left=st.left;
    for(let i=1;i<=12&&left>0.004;i++){const d=addMonths(lp,i);if(d>last)break;const a=rr(Math.min(cu,left));left=rr(left-a);out.push({d,a,name:DN(l.name),lp,loan:l.id})}
  });
  return out;
}

function fcData(o){
  o=o||{};const now=o.now||today(),kL=keys().at(-1),mL=L();
  const R={ok:false,now,gs:GOALS,sg:START_GOAL};
  const st=routineStats(now);R.nEt=st.n;R.perDay=st.perDay;R.since=st.since;
  if(st.n<MIN_ETAPAS){R.why='few';return R}
  const held=typeof heldPend==='function'?rr(heldPend()):0;
  R.debit=rr(+debE(mL).amount||0);R.held=held;R.cards=rr(sm(mL.cards||[],c=>c.amount));
  const chk=(S.checks||[]).filter(c=>c&&c.date&&!c.legacy),pend=chk.filter(c=>c.status==='pending'&&+c.amount>0).sort((a,b)=>a.date<b.date?-1:1);
  const lastChk=chk.filter(c=>+c.amount>0&&!c.amtPending).sort((a,b)=>a.date<b.date?-1:1).at(-1),lastYW=lastChk?+lastChk.amount||0:0;
  // próximos cobros (jueves)
  const first=dow(now)===4&&pend.some(c=>c.date<=now)?now:addDays(now,((4-dow(now)+7)%7)||7);
  const pays=[];for(let i=0;i<HORIZON;i++)pays.push(addDays(first,7*i));
  const lastPay=pays.at(-1);
  // Walmart
  const wmPaid=(S.wm&&S.wm.paid)||{},wmKeys=Object.keys(wmPaid).filter(d=>+wmPaid[d]>0).sort(),lastWM=wmKeys.length?rr(+wmPaid[wmKeys.at(-1)]):0;
  const wmList=[];
  if(typeof wmNext==='function'&&typeof wmAmt==='function'){
    let w0=wmNext();if(w0&&w0>=addDays(now,-6)){let x=w0,k=0;while(x<=lastPay){const pd=pays.find(p=>p>=x);if(pd)wmList.push({x,k,pd});x=addDays(x,14);k++}}}
  const fixed=loanItems(now,lastPay);
  const env=envInfo(now);R.env=env;
  const kEnd=monthEnd(ym(now));
  // Tony pendiente
  const tonyOld=[];keys().forEach(k=>{if(k===kL)return;const c=calc(S.months[k]);if(c.tonyDue>0.005)tonyOld.push({k,a:rr(c.tonyDue)})});
  const cL=calc(mL),tonyCur=rr(cL.tonyDue),tonyEst=rr(Math.max(0,cL.toTony));
  const kLpay=pays.filter(d=>ym(d)===kL&&isLastOfMonth(d)).at(0);
  let bal=rr(R.debit-held),prev=now;R.start=bal;R.paydays=[];
  pays.forEach((d,i)=>{
    const days=diffDays(prev,d),P={d,i,days,start:bal,lines:[]};
    // cheques
    const lo=i===0?'0000-00-00':addDays(d,-7),yp=pend.filter(c=>c.date>lo&&c.date<=d);
    let yw=yp.length?{a:rr(sm(yp,c=>c.amount)),est:false,src:'manual'}:null;
    if(!yw&&window._v197){const e=window._v197.estPay('yw',d,{now});if(e&&e.a>0)yw={a:e.a,est:e.est,src:e.src,label:e.label,h:e.h,partial:e.partial,last:e.last,fx:e.fx,rate:e.rate||(window._v194?window._v194.rateFor(d):0)}}
    if(!yw&&lastYW>0){const fx=window._v194&&lastChk?window._v194.scale(d,lastChk.date):1;yw={a:rr(lastYW*fx),est:true,last:rr(lastYW),fx,rate:window._v194?window._v194.rateFor(d):0}}
    const wm=wmList.find(w=>w.pd===d);let wmx=null;
    if(wm){
      if(window._v197){
        const e=window._v197.estPay('wm',wm.x,{now});
        if(e&&e.a>0)wmx={a:e.a,est:true,gross:e.gross||e.a,cy:e.ep||0,src:e.src==='manual'?'app':e.src,label:e.label,h:e.h,partial:e.partial};
      }else{
        if(wm.k===0){const g=typeof wmGross==='function'?rr(wmGross(wm.x)):0,cy=typeof epCycleSum==='function'?rr(epCycleSum(wm.x)):0,a=rr(wmAmt(wm.x));
          wmx=a>0?{a,est:true,gross:g,cy,src:'app'}:(lastWM>0?{a:lastWM,est:true,src:'last'}:null)}
        else wmx=lastWM>0?{a:lastWM,est:true,src:'last'}:(()=>{const a=rr(wmAmt(wm.x));return a>0?{a,est:true,gross:a,cy:0,src:'app'}:null})();
      }
    }
    P.yw=yw;P.wm=wmx;P.inc=rr((yw?yw.a:0)+(wmx?wmx.a:0));
    P.cards=i===0?R.cards:0;
    // rutina
    P.routine=rr(R.perDay*days);
    // envíos: presupuesto que queda del mes actual repartido por día; meses siguientes, su presupuesto mensual
    const parts={};
    for(let k=1;k<=days;k++){const dd=addDays(prev,k),mk=ym(dd);
      if(!parts[mk]){const mm=mk.split('-').map(Number);parts[mk]=mk===env.mk?{mk,n:0,perDay:env.dl>0?env.rem/env.dl:0,B:env.B,sent:env.sent,rem:env.rem,dl:env.dl,cur:true}:{mk,n:0,perDay:env.B/dim(mm[0],mm[1]),B:env.B,cur:false}}
      parts[mk].n++}
    P.envParts=Object.values(parts).map(p=>({...p,a:p.perDay*p.n}));
    P.env=rr(sm(P.envParts,p=>p.a));
    // cuotas con fecha
    P.fixed=fixed.filter(x=>(i===0?true:x.d>prev)&&x.d<=d).map(x=>({...x}));
    P.fixedTot=rr(sm(P.fixed,x=>x.a));
    // Tony
    const tn=[];
    if(i===0)tonyOld.forEach(t=>tn.push({label:tt('− Pendiente a Tony de {0}',lbl(t.k)),a:t.a,why:tt('meses anteriores sin transferir; ya vencido'),est:false}));
    if(tonyCur>0.005){const hit=kLpay?kLpay===d:(i===0);
      if(hit)tn.push({label:tt('− Pendiente a Tony de {0}',lbl(kL)),a:tonyCur,why:tt('cuentas del mes menos tu parte de las compras compartidas; se toma entero el último cobro del mes'),est:false})}
    if(isLastOfMonth(d)&&ym(d)>kL&&tonyEst>0.005)tn.push({label:tt('− Pendiente a Tony de {0}',lbl(ym(d))),a:tonyEst,why:tt('estimado: igual que el mes anterior'),est:true});
    P.tony=tn;P.tonyTot=rr(sm(tn,t=>t.a));
    P.end=rr(bal+P.inc-P.cards-P.routine-P.env-P.fixedTot-P.tonyTot);
    P.estAny=!!((yw&&yw.est)||wmx);
    bal=P.end;prev=d;R.paydays.push(P);
  });
  // metas
  R.pass=GOALS.map(g=>({g,d:(R.paydays.find(p=>p.end>=g)||{}).d||null}));
  const tgt=R.paydays.find(p=>isLastOfMonth(p.d)&&ym(p.d)>=ym(now))||R.paydays.at(-1);
  R.target=tgt;R.targetBal=tgt.end;R.gap=rr(START_GOAL-tgt.end);
  const dT=Math.max(1,diffDays(now,tgt.d));R.cut=R.gap>0?rr(R.gap/dT):0;R.dT=dT;
  // presupuesto que queda por día (línea discreta)
  try{
    const pn=typeof planNums==='function'?planNums():null;
    const dl=diffDays(now,kEnd);
    if(pn&&dl>0){
      const fx=rr(sm(fixed.filter(x=>x.d<=kEnd),x=>x.a)),left=rr(pn.remB-tonyCur-env.rem-fx);
      R.bud={left,dl,perDay:left>0?rr(left/dl):0}}
  }catch(e){}
  R.ok=true;return R;
}

// ---------- vista ----------
let fcOpen=false,fcSel=0;
function line(lab,amt,sub,cls){return `<div class="row" style="align-items:flex-start;padding:5px 0"><span class="n" style="min-width:0">${esc(lab)}${sub?`<div class="muted" style="margin-top:1px">${esc(sub)}</div>`:''}</span><b class="${cls||''}" style="white-space:nowrap">${amt}</b></div>`}
function breakdown(R,P){
  const L=[];
  L.push(line(tt('Partiendo de'),ff(P.start),P.i===0?(R.held>0.004?tt('Tu débito de hoy menos dinero de otros por enviar ({0})',ff(R.held)):tt('Tu débito de hoy')):tt('Saldo estimado del cobro anterior')));
  if(P.yw)L.push(line(tt('+ Cheque YoWash'),(P.yw.est?'~':'')+ff(P.yw.a),P.yw.est?(P.yw.label||(P.yw.fx&&Math.abs(P.yw.fx-1)>1e-9?tt('estimado: el último cheque ({0}) ajustado a ${1}/h',ff(P.yw.last),+(+P.yw.rate).toFixed(2)):tt('estimado: repite el último cheque ({0})',ff(P.yw.last)))):tt('Cheque pendiente que ya tienes en la app'),'pos'));
  if(P.wm)L.push(line(tt('+ Walmart'),'~'+ff(P.wm.a),P.wm.label||(P.wm.src==='app'?(P.wm.cy>0.004?tt('estimado de la app ({0}) menos OnePay ya cobrado ({1})',ff(P.wm.gross),ff(P.wm.cy)):tt('estimado de la app ({0})',ff(P.wm.gross))):tt('estimado: tu último depósito real de Walmart')),'pos'));
  if(P.cards>0.004)L.push(line(tt('− Tarjetas por pagar'),'−'+ff(P.cards),tt('Lo que debes hoy en tus tarjetas; el banco lo cobra ~2–3 días después de cada compra')));
  L.push(line(tt('− Gasto de rutina'),'−'+ff(P.routine),tt('{0} días × {1}/día · mediana de tus {2} períodos entre cobros desde el {3} (sin donaciones, envíos a familia, préstamos ni pagos a Tony)',P.days,ff(R.perDay),R.nEt,fdate(R.since))));
  if(P.env>0.004)L.push(line(tt('− Envíos a familia (presupuesto que queda)'),'−'+ff(P.env),P.envParts.filter(p=>p.a>0.004).map(p=>p.cur?tt('{0}: presupuesto {1} − ya enviado {2} = {3}, repartido en {4} días ({5}/día × {6} días)',mname(p.mk),ff(p.B),ff(p.sent),ff(p.rem),p.dl,ff(p.perDay),p.n):tt('{0}: presupuesto del mes {1}, repartido por día ({2}/día × {3} días)',mname(p.mk),ff(p.B),ff(p.perDay),p.n)).join(' · ')));
  P.fixed.forEach(x=>L.push(line(tt('− {0} ({1})',x.name,fdate(x.d)),'−'+ff(x.a),tt('cuota mensual; el último pago fue el {0}',fdate(x.lp)))));
  P.tony.forEach(t=>L.push(line(t.label,'−'+ff(t.a),t.why)));
  L.push(`<div class="row" style="border:0;padding-top:8px"><span class="n"><b>${esc(tt('= Saldo estimado'))}</b></span><b class="${P.end>=0?'pos':'neg'}">${ff(P.end)}</b></div>`);
  return `<div id="fcbk" style="margin:2px 0 6px;padding:2px 10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px">${L.join('')}</div>`;
}
function fcCard(){
  const R=fcData();
  const hdN=n=>`<h2>📈 ${esc(tt('Saldo en los próximos cobros'))}${n?`<span class="fchn ${n.end>=0?'pos':'neg'}">${ff(n.end)}</span>`:''}</h2>`;
  let hd=hdN(null);
  if(!R.ok)return `<div class="card" id="fccard">${hd}<div class="muted" style="font-size:13px">${esc(tt('Aún no hay suficientes cobros pasados para calcular tu gasto típico (hacen falta al menos 3 períodos).'))}</div></div>`;
  const n=R.paydays[0];hd=hdN(n);
  const sub=(n.yw&&!n.yw.est&&!n.wm)?tt('con el cheque YoWash pendiente'):n.estAny?tt('con cheques estimados'):'';
  const cl=v=>v>=0?'pos':'neg',g=[];
  R.pass.forEach(p=>g.push(`<div class="row" style="padding:5px 0"><span class="n">${p.d?'🎯 '+esc(tt('Pasas de {0} el {1}',ff(p.g).replace(/\.00$/,''),fcDate(p.d))):'⏳ '+esc(tt('Pasas de {0}: aún no en los próximos cobros',ff(p.g).replace(/\.00$/,'')))}</span></div>`));
  const gs=ff(R.sg).replace(/\.00$/,'');
  if(R.gap>0.004){
    const cut=R.cut,rt=R.perDay,mes=mname(ym(R.target.d)),can=cut<=rt;
    g.push(`<div class="row" id="fcgoal" style="align-items:flex-start;padding:5px 0"><span class="n">🏁 <b>${esc(tt('Meta de inicio de mes ({0}): te faltan {1}',gs,ff(R.gap)))}</b><div class="muted" style="margin-top:2px">${esc(tt('Terminas {0} con ~{1} después de pagar a Tony.',mes,ff(R.targetBal)))} ${esc(can?tt('Para llegar: gastar ~{0}/día menos (de {1} a {2}).',ff(cut),ff(rt),ff(rt-cut)):tt('Aun sin gastos de rutina faltarían {0}.',ff(R.gap-rt*R.dT)))}</div></span></div>`);
  }else g.push(`<div class="row" id="fcgoal" style="padding:5px 0"><span class="n pos">${esc(tt('✅ ¡Meta de inicio de mes cumplida! Terminas {0} con ~{1} ({2} sobre la meta).',mname(ym(R.target.d)),ff(R.targetBal),ff(R.targetBal-R.sg)))}</span></div>`);
  const det=fcOpen?`<div id="fcdet" style="margin-top:6px"><div class="muted" style="margin-bottom:4px">${esc(tt('Saldo en el cobro'))}</div>${R.paydays.map(P=>`<div class="row fcrow" data-i="${P.i}" role="button" onclick="fcPick(${P.i})" style="padding:8px 0;${P.i===fcSel?'font-weight:700':''}"><span class="n" style="min-width:0">${P.i===fcSel?'▾':'▸'} ${esc(fcDate(P.d))}<div class="muted" style="font-weight:400">${[P.yw?(P.yw.est?'~':'')+ff(P.yw.a)+' YoWash':'',P.wm?'~'+ff(P.wm.a)+' Walmart':''].filter(Boolean).join(' · ')}</div></span><b class="${cl(P.end)}">${ff(P.end)}</b></div>${P.i===fcSel?breakdown(R,P):''}`).join('')}<div class="muted" style="margin-top:6px;font-size:12px">${esc(tt('Cada compra con tarjeta se cuenta el día de la compra aunque el banco la cobre 2–3 días después; por eso el saldo sale algo prudente. Los cheques marcados «estimado» pueden variar.'))}</div></div>`:'';
  const bud=R.bud?`<div class="muted" id="fcbud" style="margin-top:8px;font-size:12px">${esc(R.bud.left>0.004?tt('Si te ciñes al presupuesto que queda: ~{0}/día',ff(R.bud.perDay)):tt('Si te ciñes al presupuesto que queda: ya no queda para el día a día'))}</div>`:'';
  return `<div class="card" id="fccard">${hd}<div class="muted" style="font-size:13px" id="fcnext">${esc(fcDate(n.d))}${sub?' · '+esc(sub):''}</div>
  <div class="big xl ${cl(n.end)}" id="fcbig" role="button" onclick="fcTog()" style="margin:2px 0 4px">${ff(n.end)}</div>
  ${g.join('')}
  <button class="sec" id="fctog" style="width:100%;margin-top:8px" onclick="fcTog()">${esc(fcOpen?tt('Ocultar el detalle'):tt('Ver cobros y cómo se calcula'))} ${fcOpen?'▴':'▾'}</button>${det}${bud}</div>`;
}
// abierta por defecto la primera vez (después se respeta lo que Joe pliegue); la preferencia es solo de pantalla
function openByDefault(){try{if(typeof navCol==='object'&&navCol&&!('ini:fccard' in navCol)){navCol['ini:fccard']=window.V114_LEGACY_OPEN?0:1;if(typeof NAV_COL==='string')localStorage.setItem(NAV_COL,JSON.stringify(navCol))}}catch(e){}}
document.head.insertAdjacentHTML('beforeend','<style>#fccard:not(.col)>h2>span.fchn{display:none}#fccard .fcrow{cursor:pointer}</style>');
window.fcTog=function(){fcOpen=!fcOpen;if(typeof render==='function')render()};
window.fcPick=function(i){fcSel=fcSel===i?-1:i;if(typeof render==='function')render()};

function balancedEnd(h,i){let depth=0,re=/<div\b|<\/div>/g,m;re.lastIndex=i;while((m=re.exec(h))){if(m[0]==='</div>'){depth--;if(depth===0)return m.index+6}else depth++}return -1}
if(typeof ini==='function'){
  const prevIni=ini;
  ini=function(){
    const h=prevIni.apply(this,arguments);
    openByDefault();
    let card='';try{card=fcCard()}catch(e){console.error('v192',e);return h}
    const i=h.indexOf('id="herocard"');if(i<0)return h+card;
    const s=h.lastIndexOf('<div',i);let e=balancedEnd(h,s);
    if(e<0)return h+card;
    // «Mi balance» (v78) va pegado a la caja azul; el saldo en los cobros entra justo después
    const m=/^\s*<div[^>]*id="balcard"/.exec(h.slice(e));
    if(m){const e2=balancedEnd(h,e+m[0].indexOf('<div'));if(e2>0)e=e2}
    return h.slice(0,e)+card+h.slice(e);
  };
}
window._v192={fcData,routineStats,routineRows,paydayHist,envInfo,loanItems,fcDate};
})();
