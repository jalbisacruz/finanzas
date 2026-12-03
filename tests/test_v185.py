"""v185 (DATOS DE EJEMPLO): un EarlyPay/OnePay del 1/12 con el cheque del 3/12 ya cobrado baja el
PRÓXIMO cheque (17/12) sin elegir nada; caja azul, Plan del mes, Calendario y Disponible proyectado
usan la misma asignación. Los EarlyPay de noviembre (ya en el cheque del 3/12) no cambian.
python3 tests/test_v185.py
"""
import copy,os,re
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
Ro=dict(R);Ro['**/v185.js']='/* antes */'
n2=lambda s:s.replace(',','')

def dec(apply=None,pick=False,nov=True,paid=None,ep_date='2026-12-01'):
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    octm=S['months']['2026-10']
    S['months']['2026-11']=copy.deepcopy(octm)
    S['months']['2026-11']['personal']=[];S['months']['2026-11']['purchases']=[]
    S['months']['2026-11']['events']=[
        {'id':'ep21','type':'income','date':'2026-11-21','amount':159.53,'concept':'OnePay','desc':'EarlyPay 21','method':'deb'},
        {'id':'ep23','type':'income','date':'2026-11-23','amount':40.00,'concept':'OnePay','desc':'EarlyPay 23','method':'deb'}] if nov else []
    S['months']['2026-12']=copy.deepcopy(octm)
    S['months']['2026-12']['income']=[{'id':'i1','name':'Débito','amount':1844.04,'role':'debit'}]
    S['months']['2026-12']['personal']=[];S['months']['2026-12']['purchases']=[]
    ep={'id':'ep1','type':'income','date':ep_date,'amount':87.31,'concept':'OnePay','desc':'EarlyPay','method':'deb'}
    if apply:ep['applyTo']=apply
    if pick:ep['applyPick']=1
    S['months']['2026-12']['events']=[{'id':'wm3','type':'income','date':'2026-12-03','amount':524.12,'concept':'🏪 Walmart','desc':'Walmart','method':'deb'},ep]
    S['incCats']=list(S.get('incCats') or [])+['OnePay','🏪 Walmart']
    S['checks']=[{'id':'yw3','amount':680.15,'date':'2026-12-03','status':'deposited'},
                 {'id':'yw10','amount':0,'amtPending':True,'date':'2026-12-10','status':'pending'}]
    S['wm']={'anchor':'2026-11-05','est':865.79,'chk':{'2026-12-17':865.79},
             'paid':paid or {'2026-11-05':226.51,'2026-11-19':800,'2026-12-03':524.12}}
    return S
PHONE=dict(now='2026-12-03T08:25:00',new_look=True,width=390,height=900,expand=False)
def go(pg):
    E=pg.evaluate
    E("""()=>{chkEdit=false;tab='ini';render();scrollTo(0,0);
      ['plancard','herocard','chkcard'].forEach(id=>{const e=document.getElementById(id);if(e)e.classList.remove('col')});
    }""");pg.wait_for_timeout(300)
    return E
def proj(pg):
    t=pg.evaluate("(()=>{const r=document.getElementById('pl-proj');return r?r.innerText:''})()")
    m=re.findall(r'[-−]?\$[\d,]+\.\d\d',t)
    return float(m[-1].replace('$','').replace(',','').replace('−','-')) if m else None

# ---------- ANTES (v185 anulado): el 1/12 va al 3/12, la caja azul queda en $0 ----------
with app(ROOT,state=dec(),routes=Ro,**PHONE) as pg:
    E=go(pg)
    check(E("_v183.epAssignedPayday(S.months['2026-12'].events.find(x=>x.id==='ep1'))")=='2026-12-03','ANTES: 1/12 → 3/12 (ya cobrado)')
    check(abs(E("epCycleSum()")or 0)<0.01,'ANTES: OnePay 17/12 = 0')
    w=pg.inner_text('#wmhero');check('$0.00' in w and '865.79' in n2(w) and '87.31' not in n2(w).split('ya incluido')[0].split('A cobrar')[0],'ANTES caja: '+w)
    P0=E("planNums().wmLines[0].a");check(abs(P0-865.79)<0.01,'ANTES plan 17/12 = 865.79')
    PROJ0=proj(pg)
    PROJ0=E("(()=>{const m=L(),c=calc(m);return 0})()") if PROJ0 is None else PROJ0

