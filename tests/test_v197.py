"""v197 (DATOS DE EJEMPLO): estimador compartido de salarios (estPay) con turnos del calendario,
almuerzo Walmart >= 6 h (confirmado con OneWalmart), fix de v192 con YoWash pendiente ($0),
etiquetas claras de fuente en Plan del mes / Disponible proyectado / Saldo en los próximos cobros /
Cheques por confirmar, y refresco silencioso del calendario al abrir la app.
python3 tests/test_v197.py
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

def ev(i, d, a, b, job, st='confirmado'):
    t = {'wm': 'Walmart (Front End Checkout)', 'yw': 'YoWash (turno PM)'}[job]
    f = lambda hm: dt.datetime.combine(d, dt.time(*hm), TZ).isoformat()
    return {
        'id': f'e{i}', 'status': 'confirmed', 'summary': t,
        'description': f'Estado: {st}<br>Turno de ejemplo',
        'start': {'dateTime': f(a)}, 'end': {'dateTime': f(b)},
    }

def mark(pg):
    pg.evaluate("""()=>{document.querySelectorAll('.demoW').forEach(x=>x.remove());const H=document.documentElement.scrollHeight;
     for(let y=220;y<H;y+=560){const w=document.createElement('div');w.className='demoW';w.textContent='DATOS DE EJEMPLO';
      w.style.cssText='position:absolute;left:0;right:0;top:'+y+'px;text-align:center;font:700 30px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.40);transform:rotate(-18deg);pointer-events:none;z-index:2147483647';document.body.append(w)}}""")

def shot(pg, name, sel=None):
    pg.evaluate("()=>{const n=document.querySelector('nav');if(n)n.style.position='static';const h=document.querySelector('header');if(h)h.style.position='static';const f=document.getElementById('fab');if(f)f.style.display='none';const t=document.getElementById('totop');if(t)t.style.display='none'}")
    mark(pg)
    p = os.path.join(SH, name + '.png')
    if sel:
        pg.locator(sel).scroll_into_view_if_needed()
        pg.wait_for_timeout(150)
        pg.locator(sel).screenshot(path=p)
    else:
        pg.screenshot(path=p, full_page=True)
    pg.evaluate("()=>{const n=document.querySelector('nav');if(n)n.style.position='';const h=document.querySelector('header');if(h)h.style.position='';document.querySelectorAll('.demoW').forEach(x=>x.remove())}")
    return p

# ---- Build realistic FAKE schedule ----
# Today = Sun 2026-12-20
# YoWash:
#   Week Dec 10-16 (payday Dec 24): Thu 10, Fri 11 (8h), Sat 12, Sun 13 (9h), Mon 14, Tue 15 -> 47h @ $17 ($735.13 net)
#   Week Dec 17-23 (payday Dec 31): Thu 17, Fri 18 (8h), Sat 19, Sun 20 (9h), Mon 21, Tue 22 -> 47h @ $17 ($735.13 net)
#   Week Dec 24-30 (payday Jan 7):  Thu 24 (7.5), Fri 25 (8), Sat 26 (7.5), Sun 27 (9), Mon 28 (7.5), OFF Tue 29 & Wed 30!
#       -> 39.5h @ $17 = $671.50 gross -> $575.01 net! Last shift Mon Dec 28 = pb - 2 -> MUST be treated as COMPLETE!
#   Week Dec 31-Jan 6 (payday Jan 14): PARTIAL! Only Thu Dec 31 (7.5h) & Fri Jan 1 (8h) published -> last shift Jan 1 < pb - 2 (Jan 4) -> MUST be INCOMPLETE!
# Walmart:
#   Biweekly Dec 12-25 (payday Dec 31):
#     Week 1 (Dec 12-18): Mon 14 (6:00-14:30 = 7.5h), Tue 15 (6:00-12:00 = EXACT 6.0h -> 5.0h paid!), Wed 16 (6:00-11:30 = 5.5h paid), Fri 18 (6:00-14:30 = 7.5h) -> 25.5h
#     Week 2 (Dec 19-25): Mon 21 (6:00-14:30 = 7.5h), Tue 22 (6:00-14:30 = 7.5h), Wed 23 (6:00-14:30 = 7.5h) -> 22.5h (last shift Wed Dec 23 = pb - 2 -> COMPLETE!)
#     Total = 48.0h @ $15 = $720.00 gross, tax 10.86% = $78.19, W+ $4.62 -> tot = $637.19, minus $100 OnePay -> $537.19 bank!
EV = []
_i = 0
def add_ev(d_str, a, b, job, st='confirmado'):
    global _i
    _i += 1
    EV.append(ev(_i, dt.date.fromisoformat(d_str), a, b, job, st))

# YoWash Dec 10-16 (47h)
for ds, a, b in [
    ('2026-12-10',(15,0),(22,30)), ('2026-12-11',(14,30),(22,30)), ('2026-12-12',(15,0),(22,30)),
    ('2026-12-13',(13,30),(22,30)), ('2026-12-14',(15,0),(22,30)), ('2026-12-15',(15,0),(22,30)),
]:
    add_ev(ds, a, b, 'yw')

# YoWash Dec 17-23 (47h)
for ds, a, b in [
    ('2026-12-17',(15,0),(22,30)), ('2026-12-18',(14,30),(22,30)), ('2026-12-19',(15,0),(22,30)),
    ('2026-12-20',(13,30),(22,30)), ('2026-12-21',(15,0),(22,30)), ('2026-12-22',(15,0),(22,30)),
]:
    add_ev(ds, a, b, 'yw')

# YoWash Dec 24-30 (39.5h, Tue 29 & Wed 30 OFF!)
for ds, a, b in [
    ('2026-12-24',(15,0),(22,30)), ('2026-12-25',(14,30),(22,30)), ('2026-12-26',(15,0),(22,30)),
    ('2026-12-27',(13,30),(22,30)), ('2026-12-28',(15,0),(22,30)),
]:
    add_ev(ds, a, b, 'yw', 'estimado')

# YoWash Dec 31-Jan 6 (PARTIAL: only Thu 31 & Fri 1)
add_ev('2026-12-31', (15,0), (22,30), 'yw', 'estimado')
add_ev('2027-01-01', (14,30), (22,30), 'yw', 'estimado')

# Walmart Dec 12-25 (48.0 paid h: includes exact 6.0h -> 5.0h and 5.5h -> 5.5h)
for ds, a, b in [
    ('2026-12-14',(6,0),(14,30)),
    ('2026-12-15',(6,0),(12,0)),   # exact 6.0h -> 5.0h paid!
    ('2026-12-16',(6,0),(11,30)),  # 5.5h -> 5.5h paid!
    ('2026-12-18',(6,0),(14,30)),
    ('2026-12-21',(6,0),(14,30)),
    ('2026-12-22',(6,0),(14,30)),
    ('2026-12-23',(6,0),(14,30)),  # Wed Dec 23 = pb - 2 -> complete!
]:
    add_ev(ds, a, b, 'wm')

CALLS = []
def cal_handler(route):
    req = route.request
    CALLS.append(req.url)
    if req.headers.get('authorization') != 'Bearer fake-cal-token':
        return route.fulfill(status=401, body='{"error":{"message":"bad token"}}', content_type='application/json')
    q = parse_qs(urlparse(req.url).query)
    a = dt.datetime.fromisoformat(q['timeMin'][0].replace('Z', '+00:00'))
    b = dt.datetime.fromisoformat(q['timeMax'][0].replace('Z', '+00:00'))
    items = [e for e in EV if a <= dt.datetime.fromisoformat(e['start']['dateTime']) < b]
    route.fulfill(status=200, body=json.dumps({'items': items}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

def make_state(yw_pending_amt=0, wm_chk_dec31=0):
    S = copy.deepcopy(FIX)
    S['cur'] = '2026-12'
    S['budgets'] = {'🛒 Comida/Supermercado': 350, '⛽ Gasolina': 120, '💸 Envíos a familia': 100}
    S['checks'] = [
        {'id': 'c0', 'amount': 620.00, 'date': '2026-11-12', 'status': 'deposited', 'depositedOn': '2026-11-12'},
        {'id': 'c1', 'amount': 640.00, 'date': '2026-11-19', 'status': 'deposited', 'depositedOn': '2026-11-19'},
        {'id': 'c2', 'amount': 660.00, 'date': '2026-11-26', 'status': 'deposited', 'depositedOn': '2026-11-26'},
        {'id': 'c3', 'amount': 650.00, 'date': '2026-12-03', 'status': 'deposited', 'depositedOn': '2026-12-03'},
        {'id': 'c4', 'amount': 655.00, 'date': '2026-12-10', 'status': 'deposited', 'depositedOn': '2026-12-10'},
        {'id': 'c5', 'amount': 680.00, 'date': '2026-12-17', 'status': 'deposited', 'depositedOn': '2026-12-17'},
    ]
    if yw_pending_amt > 0:
        S['checks'].append({'id': 'cp', 'amount': yw_pending_amt, 'date': '2026-12-24', 'status': 'pending'})
    else:
        S['checks'].append({'id': 'cp', 'amount': 0, 'amtPending': True, 'date': '2026-12-24', 'status': 'pending'})
    S['wm'] = {
        'paid': {'2026-11-05': 300.00, '2026-11-19': 550.00, '2026-12-03': 520.00, '2026-12-17': 760.00},
        'chk': {'2026-12-31': wm_chk_dec31},
        'est': 800.00,
        'weeks': {},
    }
    S['calPay'] = {'m177': 1, 'wmSavePct': 0}
    def mon(deb, pers, evs):
        return {'income': [{'id': 'd', 'name': 'Débito', 'amount': deb, 'role': 'debit'}], 'cards': [{'id': 'cd1', 'name': 'Visa Demo', 'amount': 45.00}],
                'bills': [{'id': 'b1', 'name': 'Renta', 'amount': 500}], 'purchases': [], 'personal': pers, 'events': evs,
                'tonyPaid': 0, 'carlosPaid': 0, 'tonyBase': 0, 'carlosBase': 0}
    nov_p = [
        {'id': 'n1', 'date': '2026-11-14', 'amount': 90, 'cat': '⛽ Gasolina', 'desc': 'gas', 'method': 'deb'},
        {'id': 'n2', 'date': '2026-11-21', 'amount': 110, 'cat': '🛒 Comida/Supermercado', 'desc': 'food', 'method': 'deb'},
        {'id': 'n3', 'date': '2026-11-28', 'amount': 100, 'cat': '⛽ Gasolina', 'desc': 'gas', 'method': 'deb'},
        {'id': 'n4', 'date': '2026-12-05', 'amount': 120, 'cat': '🛒 Comida/Supermercado', 'desc': 'food', 'method': 'deb'},
    ]
    dec_evs = [
        {'id': 'e1', 'type': 'check', 'date': '2026-12-03', 'amount': 650.00, 'desc': 'Cheque 3/12', 'checkId': 'c3'},
        {'id': 'e2', 'type': 'check', 'date': '2026-12-10', 'amount': 655.00, 'desc': 'Cheque 10/12', 'checkId': 'c4'},
        {'id': 'e3', 'type': 'check', 'date': '2026-12-17', 'amount': 680.00, 'desc': 'Cheque 17/12', 'checkId': 'c5'},
        {'id': 'e4', 'type': 'income', 'date': '2026-12-03', 'amount': 520.00, 'concept': '🏪 Walmart', 'desc': 'WM 3/12', 'method': 'deb'},
        {'id': 'e5', 'type': 'income', 'date': '2026-12-17', 'amount': 760.00, 'concept': '🏪 Walmart', 'desc': 'WM 17/12', 'method': 'deb'},
        {'id': 'ep1', 'type': 'income', 'date': '2026-12-19', 'amount': 100.00, 'concept': 'OnePay', 'desc': 'OnePay', 'method': 'deb'},
    ]
    S['months'] = {
        '2026-11': mon(600, nov_p, []),
        '2026-12': mon(850, [{'id': 'd1', 'date': '2026-12-11', 'amount': 80, 'cat': '🛒 Comida/Supermercado', 'desc': 'food', 'method': 'deb'}], dec_evs),
    }
    return S

# ---- Expected numbers ----
# YoWash 47h @ $17: 40*17 + 7*25.5 = 858.50 gross -> * (1 - 0.1437) = 735.13 net
YW_47 = round((40*17 + 7*17*1.5) * (1 - 0.1437), 2)       # 735.13
# YoWash 39.5h @ $17 (Tue/Wed off): 39.5*17 = 671.50 gross -> 575.01 net
YW_395 = round((39.5*17) * (1 - 0.1437), 2)               # 575.01
# YoWash fallback from Dec 17 ($680, week Dec 3-9 @ $16) -> $17 week: 680 * 17/16 = 722.50
YW_FALL = round(680.0 * 17 / 16, 2)                       # 722.50
# Walmart Dec 12-25: 48.0 paid h @ $15 = 720.00 gross, tax 10.86% = 78.19, W+ = 4.62 -> tot 637.19, minus 100 OnePay = 537.19
WM_CAL_TOT = round(720.00 - round(720.00 * 0.1086, 2) - 4.62, 2)  # 637.19
WM_CAL_BANK = round(WM_CAL_TOT - 100.00, 2)                       # 537.19

# ============ 1) Main test: auto-refresh on open, calendar estimates, lunch >= 6h, v192 bug fix, Plan, Proyectado, Screenshots ============
CALLS.clear()
with app(ROOT, state=make_state(), now='2026-12-20T16:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    pg.evaluate("()=>{sessionStorage.setItem('finanzas-cal-tok',JSON.stringify({token:'fake-cal-token',exp:Date.now()+3600e3}));window._v197.autoRefresh(true)}")
    pg.wait_for_timeout(800)
    E = pg.evaluate

    # Version & assets
    check(E('CODE_V') >= 'v197', 'CODE_V >= v197')  # v198+
    check('v197.js' in pg.content(), 'index.html loads v197.js')
    sw = open(os.path.join(ROOT, 'sw.js')).read()
    check("'./v197.js'" in sw, 'sw.js incluye v197.js')  # v198: el nombre de caché sube con cada versión
    check(len(CALLS) >= 1, 'auto-refresh fetched calendar in background with active token')

    # Walmart >= 6h lunch threshold check (both _v197 and _v176)
    check(E("_v197.paidMin({job:'wm',s:360,e:720})") == 300, 'Walmart exact 6.0h (6:00-12:00) = 5.0h (300 min)')
    check(E("_v197.paidMin({job:'wm',s:360,e:690})") == 330, 'Walmart 5.5h (6:00-11:30) = 5.5h (330 min)')
    check(E("_v197.paidMin({job:'wm',s:360,e:870})") == 450, 'Walmart 8.5h (6:00-14:30) = 7.5h (450 min)')
    near(E("_v176.pay('2026-12-15','2026-12-15').hwm"), 5.0, 'v176 pay() exact 6.0h Walmart shift = 5.0 paid h')
    near(E("_v176.pay('2026-12-16','2026-12-16').hwm"), 5.5, 'v176 pay() 5.5h Walmart shift = 5.5 paid h')

    # Priority 1: Already deposited
    e_real_yw = E("_v197.estPay('yw','2026-12-17')")
    check(e_real_yw['src'] == 'real' and not e_real_yw['est'] and e_real_yw['a'] == 680.0, f'real yw: {e_real_yw}')
    e_real_wm = E("_v197.estPay('wm','2026-12-17')")
    check(e_real_wm['src'] == 'real' and not e_real_wm['est'] and e_real_wm['a'] == 760.0, f'real wm: {e_real_wm}')

    # Priority 3: Complete calendar periods
    e_yw24 = E("_v197.estPay('yw','2026-12-24')")
    check(e_yw24['src'] == 'cal' and e_yw24['h'] == 47, f'yw Dec 24 cal: {e_yw24}')
    near(e_yw24['a'], YW_47, 'yw Dec 24 net')
    check('según calendario · 47 h' in e_yw24['label'], f'yw Dec 24 label: {e_yw24}')

    # Tue & Wed off (last shift Mon Dec 28 = pb - 2) -> MUST be complete!
    e_yw_jan7 = E("_v197.estPay('yw','2027-01-07')")
    check(e_yw_jan7['src'] == 'cal' and abs(e_yw_jan7['h'] - 39.5) < 0.01, f'yw Jan 7 (Tue/Wed off) cal: {e_yw_jan7}')
    near(e_yw_jan7['a'], YW_395, 'yw Jan 7 net')
    check('según calendario · 39.5 h' in e_yw_jan7['label'], f'yw Jan 7 label: {e_yw_jan7}')

    # Walmart Dec 31 (48.0 paid h including exact 6.0h->5.0h, minus $100 OnePay)
    e_wm31 = E("_v197.estPay('wm','2026-12-31')")
    check(e_wm31['src'] == 'cal' and abs(e_wm31['h'] - 48.0) < 0.01, f'wm Dec 31 cal: {e_wm31}')
    near(e_wm31['a'], WM_CAL_BANK, 'wm Dec 31 bank net')
    check('según calendario · 48 h' in e_wm31['label'] and 'OnePay' in e_wm31['label'], f'wm Dec 31 label: {e_wm31}')

    # Priority 4 (v207): Partial future week (Jan 14: only Thu Dec 31 & Fri Jan 1) -> INCOMPLETE,
    # se completa repitiendo la última semana programada (Dec 24-30, 39.5 h) en vez del último cheque.
    e_yw_jan14 = E("_v197.estPay('yw','2027-01-14')")
    check(e_yw_jan14['src'] == 'repeat' and e_yw_jan14['partial'] is True, f'yw Jan 14 partial -> repeated week: {e_yw_jan14}')
    near(e_yw_jan14['a'], YW_395, 'yw Jan 14 = repeated week 39.5 h')
    check('según calendario + última semana repetida · 39.5 h' in e_yw_jan14['label'], f'yw Jan 14 repeated label: {e_yw_jan14}')

    # Plan del mes uses estPay consistently
    pn = E("(()=>{const P=planNums();return {yw:P.ywLines,wm:P.wmLines,inc:P.inc}})()")
    check(len(pn['yw']) == 2 and abs(pn['yw'][0]['a'] - YW_47) < 0.01 and abs(pn['yw'][1]['a'] - YW_47) < 0.01, f'planNums yw: {pn}')
    check(len(pn['wm']) == 1 and abs(pn['wm'][0]['a'] - WM_CAL_BANK) < 0.01, f'planNums wm: {pn}')

    # v192 bug fix: YoWash is amtPending (amount 0), yet ALL 6 Thursdays have YoWash estimates (NEVER null/0!)
    fc = E("JSON.parse(JSON.stringify(_v192.fcData()))")
    check(fc['ok'], f'fcData ok: {fc}')
    P = fc['paydays']
    check(len(P) == 6, '6 paydays')
    check(all(p['yw'] and p['yw']['a'] > 500 for p in P), f'v192 bug fix: all 6 Thursdays have YW > $500: {[p["yw"] for p in P]}')
    near(P[0]['yw']['a'], YW_47, 'v192 Dec 24 yw = cal 47h')
    near(P[1]['yw']['a'], YW_47, 'v192 Dec 31 yw = cal 47h')
    near(P[1]['wm']['a'], WM_CAL_BANK, 'v192 Dec 31 wm = cal 48h - OnePay')
    near(P[2]['yw']['a'], YW_395, 'v192 Jan 7 yw = cal 39.5h (Tue/Wed off)')
    near(P[3]['yw']['a'], YW_395, 'v192 Jan 14 yw = repeated week 39.5 h (v207)')
    check(P[3]['yw']['partial'] is True, 'v192 Jan 14 marked partial')

    # Disponible proyectado includes BOTH YoWash (cal) and Walmart (cal) even though both are Pendiente!
    # Also expand Plan del mes card and take screenshot 1
    E("()=>{const c=document.getElementById('plancard');if(c&&c.classList.contains('col'))goSec(c.id)}")
    pg.wait_for_timeout(150)
    plan_txt = E("document.getElementById('plancard').innerText")
    check('según calendario · 47 h' in plan_txt, f'Plan shows YW calendar label: {plan_txt}')
    check('según calendario · 48 h' in plan_txt, f'Plan shows WM calendar label: {plan_txt}')
    # Projected available = 850 (debit) + 735.13 (yw) + 537.19 (wm) - 500 (tony) - 45 (cards) = 1577.32
    proj_txt = E("document.getElementById('pl-proj').innerText")
    check('$1,077.32' in proj_txt and 'según calendario · 47 h' in proj_txt and 'según calendario · 48 h' in proj_txt, f'Disponible proyectado: {proj_txt}')
    sh1 = shot(pg, 'v197-plan-calendario', '#plancard')

    # Expand Saldo en los próximos cobros on Dec 31 (has both YW + WM cal) and take screenshot 2
    # v204: la tarjeta empieza cerrada; se abre tocando su título.
    if (E("document.getElementById('fccard').classList.contains('col')")):
        pg.click('#fccard > h2 > .cv')
    pg.click('#fctog')
    pg.wait_for_timeout(150)
    pg.locator('#fcdet .fcrow').nth(1).click()
    pg.wait_for_timeout(150)
    fcbk = E("document.getElementById('fcbk').innerText")
    check('según calendario · 47 h' in fcbk and 'según calendario · 48 h' in fcbk, f'v192 breakdown labels: {fcbk}')
    sh2 = shot(pg, 'v197-proximos-cobros', '#fccard')

    check(not pg.errors, f'console errors: {pg.errors}')

# ============ 2) Priority 2: Manual amount typed by Joe overrides calendar ============
with app(ROOT, state=make_state(yw_pending_amt=720.00, wm_chk_dec31=850.00), now='2026-12-20T16:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    pg.evaluate("()=>{sessionStorage.setItem('finanzas-cal-tok',JSON.stringify({token:'fake-cal-token',exp:Date.now()+3600e3}));window._v197.autoRefresh(true)}")
    pg.wait_for_timeout(700)
    E = pg.evaluate
    ey = E("_v197.estPay('yw','2026-12-24')")
    check(ey['src'] == 'manual' and not ey['est'] and ey['a'] == 720.0 and 'monto que pusiste' in ey['label'], f'manual yw: {ey}')
    ew = E("_v197.estPay('wm','2026-12-31')")
    check(ew['src'] == 'manual' and not ew['est'] and ew['a'] == 750.0 and 'monto que pusiste' in ew['label'], f'manual wm (850-100): {ew}')
    check(not pg.errors, f'manual errors: {pg.errors}')

# ============ 3) Cheques por confirmar (v147) prefills calendar estimate on payday ============
with app(ROOT, state=make_state(), now='2026-12-31T08:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    pg.evaluate("()=>{sessionStorage.setItem('finanzas-cal-tok',JSON.stringify({token:'fake-cal-token',exp:Date.now()+3600e3}));window._v197.autoRefresh(true)}")
    pg.wait_for_timeout(700)
    E = pg.evaluate
    due = E("window.v147Due()")
    by_k = {x['kind']: x for x in due}
    check('yw' in by_k and 'wm' in by_k, f'both due on Dec 31: {due}')
    near(by_k['yw']['est'], YW_47, 'v147 yw prefill = cal 47h')
    near(by_k['wm']['est'], WM_CAL_BANK, 'v147 wm prefill = cal 48h - OnePay')
    pn_txt = E("document.getElementById('paynotice').innerText")
    check('según calendario · 47 h' in pn_txt and 'según calendario · 48 h' in pn_txt, f'v147 notice labels: {pn_txt}')
    check(not pg.errors, f'v147 errors: {pg.errors}')

# ============ 4) English labels & no-token safety (no popup / no fetch) ============
CALLS.clear()
with app(ROOT, lang='en', state=make_state(), now='2026-12-20T16:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
         init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
    pg.route('https://www.googleapis.com/calendar/**', cal_handler)
    pg.wait_for_timeout(400)
    check(len(CALLS) == 0, 'no calendar fetch without active session token')
    E = pg.evaluate
    # Fallback in English when calendar cache is empty
    ef = E("_v197.estPay('yw','2026-12-24')")
    check(ef['src'] == 'last' and 'estimated: last check' in ef['label'], f'EN fallback label: {ef}')
    # Now seed token and refresh to verify EN calendar & incomplete labels
    E("()=>sessionStorage.setItem('finanzas-cal-tok',JSON.stringify({token:'fake-cal-token',exp:Date.now()+3600e3}))")
    E("()=>window._v197.autoRefresh(true)")
    pg.wait_for_timeout(700)
    ec = E("_v197.estPay('yw','2026-12-24')")
    check('from calendar · 47 h' in ec['label'], f'EN cal label: {ec}')
    ep = E("_v197.estPay('yw','2027-01-14')")
    check('from calendar + last scheduled week repeated · 39.5 h' in ep['label'], f'EN partial label (v207): {ep}')
    check(not pg.errors, f'EN errors: {pg.errors}')

print('test_v197 OK', ok)
print(sh1)
print(sh2)
