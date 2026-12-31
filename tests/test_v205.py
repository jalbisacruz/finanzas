"""v205 (DATOS DE EJEMPLO): estilo bancario en todas las pestañas y diálogos.
python3 tests/test_v205.py [raíz]
"""
import os, sys, copy
HERE0=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE0)
from harness import app, FIX, HERE
ROOT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.dirname(HERE)
ok=0
def check(c,m):
 global ok
 if not c: raise AssertionError(m)
 ok+=1

S=copy.deepcopy(FIX);S['cur']='2026-10'
S['months']['2026-10']['personal'].insert(0,{'id':'single','date':'2026-10-01','amount':5,'cat':'🙌 Donaciones','desc':'Donación de ejemplo','method':'deb','xfer':True,'benef':[{'n':'Persona Demo','a':4}]})

STYLE="""root=>{
 const el=typeof root==='string'?document.querySelector(root):root;
 const cards=[...el.querySelectorAll('.card')].filter(c=>c.getClientRects().length&&!c.matches('.hero,#herocard,.p'));
 return cards.map(c=>{
  const s=getComputedStyle(c),h=c.querySelector(':scope>h2'),hs=h?getComputedStyle(h):null;
  return {id:c.id,bg:s.backgroundColor,border:s.borderTopWidth+' '+s.borderTopStyle+' '+s.borderTopColor,radius:s.borderRadius,
   title:h?[hs.borderLeftWidth,hs.borderLeftStyle,hs.borderLeftColor].join(' '):null,font:s.fontFamily};
 });
}"""

def check_controls(pg,root,label):
 r=pg.evaluate("""root=>{
  const el=document.querySelector(root),box=document.createElement('div');
  box.innerHTML='<button class="sec">Secundario</button><button class="chip">Filtro</button><span class="chip">Etiqueta</span><input><select><option>Uno</option></select><textarea></textarea>';
  el.appendChild(box);
  const controls=[...box.querySelectorAll('button,.chip')].map(e=>{const s=getComputedStyle(e);return {shadow:s.boxShadow,border:s.borderTopWidth,outline:s.outlineStyle,bg:s.backgroundColor}});
  const fields=[...box.querySelectorAll('input,select,textarea')].map(e=>{const s=getComputedStyle(e);return {border:s.borderTopWidth+' '+s.borderTopStyle+' '+s.borderTopColor}});
  const inp=box.querySelector('input');inp.focus();const f=getComputedStyle(inp);
  const focus={outline:f.outlineColor,style:f.outlineStyle,width:f.outlineWidth,border:f.borderTopColor};
  inp.blur();box.remove();return {controls,fields,focus};
 }""",root)
 check(all(c['shadow']=='none' and c['border']=='0px' and c['outline']=='none' and c['bg']=='rgb(238, 241, 245)' for c in r['controls']),label+': botones y filtros sin contorno '+str(r))
 check(all(f['border']=='1px solid rgb(213, 219, 227)' for f in r['fields']),label+': campos con borde suave '+str(r))
 check(r['focus']['style']=='solid' and r['focus']['width']=='2px' and r['focus']['outline']=='rgb(37, 99, 235)',label+': foco azul '+str(r['focus']))

