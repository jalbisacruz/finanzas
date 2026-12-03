"""v189 (DATOS DE EJEMPLO): en Por hacer solo hay dos filas (Carlos y Tony) con
el total de este mes + meses anteriores, desglosado. Se puede cobrar o
transferir un monto parcial eligiendo el mes; no se puede pasar de lo
pendiente de ese mes.
python3 tests/test_v189.py
"""
import copy,os,subprocess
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

def settle(m,k):
    bills=sum(+b.get('amount') or 0 for b in m.get('bills') or [])
    tony=sum(+(p.get('shares') or {}).get('Tony') or 0 for p in m.get('purchases') or [])
    carlos=sum(+(p.get('shares') or {}).get('Carlos') or 0 for p in m.get('purchases') or [])
    need=round(bills-tony,2)
    ev=list(m.get('events') or [])
    if need>0.004:
        ev.append({'id':'settleT'+k,'type':'tony','date':k+'-28','amount':need,'desc':'Transferencia a Tony'})
        m['tonyPaid']=need
    if carlos>0.004:
        ev.append({'id':'settleC'+k,'type':'carlos','date':k+'-28','amount':round(carlos,2),'desc':'Pago de Carlos'})
        m['carlosPaid']=round(carlos,2)
    for b in m.get('bills') or []:
        if +b.get('amount',0)>0: b['paid']=b['amount']
    m['events']=ev
    return m

def st():
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    for k,m in list(S['months'].items()):
        if k not in ('2026-11','2026-12'):
            settle(m,k)
    octm=S['months'].get('2026-10') or next(iter(S['months'].values()))
    S['months']['2026-11']=blank(octm,[{'id':'i1','name':'Débito','amount':3000,'role':'debit'}])
    S['months']['2026-11']['bills']=[
        {'id':'bren','name':'Rent House','sheetKey':'renta','amount':800,'cat':'🏠 Hogar','paid':800},
        {'id':'btel','name':'Phone','sheetKey':'telefono','amount':60,'cat':'📡 Comunicaciones','paid':60},
        {'id':'bluz','name':'Electricity','sheetKey':'luz','amount':95.40,'cat':'🏠 Hogar','paid':95.40},
        {'id':'bcar','name':'Letra del carro','sheetKey':'letra','amount':511.25,'cat':'🚗 Transporte','paid':511.25},
    ]
    S['months']['2026-11']['purchases']=[{
        'id':'p1','store':'Costco','date':'2026-11-29','total':110.52,'method':'deb','mode':'eq',
        'who':['Yo','Tony'],'shares':{'Tony':55.26,'Carlos':0,'Yo':55.26}
    },{
        'id':'pcn','store':'Walmart','date':'2026-11-20','total':46.96,'method':'deb','mode':'eq',
        'who':['Yo','Carlos'],'shares':{'Tony':0,'Carlos':23.48,'Yo':23.48}
    }]
    S['months']['2026-11']['events']=[
        {'id':'txbig','type':'tony','date':'2026-11-28','amount':955.40,'desc':'Transferencia a Tony',
         'bills':[{'id':'bren','prev':0},{'id':'btel','prev':0},{'id':'bluz','prev':0}]},
        {'id':'txletra','type':'tony','date':'2026-12-03','amount':511.25,'desc':'Transferencia a Tony',
         'bills':[{'id':'bcar','prev':0}],'carryAmt':55.26,'carryTo':'2026-12'}
    ]
    S['months']['2026-11']['tonyPaid']=1466.65
    S['months']['2026-12']=blank(octm,[{'id':'i2','name':'Débito','amount':4000,'role':'debit'}])
    S['months']['2026-12']['bills']=[
        {'id':'dren','name':'Rent House','sheetKey':'renta','amount':800,'cat':'🏠 Hogar',
         'sheet':{'total':800,'sp':{'Joe':800,'Tony':0,'Carlos':0}}},
        {'id':'dtel','name':'Phone','sheetKey':'telefono','amount':60,'cat':'📡 Comunicaciones',
         'sheet':{'total':60,'sp':{'Joe':60,'Tony':0,'Carlos':0}}},
        {'id':'dluz','name':'Electricity','sheetKey':'luz','amount':95.40,'cat':'🏠 Hogar',
         'sheet':{'total':95.40,'sp':{'Joe':95.40,'Tony':0,'Carlos':0}}},
        {'id':'dcar','name':'Letra del carro','sheetKey':'letra','amount':511.25,'cat':'🚗 Transporte',
         'sheet':{'total':511.25,'sp':{'Joe':511.25,'Tony':0,'Carlos':0}}},
        {'id':'dseg','name':'Seguro','sheetKey':'seguro','amount':492.28,'cat':'🚗 Transporte',
         'sheet':{'total':492.28,'sp':{'Joe':492.28,'Tony':0,'Carlos':0}}},
    ]
    S['months']['2026-12']['purchases']=[{
        'id':'pcd','store':'Target','date':'2026-12-02','total':80,'method':'deb','mode':'eq',
        'who':['Yo','Carlos'],'shares':{'Tony':0,'Carlos':40,'Yo':40}
    }]
    S['months']['2026-12']['events']=[{
        'id':'cr1','type':'tonyCredit','date':'2026-12-03','amount':55.26,
        'from':'2026-11','fromPay':'txletra','desc':'Por cobrar Tony (compras de Nov 2026)'
    }]
    return S

