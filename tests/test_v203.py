"""v203 (DATOS DE EJEMPLO): el reparto guardado de una compra con descuento negativo
coincide con el que muestra la ventana, también después de volver a abrir la app.
python3 tests/test_v203.py [raíz]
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

def amazon(id,shares=None,**kw):
 p={'id':id,'store':'Tienda Demo','date':'2026-12-18','total':95.42,'mode':'fam','who':['Yo','Tony','Carlos'],
  'shares':shares or {'Tony':-1.82,'Carlos':-0.91,'Yo':98.15},'method':'card:Visa Test','tax':6.24,'cat':REM,
  'list':[{'a':38.99,'n':'Sandalias de ejemplo A','c':REM,'para':'Mami','own':['Yo']},
   {'a':33.99,'n':'Sandalias de ejemplo B','c':REM,'para':'Mami','own':['Yo']},
   {'a':19.6,'n':'Gorra de ejemplo','c':REM,'para':'Papi','own':['Yo']},
   {'a':-3.4,'n':'Promoción aplicada','c':'📦 Otros','own':['Yo']}],
  '_v160msg':'Se aplicaron los descuentos a cada ítem. El total cuadra.','_v160kind':'net'}
 p.update(kw);return p

def mk(ps):
 S=copy.deepcopy(FIX);S['cur']='2026-12';S['recipients']=['Mami','Papi']
 for k in ['2026-11','2026-12']:
  S['months'][k]={'income':[{'id':'i1','name':'Débito','amount':900,'role':'debit'}],
   'cards':copy.deepcopy(S['months']['2026-10']['cards']),'bills':[],'personal':[],
   'purchases':copy.deepcopy(ps) if k=='2026-12' else []}
 return S

GET="""id=>{let p=null;Object.values(S.months).forEach(m=>(m.purchases||[]).forEach(x=>{if(x.id===id)p=x}));return p}"""
STORED="""id=>{let p=null;Object.values(JSON.parse(localStorage.getItem('finanzas-v1')).months).forEach(m=>(m.purchases||[]).forEach(x=>{if(x.id===id)p=x}));return p}"""
def unlock(pg):
 pg.evaluate("()=>{unlocked=true;try{closeLock()}catch(e){};document.body.classList.remove('locked');render()}")
 pg.wait_for_timeout(200)

def dialog_shares(pg,id):
 pg.evaluate("id=>{if(dlg().open)dlg().close();editP(id)}",id);pg.wait_for_timeout(120)
 d=pg.evaluate("JSON.parse(JSON.stringify(D.shares))")
 txt=pg.evaluate("dlg().innerText")
 pg.evaluate("dlg().close()")
 return d,txt

def resave(pg,id):
 pg.evaluate("id=>{if(dlg().open)dlg().close();editP(id)}",id);pg.wait_for_timeout(120)
 shown=pg.evaluate("JSON.parse(JSON.stringify(D.shares))")
 check(not pg.locator('#psave').is_disabled(),id+': Guardar habilitado')
 pg.locator('#psave').click();pg.wait_for_timeout(150)
 check(not pg.evaluate('dlg().open'),id+': diálogo cerrado '+str(pg.errors))
 return shown

def reload(pg):
 pg.reload();pg.wait_for_timeout(900);unlock(pg)

def eq(a,b):
 ws=set(a or {})|set(b or {})
 return all(abs(float((a or {}).get(w,0) or 0)-float((b or {}).get(w,0) or 0))<0.005 for w in ws)

# ---------- 1) reparación al abrir: la compra dañada queda como la muestra la ventana ----------
S=mk([amazon('amz')])
with app(ROOT,now='2026-12-30T10:00:00',state=S,width=390,height=1000,new_look=True) as pg:
 E=pg.evaluate
 ver=E('CODE_V');check(ver>='v203','CODE_V '+str(ver))
 html=pg.content();check(html.index('v203.js?v=203')>html.index('v202.js?v=202'),'index carga v203')
 sw=open(os.path.join(ROOT,'sw.js')).read()
 check(int(re.search(r"const C='finanzas-v(\d+)'",sw).group(1))>=203 and "'./v203.js'" in sw,'sw.js v203')
 p=E(GET,'amz')
 check(eq(p['shares'],{'Tony':0,'Carlos':0,'Yo':95.42}),'reparada al abrir '+str(p['shares']))
 check(p.get('_v203fix') is True,'marca _v203fix')
 check(eq(E(STORED,'amz')['shares'],p['shares']),'reparación guardada en el dispositivo')
 check([x.get('para') for x in p['list'][:3]]==['Mami','Mami','Papi'],'beneficiarios intactos')
 d,txt=dialog_shares(pg,'amz')
 check(eq(d,p['shares']),'ventana = guardado '+str(d)+' '+str(p['shares']))
 check('Compartido $0.00' in txt,'compartido cero')
 # guardar otra vez y recargar: sigue bien
 shown=resave(pg,'amz')
 check(eq(E(GET,'amz')['shares'],shown),'tras guardar = ventana '+str(E(GET,'amz')['shares']))
 reload(pg)
 p=E(GET,'amz')
 d,_=dialog_shares(pg,'amz')
 check(eq(p['shares'],{'Tony':0,'Carlos':0,'Yo':95.42}) and eq(d,p['shares']),'tras recargar sigue bien '+str(p['shares']))
 # llega desde la nube una copia vieja con el reparto dañado: se corrige igual
 E("""()=>{const s=JSON.parse(JSON.stringify(S));s.months['2026-12'].purchases[0].shares={Tony:-1.82,Carlos:-0.91,Yo:98.15};delete s.months['2026-12'].purchases[0]._v203fix;setState(s)}""")
 pg.wait_for_timeout(100)
 check(eq(E(GET,'amz')['shares'],{'Tony':0,'Carlos':0,'Yo':95.42}),'copia de la nube dañada corregida '+str(E(GET,'amz')['shares']))
 check(not pg.errors,'sin errores '+str(pg.errors))

# ---------- 2) compra correcta con descuento: guardar y recargar no cambia nada ----------
S=mk([amazon('ok',shares={'Tony':0,'Carlos':0,'Yo':95.42})])
with app(ROOT,now='2026-12-30T10:00:00',state=S,width=390,height=1000,new_look=True) as pg:
 E=pg.evaluate
 p=E(GET,'ok')
 # v92 la daña durante la carga y v203 la devuelve a lo correcto en la misma carga
 check(eq(p['shares'],{'Tony':0,'Carlos':0,'Yo':95.42}),'correcta: sigue correcta '+str(p['shares']))
 shown=resave(pg,'ok');reload(pg)
 p=E(GET,'ok');d,_=dialog_shares(pg,'ok')
 check(eq(p['shares'],shown) and eq(d,p['shares']),'correcta: guardar y recargar '+str(p['shares'])+' '+str(shown))
 check(not pg.errors,'sin errores '+str(pg.errors))

# ---------- 3) otros casos de descuento: lo guardado = lo que muestra la ventana, antes y después de recargar ----------
def case(id,items,tax,mode='fam',who=None,total=None):
 t=round(sum(x['a'] for x in items)+(tax or 0),2) if total is None else total
 p={'id':id,'store':'Tienda Demo','date':'2026-12-20','total':t,'mode':mode,'who':who or ['Yo','Tony','Carlos'],
    'shares':{},'method':'card:Visa Test','cat':'📦 Otros','list':items}
 if tax:p['tax']=tax
 return p
ALL=['Yo','Tony','Carlos']
cases=[
 case('disc-shared',[{'a':40,'n':'Arroz','own':ALL},{'a':20,'n':'Leche','own':['Tony']},{'a':-6,'n':'Promoción aplicada','own':ALL}],3.5),
 case('disc-shared-eq',[{'a':30,'n':'Arroz','own':ALL},{'a':15,'n':'Leche','own':['Carlos']},{'a':-4.5,'n':'Cupón','own':ALL}],2.1,mode='eq'),
 case('disc-tony',[{'a':25,'n':'Arroz','own':['Tony']},{'a':10,'n':'Leche','own':['Yo']},{'a':-5,'n':'Descuento','own':['Tony']}],2.0),
 case('disc-two',[{'a':33.33,'n':'Arroz','own':['Yo','Carlos']},{'a':12.5,'n':'Leche','own':ALL},{'a':-2.99,'n':'Promoción aplicada','own':['Carlos']}],3.01),
 case('disc-notax',[{'a':18,'n':'Arroz','own':['Yo']},{'a':9,'n':'Leche','own':ALL},{'a':-3,'n':'Promoción aplicada','own':['Yo']}],0),
 case('disc-round',[{'a':10.01,'n':'Arroz','own':['Yo']},{'a':10.01,'n':'Leche','own':['Tony']},{'a':10.01,'n':'Pan','own':['Carlos']},{'a':-0.01,'n':'Promoción aplicada','own':ALL}],1.99),
 case('no-disc',[{'a':12,'n':'Arroz','own':ALL},{'a':8,'n':'Leche','own':['Yo']}],1.3),
]
S=mk(cases)
with app(ROOT,now='2026-12-30T10:00:00',state=S,width=390,height=1000,new_look=True) as pg:
 E=pg.evaluate
 for c in cases:
  id=c['id']
  shown=resave(pg,id)
  saved=E(GET,id)['shares']
  check(eq(saved,shown),id+': guardado = ventana '+str(saved)+' vs '+str(shown))
  check(abs(sum(float(v) for v in saved.values())-c['total'])<0.005,id+': suma = total '+str(saved))
  reload(pg)
  after=E(GET,id)['shares'];d,_=dialog_shares(pg,id)
  check(eq(after,shown) and eq(d,shown),id+': tras recargar '+str(after)+' ventana '+str(d)+' antes '+str(shown))
  print(id,'ventana',shown,'guardado tras recargar',after)
 # descuento compartido por todos: se reparte según el modo
 sh=E(GET,'disc-shared')['shares']
 # resto y descuento común 50/25/25: comprobar que Tony y Carlos reciben parte del descuento (no todo a Joe)
 check(sh['Tony']>0 and sh['Carlos']>0,'descuento compartido repartido '+str(sh))
 check(not pg.errors,'sin errores '+str(pg.errors))

# ---------- 4) reparación prudente: no toca manual, sin dueños o que no cuadra ----------
man=amazon('man',mode='manual',shares={'Tony':1,'Carlos':2,'Yo':92.42})
noown=amazon('noown');del noown['list'][3]['own']
off=amazon('off',total=99.42)
S=mk([man,noown,off])
with app(ROOT,now='2026-12-30T10:00:00',state=S,width=390,height=1000,new_look=True) as pg:
 E=pg.evaluate
 check(eq(E(GET,'man')['shares'],{'Tony':1,'Carlos':2,'Yo':92.42}),'manual intacto')
 check(eq(E(GET,'noown')['shares'],{'Tony':-1.82,'Carlos':-0.91,'Yo':98.15}) and '_v203fix' not in E(GET,'noown'),'sin dueño: no se repara solo')
 check('_v203fix' not in E(GET,'off'),'no cuadra: no se marca')
 dry=E("window._v203.repair203(S,true)")
 print('dry',dry)

print('test_v203 OK',ok)
