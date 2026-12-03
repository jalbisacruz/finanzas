// v187 (Joe): en «Transferir a Tony», si hay cuentas pendientes y «Por cobrar Tony» (la parte
// de Tony en compras que pagó Joe), se puede elegir «Pagar la letra completa sin descontar
// compras». Por defecto sigue como siempre (se resta esa parte y se transfiere el neto).
// Si lo activa: el débito sale por el total de las cuentas marcadas (p. ej. $511.25), esas
// cuentas quedan pagadas, y el crédito de compras no se pierde: pasa al mes actual como
// «Por cobrar Tony» (baja lo pendiente de este mes; no se cuenta dos veces ni se va a $0).
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "Pagar la letra completa sin descontar compras":"Pay the full car letter without subtracting purchases",
  "Pagar el total de las cuentas marcadas, sin descontar compras":"Pay the full amount of the checked bills, without subtracting purchases",
  "Ahora transferirías {0} ({1} − {2} de compras). Si lo activas, salen {1} del débito y los {2} quedan como «Por cobrar Tony» este mes.":"You would transfer {0} now ({1} − {2} in purchases). If you turn this on, {1} comes out of debit and the {2} stays as “Owed by Tony” this month.",
  "se mantiene como «Por cobrar Tony» este mes":"kept as “Owed by Tony” this month",
  "Por cobrar Tony {0} · compras de {1}":"Owed by Tony {0} · purchases from {1}",
  "Por cobrar Tony (compras de {0})":"Owed by Tony (purchases from {0})"
});
const rr=n=>typeof r2==='function'?r2(n):Math.round((+n||0)*100)/100;
const ff=n=>typeof f==='function'?f(n):'$'+(+n||0).toFixed(2);
const tt=(k,...a)=>{let s=typeof T==='function'?T(k,...a):k;if(typeof T!=='function')a.forEach((v,i)=>s=s.replace('{'+i+'}',v));return s};
const mes=k=>typeof lbl==='function'?lbl(k):k;

function tonyCarry(m){return rr(sum((m&&m.events||[]).filter(e=>e&&e.type==='tonyCredit'),e=>+e.amount||0))}
function checkedRem(){let s=0;document.querySelectorAll('.tb:checked').forEach(x=>s+=+x.dataset.r||0);return rr(s)}
function wantFull(){const b=document.getElementById('v187full');return !!(b&&b.checked)}
function onlyLetraChecked(){
  const ids=[...document.querySelectorAll('.tb:checked')].map(x=>x.dataset.id);
  if(!ids.length||typeof TK==='undefined')return false;
  const m=S.months[TK];if(!m)return false;
  const isCar=typeof isCarBill==='function'?isCarBill:(typeof _v172==='object'&&_v172.isCarBill)||(b=>/letra|carro|auto|car\s*(letter|loan|payment)?/i.test(String((b&&b.name)||'')+' '+(b&&b.sheetKey||'')));
  return ids.every(id=>{const b=(m.bills||[]).find(x=>x.id===id);return b&&isCar(b)});
}

function addCarry(destK,fromK,amt,fromPay,date){
  const dest=S.months[destK];if(!dest||!(amt>0.004)||destK===fromK)return null;
  dest.events=dest.events||[];
  const ev={id:typeof uid==='function'?uid():('cr'+Date.now()),type:'tonyCredit',date:date||(typeof today==='function'?today():''),
    amount:rr(amt),from:fromK,fromPay:fromPay||null,desc:tt('Por cobrar Tony (compras de {0})',mes(fromK))};
  dest.events.push(ev);return ev;
}

