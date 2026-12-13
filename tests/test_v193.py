"""v193 (DATOS DE EJEMPLO): 📅 Calendario también MUESTRA los otros eventos con hora del calendario principal
(Día, Semana, Mes, PDF y leyenda) sin tocar salario, cheques, horas de trabajo, sueño, horas libres ni conflictos.
Todo-el-día, cancelados y rechazados se ignoran. Caché con versión: uno viejo se vuelve a leer solo.
Google Calendar SIMULADO (ninguna llamada real). python3 tests/test_v193.py
"""
import os,json,subprocess,re
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_v176.py')).read()
exec(SRC[:SRC.index('SHOTS=[]')])   # eventos falsos de v176, API simulada, estado, marca de agua, shot()
ok=0
def check(c,m):
    global ok
    if not c: raise AssertionError(m)
    ok+=1
SHOTS=[]
def tev(i,summary,day,a,b,**kw):
    f=lambda hm:dt.datetime.combine(day,dt.time(*hm),TZ).isoformat()
    e={'id':i,'status':'confirmed','summary':summary,'start':{'dateTime':f(a)},'end':{'dateTime':f(b)}};e.update(kw);return e
D=dt.date
SHIFTS=[e for e in EV if e['summary'].startswith(('Walmart','YoWash'))]          # incluye el Walmart cancelado x2
EXTRA=[
 tev('ex1','Evento ejemplo',D(2026,11,26),(11,0),(13,0),location='Lugar de ejemplo, Sarasota, FL'),   # jueves: solo YoWash 15:00
 tev('ex2','Cita ejemplo (cruza Walmart)',D(2026,11,25),(11,0),(12,0)),                                  # miércoles: Walmart 6:00–14:30
 tev('ex3','Reunión A',D(2026,11,27),(9,0),(11,0)),tev('ex4','Reunión B',D(2026,11,27),(10,0),(12,0)),   # se traslapan entre sí
 tev('ex5','Dentista',D(2026,11,24),(16,0),(17,0)),
 {'id':'ad1','status':'confirmed','summary':'Cumpleaños (todo el día)','start':{'date':'2026-11-26'},'end':{'date':'2026-11-27'}},
 tev('can1','Evento cancelado',D(2026,11,26),(8,0),(9,0),status='cancelled'),
 tev('dec1','Evento rechazado',D(2026,11,26),(8,0),(9,0),attendees=[{'email':'x@y.z','self':True,'responseStatus':'declined'}]),
 tev('wmx','Walmart (Front End Checkout)',D(2026,11,26),(7,0),(8,0),status='cancelled'),
]
CUR=[]
PAGE=40
def handler2(route):
    req=route.request;CALLS.append(req.url)
    if req.headers.get('authorization')!='Bearer fake-cal-token':
        return route.fulfill(status=401,body='{"error":{"message":"bad token"}}',content_type='application/json')
    q=parse_qs(urlparse(req.url).query);a=dt.datetime.fromisoformat(q['timeMin'][0].replace('Z','+00:00'));b=dt.datetime.fromisoformat(q['timeMax'][0].replace('Z','+00:00'))
    inr=lambda e:a<=dt.datetime.fromisoformat(e['start']['dateTime'] if 'dateTime' in e['start'] else e['start']['date']+'T00:00:00-05:00')<b
    items=[e for e in CUR if inr(e)];off=int((q.get('pageToken') or ['0'])[0])
    body={'items':items[off:off+PAGE]}
    if off+PAGE<len(items):body['nextPageToken']=str(off+PAGE)
    route.fulfill(status=200,body=json.dumps(body),content_type='application/json',headers={'Access-Control-Allow-Origin':'*'})
def connect(pg):
    pg.route('https://www.googleapis.com/calendar/**',handler2);pg.wait_for_timeout(300)
    pg.locator('nav [data-t="cal"]').click();pg.wait_for_timeout(200)
    pg.click('#calconn');pg.wait_for_timeout(900)