with app(ROOT,state=S,width=390,height=844,new_look=True,expand=False) as pg:
 E=pg.evaluate
 check(int(E('CODE_V').replace('v',''))>=205,'CODE_V v205 o posterior')
 sw=open(os.path.join(ROOT,'sw.js')).read()
 import re
 check(int(re.search("const C='finanzas-v([0-9]+)'",sw).group(1))>=205,'caché actualizada')
 check("'./v205.css'" in sw and "'./v204.css'" in sw,'estilos precargados')
 check(E("""()=>{const a=document.getElementById('v204css'),b=document.getElementById('v205css');
 return !!a&&!!b&&!!b.sheet&&b.sheet.cssRules.length>0&&a.nextElementSibling===b&&document.head.lastElementChild===b}"""),'v205.css cargada después de v204.css')
 check(E("getComputedStyle(document.body).backgroundColor")=='rgb(236, 239, 243)','fondo bancario')
 check(E("""()=>![...document.querySelectorAll('link[href]')].some(l=>/fonts[.](googleapis|gstatic)[.]com/.test(l.href))"""),'sin fuentes externas')
 check(E("S.months['2026-10'].personal.find(x=>x.id==='single').benef[0].a")==5,'conserva la corrección del beneficiario')

 for tab in ['ini','mov','cal','rep','cfg']:
  E("t=>navGo(t)",tab);pg.wait_for_timeout(80)
  check(E("[...document.querySelectorAll('#v .card.colb')].every(c=>c.classList.contains('col'))"),tab+': secciones cerradas al abrir')
  E("()=>document.querySelectorAll('#v .card.colb').forEach(c=>c.classList.remove('col'))")
  cards=E(f"()=>({STYLE})(document.getElementById('v'))")
  check(len(cards)>0,tab+': tarjetas visibles')
  check(all(c['bg']=='rgb(255, 255, 255)' and c['border']=='1px solid rgb(221, 226, 232)' and c['radius']=='10px' for c in cards),tab+': tarjeta blanca con borde suave '+str(cards))
  titled=[c for c in cards if c['title'] is not None]
  if tab!='cal':check(len(titled)>0,tab+': títulos de sección')
  check(all(c['title']=='3px solid rgb(37, 99, 235)' for c in titled),tab+': acento azul en títulos '+str(titled))
  check(all(c['font'].startswith('-apple-system') and 'IBM' not in c['font'] for c in cards),tab+': fuente del sistema')
  check_controls(pg,'#v',tab)
  check(E("document.documentElement.scrollWidth<=390"),tab+': sin desbordamiento horizontal')
 E("()=>render()")

 E("navGo('rep')")
 check(E("getComputedStyle(document.querySelector('#v199bal>h2')).borderLeftColor")=='rgb(37, 99, 235)','Balance financiero con acento')
 E("navGo('ini')")
 check(E("""()=>{const h=document.getElementById('herocard'),s=getComputedStyle(h);
 return s.backgroundImage.includes('linear-gradient')&&s.color==='rgb(255, 255, 255)'&&![...h.querySelectorAll('h2')].some(x=>getComputedStyle(x).borderLeftColor==='rgb(37, 99, 235)')&&getComputedStyle(document.querySelector('header')).backgroundColor==='rgb(15, 23, 42)'}"""),'encabezado y Disponible ahora conservados')
 check(E("getComputedStyle(document.querySelector('#balcard>.row:first-child')).borderLeftColor")=='rgb(37, 99, 235)','Mi balance con acento')
 check(E("getComputedStyle(document.getElementById('remcard')).backgroundColor")=='rgb(255, 255, 255)','tarjeta sin h2 correcta')

 E("""()=>{localStorage.setItem('finanzas-cal-cache',JSON.stringify({items:[],at:Date.now(),ranges:[]}));localStorage.setItem('finanzas-cal-ui',JSON.stringify({view:'mes',d:'2026-10-13'}))}""")
 E("navGo('cal')")
 check(E("!!document.getElementById('cal')"),'calendario disponible')

 dialogs=[
  ('movimiento',"mvEdit('single')"),
  ('compra',"editP(L().purchases[0].id)"),
  ('nueva compra',"quick()"),
  ('escaneo',"scanReceipt()"),
  ('escaneo en curso',"scanBusy()"),
  ('transferencia',"xferDlg()"),
 ]
 for label,call in dialogs:
  E("()=>{if(dlg().open)dlg().close()}")
  E(call);pg.wait_for_timeout(80)
  check(E("!!dlg().open"),label+': diálogo abierto')
  d=E("""()=>{const s=getComputedStyle(dlg());return {bg:s.backgroundColor,border:s.borderTopColor,radius:s.borderRadius}}""")
  check(d['bg']=='rgb(255, 255, 255)' and d['border']=='rgb(221, 226, 232)' and d['radius']=='10px',label+': diálogo '+str(d))
  titles=E("""()=>[...dlg().querySelectorAll('h2')].filter(h=>h.getClientRects().length).map(h=>{const s=getComputedStyle(h);return [s.borderLeftWidth,s.borderLeftStyle,s.borderLeftColor].join(' ')})""")
  check(len(titles)>0 and all(t=='3px solid rgb(37, 99, 235)' for t in titles),label+': títulos del diálogo '+str(titles))
  check_controls(pg,'dialog[open]',label+' diálogo')
 E("()=>dlg().close()")
 check(not pg.errors,'sin errores de consola '+str(pg.errors))

print('test_v205 OK',ok)
