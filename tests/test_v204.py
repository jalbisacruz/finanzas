"""v204 (DATOS DE EJEMPLO): contraste, beneficiario único y secciones cerradas al abrir.
python3 tests/test_v204.py [raíz]
"""
import os, sys, copy, re, json
HERE0=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE0)
from harness import app, FIX, HERE, METRICS_JS
ROOT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.dirname(HERE)
ok=0
def check(c,m):
 global ok
 if not c: raise AssertionError(m)
 ok+=1

def movement(id,amount,benef,**kw):
 p={'id':id,'date':'2026-10-01','amount':amount,'cat':'🙌 Donaciones','desc':'Donación de ejemplo',
    'method':'deb','xfer':True,'benef':benef}
 p.update(kw);return p

single=movement('single',5,[{'n':'Persona Demo','a':4}])
multi=movement('multi',10,[{'n':'Persona Demo','a':3},{'n':'Otra Persona','a':6}])
rated=movement('rated',20,[{'n':'Persona Demo','a':19,'cup':6080}],cat='💸 Envíos a familia',rate=320)
good=movement('good',8,[{'n':'Persona Demo','a':8}])
S=copy.deepcopy(FIX);S['cur']='2026-10'
S['months']['2026-10']['personal'].extend(copy.deepcopy([single,multi,rated,good]))

GET="""id=>{const m=findMonth('personal',id);return m?m.personal.find(x=>x.id===id):null}"""
STORED="""id=>{const s=JSON.parse(localStorage.getItem('finanzas-v1'));for(const m of Object.values(s.months)){const p=(m.personal||[]).find(x=>x.id===id);if(p)return p}return null}"""
def unlock(pg):
 pg.evaluate("()=>{unlocked=true;try{closeLock()}catch(e){};document.body.classList.remove('locked');render()}")
 pg.wait_for_timeout(150)

def edit(pg,id,amount=None,date=None):
 pg.evaluate("id=>{if(dlg().open)dlg().close();mvEdit(id)}",id)
 if amount is not None:pg.locator('#mva').fill(str(amount))
 if date is not None:pg.locator('#mvf').fill(date)
 pg.locator('#mvsave').click()
 pg.wait_for_timeout(100)

STATE="""()=>[...document.querySelectorAll('#v .card.colb')].filter(c=>!c.closest('dialog,.hero,#herocard')).map(c=>({id:c.id,k:c.dataset.ck,closed:c.classList.contains('col')}))"""
def clean(p):
 p=copy.deepcopy(p);p.pop('catId',None);return p
def is_open(pg,id):
 return pg.evaluate("id=>{const c=document.getElementById(id);return !!c&&!c.classList.contains('col')}",id)

