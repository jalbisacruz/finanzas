"""v190 (DATOS DE EJEMPLO): el beneficiario de Envíos a familia se guarda al
editar una compra (también si es mixta) o un gasto suelto, y es obligatorio
si hay algún ítem de esa categoría.
python3 tests/test_v190.py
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

S=copy.deepcopy(FIX)
S['cur']='2026-11'
S['recipients']=['Mamá','Abuela']
S['cats']=list(dict.fromkeys((S.get('cats') or [])+['💸 Envíos a familia','🛒 Comida/Supermercado','📦 Otros']))
octm=copy.deepcopy(S['months']['2026-10'])
S['months']['2026-11']={
    'income':[{'id':'i1','name':'Débito','amount':900,'role':'debit'}],
    'cards':copy.deepcopy(octm.get('cards') or [{'id':'c1','name':'BOA','amount':0}]),
    'bills':[],
    'personal':[
        {'id':'g1','date':'2026-11-30','amount':26.19,'cat':'💸 Envíos a familia','desc':'Extensión de prueba','method':'deb','store':'Tienda Demo'},
        {'id':'g2','date':'2026-11-28','amount':12.00,'cat':'📦 Otros','desc':'Cable de prueba','method':'deb','store':'Tienda Demo'}
    ],
    'purchases':[
        {'id':'p-mix','store':'Tienda Demo','date':'2026-11-29','total':19.11,'mode':'fam',
         'who':['Yo','Tony','Carlos'],'shares':{'Tony':1.94,'Carlos':0,'Yo':17.17},'method':'card:BOA',
         'tax':1.01,'cat':'🛒 Comida/Supermercado',
         'list':[
            {'a':4.54,'n':'Ítem envío A','c':'💸 Envíos a familia','own':['Yo']},
            {'a':3.68,'n':'Ítem compartido','own':['Yo','Tony']},
            {'a':9.88,'n':'Ítem envío B','c':'💸 Envíos a familia','own':['Yo']}
         ]},
        {'id':'p-ok','store':'Tienda Demo','date':'2026-11-21','total':23.50,'mode':'fam',
         'who':['Yo','Tony','Carlos'],'shares':{'Tony':0,'Carlos':0,'Yo':23.50},'method':'card:BOA',
         'cat':'💸 Envíos a familia',
         'list':[
            {'a':14.50,'n':'Anís de prueba','own':['Yo'],'para':'Mamá'},
            {'a':9.00,'n':'Pasas de prueba','own':['Yo'],'para':'Mamá'}
         ]}
    ],
    'events':[],'tonyPaid':0,'carlosPaid':0,'tonyBase':0,'carlosBase':0
}

with app(ROOT,now='2026-12-01T10:00:00',state=S,new_look=True,expand=False) as pg:
    E=pg.evaluate
    pg.wait_for_timeout(500)
    ver=E('CODE_V');check(ver and int(str(ver).lstrip('v') or 0)>=190,'CODE_V '+str(ver))

    # 1) no se puede guardar una compra mixta si un ítem de envío no tiene beneficiario
    E("editP('p-mix')")
    pg.wait_for_timeout(300)
    npara=E("document.querySelectorAll('#dlg select[data-para]').length")
    check(npara==2,'Para fields on mixed receipt: '+str(npara))
    before=E("JSON.stringify(S.months['2026-11'].purchases.find(x=>x.id==='p-mix').list)")
    pg.errors.clear()
    E("saveP()")
    pg.wait_for_timeout(200)
    dlg_open=E("!!(typeof dlg==='function'&&dlg()&&dlg().open)")
    after=E("JSON.stringify(S.months['2026-11'].purchases.find(x=>x.id==='p-mix').list)")
    check(dlg_open,'save without beneficiary should keep the dialog open')
    check(after==before,'list must not change when validation fails')
    check(any('beneficiario' in str(x).lower() or 'beneficiary' in str(x).lower() for x in pg.errors),'expected alert, got '+str(pg.errors))

    # 2) al elegir beneficiario en los ítems de envío (los otros no lo piden), sí se guarda
    E("""()=>{const ss=[...document.querySelectorAll('#dlg select[data-para]')];
         ss.forEach(s=>{s.value='Mamá';s.dispatchEvent(new Event('change',{bubbles:true}))})}""")
    pg.wait_for_timeout(150)
    mark(pg)
    E("document.querySelector('#dlg .itpara')&&document.querySelector('#dlg .itpara').scrollIntoView({block:'center'})")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SH,'v190-compra-mixta-para.png'))
    E("saveP()")
    pg.wait_for_timeout(300)
    p=E("S.months['2026-11'].purchases.find(x=>x.id==='p-mix')")
    rem=[it for it in p['list'] if (it.get('c') or p.get('cat') or '').find('Envíos')>=0]
    other=[it for it in p['list'] if (it.get('c') or p.get('cat') or '').find('Envíos')<0]
    check(len(rem)==2 and all(it.get('para')=='Mamá' for it in rem),'para not saved on remittance items: '+str(p['list']))
    check(all(not it.get('para') for it in other),'non-remittance item should not require para: '+str(other))

    # 3) una compra que ya tenía beneficiario lo conserva al editar otra cosa (la nota)
    E("editP('p-ok')")
    pg.wait_for_timeout(250)
    E("""()=>{const inp=document.querySelector('#itbox input[data-k="n"]');
         if(inp){inp.value='Anís de prueba (editado)';inp.dispatchEvent(new Event('input',{bubbles:true}))}}""")
    E("saveP()")
    pg.wait_for_timeout(250)
    p2=E("S.months['2026-11'].purchases.find(x=>x.id==='p-ok')")
    check(all(it.get('para')=='Mamá' for it in p2['list']),'existing para was dropped: '+str(p2['list']))
    check(any('editado' in (it.get('n') or '') for it in p2['list']),'note edit did not save')

    # 4) gasto suelto en Envíos sin destinatario: el campo aparece y se guarda
    E("mvEdit('g1')")
    pg.wait_for_timeout(300)
    vis=E("""()=>{const w=document.getElementById('mvrecw'),s=document.getElementById('mvrec');
         return {has:!!s, hidden:!!(w&&w.hidden), opts:[...s?s.options:[]].map(o=>o.value)}}""")
    check(vis.get('has') and not vis.get('hidden'),'beneficiary field missing on remittance expense: '+str(vis))
    E("""()=>{const s=document.getElementById('mvrec');s.value='Abuela';s.dispatchEvent(new Event('change',{bubbles:true}))}""")
    mark(pg)
    pg.screenshot(path=os.path.join(SH,'v190-gasto-beneficiario.png'))
    E("mvSave('g1')")
    pg.wait_for_timeout(250)
    g=E("S.months['2026-11'].personal.find(x=>x.id==='g1')")
    check(g.get('recipient')=='Abuela','personal recipient not saved: '+str(g))

    # 5) al pasar un gasto de Otra categoría a Envíos, hay que poner beneficiario
    E("mvEdit('g2')")
    pg.wait_for_timeout(250)
    hidden=E("!!(document.getElementById('mvrecw')&&document.getElementById('mvrecw').hidden)")
    check(hidden,'beneficiary field should be hidden when category is not remittance')
    E("""()=>{const s=document.getElementById('mvc');s.value='💸 Envíos a familia';s.dispatchEvent(new Event('change',{bubbles:true}))}""")
    pg.wait_for_timeout(100)
    shown=E("!!(document.getElementById('mvrecw')&&!document.getElementById('mvrecw').hidden)")
    check(shown,'beneficiary field should appear after switching to remittance')
    pg.errors.clear()
    E("mvSave('g2')")
    pg.wait_for_timeout(200)
    g2=E("S.months['2026-11'].personal.find(x=>x.id==='g2')")
    check(g2.get('cat')=='📦 Otros' and not g2.get('recipient'),'category must not change without beneficiary: '+str(g2))
    check(any('beneficiario' in str(x).lower() or 'beneficiary' in str(x).lower() for x in pg.errors),'expected beneficiary alert on mvSave')
    E("""()=>{const s=document.getElementById('mvc');s.value='💸 Envíos a familia';s.dispatchEvent(new Event('change',{bubbles:true}));
         const r=document.getElementById('mvrec');r.value='Mamá';r.dispatchEvent(new Event('change',{bubbles:true}))}""")
    E("mvSave('g2')")
    pg.wait_for_timeout(250)
    g2=E("S.months['2026-11'].personal.find(x=>x.id==='g2')")
    check(g2.get('cat') and 'Envíos' in g2['cat'] and g2.get('recipient')=='Mamá','switch+recipient not saved: '+str(g2))

    # 6) el gasto suelto sin destinatario entra en el historial de remesas como «Sin destinatario» hasta que se asigne
    #    (g1 ya tiene Abuela; comprobamos xHist / xLines con un id auxiliar)
    rows=E("""()=>{const h=typeof xHist==='function'?xHist('2026-11'):[];
         return h.filter(x=>x.id==='g1'||x.id==='p-mix'||x.id==='p-ok').map(x=>({id:x.id,lines:x.lines}))}""")
    by={r['id']:r['lines'] for r in rows}
    check(by.get('g1') and any(l.get('n')=='Abuela' for l in by['g1']),'g1 missing from remittance history: '+str(rows))
    check(by.get('p-mix') and all(l.get('n')=='Mamá' for l in by['p-mix']),'mixed purchase lines in report: '+str(by.get('p-mix')))

print('OK',ok)
