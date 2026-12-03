"""v184 (DATOS DE EJEMPLO): la caja azul solo muestra EarlyPay/OnePay del mes actual
(America/New_York). Los de noviembre no salen en diciembre; A cobrar no cambia.
python3 tests/test_v184.py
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
Ro=dict(R);Ro['**/v184.js']='/* antes */'

def dec(extra=None,est=778.48):
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    octm=S['months']['2026-10']
    S['months']['2026-11']=copy.deepcopy(octm)
    S['months']['2026-11']['personal']=[];S['months']['2026-11']['purchases']=[]
    S['months']['2026-11']['events']=[
        {'id':'ep21','type':'income','date':'2026-11-21','amount':159.53,'concept':'OnePay','desc':'EarlyPay 21','method':'deb'},
        {'id':'ep23','type':'income','date':'2026-11-23','amount':40.00,'concept':'OnePay','desc':'EarlyPay 23','method':'deb'},
    ]
    S['months']['2026-12']=copy.deepcopy(octm)
    S['months']['2026-12']['income']=[{'id':'i1','name':'Débito','amount':1844.04,'role':'debit'}]
    S['months']['2026-12']['personal']=[];S['months']['2026-12']['purchases']=[]
    ev=[{'id':'wm3','type':'income','date':'2026-12-03','amount':524.12,'concept':'🏪 Walmart','desc':'Walmart','method':'deb'}]
    if extra:ev.extend(extra)
    S['months']['2026-12']['events']=ev
    S['incCats']=list(S.get('incCats') or [])+['OnePay','🏪 Walmart']
    S['checks']=[{'id':'yw3','amount':680.15,'date':'2026-12-03','status':'deposited'},
                 {'id':'yw10','amount':0,'amtPending':True,'date':'2026-12-10','status':'pending'}]
    S['wm']={'anchor':'2026-11-05','est':est,'chk':{'2026-12-17':est},
             'paid':{'2026-11-05':226.51,'2026-11-19':800,'2026-12-03':524.12}}
    return S

PHONE=dict(now='2026-12-03T10:00:00',new_look=True,width=390,height=900,expand=False)

def go(pg):
    E=pg.evaluate
    E("""()=>{chkEdit=false;tab='ini';render();scrollTo(0,0);
      const e=document.getElementById('herocard');if(e)e.classList.remove('col');
    }""");pg.wait_for_timeout(300)
    return E

# ---------- ANTES: las notas de noviembre sí salen en diciembre ----------
with app(ROOT,state=dec(),routes=Ro,**PHONE) as pg:
    E=go(pg)
    check(E("wmNext()")=='2026-12-17','próximo 17/12')
    check(abs(E("epCycleSum()")or 0)<0.01,'OnePay del 17/12 sigue en 0 (nov ya iba en el 3/12)')
    check(abs(E("wmGross('2026-12-17')")-778.48)<0.01,'estimado base 778.48')
    check(abs(E("wmAmt('2026-12-17')")-778.48)<0.01,'A cobrar 778.48, sin descontar nov')
    w=pg.inner_text('#wmhero')
    check('Cobrado con OnePay' in w and '$0.00' in w and '778.48' in w.replace(',','') and 'A cobrar' in w,'caja: OnePay 0 A cobrar 778.48: '+w)
    note=E("(document.getElementById('epsettled')||{}).innerText||''")
    check('159.53' in note.replace(',','') and '21/11' in note and '40.00' in note.replace(',','') and '23/11' in note,
          'ANTES se ven EarlyPay de noviembre: '+note)

# ---------- DESPUÉS: noviembre no se lista; A cobrar igual; un EarlyPay de diciembre sí se ve ----------
extra=[{'id':'ep01','type':'income','date':'2026-12-01','amount':10,'concept':'OnePay','desc':'EarlyPay dic','method':'deb','applyTo':'same','applyPick':1}]
with app(ROOT,state=dec(extra=extra),routes=R,**PHONE) as pg:
    E=go(pg)
    check(E('CODE_V')>='v184','CODE_V')
    check(E("_v184.epCalMonth()")=='2026-12','mes calendario NY: '+str(E("_v184.epCalMonth()")))
    check(abs(E("epCycleSum()")or 0)<0.01,'ciclo del 17/12 sigue en 0')
    check(abs(E("wmAmt('2026-12-17')")-778.48)<0.01,'A cobrar no cambia (778.48)')
    w=pg.inner_text('#wmhero')
    check('Cobrado con OnePay' in w and '$0.00' in w and 'A cobrar' in w and '778.48' in w.replace(',',''),'OnePay $0 y A cobrar 778.48: '+w)
    note=E("(document.getElementById('epsettled')||{}).innerText||''")
    check('159.53' not in note.replace(',','') and '21/11' not in note and '23/11' not in note and '40.00' not in note.replace(',',''),
          'ya no salen los de noviembre: '+note)
    check('10.00' in note.replace(',','') and ('01/12' in note or '1/12' in note) and 'ya incluido' in note,
          'sí se ve el EarlyPay de diciembre: '+note)


# ---------- un EarlyPay de diciembre al próximo sí baja A cobrar; los de nov no ----------
with app(ROOT,state=dec(extra=[{'id':'epn','type':'income','date':'2026-12-01','amount':50,'concept':'OnePay','desc':'nuevo','method':'deb','applyTo':'next'}],est=778.48),routes=R,**PHONE) as pg:
    E=go(pg)
    check(abs(E("epCycleSum()")-50)<0.01,'diciembre applyTo next sí va al 17/12')
    check(abs(E("wmAmt('2026-12-17')")-728.48)<0.01,'A cobrar 778.48-50: '+str(E("wmAmt('2026-12-17')")))
    w=pg.inner_text('#wmhero')
    check('50.00' in w.replace(',','') and '728.48' in w.replace(',','') and '159.53' not in w.replace(',',''),
          'OnePay del mes / A cobrar; noviembre no se lista: '+w)
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

# mismo caso que Joe (solo nov, sin el de diciembre): captura ya tomada; comprobar ausencia total de nota
with app(ROOT,state=dec(),routes=R,**PHONE) as pg:
    E=go(pg)
    check(not E("!!document.getElementById('epsettled')"),'sin notas si no hay EarlyPay de diciembre')
    check(abs(E("wmAmt('2026-12-17')")-778.48)<0.01,'A cobrar sigue 778.48')
    E("()=>{chkEdit=false;render();const e=document.getElementById('herocard')||document.getElementById('wmhero');if(e)e.scrollIntoView({block:'start'})}")
    pg.wait_for_timeout(150)
    mark(pg,'v')
    box=pg.locator('#herocard') if pg.locator('#herocard').count() else pg.locator('#wmhero')
    box.screenshot(path=os.path.join(SH,'v184-caja-azul-mes-actual-phone.png'))

print('test_v184 OK',ok)
print(os.path.join(SH,'v184-caja-azul-mes-actual-phone.png'))
