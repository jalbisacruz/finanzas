"""v186 (DATOS DE EJEMPLO): la tasa de cambio solo se pide en «Envíos a familia».
En Donaciones se guarda con total USD, beneficiario (Tony) y fecha; ✅ Cuadra sigue valiendo.
python3 tests/test_v186.py
"""
import copy,os
from harness import app,HERE,FIX
ROOT=os.path.dirname(HERE);SH=os.path.join(ROOT,'shots');os.makedirs(SH,exist_ok=True)
ok=0
def check(c,m):
    global ok
    if not c: raise AssertionError(m)
    ok+=1
def mark(pg,host=None):
    pg.evaluate("""(host)=>{document.querySelectorAll('#demoW').forEach(x=>x.remove());const w=document.createElement('div');w.id='demoW';w.textContent='DATOS DE EJEMPLO';
      w.style.cssText='position:fixed;top:42%;left:0;right:0;text-align:center;font:700 28px/1.1 system-ui,sans-serif;color:rgba(185,28,28,.45);transform:rotate(-18deg);pointer-events:none;z-index:2147483647';
      (document.getElementById(host||'')||document.getElementById('dlg')||document.body).append(w)}""",host)
FAKE=open(os.path.join(HERE,'fakefb.js')).read()
R={'**/firebase-config.js':"window.FB_CONFIG={projectId:'test'};",'https://www.gstatic.com/firebasejs/**':FAKE}
Ro=dict(R);Ro['**/v186.js']='/* antes */'
PHONE=dict(now='2026-12-03T10:00:00',new_look=True,width=390,height=900,expand=False)

def st():
    S=copy.deepcopy(FIX);S['cur']='2026-12'
    octm=S['months']['2026-10']
    S['months']['2026-12']=copy.deepcopy(octm)
    S['months']['2026-12']['income']=[{'id':'i1','name':'Débito','amount':1844.04,'role':'debit'}]
    S['months']['2026-12']['personal']=[];S['months']['2026-12']['purchases']=[]
    S['xRate']=320
    return S

def open_xfer(pg):
    pg.evaluate("()=>{tab='ini';render();if(typeof donCatEnsure==='function')donCatEnsure();xferDlg()}")
    pg.wait_for_timeout(250)

def rate_visible(pg):
    return pg.evaluate("""()=>{const w=document.getElementById('xrtw');if(!w)return false;
      const st=getComputedStyle(w);return !w.hidden && st.display!=='none' && st.visibility!=='hidden'}""")

# ---------- ANTES: la ventana abre en Envíos a familia y pide la tasa ----------
with app(ROOT,state=st(),routes=Ro,**PHONE) as pg:
    open_xfer(pg)
    check(pg.evaluate("document.getElementById('xc').value")=='💸 Envíos a familia','ANTES abre en Envíos a familia')
    check(rate_visible(pg),'ANTES se ve la tasa')
    pg.evaluate("dlg().close()")