def go_todo(pg):
    pg.evaluate("""()=>{S.cur='2026-12';tab='mov';render()}""")
    pg.wait_for_timeout(200)
    pg.evaluate("""()=>{const c=document.getElementById('todocard');if(c)c.classList.remove('col','defcol')}""")
    pg.wait_for_timeout(150)

SNAP="""()=>{
  const n=calc(S.months['2026-11']),d=calc(S.months['2026-12']);
  const cs=_v189.carlosSub('2026-12'),ts=_v189.tonySub('2026-12');
  const thu=r2(d.tonyDue+prevPend().reduce((s,p)=>s+p.c.tonyDue,0));
  return {nov:{tonyDue:n.tonyDue,carlosDue:n.carlosDue},
    dec:{bills:d.bills,tony:d.tony,tonyDue:d.tonyDue,carlosDue:d.carlosDue,xfer:d.xfer},
    cs,ts,thu,deb:debAvail(),
    pp:prevPend().map(p=>({k:p.k,t:p.c.tonyDue,c:p.c.carlosDue}))};
}"""

# ---------- filas combinadas, sin filas sueltas, sin doble conteo ----------
with app(ROOT,state=st(),routes=R,**PHONE) as pg:
    E=pg.evaluate
    check(E('CODE_V')>='v189','CODE_V')
    s=E(SNAP)
    check(abs(s['dec']['bills']-1958.93)<0.01 and abs(s['dec']['tonyDue']-1903.67)<0.02,'dic 1958.93-55.26=1903.67: '+str(s['dec']))
    check(abs(s['ts']['tot']-1903.67)<0.02 and abs(s['ts']['here']-1903.67)<0.02,'Tony combinado 1903.67 (sin sumar el crédito otra vez): '+str(s['ts']))
    check(abs(s['cs']['tot']-63.48)<0.02 and abs(s['cs']['here']-40)<0.01,'Carlos combinado 40+23.48=63.48: '+str(s['cs']))
    check(abs(s['thu']-1903.67)<0.02,'jueves = solo el neto de dic, no doble conteo: '+str(s['thu']))

    go_todo(pg)
    todo=E("(()=>{const c=document.getElementById('todocard');return c?c.innerText:''})()")
    check(not E("!!document.getElementById('v188tonycr')"),'no está la fila suelta Por cobrar a Tony')
    check('Cobrar a Carlos' not in todo,'no está la fila suelta de Nov de Carlos: '+todo[:800])
    info=E("""()=>{
      const t=document.getElementById('v189tony'),c=document.getElementById('v189carlos');
      const rows=[...document.querySelectorAll('#todocard .row')].map(r=>r.innerText.replace(/\\s+/g,' ').trim());
      return {tony:t?t.innerText:'',carlos:c?c.innerText:'',
        tonyAmt:t&&t.querySelector('b')?t.querySelector('b').innerText:'',
        carlosAmt:c&&c.querySelector('b')?c.querySelector('b').innerText:'',
        nPay:document.querySelectorAll('#todocard button.pay').length, rows};
    }""")
    check('Transferir a Tony' in info['tony'] and ('1,903.67' in info['tonyAmt'] or '1903.67' in info['tonyAmt'].replace(',','')),
          'una fila Transferir a Tony 1903.67: '+str(info))
    check(('1,958.93' in info['tony'] or '1958.93' in info['tony'].replace(',','')) and '55.26' in info['tony'].replace(',','')
          and 'compras de' in info['tony'].lower() and ('Nov' in info['tony'] or 'nov' in info['tony'].lower()),
          'desglose Tony con cuentas y crédito de Nov: '+info['tony'])
    check('Carlos te debe' in info['carlos'] and ('63.48' in info['carlosAmt'].replace(',','') or '63,48' in info['carlosAmt']),
          'una fila Carlos te debe 63.48: '+str(info))
    check('Este mes' in info['carlos'] and '40.00' in info['carlos'].replace(',','') and '23.48' in info['carlos'].replace(',','')
          and ('Pendiente de' in info['carlos']),
          'desglose Carlos este mes + Nov: '+info['carlos'])
    # solo dos botones de pago (Transferir / Cobrar); no filas extra de meses anteriores
    check(info['nPay']==2,'solo dos botones Cobrar/Transferir: '+str(info['nPay'])+' '+str(info['rows']))

    mark(pg)
    pg.locator('#todocard').screenshot(path=os.path.join(SH,'v189-por-hacer-phone.png'))

    # diálogo de cobro parcial a Carlos, mes Nov
    E("()=>payDlg('carlos','2026-11')");pg.wait_for_timeout(200)
    body=pg.inner_text('#dlg')
    check('Cobrar a Carlos' in body and E("!!document.getElementById('v189mes')"),'diálogo con selector de mes: '+body[:500])
    check(E("document.getElementById('v189mes').value")=='2026-11','mes por defecto Nov')
    opts=E("[...document.getElementById('v189mes').options].map(o=>o.value+':'+o.text)")
    check(any('2026-11' in o for o in opts) and any('2026-12' in o for o in opts),'Nov y Dic en el selector: '+str(opts))
    val=E("r2(document.getElementById('pa').value)")
    check(abs(val-23.48)<0.01,'monto por defecto = pendiente de Nov 23.48: '+str(val))
    mark(pg,'dlg')
    pg.locator('#dlg').screenshot(path=os.path.join(SH,'v189-pago-parcial-phone.png'))

    # no se puede pasar de lo de Nov
    over=E("""()=>{
      let msg=null;const a=window.alert;window.alert=m=>{msg=String(m)}; 
      document.getElementById('pa').value='100';
      doPay('carlos','2026-11');
      window.alert=a;return msg;
    }""")
    check(over and '23.48' in over.replace(',',''),'aviso si se pasa del mes: '+str(over))
    check(abs(E("calc(S.months['2026-11']).carlosDue")-23.48)<0.01,'no se guardó el exceso')

    E("()=>{document.getElementById('pa').value='10';window.confirm=()=>true;doPay('carlos','2026-11')}")
    pg.wait_for_timeout(250)

