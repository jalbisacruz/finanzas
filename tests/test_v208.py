"""v208 (DATOS DE EJEMPLO): la deuda pendiente de Carlos de meses anteriores pasa al mes siguiente,
también al cambiar de año (Dic 2026 → Ene 2027), y el informe/PDF/mensaje de un mes usa ese mes,
no el mes seleccionado. Mi balance (Hoy) muestra «Por cobrar Carlos» con meses anteriores.
Un pago de Carlos aplicado a un mes anterior baja ese pendiente.
python3 tests/test_v208.py
"""
import copy,os,subprocess
from harness import app,HERE,FIX
ROOT=os.path.dirname(HERE)
ok=0
def check(c,m):
    global ok
    if not c: raise AssertionError(m)
    ok+=1
FAKE=open(os.path.join(HERE,'fakefb.js')).read()
R={'**/firebase-config.js':"window.FB_CONFIG={projectId:'test'};",'https://www.gstatic.com/firebasejs/**':FAKE}
PHONE=dict(now='2027-01-01T09:00:00',new_look=True,width=390,height=900,expand=False)

def blank(src,income):
    m=copy.deepcopy(src)
    m['personal']=[];m['purchases']=[];m['events']=[]
    m['tonyPaid']=0;m['tonyBase']=0;m['carlosPaid']=0;m['carlosBase']=0
    m['income']=income
    return m

def st(jan=True):
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    base=S['months'].get('2026-10') or next(iter(S['months'].values()))
    S['months']={k:v for k,v in S['months'].items() if k in ('2026-10','2026-11','2026-12')}
    # meses anteriores a noviembre: sin deuda de Carlos
    if '2026-10' in S['months']:
        m=S['months']['2026-10']
        carlos=sum(+(p.get('shares') or {}).get('Carlos') or 0 for p in m.get('purchases') or [])
        m.setdefault('events',[]).append({'id':'settleC10','type':'carlos','date':'2026-10-30','amount':round(carlos+ (m.get('carlosBase') or 0)+1000,2),'desc':'Pago de Carlos'})
    nov=blank(base,[{'id':'i1','name':'Débito','amount':3000,'role':'debit'}])
    nov['purchases']=[{'id':'pcn','store':'Walmart','date':'2026-11-20','total':46.96,'method':'deb','mode':'eq',
        'who':['Yo','Carlos'],'shares':{'Tony':0,'Carlos':23.48,'Yo':23.48}}]
    dec=blank(base,[{'id':'i2','name':'Débito','amount':4000,'role':'debit'}])
    dec['purchases']=[{'id':'pcd','store':'Target','date':'2026-12-02','total':80,'method':'deb','mode':'eq',
        'who':['Yo','Carlos'],'shares':{'Tony':0,'Carlos':40,'Yo':40}}]
    S['months']['2026-11']=nov;S['months']['2026-12']=dec
    if jan:
        j=blank(dec,[{'id':'i3','name':'Débito','amount':4000,'role':'debit'}])
        j['bills']=copy.deepcopy(dec.get('bills') or [])
        S['months']['2027-01']=j;S['cur']='2027-01'
    return S

def pdftext(pg,who,k,path):
    with pg.expect_download(timeout=20000) as d: pg.evaluate("([w,k])=>pdfDl(w,k)",[who,k])
    d.value.save_as(path)
    return subprocess.run(['pdftotext','-layout',path,'-'],capture_output=True,text=True).stdout

def bal(pg):
    pg.evaluate("()=>{BAL_OPEN=true;tab='ini';render()}");pg.wait_for_timeout(200)
    return pg.evaluate("()=>document.getElementById('balcard').innerText")

def carlos_bal(t):
    L=t.split('\n')
    for i,l in enumerate(L):
        if l.strip()=='Por cobrar Carlos': return L[i+1].strip()
    return None

# ---------- Nov → Dic sigue funcionando (sin enero), hoy = 1 ene 2027 ----------
with app(ROOT,state=st(jan=False),routes=R,**PHONE) as pg:
    E=pg.evaluate
    check(E('CODE_V')=='v208','CODE_V v208: '+str(E('CODE_V')))
    s=E("()=>({nov:calc(S.months['2026-11']).carlosDue,dec:calc(S.months['2026-12']).carlosDue,cs:_v189.carlosSub('2026-12'),ex:_v188.explainCarlos('2026-12')})")
    check(abs(s['nov']-23.48)<0.01 and abs(s['dec']-40)<0.01,'base Nov 23.48 / Dic 40: '+str(s))
    check(abs(s['ex']['tot']-63.48)<0.01 and [p['k'] for p in s['ex']['prev']]==['2026-11'],'Dic = 40 + Nov 23.48: '+str(s['ex']))
    b=bal(pg)
    check(carlos_bal(b)=='$63.48','Mi balance Dic: Por cobrar Carlos 63.48: '+b)
    msg=E("()=>msgShort('carlos','2026-12')")
    check('Pendiente de Nov 2026 $23.48' in msg and 'TOTAL: CARLOS LE TRANSFIERE A JOE  $63.48' in msg,'mensaje Dic con Nov: '+msg)
    check(not pg.errors,'errores: '+str(pg.errors))

