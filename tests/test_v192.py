"""v192 (DATOS DE EJEMPLO): «Saldo en los próximos cobros» en Hoy (método A, todo en vivo).
python3 tests/test_v192.py"""
import copy,os,re
from harness import app,HERE,FIX
ROOT=os.path.dirname(HERE);SH=os.path.join(ROOT,'shots');os.makedirs(SH,exist_ok=True)
ok=0
def check(c,m):
    global ok
    if not c: raise AssertionError(m)
    ok+=1
def near(a,b,m,eps=0.011): check(abs(a-b)<=eps,f'{m}: {a} vs {b}')
def mark(pg):
    pg.evaluate("""()=>{document.querySelectorAll('#demoW').forEach(x=>x.remove());const w=document.createElement('div');w.id='demoW';w.textContent='DATOS DE EJEMPLO';
      w.style.cssText='position:fixed;top:42%;left:0;right:0;text-align:center;font:700 28px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.45);transform:rotate(-18deg);pointer-events:none;z-index:2147483647';
      document.body.append(w)}""")
def pur(i,date,total,method,**k):
    p={'id':i,'store':'Tienda Demo','date':date,'total':total,'mode':'fam','who':['Yo','Tony','Carlos'],'shares':{'Tony':0,'Carlos':0,'Yo':total},'method':method}
    p.update(k);return p
def gas(i,date,amt,cat,method='deb',**k):
    g={'id':i,'date':date,'amount':amt,'cat':cat,'desc':'x','method':method};g.update(k);return g
ENV='💸 Envíos a familia';COM='🛒 Comida/Supermercado';DON='🙌 Donaciones';PRE='🏦 Préstamos'
def state(debit=1000,bills=(600,100),nov_bills=(),budgets=None,loans=True):
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    S['cats']=list(dict.fromkeys(S['cats']+[DON,PRE,ENV,COM,'🍽️ Restaurantes','⛽ Gasolina']))
    S['budgets']=budgets if budgets is not None else {ENV:120,COM:300,'🏠 Hogar':2000}
    S['cardDue']={}
    # cobros: YoWash cada jueves; Walmart cada 2 jueves (ancla 5 nov)
    S['checks']=[{'id':'k%d'%i,'amount':a,'date':d,'status':'deposited','depositedOn':d} for i,(d,a) in enumerate([('2026-11-05',600),('2026-11-12',600),('2026-11-19',600),('2026-11-26',600),('2026-12-03',650)])]
    S['checks'].append({'id':'kp','amount':700,'date':'2026-12-10','status':'pending'})
    S['wm']={'paid':{'2026-11-05':300,'2026-11-19':400,'2026-12-03':500},'chk':{'2026-11-05':300,'2026-11-19':400,'2026-12-03':500},'est':800,'weeks':{},'pendCleared':'2026-12-17'}
    S['loans']=[{'id':'ln1','name':'Préstamo Demo','active':True,'total':1000,'cuota':225,'paid0':0,'meth':'deb'}] if loans else []
    def mon(deb,cards,bl,pers,purs):
        return {'income':[{'id':'d','name':'Débito','amount':deb,'role':'debit'}],'cards':cards,
                'bills':[{'id':'b%d'%i,'name':n,'amount':a} for i,(n,a) in enumerate(bl)],'purchases':purs,'personal':pers,'events':[],
                'tonyPaid':0,'carlosPaid':0,'tonyBase':0,'carlosBase':0}
    nov_pers=[
      gas('n1','2026-11-07',30,COM),                                   # etapa 1 (6–12 nov): 30 + 40 = 70 → 10/día
      gas('n2','2026-11-10',80,ENV,recipient='Mamá'),                   # excluido: Envíos
      gas('n3','2026-11-14',100,'⛽ Gasolina','card:Visa Test'),         # etapa 2 (13–19): 100 + 20 + 20 = 140 → 20/día
      gas('n4','2026-11-17',1000,DON,xfer=True,benef=[{'n':'Amigo','a':1000}]),   # excluido: donación
      gas('n5','2026-11-18',20,'🍽️ Restaurantes'),
      gas('n6','2026-11-22',210,'🍽️ Restaurantes'),                     # etapa 3 (20–26): 210 → 30/día
      gas('n7','2026-11-24',225,PRE,loan='ln1'),                        # excluido: préstamo
      gas('n8','2026-11-25',15,COM,'money:Efectivo'),                   # excluido: no sale del débito
      gas('n9','2026-11-29',300,'⛽ Gasolina','card:Visa Test'),         # etapa 4 (27 nov–3 dic): 300 + 120 = 420 → 60/día
    ]
    nov_purs=[pur('np1','2026-11-09',40,'card:Visa Test'),
      pur('np2','2026-11-16',50,'deb',list=[{'a':30,'n':'Giro','own':['Yo'],'c':ENV},{'a':20,'n':'Snack','own':['Yo']}]),   # solo 20 cuenta
      pur('np3','2026-11-23',90,'deb',paidBy='Tony'),                   # lo pagó Tony: no sale de tu débito
      pur('np4','2026-12-01',120,'deb')]
    dec_pers=[gas('d1','2026-12-02',20,ENV,recipient='Mamá'),gas('d2','2026-12-04',25,COM,'card:Visa Test')]
    S['months']={'2026-11':mon(500,[{'id':'c0','name':'Visa Test','amount':0}],list(nov_bills),nov_pers,nov_purs),
                 '2026-12':mon(debit,[{'id':'c1','name':'Visa Test','amount':25}],[('Rent',bills[0]),('Phone',bills[1])],dec_pers,[])}
    S['months']['2026-12']['bills']=[{'id':'b%d'%i,'name':n,'amount':a} for i,(n,a) in enumerate([('Rent',bills[0]),('Phone',bills[1])])]
    return S
