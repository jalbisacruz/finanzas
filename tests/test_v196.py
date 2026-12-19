"""v196 (DATOS DE EJEMPLO): filtro por quién compró en Operaciones › Compras.
Botones «Compró: Todos · Yo · Tony / Arianna · Carlos» visibles desde el principio (vista corta) y en «Ver todas las compras».
«Yo» = sin paidBy; «Tony / Arianna» = paidBy Tony o Arianna; «Carlos» = paidBy Carlos. Se combina con Este mes / Meses anteriores / Todos.
«N compras · $X» cuenta solo lo filtrado. «‹ Ver menos» vuelve a la vista corta y a Todos. Detalle de ítems y editar siguen funcionando.
python3 tests/test_v196.py
"""
import os,copy,re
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
def P(i,d,s,t,by=None,items=False):
    p={'id':i,'date':d,'store':s,'total':t,'mode':'fam','method':'deb','shares':{'Yo':t/2,'Tony':t/4,'Carlos':t/4}}
    if by:p['paidBy']=by
    if items:p['list']=[{'n':'Leche','a':4,'own':['Yo']}]
    return p
def fake():
    S=copy.deepcopy(FIX)
    S['months']['2026-10']['purchases']=[P('a1','2026-10-02','Tienda A',10),P('a2','2026-10-04','Tienda B',20,'Tony',True),P('a3','2026-10-06','Tienda C',30,'Arianna'),
        P('a4','2026-10-08','Tienda D',40,'Carlos'),P('a5','2026-10-10','Tienda E',50),P('a6','2026-10-12','Tienda F',60,'Tony')]
    S['months']['2026-09']['purchases']=[P('b1','2026-09-10','Tienda G',70,'Arianna'),P('b2','2026-09-12','Tienda H',80)]
    return S
def ids(pg): return pg.evaluate("[...document.querySelectorAll('#comlist .hrow')].map(e=>e.dataset.id)")
def info(pg):
    t=pg.evaluate("(document.querySelector('#comcard #hrange')||{parentElement:{}}).parentElement.innerText||''")
    m=re.search(r'(\d+) (?:compras|purchases) · (\$[\d,.]+)',pg.evaluate("document.getElementById('comcard').innerText"))
    return (int(m.group(1)),m.group(2)) if m else None
def pick(pg,b):
    pg.click('#hbuyer [data-hb=%s]'%b);pg.wait_for_timeout(150)
def rng(pg,v):
    pg.click('#hrange [data-hr=%s]'%v);pg.wait_for_timeout(150)
def opencom(pg):
    pg.evaluate("tab='mov';render()");pg.wait_for_timeout(250)
    if pg.evaluate("document.getElementById('comcard').classList.contains('col')"):
        pg.click('#comcard>h2');pg.wait_for_timeout(200)
