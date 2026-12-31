"""v202 (DATOS DE EJEMPLO): el enlace compartido permite elegir una tienda de la lista de Joe.
python3 tests/test_v202.py [raíz]
"""
import os,sys,copy,re,json
HERE0=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE0)
from harness import app,FIX,HERE
ROOT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 and not sys.argv[1].startswith('--') else os.path.dirname(HERE)
SH=os.path.join(os.path.dirname(HERE),'shots')
FAKE=open(os.path.join(HERE,'fakefb.js')).read()
R={'**/firebase-config.js':"window.FB_CONFIG={projectId:'test'};",'https://www.gstatic.com/firebasejs/**':FAKE}
TT,TC,TD='TonyTokenAAAAAAAAAAAAA','CarlosTokenBBBBBBBBBBB','DisabledTokenCCCCCCCCC'
ok=0
def check(c,m):
 global ok
 if not c: raise AssertionError(m)
 ok+=1

S=copy.deepcopy(FIX);S['cur']='2026-12'
STORES=['Walmart','Publix','Aldi','Amazon','Costco','Home Depot','Mercado Español','Target','Walgreens']
S['stores']=STORES+['publix','VISA -1234']
S['links']={'Tony':{'t':TT,'on':True},'Carlos':{'t':TC,'on':True}}
cards=copy.deepcopy(S['months']['2026-10']['cards'])
ps=[]
for i,n in enumerate(['Publix','Publix','Publix','Walmart','Walmart','Costco','Aldi','Mercado Español']):
 ps.append({'id':'p%d'%i,'store':n,'date':'2026-12-%02d'%(i+1),'total':20,'mode':'fam','who':['Yo','Tony','Carlos'],'shares':{'Yo':10,'Tony':5,'Carlos':5},'method':'deb'})
ps.append({'id':'old','store':'Tienda eliminada','date':'2026-12-10','total':10,'mode':'fam','shares':{'Yo':10},'method':'deb'})
S['months']={'2026-12':{'income':[{'id':'i1','name':'Débito','amount':900,'role':'debit'}],'cards':cards,'bills':[],'personal':[],'purchases':ps}}
OLD={'v':1,'who':'Tony','lang':'es','names':{'Yo':'Joe','Tony':'Tony','Carlos':'Carlos'},'from':'Joe','updatedAt':1,'owner':'u1',
 'months':[{'k':'2026-12','label':'Dec 2026','purchases':[],'joeOwes':0,'bills':[],'billsTotal':0,'share':0,'toTransfer':0,'paid':0,'pending':0}]}
docs={'shares/'+TT:OLD,'shares/'+TD:{**OLD,'who':'Carlos'}}
init="localStorage.setItem('finanzas-sync-uid','u1');localStorage.setItem('__fsdocs',%s);"%json.dumps(json.dumps(docs))

def block(r):
 u=r.request.url
 if u.startswith('http://127.0.0.1') or u.startswith('https://www.gstatic.com/firebasejs/') or u.startswith('data:') or u.startswith('blob:'):
  return r.fallback()
 return r.abort()

