"""v194 (DATOS DE EJEMPLO): YoWash paga $17/h desde el jueves 10 dic 2026 (antes $16/h; extra 1.5×: $25.50 / $24).
Cada semana de pago (jueves–miércoles) usa SU tarifa; diciembre mezcla $16 (hasta el 9) y $17 (desde el 10); Walmart sigue en $15.
Estimados que repiten el último cheque (v131 / chkEst / v192) se ajustan ×17/16 solo para cheques de semanas a $17.
Google Calendar SIMULADO (ninguna llamada real). python3 tests/test_v194.py
"""
import os,json,re,subprocess
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_v176.py')).read()
exec(SRC[:SRC.index('SHOTS=[]')])   # eventos falsos de v176, API simulada, marca de agua «DATOS DE EJEMPLO», shot()
ok=0
def check(c,m):
    global ok
    if not c: raise AssertionError(m)
    ok+=1
def near(a,b,m,eps=0.011): check(abs(a-b)<=eps,f'{m}: {a} vs {b}')
D=dt.date
# ---------- turnos FALSOS: YoWash 10:00–18:00 (8 h) en estos días; Walmart 6:00–14:30 (7.5 h pagadas) ----------
YW_DAYS=['2026-11-26','2026-11-27','2026-12-01','2026-12-02',                       # semana de pago 26 nov–2 dic: 32 h
         '2026-12-03','2026-12-04','2026-12-05','2026-12-06','2026-12-07','2026-12-08',      # 3–9 dic: 48 h (8 h extra) → $16
         '2026-12-10','2026-12-11','2026-12-12','2026-12-13','2026-12-14',           # 10–16 dic: 40 h → $17
         '2026-12-17','2026-12-18','2026-12-19',                                     # 17–23 dic: 24 h
         '2026-12-24','2026-12-25','2026-12-26','2026-12-27','2026-12-28','2026-12-29','2026-12-30']  # 24–30 dic: 56 h (16 h extra)
WM_DAYS=['2026-12-07','2026-12-08','2026-12-09','2026-12-10']                        # semana Walmart sáb 5 – vie 11 dic: 4 × 7.5 h = 30 h
EV=[];_i=0
for s_ in YW_DAYS:
    _i+=1;EV.append(ev(_i,D.fromisoformat(s_),(10,0),(18,0),'yw','confirmado'))
for s_ in WM_DAYS:
    _i+=1;EV.append(ev(_i,D.fromisoformat(s_),(6,0),(14,30),'wm','confirmado'))
def state2(pending=True):
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    S['months'].setdefault('2026-12',{'income':[{'id':'i1','name':'Débito','amount':2000,'role':'debit'}],'cards':[],'bills':[],'purchases':[],'personal':[],'events':[]})
    S['checks']=[{'id':'c1','amount':600,'date':'2026-12-03','status':'deposited','depositedOn':'2026-12-03'},{'id':'c2','amount':600,'date':'2026-12-10','status':'deposited','depositedOn':'2026-12-10'}]
    if pending:S['checks'].append({'id':'cp','amount':0,'amtPending':True,'date':'2026-12-17','status':'pending'})
    S['wm']={'paid':{}}
    return S
NET=lambda g: round(g*(1-0.1437),2)
RT2=dict(RT)
def warm(pg):
    for d_ in ('2026-11-15','2026-12-15','2027-01-15'):
        pg.evaluate("d=>{calGo('mes',d);calMove(0)}",d_);pg.wait_for_timeout(700)
def open_cal(pg):
    pg.route('https://www.googleapis.com/calendar/**',handler);pg.wait_for_timeout(300)
    pg.locator('nav [data-t="cal"]').click();pg.wait_for_timeout(200)
    pg.click('#calconn');pg.wait_for_timeout(900);warm(pg)
