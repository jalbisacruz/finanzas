"""v195 (DATOS DE EJEMPLO): tarjeta predeterminada (Configuración › Ajustes) y tarjeta habitual por tienda (opcional).
Compra nueva (compartida) y gasto nuevo (Compra manual › Solo mía): prioridad tarjeta de la tienda › predeterminada › como antes.
Si se cambia la forma de pago a mano, no se toca. Editar no cambia la forma de pago. Tarjeta que ya no existe: se ignora.
python3 tests/test_v195.py
"""
import os,copy,json
from harness import app,FIX,HERE
ROOT=os.path.dirname(HERE);SH=os.path.join(ROOT,'shots')
os.makedirs(SH,exist_ok=True)
ok=0
def check(c,m):
    global ok
    if not c: raise AssertionError(m)
    ok+=1
def mark(pg):
    pg.evaluate("""()=>{document.querySelectorAll('.toast,#demoW').forEach(x=>x.remove());
      const w=document.createElement('div');w.id='demoW';w.textContent='DATOS DE EJEMPLO';
      w.style.cssText='position:fixed;top:42%;left:0;right:0;text-align:center;font:700 28px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.45);transform:rotate(-18deg);pointer-events:none;z-index:2147483647;letter-spacing:.04em';
      const d=document.getElementById('dlg');((d&&d.open)?d:document.body).append(w)}""")
def setstore(pg,name):
    pg.evaluate("""(n)=>{const s=[...dlg().querySelectorAll('select')].find(x=>(x.getAttribute('onchange')||'').startsWith('D.store'));s.value=n;s.dispatchEvent(new Event('change'))}""",name)
    pg.wait_for_timeout(80)
def setmeth(pg,v):
    pg.evaluate("""(v)=>{const s=[...dlg().querySelectorAll('select')].find(x=>(x.getAttribute('onchange')||'').includes('D.method'));s.value=v;s.dispatchEvent(new Event('change'))}""",v)
    pg.wait_for_timeout(50)