# ---------- tras el parcial de $10 a Nov, Dic no se toca ----------
with app(ROOT,state=st(),routes=R,**PHONE) as pg:
    E=pg.evaluate
    E("()=>{payDlg('carlos','2026-11');document.getElementById('pa').value='10';window.confirm=()=>true;doPay('carlos','2026-11')}")
    pg.wait_for_timeout(250)
    s=E(SNAP)
    check(abs(s['nov']['carlosDue']-13.48)<0.02,'Nov Carlos baja a 13.48: '+str(s['nov']))
    check(abs(s['dec']['carlosDue']-40)<0.01,'Dic Carlos sigue en 40: '+str(s['dec']))
    check(abs(s['cs']['tot']-53.48)<0.02 and abs(s['cs']['here']-40)<0.01,'total combinado 53.48: '+str(s['cs']))
    ev=E("S.months['2026-11'].events.filter(e=>e.type==='carlos'&&e.amount===10)")
    check(len(ev)==1 and ev[0].get('date'),'el cobro de 10 queda en Nov con fecha: '+str(ev))
    evD=E("S.months['2026-12'].events.filter(e=>e.type==='carlos')")
    check(len(evD)==0,'Dic no tiene cobro de Carlos')
    go_todo(pg)
    carlos=E("(()=>{const c=document.getElementById('v189carlos');return c?c.innerText:''})()")
    check('13.48' in carlos.replace(',','') and '40.00' in carlos.replace(',','') and ('53.48' in carlos.replace(',','') or '53,48' in carlos),
          'Por hacer actualiza el desglose: '+carlos)

    # transferencia parcial a Tony, aplicada a Dic
    E("()=>payDlg('tony','2026-12')");pg.wait_for_timeout(200)
    check(E("document.getElementById('v189mes').value")=='2026-12','selector en Dic')
    check(abs(E("r2(document.getElementById('v189amt').value)")-1903.67)<0.02,'monto por defecto 1903.67')
    bills0=E("S.months['2026-12'].bills.map(b=>({id:b.id,paid:+b.paid||0}))")
    E("()=>{document.getElementById('v189amt').value='200';document.getElementById('v189amt').dataset.dirty='1';window.confirm=()=>true;doPay('tony','2026-12')}")
    pg.wait_for_timeout(250)
    s=E(SNAP)
    check(abs(s['dec']['tonyDue']-1703.67)<0.02,'Dic Tony baja a 1703.67: '+str(s['dec']['tonyDue']))
    check(abs(s['dec']['xfer']-200)<0.01,'xfer de Dic = 200')
    check(abs(s['nov']['tonyDue'])<0.01,'Nov Tony no se toca')
    check(abs(s['ts']['tot']-1703.67)<0.02,'combinado Tony 1703.67')
    check(abs(s['thu']-1703.67)<0.02,'jueves sigue el neto, sin doble conteo: '+str(s['thu']))
    ev=E("S.months['2026-12'].events.filter(e=>e.type==='tony'&&e.amount===200)")
    check(len(ev)==1 and ev[0].get('partial') and ev[0].get('date'),'parcial de 200 en Dic con fecha: '+str(ev))
    bills1=E("S.months['2026-12'].bills.map(b=>({id:b.id,paid:+b.paid||0}))")
    check(bills0==bills1,'las cuentas de Dic no se marcan pagadas en un parcial: '+str(bills1))
    # el crédito sigue aplicando (no se perdió ni se sumó otra vez)
    check(abs(s['dec']['tony']-55.26)<0.01,'el crédito de 55.26 sigue en Dic')

    # no se puede transferir de más en Dic
    E("()=>payDlg('tony','2026-12')");pg.wait_for_timeout(150)
    over=E("""()=>{
      let msg=null;const a=window.alert;window.alert=m=>{msg=String(m)};
      document.getElementById('v189amt').value='9999';document.getElementById('v189amt').dataset.dirty='1';
      doPay('tony','2026-12');window.alert=a;return msg;
    }""")
    check(over and ('1,703.67' in over or '1703.67' in over.replace(',','')),'aviso si se pasa de Dic: '+str(over))
    check(abs(E("calc(S.months['2026-12']).tonyDue")-1703.67)<0.02,'no se guardó el exceso de Tony')

    # pago completo de lo que queda de Carlos en Nov (13.48): Dic intacto
    E("()=>{payDlg('carlos','2026-11');document.getElementById('pa').value='13.48';doPay('carlos','2026-11')}")
    pg.wait_for_timeout(250)
    s=E(SNAP)
    check(abs(s['nov']['carlosDue'])<0.01,'Nov Carlos queda en 0')
    check(abs(s['dec']['carlosDue']-40)<0.01 and abs(s['cs']['tot']-40)<0.02,'queda solo este mes 40: '+str(s['cs']))
    go_todo(pg)
    carlos=E("(()=>{const c=document.getElementById('v189carlos');return c?c.innerText:''})()")
    check('40.00' in carlos.replace(',','') and '13.48' not in carlos.replace(',',''),
          'Por hacer ya no muestra Nov de Carlos: '+carlos)

    # pago completo de lo que queda a Tony en Dic (camino normal, con cuentas)
    d0=E("debAvail()")
    E("()=>payDlg('tony','2026-12')");pg.wait_for_timeout(200)
    check(abs(E("tonyTot()")-1703.67)<0.05,'tonyTot del resto 1703.67')
    E("()=>{window.confirm=()=>true;doPay('tony','2026-12')}")
    pg.wait_for_timeout(250)
    s=E(SNAP)
    check(abs(s['dec']['tonyDue'])<0.02,'Dic Tony queda en 0: '+str(s['dec']['tonyDue']))
    paid=E("S.months['2026-12'].bills.every(b=>!(+b.amount)||(+b.paid||0)+0.005>=+b.amount)")
    check(paid,'en el pago completo las cuentas de Dic quedan pagadas')
    check(E("debAvail()")<d0,'el débito bajó con la transferencia completa')
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

print('test_v189 OK',ok)
for n in ('v189-por-hacer-phone.png','v189-pago-parcial-phone.png'):
    print(os.path.join(SH,n))
