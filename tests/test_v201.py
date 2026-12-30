"""v201 (DATOS DE EJEMPLO): el beneficiario de cada ítem se conserva al guardar
compras con descuentos negativos, impuesto y reparto Familia 50/25/25.
python3 tests/test_v201.py [raíz]
"""
import os, sys, copy, re, json
HERE0=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE0)
from harness import app, FIX, HERE
ROOT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.dirname(HERE)
SH=os.path.join(os.path.dirname(HERE),'shots')
REM='💸 Envíos a familia'
ok=0
def check(c,m):
 global ok
 if not c: raise AssertionError(m)
 ok+=1

def purchase(id,neg=True,existing=None,cat=REM,icat=None,first=False):
 l=[{'a':38.99,'n':'Sandalias de ejemplo A','own':['Yo']},
    {'a':33.99,'n':'Sandalias de ejemplo B','own':['Yo']},
    {'a':19.60,'n':'Gorra de ejemplo','own':['Yo']}]
 for i,x in enumerate(l):
  if icat:x['c']=icat
  if existing and existing[i]:x['para']=existing[i]
 if neg:
  d={'a':-3.4,'n':'Promoción aplicada','c':'📦 Otros','own':['Yo']}
  if first:l.insert(0,d)
  else:l.append(d)
 total=round(sum(x['a'] for x in l)+6.24,2)
 return {'id':id,'store':'Tienda Demo','date':'2026-12-18','total':total,'mode':'fam',
  'who':['Yo','Tony','Carlos'],'shares':{'Tony':0,'Carlos':0,'Yo':total},
  'method':'card:Visa Test','tax':6.24,'cat':cat,'list':l}

ps=[
 purchase('main'),
 purchase('existing',existing=['Mami','Mami','Mami']),
 purchase('noneg',neg=False,existing=['Mami','Mami','Mami']),
 purchase('mixed',cat='📦 Otros',icat=REM),
 purchase('first',first=True),
 purchase('dup'),
 purchase('shared'),
 purchase('move'),
 purchase('matched'),
 purchase('negative-rem'),
 purchase('remove'),
]
for x in ps[5]['list'][:2]:x['n']='Artículo repetido';x['a']=38.99
ps[5]['total']=round(sum(x['a'] for x in ps[5]['list'])+6.24,2)
ps[5]['shares']['Yo']=ps[5]['total']
ps[6]['list'][1]['own']=['Yo','Tony']
ps[6]['list'][2]['own']=['Carlos']
# Descuento que coincide con un artículo, al cuadrar puede restarse de ese artículo.
ps[8]['list'][-1]['n']='Descuento Gorra de ejemplo'
ps[8]['total']=round(sum(x['a'] for x in ps[8]['list'][:2])+19.60+6.24,2)
ps[8]['list'][-1]['a']=3.4 # descuento leído por error como positivo
ps[8]['total']=round(92.58-3.4+6.24,2)
ps[8]['shares']['Yo']=ps[8]['total']
del ps[9]['list'][-1]['c']

S=copy.deepcopy(FIX);S['cur']='2026-12';S['recipients']=['Mami','Papi']
for k in ['2026-11','2026-12']:
 S['months'][k]={'income':[{'id':'i1','name':'Débito','amount':900,'role':'debit'}],
  'cards':copy.deepcopy(S['months']['2026-10']['cards']),'bills':[],'personal':[],
  'purchases':ps if k=='2026-12' else []}