if(typeof calc==='function'){
  const prev=calc;
  calc=function(m){
    const r=prev.apply(this,arguments);
    try{
      const cr=tonyCarry(m);if(!(cr>0.004)||!r||typeof r!=='object')return r;
      const oldTony=+r.tony||0,oldOwe=isFinite(+r.tonyOwe)?+r.tonyOwe:(+r.tonyDue||0),oldRecv=+r.tonyRecv||0;
      const tony=rr(oldTony+cr),toTony=rr((+r.bills||0)-tony),xf=+r.xfer||0,n=rr(toTony-xf);
      const owe=Math.max(0,n),recv=Math.max(0,rr(-n));
      const money=rr((+r.money||0)-oldRecv+recv),debt=rr((+r.debt||0)-oldOwe+owe);
      return {...r,tony,tonyGross:tony,toTony,tonyDue:owe,tonyNet:n,tonyOwe:owe,tonyRecv:recv,tonyCarry:cr,money,debt,bal:rr(money-debt)};
    }catch(e){return r}
  };
}
if(typeof tonyInfo==='function'){
  const prev=tonyInfo;
  tonyInfo=function(m){
    const r=prev.apply(this,arguments);
    try{
      const cr=tonyCarry(m);if(!(cr>0.004))return r;
      const food=rr((+r.food||0)+cr);
      const P=rr(sum(m.bills||[],b=>Math.min(+b.paid||0,+b.amount||0))),X=typeof tXfer==='function'?tXfer(m):0;
      const unapplied=Math.max(0,rr(food-Math.max(0,P-X)));
      return {...r,food,unapplied,carry:cr};
    }catch(e){return r}
  };
}

function paintOpt(k){
  const d=typeof dlg==='function'?dlg():document.getElementById('dlg');
  if(!d||!document.getElementById('pa')||!d.querySelector('.tb'))return;
  const m=S.months[k];if(!m)return;
  const ti=typeof tonyInfo==='function'?tonyInfo(m):{unapplied:0};
  if(!(ti.unapplied>0.005)){const box=document.getElementById('v187box');if(box)box.remove();return}
  let box=document.getElementById('v187box');
  const full=checkedRem(),net=rr(Math.max(0,full-ti.unapplied));
  const title=onlyLetraChecked()?tt('Pagar la letra completa sin descontar compras'):tt('Pagar el total de las cuentas marcadas, sin descontar compras');
  const hint=tt('Ahora transferirías {0} ({1} − {2} de compras). Si lo activas, salen {1} del débito y los {2} quedan como «Por cobrar Tony» este mes.',ff(net),ff(full),ff(ti.unapplied));
  const html=`<label id="v187box" style="display:flex;gap:10px;align-items:flex-start;margin:10px 0 4px;padding:10px;background:#f8fafc;border-radius:12px;border:1px solid #e2e8f0">
    <input type="checkbox" id="v187full" style="width:22px;height:22px;min-height:0;margin-top:2px;flex:none">
    <span><b style="font-size:15px;font-weight:700">${esc(title)}</b>
      <div class="muted" style="margin-top:4px;line-height:1.35">${esc(hint)}</div></span></label>`;
  const on=wantFull();
  if(box){box.outerHTML=html}else{
    const totRow=document.getElementById('pa')&&document.getElementById('pa').closest('.row');
    if(totRow)totRow.insertAdjacentHTML('beforebegin',html);
    else d.querySelector('#payok')?.parentElement.insertAdjacentHTML('beforebegin',html);
  }
  const cb=document.getElementById('v187full');if(cb){cb.checked=on;if(!cb.dataset.v187){cb.dataset.v187='1';cb.addEventListener('change',()=>{if(typeof tonyTot==='function')tonyTot()})}}
}

