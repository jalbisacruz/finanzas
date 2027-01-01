"""v207 (DATOS DE EJEMPLO): si el calendario no tiene completo el período de un cheque, los días que faltan se
rellenan repitiendo la última semana programada de ese trabajo (en vez del último cheque/depósito).
Cubre YoWash y Walmart: calendario parcial → semana repetida; sin calendario → respaldo anterior;
calendario completo, depósito real y monto puesto a mano → sin cambios.
python3 tests/test_v207.py
"""
import os, copy, ast, datetime as dt
from harness import app, FIX, HERE

ROOT = os.path.dirname(HERE)
FAKE = open(os.path.join(HERE, 'fakefb.js')).read()
RT = {'**/firebase-config.js': "window.FB_CONFIG={projectId:'test'};", 'https://www.gstatic.com/firebasejs/**': FAKE}
ok = 0

def check(c, m):
    global ok
    if not c:
        raise AssertionError(m)
    ok += 1

def near(a, b, m, eps=0.011):
    check(abs(a - b) <= eps, f'{m}: {a} vs {b}')

_i = 0
def shift(day, a, b, job):
    global _i
    _i += 1
    hm = lambda t: t[0] * 60 + t[1]
    return {'id': f's{_i}', 'job': job, 'day': day, 's': hm(a), 'e': hm(b), 'st': 'confirmado',
            't': 'Walmart (Front End Checkout)' if job == 'wm' else 'YoWash (turno PM)'}

def cache(items, ranges=(('2026-11-01', '2027-03-01'),)):
    return {'items': items, 'at': 1, 'ranges': [list(r) for r in ranges], 'hv': 198}

# ---- Horario de ejemplo (como la pantalla de Joe, Plan del mes enero 2027) ----
# YoWash (semana jue–mié), última semana programada completa: jue 7 – lun 11 ene = 39.5 h (mar/mié libres)
YW_LAST = [('2027-01-07', (15, 0), (22, 30)), ('2027-01-08', (14, 30), (22, 30)), ('2027-01-09', (15, 0), (22, 30)),
           ('2027-01-10', (13, 30), (22, 30)), ('2027-01-11', (15, 0), (22, 30))]
# Walmart (semana sáb–vie): semana sáb 9 – vie 15 ene programada; sáb 16 – vie 22 todavía no.
WM_LAST = [('2027-01-11', (6, 0), (14, 30)), ('2027-01-12', (6, 0), (12, 0)),   # 7.5 h y 6.0 h → 5.0 h pagadas
           ('2027-01-13', (6, 0), (11, 30)), ('2027-01-15', (6, 0), (14, 30))]  # 5.5 h y 7.5 h → 25.5 h
WM_NEXT = [('2027-01-18', (6, 0), (14, 30)), ('2027-01-19', (6, 0), (14, 30)), ('2027-01-20', (6, 0), (14, 30))]  # 22.5 h

def items(yw_extra=(), wm=()):
    L = [shift(d, a, b, 'yw') for d, a, b in list(YW_LAST) + list(yw_extra)]
    L += [shift(d, a, b, 'wm') for d, a, b in wm]
    return L

# Estado de ejemplo tomado de la prueba v197 (solo datos ficticios), llevado a enero 2027.
ns = {'copy': copy, 'FIX': FIX}
tree = ast.parse(open(os.path.join(HERE, 'test_v197.py')).read())
tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'make_state']
exec(compile(tree, 'test_v197.py', 'exec'), ns)

def state():
    S = ns['make_state']()
    S['cur'] = '2027-01'
    S['months']['2027-01'] = copy.deepcopy(S['months']['2026-12'])
    S['months']['2027-01']['events'] = []
    S['checks'] = [
        {'id': 'c1', 'amount': 700.00, 'date': '2026-12-17', 'status': 'deposited', 'depositedOn': '2026-12-17'},
        {'id': 'c2', 'amount': 743.41, 'date': '2026-12-24', 'status': 'deposited', 'depositedOn': '2026-12-24'},
        {'id': 'cp', 'amount': 0, 'amtPending': True, 'date': '2027-01-07', 'status': 'pending'},
    ]
    S['wm'] = {'paid': {'2026-12-03': 700.00, '2026-12-17': 812.46}, 'chk': {}, 'est': 800.00, 'weeks': {}}
    S['calPay'] = {'m177': 1, 'wmSavePct': 0}
    return S