for label,kw in [('sin applyTo (auto)',dict()),('legacy «same» v183 sin elegir',dict(apply='same')),('«next» v183',dict(apply='next'))]:
    with app(ROOT,state=dec(**kw),routes=R,**PHONE) as pg:
        E=go(pg)
        check(E('CODE_V')>='v185','CODE_V')
        check(E("_v183.epAssignedPayday(S.months['2026-12'].events.find(x=>x.id==='ep1'))")=='2026-12-17',label+': 1/12 → 17/12')
        check(abs(E("epCycleSum()")-87.31)<0.01,label+': OnePay = 87.31 (los de nov no suman): '+str(E("epCycleSum()")))
        check(abs(E("wmGross('2026-12-17')")-865.79)<0.01,label+': bruto 865.79')
        check(abs(E("wmAmt('2026-12-17')")-778.48)<0.01,label+': A cobrar 778.48')
        w=pg.inner_text('#wmhero');W=n2(w)
        check('Cobrado con OnePay' in w and '$87.31' in W and 'A cobrar' in w and '$778.48' in W,label+' caja: '+w)
        check('Walmart ~$865.79' in W.replace('\n',' ') or '~$865.79' in W,label+' total 865.79 arriba')
        nx=E("(document.getElementById('epnext')||{}).innerText||''")
        check('87.31' in n2(nx) and '01/12' in nx and '17/12' in nx and 'EarlyPay' in nx,label+' línea listada: '+nx)
        check('159.53' not in W and '21/11' not in w and '40.00' not in W and '23/11' not in w,label+': noviembre no aparece: '+w)
        check(not E("!!document.getElementById('epsettled')"),label+': sin nota «ya incluido» (va al próximo)')
        # una sola vez en Real cobrado
        D=E("v138Data(planNums())")
        check(abs(D['real']-(680.15+524.12+87.31))<0.05,label+': Real cobrado 1291.58: '+str(D['real']))
        check(abs(E("planNums().wmLines[0].a")-778.48)<0.01 and E("planNums().wmLines[0].d")=='2026-12-17',label+': Plan 17/12 = 778.48')
        eps=[x for x in D['wm'] if x['t']=='p'];check(len(eps)==1 and abs(eps[0]['a']-87.31)<0.01 and eps[0]['d']=='2026-12-01',label+': ⚡ 1/12 una vez en Plan: '+str(eps))
        # Calendario: mismo reparto
        check(abs(E("_v176.epIn('2026-12-03','2026-12-17')")-87.31)<0.01,label+': Calendario 17/12 descuenta 87.31')
        check(abs(E("_v176.epIn('2026-11-19','2026-12-03')")-199.53)<0.01,label+': Calendario 3/12 sigue con los de nov (199.53)')
        check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)
        if kw=={}:
            PROJ1=proj(pg)
            # screenshots
            E("()=>{chkEdit=false;render();const e=document.getElementById('herocard')||document.getElementById('wmhero');if(e)e.scrollIntoView({block:'start'})}")
            pg.wait_for_timeout(150);mark(pg,'v')
            box=pg.locator('#herocard') if pg.locator('#herocard').count() else pg.locator('#wmhero')
            box.screenshot(path=os.path.join(SH,'v185-caja-azul-87-phone.png'))
            E("()=>{document.querySelectorAll('#demoW').forEach(x=>x.remove());const c=document.getElementById('plancard');if(c){c.classList.remove('col');const b=c.querySelector('#pl-inc-break,#pl-inc');}}")
            # abrir el desglose de ingresos si está plegado
            E("()=>{document.querySelectorAll('#plancard .col,#plancard details').forEach(x=>{x.classList.remove('col');if(x.tagName==='DETAILS')x.open=true})}")
            pg.wait_for_timeout(150);mark(pg,'v')
            pc=pg.locator('#plancard');pc.scroll_into_view_if_needed();pc.screenshot(path=os.path.join(SH,'v185-plan-del-mes-87-phone.png'))
            ptxt=E("document.getElementById('plancard').textContent")
            check('87.31' in n2(ptxt) and '778.48' in n2(ptxt) and '1,291.58' in ptxt,'Plan texto: '+ptxt[:600])