NOW='2026-12-05T10:00:00'
def expect(debit,tony,env_rem=100,env_B=120,loan=True,old=90):
    """Réplica independiente (todo a mano) del método para la fecha 2026-12-05."""
    per=25.0;bal=debit;out=[]
    days=[5,7,7,7,7,7];inc=[700,700+800,743.75,743.75+500,743.75,743.75+500]   # v194: desde el cheque del 24 dic (semana de $17/h) el estimado = último cheque × 17/16
    dec_left=[5,7,7,7,0,0];jan_n=[0,0,0,0,7,7]
    for i in range(6):
        env=round(dec_left[i]*env_rem/26,2)+round(jan_n[i]*env_B/31,2) if False else round(dec_left[i]*env_rem/26+jan_n[i]*env_B/31+1e-9,2)
        cards=25 if i==0 else 0
        fixed=225 if (i==2 and loan) else 0
        t=(tony if i==3 else 0)+(old if i==0 else 0)
        end=round(bal+inc[i]-cards-per*days[i]-env-fixed-t+1e-9,2)
        out.append(end);bal=end
    return out
def money(x): return '$'+format(abs(x),',.2f') if x>=0 else '−$'+format(abs(x),',.2f')

def D(pg): return pg.evaluate("()=>JSON.parse(JSON.stringify(_v192.fcData()))")