YW_395 = round(39.5 * 17 * (1 - 0.1437), 2)          # 575.01
def wm_bank(h1, h2, ep=0):
    g = lambda h: round(min(h, 40) * 15 + max(0, h - 40) * 22.5, 2)
    gr = round(g(h1) + g(h2), 2)
    return round(round(gr - round(gr * 0.1086, 2) - 4.62, 2) - ep, 2)

def run(st, cal, fn, lang='es'):
    with app(ROOT, state=st, lang=lang, now='2026-12-31T12:00:00', width=390, height=900, new_look=True, expand=False, routes=RT,
             init="localStorage.setItem('finanzas-sync-uid','u1');") as pg:
        if cal is not None:
            pg.evaluate("c=>localStorage.setItem('finanzas-cal-cache',JSON.stringify(c))", cal)
        pg.evaluate("()=>render()")
        pg.wait_for_timeout(200)
        return fn(pg)

def estimates(pg):
    E = pg.evaluate
    return {k: E(f"_v197.estPay('{j}','{d}')") for k, j, d in [
        ('yw21', 'yw', '2027-01-21'), ('yw28', 'yw', '2027-01-28'), ('wm14', 'wm', '2027-01-14'), ('wm28', 'wm', '2027-01-28')]}

# ===== 1) Calendario parcial: YoWash y Walmart del jue 28/1 se completan con la última semana programada =====
# YoWash 28/1 cubre jue 14 – mié 20 ene (nada programado). Walmart 28/1 cubre sáb 9 – vie 22 ene (solo sáb 9 – vie 15).
def t1(pg):
    E = pg.evaluate
    check(E('CODE_V') >= 'v207', 'CODE_V >= v207')  # v208+
    check('v207.js' in pg.content(), 'index.html carga v207.js')
    check("'./v207.js'" in open(os.path.join(ROOT, 'sw.js')).read(), 'sw.js incluye v207.js')
    R = estimates(pg)
    e = R['yw21']
    check(e['src'] == 'cal' and abs(e['h'] - 39.5) < .01, f'yw 21/1 calendario completo sin cambios: {e}')
    near(e['a'], YW_395, 'yw 21/1 = 575.01')
    e = R['yw28']
    check(e['src'] == 'repeat' and abs(e['h'] - 39.5) < .01, f'yw 28/1 semana repetida: {e}')
    near(e['a'], YW_395, 'yw 28/1 ≈ 575.01 (última semana 39.5 h)')
    check(e['label'] == 'según calendario + última semana repetida · 39.5 h', f'yw 28/1 etiqueta: {e["label"]}')
    check(e['repWeek'] == '2027-01-07', f'yw 28/1 repite la semana del 7 ene: {e}')
    e = R['wm28']
    # semana real 25.5 h + semana repetida 25.5 h = 51 h
    check(e['src'] == 'repeat' and abs(e['h'] - 51) < .01 and abs(e['h1'] - 25.5) < .01 and abs(e['h2'] - 25.5) < .01, f'wm 28/1 real + repetida: {e}')
    near(e['a'], wm_bank(25.5, 25.5), 'wm 28/1 monto')
    check(e['label'].startswith('según calendario + última semana repetida · 51 h'), f'wm 28/1 etiqueta: {e["label"]}')
    check(e['repWeek'] == '2027-01-09', f'wm repite semana sáb 9 ene: {e}')
    # Walmart 14/1 cubre sáb 26 dic – vie 8 ene: sin turnos, pero el calendario ya llega más allá (15 ene),
    # así que ese período está cubierto y no se rellena (comportamiento anterior).
    e = R['wm14']
    check(e['src'] != 'repeat', f'wm 14/1 período ya cubierto, sin repetir: {e}')
    # Plan del mes de enero usa los valores nuevos y muestra la etiqueta
    pn = E("(()=>{const P=planNums();return {yw:P.ywLines,wm:P.wmLines,inc:P.inc}})()")
    y28 = [x for x in pn['yw'] if x['d'] == '2027-01-28']
    w28 = [x for x in pn['wm'] if x['d'] == '2027-01-28']
    check(y28 and abs(y28[0]['a'] - YW_395) < .01 and 'última semana repetida' in y28[0]['label'], f'planNums yw 28/1: {pn["yw"]}')
    check(w28 and abs(w28[0]['a'] - wm_bank(25.5, 25.5)) < .01 and 'última semana repetida' in w28[0]['label'], f'planNums wm 28/1: {pn["wm"]}')
    E("()=>{const c=document.getElementById('plancard');if(c&&c.classList.contains('col'))goSec(c.id)}")
    pg.wait_for_timeout(150)
    txt = E("(document.getElementById('plancard')||document.body).innerText")
    check('última semana repetida' in txt, f'Plan del mes muestra la etiqueta nueva: {txt[:1500]}')
    check('última semana repetida' in txt[txt.find('21/01'):], 'la etiqueta nueva está junto a los cheques del 28/01')
    # v192 (Saldo en los próximos cobros) y chkEst leen window._v197.estPay: mismo resultado
    e = E("window._v197.estPay('yw','2027-01-28',{now:'2026-12-31'})")
    check(e['src'] == 'repeat' and abs(e['a'] - YW_395) < .01, f'estPay exportado yw 28/1: {e}')
    near(E("chkEst('2027-01-28')"), YW_395, 'chkEst usa la semana repetida')
    check(not pg.errors, f'errores: {pg.errors}')
    return R
