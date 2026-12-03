// v189 (Joe): en Por hacer quedan solo dos filas (Carlos y Tony), cada una con
// el total de este mes + meses anteriores, desglosado. Se pueden hacer cobros
// y transferencias parciales, eligiendo el mes al que aplica el pago; no se
// puede pagar de más de lo pendiente de ese mes. El cierre, el crédito de
// compras de v187, los informes de v188 y el Resumen del jueves no cuentan dos veces.
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "Cuentas de este mes {0}":"Bills this month {0}",
  "¿A qué mes aplica este pago?":"Which month does this payment apply to?",
  "Monto a transferir (puedes pagar menos)":"Amount to transfer (you can pay less)",
  "No puede ser más de lo pendiente de {0} ({1}).":"It can't be more than what's pending for {0} ({1}).",
  "Ese monto es mayor que lo pendiente de {0} ({1}).":"That amount is more than what's pending for {0} ({1}).",
  "Pon un monto":"Enter an amount",
  "Total de todos los meses: {0}":"Total of all months: {0}",
  "Transferencia parcial registrada":"Partial transfer recorded",
  "Pago parcial registrado":"Partial payment recorded"
});
const rr=n=>typeof r2==='function'?r2(n):Math.round((+n||0)*100)/100;
const ff=n=>typeof f==='function'?f(n):'$'+(+n||0).toFixed(2);
const tt=(k,...a)=>{let s=typeof T==='function'?T(k,...a):k;if(typeof T!=='function')a.forEach((v,i)=>s=s.replace('{'+i+'}',v));return s};
const mes=k=>typeof lbl==='function'?lbl(k):k;
const esc2=s=>typeof esc==='function'?esc(s):String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

function V188(){return window._v188||{}}
function monthDue(who,k){
  const m=S.months[k];if(!m||typeof calc!=='function')return 0;
  const c=calc(m);return rr(who==='tony'?c.tonyDue||0:c.carlosDue||0);
}
function pendingMonths(who){
  return (typeof keys==='function'?keys():Object.keys((S&&S.months)||{})).filter(k=>monthDue(who,k)>0.005)
    .sort().map(k=>({k,a:monthDue(who,k)}));
}
function prevDue(who,exceptK){
  return (typeof prevPend==='function'?prevPend():[]).filter(p=>p.k!==exceptK&&p.c&&monthDue(who,p.k)>0.005)
    .map(p=>({k:p.k,a:monthDue(who,p.k)}));
}
function combined(who,k){
  k=k||(typeof S!=='undefined'?S.cur:'');
  const here=monthDue(who,k),prev=prevDue(who,k),tot=rr(here+sum(prev,p=>p.a));
  return {k,here,prev,tot};
}
function carlosSub(k){
  const V=V188(),ex=V.explainCarlos?V.explainCarlos(k):null;
  if(ex&&V.carlosLine){
    const line=V.carlosLine(ex);
    if(line)return {text:line,tot:ex.tot,here:ex.here,prev:ex.prev};
  }
  const c=combined('carlos',k);
  if(!c.prev.length)return {text:'',tot:c.here,here:c.here,prev:[]};
  const first=c.prev[0];
  let text=tt('Este mes {0} + Pendiente de {1} {2} = {3}',ff(c.here),mes(first.k),ff(first.a),ff(c.tot));
  if(c.prev.length>1)text+=' · '+c.prev.slice(1).map(p=>tt('Pendiente de {0}',mes(p.k))+' '+ff(p.a)).join(' · ');
  return {text,tot:c.tot,here:c.here,prev:c.prev};
}
function tonySub(k){
  const V=V188(),ex=V.explainTony?V.explainTony(k):null;
  const prev=prevDue('tony',k);
  const dueHere=ex?ex.due:monthDue('tony',k);
  const tot=rr(dueHere+sum(prev,p=>p.a));
  const parts=[];
  if(ex&&ex.bills>0.004)parts.push(tt('Cuentas de este mes {0}',ff(ex.bills)));
  if(ex&&ex.purchThis>0.004)parts.push(tt('− Compras de este mes {0}',ff(ex.purchThis)).replace(/^− /,'− '));
  (ex&&ex.carries||[]).forEach(c=>parts.push(tt('− Por cobrar Tony (compras de {0}) {1}',mes(c.from),ff(c.a))));
  if(ex&&ex.xfer>0.004)parts.push((typeof T==='function'?T('− Ya transferido a Tony'):'− Ya transferido a Tony')+' '+ff(ex.xfer));
  prev.forEach(p=>parts.push('+ '+tt('Pendiente de {0}',mes(p.k))+' '+ff(p.a)));
  if(parts.length)parts.push('= '+ff(tot));
  return {text:parts.join(' '),tot,here:dueHere,prev,ex};
}