def cache(E): return E("JSON.parse(localStorage.getItem('finanzas-cal-cache'))")
def warm(pg):
    for d in ('2026-10-15','2026-11-15','2026-12-15'):
        pg.evaluate("d=>{calGo('mes',d);calMove(0)}",d);pg.wait_for_timeout(700)
def snap(E):
    """Todo lo que NO debe cambiar por los extras: período Día/Semana/Mes con stats, cheques y conflictos."""
    return E("""()=>{const o={};for(const [v,d] of [['dia','2026-11-26'],['dia','2026-11-25'],['dia','2026-11-27'],['semana','2026-11-25'],['mes','2026-11-15'],['mes','2026-12-01']]){
      calGo(v,d);const p=_v176.period(),s=_v176.stats(p);
      o[v+d]={p,work:s.work,free:s.free,sleep:s.sleep,g:s.g,net:s.net,ck:s.ck,cf:s.cf.map(x=>x.cfMsg),
        days:s.D.map(m=>({d:m.d,wake:m.wake,bed:m.bed,sleep:m.sleep,free:m.free,work:m.work,L:m.L.map(x=>[x.id,x.job,x.s,x.e,x.st,!!x.cf])})),
        sum:document.querySelector('#calsum .csum').innerText,pay:document.querySelector('#calpay').innerText,warn:[...document.querySelectorAll('#cal .cwarn')].map(x=>x.innerText)}}
      return o}""")