S=copy.deepcopy(FIX)
SHOTS=[]
with app(ROOT,state=S,now='2026-10-13T10:00:00',new_look=True,width=390,height=900) as pg:
    E=pg.evaluate
    check(E('CODE_V')>='v195' and 'v195.js' in pg.content(),'CODE_V + index carga v195.js')
    sw=open(os.path.join(ROOT,'sw.js')).read();check(sw.count("'./v195.js'")==1,'sw.js incluye v195.js')
    check('v195.js' in open(os.path.join(ROOT,'v.html')).read(),'v.html carga v195.js')
    cards=E("L().cards.map(c=>[c.name,c.cid])");cid={n:c for n,c in cards}
    V,SC=cid['Visa Test'],cid['Store Card']
    hist=E("JSON.stringify(S.months)")
    # sin ajustes: como antes (débito)
    E("quick()");check(E("qm.value")=='deb','sin ajustes, gasto nuevo = débito')
    E("dlg().close();editP()");check(E("D.method")=='deb','sin ajustes, compra nueva = débito');E("dlg().close()")
    # ajustes
    E("tab='cfg';render()")
    check(E("!!document.getElementById('v195def')"),'tarjeta de ajuste existe')
    check(E("(()=>{const a=document.getElementById('cfgajustes'),d=document.getElementById('v195def'),l=document.getElementById('cfglistas');return !!(a&&l&&(a.compareDocumentPosition(d)&4)&&(d.compareDocumentPosition(l)&4))})()"),'ajuste dentro de la sección Ajustes')
    check(E("v195defsel.value")=='','por defecto: Ninguna')
    pg.select_option('#v195defsel','cid:'+SC);pg.wait_for_timeout(150)
    check(E("S.payPref.def.cid")==SC and E("S.payPref.def.name")=='Store Card','predeterminada guardada por cid')
    # tienda Publix → Visa Test
    i=E("S.stores.indexOf('Publix')")
    E(f"CTL.stores.edit({i})");pg.wait_for_timeout(150)
    check(E("!!document.getElementById('v195st')"),'campo Tarjeta habitual en editar tienda')
    check('Tarjeta habitual (opcional)' in E("dlg().innerText"),'etiqueta en español')
    pg.select_option('#v195st','cid:'+V);pg.click('#ndok');pg.wait_for_timeout(200)
    check(E("S.payPref.stores[_v195.storeIdOf('Publix')].cid")==V,'tarjeta habitual de Publix guardada por id de tienda')
    check('Tarjeta habitual: Visa Test' in E("document.getElementById('ctl-stores').innerText"),'lista de tiendas muestra la tarjeta habitual')
    E("document.getElementById('v195def').scrollIntoView({block:'center'})");pg.wait_for_timeout(200)
    mark(pg);pg.screenshot(path=os.path.join(SH,'v195-ajustes-tarjeta.png'));SHOTS.append('shots/v195-ajustes-tarjeta.png')
    # gasto nuevo (Compra manual › Solo mía)
    E("quick()");check(E("qm.value")=='card:Store Card','gasto nuevo: predeterminada')
    pg.select_option('#qst','Publix');pg.wait_for_timeout(100);check(E("qm.value")=='card:Visa Test','gasto: tienda con tarjeta habitual')
    pg.select_option('#qst','Walmart');pg.wait_for_timeout(100);check(E("qm.value")=='card:Store Card','gasto: tienda sin tarjeta → predeterminada')
    pg.select_option('#qst','Publix');pg.wait_for_timeout(100)
    pg.fill('#qa','7.50');pg.click('#qsave');pg.wait_for_timeout(200)
    g=E("S.months[S.cur].personal[0]");check(g['method']=='card:Visa Test' and g.get('store')=='Publix','gasto guardado con la tarjeta de la tienda')
    # cambio manual en gasto
    E("quick()");pg.select_option('#qm','deb');pg.select_option('#qst','Publix');pg.wait_for_timeout(100)
    check(E("qm.value")=='deb','gasto: cambio manual respetado');E("dlg().close()")
    # compra nueva compartida
    E("editP()");check(E("D.method")=='card:Store Card','compra nueva: predeterminada')
    setstore(pg,'Publix');check(E("D.method")=='card:Visa Test','compra: tienda con tarjeta habitual')
    setstore(pg,'Aldi');check(E("D.method")=='card:Store Card','compra: tienda sin tarjeta → predeterminada')
    setstore(pg,'Publix');check(E("D.method")=='card:Visa Test','compra: vuelve a la tarjeta de Publix')
    pg.fill('#tot','20.00')
    mark(pg);pg.screenshot(path=os.path.join(SH,'v195-compra-nueva.png'));SHOTS.append('shots/v195-compra-nueva.png')
    E("saveP()");pg.wait_for_timeout(200)
    p=E("S.months[S.cur].purchases[0]");check(p['method']=='card:Visa Test' and p['store']=='Publix' and abs(p['total']-20)<0.001,'compra guardada con la tarjeta de la tienda')
    # cambio manual en compra
    E("editP()");setmeth(pg,'deb');setstore(pg,'Publix');check(E("D.method")=='deb','compra: cambio manual respetado');E("dlg().close()")
    # editar compra existente
    E("L().cards.find(c=>c.name==='Visa Test')")
    pid=p['id']
    E("S.months[S.cur].purchases[0].method='deb';save()")
    E("editP(%s)"%json.dumps(pid));check(E("D.method")=='deb','editar compra: no cambia la forma de pago')
    setstore(pg,'Walmart');check(E("D.method")=='deb','editar compra: cambiar tienda no cambia la forma de pago');E("dlg().close()")
    # persistencia tras recargar
    pg.reload();pg.wait_for_timeout(900)
    check(E("S.payPref.def.cid")==SC and E("S.payPref.stores[_v195.storeIdOf('Publix')].cid")==V,'ajustes persisten al recargar')
    # tarjeta predeterminada que ya no existe
    E("S.payPref.def={cid:'card_noexiste',name:'Tarjeta vieja'};save()")
    E("quick()");check(E("qm.value")=='deb','predeterminada inexistente: se ignora')
    pg.select_option('#qst','Publix');pg.wait_for_timeout(100);check(E("qm.value")=='card:Visa Test','tarjeta de tienda sigue valiendo')
    E("dlg().close()")
    E("S.payPref.stores[_v195.storeIdOf('Publix')]={cid:'card_noexiste',name:'Otra'};S.payPref.def={cid:%s,name:'Store Card'};save()"%json.dumps(SC))
    E("editP()");setstore(pg,'Publix');check(E("D.method")=='card:Store Card','tarjeta de tienda inexistente: se ignora → predeterminada');E("dlg().close()")
    # Ninguna = como antes
    E("delete S.payPref.stores[_v195.storeIdOf('Publix')];delete S.payPref.def;save()")
    E("quick()");check(E("qm.value")=='deb','Ninguna: como antes');E("dlg().close()")
    check(not pg.errors,'sin errores JS: %s'%pg.errors)
print('test_v195 OK',ok);print('\n'.join(SHOTS))