# ---------- Dic → Ene 2027: enero arrastra Dic + Nov ----------
with app(ROOT,state=st(jan=True),routes=R,**PHONE) as pg:
    E=pg.evaluate
    s=E("()=>({jan:calc(S.months['2027-01']).carlosDue,ex:_v188.explainCarlos('2027-01'),dec:_v188.explainCarlos('2026-12'),nov:_v188.explainCarlos('2026-11'),cur:S.cur})")
    check(abs(s['jan'])<0.01,'enero sin compras propias: '+str(s['jan']))
    check(abs(s['ex']['tot']-63.48)<0.01 and sorted(p['k'] for p in s['ex']['prev'])==['2026-11','2026-12'],'Ene = Dic 40 + Nov 23.48: '+str(s['ex']))
    check(abs(s['dec']['tot']-63.48)<0.01 and [p['k'] for p in s['dec']['prev']]==['2026-11'],'Dic (con Ene seleccionado) = 40 + Nov 23.48, sin enero: '+str(s['dec']))
    check(abs(s['nov']['tot']-23.48)<0.01 and not s['nov']['prev'],'Nov no arrastra meses posteriores: '+str(s['nov']))
    b=bal(pg)
    check(carlos_bal(b)=='$63.48','Mi balance Ene: Por cobrar Carlos 63.48: '+b)
    check('Pendiente de Dic 2026 $40.00' in b and 'Pendiente de Nov 2026 $23.48' in b,'Mi balance desglosa Dic y Nov: '+b)
    E("()=>{tab='mov';render()}");pg.wait_for_timeout(200)
    E("()=>document.querySelectorAll('.card.col,.card.defcol').forEach(c=>c.classList.remove('col','defcol'))")
    todo=E("()=>(document.getElementById('todocard')||{}).innerText||''")
    check('Pendiente de Dic 2026' in todo and '$63.48' in todo,'Por hacer Ene muestra pendiente de Dic y total: '+todo)
    msg=E("()=>msgShort('carlos','2027-01')")
    check('Pendiente de Dic 2026 $40.00' in msg and 'TOTAL: CARLOS LE TRANSFIERE A JOE  $63.48' in msg and 'Todo al día' not in msg,'mensaje Ene: '+msg)
    msgd=E("()=>msgShort('carlos','2026-12')")
    check('Pendiente de Nov 2026 $23.48' in msgd and 'TOTAL: CARLOS LE TRANSFIERE A JOE  $63.48' in msgd,'mensaje Dic abierto en enero conserva Nov: '+msgd)
    for who in ('mes','carlos'):
        t=pdftext(pg,who,'2026-12','/tmp/v208_dec_%s.pdf'%who).replace(',','')
        check('Pendiente de Nov 2026' in t and '$23.48' in t and '$63.48' in t,'PDF %s Dic abierto el 1 ene incluye Nov y total 63.48: '%who+t[:1500])
        check('Carlos le transfiere a Joe' in t and '$40.00' not in t.split('Carlos y Joe')[0].split('Carlos le transfiere a Joe')[1][:40],'PDF %s: «Carlos le transfiere a Joe» = total: '%who+t[:800])
    t=pdftext(pg,'mes','2027-01','/tmp/v208_jan_mes.pdf').replace(',','')
    check('Pendiente de Dic 2026' in t and '$63.48' in t,'PDF enero incluye pendiente de Dic: '+t[:1500])
    pos=E("()=>_v199.position()")
    row=[a for a in pos['assets'] if a['k']=='carlos']
    check(row and abs(row[0]['v']-63.48)<0.01,'Balance financiero: Por cobrar Carlos 63.48: '+str(pos['assets']))
    dpos=E("()=>_v199.data('all').pos")
    drow=[a for a in dpos['assets'] if a['k']=='carlos']
    check(drow and abs(drow[0]['v']-63.48)<0.01 and abs(dpos['hoyBal']-E("()=>r2(calc(L()).bal+63.48)"))<0.02,'Balance financiero (informe y PDF): '+str(dpos))
    check(not pg.errors,'errores: '+str(pg.errors))