R1 = run(state(), cache(items(wm=WM_LAST)), t1)

# ===== 1b) YoWash parcial con un turno publicado (jue 14 ene) → también semana repetida =====
def t1b(pg):
    e = pg.evaluate("_v197.estPay('yw','2027-01-28')")
    check(e['src'] == 'repeat' and abs(e['a'] - YW_395) < .01, f'yw 28/1 parcial con turno publicado: {e}')
run(state(), cache(items(yw_extra=[('2027-01-14', (15, 0), (22, 30))], wm=WM_LAST)), t1b)

# ===== 2) Sin calendario: respaldo anterior (último cheque / último depósito) =====
def t2(pg):
    R = estimates(pg)
    e = R['yw28']
    check(e['src'] == 'last' and 'último cheque' in e['label'], f'yw sin calendario → último cheque: {e}')
    near(e['a'], 743.41, 'yw sin calendario = último cheque 743.41')
    e = R['wm28']
    check(e['src'] == 'last' and 'último depósito' in e['label'], f'wm sin calendario → último depósito: {e}')
    near(e['a'], 812.46, 'wm sin calendario = último depósito 812.46')
    check(not pg.errors, f'errores: {pg.errors}')
run(state(), None, t2)
run(state(), cache([]), t2)

# ===== 3) Calendario completo: sin cambios =====
def t3(pg):
    R = estimates(pg)
    e = R['yw28']
    check(e['src'] == 'cal' and 'según calendario · 39.5 h' == e['label'], f'yw 28/1 completo sin cambios: {e}')
    near(e['a'], YW_395, 'yw 28/1 completo')
    e = R['wm28']
    check(e['src'] == 'cal' and abs(e['h'] - 48) < .01, f'wm 28/1 completo sin cambios: {e}')
    near(e['a'], wm_bank(25.5, 22.5), 'wm 28/1 completo 25.5 + 22.5 h')
    check(not pg.errors, f'errores: {pg.errors}')
YW_NEXT = [('2027-01-14', (15, 0), (22, 30)), ('2027-01-15', (14, 30), (22, 30)), ('2027-01-16', (15, 0), (22, 30)),
           ('2027-01-17', (13, 30), (22, 30)), ('2027-01-18', (15, 0), (22, 30))]
run(state(), cache(items(yw_extra=YW_NEXT, wm=WM_LAST + WM_NEXT)), t3)

# ===== 4) Depósito real y monto puesto a mano siguen mandando aunque el calendario esté incompleto =====
def t4(pg):
    R = estimates(pg)
    check(R['yw28']['src'] == 'manual' and R['yw28']['a'] == 600, f'yw monto puesto: {R["yw28"]}')
    check(R['wm28']['src'] == 'real' and R['wm28']['a'] == 650, f'wm depositado: {R["wm28"]}')
S4 = state()
S4['checks'].append({'id': 'cm', 'amount': 600.00, 'date': '2027-01-28', 'status': 'pending'})
S4['wm']['paid']['2027-01-28'] = 650.00
run(S4, cache(items(wm=WM_LAST)), t4)

# ===== 5) Inglés =====
def t5(pg):
    e = pg.evaluate("_v197.estPay('yw','2027-01-28')")
    check(e['label'] == 'from calendar + last scheduled week repeated · 39.5 h', f'EN label: {e}')
    e = pg.evaluate("_v197.estPay('wm','2027-01-28')")
    check(e['label'].startswith('from calendar + last scheduled week repeated · 51 h'), f'EN wm label: {e}')
run(state(), cache(items(wm=WM_LAST)), t5, lang='en')

print('test_v207 OK', ok)
print('ejemplo wm 28/1:', R1['wm28']['a'], R1['wm28']['label'], '| yw 28/1:', R1['yw28']['a'], R1['yw28']['label'])