# ---------- el cierre del período del 3/12 es el vie 27/11: 27/11 se queda en el 3/12, 28/11 va al 17/12 ----------
S=dec()
S['months']['2026-11']['events']+=[
    {'id':'e27','type':'income','date':'2026-11-27','amount':5,'concept':'OnePay','desc':'27','method':'deb'},
    {'id':'e28','type':'income','date':'2026-11-28','amount':7,'concept':'OnePay','desc':'28','method':'deb'}]
S['months']['2026-12']['events']=[e for e in S['months']['2026-12']['events'] if e['id']!='ep1']
S['wm']['est']=865.79
with app(ROOT,state=S,routes=R,**PHONE) as pg:
    E=go(pg)
    a=lambda i:E("_v183.epAssignedPayday(S.months['2026-11'].events.find(x=>x.id==='%s'))"%i)
    check(a('ep21')=='2026-12-03' and a('ep23')=='2026-12-03' and a('e27')=='2026-12-03','antes del cierre (21, 23, 27/11): cheque del 3/12')
    check(a('e28')=='2026-12-17','28/11 (después del cierre) → 17/12')
    check(abs(E("epCycleSum()")-7)<0.01 and abs(E("wmAmt('2026-12-17')")-858.79)<0.01,'solo baja el del 28/11 (7): '+str(E("wmAmt('2026-12-17')")))
    w=pg.inner_text('#wmhero')
    check('de meses anteriores' in w and '$7.00' in w and '28/11' not in w and '27/11' not in w and '21/11' not in w and '23/11' not in w,
          'caja: solo se lista el mes actual; el total del 28/11 va como «de meses anteriores»: '+w)

# ---------- elegido a mano «Al cheque de esta fecha»: manda sobre la regla ----------
with app(ROOT,state=dec(apply='same',pick=True),routes=R,**PHONE) as pg:
    E=go(pg)
    check(E("_v183.epAssignedPayday(S.months['2026-12'].events.find(x=>x.id==='ep1'))")=='2026-12-03','elegido «esta fecha» → 3/12')
    check(abs(E("epCycleSum()")or 0)<0.01 and abs(E("wmAmt('2026-12-17')")-865.79)<0.01,'17/12 queda 865.79')
    check(E("!!document.getElementById('epsettled')") and '87.31' in n2(E("document.getElementById('epsettled').innerText")),'nota «ya incluido» del 1/12')
    PROJ_same=proj(pg)
    D=E("v138Data(planNums())");check(abs(D['real']-1291.58)<0.05,'Real cobrado igual (1291.58)')
    check(abs(E("_v176.epIn('2026-11-19','2026-12-03')")-(199.53+87.31))<0.01,'Calendario 3/12 incluye 87.31')

# ---------- Disponible proyectado: baja 87.31 sin tocar «Disponible ahora» (el dinero ya entró el 1/12) ----------
with app(ROOT,state=dec(),routes=R,**PHONE) as pg:
    E=go(pg);p_auto=proj(pg)
    disp_auto=E("(()=>{const m=L();return sum(m.income,x=>x.amount)})()")
with app(ROOT,state=dec(apply='same',pick=True),routes=R,**PHONE) as pg:
    E=go(pg);p_same=proj(pg)
    disp_same=E("(()=>{const m=L();return sum(m.income,x=>x.amount)})()")
check(p_auto is not None and p_same is not None,'proyectado leído: %s %s'%(p_auto,p_same))
check(abs((p_same-p_auto)-87.31)<0.02,'Disponible proyectado baja 87.31 (%s → %s)'%(p_same,p_auto))
check(abs(disp_auto-disp_same)<0.001,'Disponible ahora igual en ambos')

# ---------- solo noviembre (caso del viernes): ni notas ni descuento ----------
S=dec();S['months']['2026-12']['events']=[e for e in S['months']['2026-12']['events'] if e['id']!='ep1']
S['wm']['est']=778.48;S['wm']['chk']['2026-12-17']=778.48
with app(ROOT,state=S,routes=R,**PHONE) as pg:
    E=go(pg)
    check(abs(E("epCycleSum()")or 0)<0.01 and abs(E("wmAmt('2026-12-17')")-778.48)<0.01,'solo nov: A cobrar 778.48, OnePay 0')
    check(not E("!!document.getElementById('epnext')") and not E("!!document.getElementById('epsettled')"),'solo nov: sin líneas')