if(typeof cierreRows==='function'){
  const prev=cierreRows;
  cierreRows=function(k){
    if(k&&typeof S!=='undefined'&&k!==S.cur)return '';
    const h=prev.apply(this,arguments);
    try{
      const t=document.createElement('template');t.innerHTML=h;
      const rows=[...t.content.querySelectorAll('.row')];
      const tonyRow=rows.find(r=>/Transferir a Tony|Transfer to Tony/i.test(r.textContent||''));
      const ts=tonySub(k);
      if(tonyRow){
        tonyRow.id='v189tony';
        const mut=tonyRow.querySelector('.muted');if(mut&&ts.text)mut.textContent=ts.text;
        const b=tonyRow.querySelector('b');
        if(b){
          if(ts.tot>0.005)b.textContent=ff(ts.tot);
          else b.textContent='✅ '+ff((ts.ex&&ts.ex.xfer)||0);
        }
        const btn=tonyRow.querySelector('button.pay');
        if(ts.tot>0.005){
          const first=(ts.here>0.005?k:(ts.prev[0]&&ts.prev[0].k)||k);
          if(!btn){
            const nb=document.createElement('button');nb.className='pay';nb.id='tonybtn';
            nb.textContent=typeof T==='function'?T('Transferir'):'Transferir';
            nb.setAttribute('onclick',`payDlg('tony','${first}')`);
            tonyRow.appendChild(nb);
          }else{
            btn.setAttribute('onclick',`payDlg('tony','${first}')`);
          }
        }else if(btn)btn.remove();
      }
      const carlosRow=rows.find(r=>/Carlos te debe|Carlos owes you/i.test(r.textContent||''));
      const cs=carlosSub(k);
      if(carlosRow){
        carlosRow.id='v189carlos';
        let mut=carlosRow.querySelector('#v188carlosbrk')||carlosRow.querySelector('.muted');
        if(cs.text){
          if(!mut){mut=document.createElement('div');mut.className='muted';(carlosRow.querySelector('.n')||carlosRow).appendChild(mut)}
          mut.id='v188carlosbrk';mut.textContent=cs.text;
        }
        const b=carlosRow.querySelector('b');
        if(b){
          if(cs.tot>0.005)b.textContent=ff(cs.tot);
          else b.textContent='✅ '+ff(0);
        }
        const btn=carlosRow.querySelector('button.pay');
        if(cs.tot>0.005){
          const first=(cs.here>0.005?k:(cs.prev[0]&&cs.prev[0].k)||k);
          if(!btn){
            const nb=document.createElement('button');nb.className='pay dep';nb.id='carlosbtn';
            nb.textContent=typeof T==='function'?T('Cobrar'):'Cobrar';
            nb.setAttribute('onclick',`payDlg('carlos','${first}')`);
            carlosRow.appendChild(nb);
          }else{
            btn.setAttribute('onclick',`payDlg('carlos','${first}')`);
          }
        }else if(btn)btn.remove();
      }
      return t.innerHTML;
    }catch(e){return h}
  };
}
if(typeof opsTodo==='function'){
  const prev=opsTodo;
  opsTodo=function(){
    const h=prev.apply(this,arguments);
    try{
      const t=document.createElement('template');t.innerHTML=h;
      const card=t.content.querySelector('#todocard');if(!card)return h;
      card.querySelectorAll('#v188tonycr,#v187note').forEach(x=>x.remove());
      const cierre=[...card.querySelectorAll('div.muted')].find(x=>/Cierre|closing/i.test(x.textContent||''));
      [...card.querySelectorAll(':scope>.row')].forEach(r=>{
        if(cierre&&cierre.compareDocumentPosition(r)&Node.DOCUMENT_POSITION_FOLLOWING)return;
        const tx=r.textContent||'';
        if(/Pendientes de meses anteriores|Pending from previous months/i.test(tx))r.remove();
      });
      return t.innerHTML;
    }catch(e){return h}
  };
}

