"""v206 (DATOS DE EJEMPLO): línea sencilla «Pendiente de noviembre» en el desglose de Tony.
python3 tests/test_v206.py [raíz]
"""
import ast, os, sys, copy, re, subprocess, tempfile
HERE0=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE0)
from harness import app, FIX, HERE
ROOT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.dirname(HERE)
SH=os.path.join(os.path.dirname(HERE),'shots');os.makedirs(SH,exist_ok=True)
ok=0
def check(c,m):
 global ok
 if not c: raise AssertionError(m)
 ok+=1

# Reutiliza solo las funciones de datos ficticios de la prueba v188.
ns={'copy':copy,'FIX':FIX}
tree=ast.parse(open(os.path.join(HERE,'test_v188.py')).read())
tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('blank','settle','st')]
exec(compile(tree,'test_v188.py','exec'),ns)

def state():
 S=ns['st']();m=S['months']['2026-12']
 b=next(b for b in m['bills'] if b['id']=='dseg')
 b['amount']=476.08;b['sheet']={'total':476.08,'sp':{'Joe':476.08,'Tony':0,'Carlos':0}}
 m['purchases'].append({'id':'demoTony','store':'Tienda Demo','date':'2026-12-02','total':814.70,
   'method':'deb','mode':'eq','who':['Yo','Tony'],'shares':{'Tony':407.35,'Carlos':0,'Yo':407.35}})
 return S

OLD=['Por cobrar Tony (compras de','por cobrar Tony (compras de','se pagó la letra completa',
 'quedaron por cobrar','Owed by Tony','the car letter was paid in full','stayed as an amount owed']
def clean(t,where):
 bad=[x for x in OLD if x in t]
 check(not bad,where+': texto anterior '+str(bad)+'\n'+t)

FAKE=open(os.path.join(HERE,'fakefb.js')).read()
R={'**/firebase-config.js':"window.FB_CONFIG={projectId:'test'};",'https://www.gstatic.com/firebasejs/**':FAKE}
def norm(t):return re.sub(r'\s+',' ',t)