# ---------- estable cuando el cheque del 17/12 ya se cobró: no pasa al del 31/12 ----------
paid2={'2026-11-05':226.51,'2026-11-19':800,'2026-12-03':524.12,'2026-12-17':778.48}
S=dec(paid=paid2);S['wm']['chk']['2026-12-31']=865.79
with app(ROOT,state=S,routes=R,now='2026-12-17T20:00:00',new_look=True,width=390,height=900,expand=False) as pg:
    E=go(pg)
    check(E("wmNext()")=='2026-12-31','próximo ahora 31/12')
    check(E("_v183.epAssignedPayday(S.months['2026-12'].events.find(x=>x.id==='ep1'))")=='2026-12-17','el 1/12 sigue en el 17/12 (ya cobrado)')
    check(abs(E("epCycleSum()")or 0)<0.01,'no baja el cheque del 31/12')
    check('87.31' in n2(E("(document.getElementById('epsettled')||{}).innerText||''")),'nota ya incluido en el 17/12')

# ---------- formulario: sugiere próximo, muestra fechas, no guarda nada si no eliges ----------
def new_ep(pg,date):
    E=pg.evaluate
    E("incDlg()");pg.wait_for_timeout(200)
    E("""()=>{const b=[...document.querySelectorAll('#icats .chip')].find(x=>/onepay|earlypay|adelantado/i.test(x.dataset.c||x.textContent||''));
      if(b){document.querySelectorAll('#icats .chip').forEach(c=>c.classList.remove('on'));b.classList.add('on');b.click()}}""")
    pg.wait_for_timeout(150)
    E("(d)=>{const i=document.getElementById('if_');i.value=d;i.dispatchEvent(new Event('change',{bubbles:true}))}",date) if False else E("()=>{const i=document.getElementById('if_');i.value='%s';i.dispatchEvent(new Event('change',{bubbles:true}))}"%date)
    pg.wait_for_timeout(150)
S=dec();S['months']['2026-12']['events']=[e for e in S['months']['2026-12']['events'] if e['id']!='ep1']
S['wm']['est']=865.79
with app(ROOT,state=S,routes=R,**PHONE) as pg:
    E=go(pg);new_ep(pg,'2026-12-01')
    check(E("!!document.getElementById('epapply')"),'sale el selector')
    check(E("document.querySelector('#epchips .chip.on').dataset.v")=='next','por defecto «Al próximo cheque»')
    tg=E("(document.getElementById('eptargets')||{}).innerText||''")
    check('03/12' in tg and 'ya cobrado' in tg and '17/12' in tg and 'baja el próximo' in tg and 'posterior a su cierre' in tg,'muestra las fechas: '+tg)
    mark(pg,'dlg');pg.locator('#dlg').screenshot(path=os.path.join(SH,'v185-formulario-adelanto-phone.png'))
    E("()=>{document.getElementById('ia').value='87.31';saveInc()}");pg.wait_for_timeout(300)
    ev=E("S.months['2026-12'].events.find(x=>x.amount===87.31)")
    check(ev and not ev.get('applyTo') and not ev.get('applyPick'),'sin elegir no guarda applyTo (automático): '+str(ev))
    check(abs(E("wmAmt('2026-12-17')")-778.48)<0.01 and abs(E("epCycleSum()")-87.31)<0.01,'caja: 87.31 y A cobrar 778.48 al guardar')
    check('87.31' in n2(E("(document.getElementById('epnext')||{}).innerText||''")),'caja lista el 87.31')
    # Joe puede cambiarlo a mano
    id_=ev['id'];E("incEdit('%s')"%id_);pg.wait_for_timeout(200)
    check(E("document.querySelector('#epchips .chip.on').dataset.v")=='next','editar: se ve como próximo (automático)')
    E("()=>{document.querySelector('#epchips [data-v=same]').click();incEditSave('%s')}"%id_);pg.wait_for_timeout(300)
    ev=E("S.months['2026-12'].events.find(x=>x.amount===87.31)")
    check(ev['applyTo']=='same' and ev.get('applyPick')==1,'elegido a mano queda guardado: '+str(ev))
    check(abs(E("wmAmt('2026-12-17')")-865.79)<0.01,'a mano «esta fecha»: 17/12 vuelve a 865.79')
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

print('test_v185 OK',ok)
for n in ['v185-caja-azul-87-phone.png','v185-plan-del-mes-87-phone.png','v185-formulario-adelanto-phone.png']:print(os.path.join(SH,n))