# ---------- pago de Carlos en enero aplicado a diciembre baja el pendiente ----------
with app(ROOT,state=st(jan=True),routes=R,**PHONE) as pg:
    E=pg.evaluate
    E("()=>{tab='mov';render()}");pg.wait_for_timeout(200)
    E("()=>document.querySelectorAll('.card.col,.card.defcol').forEach(c=>c.classList.remove('col','defcol'))")
    onclick=E("()=>{const b=document.getElementById('carlosbtn');return b?b.getAttribute('onclick'):''}")
    check("payDlg('carlos','2026-12')" in (onclick or ''),'Cobrar en enero abre el mes pendiente más antiguo/Dic: '+str(onclick))
    E("()=>payDlg('carlos','2026-12')");pg.wait_for_timeout(200)
    opts=E("[...document.getElementById('v189mes').options].map(o=>o.value)")
    check('2026-12' in opts and '2026-11' in opts,'selector ofrece Dic y Nov: '+str(opts))
    E("()=>{document.getElementById('v189mes').value='2026-12';document.getElementById('pa').value='15';window.confirm=()=>true;doPay('carlos','2026-12')}")
    pg.wait_for_timeout(300)
    s=E("()=>({dec:calc(S.months['2026-12']).carlosDue,nov:calc(S.months['2026-11']).carlosDue,ex:_v188.explainCarlos('2027-01')})")
    check(abs(s['dec']-25)<0.01 and abs(s['nov']-23.48)<0.01,'pago 15 a Dic: Dic 25, Nov igual: '+str(s))
    check(abs(s['ex']['tot']-48.48)<0.01,'Ene total baja a 48.48: '+str(s['ex']))
    b=bal(pg)
    check(carlos_bal(b)=='$48.48','Mi balance Ene tras pago: 48.48: '+b)
    # paga todo diciembre y noviembre
    E("()=>{payDlg('carlos','2026-12');document.getElementById('pa').value='25';doPay('carlos','2026-12')}");pg.wait_for_timeout(250)
    E("()=>{payDlg('carlos','2026-11');document.getElementById('pa').value='23.48';doPay('carlos','2026-11')}");pg.wait_for_timeout(250)
    s=E("()=>_v188.explainCarlos('2027-01')")
    check(abs(s['tot'])<0.01,'todo pagado: total 0: '+str(s))
    b=bal(pg)
    check(carlos_bal(b) in ('$0.00',None),'Mi balance Ene tras pagar todo: 0: '+b)
    check(not pg.errors,'errores: '+str(pg.errors))

# ---------- fuente única: libro por mes = lo que muestran Por hacer, Mi balance y el mensaje ----------
with app(ROOT,state=st(jan=True),routes=R,**PHONE) as pg:
    E=pg.evaluate
    Lg=E("()=>_v208.pendingLedger('carlos','2027-01')")
    rows={r['k']:r for r in Lg['months']}
    check([r['k'] for r in Lg['months']]==sorted(r['k'] for r in Lg['months']),'libro en orden de mes: '+str(Lg['months']))
    check(abs(rows['2026-11']['charged']-23.48)<0.01 and abs(rows['2026-11']['paid'])<0.01 and abs(rows['2026-11']['pending']-23.48)<0.01,'Nov: cobrado 23.48, pagado 0, pendiente 23.48: '+str(rows['2026-11']))
    check(abs(rows['2026-12']['charged']-40)<0.01 and abs(rows['2026-12']['pending']-40)<0.01,'Dic: cobrado 40, pendiente 40: '+str(rows['2026-12']))
    check(abs(Lg['tot']-63.48)<0.01 and [p['k'] for p in Lg['prev']]==['2026-12','2026-11'],'total 63.48, Dic antes que Nov: '+str(Lg))
    check(abs(E("()=>_v189.carlosSub('2027-01').tot")-Lg['tot'])<0.01,'Por hacer usa el mismo total')
    line=E("()=>_v188.carlosLine(_v188.explainCarlos('2027-01'))")
    check(line=='Este mes $0.00 + Pendiente de Dic 2026 $40.00 + Pendiente de Nov 2026 $23.48 = $63.48','desglose en orden: '+line)
    b=bal(pg)
    check(line in b,'Mi balance muestra el mismo desglose: '+b)
    T_=E("()=>_v208.pendingLedger('tony','2026-12')")
    check(T_ and T_['who']=='tony' and abs(T_['here']-E("()=>calc(S.months['2026-12']).tonyDue"))<0.01,'libro Tony = tonyDue del mes (sin cambiar Tony): '+str(T_))
    check(not pg.errors,'errores: '+str(pg.errors))

print('OK',ok)
