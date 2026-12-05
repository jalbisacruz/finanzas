"""v191 (DATOS DE EJEMPLO): la tarjeta Envíos a familia no incluye donaciones;
el filtro de Movimientos siempre lista esa categoría y no trata un ingreso
«Walmart» como categoría de gasto.
python3 tests/test_v191.py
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

def open_card(pg, sel):
    c=pg.locator(sel)
    if not c.count(): return
    # v114: cards start collapsed; click the title so rows are visible
    if not c.locator('.row, .xpr, select').first.is_visible():
        c.locator('h2').first.click();pg.wait_for_timeout(250)

S=copy.deepcopy(FIX)
S['cur']='2026-12'
S['recipients']=['Mamá','Abuela']
S['incCats']=list(dict.fromkeys((S.get('incCats') or [])+['🏪 Walmart','💼 Cheque','💰 OnePay']))
S['cats']=list(dict.fromkeys((S.get('cats') or [])+['💸 Envíos a familia','🙌 Donaciones','🛒 Comida/Supermercado','📦 Otros']))
octm=copy.deepcopy(S['months']['2026-10'])
S['months']['2026-11']={
    'income':[{'id':'i0','name':'Débito','amount':2000,'role':'debit'}],
    'cards':copy.deepcopy(octm.get('cards') or []),
    'bills':[],'purchases':[],'events':[],
    'personal':[
        {'id':'env-nov','date':'2026-11-10','amount':80,'cat':'💸 Envíos a familia','desc':'Recarga de prueba','method':'deb','xfer':True,'benef':[{'n':'Mamá','a':80}]}
    ],
    'tonyPaid':0,'carlosPaid':0,'tonyBase':0,'carlosBase':0
}
S['months']['2026-12']={
    'income':[{'id':'i1','name':'Débito','amount':2000,'role':'debit'}],
    'cards':copy.deepcopy(octm.get('cards') or []),
    'bills':[],
    'personal':[
        {'id':'don-cli','date':'2026-12-01','amount':5,'cat':'🙌 Donaciones','desc':'','method':'deb','xfer':True,'benef':[{'n':'Cliente Demo','a':4}]},
        {'id':'don-tony','date':'2026-12-03','amount':1000,'cat':'🙌 Donaciones','desc':'Aporte de prueba a un amigo','method':'deb','xfer':True,'benef':[{'n':'Tony','a':1000}]}
    ],
    'purchases':[
        {'id':'p-w','store':'Tienda Demo','date':'2026-12-02','total':8.50,'mode':'fam',
         'who':['Yo','Tony','Carlos'],'shares':{'Tony':0,'Carlos':0,'Yo':8.50},'method':'deb',
         'cat':'🛒 Comida/Supermercado','list':[{'a':8.50,'n':'Snack de prueba','own':['Yo']}]}
    ],
    'events':[
        {'id':'inc-w','type':'income','date':'2026-12-03','amount':524.12,'concept':'🏪 Walmart','desc':'Walmart dic 3','method':'deb'}
    ],
    'tonyPaid':0,'carlosPaid':0,'tonyBase':0,'carlosBase':0
}

with app(ROOT,now='2026-12-05T15:00:00',state=S,new_look=True,expand=False) as pg:
    E=pg.evaluate
    pg.wait_for_timeout(500)
    check(E('CODE_V')>='v191','CODE_V '+str(E('CODE_V')))

    # 1) xHist de diciembre no incluye las donaciones; noviembre sí conserva el envío
    h12=E("xHist('2026-12').map(h=>({id:h.id,cat:h.cat,lines:h.lines}))")
    h11=E("xHist('2026-11').map(h=>({id:h.id,cat:h.cat,lines:h.lines}))")
    ids12={h['id'] for h in h12}
    check('don-cli' not in ids12 and 'don-tony' not in ids12,'donations leaked into Dec xHist: '+str(h12))
    check(any(h['id']=='env-nov' for h in h11),'November remittance missing: '+str(h11))

    # 2) tarjeta Envíos: este mes $0, acumulado de Mamá $80, sin Tony ni Cliente Demo
    X=E("xTable('2026-12')")
    rows={r['n']:(r['m'],r['t']) for r in X['rows']}
    check(abs(X['tm'])<0.005,'December remittance month total should be 0, got '+str(X['tm']))
    check('Mamá' in rows and abs(rows['Mamá'][0])<0.005 and rows['Mamá'][1]>=80,'Mamá row '+str(rows))
    check('Tony' not in rows and 'Cliente Demo' not in rows,'donations still on the card: '+str(rows))

    E("()=>{S.cur='2026-12';tab='rep';render()}")
    pg.wait_for_timeout(300)
    c=pg.locator('#xpcard')
    if c.count() and not c.locator('.xpr, .row').first.is_visible():
        c.locator('h2').first.click();pg.wait_for_timeout(250)
    mark(pg)
    E("document.getElementById('xpcard')&&document.getElementById('xpcard').scrollIntoView({block:'start'})")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SH,'v191-envios-sin-donaciones.png'))
    txt=E("document.getElementById('xpcard')?document.getElementById('xpcard').innerText:''")
    check('Cliente Demo' not in txt and 'Tony' not in txt,'card text still has donation payees: '+txt)
    check('Mamá' in txt,'Mamá should remain on the all-time card: '+txt)

    # 3) filtro de Movimientos: Envíos y Donaciones siempre; Walmart (ingreso) no
    E("()=>{tab='mov';filt='';movQ='';render()}")
    pg.wait_for_timeout(300)
    open_card(pg,'#movcard')
    opts=E("[...document.querySelectorAll('#movcard select option')].map(o=>({v:o.value,t:o.textContent}))")
    vals=[o['v'] for o in opts if o['v']]
    labels=' | '.join(o['t'] for o in opts)
    check(any('Envíos a familia' in (o['v']+o['t']) for o in opts),'Envíos a familia missing from filter: '+labels)
    check(any('Donaciones' in (o['v']+o['t']) for o in opts),'Donaciones missing from filter: '+labels)
    check(not any('Walmart' in (o['v']+o['t']) for o in opts),'Walmart income should not be a filter category: '+labels)

    # 4) al filtrar Donaciones se ve la de $5 / Cliente Demo; al filtrar Envíos, nada este mes
    E("()=>{filt='🙌 Donaciones';render()}")
    pg.wait_for_timeout(200)
    open_card(pg,'#movcard')
    don=E("document.getElementById('movcard').innerText")
    check('Cliente Demo' in don or 'Aporte de prueba' in don or '1,000' in don or '1000' in don,'Donaciones filter should show the transfers: '+don)
    E("()=>{filt='💸 Envíos a familia';render()}")
    pg.wait_for_timeout(200)
    open_card(pg,'#movcard')
    env=E("document.getElementById('movcard').innerText")
    check('Cliente Demo' not in env and 'Aporte de prueba' not in env,'Envíos filter should not list donations: '+env)

    # 5) la búsqueda por texto sigue encontrando el ingreso de Walmart y la donación
    E("()=>{filt='';movQ='Walmart';render()}")
    pg.wait_for_timeout(250)
    open_card(pg,'#movcard')
    sr=E("document.getElementById('movcard').innerText")
    check('524' in sr or 'Walmart' in sr,'search Walmart should find the paycheck: '+sr)
    mark(pg)
    E("document.getElementById('movcard')&&document.getElementById('movcard').scrollIntoView({block:'start'})")
    pg.wait_for_timeout(150)
    # clear search for a clean filter screenshot
    E("()=>{movQ='';filt='';render()}")
    pg.wait_for_timeout(200)
    open_card(pg,'#movcard')
    mark(pg)
    pg.screenshot(path=os.path.join(SH,'v191-filtro-movimientos.png'))

print('OK',ok)
