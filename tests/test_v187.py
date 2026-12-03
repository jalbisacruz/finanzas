"""v187 (DATOS DE EJEMPLO): en Transferir a Tony, opción de pagar la letra completa
sin descontar compras. Por defecto transfiere el neto (511.25 − 55.26 = 455.99) y liquida.
Con la opción: sale 511.25, la letra queda pagada y 55.26 pasa a este mes como Por cobrar Tony.
python3 tests/test_v187.py
"""
import copy,os,json
from harness import app,HERE,FIX
ROOT=os.path.dirname(HERE);SH=os.path.join(ROOT,'shots');os.makedirs(SH,exist_ok=True)
ok=0
def check(c,m):
    global ok
    if not c: raise AssertionError(m)
    ok+=1
def mark(pg,host=None):
    pg.evaluate("""(host)=>{document.querySelectorAll('#demoW').forEach(x=>x.remove());const w=document.createElement('div');w.id='demoW';w.textContent='DATOS DE EJEMPLO';
      w.style.cssText='position:fixed;top:42%;left:0;right:0;text-align:center;font:700 28px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.45);transform:rotate(-18deg);pointer-events:none;z-index:2147483647';
      (document.getElementById(host||'')||document.getElementById('dlg')||document.body).append(w)}""",host)
FAKE=open(os.path.join(HERE,'fakefb.js')).read()
R={'**/firebase-config.js':"window.FB_CONFIG={projectId:'test'};",'https://www.gstatic.com/firebasejs/**':FAKE}
PHONE=dict(now='2026-12-03T10:30:00',new_look=True,width=390,height=900,expand=False)

def blank(src,income):
    m=copy.deepcopy(src)
    m['personal']=[];m['purchases']=[];m['events']=[]
    m['tonyPaid']=0;m['tonyBase']=0;m['carlosPaid']=0;m['carlosBase']=0
    m['income']=income
    return m

def st():
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    for k in ('2026-09','2026-10'):
        m=S['months'][k]
        bills=sum(+b.get('amount') or 0 for b in m.get('bills') or [])
        tony=sum(+(p.get('shares') or {}).get('Tony') or 0 for p in m.get('purchases') or [])
        need=round(bills-tony,2)
        m['events']=list(m.get('events') or [])+[{'id':'settle'+k,'type':'tony','date':k+'-28','amount':need,'desc':'Transferencia a Tony'}]
        m['tonyPaid']=need
        for b in m.get('bills') or []:
            if +b.get('amount',0)>0: b['paid']=b['amount']
    octm=S['months']['2026-10']
    S['months']['2026-11']=blank(octm,[{'id':'i1','name':'Débito','amount':3000,'role':'debit'}])
    S['months']['2026-11']['bills']=[
        {'id':'bren','name':'Rent House','sheetKey':'renta','amount':800,'cat':'🏠 Hogar','paid':800},
        {'id':'btel','name':'Phone','sheetKey':'telefono','amount':60,'cat':'📡 Comunicaciones','paid':60},
        {'id':'bluz','name':'Electricity','sheetKey':'luz','amount':95.40,'cat':'🏠 Hogar','paid':95.40},
        {'id':'bcar','name':'Letra del carro','sheetKey':'letra','amount':511.25,'cat':'🚗 Transporte'},
    ]
    S['months']['2026-11']['events']=[{
        'id':'txbig','type':'tony','date':'2026-11-28','amount':955.40,'desc':'Transferencia a Tony',
        'bills':[{'id':'bren','prev':0},{'id':'btel','prev':0},{'id':'bluz','prev':0}]
    }]
    S['months']['2026-11']['tonyPaid']=955.40
    S['months']['2026-11']['purchases']=[{
        'id':'p1','store':'Costco','date':'2026-11-29','total':110.52,'method':'deb',
        'shares':{'Tony':55.26,'Carlos':0,'Yo':55.26}
    }]
    S['months']['2026-12']=blank(octm,[{'id':'i2','name':'Débito','amount':1844.04,'role':'debit'}])
    S['months']['2026-12']['bills']=[
        {'id':'dren','name':'Rent House','sheetKey':'renta','amount':800,'cat':'🏠 Hogar'},
        {'id':'dtel','name':'Phone','sheetKey':'telefono','amount':60,'cat':'📡 Comunicaciones'},
        {'id':'dluz','name':'Electricity','sheetKey':'luz','amount':95.40,'cat':'🏠 Hogar'},
        {'id':'dcar','name':'Letra del carro','sheetKey':'letra','amount':511.25,'cat':'🚗 Transporte'},
    ]
    return S

