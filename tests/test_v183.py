"""v183 (DATOS DE EJEMPLO): EarlyPay del 3/12 ya va en el cheque cobrado ese día;
la caja azul del próximo (17/12) sigue en OnePay $0 y A cobrar completo, y lo dice claro.
python3 tests/test_v183.py
"""
import copy,os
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
Ro=dict(R);Ro['**/v183.js']='/* antes */'

def dec():
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    octm=S['months']['2026-10']
    S['months']['2026-11']=copy.deepcopy(octm)
    S['months']['2026-11']['personal']=[];S['months']['2026-11']['purchases']=[];S['months']['2026-11']['events']=[]
    S['months']['2026-12']=copy.deepcopy(octm)
    S['months']['2026-12']['income']=[{'id':'i1','name':'Débito','amount':1844.04,'role':'debit'}]
    S['months']['2026-12']['personal']=[];S['months']['2026-12']['purchases']=[];S['months']['2026-12']['events']=[
        {'id':'wm3','type':'income','date':'2026-12-03','amount':524.12,'concept':'🏪 Walmart','desc':'Walmart','method':'deb'},
        {'id':'ep3','type':'income','date':'2026-12-03','amount':87.31,'concept':'OnePay','desc':'EarlyPay','method':'deb'},
    ]
    S['incCats']=list(S.get('incCats') or [])+['OnePay','🏪 Walmart']
    S['checks']=[{'id':'yw3','amount':680.15,'date':'2026-12-03','status':'deposited'},{'id':'yw10','amount':0,'amtPending':True,'date':'2026-12-10','status':'pending'}]
    S['wm']={'anchor':'2026-11-05','est':865.79,'chk':{'2026-12-17':865.79},
             'paid':{'2026-11-05':226.51,'2026-11-19':800,'2026-12-03':524.12}}
    return S

PHONE=dict(now='2026-12-03T10:00:00',new_look=True,width=390,height=900,expand=False)

def go(pg):
    E=pg.evaluate
    E("""()=>{tab='ini';render();scrollTo(0,0);
      ['plancard','herocard','chkcard'].forEach(id=>{const e=document.getElementById(id);if(e)e.classList.remove('col')});
    }""");pg.wait_for_timeout(300)
    return E

# ---------- ANTES: Plan del mes sí muestra el EarlyPay 3/12; la caja azul dice OnePay $0 y no lo explica ----------
with app(ROOT,state=dec(),routes=Ro,**PHONE) as pg:
    E=go(pg)
    check(E("wmNext()")=='2026-12-17','próximo es 17/12: '+str(E("wmNext()")))
    check(abs(E("epCycleSum()")or 0)<0.01,'ciclo del 17/12 sin OnePay: '+str(E("epCycleSum()")))
    check(abs(E("wmGross('2026-12-17')")-865.79)<0.01,'estimado 17/12')
    check(E("v138Payday('2026-12-03')")=='2026-12-03','EarlyPay 3/12 va al cheque del 3/12')
    w=pg.inner_text('#wmhero') if pg.locator('#wmhero').count() else ''
    check('865.79' in w.replace(',','') and 'Cobrado con OnePay' in w and '$0.00' in w,'ANTES caja: OnePay $0: '+w)
    check('A cobrar' in w and '865.79' in w.replace(',',''),'ANTES A cobrar completo: '+w)
    check('ya incluido' not in w and '3/12' not in w and '87.31' not in w,'ANTES no explica el EarlyPay del 3/12: '+w)
    pl=E("(document.getElementById('plancard')||{}).textContent||''")
    check('87.31' in pl.replace(',','') and 'EarlyPay' in pl,'Plan del mes sí muestra EarlyPay 3/12: '+pl[:500])
    check('87.31' in pl.replace(',','') and ('524.12' in pl.replace(',','') or '1,291.58' in pl or '1291.58' in pl.replace(',','')),'Real cobrado incluye Walmart+EarlyPay: '+pl[:500])

# ---------- DESPUÉS: mismos montos (sin descontar dos veces) + la caja lo explica ----------
with app(ROOT,state=dec(),routes=R,**PHONE) as pg:
    E=go(pg)
    check(E('CODE_V')>='v183','CODE_V')
    check(E("wmNext()")=='2026-12-17','próximo sigue 17/12')
    check(abs(E("epCycleSum()")or 0)<0.01,'sigue sin OnePay en el ciclo del 17/12')
    check(abs(E("wmAmt('2026-12-17')")-865.79)<0.01,'el 17/12 no se reduce (no hay doble descuento)')
    check(abs(E("wmGross('2026-12-17')")-865.79)<0.01,'bruto 17/12 intacto')
    w=pg.inner_text('#wmhero')
    check('Cobrado con OnePay' in w and '$0.00' in w,'OnePay del próximo sigue en $0: '+w)
    check('A cobrar' in w and '865.79' in w.replace(',',''),'A cobrar sigue ~$865.79: '+w)
    check(E("!!document.getElementById('epsettled')"),'línea de aclaración')
    note=pg.inner_text('#epsettled')
    check('87.31' in note.replace(',','') and 'EarlyPay' in note,'muestra el EarlyPay 3/12: '+note)
    check('ya incluido' in note and ('3/12' in note or '3 dic' in note.lower() or 'dic' in note.lower() or '12' in note),'explica que ya va en el cheque del 3/12: '+note)
    pl=E("(document.getElementById('plancard')||{}).textContent||''")
    check('87.31' in pl.replace(',','') and 'EarlyPay' in pl,'Plan del mes no cambia: '+pl[:400])
    # Real cobrado = 680.15 + 524.12 + 87.31 = 1291.58, una sola vez
    real=E("(planNums()||{}).real")
    d138=E("v138Data(planNums()).real")
    check(abs((d138 or real)-1291.58)<0.05,'Real cobrado 1291.58 una vez: '+str(d138 or real))
    # un OnePay NUEVO (después del 3/12) sí baja el 17/12
    E("()=>{S.months['2026-12'].events.push({id:'epNew',type:'income',date:'2026-12-04',amount:50,concept:'OnePay',desc:'nuevo',method:'deb'});save();render()}")
    pg.wait_for_timeout(200)
    check(abs(E("epCycleSum()")-50)<0.01,'el OnePay del 4/12 sí va al ciclo del 17/12')
    check(abs(E("wmAmt('2026-12-17')")-815.79)<0.01,'A cobrar / neto 865.79-50: '+str(E("wmAmt('2026-12-17')")))
    w2=pg.inner_text('#wmhero')
    check('50.00' in w2.replace(',','') and '815.79' in w2.replace(',','') and '87.31' in w2.replace(',',''),'nuevo OnePay reduce A cobrar; el del 3/12 se queda en la nota: '+w2)

    # screenshot: volver al caso de Joe (sin el de $50)
    E("()=>{S.months['2026-12'].events=S.months['2026-12'].events.filter(e=>e.id!=='epNew');chkEdit=false;save();tab='ini';render()}")
    pg.wait_for_timeout(250)
    E("()=>{const e=document.getElementById('herocard')||document.getElementById('wmhero');if(e){e.scrollIntoView({block:'center'});const c=e.closest('.card')||e;c.scrollIntoView({block:'start'})}}")
    pg.wait_for_timeout(150)
    mark(pg,'v')
    box=pg.locator('#herocard') if pg.locator('#herocard').count() else pg.locator('#wmhero')
    box.screenshot(path=os.path.join(SH,'v183-caja-azul-earlypay-phone.png'))
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

print('test_v183 OK',ok)
print(os.path.join(SH,'v183-caja-azul-earlypay-phone.png'))