function injectPay(who,k){
  const d=typeof dlg==='function'?dlg():document.getElementById('dlg');
  if(!d||!document.getElementById('payok'))return;
  if(document.getElementById('v189box'))document.getElementById('v189box').remove();
  let months=pendingMonths(who);
  if(!months.some(m=>m.k===k)&&S.months[k])months=months.concat([{k,a:monthDue(who,k)}]).sort((a,b)=>a.k<b.k?-1:1);
  if(!months.length)months=[{k,a:monthDue(who,k)}];
  const due=monthDue(who,k);
  const all=combined(who,typeof S!=='undefined'?S.cur:k);
  const opts=months.map(m=>`<option value="${esc2(m.k)}"${m.k===k?' selected':''}>${esc2(mes(m.k)+' · '+ff(m.a))}</option>`).join('');
  const amtDefault=who==='tony'?(typeof tonyTot==='function'?tonyTot():due):due;
  const box=document.createElement('div');box.id='v189box';box.style.cssText='margin:8px 0 4px';
  box.innerHTML=`<div class="muted">${esc2(tt('¿A qué mes aplica este pago?'))}</div>
    <select id="v189mes" style="width:100%;margin:6px 0;min-height:44px;font-size:16px">${opts}</select>
    ${who==='tony'?`<div class="muted">${esc2(tt('Monto a transferir (puedes pagar menos)'))}</div><input id="v189amt" class="name" type="number" inputmode="decimal" step="0.01" value="${rr(amtDefault)}" style="font-size:24px">`:''}
    <div class="muted" id="v189hint">${esc2(tt('No puede ser más de lo pendiente de {0} ({1}).',mes(k),ff(due)))}${all.tot>due+0.004?' · '+esc2(tt('Total de todos los meses: {0}',ff(all.tot))):''}</div>`;
  const pf=document.getElementById('pf');
  const pa=document.getElementById('pa');
  const h2=d.querySelector('h2');
  if(who==='carlos'&&pa&&pa.tagName==='INPUT'){
    // mes primero, luego el monto
    if(h2)h2.insertAdjacentElement('afterend',box);
    else d.insertAdjacentElement('afterbegin',box);
    box.insertAdjacentElement('afterend',pa.closest('p')||pa);
  }else if(h2){
    h2.insertAdjacentElement('afterend',box);
  }else if(pf){
    pf.insertAdjacentElement('beforebegin',box);
  }else (d.querySelector('#payok')||d).insertAdjacentElement('beforebegin',box);
  const sel=document.getElementById('v189mes');
  if(sel&&!sel.dataset.v189){
    sel.dataset.v189='1';
    sel.addEventListener('change',()=>{
      const nk=sel.value,date=pf&&pf.value;
      payDlg(who,nk);
      const pf2=document.getElementById('pf');if(pf2&&date)pf2.value=date;
    });
  }
  const ain=document.getElementById('v189amt');
  if(ain&&!ain.dataset.v189){ain.dataset.v189='1';ain.addEventListener('input',()=>{ain.dataset.dirty='1'})}
}

if(typeof payDlg==='function'){
  const prev=payDlg;
  payDlg=function(who,k){
    const r=prev.apply(this,arguments);
    try{if(who==='tony'||who==='carlos')injectPay(who,k)}catch(e){}
    return r;
  };
}
if(typeof tonyTot==='function'){
  const prev=tonyTot;
  tonyTot=function(){
    let t=prev.apply(this,arguments);
    try{
      const wantFull=window._v187&&typeof _v187.wantFull==='function'&&_v187.wantFull();
      const due=typeof TK!=='undefined'?monthDue('tony',TK):0;
      if(!wantFull&&due>0&&isFinite(+t)&&t>due+0.001){
        t=due;
        const e=document.getElementById('pa');if(e&&e.tagName!=='INPUT')e.textContent=ff(t);
      }
      const ain=document.getElementById('v189amt');
      if(ain&&ain.dataset.dirty!=='1'&&isFinite(+t))ain.value=rr(t);
    }catch(e){}
    return t;
  };
}
if(typeof doPay==='function'){
  const prev=doPay;
  doPay=function(who,k){
    try{
      const sel=document.getElementById('v189mes');
      if(sel&&sel.value&&S.months[sel.value])k=sel.value;
      const due=monthDue(who,k);
      if(who==='carlos'){
        const inp=document.getElementById('pa');
        const typed=inp?rr(+inp.value):0;
        if(!(typed>0.004)){alert(tt('Pon un monto'));return}
        if(typed>due+0.001){alert(tt('Ese monto es mayor que lo pendiente de {0} ({1}).',mes(k),ff(due)));return}
        return prev.call(this,who,k);
      }
      if(who==='tony'){
        const wantFull=window._v187&&typeof _v187.wantFull==='function'&&_v187.wantFull();
        const full=typeof tonyTot==='function'?rr(tonyTot()):due;
        const inp=document.getElementById('v189amt');
        const typed=inp&&inp.value!==''?rr(+inp.value):full;
        if(!(typed>0.004)){alert(tt('Pon un monto'));return}
        const cap=wantFull?Math.max(full,due):due;
        if(typed>cap+0.001){alert(tt('Ese monto es mayor que lo pendiente de {0} ({1}).',mes(k),ff(cap)));return}
        if(!wantFull&&full>0.004&&typed>full+0.001){alert(tt('Ese monto es mayor que lo pendiente de {0} ({1}).',mes(k),ff(full)));return}
        const isPartial=!wantFull&&typed+0.004<((full>0.004)?full:due);
        if(!isPartial)return prev.call(this,who,k);
        const d=(document.getElementById('pf')||{}).value||(typeof today==='function'?today():'');
        if(typeof noDeb==='function'&&noDeb(typed))return;
        const m=S.months[k];
        m.events=m.events||[];
        m.events.push({id:typeof uid==='function'?uid():('tp'+Date.now()),type:'tony',date:d,amount:typed,desc:'Transferencia a Tony',partial:true});
        if(typeof tXfer==='function')m.tonyPaid=tXfer(m);
        if(typeof spend==='function')spend('deb',typed);
        if(typeof save==='function')save();
        if(typeof dlg==='function')dlg().close();
        if(typeof render==='function')render();
        if(typeof toast==='function')toast(tt('Transferencia parcial registrada'));
        return;
      }
    }catch(e){}
    return prev.apply(this,arguments);
  };
}

window._v189={pendingMonths,monthDue,combined,carlosSub,tonySub,prevDue,injectPay};
})();