with app(ROOT,state=S,width=390,height=844,new_look=True,expand=False) as pg:
 E=pg.evaluate
 check(int(E('CODE_V').replace('v',''))>=204,'CODE_V v204 o posterior')
 sw=open(os.path.join(ROOT,'sw.js')).read()
 check(int(re.search(r"const C='finanzas-v(\d+)'",sw).group(1))>=204,'caché actualizada')
 check("'./v204.js'" in sw and "'./v204.css'" in sw,'archivos nuevos en caché')
 check(E("!!document.getElementById('v204css')&&(document.getElementById('v205css') ? document.getElementById('v204css').nextElementSibling===document.getElementById('v205css')&&document.head.lastElementChild.id==='v205css' : document.head.lastElementChild.id==='v204css')"),'v204.css cargada y v205.css después cuando existe')

 # reparaciones
 p=E(GET,'single')
 check(p['benef'][0]['a']==5 and p.get('_v204fix') is True,'donación reparada '+str(p))
 check(E(STORED,'single')['benef'][0]['a']==5,'reparación persistida')
 check(clean(E(GET,'multi'))==multi,'varios beneficiarios intactos al abrir '+str(E(GET,'multi')))
 check(clean(E(GET,'rated'))==rated,'movimiento con tasa intacto al abrir '+str(E(GET,'rated')))
 check(clean(E(GET,'good'))==good,'movimiento correcto intacto')
 check(E("window._v204.syncOne(S,'dry')")==[],'reparación idempotente')
 check(E("xByPerson('2026-10')") is not None,'reporte por beneficiario disponible')

 # contraste en todas las pestañas; inicio cerrado
 allkeys={}
 for t in ['ini','mov','cal','rep','cfg']:
  E("t=>navGo(t)",t);pg.wait_for_timeout(80)
  st=E(STATE)
  check(all(c['closed'] for c in st),t+': secciones cerradas al abrir '+str(st))
  style=E("""()=>{const c=[...document.querySelectorAll('#v .card')].find(c=>!c.classList.contains('hero')&&!c.classList.contains('p'));
   const s=getComputedStyle(c);return {body:getComputedStyle(document.body).backgroundColor,card:s.backgroundColor,border:s.borderTopWidth,borderStyle:s.borderTopStyle,shadow:s.boxShadow}}""")
  check(style['body']!=style['card'] and style['card']=='rgb(255, 255, 255)',t+': fondo distinto de tarjeta '+str(style))
  check(style['border']=='1px' and style['borderStyle']=='solid' and style['shadow']!='none',t+': tarjeta con borde y sombra '+str(style))
  for c in st:allkeys[c['k']]=0
  if st:
   id=st[0]['id']
   E("id=>{const s=document.getElementById(id).querySelector(':scope>h2>.cv');s.click()}",id)
   check(is_open(pg,id),t+': se abre al tocar '+id)
   E("render()")
   check(is_open(pg,id),t+': sigue abierta al volver a dibujar '+id)
   E("()=>{navGo(tab==='ini'?'rep':'ini')}")
   E("t=>navGo(t)",t)
   check(is_open(pg,id),t+': sigue abierta al cambiar de pestaña '+id)
   others=E(STATE)
   check(all(c['closed'] for c in others if c['id']!=id),t+': las demás siguen cerradas '+str(others))
   E("id=>{document.getElementById(id).querySelector(':scope>h2>.cv').click();render()}",id)
   check(not is_open(pg,id),t+': se cierra normalmente '+id)

 # tarjetas especiales del informe y de Hoy
 E("navGo('rep')");check(not is_open(pg,'v199bal'),'Balance financiero cerrado')
 E("navGo('ini')");check(not is_open(pg,'fccard'),'Saldo futuro cerrado')
 check(E("""()=>{const h=document.getElementById('herocard');return !h.classList.contains('col')&&getComputedStyle(h).backgroundImage.includes('linear-gradient')&&getComputedStyle(document.querySelector('header')).backgroundColor==='rgb(15, 23, 42)'}"""),'encabezado y Disponible ahora sin cambios')
 check(E("!document.getElementById('balcard').classList.contains('col')"),'tarjeta no plegable intacta')

 # controles distinguibles y texto legible
 ctl=E("""()=>{
 const c=document.getElementById('plancard');
 const box=document.createElement('div');box.id='test204';
 box.innerHTML='<button class="sec">Secundario</button><button class="chip">Filtro</button><input id="t204i"><div class="row">A</div><div class="row">B</div><span class="muted">Texto</span>';
 c.appendChild(box);
 const q=s=>getComputedStyle(box.querySelector(s));
 const lum=x=>{const a=x.match(/[\\d.]+/g).slice(0,3).map(Number).map(v=>{v/=255;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]};
 const ratio=x=>{const a=lum(x),b=lum('rgb(255,255,255)');return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)};
 const r={sec:q('.sec').boxShadow,chip:q('.chip').boxShadow,input:q('input').borderTopColor,row:q('.row').borderBottomColor,muted:ratio(q('.muted').color)};
 box.remove();return r;
 }""")
 if E("!!document.getElementById('v205css')"):
  check(ctl['sec']=='none' and ctl['chip']=='none','botones y filtros sin contorno '+str(ctl))
  check(ctl['input']=='rgb(213, 219, 227)' and ctl['row']=='rgb(229, 233, 239)','campos y separadores suaves '+str(ctl))
 else:
  check('inset' in ctl['sec'] and 'inset' in ctl['chip'],'botones y filtros con borde '+str(ctl))
  check(ctl['input']=='rgb(132, 148, 168)' and ctl['row']=='rgb(203, 213, 225)','campos y separadores '+str(ctl))
 check(ctl['muted']>=4.5,'texto secundario legible '+str(ctl))

 # banco y flujos
 E("navGo('mov')")
 flows=E("""()=>[...document.querySelectorAll('#bal-cards .v168cf')].map(x=>x.classList.contains('v170col'))""")
 check(all(flows),'flujos de tarjetas cerrados '+str(flows))
 E("document.querySelector('#bal-cards>h2>.cv').click()")
 if flows:
  E("document.querySelector('#bal-cards .v170ch .n').click()")
  check(E("!document.querySelector('#bal-cards .v168cf').classList.contains('v170col')"),'flujo se abre')
  E("render()")
  check(E("!document.querySelector('#bal-cards .v168cf').classList.contains('v170col')"),'flujo sigue abierto al dibujar')

 # detalles asíncronos y diálogos
 E("""()=>{navGo('cfg');const c=document.getElementById('bkcfg');const d=document.createElement('div');d.id='bklisttest';
 d.innerHTML=bkTreeHtml([{id:'2026_12_30_antes',createdAt:1}]);c.appendChild(d)}""")
 pg.wait_for_timeout(100)
 E("""()=>{const d=document.createElement('div');document.getElementById('bkcfg').appendChild(d);
 d.outerHTML='<div id="tree204">'+bkTreeHtml([{id:'2026-12-30_test',createdAt:1}])+'</div>'}""")
 pg.wait_for_timeout(100)
 check(E("document.querySelectorAll('#tree204 details').length===3&&document.querySelectorAll('#tree204 details[open]').length===0"),'árbol de respaldos cerrado')
 E("document.querySelector('#tree204 details').open=true");pg.wait_for_timeout(100)
 E("""()=>{document.getElementById('tree204').innerHTML='';document.getElementById('tree204').outerHTML='<div id="tree204">'+bkTreeHtml([{id:'2026-12-30_test',createdAt:1}])+'</div>'}""")
 pg.wait_for_timeout(100)
 check(E("document.querySelector('#tree204 details').open"),'detalle queda abierto durante la sesión')

 E("""()=>{xferDlg();const d=document.createElement('section');d.id='dialog204';d.className='card colb';d.dataset.ck='dialog204';
 d.innerHTML='<h2>Prueba</h2><details open><summary>Detalle</summary>Contenido</details>';dlg().appendChild(d)}""")
 pg.wait_for_timeout(100)
 check(E("!document.getElementById('dialog204').classList.contains('col')&&document.querySelector('#dialog204 details').open"),'diálogos no se pliegan')
 check(E("getComputedStyle(dlg()).backgroundColor==='rgb(255, 255, 255)'&&getComputedStyle(dlg()).boxShadow!=='none'"),'diálogo con contraste')
 E("dlg().close()")

 # editar y guardar
 E("navGo('mov')")
 edit(pg,'single',7.25)
 p=E(GET,'single')
 check(p['amount']==7.25 and p['benef'][0]['a']==7.25,'editar monto sincroniza beneficiario '+str(p))
 check(E(STORED,'single')['benef'][0]['a']==7.25,'edición persistida')
 edit(pg,'good',9,'2026-09-20')
 p=E(GET,'good')
 check(p['amount']==9 and p['benef'][0]['a']==9 and p['date']=='2026-09-20','editar y cambiar de mes '+str(p))
 before=E("JSON.parse(JSON.stringify(findMonth('personal','single').personal.find(x=>x.id==='single')))")
 E("mvEdit('single');document.getElementById('mva').value='0'")
 pg.locator('#mvsave').click()
 check(E(GET,'single')==before,'monto inválido no cambia nada')
 pg.errors[:]=[e for e in pg.errors if not e.startswith('DIALOG:')]
 E("dlg().close()")
 edit(pg,'multi',11);edit(pg,'rated',21)
 check(E(GET,'multi')['benef']==multi['benef'],'editar varios beneficiarios no los cambia')
 check(E(GET,'rated')['benef']==rated['benef'] and E(GET,'rated')['rate']==320,'editar con tasa no cambia beneficiario')

 E("""()=>{const p=findMonth('personal','single').personal.find(x=>x.id==='single');p.amount=6;save()}""")
 check(E(STORED,'single')['benef'][0]['a']==6,'guardado central sincroniza')

 # copia recibida desde la nube
 E("""()=>{document.querySelector('#movcard>h2>.cv').click()}""")
 opened=is_open(pg,'movcard')
 E("""()=>{const s=JSON.parse(JSON.stringify(S));const p=s.months['2026-10'].personal.find(x=>x.id==='single');p.benef[0].a=1;delete p._v204fix;setState(s)}""")
 check(E(GET,'single')['benef'][0]['a']==6,'copia de la nube reparada')
 check(is_open(pg,'movcard')==opened,'actualizar datos conserva secciones de la sesión')

 # nueva apertura: ignora lo recordado
 E("""keys=>{localStorage.setItem('finanzas-collapsed',JSON.stringify(keys))}""", {**allkeys,'mov:bal-cards':0})
 pg.reload();pg.wait_for_timeout(900);unlock(pg)
 for t in ['ini','mov','cal','rep','cfg']:
  E("t=>navGo(t)",t);pg.wait_for_timeout(60)
  st=E(STATE)
  check(all(c['closed'] for c in st),t+': todo cerrado al volver a abrir '+str(st))
 check(E(GET,'single')['benef'][0]['a']==6,'beneficiario correcto tras recargar')

 E("navGo('ini');document.querySelector('#plancard>h2>.cv').click()")
 E("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
 check(not is_open(pg,'plancard'),'restaurar la PWA desde caché cierra secciones')

 pg.emulate_media(color_scheme='dark')
 expected_bg='rgb(236, 239, 243)' if E("!!document.getElementById('v205css')") else 'rgb(226, 232, 240)'
 check(E("getComputedStyle(document.body).backgroundColor")==expected_bg,'tema claro existente se mantiene')
 check(not pg.errors,'sin errores de consola '+str(pg.errors))

print('test_v204 OK',ok)