SHOTS=[]
for W,H,tag in ((390,900,'phone'),):
    with app(ROOT,state=state2(),now='2026-12-12T09:00:00',width=W,height=H,new_look=True,expand=False,routes=RT,init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
        E=pg.evaluate
        # ---------- A) tarifa por fecha ----------
        check(E('CODE_V')>='v194' and 'v194.js' in pg.content(),'CODE_V + index carga v194.js')
        sw=open(os.path.join(ROOT,'sw.js')).read();check(sw.count("'./v194.js'")==1 and int(re.search(r"const C='finanzas-v(\d+)'",sw).group(1))>=194,'sw.js: caché v194 + v194.js')
        check('v194.js' in open(os.path.join(ROOT,'v.html')).read(),'v.html carga v194.js')
        P=E("_v176.PAY()");check(P['yw']==17 and P['ywOld']==16 and P['ywFrom']=='2026-12-10' and P['wm']==15,'tarifas por defecto: YoWash 17 (antes 16), Walmart 15: %s'%P)
        check(E("_v176.ywRate('2026-12-09')")==16 and E("_v176.ywRate('2026-12-10')")==17 and E("_v176.ywRate('2026-11-05')")==16 and E("_v176.ywRate('2027-01-07')")==17,'ywRate: ≤ 9 dic $16, ≥ 10 dic $17')
        check(E("_v176.ywWeek('2026-12-10')")=='2026-12-10' and E("_v176.ywWeek('2026-12-09')")=='2026-12-03' and E("_v176.ywWeek('2026-12-16')")=='2026-12-10','semana de pago jue–mié: el 10 dic abre semana')
        g=lambda h,w:E("([h,w])=>_v176.ywGross(h,w)",[h,w])
        check(g(40,'2026-12-03')==640 and g(44,'2026-12-03')==736 and g(48,'2026-12-03')==832,'semana 3 dic: 40 h × $16 = 640; extra a $24: 44 h = 736; 48 h = 832')
        check(g(40,'2026-12-10')==680 and g(44,'2026-12-10')==782 and g(48,'2026-12-10')==884,'semana 10 dic: 40 h × $17 = 680; extra a $25.50: 44 h = 782; 48 h = 884')
        check(g(40,'2026-09-03')==640 and g(41,'2026-11-26')==664,'semanas viejas siguen a $16 (41 h = 640 + 24)')
        check(E("_v176.ywGross(40)")==680,'sin fecha usa la tarifa de hoy (12 dic 2026 → $17): 40 h = 680')
        check(E("_v176.wmG(44)")==690 and E("_v176.wmG(32)")==480,'Walmart: $15/h, extra >40 h a $22.50 (sin cambios)')
        # tarifa guardada antes del cambio (16 sin marca) = vieja, no un ajuste de Joe; con marca m194 es un ajuste
        E("S.calPay={yw:16}");check(E("_v176.PAY().yw")==17,'$16 guardado antes del cambio → $17')
        E("S.calPay={yw:16,m194:1}");check(E("_v176.PAY().yw")==16 and E("_v176.ywRate('2026-12-20')")==16,'$16 con marca m194 = ajuste de Joe, se respeta')
        E("S.calPay={yw:18,m194:1}");check(E("_v176.ywRate('2026-12-20')")==18 and E("_v176.ywRate('2026-12-09')")==16,'ajuste de Joe ($18): desde el 10 dic; antes sigue $16')
        E("S.calPay={}")
        # ---------- B) Calendario: semanas y mes ----------
        open_cal(pg)
        # B1) semana de pago 3–9 dic (48 h): vista Mie 2–Dom 6 y la semana siguiente; se usa pay() directo por rangos de la semana de pago
        pay=lambda a,b:E("([a,b])=>_v176.pay(a,b)",[a,b])
        p1=pay('2026-12-03','2026-12-09');near(p1['yw'],832,'semana 3–9 dic: 40×16 + 8×24');near(p1['hyw'],48,'48 h')
        p2=pay('2026-12-10','2026-12-16');near(p2['yw'],680,'semana 10–16 dic: 40 × $17');near(p2['hyw'],40,'40 h')
        p3=pay('2026-12-24','2026-12-30');near(p3['yw'],1088,'24–30 dic: 40×17 + 16×25.50');near(p3['hyw'],56,'56 h')
        p4=pay('2026-12-17','2026-12-23');near(p4['yw'],408,'17–23 dic: 24 h × $17')
        near(pay('2026-12-09','2026-12-09')['yw'],0,'9 dic sin turno')
        near(pay('2026-12-10','2026-12-10')['yw']+pay('2026-12-11','2026-12-16')['yw'],680,'un día + resto = la semana (prorrateo por horas)')
        near(pay('2026-12-03','2026-12-08')['net']['yw'],NET(832),'neto semana a $16 (−14.37%)');near(pay('2026-12-10','2026-12-14')['net']['yw'],NET(680),'neto semana a $17 (−14.37%)')
        near(pay('2026-12-10','2026-12-14')['tax']['yw'],round(680-NET(680),2),'impuestos escalan con el bruto')
        wm=pay('2026-12-07','2026-12-13');near(wm['wm'],450,'Walmart semana sáb 5–vie 11: 30 h × $15 = $450 (igual antes y después del 10 dic)')
        near(pay('2026-12-07','2026-12-09')['wm']+pay('2026-12-10','2026-12-13')['wm'],450,'Walmart: mismos $15 a ambos lados del 10 dic')
        # B2) mes de diciembre mezcla: Nov26 sem (16 h en dic) + 832 + 680 + 408 + 1088
        E("calGo('mes','2026-12-15')");pg.wait_for_timeout(250)
        S=E("_v176.stats(_v176.period())");exp_dec=256+832+680+408+1088
        near(S['g']['yw'],exp_dec,'diciembre: 256 (16 h a $16) + 832 + 680 + 408 + 1088');near(S['g']['hyw'],184,'184 h en diciembre')
        near(S['net']['yw'],NET(exp_dec),'neto de diciembre = bruto − 14.37%')
        check(S['g']['yw']!=184*16 and S['g']['yw']!=184*17,'no es una tarifa única para todo el mes')
        ck={c['d']:c for c in S['ck'] if c['job']=='yw'}
        for d_,gr in (('2026-12-10',512),('2026-12-17',832),('2026-12-24',680),('2026-12-31',408)):
            check(d_ in ck and ck[d_]['est'] is not None and abs(ck[d_]['est']-NET(gr))<0.011,'cheque %s: estimado neto de %s → %s'%(d_,gr,ck.get(d_)))
        t=pg.inner_text('#calsum');check('$16–$17/h' in t and '184 h' in t and '$3,264.00' in t,'tarjeta del mes: tarifas $16–$17/h: '+t)
        # B3) semanas de la vista (lun–dom) en pantalla
        E("calGo('semana','2026-12-03')");pg.wait_for_timeout(200)       # 30 nov–6 dic: solo semana de pago de $16 (y 1–2 dic)
        t=pg.inner_text('#calsum');check('/h' in t and '$16/h' in t and '$17' not in t.split('YoWash')[1][:120],'semana 30 nov–6 dic: solo $16/h: '+t)
        E("calGo('semana','2026-12-16')");pg.wait_for_timeout(200)       # 14–20 dic: 14 (sem 10–16, 40 h) + 17,18,19
        S=E("_v176.stats(_v176.period())");near(S['g']['yw'],8*17+24*17,'14–20 dic: 32 h × $17 = $544 exactos');near(S['g']['hyw'],32,'32 h')
        t=pg.inner_text('#calsum');check('$17/h' in t and '$16' not in t.split('YoWash')[1][:120] and '$544.00' in t,'semana 14–20 dic muestra $17/h y $544.00: '+t)
        SHOTS.append(shot(pg,'v194-yowash-17'))
        # Día 10 dic: 8 h × $17 prorrateado dentro de la semana de 40 h → $136
        E("calGo('dia','2026-12-10')");pg.wait_for_timeout(200)
        near(E("_v176.stats(_v176.period())")['g']['yw'],136,'día 10 dic: 8 h × $17');near(E("_v176.pay('2026-12-09','2026-12-09')")['yw'],0,'9 dic');
        E("calGo('dia','2026-12-08')");pg.wait_for_timeout(200)
        near(E("_v176.stats(_v176.period())")['g']['yw'],832*8/48,'día 8 dic: parte de la semana a $16 con extra a $24')
        # B4) Configuración: etiqueta y guardado
        cfg_html=E("calPayCard()");check('YoWash $/h (desde el 10 dic 2026)' in cfg_html and 'id="cpyw" type="number" step="0.01" value="17"' in cfg_html and '$17/h' in cfg_html,'Configuración: YoWash $17 (desde el 10 dic 2026)')
        E("document.body.insertAdjacentHTML('beforeend',calPayCard())");E("calPaySave()");sv=E("S.calPay")
        check(sv['yw']==17 and sv['m194']==1 and sv['wm']==15,'Guardar deja yw=17, wm=15 y marca m194: %s'%sv)
        E("S.calPay={}");E("render()")
        # B5) PDF del mes
        E("calGo('mes','2026-12-15')");pg.wait_for_timeout(250)
        with pg.expect_download(timeout=20000) as dlw: pg.click('#calpdf')
        pp='/tmp/v194cal.pdf';dlw.value.save_as(pp);tx=subprocess.run(['pdftotext','-layout',pp,'-'],capture_output=True,text=True).stdout
        check('YoWash' in tx and '184 h' in tx and '$16' in tx and '$17/h' in tx and '3,264.00' in tx,'PDF: YoWash 184 h · $16–$17/h · $3,264.00: '+re.sub(r'\s+',' ',tx)[:600])
        # ---------- C) estimados que repiten el último cheque ----------
        E("localStorage.removeItem('finanzas-cal-cache')")   # v197: con caché de calendario manda el calendario; aquí se prueba el respaldo sin calendario
        check(E("_v194.rateFor('2026-12-10')")==16 and E("_v194.rateFor('2026-12-17')")==16 and E("_v194.rateFor('2026-12-24')")==17,'cheque 17 dic = semana 3–9 ($16); 24 dic = semana 10–16 ($17)')
        sc=lambda d,b:E("([d,b])=>_v194.scale(d,b)",[d,b])
        near(sc('2026-12-17','2026-12-10'),1,'17 dic vs 10 dic: sin cambio',1e-9);near(sc('2026-12-24','2026-12-10'),17/16,'24 dic vs 10 dic: ×17/16',1e-9)
        near(sc('2026-12-31','2026-12-24'),1,'31 vs 24 dic: ambos $17',1e-9);near(sc('2026-11-19','2026-11-12'),1,'noviembre: ambos $16',1e-9)
        near(E("chkEst()"),600,'próximo cheque (17 dic, semana a $16): estima 600');near(E("chkEst('2026-12-24')"),637.5,'cheque del 24 dic: 600 × 17/16 = 637.50')
        near(E("chkEst('2026-12-17')"),600,'cheque del 17 dic: 600')
        pl=E("(()=>{const P=planNums();return {y:(P.ywLines||[]).map(x=>[x.d,x.a]),e:P.ywEst}})()")
        yl=dict(pl['y']);check(yl.get('2026-12-17')==600 and yl.get('2026-12-24')==637.5 and yl.get('2026-12-31')==637.5,'Ingresos esperados: 17 dic 600, 24 y 31 dic 637.50: %s'%pl)
        near(pl['e'],sum(a for _,a in pl['y']),'ywEst = suma de las fechas')
        # el cheque pendiente con monto real manda y las fechas siguientes se ajustan desde ESE cheque
        E("S.checks=S.checks.filter(c=>c.status==='deposited');S.checks.push({id:'cp2',amount:700,date:'2026-12-24',status:'pending'});render()")
        pl=E("(()=>{const P=planNums();return (P.ywLines||[]).map(x=>[x.d,x.a])})()");yl=dict(pl)
        check(yl.get('2026-12-24')==700 and yl.get('2026-12-31')==700 and yl.get('2026-12-17')==round(700*16/17,2),'con cheque real de 700 el 24 dic (semana a $17): el 31 dic = 700 y un cheque a $16 (17 dic) = 658.82: %s'%pl)
print('test_v194 OK',ok);print('\n'.join(SHOTS))