# 1) escenario base: deb $1,000, Tony pendiente $700 (cuentas 600+100, nada transferido)
S=state()
with app(ROOT,now=NOW,state=S,new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(500)
    check(E('CODE_V')=='v192' or E('CODE_V')>='v192','CODE_V '+str(E('CODE_V')))
    r=D(pg);check(r['ok'],'fcData not ok '+str(r))
    # mediana: 10, 20, 30, 60 → 25; se excluyen donación, envíos (gasto y ítem), préstamo, pago de Tony y efectivo
    check(r['nEt']==4,'etapas '+str(r['nEt']));near(r['perDay'],25.0,'mediana diaria')
    near(r['debit'],1000,'débito');near(r['cards'],25,'tarjetas');check(r['paydays'][0]['d']=='2026-12-10','primer cobro '+r['paydays'][0]['d'])
    check([p['d'] for p in r['paydays']]==['2026-12-10','2026-12-17','2026-12-24','2026-12-31','2027-01-07','2027-01-14'],'fechas')
    exp=expect(1000,700)
    for p,e in zip(r['paydays'],exp): near(p['end'],e,'saldo '+p['d'],0.03)
    near(exp[0],1440.77,'ancla a mano (1,000 + 700 − 25 − 125 − 19.23 − 90 de Tony de nov)')
    # cheques: pendiente real el 10, 17 dic repite 700 (semana de $16/h); desde el 24 dic ×17/16 = 743.75 (v194); Walmart: app 17 dic = 800, luego último depósito 500
    P=r['paydays']
    check(P[0]['yw'] and not P[0]['yw']['est'] and abs(P[0]['yw']['a']-700)<.01,'YW 10 dic real')
    check(P[1]['yw']['est'] and abs(P[1]['yw']['a']-700)<.01,'YW 17 dic estimado')
    check(P[1]['yw']['rate']==16 and all(P[i]['yw']['rate']==17 for i in (2,3,4,5)),'tarifa de la semana de cada cheque estimado: '+str([p['yw'].get('rate') for p in P]))
    check(all(P[i]['yw']['est'] and abs(P[i]['yw']['a']-743.75)<.01 for i in (2,3,4,5)),'YW desde 24 dic estimado a $17/h (700 × 17/16): '+str([p['yw'] for p in P]))
    check(P[0]['wm'] is None and P[2]['wm'] is None,'sin Walmart en 10 ni 24')
    check(P[1]['wm']['src']=='app' and abs(P[1]['wm']['a']-800)<.01,'WM 17 dic app: '+str(P[1]['wm']))
    check(P[3]['wm']['src']=='last' and abs(P[3]['wm']['a']-500)<.01,'WM 31 dic último depósito')
    # tarjetas solo en el primer cobro; cuota con fecha (24 dic: 24 nov + 1 mes); Tony entero en el último cobro de dic
    check([p['cards'] for p in P]==[25,0,0,0,0,0],'tarjetas '+str([p['cards'] for p in P]))
    check(len(P[2]['fixed'])==1 and abs(P[2]['fixed'][0]['a']-225)<.01 and P[2]['fixed'][0]['d']=='2026-12-24','cuota '+str(P[2]['fixed']))
    check([abs(p['tonyTot']-(700 if i==3 else 90 if i==0 else 0))<.01 for i,p in enumerate(P)]==[True]*6,'Tony: lo vencido de nov al inicio, dic entero solo el 31: '+str([p['tonyTot'] for p in P]))
    # envíos: presupuesto 120 − 20 ya enviado = 100 en 26 días; enero: 120/31
    near(r['env']['rem'],100,'envíos que quedan');check(r['env']['dl']==26,'días que quedan')
    near(P[0]['env'],round(5*100/26,2),'envíos 10 dic');near(P[4]['env'],round(7*120/31,2),'envíos 7 ene')
    # metas
    check(r['pass'][0]['d']=='2026-12-10' and r['pass'][1]['d']=='2026-12-10','metas '+str(r['pass']))
    check(r['target']['d']=='2026-12-31','meta de inicio de mes en el último cobro de dic')
    check(r['gap']<0,'meta cumplida: gap '+str(r['gap']))
    # presupuesto que queda por día
    pn=E("()=>{const p=planNums();return p.remB}")
    check(r['bud']['left']>0,'presupuesto que queda positivo '+str(r['bud']))
    near(r['bud']['left'],pn-700-100-225,'presupuesto que queda');near(r['bud']['perDay'],round((pn-700-100-225)/26,2),'por día',0.02)

    # 2) DOM: tarjeta justo debajo de la caja azul, abierta, con el saldo grande
    order=E("()=>[...document.querySelectorAll('#v>*')].map(e=>e.id)")
    nxt=order.index('herocard')+1
    if order[nxt]=='balcard': nxt+=1   # «Mi balance» sigue pegado a la caja azul (v78)
    check(order.index('fccard')==nxt,'orden '+str(order))
    check(not E("document.getElementById('fccard').classList.contains('col')"),'debe verse abierta')
    big=E("document.getElementById('fcbig').textContent")
    check(big==money(exp[0]),'grande '+big)
    txt=E("document.getElementById('fccard').innerText")
    check('Saldo en los próximos cobros' in txt and 'Pasas de $500 el' in txt and 'Pasas de $1,000 el' in txt,'metas en texto: '+txt)
    check('Meta de inicio de mes cumplida' in txt,'mensaje positivo: '+txt)
    check('Si te ciñes al presupuesto que queda' in txt,'línea discreta: '+txt)
    check(E("!document.getElementById('fcdet')"),'el detalle empieza cerrado')
    # 3) tocar: seis cobros + desglose que nombra cada cifra
    pg.locator('#fctog').click();pg.wait_for_timeout(250)
    check(E("document.querySelectorAll('#fcdet .fcrow').length")==6,'seis cobros')
    pg.locator('.fcrow').nth(3).click();pg.wait_for_timeout(250)
    bk=E("document.getElementById('fcbk').innerText")
    for w in ['Partiendo de','+ Cheque YoWash','+ Walmart','Gasto de rutina','mediana de tus 4 períodos','Envíos a familia (presupuesto que queda)','Pendiente a Tony de','se toma entero el último cobro del mes','= Saldo estimado']:
        check(w in bk,w+' falta en el desglose: '+bk)
    check('Tarjetas por pagar' not in bk,'las tarjetas solo van en el primer cobro')
    pg.locator('.fcrow').nth(2).click();pg.wait_for_timeout(250)
    bk=E("document.getElementById('fcbk').innerText")
    check('Préstamo Demo' in bk and '$225.00' in bk and 'el último pago fue el' in bk,'cuota con fecha en el desglose: '+bk)
    pg.locator('.fcrow').nth(0).click();pg.wait_for_timeout(250)
    bk=E("document.getElementById('fcbk').innerText")
    check('Tarjetas por pagar' in bk and 'Cheque pendiente que ya tienes en la app' in bk and '$140.00' not in bk,'primer cobro: '+bk)
    # el detalle suma: partida + ingresos − salidas = saldo
    nums=[float(x.replace('−','-').replace('$','').replace(',','').replace('~','')) for x in re.findall(r'[−~]?-?\$[\d,]+\.\d\d',bk)]
    near(nums[-1],exp[0],'saldo del desglose')
    mark(pg)
    pg.locator('#fccard').scroll_into_view_if_needed();pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SH,'v192-saldo-cobros.png'))
    check(not pg.errors,'errores: '+str(pg.errors))

