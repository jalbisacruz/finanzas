"""v199 (DATOS DE EJEMPLO): «🏦 Balance financiero» en Reportes (tarjeta + PDF).
Solo se agrega: las tarjetas y PDF de siempre (Mi resumen, Tony, Carlos) siguen igual.
python3 tests/test_v199.py
"""
import os, re, json, copy, base64, subprocess
from harness import app, FIX, HERE

ROOT = os.path.dirname(HERE)
SH = os.path.join(ROOT, 'shots')
os.makedirs(SH, exist_ok=True)
ok = 0

def check(c, m):
    global ok
    if not c:
        raise AssertionError(m)
    ok += 1

def near(a, b, m, eps=0.011):
    check(abs(a - b) <= eps, f'{m}: {a} vs {b}')

def mon(k, deb, cash, cards, purch=(), pers=(), ev=(), bills=()):
    return {'income': [{'id': 'd' + k, 'name': 'Débito', 'amount': deb, 'role': 'debit'}, {'id': 'e' + k, 'name': 'Efectivo', 'amount': cash}],
            'cards': [{'id': 'c1' + k, 'name': 'Visa Ejemplo', 'amount': cards[0]}, {'id': 'c2' + k, 'name': 'Tarjeta Tienda', 'amount': cards[1]}],
            'bills': list(bills), 'purchases': list(purch), 'personal': list(pers), 'events': list(ev)}

def fake_state():
    st = copy.deepcopy(FIX)
    st['cur'] = '2026-12'
    st['goals'] = [{'id': 'g1', 'name': 'Emergencia', 'target': 1000, 'bal': 250}]
    st['checks'] = []
    st['months'] = {
      '2025-12': mon('2025-12', 500, 0, (100, 0),
                     pers=[{'id': 'p25', 'date': '2025-12-10', 'amount': 200, 'cat': '🏠 Hogar', 'desc': 'Ejemplo', 'method': 'deb'}],
                     ev=[{'id': 'i25', 'type': 'income', 'date': '2025-12-05', 'amount': 1000, 'concept': '💼 Cheque', 'method': 'deb'}]),
      '2026-11': mon('2026-11', 800, 50, (150, 0),
                     purch=[{'id': 's11', 'store': 'Publix', 'date': '2026-11-08', 'total': 150, 'mode': 'fam', 'shares': {'Tony': 60, 'Carlos': 30, 'Yo': 60}, 'method': 'deb'}],
                     pers=[{'id': 'g11', 'date': '2026-11-03', 'amount': 40, 'cat': '⛽ Gasolina', 'desc': 'Ejemplo', 'method': 'deb'}],
                     ev=[{'id': 'c11', 'type': 'check', 'date': '2026-11-05', 'amount': 900},
                         {'id': 'w11', 'type': 'income', 'date': '2026-11-12', 'amount': 600, 'concept': '💼 Cheque', 'method': 'deb'}]),
      '2026-12': mon('2026-12', 1800, 120, (420.5, 60),
                     bills=[{'id': 'b1', 'name': 'Rent House', 'amount': 800, 'fixed': True}, {'id': 'b2', 'name': 'Phone', 'amount': 60, 'fixed': True}],
                     purch=[{'id': 's12', 'store': 'Walmart', 'date': '2026-12-06', 'total': 200, 'mode': 'fam', 'shares': {'Tony': 80, 'Carlos': 40, 'Yo': 80}, 'method': 'deb'},
                            {'id': 's12b', 'store': 'Aldi', 'date': '2026-12-14', 'total': 90, 'mode': 'fam', 'shares': {'Tony': 45, 'Carlos': 15, 'Yo': 30}, 'method': 'deb', 'paidBy': 'Tony'}],
                     pers=[{'id': 'g12', 'date': '2026-12-03', 'amount': 45.5, 'cat': '⛽ Gasolina', 'desc': 'Ejemplo', 'method': 'deb'},
                           {'id': 'r12', 'date': '2026-12-09', 'amount': 32, 'cat': '🍽️ Restaurantes', 'desc': 'Ejemplo', 'method': 'deb'},
                           {'id': 'h12', 'date': '2026-12-11', 'amount': 75, 'cat': '🏠 Hogar', 'desc': 'Ejemplo', 'method': 'card:Visa Ejemplo'}],
                     ev=[{'id': 'c12a', 'type': 'check', 'date': '2026-12-03', 'amount': 1100},
                         {'id': 'c12b', 'type': 'check', 'date': '2026-12-17', 'amount': 1100},
                         {'id': 'w12', 'type': 'income', 'date': '2026-12-10', 'amount': 850, 'concept': '💼 Cheque', 'method': 'deb'},
                         {'id': 't12', 'type': 'income', 'date': '2026-12-12', 'amount': 60, 'concept': '💵 Propinas', 'method': 'deb'},
                         {'id': 'cb12', 'type': 'income', 'date': '2026-12-13', 'amount': 5.5, 'concept': '💳 Reembolso en efectivo', 'method': 'deb', 'card': 'Visa Ejemplo'},
                         {'id': 'cp12', 'type': 'cardpay', 'date': '2026-12-15', 'amount': 300, 'desc': 'Pago Visa Ejemplo', 'cardId': 'c1', 'cardMonth': '2026-12'},
                         {'id': 'td12', 'type': 'todebit', 'date': '2026-12-16', 'amount': 50, 'desc': 'Transferencia a débito (Efectivo)'},
                         {'id': 'tn12', 'type': 'tony', 'date': '2026-12-18', 'amount': 400}]),
      # mes futuro: nunca entra en el acumulado
      '2027-01': mon('2027-01', 1800, 120, (420.5, 60),
                     pers=[{'id': 'f1', 'date': '2027-01-03', 'amount': 999, 'cat': '📦 Otros', 'desc': 'Futuro', 'method': 'deb'}],
                     ev=[{'id': 'f2', 'type': 'income', 'date': '2027-01-02', 'amount': 5000, 'concept': '💼 Cheque', 'method': 'deb'}]),
    }
    return st