if(typeof tonyTot==='function'){
  const prev=tonyTot;
  tonyTot=function(){
    const net=prev.apply(this,arguments);
    try{
      if(typeof TK!=='undefined')paintOpt(TK);
      if(!wantFull()){
        const row=[...document.querySelectorAll('#dlg .row')].find(x=>/Por cobrar Tony/.test(x.innerText||'')&&x.id!=='v187keep');
        return net;
      }
      let full=checkedRem();
      const exRow=document.getElementById('v172payex');
      if(exRow){const m=typeof TK!=='undefined'?S.months[TK]:null;const ex=m&&typeof billExcess==='function'?billExcess(m):0;if(ex>0.004)full=rr(Math.max(0,full-ex))}
      const e=document.getElementById('pa');if(e)e.textContent=ff(full);
      const keep=document.getElementById('v187keep')||(()=>{const r=document.createElement('div');r.id='v187keep';r.className='muted';r.style.cssText='margin:0 0 6px;line-height:1.35';
        const pa=document.getElementById('pa')&&document.getElementById('pa').closest('.row');if(pa)pa.insertAdjacentElement('beforebegin',r);return r})();
      const ti=typeof TK!=='undefined'&&typeof tonyInfo==='function'?tonyInfo(S.months[TK]):null;
      if(keep&&ti)keep.textContent=tt('− Por cobrar Tony')+' '+ff(ti.unapplied)+' · '+tt('se mantiene como «Por cobrar Tony» este mes');
      return full;
    }catch(e){return net}
  };
}
if(typeof payDlg==='function'){
  const prev=payDlg;
  payDlg=function(who,k){
    const r=prev.apply(this,arguments);
    try{if(who==='tony'){paintOpt(k);if(typeof tonyTot==='function')tonyTot()}}catch(e){}
    return r;
  };
}
if(typeof doPay==='function'){
  const prev=doPay;
  doPay=function(who,k){
    let carryAmt=0,dest=typeof S!=='undefined'?S.cur:k,fromPay=null;
    try{
      if(who==='tony'&&wantFull()){
        const m=S.months[k],ti=typeof tonyInfo==='function'?tonyInfo(m):{unapplied:0};
        carryAmt=rr(Math.min(+ti.unapplied||0,checkedRem()));
      }
    }catch(e){}
    const before=(()=>{try{return (S.months[k].events||[]).filter(e=>e&&e.type==='tony').map(e=>e.id)}catch(e){return []}})();
    const r=prev.apply(this,arguments);
    try{
      if(!(carryAmt>0.004))return r;
      const ev=(S.months[k].events||[]).filter(e=>e&&e.type==='tony'&&!before.includes(e.id)).pop();
      if(!ev)return r;                                 // no se guardó (alerta, débito, etc.)
      ev.carryAmt=carryAmt;ev.carryTo=dest;
      const added=addCarry(dest,k,carryAmt,ev.id,ev.date);
      if(added){if(typeof save==='function')save();if(typeof render==='function')render()}
    }catch(e){}
    return r;
  };
}
if(typeof delMove==='function'){
  const prev=delMove;
  delMove=function(kind,id){
    try{
      const m=typeof findMonth==='function'?findMonth('events',id):null;
      const e=m&&(m.events||[]).find(x=>x.id===id);
      if(e&&e.type==='tony'&&e.carryTo&&e.carryAmt){
        const dest=S.months[e.carryTo];
        if(dest)dest.events=(dest.events||[]).filter(x=>!(x&&x.type==='tonyCredit'&&x.fromPay===e.id));
      }
      if(e&&e.type==='tonyCredit'){
        if(!confirm(T('¿Borrar este movimiento? Se revierte el saldo.')))return;
        m.events=m.events.filter(y=>y.id!==id);
        if(typeof save==='function')save();if(typeof render==='function')render();
        return;
      }
    }catch(e){}
    return prev.apply(this,arguments);
  };
}
if(typeof moves==='function'){
  const prev=moves;
  moves=function(m){
    const L2=prev.apply(this,arguments)||[];
    try{return L2.filter(x=>{const e=(m.events||[]).find(ev=>ev.id===x.id);return !(e&&e.type==='tonyCredit')})}
    catch(e){return L2}
  };
}
function creditNote(k){
  k=k||(typeof S!=='undefined'?S.cur:'');
  const m=S.months&&S.months[k];if(!m)return '';
  const ev=(m.events||[]).filter(e=>e&&e.type==='tonyCredit'&&+e.amount>0.004);
  if(!ev.length)return '';
  return ev.map(e=>`<div class="muted" id="v187note" style="margin:4px 0 2px">🤝 ${esc(tt('Por cobrar Tony {0} · compras de {1}',ff(e.amount),mes(e.from||k)))}</div>`).join('');
}
if(typeof opsTodo==='function'){
  const prev=opsTodo;
  opsTodo=function(){
    const h=prev.apply(this,arguments);
    try{
      const k=typeof S!=='undefined'?S.cur:'',note=creditNote(k);if(!note)return h;
      const t=document.createElement('template');t.innerHTML=h;
      const card=t.content.querySelector('#todocard');if(!card)return h;
      const h2=card.querySelector('h2');if(h2)h2.insertAdjacentHTML('afterend',note);else card.insertAdjacentHTML('afterbegin',note);
      return t.innerHTML;
    }catch(e){return h}
  };
}

window._v187={tonyCarry,addCarry,checkedRem,wantFull,paintOpt,creditNote};
})();