# 4) presupuesto en vivo: subir Envíos a 260 cambia la línea; quitarlo la elimina
with app(ROOT,now=NOW,state=S,new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    E("()=>{S.budgets['💸 Envíos a familia']=260;render()}");pg.wait_for_timeout(250)
    r=D(pg);near(r['env']['rem'],240,'rem con 260');near(r['paydays'][0]['env'],round(5*240/26,2),'envíos con 260')
    near(r['paydays'][4]['env'],round(7*260/31,2),'enero con 260')
    exp=expect(1000,700,env_rem=240,env_B=260);near(r['paydays'][5]['end'],exp[5],'saldo 14 ene con 260',0.05)
    E("()=>{delete S.budgets['💸 Envíos a familia'];render()}");pg.wait_for_timeout(250)
    r=D(pg);check(all(p['env']==0 for p in r['paydays']),'sin presupuesto no hay línea de envíos')
    pg.locator('#fctog').click();pg.wait_for_timeout(200);pg.locator('.fcrow').nth(0).click();pg.wait_for_timeout(200)
    check('Envíos a familia (presupuesto que queda)' not in E("document.getElementById('fccard').innerText"),'línea de envíos debe desaparecer')
    # ya enviado supera el presupuesto: piso en 0
    E("()=>{S.budgets['💸 Envíos a familia']=10;render()}");pg.wait_for_timeout(250)
    r=D(pg);near(r['env']['rem'],0,'piso en cero');near(r['paydays'][0]['env'],0,'envíos 0 este mes');near(r['paydays'][4]['env'],round(7*10/31,2),'enero con 10')
    check(not pg.errors,'errores: '+str(pg.errors))

# 5) Tony mucho: falta para la meta, con la rebaja diaria; y caso donde ni sin gasto alcanza
for (tony_bills,kind) in [((2300,100),'cut'),((3300,100),'imposible')]:
    S2=state(debit=100,bills=tony_bills)
    with app(ROOT,now=NOW,state=S2,new_look=True,expand=False) as pg:
        E=pg.evaluate;pg.wait_for_timeout(400)
        r=D(pg);tony=sum(tony_bills)
        exp=expect(100,tony);near(r['targetBal'],exp[3],'saldo meta '+kind,0.05)
        gap=round(1000-exp[3],2);near(r['gap'],gap,'falta '+kind,0.05)
        txt=E("document.getElementById('fcgoal').innerText")
        check(('te faltan '+money(gap)) in txt,'falta en texto: '+txt)
        cut=round(gap/26,2)
        if kind=='cut':
            check(cut<25,'caso cut');check(('gastar ~'+money(cut)+'/día menos') in txt and ('de $25.00 a '+money(25-cut)) in txt,'rebaja: '+txt)
        else:
            check(cut>25,'caso imposible');check('Aun sin gastos de rutina faltarían '+money(round(gap-25*26,2)) in txt,'no alcanza: '+txt)
        check('Terminas diciembre con ~'+money(exp[3]) in txt,'saldo de fin de mes: '+txt)
        check(not pg.errors,'errores: '+str(pg.errors))

# 6) «aún no en los próximos cobros» y primera fecha de cada meta
S3=state(debit=-1500,bills=(1500,100))
with app(ROOT,now=NOW,state=S3,new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    r=D(pg);exp=expect(-1500,1600)
    f500=[i for i,x in enumerate(exp) if x>=500];f1000=[i for i,x in enumerate(exp) if x>=1000]
    dates=[p['d'] for p in r['paydays']]
    check(r['pass'][0]['d']==(dates[f500[0]] if f500 else None),'500: '+str(r['pass'])+str(exp))
    check(r['pass'][1]['d']==(dates[f1000[0]] if f1000 else None),'1000: '+str(r['pass'])+str(exp))
    txt=E("document.getElementById('fccard').innerText")
    if not f1000: check('Pasas de $1,000: aún no en los próximos cobros' in txt,txt)
    if not f500: check('Pasas de $500: aún no en los próximos cobros' in txt,txt)
S4=state(debit=-3000,bills=(3000,100))
with app(ROOT,now=NOW,state=S4,new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    r=D(pg);exp=expect(-3000,3100)
    txt=E("document.getElementById('fccard').innerText")
    check(all(x<500 for x in exp),'caso sin metas '+str(exp))
    check(r['pass'][0]['d'] is None and 'Pasas de $500: aún no en los próximos cobros' in txt and 'Pasas de $1,000: aún no en los próximos cobros' in txt,'aún no: '+txt)
    check('−$' in E("document.getElementById('fcbig').textContent"),'saldo negativo en rojo con −')
    check(E("document.getElementById('fcbig').classList.contains('neg')"),'clase neg')

# 7) Tony de meses anteriores va al primer cobro; mes siguiente se estima el último cobro de enero
S5=state(nov_bills=[('Old bill',300)])
with app(ROOT,now='2026-12-20T10:00:00',state=S5,new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    r=D(pg);P=r['paydays']
    check(P[0]['d']=='2026-12-24','primer cobro desde el 20 dic: '+P[0]['d'])
    oldn=E("calc(S.months['2026-11']).tonyDue")
    check(oldn>=300 and any('Nov 2026' in t['label'] and abs(t['a']-oldn)<.01 for t in P[0]['tony']),'Tony de noviembre en el primer cobro: '+str(P[0]['tony']))
    mo=[p for p in P if p['d']=='2026-12-31'][0]
    check(any('Dic 2026' in t['label'] and abs(t['a']-700)<.01 and not t['est'] for t in mo['tony']),'Tony de dic el 31')
    ene=[p for p in P if p['d']=='2027-01-28']
    check(ene and any('Ene 2027' in t['label'] and t['est'] and abs(t['a']-700)<.01 for t in ene[0]['tony']),'Tony de enero estimado el 28 ene: '+str(P))
    check(not pg.errors,'errores: '+str(pg.errors))

# 7b) presupuesto agotado: mensaje claro, sin número negativo
with app(ROOT,now=NOW,state=state(budgets={ENV:120,COM:300}),new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    t=E("document.getElementById('fcbud').innerText")
    check('ya no queda para el día a día' in t and '~$' not in t,'presupuesto agotado: '+t)

# 8) pocos cobros pasados: mensaje y sin números inventados
S6=state();S6['checks']=[c for c in S6['checks'] if c['date']>='2026-12-03'];S6['wm']['paid']={'2026-12-03':500}
with app(ROOT,now=NOW,state=S6,new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    txt=E("document.getElementById('fccard').innerText")
    check('al menos 3 períodos' in txt and not E("document.getElementById('fcbig')"),'pocos datos: '+txt)

# 9) inglés + hoy es jueves con cheque pendiente de hoy
with app(ROOT,now='2026-12-10T07:00:00',state=state(),new_look=True,expand=False,lang='en') as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    r=D(pg);check(r['paydays'][0]['d']=='2026-12-10','hoy jueves con cheque pendiente es el primer cobro: '+r['paydays'][0]['d'])
    txt=E("document.getElementById('fccard').innerText")
    check('Balance on your next paydays' in txt and 'See paydays and how it' in txt,'inglés: '+txt)
    check(not pg.errors,'errores: '+str(pg.errors))

# 10) no se guarda nada: el estado no cambia al mostrar la tarjeta
with app(ROOT,now=NOW,state=state(),new_look=True,expand=False) as pg:
    E=pg.evaluate;pg.wait_for_timeout(400)
    a=E("JSON.stringify(S)");E("()=>{fcTog();fcPick(2);render()}");pg.wait_for_timeout(200);b=E("JSON.stringify(S)")
    check(a==b,'la tarjeta no debe cambiar los datos')
print('OK',ok)