def pdf_bytes(pg, kind, k=None):
    b = pg.evaluate("async k=>{const f=await makePDF(k,S.cur);const u=new Uint8Array(await f.arrayBuffer());let s='';for(const x of u)s+=String.fromCharCode(x);return [f.name,btoa(s)]}", kind)
    return b[0], base64.b64decode(b[1])

def text_of(path):
    return subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout

ST = fake_state()
# ============ 1) tarjeta, atajos, cálculos ============
with app(ROOT, state=ST, now='2026-12-26T10:00:00', width=390, height=900, new_look=True, expand=False) as pg:
    E = pg.evaluate
    check(E('CODE_V') >= 'v199', 'CODE_V >= v199')  # v200+: la versión sube con cada versión
    html = pg.content()
    check('v199.js' in html and html.index('v198.js') < html.index('v199.js'), 'index carga v199.js después de v198.js')
    sw = open(os.path.join(ROOT, 'sw.js')).read()
    check(int(re.search(r"const C='finanzas-v(\d+)'", sw).group(1)) >= 199 and "'./v199.js'" in sw, 'sw.js >= v199')  # v200+
    E("()=>{tab='rep';render()}")
    pg.wait_for_timeout(300)
    ids = E("()=>[...document.querySelectorAll('#v>.card')].map(c=>c.id)")
    check(ids[0] == 'v199bal', f'balance arriba de Reportes: {ids}')
    for cid in ['gastocard', 'inccard', 'cmpcard', 'acccard']:
        check(cid in ids, f'tarjeta existente {cid} sigue: {ids}')
    sc = E("()=>[...document.querySelectorAll('#scrow button')].map(b=>b.textContent.trim())")
    check(sc[:3] == ['📄Mi resumen', '📄Tony', '📄Carlos'] and '🏦Balance' in sc, f'atajos: {sc}')
    if int(E("CODE_V").replace('v','')) >= 204:
        check(E("document.getElementById('v199bal').classList.contains('col')"), 'v204: la tarjeta empieza cerrada')
        E("goSec('v199bal')")
    check(not E("document.getElementById('v199bal').classList.contains('col')"), 'la tarjeta se puede abrir')
    heads = E("()=>[1,2,3,4,5].map(n=>!!document.getElementById('v199h'+n))")
    check(all(heads), f'5 bloques: {heads}')
    for tid in ['v199sum', 'v199pos', 'v199inc', 'v199exp', 'v199evo']:
        check(E(f"!!document.getElementById('{tid}')"), f'tabla {tid}')

    # cifras esperadas, calculadas con las mismas funciones de la app
    exp = E("""()=>{const ks=keys().filter(k=>k<=S.cur),y=ks.filter(k=>k.startsWith(S.cur.slice(0,4)));
      const t=a=>a.reduce((s,k)=>({i:s.i+earned(S.months[k]).total,g:s.g+spent(S.months[k]).total}),{i:0,g:0});
      const m=S.months[S.cur],c=calc(L());
      // v208: + lo que Carlos debe de meses anteriores al mes vivo
      const all=keys(),prevC=all.slice(0,-1).reduce((s,k)=>s+Math.max(0,+calc(S.months[k]).carlosDue||0),0);
      return {mI:earned(m).total,mG:spent(m).total,y:t(y),a:t(ks),yk:y,ak:ks,bal:r2(c.bal+prevC),money:r2(c.money+prevC),debt:c.debt,
        shared:spent(m).by['🛒 Comida/Supermercado']||0, inc:earned(m).by}}""")
    check(exp['yk'] == ['2026-11', '2026-12'] and exp['ak'] == ['2025-12', '2026-11', '2026-12'], f'meses ytd/all sin futuros: {exp}')
    near(exp['mI'], 3110, 'ingresos dic = 1100+1100+850+60 (sin cash back)')
    near(exp['shared'], 80, 'compra compartida: solo la parte de Joe; la pagada por Tony no cuenta')
    D = E("()=>_v199.data('ytd')")
    near(D['month']['inc'], exp['mI'], 'mes ingresos'); near(D['month']['exp'], exp['mG'], 'mes gastos')
    near(D['month']['net'], exp['mI'] - exp['mG'], 'mes neto')
    near(D['month']['pct'], (exp['mI'] - exp['mG']) / exp['mI'] * 100, 'mes % ahorrado')
    near(D['cum']['inc'], exp['y']['i'], 'ytd ingresos'); near(D['cum']['exp'], exp['y']['g'], 'ytd gastos'); near(D['cum']['net'], exp['y']['i'] - exp['y']['g'], 'ytd neto')
    near(sum(r['cum'] for r in D['expRows']), D['cum']['exp'], 'gastos por categoría suman el acumulado')
    near(sum(r['cum'] for r in D['incRows']), D['cum']['inc'], 'ingresos por concepto suman el acumulado')
    near(sum(r['month'] for r in D['expRows']), D['month']['exp'], 'gastos por categoría suman el mes')
    check(all('Reembolso' not in r['k'] for r in D['incRows']), 'cash back no es ingreso')
    check([e['k'] for e in D['evo']] == ['2026-11', '2026-12'], 'evolución ytd cronológica')
    near(D['evo'][-1]['cum'], D['cum']['net'], 'último acum. = neto acumulado')
    P = D['pos']
    near(P['hoyBal'], exp['bal'], 'posición sin ahorros = Mi balance')
    near(P['assetsTotal'] - P['savings'], exp['money'], 'activos sin ahorros = A mi favor')
    near(P['liabTotal'], exp['debt'], 'pasivos = Lo que debo')
    near(P['savings'], 250, 'ahorros (metas)')
    near(P['net'], exp['bal'] + 250, 'balance neto real = Mi balance + ahorros')
    check(not any(x['k'] == 'otros' for x in P['assets'] + P['liab']), 'posición desglosada sin línea Otros')
    check(any(x['label'].startswith('💳 Visa Ejemplo') for x in P['liab']), 'cada tarjeta con saldo')

    # pantalla: números del mes y acumulado
    txt = E("document.getElementById('v199sum').innerText")
    fm = lambda n: ('−' if round(n, 2) < 0 else '') + '$' + f'{abs(n):,.2f}'
    check(fm(exp['mI']) in txt and fm(exp['y']['i']) in txt, f'resumen muestra mes y acumulado: {txt}')

    # interruptor Todo
    pg.click('#v199all'); pg.wait_for_timeout(200)
    A = E("()=>_v199.data()")
    check(A['scope'] == 'all', 'scope all')
    near(A['cum']['inc'], exp['a']['i'], 'todo ingresos'); near(A['cum']['exp'], exp['a']['g'], 'todo gastos')
    check(E("document.getElementById('v199all').classList.contains('on')"), 'botón Todo activo')
    check([e['k'] for e in A['evo']] == ['2025-12', '2026-11', '2026-12'], 'evolución todo')
    txt = E("document.getElementById('v199bal').innerText")
    check('Todo el historial' in txt and fm(exp['a']['i']) in txt, 'pantalla Todo actualizada')
    pg.click('#v199ytd'); pg.wait_for_timeout(200)
    check(E("_v199.scope") == 'ytd', 'vuelve a Año')

    # mes abierto anterior: el acumulado corta en ese mes
    E("()=>{S.cur='2026-11';render()}")
    pg.wait_for_timeout(200)
    C = E("()=>_v199.data('all')")
    check(C['months'] == ['2025-12', '2026-11'], f'corte k<=S.cur: {C["months"]}')
    E("()=>{S.cur='2026-12';render()}")

    # ver un mes pasado no cambia la posición actual (mes vivo)
    check(E("()=>_v199.position().liveK") == '2027-01', 'posición = mes vivo')

    # overflow horizontal en 390 px
    check(E("document.documentElement.scrollWidth") <= 390, 'sin desbordamiento horizontal')

    # PDF
    name, data = pdf_bytes(pg, 'balance')
    check(data[:5] == b'%PDF-', 'PDF válido')
    check(name.startswith('Balance-financiero-'), f'nombre PDF: {name}')
    p = '/tmp/v199-test.pdf'; open(p, 'wb').write(data)
    t = text_of(p)
    for h in ['Balance financiero', 'Resumen del mes y acumulado', 'Posición actual', 'Ingresos por concepto', 'Gastos por categoría', 'Evolución mes a mes', 'Balance neto real']:
        check(h in t, f'PDF contiene «{h}»')
    check('DATOS DE EJEMPLO' not in t, 'sin marca de agua en producción')
    D = E("()=>_v199.data('ytd')")
    check(fm(D['cum']['net']).replace('−', '-') in t, 'PDF muestra neto acumulado')
    check(fm(D['pos']['net']).replace('−', '-') in t, 'PDF muestra balance neto real')
    for kind in ['mes', 'tony', 'carlos']:
        n2, d2 = pdf_bytes(pg, kind)
        check(d2[:5] == b'%PDF-', f'PDF {kind} sigue funcionando')
        check('Posición actual' not in subprocess.run(['pdftotext', '-', '-'], input=d2, capture_output=True).stdout.decode(), f'PDF {kind} sin cambios')

    # abrir desde el botón / atajo: misma pestaña nueva que «Mi resumen» (en Chromium de escritorio)
    for sel in ['#v199pdf', '#scrow button:has-text("Balance")']:
        with pg.expect_popup() as pop:
            pg.click(sel)
        pp = pop.value; pp.wait_for_timeout(1500)
        check(not pp.is_closed(), f'PDF se abre desde {sel}')
        pp.close()
    check(not pg.errors, f'errores: {pg.errors}')