with tempfile.TemporaryDirectory() as tmp:
 for lang in ('es','en'):
  with app(ROOT,state=state(),lang=lang,routes=R,now='2026-12-03T10:30:00',new_look=True,width=390,height=900,expand=False) as pg:
   E=pg.evaluate
   check(int(E('CODE_V')[1:])>=206,'versión')
   sw=open(os.path.join(ROOT,'sw.js')).read()
   check(int(re.search(r"const C='finanzas-v(\d+)'",sw).group(1))>=206,'caché')
   check("'./v188.js'" in sw and "'./v189.js'" in sw,'archivos precargados')
   for name in ('index.html','v.html'):
    html=open(os.path.join(ROOT,name)).read()
    check(all(re.search(r'src="'+fn+r'\.js\?v=(\d+)"',html) and int(re.search(r'src="'+fn+r'\.js\?v=(\d+)"',html).group(1))>=206 for fn in ('v188','v189')),name+' actualiza scripts')

   before=E("JSON.stringify(S.months)")
   nums=E("""()=>{const c=calc(S.months['2026-12']);return {bills:c.bills,tony:c.tony,due:c.tonyDue,xfer:c.xfer||0}}""")
   for k,v in {'bills':1942.73,'tony':462.61,'due':1480.12,'xfer':0}.items():
    check(abs(nums[k]-v)<.001,'importe '+k+': '+str(nums))

   label='Pendiente de noviembre' if lang=='es' else 'Pending from November'
   exp=(['Cuentas de Tony $1,942.73','− Compras de este mes $407.35',f'− {label} $55.26','Total a transferir $1,480.12']
        if lang=='es' else
        ["Tony's bills $1,942.73",'− Purchases this month $407.35',f'− {label} $55.26','Total to transfer $1,480.12'])

   E("()=>{S.cur='2026-12';navGo('mov');render()}");pg.wait_for_timeout(150)
   E("()=>document.querySelectorAll('#v .card').forEach(c=>c.classList.remove('col','defcol'))")
   closing=E("()=>cierreRows('2026-12')")
   check(label in closing,'cierre: '+closing);clean(closing,'cierre')
   todo=E("()=>document.getElementById('todocard')?.textContent||''")
   check(label in todo,'Por hacer: '+todo);clean(todo,'Por hacer')

   E("()=>{navGo('rep');render()}");pg.wait_for_timeout(150)
   E("""()=>{const c=document.getElementById('v188rep');if(c){for(let x=c;x;x=x.parentElement){x.classList.remove('col','defcol');if(x.tagName==='DETAILS')x.open=true;}}}""")
   card=pg.inner_text('#v188rep')
   content=pg.inner_text('#v188tony')
   check(content.splitlines()==exp,lang+' tarjeta: '+repr(content));clean(card,'tarjeta')
   report=E("()=>rep()")
   check(label in report,'informe');clean(report,'informe')
   full=E("document.body.innerText")
   clean(full,'página de informes')

   msg=E("msgShort('tony','2026-12')")
   check('\n'.join(exp) in msg,lang+' mensaje: '+msg);clean(msg,'mensaje')

   split=E("""()=>{const R=r3Data('2026-12','Tony'),lines=[];
     const o={y:0,row:(l,v)=>{lines.push(String(l)+' '+String(v))},note:s=>lines.push(String(s)),h:s=>lines.push(String(s)),table:()=>{},need:()=>{},page:()=>{}};
     ((window._v175||window._v173).drawTonySplit)(o,R);
     return {text:lines.join(String.fromCharCode(10)),data:R.tonySplit};}""")
   check(label in split['text'] and '$55.26' in split['text'],'reparto: '+split['text'])
   clean(split['text'],'reparto')
   check('letraNote' not in split['data'],'reparto sin nota')

   # Un desglose compartido antiguo con la nota guardada tampoco la vuelve a mostrar.
   legacy=E("""()=>{let R=r3Data('2026-12','Tony'),lines=[];
     R=JSON.parse(JSON.stringify(R));R.tonySplit.letraNote='En Nov 2026 se pagó la letra completa ($511.25); $55.26 quedaron por cobrar este mes.';
     const o={y:0,row:(l,v)=>lines.push(String(l)+' '+String(v)),note:s=>lines.push(String(s)),h:s=>lines.push(String(s)),table:()=>{},need:()=>{},page:()=>{}};
     ((window._v175||window._v173).drawTonySplit)(o,R);return lines.join(String.fromCharCode(10));}""")
   clean(legacy,'reparto guardado')

   for who in ('tony','mes'):
    path=os.path.join(tmp,lang+'-'+who+'.pdf')
    with pg.expect_download(timeout=20000) as d:E("w=>pdfDl(w,'2026-12')",who)
    d.value.save_as(path)
    txt=subprocess.run(['pdftotext','-layout',path,'-'],capture_output=True,text=True,check=True).stdout
    flat=norm(txt)
    check(label in flat,lang+' PDF '+who+': '+txt)
    clean(flat,'PDF '+who)
    for amount in ('$1,942.73','$407.35','$55.26','$1,480.12'):
     check(amount in flat,'PDF '+who+' importe '+amount+'\n'+txt)
    rows=[norm(l) for l in txt.splitlines() if label in l]
    check(rows and all('$55.26' in l for l in rows),'PDF líneas: '+str(rows))

   check(E("JSON.stringify(S.months)")==before,'no cambia los datos al mostrar o generar PDF')

   if lang=='es':
    loc=pg.locator('#v188rep')
    E("()=>{window.scrollTo(0,0)}")
    loc.scroll_into_view_if_needed()
    E("""()=>{const c=document.getElementById('v188rep');
      const w=document.createElement('div');w.id='demo206';w.textContent='DATOS DE EJEMPLO';
      w.style.cssText='text-align:center;font:700 13px system-ui,sans-serif;letter-spacing:.04em;color:#b91c1c;margin:8px 0';
      c.parentElement.insertBefore(w,c);
      window.scrollBy(0,w.getBoundingClientRect().top-150);
    }""")
    pg.wait_for_timeout(100)
    clip=E("""()=>{const a=document.getElementById('demo206').getBoundingClientRect(),b=document.getElementById('v188rep').getBoundingClientRect();
      return {x:0,y:window.scrollY+a.top-8,width:innerWidth,height:b.bottom-a.top+16}}""")
    pg.screenshot(path=os.path.join(SH,'v206-tony-pendiente.png'),clip=clip,full_page=True)
    E("document.getElementById('demo206').remove()")

   # Varios meses y cambio de año: cada línea usa su propio mes de origen.
   months=E("""()=>{
    const m=S.months['2026-12'],old=m.events;
    m.events=[...old,{id:'cr2',type:'tonyCredit',date:'2026-12-03',amount:10,from:'2026-10'}];
    const multi=_v188.tonyText('2026-12');
    m.events=[old[0]];
    const saved=m.events[0].from;
    m.events[0].from='2026-12';
    const dec=_v188.tonyText('2026-12');
    m.events[0].from=saved;
    m.events=old.filter(e=>e.type!=='tonyCredit');
    const none=_v188.tonyText('2026-12');
    m.events=old;
    return {multi,dec,none,all:Array.from({length:12},(_,i)=>_v188.mesPendiente('2026-'+String(i+1).padStart(2,'0')))};
   }""")
   octm='Pendiente de octubre' if lang=='es' else 'Pending from October'
   decm='Pendiente de diciembre' if lang=='es' else 'Pending from December'
   check(f'− {label} $55.26' in months['multi'] and f'− {octm} $10.00' in months['multi'],'varios meses: '+months['multi'])
   check(decm in months['dec'],'diciembre: '+months['dec'])
   check(months['none']=='','sin pendiente no aparece el desglose')
   check(len(set(months['all']))==12,'doce meses')
   check(all((m[0].isupper() if lang=='en' else m==m.lower()) for m in months['all']),'mayúsculas según idioma')
   check(not pg.errors,'errores de consola: '+str(pg.errors))

print('test_v206 OK',ok)
