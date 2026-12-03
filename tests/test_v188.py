"""v188 (DATOS DE EJEMPLO): en Por hacer, el crédito de Tony es una fila como
«Cobrar a Carlos»; el cierre sigue siendo cuentas − crédito (sin doble conteo).
En informes, lo pendiente de Carlos de meses anteriores se suma desglosado, y
se ve de dónde sale cada cifra de Tony (incluido si la letra de Nov se pagó
completa y el crédito pasó a este mes).
python3 tests/test_v188.py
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
def pdftext(pg,who,k,path):
    with pg.expect_download(timeout=20000) as d: pg.evaluate("([w,k])=>pdfDl(w,k)",[who,k])
    d.value.save_as(path)
    return subprocess.run(['pdftotext','-layout',path,'-'],capture_output=True,text=True).stdout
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
    # 800+60+95.40+511.25+492.28 = 1958.93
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

with app(ROOT,state=st(),routes=R,**PHONE) as pg:
    E=pg.evaluate
    check(E('CODE_V')>='v188','CODE_V')
    nums=E("""()=>{
      const n=calc(S.months['2026-11']),d=calc(S.months['2026-12']);
      const exT=_v188.explainTony('2026-12'),exC=_v188.explainCarlos('2026-12');
      return {nov:{tonyDue:n.tonyDue,carlosDue:n.carlosDue,letraPaid:(S.months['2026-11'].bills.find(b=>b.id==='bcar')||{}).paid},
        dec:{bills:d.bills,tony:d.tony,tonyDue:d.tonyDue,carlosDue:d.carlosDue,xfer:d.xfer},
        exT,exC,pp:prevPend().map(p=>({k:p.k,t:p.c.tonyDue,c:p.c.carlosDue}))};
    }""")
    check(abs(nums['dec']['bills']-1958.93)<0.01,'cuentas dic 1958.93: '+str(nums['dec']['bills']))
    check(abs(nums['dec']['tony']-55.26)<0.01,'tony dic = crédito 55.26: '+str(nums['dec']['tony']))
    check(abs(nums['dec']['tonyDue']-1903.67)<0.02,'cierre 1958.93-55.26=1903.67: '+str(nums['dec']['tonyDue']))
    check(abs(nums['nov']['carlosDue']-23.48)<0.01,'Carlos Nov 23.48: '+str(nums['nov']['carlosDue']))
    check(abs(nums['dec']['carlosDue']-40)<0.01,'Carlos Dic 40: '+str(nums['dec']['carlosDue']))
    check(abs(nums['exC']['here']-40)<0.01 and abs(nums['exC']['tot']-63.48)<0.02 and nums['exC']['prev'] and abs(nums['exC']['prev'][0]['a']-23.48)<0.01,
          'desglose Carlos 40+23.48=63.48: '+str(nums['exC']))
    check(abs(nums['nov']['tonyDue'])<0.01,'nov liquidado con Tony (crédito ya en dic)')
    # no se cuenta dos veces: prevPend no suma el crédito como deuda a Tony
    check(not any(p['k']=='2026-12' for p in nums['pp']),'dic no está en prevPend')
    check(any(p['k']=='2026-11' and abs(p['c']-23.48)<0.01 and p['t']<0.01 for p in nums['pp']),
          'Por hacer: solo queda Carlos de Nov, no la letra: '+str(nums['pp']))

    go_todo(pg)
    todo=pg.evaluate("(()=>{const c=document.getElementById('todocard');return c?c.innerText:''})()")
    row=E("(()=>{const r=document.getElementById('v188tonycr');return r?r.innerText:''})()")
    check('Por cobrar a Tony' in row and '55.26' in row.replace(',',''),'fila Por cobrar a Tony $55.26: '+row)
    check('Pendientes de meses anteriores' in row and ('Nov' in row or 'nov' in row.lower()),'origen Nov + pendientes: '+row)
    check('se resta en el cierre' in row.lower() and ('Dic' in row or 'dic' in row.lower()),'nota se resta en el cierre: '+row)
    check('Cobrar' not in row and 'Transferir' not in row,'la fila de crédito no tiene botón de pago: '+row)
    # la fila chiquita de v187 ya no está
    check(not E("!!document.getElementById('v187note')"),'se quitó la nota chica de v187')
    # Carlos sigue en su fila propia
    check('Cobrar a Carlos' in todo and '23.48' in todo.replace(',','') and 'Pendientes de meses anteriores' in todo,'fila Cobrar a Carlos Nov 23.48: '+todo[:900])
    # Cierre: total y origen, sin doble conteo (el 55.26 no se suma al 1903.67)
    check('Cierre' in todo and ('Dic' in todo or 'dic' in todo.lower()),'hay Cierre Dic')
    check('1,903.67' in todo or '1903.67' in todo.replace(',',''),'total a transferir 1,903.67: '+todo)
    check('1,958.93' in todo or '1958.93' in todo.replace(',','') ,'cuentas 1,958.93 en el cierre')
    check('compras de' in todo.lower() and ('Nov' in todo or 'nov' in todo.lower()) and '55.26' in todo.replace(',','')
          ,'cierre nombra el origen del crédito: '+todo)
    # Carlos en el cierre: este mes 40 + pendiente Nov 23.48 = 63.48, el botón sigue siendo de este mes
    brk=E("(()=>{const x=document.getElementById('v188carlosbrk');return x?x.innerText:''})()")
    check('Este mes' in brk and ('40.00' in brk.replace(',','') or '$40' in brk),
          'cierre desglosa Este mes de Carlos: '+brk)
    check('Pendiente de' in brk and '23.48' in brk.replace(',','') and ('63.48' in brk.replace(',','') or '63,48' in brk),
          'cierre: Pendiente de Nov + total 63.48: '+brk)
    # el monto grande de Carlos en Cierre sigue siendo este mes (40), no el total mezclado
    carlos_cierre=E("""()=>{
      const rows=[...document.querySelectorAll('#todocard .row')];
      const r=rows.find(x=>/Carlos te debe/.test(x.innerText||''));
      const b=r&&r.querySelector('b');
      return {txt:r?r.innerText:'',amt:b?b.innerText:''};
    }""")
    check('40.00' in carlos_cierre['amt'].replace(',','') or '40' in carlos_cierre['amt'],
          'el monto de Cierre Carlos sigue siendo este mes: '+str(carlos_cierre))

    mark(pg)
    pg.locator('#todocard').screenshot(path=os.path.join(SH,'v188-por-hacer-phone.png'))

    # textos cortos
    tx=E("msgShort('tony','2026-12')")
    check('Cuentas de Tony' in tx and ('1,958.93' in tx or '1958.93' in tx.replace(',','')),'texto Tony: cuentas: '+tx)
    check('Por cobrar Tony' in tx and 'compras de' in tx and '55.26' in tx.replace(',','') and ('Nov' in tx or 'nov' in tx.lower()),
          'texto Tony: origen del crédito: '+tx)
    check('Total a transferir' in tx and ('1,903.67' in tx or '1903.67' in tx.replace(',','')),'texto Tony: total 1903.67')
    check('letra completa' in tx.lower() and '511.25' in tx.replace(',','') and '55.26' in tx.replace(',',''),
          'texto Tony: letra de Nov pagada completa: '+tx)

    cx=E("msgShort('carlos','2026-12')")
    check('Este mes' in cx and ('$40.00' in cx or '40.00' in cx.replace(',','')),'texto Carlos este mes: '+cx)
    check('Pendiente de' in cx and '23.48' in cx.replace(',','') and ('63.48' in cx.replace(',','') or '63,48' in cx),
          'texto Carlos desglosado 40+23.48=63.48: '+cx)
    check('TOTAL:' in cx and ('63.48' in cx.replace(',','') or '63,48' in cx),'TOTAL del mensaje usa el total con meses anteriores: '+cx)

    # Resumen (Reportes)
    E("()=>{tab='rep';render()}");pg.wait_for_timeout(250)
    E("()=>{const c=document.getElementById('v188rep');if(c)c.classList.remove('col','defcol')}")
    rep=pg.inner_text('#v188rep') if pg.locator('#v188rep').count() else ''
    check('Cuentas de Tony' in rep and '55.26' in rep.replace(',','') and ('1,903.67' in rep or '1903.67' in rep.replace(',','')),
          'Resumen muestra el origen Tony: '+rep)
    check('Pendiente de' in rep and '23.48' in rep.replace(',','') and 'Este mes' in rep,'Resumen desglosa Carlos: '+rep)
    check('letra completa' in rep.lower(),'Resumen menciona la letra pagada: '+rep)
    mark(pg)
    loc=pg.locator('#v188rep')
    loc.scroll_into_view_if_needed()
    loc.screenshot(path=os.path.join(SH,'v188-resumen-phone.png'))

    # PDFs
    pdfj=pdftext(pg,'mes','2026-12',os.path.join(SH,'v188-joe.pdf'))
    pdft=pdftext(pg,'tony','2026-12',os.path.join(SH,'v188-tony.pdf'))
    pdfc=pdftext(pg,'carlos','2026-12',os.path.join(SH,'v188-carlos.pdf'))
    for name,txt in [('Joe',pdfj),('Tony',pdft)]:
        check('Cuentas de Tony' in txt or 'Tony' in txt,'PDF %s menciona cuentas/Tony: '%name+txt[:400])
        check('55.26' in txt.replace(',','') and 'compras' in txt.lower() and ('Nov' in txt or 'nov' in txt.lower()),
              'PDF %s nombra el crédito de Nov: '%name+txt)
        check('1,903.67' in txt or '1903.67' in txt.replace(',','') or '1.903,67' in txt,
              'PDF %s total 1903.67: '%name+txt)
        check('letra' in txt.lower() and '511.25' in txt.replace(',',''),'PDF %s letra pagada: '%name+txt)
    check('Este mes' in pdfj and '23.48' in pdfj.replace(',','') and ('63.48' in pdfj.replace(',','') or '63,48' in pdfj),
          'PDF de Joe desglosa Carlos: '+pdfj)
    check('Este mes' in pdfc and '23.48' in pdfc.replace(',','') and ('63.48' in pdfc.replace(',','') or '63,48' in pdfc),
          'PDF de Carlos desglosa pendiente de Nov + este mes: '+pdfc)
    # un mes anterior no arrastra el desglose de dic
    cxn=E("msgShort('carlos','2026-11')")
    check('63.48' not in cxn.replace(',','') and 'Este mes $40' not in cxn,'el mensaje de Nov no mezcla a Dic: '+cxn)

    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

print('test_v188 OK',ok)
for n in ('v188-por-hacer-phone.png','v188-resumen-phone.png'):
    print(os.path.join(SH,n))
