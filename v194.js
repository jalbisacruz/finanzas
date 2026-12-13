// v194 (Joe): desde el jueves 10 dic 2026 YoWash paga $17/h (antes $16/h; extra a 1.5×: $25.50 en vez de $24).
// · Calendario (v176): cada semana de pago (jueves–miércoles) usa su tarifa: semanas que abren antes del 10 dic → $16, desde el 10 dic → $17.
//   Los meses que mezclan ambas (diciembre) calculan cada semana con la suya. Walmart ($15/h) no cambia. Los cheques ya cobrados no se tocan.
// · Estimados que repiten el «último cheque» (Ingresos esperados, cheque pendiente sin monto, Saldo en los próximos cobros v192):
//   el cheque que cubre una semana de $17 se estima con el último cheque × (17/16); el que cubre una semana de $16, igual que antes.
//   (el cheque del jueves cubre la semana de pago que abrió 14 días antes: el cheque del 24 dic es la primera semana a $17)
(function(){
if(typeof EN!=='object'||!EN||!window._v176)return;
Object.assign(EN,{"estimado: el último cheque ({0}) ajustado a ${1}/h":"estimated: the last check ({0}) adjusted to ${1}/h"});
const W=window._v176;
const ad=(d,n)=>{const x=new Date(d+'T12:00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)};
// semana de pago (jueves que la abre) que cubre un cheque que se cobra en la fecha d (jueves, 8 días después del cierre)
const weekOf=d=>W.ywWeek(ad(d,-8));
const rateFor=d=>W.ywRate(weekOf(d));
const scale=(d,base)=>{if(!d||!base)return 1;const a=rateFor(d),b=rateFor(base);return a>0&&b>0?a/b:1};
// Ingresos esperados (v131): las fechas que faltan repiten el monto del próximo cheque / último cobrado → se ajustan a su tarifa
const r2x=x=>Math.round((+x||0)*100)/100;
if(typeof planNums==='function'){const _p=planNums;planNums=function(){
  const P=_p.apply(this,arguments);try{
    if(!P||!Array.isArray(P.ywLines)||!P.ywLines.length)return P;
    const pc=typeof pendingCheck==='function'?pendingCheck():null;let base=null;
    if(pc&&!pc.amtPending&&+pc.amount>0)base=pc.date;
    else{const l=(S.checks||[]).filter(c=>c.status==='deposited'&&+c.amount>0).sort((a,b)=>(a.date||'')<(b.date||'')?1:-1)[0];base=l?l.date:null}
    if(!base)return P;
    const lines=P.ywLines.map(x=>({...x,a:r2x(x.a*scale(x.d,base))})),ywEst=r2x(lines.reduce((t,x)=>t+x.a,0)),dl=r2x(ywEst-P.ywEst);
    if(Math.abs(dl)<0.005)return P;
    return {...P,ywLines:lines,ywEst,inc:r2x(P.inc+dl),plan:r2x(P.plan+dl)}}catch(e){console.warn('v194',e);return P}}}
window._v194={scale,rateFor,weekOf};
})();
