"""v200 (DATOS DE EJEMPLO): sesión de Google — «Conectando…» mientras se restaura, «Sin sesión» tocable,
login_hint con el último correo, y avisos del escáner de recibos con Iniciar sesión / Cerrar.
Usa el Firebase falso de tests/fakefb.js (sin nube real). python3 tests/test_v200.py
"""
import os, re, copy
from harness import app, FIX, HERE

ROOT = os.path.dirname(HERE)
SH = os.path.join(ROOT, 'shots')
os.makedirs(SH, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fakefb.js')).read()
ROUTES = {'**/firebase-config.js': "window.FB_CONFIG={projectId:'test'};", 'https://www.gstatic.com/firebasejs/**': FAKE}
ok = 0

def check(c, m):
    global ok
    if not c:
        raise AssertionError(m)
    ok += 1

def fake_state():
    st = copy.deepcopy(FIX)
    return st

ST = fake_state()
BADGE = "()=>{const e=document.getElementById('syncst');return e?{t:e.textContent.trim(),role:e.getAttribute('role'),cls:e.classList.contains('v200signin'),cur:getComputedStyle(e).cursor}:null}"
DLG = "()=>{const d=document.getElementById('dlg');return {open:d.open,txt:d.innerText,btns:[...d.querySelectorAll('button')].map(b=>b.textContent.trim()),connecting:!!d.querySelector('#v200connecting'),ready:!!d.querySelector('#v200pick')}}"
PICK = "()=>{window.__picked=0;window.__pickSync=null;const o=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){window.__picked++;window.__pickSync=window.__inScan===true}else o.call(this)}}"
def scan_call():
    return "()=>{window.__inScan=true;scanReceipt();window.__inScan=false}"

def run(init='', lang='es', **kw):
    return app(ROOT, state=ST, lang=lang, width=390, height=900, new_look=True, expand=False, init=init, routes=ROUTES, **kw)

# ============ 1) versión ============
with run() as pg:
    E = pg.evaluate
    check(E('CODE_V') >= 'v200', 'CODE_V >= v200')
    html = pg.content()
    check('v200.js?v=200' in html and html.index('v199.js') < html.index('v200.js'), 'index carga v200.js después de v199.js')
    sw = open(os.path.join(ROOT, 'sw.js')).read()
    check(int(re.search(r"const C='finanzas-v(\d+)'", sw).group(1)) >= 200 and "'./v200.js'" in sw, 'sw.js v200')

# ============ 2) restaurando: «Conectando…», luego sesión restaurada ============
with run("window.__authDelay=2500;") as pg:
    E = pg.evaluate
    pg.wait_for_timeout(300)
    b = E(BADGE)
    check(b and b['t'] == '☁️ Conectando…', f'mientras restaura: {b}')
    check(not E('fbAuthSettled()'), 'aún no settled')
    check(b['role'] is None, 'Conectando no es botón')
    # escáner mientras restaura: aviso tranquilo, no el error de sesión
    E(PICK); E(scan_call()); pg.wait_for_timeout(100)
    d = E(DLG)
    check(d['open'] and d['connecting'] and 'Conectando con Google' in d['txt'], f'aviso conectando: {d}')
    check('inicia sesión' not in d['txt'], 'sin error falso de sesión')
    check(E('__picked') == 0, 'no abre selector mientras restaura')
    pg.wait_for_timeout(3200)
    check(E('fbAuthSettled()'), 'settled tras restaurar')
    d = E(DLG)
    check(d['open'] and d['ready'] and '📷 Elegir foto o PDF' in d['btns'] and 'Cerrar' in d['btns'], f'pasa a Elegir foto: {d}')
    b = E(BADGE)
    check(b['t'] == '☁️ Sincronizado' or 'Sincroniz' in b['t'] or b['t'].startswith('⏳'), f'badge con sesión: {b}')
    check(b['role'] is None, 'con sesión el badge no es botón')
    check(E("localStorage.getItem('finanzas-last-email')") == 'test@example.com', 'guarda el último correo')
    # el botón Elegir foto abre el selector dentro del toque
    pg.click('#v200pick'); pg.wait_for_timeout(100)
    check(E('__picked') == 1, 'Elegir foto abre el selector')
    check(not E("document.getElementById('dlg').open"), 'el aviso se cierra al elegir')
    check(not pg.errors, f'errores: {pg.errors}')

# ============ 3) restaurando y termina sin sesión: pasa al aviso de iniciar sesión ============
with run("window.__authDelay=2000;window.__authOut=true;") as pg:
    E = pg.evaluate
    pg.wait_for_timeout(300)
    b = E(BADGE)
    check(b and b['t'] == '☁️ Conectando…', f'conectando antes de saber: {b}')
    E(scan_call()); pg.wait_for_timeout(100)
    d = E(DLG)
    check(d['connecting'], f'conectando en escáner: {d}')
    pg.wait_for_timeout(2600)
    d = E(DLG)
    check(d['open'] and not d['connecting'] and 'Iniciar sesión con Google' in d['btns'], f'pasa a iniciar sesión: {d}')
    b = E(BADGE)
    check(b['t'] == '☁️ Sin sesión' and b['role'] == 'button' and b['cls'] and b['cur'] == 'pointer', f'badge sin sesión tocable: {b}')
    check(not pg.errors, f'errores: {pg.errors}')

# ============ 4) cerrar el aviso «Conectando…» no lo vuelve a abrir ============
with run("window.__authHold=true;window.__authOut=true;") as pg:
    E = pg.evaluate
    pg.wait_for_timeout(200)
    E(scan_call()); pg.wait_for_timeout(100)
    check(E(DLG)['connecting'], 'conectando')
    pg.click('#v200close'); E("__authRelease()"); pg.wait_for_timeout(300)
    check(not E("document.getElementById('dlg').open"), 'cerrado por el usuario y no reabre')
    check(not pg.errors, f'errores: {pg.errors}')

# ============ 5) sin sesión ya settled: aviso mejorado, badge de un toque, login_hint ============
with run("window.__authOut=true;") as pg:
    E = pg.evaluate
    pg.wait_for_timeout(600)
    b = E(BADGE)
    check(b['t'] == '☁️ Sin sesión' and b['role'] == 'button' and b['cur'] == 'pointer', f'badge: {b}')
    E("()=>{tab='ini';render()}") ; pg.wait_for_timeout(100)
    b = E(BADGE)
    check(b and b['role'] == 'button', f'sigue tocable tras render: {b}')
    E(scan_call()); pg.wait_for_timeout(100)
    d = E(DLG)
    check(d['open'] and '(Configuración › Nube)' in d['txt'] and '☰' not in d['txt'], f'texto nuevo: {d}')
    for x in ['Iniciar sesión con Google', 'Anotar a mano', 'Cerrar']:
        check(x in d['btns'], f'botón {x}: {d["btns"]}')
    check('Probar otra foto' not in d['btns'], 'sin «Probar otra foto» en el aviso de sesión')
    pg.click('#v200close'); pg.wait_for_timeout(100)
    check(not E("document.getElementById('dlg').open"), 'Cerrar cierra el aviso')
    # sin correo guardado: prompt select_account
    E("()=>{window.__gpParams=null}"); pg.click('#syncst'); pg.wait_for_timeout(200)
    check(E('__signInCalls') == 1, 'tocar el badge inicia sesión')
    check(E('__gpParams') == {'prompt': 'select_account'}, f'sin correo guardado: {E("__gpParams")}')
    # con correo guardado: login_hint
    E("()=>{localStorage.setItem('finanzas-last-email','joe.ejemplo@example.com');window.__gpParams=null}")
    pg.click('#syncst'); pg.wait_for_timeout(200)
    check(E('__signInCalls') == 2 and E('__gpParams') == {'login_hint': 'joe.ejemplo@example.com'}, f'login_hint: {E("__gpParams")}')
    # iniciar sesión desde el aviso del escáner
    E("()=>{window.__signInOk=true}"); E(scan_call()); pg.wait_for_timeout(100)
    pg.click('#v200gsign'); pg.wait_for_timeout(800)
    d = E(DLG)
    check(d['open'] and d['ready'], f'tras iniciar sesión ofrece elegir foto: {d}')
    b = E(BADGE)
    check(b['role'] is None and b['t'] != '☁️ Sin sesión', f'badge tras sesión: {b}')
    check(E("localStorage.getItem('finanzas-last-email')") == 'test@example.com', 'correo guardado al iniciar sesión')
    check(not pg.errors, f'errores: {pg.errors}')

# ============ 6) con sesión: selector sincrónico; otros errores con Cerrar ============
with run() as pg:
    E = pg.evaluate
    pg.wait_for_timeout(800)
    check(E('fbUser()'), 'con sesión')
    E(PICK); E(scan_call())
    check(E('__picked') == 1 and E('__pickSync') is True, 'selector abierto sincrónicamente en el mismo toque')
    check(not E("document.getElementById('dlg').open"), 'sin aviso con sesión')
    E("()=>scanFail(scanErr({message:'network'}))"); pg.wait_for_timeout(100)
    d = E(DLG)
    for x in ['Anotar a mano', 'Probar otra foto', 'Cerrar']:
        check(x in d['btns'], f'error normal tiene {x}: {d["btns"]}')
    pg.click('#v200close'); pg.wait_for_timeout(100)
    check(not E("document.getElementById('dlg').open"), 'Cerrar cierra error normal')
    # error de sesión lanzado por fbScan
    E("()=>scanFail(scanErr({code:'signin',message:'signin'}))"); pg.wait_for_timeout(100)
    d = E(DLG)
    check('Iniciar sesión con Google' in d['btns'] and 'Cerrar' in d['btns'] and '☰' not in d['txt'], f'scanFail signin: {d}')
    check(not pg.errors, f'errores: {pg.errors}')

# ============ 7) inglés ============
with run("window.__authOut=true;", lang='en') as pg:
    E = pg.evaluate
    pg.wait_for_timeout(600)
    b = E(BADGE)
    check(b['t'] == '☁️ Not signed in', f'inglés badge: {b}')
    E(scan_call()); pg.wait_for_timeout(100)
    d = E(DLG)
    check('(Settings › Cloud)' in d['txt'] and '☰' not in d['txt'], f'inglés texto: {d}')
    check('Sign in with Google' in d['btns'] and 'Close' in d['btns'] and 'Enter by hand' in d['btns'], f'inglés botones: {d["btns"]}')
    check(not pg.errors, f'errores en: {pg.errors}')

with run("window.__authHold=true;", lang='en') as pg:
    E = pg.evaluate
    pg.wait_for_timeout(400)
    check(E(BADGE)['t'] == '☁️ Connecting…', f'inglés conectando: {E(BADGE)}')
    check(not pg.errors, f'errores en: {pg.errors}')

# ============ 8) sin nube configurada (como antes): aviso de sesión, sin errores ============
with app(ROOT, state=ST, width=390, height=900, new_look=True, expand=False) as pg:
    E = pg.evaluate
    E(scan_call()); pg.wait_for_timeout(100)
    d = E(DLG)
    check(d['open'] and not d['connecting'] and 'Iniciar sesión con Google' in d['btns'] and 'Cerrar' in d['btns'], f'sin nube: {d}')
    check(not pg.errors, f'errores: {pg.errors}')

print('test_v200 OK', ok)
