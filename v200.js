// v200 (Joe): sesión de Google más cómoda.
// - Mientras la sesión guardada se restaura al abrir la app: «☁️ Conectando…» (en sync.js).
// - «☁️ Sin sesión» arriba a la derecha se toca y abre el inicio de sesión con Google (sync.js lo hace tocable; aquí se vuelve a aplicar tras cada render).
// - Escáner de recibos: si la sesión todavía se está restaurando, espera sin mostrar un error falso; el aviso de iniciar sesión
//   tiene «Iniciar sesión con Google», «Anotar a mano» y «Cerrar»; todos los avisos del escáner tienen «Cerrar».
(function(){
if(typeof EN==='object'&&EN)Object.assign(EN,{
  "☁️ Conectando…":"☁️ Connecting…",
  "Conectando con Google…":"Connecting with Google…",
  "Un momento, estoy recuperando tu sesión.":"One moment, I'm restoring your session.",
  "Sesión iniciada. Toca el botón para elegir la foto o el PDF del recibo.":"Signed in. Tap the button to choose the receipt photo or PDF.",
  "📷 Elegir foto o PDF":"📷 Choose photo or PDF",
  "Para escanear recibos inicia sesión con Google (Configuración › Nube).":"To scan receipts, sign in with Google (Settings › Cloud)."
});
const st=document.createElement('style');
st.textContent='#syncst.v200signin{cursor:pointer;text-decoration:underline;text-underline-offset:2px;padding:4px 2px 4px 10px;-webkit-tap-highlight-color:rgba(37,99,235,.15)}'
 +'#v200scanbtns{display:flex;flex-direction:column;gap:8px}#v200scanbtns button{width:100%}';
document.head.appendChild(st);

// el distintivo se vuelve a dibujar en cada render: se le devuelven el toque y el estilo
const badge=()=>{try{window.v200Badge&&v200Badge()}catch(e){console.warn('v200 badge',e)}};
if(typeof render==='function'){const r0=render;render=function(){const r=r0.apply(this,arguments);badge();return r}}
badge();

const signed=()=>!!(window.fbScan&&window.fbUser&&fbUser());
// ¿todavía se está restaurando la sesión? (sync.js aún cargando, o cargado pero sin el primer onAuthStateChanged)
const restoring=()=>window.fbAuthSettled?!fbAuthSettled():!!window.FB_CONFIG;
const SIGNIN='Para escanear recibos inicia sesión con Google (Configuración › Nube).';
const isSigninMsg=m=>/inicia sesión con Google|sign in with Google/i.test(String(m||''));
const head=()=>'<h2>'+T('📷 Escanear recibo')+'</h2>';
const closeBtn='<button class="sec" id="v200close" onclick="dlg().close()">'+T('Cerrar')+'</button>';
const show=h=>{const d=dlg();d.innerHTML=h;if(!d.open)d.showModal()};

// abre el selector de foto/PDF (solo desde un toque del usuario, para que iPhone lo permita)
function pick(){
 if(!navigator.onLine)return scanFail(scanErr({message:'network'}));
 try{if(dlg().open)dlg().close()}catch(e){}
 const i=document.createElement('input');i.type='file';i.accept='image/*,application/pdf';i.style.display='none';
 i.onchange=()=>{const f=i.files&&i.files[0];i.remove();scanFile(f)};document.body.appendChild(i);i.click()}
window.v200Pick=pick;

function signinDlg(){show(head()+'<div id="scanerr" style="font-size:15px;margin:6px 0 14px">'+esc(T(SIGNIN))+'</div>'
 +'<div id="v200scanbtns"><button id="v200gsign" onclick="v200ScanSignIn()">'+T('Iniciar sesión con Google')+'</button>'
 +'<div class="grid"><button class="sec" onclick="dlg().close();editP()">'+T('Anotar a mano')+'</button>'+closeBtn+'</div></div>')}
function connectingDlg(){show(head()+'<div id="v200connecting" style="text-align:center;padding:14px 8px 6px"><div style="font-size:40px">☁️</div>'
 +'<div style="font-size:16px;font-weight:600;margin:6px 0">'+T('Conectando con Google…')+'</div><div class="muted" style="font-size:13px">'+T('Un momento, estoy recuperando tu sesión.')+'</div></div>'
 +'<div id="v200scanbtns" style="margin-top:10px">'+closeBtn+'</div>')}
function readyDlg(){show(head()+'<div id="v200ready" style="font-size:15px;margin:6px 0 14px">'+T('Sesión iniciada. Toca el botón para elegir la foto o el PDF del recibo.')+'</div>'
 +'<div id="v200scanbtns"><button id="v200pick" onclick="v200Pick()">'+T('📷 Elegir foto o PDF')+'</button>'+closeBtn+'</div>')}

// tras «Iniciar sesión con Google»: si quedó la sesión, ofrece elegir la foto (toque nuevo); si no, vuelve al aviso
window.v200ScanSignIn=async()=>{try{if(window.fbSignIn)await fbSignIn()}catch(e){console.warn('signin',e)}
 if(window.fbWaitAuth)await fbWaitAuth(4000);
 // la sesión puede tardar un instante en quedar activa después de cerrar la ventana de Google
 for(let k=0;k<20&&!signed();k++)await new Promise(r=>setTimeout(r,150));
 if(signed())readyDlg();else signinDlg()};

let waitSeq=0;
async function waitThen(){const my=++waitSeq;
 if(window.fbWaitAuth)await fbWaitAuth(4000);
 else{const t0=Date.now();while(restoring()&&Date.now()-t0<4000)await new Promise(r=>setTimeout(r,100))}
 // si el usuario cerró el aviso mientras esperaba, no se vuelve a abrir
 const d=dlg();if(my!==waitSeq||!d.open||!document.getElementById('v200connecting'))return;
 if(signed())readyDlg();else signinDlg()}

if(typeof scanReceipt==='function'){
 scanReceipt=function(){
  // con sesión: el selector se abre en el mismo toque (sin await), para que iPhone conserve el gesto del usuario
  if(signed())return pick();
  if(restoring()){connectingDlg();waitThen();return}
  return signinDlg()};
}
if(typeof scanFail==='function'){
 const f0=scanFail;
 scanFail=function(msg){
  if(isSigninMsg(msg))return signinDlg();
  f0(msg);
  const d=dlg();if(!d.querySelector('#v200close'))d.insertAdjacentHTML('beforeend','<div id="v200scanbtns" style="margin-top:8px">'+closeBtn+'</div>')};
}
window._v200={signed,restoring,signinDlg,connectingDlg,readyDlg};
})();