SHOTS=[]
with app(ROOT,state=fake(),now='2026-10-13T10:00:00',new_look=True,width=390,height=900) as pg:
    E=pg.evaluate
    check(E('CODE_V')>='v196' and 'v196.js' in pg.content(),'CODE_V + index carga v196.js')
    sw=open(os.path.join(ROOT,'sw.js')).read()
    check(sw.count("'./v196.js'")==1 and int(re.search(r"const C='finanzas-v(\d+)'",sw).group(1))>=196,'sw.js: caché >=v196 + v196.js')
    opencom(pg)
    # vista corta: los botones se ven sin tocar «Ver todas»
    check(E("!!document.querySelector('#comcard #hbuyer')") and not E("!!document.getElementById('comall')")==False,'botones visibles en la vista corta')
    check(E("[...document.querySelectorAll('#hbuyer .chip')].map(b=>b.textContent)")==['Todos','Yo','Tony / Arianna','Carlos'],'4 botones')
    check(E("document.querySelector('#hbuyer .chip.on').dataset.hb")=='all','empieza en Todos')
    check(ids(pg)==['a6','a5','a4'] and E("!!document.getElementById('comall')"),'vista corta sin cambios: 3 últimas + Ver todas')
    check(E("(()=>{const b=document.querySelector('#comcard [onclick=\"editP()\"]'),h=document.getElementById('hbuyer');return !!(b.compareDocumentPosition(h)&4)})()"),'botones debajo de + Nueva compra')
    # filtros en la vista corta
    pick(pg,'yo');check(ids(pg)==['a5','a1'] and info(pg)==(2,'$60.00'),'Yo: %s %s'%(ids(pg),info(pg)))
    check(E("document.querySelector('#hbuyer .chip.on').dataset.hb")=='yo' and E("!!document.getElementById('hrange')"),'Yo marcado y rango de fechas visible')
    pick(pg,'tony');check(ids(pg)==['a6','a3','a2'] and info(pg)==(3,'$110.00'),'Tony/Arianna este mes: %s %s'%(ids(pg),info(pg)))
    check(E("document.getElementById('comless')&&!document.getElementById('comall')"),'con filtro: ‹ Ver menos')
    pick(pg,'carlos');check(ids(pg)==['a4'] and info(pg)==(1,'$40.00'),'Carlos: %s %s'%(ids(pg),info(pg)))
    # detalle de ítems en una compra filtrada
    pick(pg,'tony');pg.click('#comlist .hrow[data-id=a2] .hexp');pg.wait_for_timeout(150)
    check(E("!!document.querySelector('#comlist .hrow[data-id=a2] .hdet')") and ids(pg)==['a6','a3','a2'],'ver detalle de ítems con filtro activo')
    check('Leche' in E("document.querySelector('#comlist .hrow[data-id=a2] .hdet').innerText"),'detalle muestra el ítem')
    pg.click('#comlist .hrow[data-id=a2] .hexp');pg.wait_for_timeout(150)
    check(not E("!!document.querySelector('#comlist .hrow[data-id=a2] .hdet')") and E("hBuyer")=='tony','ocultar detalle; filtro sigue')
    # editar una compra filtrada
    pg.click('#comlist .hrow[data-id=a3]');pg.wait_for_timeout(250)
    check(E("dlg().open") and E("D.id")=='a3','tocar compra filtrada abre su edición')
    E("dlg().close()");pg.wait_for_timeout(200);opencom(pg)
    check(E("hBuyer")=='tony' and ids(pg)==['a6','a3','a2'],'al cerrar la edición sigue el filtro')
    # rangos de fecha con filtro
    rng(pg,'prev');check(ids(pg)==['b1'] and info(pg)==(1,'$70.00'),'Tony/Arianna meses anteriores: %s %s'%(ids(pg),info(pg)))
    rng(pg,'all');check(ids(pg)==['a6','a3','a2','b1'] and info(pg)==(4,'$180.00'),'Tony/Arianna todos: %s %s'%(ids(pg),info(pg)))
    pg.click('#comless');pg.wait_for_timeout(150)
    check(E("hBuyer")=='all' and E("hRange")=='cur' and ids(pg)==['a6','a5','a4'] and E("!!document.getElementById('comall')"),'«‹ Ver menos» vuelve a la vista corta y a Todos')
    # vista ampliada «Ver todas las compras»
    pg.click('#comall');pg.wait_for_timeout(150)
    check(ids(pg)==['a6','a5','a4','a3','a2','a1'] and info(pg)==(6,'$210.00'),'Ver todas, Todos')
    pick(pg,'yo');check(ids(pg)==['a5','a1'] and info(pg)==(2,'$60.00'),'Ver todas, Yo')
    pick(pg,'carlos');check(ids(pg)==['a4'],'Ver todas, Carlos')
    rng(pg,'all');check(sorted(ids(pg))==['a4'] and info(pg)==(1,'$40.00'),'Carlos, todos los meses: %s'%ids(pg))
    pick(pg,'yo');check(sorted(ids(pg))==['a1','a5','b2'],'Yo, todos los meses')
    rng(pg,'prev');check(ids(pg)==['b2'] and info(pg)==(1,'$80.00'),'Yo, meses anteriores')
    pick(pg,'tony');check(ids(pg)==['b1'],'Tony/Arianna, meses anteriores (ampliada)')
    pick(pg,'all');check(ids(pg)==['b2','b1'] and info(pg)==(2,'$150.00'),'volver a Todos mantiene el rango')
    rng(pg,'cur');pick(pg,'tony');check(ids(pg)==['a6','a3','a2'],'ampliada, Tony/Arianna este mes')
    pg.click('#comless');pg.wait_for_timeout(150)
    check(E("hBuyer")=='all' and ids(pg)==['a6','a5','a4'],'Ver menos desde ampliada con filtro')
    # filtro sin resultados
    E("S.months['2026-10'].purchases.forEach(p=>{if(p.paidBy==='Carlos')delete p.paidBy});render()");pg.wait_for_timeout(150)
    pick(pg,'carlos');check(ids(pg)==[] and info(pg)==(0,'$0.00') and 'Sin compras este mes.' in E("document.getElementById('comlist').innerText"),'sin resultados: aviso claro')
    E("hBuyer='all';render()")
    # los datos no cambian por filtrar (salvo el cambio manual de arriba)
    check(all('paidBy' not in p or p['paidBy'] in ('Tony','Arianna') for p in E("S.months['2026-10'].purchases")),'filtrar no cambia datos')
    check(not pg.errors,'sin errores JS: %s'%pg.errors)

# captura con datos falsos, Tony / Arianna elegido
with app(ROOT,state=fake(),now='2026-10-13T10:00:00',new_look=True,width=390,height=844) as pg:
    E=pg.evaluate
    opencom(pg);pick(pg,'tony')
    E("scrollTo(0,document.getElementById('comcard').getBoundingClientRect().top+scrollY-64)");pg.wait_for_timeout(200)
    mark(pg);pg.screenshot(path=os.path.join(SH,'v196-compras-filtro.png'));SHOTS.append('shots/v196-compras-filtro.png')
    check(not pg.errors,'sin errores JS (captura): %s'%pg.errors)

# inglés
with app(ROOT,state=fake(),lang='en',now='2026-10-13T10:00:00',new_look=True,width=390,height=900) as pg:
    opencom(pg)
    check(pg.evaluate("[...document.querySelectorAll('#hbuyer .chip')].map(b=>b.textContent)")==['All','Me','Tony / Arianna','Carlos'],'inglés: All · Me · Tony / Arianna · Carlos')
    check(pg.evaluate("document.getElementById('hbuyer').getAttribute('aria-label')")=='Bought by:','inglés: etiqueta accesible Bought by:')
    pick(pg,'tony');check(ids(pg)==['a6','a3','a2'] and info(pg)==(3,'$110.00'),'inglés: filtro funciona')
    check(not pg.errors,'sin errores JS (en): %s'%pg.errors)
print('test_v196 OK',ok);print('\n'.join(SHOTS))