submitted={}
with app(ROOT,now='2026-12-30T10:00:00',state=S,width=390,height=844,new_look=True,expand=False,routes=R,init=init) as pg:
 E=pg.evaluate
 pg.wait_for_timeout(1800)
 ver=E('CODE_V');check(ver>='v202','CODE_V '+str(ver))
 html=pg.content();check(html.index('v202.js?v=202')>html.index('v201.js?v=201'),'index carga v202')
 sw=open(os.path.join(ROOT,'sw.js')).read()
 check(int(re.search(r"const C='finanzas-v(\d+)'",sw).group(1))>=202 and "'./v202.js'" in sw,'sw.js v202')
 check(int((re.search(r'v\.js\?v=(\d+)',open(os.path.join(ROOT,'v.html')).read()) or re.search('(0)','0')).group(1))>=202,'v.html actualiza v.js')
 rules=open(os.path.join(ROOT,'firestore.rules')).read()
 check("allow update: if request.auth != null && resource.data.owner == request.auth.uid" in rules,'reglas permiten actualizar enlaces')

 # El enlace existente se actualiza solo al abrir la app, sin cambiar el token.
 d=E("t=>window.__fs.docs['shares/'+t]",TT)
 expected=['Publix','Walmart','Aldi','Costco','Mercado Español','Amazon','Home Depot','Target','Walgreens']
 check(d and d.get('stores')==expected,'tiendas escritas y ordenadas: %s'%(d and d.get('stores')))
 check(all(isinstance(x,str) for x in d['stores']) and 'Visa Test' not in json.dumps(d) and 'payPref' not in d,'solo nombres')
 check(E("S.links.Tony.t")==TT and d['owner']=='u1','mismo enlace')
 check(E("t=>window.__fs.docs['shares/'+t].stores",TC)==expected,'Carlos también')

 # Tarjeta habitual por tienda (v195), que nunca debe compartirse.
 E("""()=>{const c=L().cards;
   const ref=x=>({cid:x.cid||null,name:x.name});
   S.payPref={def:ref(c.find(x=>x.name==='Store Card')),stores:{}};
   S.payPref.stores[_v195.storeIdOf('Publix')]=ref(c.find(x=>x.name==='Visa Test'));
   const I=S.catalog.items;const it=Object.values(I).find(x=>x&&x.t==='store'&&x.key==='Home Depot');
   it.name='Casa y Jardín';
   if(typeof lblDirty==='function')lblDirty();
   save();}""")
 E("()=>linksWrite(true)")
 d=E("t=>window.__fs.docs['shares/'+t]",TT)
 check('Casa y Jardín' in d['stores'] and 'Home Depot' not in d['stores'],'nombre visible de tienda renombrada')
 check('Visa Test' not in json.dumps(d) and 'Store Card' not in json.dumps(d) and 'payPref' not in json.dumps(d),'no comparte tarjetas')

 # Cambios automáticos y límite de 60.
 before=E("t=>window.__fs.log.filter(x=>x==='shares/'+t).length",TT)
 E("()=>linksWrite(false)")
 check(E("t=>window.__fs.log.filter(x=>x==='shares/'+t).length",TT)==before,'no reescribe si no cambió')
 many=E("""()=>{const old=S.stores.slice();S.stores=old.concat(Array.from({length:80},(_,i)=>'Comercio '+(i+1)));const r=snapFor('Tony').stores;S.stores=old;return r}""")
 check(len(many)==60,'límite de 60')
 E("()=>{S.stores.push('Nueva Tienda Joe');save()}");pg.wait_for_timeout(1500)
 check('Nueva Tienda Joe' in E("t=>window.__fs.docs['shares/'+t].stores",TT),'añadir tienda actualiza el enlace')
 E("()=>{S.stores=S.stores.filter(x=>x!=='Nueva Tienda Joe');save()}");pg.wait_for_timeout(1500)
 d=E("t=>window.__fs.docs['shares/'+t]",TT)
 check('Nueva Tienda Joe' not in d['stores'],'quitar tienda actualiza el enlace')
 saved=E("JSON.parse(JSON.stringify(S))")
 check(not pg.errors,'sin errores app: %s'%pg.errors)

 # Página compartida leyendo el documento del Firestore falso.
 base='/'.join(pg.url.split('/')[:3])
 ctx=pg.context.browser.new_context(viewport={'width':390,'height':844},service_workers='block',locale='es-US',has_touch=True)
 vp=ctx.new_page();errs=[]
 vp.on('pageerror',lambda e:errs.append('PE:'+str(e)))
 vp.on('console',lambda m:m.type=='error' and errs.append('CE:'+m.text))
 vp.route('**/*',block)
 for pat,body in R.items():
  vp.route(pat,(lambda b:(lambda r:r.fulfill(body=b,content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'})))(body))
 vp.goto(base+'/manifest.json')

 def open_public(doc):
  vp.evaluate("d=>{localStorage.clear();localStorage.setItem('__fsdocs',JSON.stringify(d));localStorage.setItem('v-lang','es')}",{'shares/'+TT:doc})
  vp.goto(base+'/v.html?t='+TT);vp.wait_for_selector('#vreg')
  vp.click('#vreg');vp.wait_for_selector('#regform')

 def chips():return vp.locator('#rstores [data-st]').all_inner_texts()
 def sent():
  ds=vp.evaluate("window.__fs.docs")
  return [v for k,v in ds.items() if k.startswith('shares/'+TT+'/inbox/')]

 open_public(d)
 check(chips()==d['stores'][:6],'muestra las más usadas: %s'%chips())
 vp.tap('#rstores [data-stmore]')
 check(chips()==d['stores'],'ver todas')
 vp.tap('#rstores [data-stmore]')
 check(len(chips())==6,'ver menos')

 vp.fill('#rstore','espanol')
 check(chips()==['Mercado Español'],'filtra sin importar acentos: %s'%chips())
 check(vp.evaluate("document.activeElement.id")=='rstore','conserva el foco al escribir')
 vp.tap('#rstores [data-st]')
 check(vp.input_value('#rstore')=='Mercado Español' and vp.evaluate('REG.store')=='Mercado Español','elegir llena Tienda')
 check(vp.locator('#rstores .chip.on').inner_text()=='Mercado Español','marca la elegida')
 vp.click('#regform > .chips button.chip:has-text("Arianna")')
 check(vp.input_value('#rstore')=='Mercado Español' and vp.locator('#rstores .chip.on').count()==1,'se conserva al cambiar comprador')
 vp.fill('#rtot','25');vp.click('#rsend');vp.wait_for_timeout(300)
 ds=sent();check(len(ds)==1 and ds[0]['store']=='Mercado Español' and ds[0]['by']=='Arianna','envía tienda elegida: %s'%ds)

 vp.click('#vreg');vp.fill('#rstore','  ')
 vp.click('#rstores [data-st]:text-is("Publix")')
 check(vp.input_value('#rstore')=='Publix','otro toque')

 os.makedirs(SH,exist_ok=True)
 vp.evaluate("""()=>{document.querySelectorAll('.toast,#demoW').forEach(x=>x.remove());
   document.getElementById('regform').scrollIntoView({block:'start'});window.scrollBy(0,-8);
   const w=document.createElement('div');w.id='demoW';w.textContent='DATOS DE EJEMPLO';
   w.style.cssText='position:fixed;top:48%;left:0;right:0;text-align:center;font:700 28px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.45);transform:rotate(-18deg);pointer-events:none;z-index:2147483647;letter-spacing:.04em';
   document.body.append(w)}""")
 check(vp.evaluate("document.documentElement.scrollWidth<=window.innerWidth"),'sin desborde horizontal')
 vp.screenshot(path=os.path.join(SH,'v202-enlace-tiendas.png'))
 vp.evaluate("document.getElementById('demoW').remove()")
 vp.fill('#rtot','18');vp.click('#rsend');vp.wait_for_timeout(300)
 check(any(x['store']=='Publix' for x in sent()),'envía Publix')

 vp.click('#vreg');vp.fill('#rstore','walmart')
 check(chips()==['Walmart'],'filtra mayúsculas')
 vp.fill('#rtot','12');vp.click('#rsend');vp.wait_for_timeout(300)
 check(any(x['store']=='Walmart' for x in sent()),'envía el nombre exacto si se escribió distinto')

 vp.click('#vreg');vp.fill('#rstore','Farmacia Nueva')
 check(chips()==[] and 'Tienda nueva' in vp.inner_text('#rstores'),'permite tienda nueva')
 vp.fill('#rtot','9');vp.click('#rsend');vp.wait_for_timeout(300)
 check(any(x['store']=='Farmacia Nueva' for x in sent()),'envía tienda nueva')

 vp.click('#vreg');vp.fill('#rstore','Casa');vp.click('#rstores [data-st]:text-is("Casa y Jardín")')
 vp.fill('#rtot','11');vp.click('#rsend');vp.wait_for_timeout(300)
 check(any(x['store']=='Casa y Jardín' for x in sent()),'envía tienda renombrada')
 submitted=vp.evaluate("window.__fs.docs")
 for x in sent():
  check(set(x)<= {'by','store','date','total','tax','items','at','scan'},'formato de envío sin cambios')

 # Nombre con caracteres HTML se muestra como texto.
 weird=copy.deepcopy(d);weird['stores']=['<img src=x onerror=alert(1)>',"Sam's Club"]
 open_public(weird)
 check(chips()==weird['stores'] and vp.locator('#rstores img').count()==0,'nombres escapados')
 vp.locator('#rstores [data-st]').nth(1).click()
 check(vp.input_value('#rstore')=="Sam's Club","nombre con apóstrofo")

 # Enlace antiguo sin la lista.
 legacy=copy.deepcopy(d);legacy.pop('stores',None)
 open_public(legacy)
 check(vp.locator('#rstores').count()==0 and vp.locator('#rstore').count()==1,'enlace antiguo: texto libre')
 vp.fill('#rstore','Tienda anterior');vp.fill('#rtot','7');vp.click('#rsend');vp.wait_for_timeout(300)
 check([x['store'] for x in sent()]==['Tienda anterior'],'enlace antiguo envía')
 check(not errs,'cero errores de consola en el enlace: %s'%errs)
 ctx.close()

 # Joe aprueba las compras recibidas.
 E("""(docs)=>{let i=0;INBOX=[];for(const [k,v] of Object.entries(docs))if(k.startsWith('shares/')&&k.includes('/inbox/'))INBOX.push({...v,id:'in'+(i++),t:S.links.Tony.t,link:'Tony',at:1});
   INBOX.push({id:'lower',t:S.links.Tony.t,link:'Tony',by:'Tony',store:'  publix ',date:'2026-12-30',total:15,at:1});}""",submitted)
 E("()=>{const x=INBOX.find(y=>y.id==='lower');inboxOpen(x.id)}");pg.wait_for_timeout(100)
 check(E("D.store")=='Publix','aprobación normaliza mayúsculas y espacios')
 check(E("D.method")=='' and E("D.paidBy")=='Tony','compra de Tony no toca tarjetas de Joe')
 check(E("""()=>{const s=[...dlg().querySelectorAll('select')].find(x=>(x.getAttribute('onchange')||'').startsWith('D.store'));return s&&s.value}""")=='Publix','selector principal muestra la tienda')
 E("saveP()");pg.wait_for_timeout(200)
 check(E("!!S.months['2026-12'].purchases.find(p=>p.inboxId==='lower'&&p.store==='Publix'&&p.paidBy==='Tony'&&p.method==='')"),'guardada con la tienda correcta')

 for name,want in [('Casa y Jardín','Home Depot'),('Farmacia Nueva','Farmacia Nueva'),('Mercado Español','Mercado Español')]:
  iid=E("n=>INBOX.find(x=>x.store===n).id",name)
  E("id=>inboxOpen(id)",iid);pg.wait_for_timeout(80)
  check(E("D.store")==want,'abrir %s -> %s (%s)'%(name,want,E("D.store")))
  E("saveP()");pg.wait_for_timeout(150)
  check(E("([id,w])=>!!S.months['2026-12'].purchases.find(p=>p.inboxId===id&&p.store===w)",[iid,want]),'guardar '+want)

 E("editP()")
 E("""()=>{const s=[...dlg().querySelectorAll('select')].find(x=>(x.getAttribute('onchange')||'').startsWith('D.store'));s.value='Publix';s.dispatchEvent(new Event('change'))}""")
 pg.wait_for_timeout(100)
 check(E("D.method")=='card:Visa Test','compra de Joe conserva tarjeta habitual de la tienda')
 E("dlg().close()")
 check(not pg.errors,'cero errores de consola en la app: %s'%pg.errors)

# Inicio de sesión que tarda más de lo que espera el temporizador inicial: igual se actualiza.
late=copy.deepcopy(S);late['links']={'Tony':{'t':TT,'on':True},'Carlos':{'t':TD,'on':False}}
cloud=copy.deepcopy(late);cloud['updatedAt']=(S.get('updatedAt') or 0)+100000
local=copy.deepcopy(late);local['links']={}
ldocs=copy.deepcopy(docs)
ldocs['users/u1/data/state']={'state':json.dumps(cloud),'updatedAt':cloud['updatedAt'],'ver':cloud.get('version',2)}
linit="window.__authOut=true;localStorage.setItem('finanzas-sync-uid','u1');localStorage.setItem('__fsdocs',%s);"%json.dumps(json.dumps(ldocs))
with app(ROOT,now='2026-12-30T10:00:00',state=local,width=390,height=844,new_look=True,routes=R,init=linit) as pg:
 E=pg.evaluate
 check('stores' not in E("t=>window.__fs.docs['shares/'+t]",TT),'sin sesión no escribe')
 E("()=>{window.__authOut=false;window.__authCb({uid:'u1',email:'test@example.com'})}")
 pg.wait_for_timeout(3000)
 d2=E("t=>window.__fs.docs['shares/'+t]",TT)
 check(d2.get('stores') and d2['stores'][0]=='Publix','inicio de sesión posterior y enlace que llega de la nube: %s'%d2)
 check('stores' not in E("t=>window.__fs.docs['shares/'+t]",TD),'enlace desactivado no se escribe')
 check(not pg.errors,'cero errores inicio posterior: %s'%pg.errors)
print('test_v202 OK',ok)