# ============ 2) inglés ============
with app(ROOT, state=ST, lang='en', now='2026-12-26T10:00:00', width=390, height=900, new_look=True, expand=False) as pg:
    pg.evaluate("()=>{tab='rep';render();goSec('v199bal')}"); pg.wait_for_timeout(300)
    txt = pg.evaluate("document.getElementById('v199bal').innerText")
    check('Financial statement' in txt and 'assets (what you have)' in txt.lower() and 'Year 2026' in txt, f'inglés: {txt[:200]}')
    check(pg.evaluate("document.documentElement.scrollWidth") <= 390, 'sin desbordamiento en inglés')
    check(not pg.errors, f'errores en: {pg.errors}')


# ============ 3) iPhone: visor de PDF dentro de la app, igual que «Mi resumen» ============
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
with app(ROOT, state=ST, now='2026-12-26T10:00:00', width=390, height=900, new_look=True, expand=False, ctx_opts={'user_agent': UA}) as pg:
    pg.evaluate("()=>{tab='rep';render();goSec('v199bal')}"); pg.wait_for_timeout(300)
    pg.click('#v199pdf'); pg.wait_for_timeout(3000)
    v = pg.evaluate("()=>{const o=document.getElementById('pdfview');return o?[o.dataset.ok,o.querySelector('.pvname').textContent,!!o.querySelector('#pvshare')]:null}")
    check(v and v[0] in ('1', 'iframe') and v[1].startswith('Balance-financiero') and v[2], f'visor iPhone: {v}')
    check(pg.evaluate("document.documentElement.scrollWidth") <= 390, 'sin desbordamiento iPhone')
    check(not pg.errors, f'errores iPhone: {pg.errors}')

print('test_v199 OK', ok)