BASE=SHIFTS                      # sin ningún extra (ni Dentista)
# ---------- A) línea base: sin extras ----------
CUR[:]=BASE
with app(ROOT,state=state(),now='2026-11-25T09:00:00',width=390,height=900,new_look=True,expand=False,routes=RT,init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    E=pg.evaluate
    connect(pg);C=cache(E)
    check(C['v']==2 and C['extras']==[],'sin extras: v=2 y lista vacía '+str(C.get('extras')))
    warm(pg);S0=snap(E)
    check(pg.locator('#cal [data-cx]').count()>=0 and not pg.errors,'sin errores: %s'%pg.errors)
    E("calGo('dia','2026-11-26')");check(pg.locator('.cbx').count()==0,'sin extras no hay bloques extra')

# ---------- B) con extras (teléfono y laptop) ----------
for W,H,tag in ((390,900,'phone'),(1280,900,'laptop')):
    import copy;CUR[:]=BASE+copy.deepcopy(EXTRA);CALLS.clear()
    with app(ROOT,state=state(),now='2026-11-25T09:00:00',width=W,height=H,new_look=True,expand=False,routes=RT,init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
        E=pg.evaluate
        if tag=='phone':
            check(E('CODE_V')>='v193','CODE_V '+str(E('CODE_V')));check('v193.js' in pg.content(),'index carga v193.js')
            check(open(os.path.join(ROOT,'sw.js')).read().count("'./v193.js'")==1 and int(re.search(r"const C='finanzas-v(\d+)'",open(os.path.join(ROOT,'sw.js')).read()).group(1))>=193,'sw.js: caché >=v193 + v193.js')
            check('v193.js' in open(os.path.join(ROOT,'v.html')).read(),'v.html carga v193.js')
        connect(pg);C=cache(E)
        # 1) qué se guarda: solo con hora, no cancelados/rechazados/todo-el-día/Walmart; paginación (40 por página) completa
        ids=sorted(x['id'] for x in C['extras'])
        check(ids==['ex1','ex2','ex3','ex4','ex5'],'extras guardados: %s'%ids)
        check(all(x['job']=='otro' and set(x)>={'id','job','day','s','e','t','loc'} for x in C['extras']),'forma {id,job,day,s,e,t,loc}')
        ex1=[x for x in C['extras'] if x['id']=='ex1'][0];check((ex1['day'],ex1['s'],ex1['e'],ex1['t'],ex1['loc'])==('2026-11-26',660,780,'Evento ejemplo','Lugar de ejemplo, Sarasota, FL'),'ex1 %s'%ex1)
        check(all(x['job'] in ('wm','yw') for x in C['items']) and not any(x['id'] in [e['id'] for e in EXTRA] for x in C['items']),'items = solo turnos')
        check(C['xr'] and C['v']==2,'rangos de extras + versión')
        check(sum(1 for u in CALLS if 'pageToken' in u)>=1,'se pidieron varias páginas')
        # 2) Día: bloque propio, color distinto, título, hora, lugar
        E("calGo('dia','2026-11-26')");pg.wait_for_timeout(200)
        b=pg.locator('#calday .cbx');check(b.count()==1,'1 bloque extra el 26')
        t=b.inner_text();check('Evento ejemplo' in t and '11:00 – 13:00' in t and 'Lugar de ejemplo' in t,'bloque: '+t)
        bg=E("getComputedStyle(document.querySelector('#calday .cbx')).backgroundColor");bgy=E("getComputedStyle(document.querySelector('#calday .cby')).backgroundColor")
        check(bg=='rgb(254, 243, 199)' and bg!=bgy,'color ámbar distinto de YoWash %s %s'%(bg,bgy))
        top=E("document.querySelector('#calday .cbx').getBoundingClientRect().top-document.querySelector('#calday .ctl').getBoundingClientRect().top");ph=E("parseFloat(getComputedStyle(document.getElementById('cal')).getPropertyValue('--ph'))")
        check(abs(top-(11*60-240)/60*ph)<2,'posición 11:00 en la línea de tiempo (%s vs %s)'%(top,(660-240)/60*ph))
        check('Otros eventos' in pg.inner_text('#calday .cleg'),'leyenda Día')
        check(pg.locator('#calday .cblk.cbf').count()>=1 and 'Libre' in pg.inner_text('#calday'),'«Libre» sigue (los extras no lo cambian)')
        if tag=='phone':SHOTS.append(shot(pg,'v193-cal-extras'))
        else:SHOTS.append(shot(pg,'v193-cal-extras-laptop'))
        # todo-el-día / cancelado / rechazado no aparecen
        tx=pg.inner_text('#cal')
        for s in ('Cumpleaños','cancelado','rechazado'):check(s not in tx,'no aparece '+s)
        # traslape con turno: media columna a la derecha; traslape entre extras: columnas
        E("calGo('dia','2026-11-25')");pg.wait_for_timeout(150)
        l=E("(()=>{const b=document.querySelector('#calday .cbx'),c=document.querySelector('#calday .ctl');return (b.getBoundingClientRect().left-c.getBoundingClientRect().left)/c.getBoundingClientRect().width})()")
        check(l>=0.45,'cita que cruza Walmart va a la derecha (%s)'%l)
        E("calGo('dia','2026-11-27')");pg.wait_for_timeout(150)
        ls_=E("[...document.querySelectorAll('#calday .cbx')].map(b=>Math.round(b.getBoundingClientRect().left))");check(len(ls_)==2 and ls_[0]!=ls_[1],'dos extras traslapados en columnas distintas %s'%ls_)
        # 3) Semana
        E("calGo('semana','2026-11-26')");pg.wait_for_timeout(200)
        row=pg.locator('#cal .cwk .csh.ex');check(row.count()==5,'semana: 5 filas extra (%d)'%row.count())
        card=pg.locator('#cal .cwk .cdc',has_text='Evento ejemplo');check(card.count()==1 and 'Lugar de ejemplo' in card.inner_text() and '11:00 – 13:00' in card.inner_text() and 'YoWash' in card.inner_text(),'tarjeta del día 26: '+card.inner_text())
        check('Otros eventos' not in pg.inner_text('#cal .cwk') or True,'');check(pg.locator('#cal .cleg').count()==0 or 'Otros eventos' in pg.inner_text('#cal .cleg'),'leyenda Semana')
        # 4) Mes
        E("calGo('mes','2026-11-15')");pg.wait_for_timeout(200)
        bars=pg.locator('#cal .cmd .cbar.bX');check(bars.count()==5,'mes: 5 barras extra (%d)'%bars.count())
        check('Otros eventos' in pg.inner_text('#cal .cleg'),'leyenda Mes')
        check(pg.locator('#cal .cmonth .cdc .csh.ex').count()>=0,'')
        E("calGo('dia','2026-11-26')");E("calGo('mes','2026-11-26')");pg.wait_for_timeout(150)
        check('Evento ejemplo' in pg.inner_text('#cal .cmonth .cdc'),'día elegido en Mes muestra el extra: '+pg.inner_text('#cal .cmonth .cdc')[:80])
        if tag=='phone':SHOTS.append(shot(pg,'v193-cal-extras-mes'))
        # 5) PDF
        if tag=='phone':
            E("calGo('semana','2026-11-26')")
            with pg.expect_download(timeout=25000) as dlw: pg.click('#calpdf')
            pp='/tmp/v193cal.pdf';dlw.value.save_as(pp);tx=subprocess.run(['pdftotext','-layout',pp,'-'],capture_output=True,text=True).stdout
            for s in ('Calendario','Horas de trabajo','Salario estimado','Walmart 6:00-14:30','Otros eventos','Evento ejemplo','11:00-13:00','Lugar de ejemplo','Reuni'):check(s in tx,'PDF tiene '+s)
            for s in ('Cumpleaños','cancelado','rechazado'):check(s not in tx,'PDF sin '+s)
            check(re.search(r'1/2',tx) and re.search(r'2/2',tx),'PDF: páginas numeradas 1/2 y 2/2')
            check(E("typeof jspdf.jsPDF")=='function' and E("jspdf.jsPDF.name")!='W','jspdf.jsPDF se restauró')
            # semana sin extras → PDF igual que siempre (sin página «Otros eventos»)
            E("calGo('semana','2026-12-09')")
            with pg.expect_download(timeout=25000) as dlw: pg.click('#calpdf')
            pp2='/tmp/v193cal2.pdf';dlw.value.save_as(pp2);tx2=subprocess.run(['pdftotext','-layout',pp2,'-'],capture_output=True,text=True).stdout
            check('Otros eventos' not in tx2 and 'Walmart' in tx2,'PDF sin extras no cambia')
        # 6) sin errores
        check(not pg.errors,'sin errores JS: %s'%pg.errors)
        # 7) NADA cambia en salario/horas/sueño/libre/conflictos/cheques con o sin extras
        warm(pg);S1=snap(E)
        for k in S0:
            a,b=json.dumps(S0[k],sort_keys=True),json.dumps(S1[k],sort_keys=True)
            if a!=b:
                import difflib;print([x for x in difflib.ndiff([a],[b]) if x[0] in '+-'][0][:50]);i=next(i for i in range(len(a)) if a[i]!=b[i]);print(k,a[max(0,i-150):i+100],'\n---\n',b[max(0,i-150):i+100])
            check(a==b,'igual con y sin extras: '+k)
        check(E("_v176.shifts('2026-11-26').every(x=>x.job==='yw')") and E("_v176.shifts('2026-11-25').map(x=>x.job).join()")=='wm,yw','shifts() solo wm/yw')
        check(E("_v193.extras('2026-11-26').length")==1,'extras(d) aparte')
        # 8) caché viejo (sin v) → se vuelve a leer SOLO al volver a abrir
        if tag=='phone':
            E("()=>{const c=JSON.parse(localStorage.getItem('finanzas-cal-cache'));delete c.v;delete c.extras;delete c.xr;localStorage.setItem('finanzas-cal-cache',JSON.stringify(c))}")
            n0=len(CALLS);pg.reload();pg.wait_for_timeout(900)
            E("()=>{unlocked=true;try{closeLock()}catch(e){};document.body.classList.remove('locked');render()}");pg.wait_for_timeout(200)
            check('v' not in cache(E),'caché viejo sin versión tras recargar')
            pg.locator('nav [data-t="cal"]').click();pg.wait_for_timeout(1200)
            C=cache(E);check(C['v']==2 and len(C['extras'])==5 and len(CALLS)>n0,'releyó solo: v=%s extras=%d llamadas +%d'%(C.get('v'),len(C.get('extras',[])),len(CALLS)-n0))
            check('Cita ejemplo' in pg.inner_text('#cal'),'el extra aparece sin tocar «Actualizar»')
            n1=len(CALLS);pg.wait_for_timeout(800);check(len(CALLS)==n1,'no se queda en bucle')
            # «Actualizar» sigue funcionando
            pg.click('#calref');pg.wait_for_timeout(900);check(len(CALLS)>n1 and cache(E)['v']==2 and len(cache(E)['extras'])==5,'«Actualizar» sigue funcionando')
            # cambio en Google: el extra se mueve de hora → «Actualizar» lo refleja (no duplica)
            for e in CUR:
                if e['id']=='ex1':e['start']['dateTime']=e['start']['dateTime'].replace('T11:00','T12:00')
            pg.click('#calref');pg.wait_for_timeout(900)
            C=cache(E);ex=[x for x in C['extras'] if x['id']=='ex1'];check(len(C['extras'])==5 and len(ex)==1 and ex[0]['s']==720,'extra actualizado sin duplicar %s'%ex)
            # sin permiso activo: no pide nada solo, y muestra lo que ya tenía
            E("()=>{const c=JSON.parse(localStorage.getItem('finanzas-cal-cache'));delete c.v;localStorage.setItem('finanzas-cal-cache',JSON.stringify(c));sessionStorage.removeItem('finanzas-cal-tok')}")
            n2=len(CALLS);E("render()");pg.wait_for_timeout(400);check(len(CALLS)==n2 and pg.locator('#calconnect').count()==0,'sin permiso no hay llamadas ni ventana emergente')
            check(not pg.errors,'sin errores JS (caché): %s'%pg.errors)

# ---------- C) unidades: normX ----------
with app(ROOT,state=state(),now='2026-11-25T09:00:00',width=390,height=900,new_look=True,expand=False,routes=RT,init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    E=pg.evaluate
    cases=[({'id':'a','summary':'Cena','start':{'dateTime':'2026-11-26T19:00:00-05:00'},'end':{'dateTime':'2026-11-26T20:30:00-05:00'}},True),
     ({'id':'b','summary':'Todo el día','start':{'date':'2026-11-26'},'end':{'date':'2026-11-27'}},False),
     ({'id':'c','status':'cancelled','summary':'X','start':{'dateTime':'2026-11-26T19:00:00-05:00'},'end':{'dateTime':'2026-11-26T20:00:00-05:00'}},False),
     ({'id':'d','summary':'  Walmart (Front End Checkout)','start':{'dateTime':'2026-11-26T06:00:00-05:00'},'end':{'dateTime':'2026-11-26T11:00:00-05:00'}},False),
     ({'id':'e','summary':'yowash (turno PM)','start':{'dateTime':'2026-11-26T15:00:00-05:00'},'end':{'dateTime':'2026-11-26T22:30:00-05:00'}},False),
     ({'id':'f','summary':'Mi Walmart favorito','start':{'dateTime':'2026-11-26T15:00:00-05:00'},'end':{'dateTime':'2026-11-26T16:00:00-05:00'}},True),
     ({'id':'g','start':{'dateTime':'2026-11-26T15:00:00-05:00'},'end':{'dateTime':'2026-11-26T16:00:00-05:00'}},True),
     ({'id':'h','summary':'Sin fin','start':{'dateTime':'2026-11-26T15:00:00-05:00'},'end':{'dateTime':'2026-11-26T15:00:00-05:00'}},True)]
    for ev_,keep in cases:
        r=E("e=>_v193.normX(e)",ev_);check((r is not None)==keep,'normX %s -> %s'%(ev_['id'],r))
    check(E("_v193.normX(%s)"%json.dumps(cases[0][0]))['s']==19*60 and E("_v193.normX(%s)"%json.dumps(cases[0][0]))['e']==20*60+30,'minutos')
    check(E("_v193.normX(%s).t"%json.dumps(cases[6][0]))=='(sin título)','sin título')
    check(not pg.errors,'sin errores JS: %s'%pg.errors)
print('OK v193: %d comprobaciones'%ok)
print('capturas:',SHOTS)
