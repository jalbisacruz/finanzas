"""v183 (DATOS DE EJEMPLO): EarlyPay del 3/12 se puede aplicar al próximo cheque (17/12).
Caja azul: OnePay $87.31, A cobrar $778.48. Real cobrado $1,291.58 una sola vez.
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

def dec(apply=None):
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    octm=S['months']['2026-10']
    S['months']['2026-11']=copy.deepcopy(octm)
    S['months']['2026-11']['personal']=[];S['months']['2026-11']['purchases']=[];S['months']['2026-11']['events']=[]
    S['months']['2026-12']=copy.deepcopy(octm)
    S['months']['2026-12']['income']=[{'id':'i1','name':'Débito','amount':1844.04,'role':'debit'}]
    S['months']['2026-12']['personal']=[];S['months']['2026-12']['purchases']=[]
    ep={'id':'ep3','type':'income','date':'2026-12-03','amount':87.31,'concept':'OnePay','desc':'EarlyPay','method':'deb'}
    if apply:ep['applyTo']=apply
    if apply=='same':ep['applyPick']=1   # v185: «esta fecha» elegido a mano
    S['months']['2026-12']['events']=[
        {'id':'wm3','type':'income','date':'2026-12-03','amount':524.12,'concept':'🏪 Walmart','desc':'Walmart','method':'deb'},
        ep,
    ]
    S['incCats']=list(S.get('incCats') or [])+['OnePay','🏪 Walmart']
    S['checks']=[{'id':'yw3','amount':680.15,'date':'2026-12-03','status':'deposited'},
                 {'id':'yw10','amount':0,'amtPending':True,'date':'2026-12-10','status':'pending'}]
    S['wm']={'anchor':'2026-11-05','est':865.79,'chk':{'2026-12-17':865.79},
             'paid':{'2026-11-05':226.51,'2026-11-19':800,'2026-12-03':524.12}}
    return S

PHONE=dict(now='2026-12-03T10:00:00',new_look=True,width=390,height=900,expand=False)

def go(pg):
    E=pg.evaluate
    E("""()=>{chkEdit=false;tab='ini';render();scrollTo(0,0);
      ['plancard','herocard','chkcard'].forEach(id=>{const e=document.getElementById(id);if(e)e.classList.remove('col')});
    }""");pg.wait_for_timeout(300)
    return E

# ---------- «Al cheque de esta fecha» elegido a mano (regla de siempre; sin elegir, v185 lo pasa al próximo): el 3/12 va al cheque ya cobrado; OnePay del 17/12 = 0 ----------
with app(ROOT,state=dec('same'),routes=R,**PHONE) as pg:
    E=go(pg)
    check(E('CODE_V')>='v183','CODE_V')
    check(E("wmNext()")=='2026-12-17','próximo es 17/12')
    check(E("v138Payday('2026-12-03')")=='2026-12-03','regla de siempre: fecha de cobro → ese cheque')
    check(E("_v183.epAssignedPayday(S.months['2026-12'].events.find(x=>x.id==='ep3'))")=='2026-12-03','sin applyTo, asignado al 3/12')
    check(abs(E("epCycleSum()")or 0)<0.01,'ciclo del 17/12 vacío')
    w=pg.inner_text('#wmhero')
    check('Cobrado con OnePay' in w and '$0.00' in w and '865.79' in w.replace(',','') and 'A cobrar' in w,'caja sin applyTo, OnePay $0: '+w)
    check(E("!!document.getElementById('epsettled')") and '87.31' in (pg.inner_text('#epsettled') or '').replace(',',''),'nota: ya incluido en el 3/12')

# ---------- con applyTo next: OnePay $87.31, A cobrar $778.48, Real 1291.58 una vez ----------
with app(ROOT,state=dec('next'),routes=R,**PHONE) as pg:
    E=go(pg)
    check(E("_v183.epAssignedPayday(S.months['2026-12'].events.find(x=>x.id==='ep3'))")=='2026-12-17','asignado al 17/12')
    check(abs(E("epCycleSum()")-87.31)<0.01,'ciclo OnePay 87.31')
    check(abs(E("wmGross('2026-12-17')")-865.79)<0.01,'bruto 17/12 intacto')
    check(abs(E("wmAmt('2026-12-17')")-778.48)<0.01,'neto 17/12 = 865.79-87.31: '+str(E("wmAmt('2026-12-17')")))
    w=pg.inner_text('#wmhero')
    check('Cobrado con OnePay' in w and '87.31' in w.replace(',','') and '778.48' in w.replace(',','') and 'A cobrar' in w,'caja azul OnePay 87.31 A cobrar 778.48: '+w)
    check(not E("!!document.getElementById('epsettled')"),'sin nota de «ya incluido» (va al próximo): '+(pg.inner_text('#wmhero') or ''))
    real=E("v138Data(planNums()).real")
    check(abs(real-1291.58)<0.05,'Real cobrado 1291.58 una vez: '+str(real))
    D=E("v138Data(planNums())")
    eps=[x for x in D['wm'] if x.get('t')=='p']
    est=[x for x in D['wm'] if x.get('t')=='e']
    check(any(abs(x.get('a',0)-87.31)<0.01 and x.get('d')=='2026-12-03' for x in eps),'Plan: EarlyPay sigue con fecha 3/12: '+str(eps))
    check(any(abs(x.get('a',0)-778.48)<0.01 and x.get('d')=='2026-12-17' for x in est),'Plan: estimado 17/12 ya descontado: '+str(est))
    # no se cuenta dos veces: real = yw 680.15 + wm 524.12 + ep 87.31
    check(abs(real-(680.15+524.12+87.31))<0.05,'suma de piezas = real')

    # screenshot caja azul
    E("()=>{chkEdit=false;render();const e=document.getElementById('herocard')||document.getElementById('wmhero');if(e)e.scrollIntoView({block:'start'})}")
    pg.wait_for_timeout(150)
    mark(pg,'v')
    box=pg.locator('#herocard') if pg.locator('#herocard').count() else pg.locator('#wmhero')
    box.screenshot(path=os.path.join(SH,'v183-caja-azul-earlypay-phone.png'))

    # editar el ingreso: el selector está y se puede cambiar
    E("incEdit('ep3')");pg.wait_for_timeout(200)
    check(E("dlg().open") and E("!!document.getElementById('epapply')"),'editar muestra «¿A qué cheque se aplica?»')
    check(E("document.querySelector('#epchips .chip.on').dataset.v")=='next','sigue en «Al próximo cheque»')
    mark(pg,'dlg')
    pg.locator('#dlg').screenshot(path=os.path.join(SH,'v183-aplicar-al-proximo-phone.png'))
    # volver a «esta fecha» y comprobar que la caja vuelve a $0
    E("()=>{document.querySelector('#epchips [data-v=same]').click();incEditSave('ep3')}");pg.wait_for_timeout(300)
    check(E("S.months['2026-12'].events.find(x=>x.id==='ep3').applyTo")=='same','guardó applyTo=same')
    check(abs(E("epCycleSum()")or 0)<0.01 and abs(E("wmAmt('2026-12-17')")-865.79)<0.01,'al volver a esta fecha, 17/12 queda 865.79')
    # y otra vez al próximo, como lo hará Joe
    E("incEdit('ep3')");pg.wait_for_timeout(150)
    E("()=>{document.querySelector('#epchips [data-v=next]').click();incEditSave('ep3')}");pg.wait_for_timeout(300)
    check(E("S.months['2026-12'].events.find(x=>x.id==='ep3').applyTo")=='next','Joe puede dejarlo en próximo')
    check(abs(E("wmAmt('2026-12-17')")-778.48)<0.01,'otra vez 778.48')

# ---------- formulario nuevo: si el cheque de esa fecha ya está cobrado, sugiere el próximo ----------
with app(ROOT,state=dec('next'),routes=R,**PHONE) as pg:
    E=go(pg)
    E("incDlg()");pg.wait_for_timeout(200)
    # elegir OnePay
    E("""()=>{const b=[...document.querySelectorAll('#icats .chip')].find(x=>/onepay|earlypay|adelantado/i.test(x.dataset.c||x.textContent||''));
      if(b){b.click();document.querySelectorAll('#icats .chip').forEach(c=>c.classList.remove('on'));b.classList.add('on');b.click()}}""")
    pg.wait_for_timeout(150)
    E("()=>{const i=document.getElementById('if_');if(i){i.value='2026-12-03';i.dispatchEvent(new Event('change',{bubbles:true}))}}")
    pg.wait_for_timeout(150)
    # si el selector no apareció, disparar el watcher
    if not E("!!document.getElementById('epapply')"):
        E("()=>{if(window._v183){}}")
        # click category again
        E("""()=>{const b=[...document.querySelectorAll('#icats .chip')].find(x=>/onepay|earlypay|adelantado/i.test(x.dataset.c||x.textContent||''));if(b)b.click()}""")
        pg.wait_for_timeout(150)
    check(E("!!document.getElementById('epapply')"),'al crear un OnePay sale el selector')
    # la fecha 3/12 ya está cobrada → sugiere próximo
    on=E("(document.querySelector('#epchips .chip.on')||{}).dataset.v")
    hint=E("(document.getElementById('ephint')||{}).innerText||''")
    check(on=='next' or 'próximo' in hint.lower() or 'proximo' in hint.lower() or 'next' in hint.lower(),
          'sugiere el próximo cheque: on=%s hint=%s'%(on,hint))
    E("dlg().close()")
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

print('test_v183 OK',ok)
print(os.path.join(SH,'v183-caja-azul-earlypay-phone.png'))
print(os.path.join(SH,'v183-aplicar-al-proximo-phone.png'))