# ---------- DESPUÉS: abre sin tasa (Donaciones); Tony está en la lista ----------
with app(ROOT,state=st(),routes=R,**PHONE) as pg:
    E=pg.evaluate
    open_xfer(pg)
    check(E('CODE_V')>='v186','CODE_V')
    check(E("document.getElementById('xc').value")=='🙌 Donaciones','abre en Donaciones, no en remesas: '+str(E("document.getElementById('xc').value")))
    check(not rate_visible(pg),'sin campo de tasa en Donaciones')
    check('Tasa de cambio' not in pg.inner_text('#dlg') and 'CUP por USD' not in pg.inner_text('#dlg'),'el texto de la tasa no sale: '+pg.inner_text('#dlg')[:400])
    opts=E("[...document.querySelectorAll('#xbl .xbn option')].map(o=>o.value)")
    check('Tony' in opts and 'Carlos' in opts,'Tony y Carlos salen como beneficiarios: '+str(opts))
    pg.fill('#xa','40')
    pg.locator('#xbl .xbrow').nth(0).locator('select').select_option('Tony')
    pg.locator('#xbl .xbrow').nth(0).locator('.xba').fill('40')
    pg.wait_for_timeout(80)
    check('Cuadra' in pg.inner_text('#xbal'),'Cuadra en USD: '+pg.inner_text('#xbal'))
    # no cuadra
    pg.locator('#xbl .xbrow').nth(0).locator('.xba').fill('30')
    pg.wait_for_timeout(80)
    check('Falta' in pg.inner_text('#xbal') and '$10.00' in pg.inner_text('#xbal'),'Falta $10: '+pg.inner_text('#xbal'))
    pg.errors.clear();pg.click('#xsave');pg.wait_for_timeout(120)
    check(any('cuadran' in e or 'match' in e for e in pg.errors),'no guarda si no cuadra')
    # sí cuadra, sin tasa
    pg.locator('#xbl .xbrow').nth(0).locator('.xba').fill('40')
    pg.fill('#xf','2026-12-03');pg.fill('#xn','Para Tony')
    pg.wait_for_timeout(80)
    check('Cuadra' in pg.inner_text('#xbal'),'cuadra otra vez')
    mark(pg,'dlg');pg.locator('#dlg').screenshot(path=os.path.join(SH,'v186-donaciones-sin-tasa-phone.png'))
    d0=E("debAvail()");pg.errors.clear();pg.click('#xsave');pg.wait_for_timeout(200)
    ev=E("S.months['2026-12'].personal[0]")
    check(ev and ev.get('cat')=='🙌 Donaciones' and ev.get('xfer') and ev.get('amount')==40 and ev.get('benef')==[{'n':'Tony','a':40}] and ev.get('date')=='2026-12-03','guardó Donaciones a Tony: '+str(ev))
    check('rate' not in ev and not (ev.get('benef') and 'cup' in ev['benef'][0]),'no guarda tasa ni CUP: '+str(ev))
    check(abs(E("debAvail()")-(d0-40))<0.01,'sale del débito')
    check(E("S.xLastCat")=='🙌 Donaciones','recuerda Donaciones')
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

    # ---------- Envíos a familia: sí pide la tasa ----------
    open_xfer(pg)
    check(E("document.getElementById('xc').value")=='🙌 Donaciones','sigue en la última (Donaciones)')
    check(not rate_visible(pg),'sigue sin tasa')
    pg.select_option('#xc','💸 Envíos a familia');pg.wait_for_timeout(120)
    check(rate_visible(pg),'al elegir Envíos a familia aparece la tasa')
    check('Tasa de cambio' in pg.inner_text('#dlg') or 'CUP por USD' in pg.inner_text('#dlg'),'rótulo de tasa')
    opts=E("[...document.querySelectorAll('#xbl .xbn option')].map(o=>o.value)")
    check('Mamá' in opts,'en remesas sigue Mamá (Tony puede aparecer si ya se usó como beneficiario): '+str(opts))
    pg.fill('#xa','50');pg.fill('#xrt','')  # vaciar tasa
    pg.locator('#xbl .xbrow').nth(0).locator('select').select_option('Mamá')
    pg.locator('#xbl .xbrow').nth(0).locator('.xba').fill('16000')
    pg.errors.clear();pg.click('#xsave');pg.wait_for_timeout(120)
    check(any('tasa' in e.lower() or 'rate' in e.lower() or 'cambio' in e.lower() for e in pg.errors),'sin tasa no guarda en remesas: '+str(pg.errors))
    pg.fill('#xrt','320')
    pg.wait_for_timeout(80)
    check('Cuadra' in pg.inner_text('#xbal') or '96,000' in pg.inner_text('#dlg') or '96000' in pg.inner_text('#dlg').replace(',',''),'CUP cuadra o total visible: '+pg.inner_text('#dlg')[:500])
    # 50 * 320 = 16000
    if 'Cuadra' not in pg.inner_text('#xbal'):
        pg.locator('#xbl .xbrow').nth(0).locator('.xba').fill('16000');pg.wait_for_timeout(80)
    check('Cuadra' in pg.inner_text('#xbal'),'Cuadra en CUP: '+pg.inner_text('#xbal'))
    mark(pg,'dlg');pg.locator('#dlg').screenshot(path=os.path.join(SH,'v186-envios-familia-con-tasa-phone.png'))
    pg.fill('#xf','2026-12-03');pg.errors.clear();pg.click('#xsave');pg.wait_for_timeout(200)
    ev=E("S.months['2026-12'].personal[0]")
    check(ev and ev.get('cat')=='💸 Envíos a familia' and ev.get('rate')==320 and ev.get('amount')==50 and ev.get('benef')==[{'n':'Mamá','cup':16000,'a':50}],'remesa con tasa: '+str(ev))
    check(E("S.xLastCat")=='💸 Envíos a familia','recuerda remesas')
    check(not [e for e in pg.errors if not str(e).startswith('DIALOG')],pg.errors)

print('test_v186 OK',ok)
print(os.path.join(SH,'v186-donaciones-sin-tasa-phone.png'))
print(os.path.join(SH,'v186-envios-familia-con-tasa-phone.png'))