SNAP="""()=>{
  const snap=k=>{
    const m=S.months[k],c=calc(m),ti=tonyInfo(m);
    const letra=(m.bills||[]).find(b=>b.sheetKey==='letra'||/letra/i.test(b.name||''));
    const cr=typeof _v187!=='undefined'?_v187.tonyCarry(m):0;
    return {tonyDue:c.tonyDue,toTony:c.toTony,xfer:c.xfer,tony:c.tony,bills:c.bills,
      letraAmt:+(letra&&letra.amount||0),letraPaid:+(letra&&letra.paid||0),
      letraRem:Math.round(((+(letra&&letra.amount||0))-(+(letra&&letra.paid||0)))*100)/100,
      unapplied:ti.unapplied,food:ti.food,carry:cr,tonyRecv:c.tonyRecv||0,
      billIds:(m.bills||[]).map(b=>b.id+':'+(+b.amount)+'/'+(+b.paid||0))};
  };
  const pp=prevPend().filter(p=>p.c.tonyDue>0.005).map(p=>({k:p.k,tonyDue:p.c.tonyDue}));
  const thu=r2(calc(L()).tonyDue+prevPend().reduce((s,p)=>s+p.c.tonyDue,0));
  return {nov:snap('2026-11'),dec:snap('2026-12'),prevPend:pp,thuTony:thu,deb:debAvail(),cur:S.cur};
}"""

def go(pg):
    pg.evaluate("()=>{tab='ini';S.cur='2026-12';render()}")
    pg.wait_for_timeout(250)

# ---------- estado inicial: pendiente neto 455.99, letra 511.25, crédito 55.26 ----------
with app(ROOT,state=st(),routes=R,**PHONE) as pg:
    E=pg.evaluate;go(pg)
    check(E('CODE_V')>='v187','CODE_V')
    s=E(SNAP)
    check(abs(s['nov']['letraRem']-511.25)<0.01 and abs(s['nov']['unapplied']-55.26)<0.01,'nov letra 511.25 y crédito 55.26: '+str(s['nov']))
    check(abs(s['nov']['tonyDue']-455.99)<0.01,'nov pendiente neto 455.99: '+str(s['nov']['tonyDue']))
    check(s['prevPend'] and s['prevPend'][-1]['k']=='2026-11' and abs(s['prevPend'][-1]['tonyDue']-455.99)<0.01,'Por hacer: Nov 455.99')
    check(abs(s['dec']['bills']-1466.65)<0.01 and abs(s['dec']['letraAmt']-511.25)<0.01 and s['dec']['letraPaid']==0,'dic: cuentas y letra intactas')
    check(abs(s['dec']['tonyDue']-1466.65)<0.01 and s['dec']['carry']==0,'dic aún sin crédito')

    # diálogo por defecto (neto)
    E("()=>payDlg('tony','2026-11')");pg.wait_for_timeout(200)
    body=pg.inner_text('#dlg')
    check('Transferir a Tony' in body and 'Letra' in body and '511.25' in body.replace(',',''),'diálogo con letra: '+body[:500])
    check('Por cobrar Tony' in body and '55.26' in body.replace(',','') and '455.99' in body.replace(',','') or '455,99' in body,'neto 455.99 y crédito 55.26: '+body)
    check(E("!!document.getElementById('v187box')") and E("!!document.getElementById('v187full')"),'sale la opción')
    check('letra completa' in (E("document.getElementById('v187box').innerText") or '').lower(),'título habla de la letra: '+E("document.getElementById('v187box').innerText"))
    check(not E("document.getElementById('v187full').checked"),'por defecto apagada')
    check(abs(E("tonyTot()")-455.99)<0.01,'tonyTot por defecto 455.99: '+str(E("tonyTot()")))
    mark(pg,'dlg');pg.locator('#dlg').screenshot(path=os.path.join(SH,'v187-pagar-letra-completa-phone.png'))

    # activar opción → 511.25
    E("()=>{document.getElementById('v187full').checked=true;document.getElementById('v187full').dispatchEvent(new Event('change',{bubbles:true}));tonyTot()}")
    pg.wait_for_timeout(80)
    check(abs(E("tonyTot()")-511.25)<0.01,'con la opción, total 511.25: '+str(E("tonyTot()")))
    check('511.25' in pg.inner_text('#pa').replace(',','') or '511,25' in pg.inner_text('#pa'),'el rótulo del total es 511.25: '+pg.inner_text('#pa'))
    E("dlg().close()")

# ---------- camino por defecto: cobra 455.99 y liquida noviembre, dic no cambia ----------
with app(ROOT,state=st(),routes=R,**PHONE) as pg:
    E=pg.evaluate;go(pg);d0=E("debAvail()")
    E("()=>{payDlg('tony','2026-11')}");pg.wait_for_timeout(150)
    check(not E("document.getElementById('v187full').checked"),'default off')
    E("()=>{window.confirm=()=>true;doPay('tony','2026-11')}");pg.wait_for_timeout(250)
    s=E(SNAP)
    check(abs((d0-s['deb'])-455.99)<0.02,'débito −455.99: %s → %s'%(d0,s['deb']))
    check(abs(s['nov']['tonyDue'])<0.01 and abs(s['nov']['letraPaid']-511.25)<0.01,'nov liquidada, letra pagada')
    check(abs(s['dec']['tonyDue']-1466.65)<0.01 and s['dec']['carry']==0 and s['dec']['letraPaid']==0,'dic igual, sin crédito')
    check(not any(p['k']=='2026-11' for p in s['prevPend']),'nov ya no está en pendientes')
    ev=E("S.months['2026-11'].events.filter(e=>e.type==='tony'&&e.id!=='txbig')[0]")
    check(ev and abs(ev['amount']-455.99)<0.01,'evento tony 455.99: '+str(ev))