with app(ROOT,now='2026-12-30T10:00:00',state=S,width=390,height=1000,new_look=True,expand=False) as pg:
 E=pg.evaluate
 pg.wait_for_timeout(300)
 ver=E('CODE_V');check(ver>='v201','CODE_V '+str(ver))
 html=pg.content();check(html.index('v201.js?v=201')>html.index('v200.js?v=200'),'index carga v201')
 sw=open(os.path.join(ROOT,'sw.js')).read()
 check(int(re.search(r"const C='finanzas-v(\d+)'",sw).group(1))>=201 and "'./v201.js'" in sw,'sw.js v201')

 def get(id):
  return E("""id=>{let p=null;Object.values(S.months).forEach(m=>(m.purchases||[]).forEach(x=>{if(x.id===id)p=x}));return p}""",id)
 def stored(id):
  return E("""id=>{let p=null;Object.values(JSON.parse(localStorage.getItem('finanzas-v1')).months).forEach(m=>(m.purchases||[]).forEach(x=>{if(x.id===id)p=x}));return p}""",id)
 def openp(id):
  E("""id=>{if(dlg().open)dlg().close();
   for(const k of Object.keys(S.months))if((S.months[k].purchases||[]).some(x=>x.id===id))S.cur=k;
   editP(id)}""",id)
  pg.wait_for_timeout(80)
 def shown():
  return E("[...document.querySelectorAll('#dlg .itrow')].filter(r=>Number(r.querySelector('input[data-k=a]').value)>0).map(r=>{const s=r.querySelector('select[data-para]');return s?s.value:null})")
 def setvals(vals,event=True):
  idx=E("[...document.querySelectorAll('#dlg .itrow')].filter(r=>Number(r.querySelector('input[data-k=a]').value)>0).map(r=>+r.dataset.li)")
  for j,v in enumerate(vals):
   sel=pg.locator('#dlg select[data-para="%d"]'%idx[j])
   if event:sel.select_option(v)
   else:sel.evaluate("(s,v)=>s.value=v",v)
 def savebtn():
  check(not pg.locator('#psave').is_disabled(),'Guardar habilitado')
  pg.locator('#psave').click();pg.wait_for_timeout(120)
 def good(id,vals):
  check(not E('dlg().open'),id+': diálogo cerrado; '+str(pg.errors))
  p=get(id)
  got=[x.get('para','') for x in p['list'] if +x['a']>0]
  check(got==vals,id+': guardado '+str(p['list']))
  check(stored(id)['list']==p['list'],id+': almacenamiento local')
  legacy=p.get('items') or {}
  if legacy:
   for w,L in legacy.items():
    src=[x for x in p['list'] if +x['a']>0 and x.get('own')==[w]]
    check([x.get('para','') for x in L]==[x.get('para','') for x in src],id+': formato antiguo '+str(legacy))
  openp(id)
  check(shown()==vals,id+': reabrir '+str(shown()))
  E('dlg().close()')
  return p

 pg.errors.clear()
 # 1) escena del reporte: ítems solo de Joe, impuesto, descuento y compartido $0
 openp('main')
 check(pg.locator('#dlg select[data-para]').count()==3,'tres selectores Para')
 check('Compartido $0.00' in E("dlg().innerText"),'compartido cero')
 setvals(['Mami','Mami','Papi']);savebtn()
 p=good('main',['Mami','Mami','Papi'])
 check(p['total']==95.42 and p['tax']==6.24 and p['shares']['Yo']==95.42,'importes sin cambios '+str(p))
 check(p['list'][-1]=={'a':-3.4,'n':'Promoción aplicada','c':'📦 Otros','own':['Yo']},'descuento conservado '+str(p['list'][-1]))

 # volver a guardar sin tocar nada conserva los beneficiarios
 openp('main');E("document.getElementById('itog').click()");savebtn()
 good('main',['Mami','Mami','Papi'])

 # 2) cambiar un solo beneficiario ya existente
 openp('existing');setvals(['Papi']);savebtn();good('existing',['Papi','Mami','Mami'])
 # 3) sin descuento
 openp('noneg');setvals(['Papi','Mami','Papi']);savebtn();good('noneg',['Papi','Mami','Papi'])
 # 4) categoría de envío solo en los ítems
 openp('mixed');setvals(['Mami','Papi','Mami']);savebtn();good('mixed',['Mami','Papi','Mami'])
 # 5) descuento antes de los artículos
 openp('first');setvals(['Papi','Mami','Mami']);savebtn();good('first',['Papi','Mami','Mami'])
 # 6) artículos iguales con beneficiarios distintos
 openp('dup');setvals(['Mami','Papi','Mami']);savebtn();good('dup',['Mami','Papi','Mami'])
 # 7) ítems de varias personas; valor visible sin evento change
 openp('shared');setvals(['Papi','Mami','Papi'],event=False);savebtn();good('shared',['Papi','Mami','Papi'])
 # 8) cambiar fecha a otro mes
 openp('move');setvals(['Mami','Papi','Papi'])
 pg.locator('#dlg input[type=date]').fill('2026-11-20');pg.locator('#dlg input[type=date]').dispatch_event('change')
 savebtn();good('move',['Mami','Papi','Papi'])
 check(E("S.months['2026-11'].purchases.some(x=>x.id==='move')"),'compra movida de mes')
 # 9) descuento que se aplica al cuadrar
 openp('matched');setvals(['Mami','Papi','Mami']);E('saveP()');pg.wait_for_timeout(120);good('matched',['Mami','Papi','Mami'])
 # 10) el descuento también está en Envíos a familia
 openp('negative-rem');setvals(['Mami','Papi','Mami'])
 pg.locator('#dlg select[data-para="3"]').select_option('Papi');savebtn()
 p=good('negative-rem',['Mami','Papi','Mami'])
 check(p['list'][-1].get('para')=='Papi','beneficiario del descuento '+str(p['list']))
 # 11) quitar un ítem antes de elegir beneficiarios
 openp('remove')
 pg.locator('#dlg .itrow').nth(0).locator('button[aria-label="Quitar ítem"]').click()
 setvals(['Papi','Mami']);savebtn();good('remove',['Papi','Mami'])

 # 12) cambiar la categoría de un ítem y volver: conserva su beneficiario
 openp('existing')
 pg.locator('#dlg select.itcat[data-li="1"]').select_option('📦 Otros');pg.wait_for_timeout(80)
 pg.locator('#dlg select.itcat[data-li="1"]').select_option(REM);pg.wait_for_timeout(80)
 check(shown()==['Papi','Mami','Mami'],'cambio de categoría conserva beneficiario '+str(shown()))
 E('dlg().close()')

 check(not pg.errors,'sin errores ni avisos inesperados '+str(pg.errors))

 # 13) validación: falta beneficiario
 before=copy.deepcopy(get('main'))
 openp('main');setvals(['','Mami','Papi']);savebtn()
 check(E('dlg().open'),'falta beneficiario: sigue abierto')
 check(get('main')==before,'falta beneficiario: no cambia la compra')
 check(any('beneficiario' in x and 'Sandalias de ejemplo A' in x for x in pg.errors),'aviso claro '+str(pg.errors))
 setvals(['Mami','Mami','Papi']);pg.errors.clear();savebtn();good('main',['Mami','Mami','Papi'])

 # 14) exceso del total
 openp('main');before=copy.deepcopy(get('main'))
 E("()=>{D.list[0].a=500;document.querySelector('#itbox input[data-k=a]').value=500;liveItems();saveP()}")
 check(E('dlg().open'),'exceso: sigue abierto')
 check(get('main')==before,'exceso: no cambia '+str(get('main')))
 check(any(x.startswith('DIALOG:') for x in pg.errors),'exceso: aviso '+str(pg.errors))
 E('dlg().close()');pg.errors.clear()

 # 15) débito insuficiente
 openp('main')
 E("D.method='deb'")
 before=copy.deepcopy(get('main'))
 E("()=>{const m=S.months['2026-12'];window.__savedIncome=m.income;m.income=[{id:'i1',name:'Débito',amount:0,role:'debit'}]}")
 savebtn()
 check(E('dlg().open'),'débito insuficiente: sigue abierto')
 check(get('main')==before,'débito insuficiente: no cambia')
 check(any(x.startswith('DIALOG:') for x in pg.errors),'débito insuficiente: aviso')
 E("()=>{S.months['2026-12'].income=window.__savedIncome;dlg().close()}");pg.errors.clear()

 # 16) error inesperado durante el guardado
 openp('main')
 E("""()=>{window.__oldCompute=computeShares;computeShares=function(){throw new Error('fallo de prueba')};try{saveP()}finally{computeShares=window.__oldCompute}}""")
 check(any(x.startswith('DIALOG:') and 'error' in x.lower() for x in pg.errors),'error inesperado: aviso '+str(pg.errors))
 check(all(x.startswith('DIALOG:') or 'fallo de prueba' in x for x in pg.errors),'solo error simulado '+str(pg.errors))
 E('dlg().close()');pg.errors.clear()

 # 17) compra nueva con descuento
 E("""()=>{S.cur='2026-12';editP();window.__newId=D.id;D.store='Tienda Demo';D.date='2026-12-19';D.cat='💸 Envíos a familia';
 D.total=18;delete D.tax;D.method='';D.list=[{a:20,n:'Regalo de ejemplo',own:['Yo']},{a:-2,n:'Promoción aplicada',c:'📦 Otros',own:['Yo']}];D._io=true;drawP()}""")
 setvals(['Papi']);savebtn();nid=E('window.__newId');good(nid,['Papi'])

 # 18) reporte por beneficiario
 def lines(id,k='2026-12'):
  return E("""([id,k])=>xHist(k).filter(h=>h.id===id).flatMap(h=>h.lines.map(l=>[l.n,l.a]))""",[id,k])
 check(lines('main')==[['Mami',38.99],['Mami',33.99],['Papi',19.6]],'reporte '+str(lines('main')))
 check(lines('move','2026-11')==[['Mami',38.99],['Papi',33.99],['Papi',19.6]],'reporte otro mes')
 rows={r[0]:r[1] for r in E("xTable('2026-12').rows.map(r=>[r.n,r.m])")}
 check(rows.get('Mami',0)>0 and rows.get('Papi',0)>0 and not rows.get('Sin destinatario'),'tabla de envíos '+str(rows))
 E("()=>{S.cur='2026-12';tab='rep';render()}");pg.wait_for_timeout(150)
 txt=E("(document.getElementById('xpcard')||{}).textContent||''")
 check('Mami' in txt and 'Papi' in txt,'tarjeta de Reportes muestra beneficiarios')

 # 19) recargar la app
 E("save()");pg.reload();pg.wait_for_timeout(1000)
 E("()=>{unlocked=true;try{closeLock()}catch(e){};document.body.classList.remove('locked');S.cur='2026-12';render()}")
 openp('main');check(shown()==['Mami','Mami','Papi'],'persiste después de recargar '+str(shown()))
 E("""()=>{document.querySelectorAll('.toast').forEach(x=>x.remove());
  const d=dlg();const box=document.getElementById('itbox');d.scrollTop+=box.getBoundingClientRect().top-d.getBoundingClientRect().top-12;
  const w=document.createElement('div');w.id='demoW';w.textContent='DATOS DE EJEMPLO';
  w.style.cssText='position:fixed;top:48%;left:0;right:0;text-align:center;font:700 27px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.38);transform:rotate(-18deg);pointer-events:none;z-index:2147483647';
  d.append(w)}""")
 pg.wait_for_timeout(150)
 os.makedirs(SH,exist_ok=True)
 pg.screenshot(path=os.path.join(SH,'v201-para-por-item.png'))
 check(not pg.errors,'sin errores de consola '+str(pg.errors))
print('test_v201 OK',ok)
