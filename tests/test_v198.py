"""v198 (DATOS DE EJEMPLO): feriados pagados de YoWash como eventos de DÍA COMPLETO en Google Calendar.
El vie 25 dic 2026 «YoWash cerrado (Navidad) – pago 8 h» suma 8 h pagadas a la semana 24–30 dic (cheque jue 7 ene 2027):
28.5 h -> 36.5 h, $414.88 -> $531.33 netos. Los eventos de día completo sin horas pagadas se ignoran.
python3 tests/test_v198.py
"""
import os, re, json, copy, datetime as dt
from zoneinfo import ZoneInfo
from urllib.parse import urlparse, parse_qs
from harness import app, FIX, HERE

ROOT = os.path.dirname(HERE)
SH = os.path.join(ROOT, 'shots')
os.makedirs(SH, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fakefb.js')).read()
RT = {'**/firebase-config.js': "window.FB_CONFIG={projectId:'test'};", 'https://www.gstatic.com/firebasejs/**': FAKE}
TZ = ZoneInfo('America/New_York')
ok = 0

def check(c, m):
    global ok
    if not c:
        raise AssertionError(m)
    ok += 1

def near(a, b, m, eps=0.011):
    check(abs(a - b) <= eps, f'{m}: {a} vs {b}')

def ev(i, d, a, b, job='yw'):
    t = {'wm': 'Walmart (Front End Checkout)', 'yw': 'YoWash (turno PM)'}[job]
    f = lambda hm: dt.datetime.combine(dt.date.fromisoformat(d), dt.time(*hm), TZ).isoformat()
    return {'id': f'e{i}', 'status': 'confirmed', 'summary': t, 'description': 'Estado: confirmado<br>Turno de ejemplo',
            'start': {'dateTime': f(a)}, 'end': {'dateTime': f(b)}}

def allday(i, d, summary, desc=''):
    d1 = (dt.date.fromisoformat(d) + dt.timedelta(days=1)).isoformat()
    return {'id': f'a{i}', 'status': 'confirmed', 'summary': summary, 'description': desc, 'start': {'date': d}, 'end': {'date': d1}}

HOL = allday(1, '2026-12-25', 'YoWash cerrado (Navidad) – pago 8 h', 'Closed; 8 hours normal pay for Joe Albisa.')

# Turnos reales de Joe en la semana 24–30 dic (según su captura): 4.5 + 7.5 + 9 + 7.5 = 28.5 h
SHIFTS = [
    ev(1, '2026-12-24', (15, 0), (19, 30)),
    ev(2, '2026-12-26', (15, 0), (22, 30)),
    ev(3, '2026-12-27', (13, 30), (22, 30)),
    ev(4, '2026-12-28', (15, 0), (22, 30)),
    # semana siguiente 31 dic–6 ene: turnos para que el período se lea
    ev(5, '2026-12-31', (15, 0), (22, 30)),
    ev(6, '2027-01-02', (15, 0), (22, 30)),
    ev(7, '2027-01-03', (13, 30), (22, 30)),
    ev(8, '2027-01-04', (15, 0), (22, 30)),
    # semanas anteriores para el contexto
    ev(9, '2026-12-17', (15, 0), (22, 30)),
    ev(10, '2026-12-19', (15, 0), (22, 30)),
    ev(11, '2026-12-21', (15, 0), (22, 30)),
]
OTHER_ALLDAY = [
    allday(2, '2026-12-26', 'YoWash cerrado'),                         # sin horas pagadas -> se ignora
    allday(3, '2026-12-29', 'Cumpleaños de ejemplo', 'pago 8 h'),       # no es YoWash -> se ignora
    allday(4, '2026-12-30', 'Walmart cerrado', 'pago 8 h'),             # Walmart no aplica -> se ignora
]

EV = []
CALLS = []
def start_of(e):
    s = e['start']
    if 'dateTime' in s:
        return dt.datetime.fromisoformat(s['dateTime'])
    return dt.datetime.combine(dt.date.fromisoformat(s['date']), dt.time(0, 0), TZ)

def cal_handler(route):
    req = route.request
    CALLS.append(req.method + ' ' + req.url)
    if req.method != 'GET':
        return route.fulfill(status=405, body='{}', content_type='application/json')
    if req.headers.get('authorization') != 'Bearer fake-cal-token':
        return route.fulfill(status=401, body='{"error":{"message":"bad token"}}', content_type='application/json')
    q = parse_qs(urlparse(req.url).query)
    a = dt.datetime.fromisoformat(q['timeMin'][0].replace('Z', '+00:00'))
    b = dt.datetime.fromisoformat(q['timeMax'][0].replace('Z', '+00:00'))
    items = [e for e in EV if a <= start_of(e) < b]
    route.fulfill(status=200, body=json.dumps({'items': items}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

def make_state():
    S = copy.deepcopy(FIX)
    S['cur'] = '2026-12'
    S['checks'] = [
        {'id': 'c3', 'amount': 650.00, 'date': '2026-12-03', 'status': 'deposited', 'depositedOn': '2026-12-03'},
        {'id': 'c4', 'amount': 655.00, 'date': '2026-12-10', 'status': 'deposited', 'depositedOn': '2026-12-10'},
        {'id': 'c5', 'amount': 743.41, 'date': '2026-12-17', 'status': 'deposited', 'depositedOn': '2026-12-17'},
        {'id': 'cp', 'amount': 0, 'amtPending': True, 'date': '2026-12-24', 'status': 'pending'},
    ]
    S['wm'] = {'paid': {'2026-12-03': 520.00, '2026-12-17': 760.00}, 'chk': {}, 'est': 800.00, 'weeks': {}}
    S['calPay'] = {'m177': 1, 'wmSavePct': 0}
    def mon(deb, evs):
        return {'income': [{'id': 'd', 'name': 'Débito', 'amount': deb, 'role': 'debit'}], 'cards': [], 'bills': [], 'purchases': [], 'personal': [], 'events': evs,
                'tonyPaid': 0, 'carlosPaid': 0, 'tonyBase': 0, 'carlosBase': 0}
    S['months'] = {'2026-12': mon(850, [
        {'id': 'e3', 'type': 'check', 'date': '2026-12-17', 'amount': 743.41, 'desc': 'Cheque 17/12', 'checkId': 'c5'}]),
        '2027-01': mon(850, [])}
    return S

def mark(pg):
    pg.evaluate("""()=>{document.querySelectorAll('.demoW').forEach(x=>x.remove());const H=document.documentElement.scrollHeight;
     for(let y=220;y<H;y+=560){const w=document.createElement('div');w.className='demoW';w.textContent='DATOS DE EJEMPLO';
      w.style.cssText='position:absolute;left:0;right:0;top:'+y+'px;text-align:center;font:700 30px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.40);transform:rotate(-18deg);pointer-events:none;z-index:2147483647';document.body.append(w)}}""")

def shot(pg, name):
    pg.evaluate("()=>{const n=document.querySelector('nav');if(n)n.style.position='static';const h=document.querySelector('header');if(h)h.style.position='static';const f=document.getElementById('fab');if(f)f.style.display='none';const t=document.getElementById('totop');if(t)t.style.display='none'}")
    mark(pg)
    p = os.path.join(SH, name + '.png')
    pg.screenshot(path=p, full_page=True)
    pg.evaluate("()=>{const n=document.querySelector('nav');if(n)n.style.position='';const h=document.querySelector('header');if(h)h.style.position='';document.querySelectorAll('.demoW').forEach(x=>x.remove())}")
    return p

NET285 = round(28.5 * 17 * (1 - 0.1437), 2)   # 414.88
NET365 = round(36.5 * 17 * (1 - 0.1437), 2)   # 531.33
check(NET285 == 414.88 and NET365 == 531.33, f'expected nets {NET285} {NET365}')
TOK = "sessionStorage.setItem('finanzas-cal-tok',JSON.stringify({token:'fake-cal-token',exp:Date.now()+3600e3}));"

# ============ 1) lectura, horas, estimado del 7 ene, Calendario, captura ============
EV[:] = SHIFTS + [HOL] + OTHER_ALLDAY
CALLS.clear()
with app(ROOT, state=make_state(), now='2026-12-31T10:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    E = pg.evaluate
    E("()=>{" + TOK + "}")
    check(E('CODE_V') >= 'v198', 'CODE_V >= v198')  # v199+: la versión sube con cada versión
    check('v198.js' in pg.content(), 'index.html loads v198.js')
    sw = open(os.path.join(ROOT, 'sw.js')).read()
    check(int(re.search(r"const C='finanzas-v(\d+)'", sw).group(1)) >= 198 and "'./v198.js'" in sw, 'sw.js >= v198')  # v199+

    # norm(): qué se acepta
    n = E("x=>_v176.norm(x)", HOL)
    check(isinstance(n, list) and len(n) == 1 and n[0]['hol'] == 1 and n[0]['ph'] == 8 and n[0]['day'] == '2026-12-25' and n[0]['job'] == 'yw', f'norm holiday: {n}')
    for o in OTHER_ALLDAY:
        check(E("x=>_v176.norm(x)", o) is None, f'all-day ignored: {o["summary"]}')
    for s_, d_, h_ in [('YoWash holiday - paid 8 hours', '', 8), ('YoWash cerrado', 'Pago: 7.5 h', 7.5), ('YoWash cerrado', '6 horas pagadas', 6),
                       ('YoWash cerrado (Año Nuevo)', '', 0), ('YoWash - 8 h', '', 0)]:
        got = E("x=>_v176.holHours(x)", {'summary': s_, 'description': d_})
        near(got, h_, f'holHours {s_!r} / {d_!r}')
    t = E("x=>_v176.norm(x)", SHIFTS[0])
    check(t and not t.get('hol') and t['e'] - t['s'] == 270, f'timed shift unchanged: {t}')

    E("()=>window._v197.autoRefresh(true)")
    pg.wait_for_timeout(900)
    C = E("JSON.parse(localStorage.getItem('finanzas-cal-cache'))")
    check(C.get('hv') == 198, f'cache marked hv=198: {C.get("hv")}')
    hol = [x for x in C['items'] if x.get('hol')]
    check(len(hol) == 1 and hol[0]['day'] == '2026-12-25', f'one holiday stored: {hol}')

    e0 = E("_v197.calCheck('yw','2027-01-07','2026-12-31')")
    near(e0['h'], 36.5, 'Jan 7 hours with holiday')
    near(e0['gross'], 620.50, 'Jan 7 gross')
    e1 = E("_v197.estPay('yw','2027-01-07',{now:'2026-12-31'})")
    check(e1['src'] == 'cal', f'Jan 7 from calendar: {e1}')
    near(e1['a'], 531.33, 'Jan 7 estimate')
    check('según calendario · 36.5 h' in e1['label'], f'Jan 7 label: {e1}')
    near(E("_v176.pay('2026-12-24','2026-12-30').hyw"), 36.5, 'Calendario pay() week hours')
    near(E("_v176.pay('2026-12-24','2026-12-30').yw"), 620.50, 'Calendario pay() week gross')
    ck = E("_v176.checksIn('2027-01-01','2027-01-31').find(c=>c.d==='2027-01-07')")
    check(ck is not None, 'checksIn Jan 7')
    near(ck['h'], 36.5, 'checksIn Jan 7 hours')
    near(ck['est'], 531.33, 'checksIn Jan 7 estimate')
    # el feriado no es un turno con hora: no cambia sueño ni horas libres
    check(E("_v176.shifts('2026-12-25').length") == 0, 'holiday is not a timed shift')
    dm = E("_v176.dayModel('2026-12-25')")
    check(dm['work'] == 0, f'holiday day work minutes stay 0: {dm["work"]}')

    # Plan del mes de enero incluye el cheque del 7 ene con el feriado
    E("()=>{S.cur='2027-01';render()}")
    pg.wait_for_timeout(300)
    pn = E("(()=>{const P=planNums();return P.ywLines})()")
    j7 = [x for x in pn if x['d'] == '2027-01-07']
    check(j7 and abs(j7[0]['a'] - 531.33) < 0.011, f'Plan enero 7 ene: {pn}')

    # Calendario: semana del 21–27 dic muestra el feriado
    pg.locator('nav [data-t="cal"]').click()
    pg.wait_for_timeout(500)
    E("calGo('semana','2026-12-25')")
    pg.wait_for_timeout(400)
    txt = pg.inner_text('#cal')
    check('YoWash cerrado (Navidad)' in txt and '8 h pagadas' in txt, f'calendar shows holiday: {txt[:600]}')
    check('36.5 h' in txt, f'calendar summary shows 36.5 h: {txt[:900]}')
    sh1 = shot(pg, 'v198-calendario-feriado')
    E("calGo('dia','2026-12-25')")
    pg.wait_for_timeout(300)
    check(pg.locator('#calday .csh.hol').count() == 1, 'day view shows holiday row')
    E("calGo('mes','2026-12-25')")
    pg.wait_for_timeout(300)
    check(pg.locator('#cal .cbar.bH').count() == 1, 'month view shows holiday bar')
    check(all(c.startswith('GET ') for c in CALLS), 'calendar only read (GET)')
    check(not pg.errors, f'errors: {pg.errors}')

# ============ 2) sin feriado: 28.5 h -> $414.88 (como antes) ============
EV[:] = SHIFTS + OTHER_ALLDAY
with app(ROOT, state=make_state(), now='2026-12-31T10:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    E = pg.evaluate
    E("()=>{" + TOK + "}")
    E("()=>window._v197.autoRefresh(true)")
    pg.wait_for_timeout(900)
    e1 = E("_v197.estPay('yw','2027-01-07',{now:'2026-12-31'})")
    near(e1['h'], 28.5, 'without holiday 28.5 h')
    near(e1['a'], 414.88, 'without holiday $414.88')
    check(not pg.errors, f'errors: {pg.errors}')

# ============ 3) turno con hora el mismo día del feriado: no se cuenta dos veces ============
EV[:] = SHIFTS + [HOL, ev(20, '2026-12-25', (15, 0), (19, 0))]
with app(ROOT, state=make_state(), now='2026-12-31T10:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    E = pg.evaluate
    E("()=>{" + TOK + "}")
    E("()=>window._v197.autoRefresh(true)")
    pg.wait_for_timeout(900)
    e1 = E("_v197.estPay('yw','2027-01-07',{now:'2026-12-31'})")
    near(e1['h'], 32.5, 'timed shift on holiday day: 28.5 + 4, holiday not added')
    near(E("_v176.pay('2026-12-24','2026-12-30').hyw"), 32.5, 'Calendario same rule')
    check(not pg.errors, f'errors: {pg.errors}')

# ============ 4) caché guardado antes de v198 (sin el feriado, sin hv) -> se relee solo ============
EV[:] = SHIFTS + [HOL]
CALLS.clear()
with app(ROOT, state=make_state(), now='2026-12-31T10:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    E = pg.evaluate
    old_items = [{'id': e['id'], 'job': 'yw', 'day': e['start']['dateTime'][:10], 's': 0, 'e': 0, 'st': 'confirmado', 't': e['summary']} for e in SHIFTS]
    # horas reales de cada turno
    for it, e in zip(old_items, SHIFTS):
        a = dt.datetime.fromisoformat(e['start']['dateTime']); b = dt.datetime.fromisoformat(e['end']['dateTime'])
        it['s'] = a.hour * 60 + a.minute; it['e'] = it['s'] + int((b - a).total_seconds() // 60)
    old = {'items': old_items, 'at': 1, 'ranges': [['2026-10-01', '2027-03-01']], 'v': 2, 'extras': [], 'xr': [['2026-10-01', '2027-03-01']]}
    E("c=>{localStorage.setItem('finanzas-cal-cache',JSON.stringify(c))}", old)
    E("()=>{S.cur='2027-01';render()}")
    pg.wait_for_timeout(600)
    check(len(CALLS) == 0, 'old cache without token: no fetch, no popup')
    e1 = E("_v197.estPay('yw','2027-01-07',{now:'2026-12-31'})")
    near(e1['a'], 414.88, 'old cache still shows 28.5 h until reread')
    E("()=>{" + TOK + "render()}")
    pg.wait_for_timeout(1200)
    C = E("JSON.parse(localStorage.getItem('finanzas-cal-cache'))")
    check(C.get('hv') == 198 and any(x.get('hol') for x in C['items']), f'old cache reread with holiday: hv={C.get("hv")}')
    check(C.get('v') == 2, 'v193 extras version kept')
    e1 = E("_v197.estPay('yw','2027-01-07',{now:'2026-12-31'})")
    near(e1['a'], 531.33, 'after reread Jan 7 = $531.33')
    n = len(CALLS)
    E("()=>render()"); pg.wait_for_timeout(600)
    check(len(CALLS) == n, 'no reread loop')
    check(all(c.startswith('GET ') for c in CALLS), 'reread only GET')
    check(not pg.errors, f'errors: {pg.errors}')

print('test_v198 OK', ok)
print(sh1)