# ---------- camino con opción: cobra 511.25, letra pagada, 55.26 crédito en diciembre ----------
with app(ROOT,state=st(),routes=R,**PHONE) as pg:
    E=pg.evaluate;go(pg);d0=E("debAvail()")
    thu0=E("r2(calc(L()).tonyDue+prevPend().reduce((s,p)=>s+p.c.tonyDue,0))")
    E("()=>{payDlg('tony','2026-11')}");pg.wait_for_timeout(150)
    E("()=>{const b=document.getElementById('v187full');b.checked=true;b.dispatchEvent(new Event('change',{bubbles:true}));tonyTot()}")
    pg.wait_for_timeout(80)
    check(abs(E("tonyTot()")-511.25)<0.01,'total 511.25 al confirmar')
    E("()=>{window.confirm=()=>true;doPay('tony','2026-11')}");pg.wait_for_timeout(300)
    s=E(SNAP)
    check(abs((d0-s['deb'])-511.25)<0.02,'débito −511.25: %s → %s'%(d0,s['deb']))
    check(abs(s['nov']['tonyDue'])<0.01 and abs(s['nov']['letraPaid']-511.25)<0.01 and abs(s['nov']['letraAmt']-511.25)<0.01,'nov: letra pagada, pendiente 0')
    check(abs(s['nov']['carry'])<0.01,'el crédito no se queda en nov (se evitó el piso a 0)')
    check(abs(s['dec']['carry']-55.26)<0.01,'dic lleva 55.26: '+str(s['dec']))
    check(abs(s['dec']['unapplied']-55.26)<0.01,'Por cobrar Tony en dic 55.26')
    check(abs(s['dec']['letraAmt']-511.25)<0.01 and s['dec']['letraPaid']==0,'letra de dic NO se toca')
    check(abs(s['dec']['bills']-1466.65)<0.01,'cuentas de dic iguales')
    check(abs(s['dec']['tonyDue']-(1466.65-55.26))<0.02,'pendiente dic = cuentas − 55.26: '+str(s['dec']['tonyDue']))
    check(not any(p['k']=='2026-11' for p in s['prevPend']),'nov no reaparece en Por hacer')
    # no doble conteo: jueves = solo dic (1411.39), no 1411.39+55.26 ni 1466.65+0
    check(abs(s['thuTony']-s['dec']['tonyDue'])<0.02,'Resumen/Pendiente a Tony = solo el neto de dic: '+str(s['thuTony']))
    check(abs(s['thuTony']-(thu0-511.25))<0.05 or abs(s['thuTony']-(1466.65-55.26))<0.02,
          'jueves bajó por el crédito, no se suma otra vez: thu0=%s thu=%s'%(thu0,s['thuTony']))
    # visible este mes
    E("()=>{tab='mov';render();const c=document.getElementById('todocard');if(c)c.classList.remove('col')}");pg.wait_for_timeout(250)
    todo=pg.inner_text('#todocard') if pg.locator('#todocard').count() else pg.inner_text('body')
    check(('Por cobrar a Tony' in todo or 'Por cobrar Tony' in todo) and '55.26' in todo.replace(',','') and ('Nov' in todo or 'noviembre' in todo.lower() or '11' in todo),
          'Por hacer muestra el crédito: '+todo[:800])
    E("()=>payDlg('tony','2026-12')");pg.wait_for_timeout(200)
    d12=pg.inner_text('#dlg')
    check('Por cobrar Tony' in d12 and '55.26' in d12.replace(',','') and 'Letra' in d12,'diálogo de dic muestra Por cobrar Tony 55.26: '+d12[:600])
    # las cuentas de dic siguen y el crédito baja el total
    tot12=E("tonyTot()")
    check(abs(tot12-(1466.65-55.26))<0.05,'transferir dic ya descuenta 55.26: '+str(tot12))
    evc=E("S.months['2026-12'].events.filter(e=>e.type==='tonyCredit')")
    check(len(evc)==1 and abs(evc[0]['amount']-55.26)<0.01 and evc[0].get('from')=='2026-11','evento tonyCredit en dic: '+str(evc))
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

print('test_v187 OK',ok)
print(os.path.join(SH,'v187-pagar-letra-completa-phone.png'))
