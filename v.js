// v71: página pública de solo lectura para Tony/Carlos (shares/{token}). No usa el estado privado de Joe.
let ES=!/^en/i.test(navigator.language||'es');
const TXA={es:{title:'{0} · {1}',from:'De {0} · Actualizado {1}',share:'Tu parte',paid:'Ya pagado',paidT:'Ya transferido',pend:'Pendiente',pendT:'Pendiente de transferirte',
 bills:'Cuentas',inclTF:'incl. {0} de compras de Tony/Arianna',billsT:'Total cuentas',minus:'− Tu parte de las compras',toT:'= A transferirte',purch:'Compras compartidas',item:'Ítem',cat:'Categoría',amt:'Monto',shared:'Compartida',ptot:'Total de la compra',
 mtot:'Total del mes',none:'Sin compras este mes.',paidB:'pagada',pendB:'pendiente',dl:'⬇️ Descargar PDF',regC:'Registrar',pdfC:'PDF',regA:'Registrar compra',dlA:'Descargar PDF',det:'Ver detalle ▾',detH:'Ocultar detalle ▴',toTs:'A transferirte',bad:'Este enlace no es válido o fue desactivado.',err:'No se pudo cargar. Revisa tu conexión.',sum:'Resumen'},
 en:{title:'{0} · {1}',from:'From {0} · Updated {1}',share:'Your share',paid:'Already paid',paidT:'Already transferred',pend:'Pending',pendT:'Pending to transfer you',
 bills:'Bills',inclTF:'incl. {0} from Tony/Arianna purchases',billsT:'Bills total',minus:'− Your share of purchases',toT:'= To transfer you',purch:'Shared purchases',item:'Item',cat:'Category',amt:'Amount',shared:'Shared',ptot:'Purchase total',
 mtot:'Month total',none:'No purchases this month.',paidB:'paid',pendB:'pending',dl:'⬇️ Download PDF',regC:'Add',pdfC:'PDF',regA:'Record purchase',dlA:'Download PDF',det:'See details ▾',detH:'Hide details ▴',toTs:'To transfer you',bad:'This link is not valid or was turned off.',err:"Couldn't load. Check your connection.",sum:'Summary'}};
Object.assign(TXA.es,{tcT:'Entre Tony y Carlos',tcL:'{0} le debe a {1}',tcPaid:'✅ Ya pagué',tcSent:'✅ Avisado a Joe.',tcDone:'✅ Pagado',tcRem:'⏳ Recordatorio: de {0} todavía le debes a {1} {2}.',joeSh:'− Parte de Joe en tus compras',joeOw:'Joe te debe'});
Object.assign(TXA.en,{tcT:'Between Tony and Carlos',tcL:'{0} owes {1}',tcPaid:'✅ I paid',tcSent:'✅ Joe was notified.',tcDone:'✅ Paid',tcRem:'⏳ Reminder: for {0} you still owe {1} {2}.',joeSh:'− Joe\'s share of your purchases',joeOw:'Joe owes you'});
Object.assign(TXA.es,{reg:'➕ Registrar compra',buyer:'Compró',store:'Tienda',date:'Fecha',total:'Total $',tax:'Impuesto $ (opcional)',items:'Ítems (opcional)',addItem:'+ Ítem',send:'Enviar a Joe',cancel:'Cancelar',scan:'📷 Escanear recibo',reading:'Leyendo el recibo…',sent:'✅ Enviado, Joe lo revisará.',sending:'Enviando…',needT:'Pon la tienda y el total.',over:'Los ítems y el impuesto superan el total.',sendErr:'No se pudo enviar. Revisa tu conexión e inténtalo otra vez.',scanErr:'No pude leer el recibo. Llénalo a mano.',pdfBig:'El PDF es muy grande (máximo 15 MB).',pendN:'Enviadas desde este dispositivo: {0}',note:'Nombre',scanned:'📷 Leído del recibo. Revisa antes de enviar.',byNote:'Pagada por quien la compró: no entra en el Total del mes.',joeOwes:'Joe te debe (compras que pagaste)'});
Object.assign(TXA.en,{reg:'➕ Record purchase',buyer:'Bought by',store:'Store',date:'Date',total:'Total $',tax:'Tax $ (optional)',items:'Items (optional)',addItem:'+ Item',send:'Send to Joe',cancel:'Cancel',scan:'📷 Scan receipt',reading:'Reading the receipt…',sent:'✅ Sent, Joe will review it.',sending:'Sending…',needT:'Enter the store and total.',over:'Items and tax exceed the total.',sendErr:"Couldn't send. Check your connection and try again.",scanErr:"I couldn't read the receipt. Fill it in by hand.",pdfBig:'The PDF is too big (15 MB max).',pendN:'Sent from this device: {0}',note:'Name',scanned:'📷 Read from the receipt. Review before sending.',byNote:'Paid by the buyer: not included in the Month total.',joeOwes:'Joe owes you (purchases you paid)'});Object.assign(TXA.es,{from0:'De {0}'});Object.assign(TXA.en,{from0:'From {0}'});let TX=TXA[ES?'es':'en'];const setLangV=l=>{ES=l!=='en';TX=TXA[ES?'es':'en'];document.documentElement.lang=ES?'es':'en'};
const t=(k,...a)=>TX[k].replace(/\{(\d)\}/g,(_,i)=>a[i]);
// v82: pista para agregar a la pantalla de inicio (solo iPhone/iPad, una vez, no si ya se abrió desde el ícono)
Object.assign(TXA.es,{a2hs:'Para abrir tu página como una app: toca <b>Compartir</b> {0} y luego <b>Agregar a pantalla de inicio</b>.',a2hsX:'Cerrar',apT:'Cuentas {0}'});
Object.assign(TXA.en,{a2hs:'To open your page like an app: tap <b>Share</b> {0}, then <b>Add to Home Screen</b>.',a2hsX:'Close',apT:'{0} bills'});
const SHARE_SVG='<svg width="18" height="22" viewBox="0 0 18 22" fill="none" stroke="#93c5fd" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="Compartir"><path d="M9 14V2M4.5 6.5 9 2l4.5 4.5"/><path d="M6 9H3a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-9a1 1 0 0 0-1-1h-3"/></svg>';
const isIOS=()=>/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
const isStandalone=()=>navigator.standalone===true||(window.matchMedia&&matchMedia('(display-mode: standalone)').matches);
function a2hsHint(){if(document.getElementById('a2hs')||!isIOS()||isStandalone())return;try{if(localStorage.getItem('v-a2hs-off'))return;const n=+localStorage.getItem('v-a2hs-n')||0;if(n>=3)return;if(!window._a2c){window._a2c=1;localStorage.setItem('v-a2hs-n',n+1)}}catch(e){}
 const d=document.createElement('div');d.id='a2hs';d.setAttribute('role','note');d.innerHTML=t('a2hs',SHARE_SVG)+`<button id="a2hsx" aria-label="${t('a2hsX')}">✕</button>`;document.body.append(d);
 document.getElementById('a2hsx').onclick=()=>{try{localStorage.setItem('v-a2hs-off','1')}catch(e){}d.remove()}}
const f=n=>(n<0?'−':'')+'$'+Math.abs(+n||0).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
// fecha del enlace: si falta o no es válida, no se muestra «Actualizado Invalid Date»
const vWhen=(v,opts)=>{let d=null;if(v&&typeof v.toDate==='function'){try{d=v.toDate()}catch(e){d=null}}else if(v&&typeof v==='object'&&isFinite(+v.seconds))d=new Date(+v.seconds*1000);else if(v!=null&&v!=='')d=new Date(v);return d&&isFinite(+d)?d.toLocaleString(ES?'es-US':'en-US',opts):''};window.vWhen=vWhen;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fd=d=>{if(!d)return'';const[y,m,dd]=d.split('-');const mo=DOC&&DOC.months&&DOC.months[MI],cy=mo&&mo.k?String(mo.k).slice(0,4):y;return new Date(+y,m-1,+dd).toLocaleDateString(ES?'es':'en-US',y===cy?{day:'numeric',month:'short'}:{day:'numeric',month:'short',year:'numeric'}).replace('.','')};
// v84: mismo arreglo de año que en la app (recibo con año mal leído)
const yfix=d=>{const t=today(),c=t.slice(0,4)+d.slice(4),ms=new Date(c+'T12:00')-new Date(t+'T12:00');return d.slice(0,4)!==t.slice(0,4)&&!isNaN(ms)&&ms<=2*864e5&&ms>=-75*864e5?c:d};
const P3=['Yo','Tony','Carlos'];window.DOC=null;let MI=0;
// v79: compras de la más nueva a la más vieja (enlaces publicados antes venían de la más vieja a la más nueva)
// v80: nombre del PDF con mes y hora, p. ej. Tony-Octubre-2026-17oct-1-05pm.pdf
function vPdfName(who,k,d=new Date()){const L=(DOC.lang==='en'?'en-US':'es-US'),na=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,''),[y,m]=k.split('-'),ml=new Date(+y,m-1,15).toLocaleDateString(L,{month:'long'}),p=n=>String(n).padStart(2,'0'),h=d.getHours();
 return na(who).replace(/\s+/g,'-')+'-'+na(ml[0].toUpperCase()+ml.slice(1))+'-'+y+'-'+d.getDate()+na(d.toLocaleDateString(L,{month:'short'})).replace('.','').toLowerCase()+'-'+(h%12||12)+'-'+p(d.getMinutes())+(h<12?'am':'pm')+'.pdf'}
// v83: fotos viejas (antes de v79) venían por fecha ascendente con los empates ya en orden de la app (lo nuevo primero);
// se ordenan por fecha descendente sin invertir los empates. Las sin fecha (importadas de Excel, más viejo primero) se invierten.
const dK=s=>{s=String(s||'').trim();const r=s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/);return r?r[1]+'-'+r[2].padStart(2,'0')+'-'+r[3].padStart(2,'0'):s};
function nfDoc(){(DOC.months||[]).forEach(mo=>{if(mo&&!mo.nf&&Array.isArray(mo.purchases)){const P=mo.purchases,nd=P.filter(p=>!dK(p.d)).reverse();
 mo.purchases=[...P.filter(p=>dK(p.d)).sort((a,b)=>dK(b.d).localeCompare(dK(a.d))),...nd];mo.nf=1}})}
// v93: solo las compras donde esta persona tiene parte (o que compró ella y mueven lo que se debe). Los totales no cambian.
function invDoc(){const w=DOC.who,B=DOC.buyers||[w];(DOC.months||[]).forEach(mo=>{if(mo&&!mo.r3&&Array.isArray(mo.purchases))mo.purchases=mo.purchases.filter(p=>{const T=p.tot||{};if((+T[w]||0)>0.004)return true;return !!p.by&&B.includes(p.by)&&Object.keys(T).some(x=>x!==w&&(+T[x]||0)>0.004)})})}
const $=id=>document.getElementById(id);
function fail(msg){$('h1').textContent='Finanzas';if($('hact'))$('hact').innerHTML='';$('sub').textContent='';$('m').innerHTML=`<div class="card err">${esc(msg)}</div>`}
// v109: idioma de la página: ?lang= en el enlace, luego lo que eligió en este teléfono, y si no, español
function vLang(){try{const q=new URLSearchParams(location.search).get('lang');if(q==='es'||q==='en'){localStorage.setItem('v-lang',q);return q}const s=localStorage.getItem('v-lang');if(s==='es'||s==='en')return s}catch(e){}return 'es'}
let VL=vLang();window.vSetLang=l=>{VL=l==='en'?'en':'es';try{localStorage.setItem('v-lang',VL)}catch(e){}if(DOC)draw()};
const vLbl=k=>{const[y,m]=String(k).split('-');const s=new Date(+y,m-1,15).toLocaleDateString(ES?'es-US':'en-US',{month:'short'}).replace('.','');return s[0].toUpperCase()+s.slice(1)+' '+y};
function draw(){setLangV(VL);(DOC.months||[]).forEach(m=>{if(m&&/^\d{4}-\d\d$/.test(m.k||''))m.label=vLbl(m.k)});const d=DOC,mo=d.months[MI],w=d.who,N=x=>d.names[x]||x,T=w==='Tony';document.title=N(w)+' · '+mo.label;{const ap=document.getElementById('aptitle');if(ap)ap.content=t('apT',N(w))}
 $('h1').textContent=t('title',N(w),mo.label);{const when=vWhen(d.updatedAt,{dateStyle:'medium',timeStyle:'short'});$('sub').textContent=when?t('from',d.from,when):t('from0',d.from||'')}
 let h=d.months.length>1?`<div class="tabs">${d.months.map((m,i)=>`<button class="${i===MI?'on':''}" onclick="pick(${i})">${esc(m.label)}</button>`).join('')}</div>`:'';
 {const pv=d.months[1];if(pv&&!d.months[0].r3&&pv.tc&&!pv.tc.settled&&pv.tc.from===w)h=`<div class="card" id="vrem" style="background:#fef9c3;border:1px solid #facc15">${esc(t('tcRem',pv.label,N(pv.tc.to),f(pv.tc.amount)))}${MI!==1?` <button class="chip" onclick="pick(1)">${esc(pv.label)}</button>`:''}</div>`+h}
 $('hact').innerHTML=`<button class="hb" id="vlang" onclick="vSetLang('${ES?'en':'es'}')" aria-label="${ES?'Switch to English':'Cambiar a español'}" title="${ES?'Switch to English':'Cambiar a español'}"><span class="i"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg></span><span class="c">${ES?'English':'Español'}</span></button><button class="hb" id="vreg" onclick="regOpen()" aria-label="${esc(t('regA'))}" title="${esc(t('regA'))}"><span class="i"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></span><span class="c">${esc(t('regC'))}</span></button><button class="hb" id="vdl" onclick="pdf()" aria-label="${esc(t('dlA'))}" title="${esc(t('dlA'))}"><span class="i"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg></span><span class="c">${esc(t('pdfC'))}</span></button>`+(mo.r3&&mo.r3.det?`<button class="hb" id="vpdet" onclick="pdfDet()" aria-label="${esc(ES?'Detalle de compras':'Purchase detail')}" title="${esc(ES?'Detalle de compras':'Purchase detail')}"><span class="i"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h4"/></svg></span><span class="c">${esc(ES?'Detalle':'Detail')}</span></button>`:'');
 if(mo.r3)h+=r3Card(mo.r3,N);else{h+=`<div class="card sum" id="vsum">`;
 if(T)h+=`<div class="row"><span>${t('toTs')}</span><b>${f(mo.toTransfer)}</b></div><div class="row"><span>${t('paidT')}</span><span>${f(mo.paid||0)}</span></div><div class="row"><b>${t('pend')}</b><span class="big">${f(mo.pending)}</span></div>`;
 else h+=`<div class="row"><span>${t('share')}</span><b>${f(mo.share)}</b></div>${mo.joeShare>0.004?`<div class="row"><span>${t('joeSh')}</span><span>−${f(mo.joeShare)}</span></div>`:''}<div class="row"><span>${t('paid')}</span><span>${f(mo.paid)}</span></div><div class="row"><b>${t('pend')}</b><span class="big">${f(mo.pending)}</span></div>`;
 if(mo.joeOwes>0.004)h+=`<div class="row"><span>${t('joeOw')}</span><b>${f(mo.joeOwes)}</b></div>`;
 if(mo.tc){const x=mo.tc,mine=x.from===w,sk='vtc-'+tok+'-'+mo.k;h+=`<div class="row" id="vtc"><span>${t('tcT')}: ${esc(t('tcL',N(x.from),N(x.to)))}</span><b>${f(x.amount)}</b></div>${x.settled?`<div class="muted">${t('tcDone')}</div>`:mine?(localStorage.getItem(sk)?`<div class="muted">${t('tcSent')}</div>`:`<button class="dl" id="vtcpay" style="background:#15803d;margin-top:6px" onclick="tcPaid()">${t('tcPaid')}</button>`):''}`}
 h+=`</div>`}h+=`<div id="regbox"></div><div id="regok" class="muted" style="text-align:center;margin-bottom:10px">${(+localStorage.getItem('vsent-'+tok)||0)?esc(t('pendN',localStorage.getItem('vsent-'+tok))):''}</div>`;
 if(mo.r3)h+=r3Cob(mo.r3,N);
 h+=`<button class="det" id="vdet" aria-expanded="${DET}" onclick="togDet()">${t(DET?'detH':'det')}</button><div id="vdetb"${DET?'':' hidden'}>`;
 if(mo.r3)h+=r3How(mo.r3,N);
 if(T&&mo.bills&&mo.bills.length)h+=`<div class="card"><h2>${t('bills')}</h2>${mo.bills.map(b=>`<div class="row"><span>${esc(b.n)}${b.x?` <span class="muted">(${t('inclTF').replace('{0}',f(b.x))})</span>`:''} <span class="muted">${b.paid?t('paidB'):t('pendB')}</span></span><span>${f(b.a)}</span></div>`).join('')}<div class="row"><b>${t('billsT')}</b><b>${f(mo.billsTotal)}</b></div>${mo.r3?'':`<div class="row"><span>${t('minus')}</span><span>−${f(mo.share)}</span></div><div class="row"><span>${t('toT')}</span><b>${f(mo.toTransfer)}</b></div>`}</div>`;
 const hc=c=>c===w?' class="hl"':'';const mt={Yo:0,Tony:0,Carlos:0};
 h+=`<div class="card"><h2>${t('purch')}</h2>`+(mo.purchases.length||(mo.r3&&mo.r3.hid.n)?mo.purchases.map(p=>{if(!p.by)P3.forEach(x=>mt[x]+=p.tot[x]||0);return `<div class="pc"><div class="ph"><span class="pt"><b>${esc(fd(p.d))} · ${esc(p.s)}</b> <span class="pchip">${esc(p.c)}</span>${p.by?` <span class="muted">· ${esc(TX.buyer)}: ${esc(p.by)} *</span>`:''}</span><span class="pamt">${f(p.t)}</span></div>
  <div class="wrap"><table><tr><th>${t('item')}</th><th class="l cat">${t('cat')}</th><th>${t('amt')}</th><th class="l">${t('shared')}</th>${P3.map(x=>`<th${hc(x)}>${esc(N(x))}</th>`).join('')}</tr>
  ${p.rows.map(r=>`<tr><td>${esc(r.n)}</td><td class="l cat">${esc(r.c)}</td><td>${f(r.a)}</td><td class="l">${esc(r.sh)}</td>${P3.map(x=>`<td${hc(x)}>${r.v[x]?f(r.v[x]):'—'}</td>`).join('')}</tr>`).join('')}
  <tr class="tot"><td colspan="2" class="l">${t('ptot')}</td><td class="cat"></td><td></td>${P3.map(x=>`<td${hc(x)}>${f(p.tot[x])}</td>`).join('')}</tr></table></div></div>`}).join('')+
  (mo.r3?r3Tot(mo.r3,hc):`<div class="wrap"><table style="margin-top:12px"><tr class="tot"><td>${t('mtot')}</td>${P3.map(x=>`<td${hc(x)}>${f(mt[x])}</td>`).join('')}</tr></table></div>`):`<div class="muted">${t('none')}</div>`)+`</div>`;
 h+=`${mo.purchases.some(p=>p.by)?`<div class="muted" style="margin:-6px 4px 12px">* ${esc(t('byNote'))}</div>`:''}</div><div class="muted" style="text-align:center;margin:12px 0 30px">Finanzas · ${esc(d.from)}</div>`;$('m').innerHTML=h;window.__DOC=DOC;window.__TOK=tok;if(window.vBillsDraw)try{vBillsDraw()}catch(e){console.warn('vbills',e)}if(REG)regDraw();a2hsHint()}
window.vRedraw=draw;window.pick=i=>{MI=i;draw()};let DET=false;window.togDet=()=>{DET=!DET;draw()};
window.REG=null;let FS=null;const today=()=>new Date().toLocaleDateString('en-CA');
const r2=n=>Math.round((+n||0)*100)/100;
window.regOpen=()=>{REG=REG||{by:DOC.buyers[0],store:'',date:today(),total:'',tax:'',items:[],scan:false};regDraw();setTimeout(()=>$('regbox').scrollIntoView({behavior:'smooth'}),50)};
const P3N=()=>P3.map(x=>[x,DOC.names[x]||x]);
// v202: elegir una tienda de la lista de Joe o escribir una nueva
const stNorm=s=>String(s??'').trim().replace(/\s+/g,' ').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
function stList(){if(!DOC||!Array.isArray(DOC.stores))return [];const seen=new Set();return DOC.stores.filter(s=>{if(typeof s!=='string'||!s.trim()||s.length>60)return false;const k=stNorm(s);if(seen.has(k))return false;seen.add(k);return true}).slice(0,60)}
function stMatch(v){const n=stNorm(v);return n?stList().find(s=>stNorm(s)===n):undefined}
function stPickHtml(){const L=stList();if(!L.length||!REG)return '';const tx=(es,en)=>ES?es:en;
 const v=String(REG.store||''),n=stNorm(v),sel=stMatch(v);let rows=L,filtered=false;
 if(REG._stType&&n){filtered=true;rows=L.filter(s=>stNorm(s).includes(n));rows.sort((a,b)=>Number(stNorm(b).startsWith(n))-Number(stNorm(a).startsWith(n)))}
 else if(sel&&!REG._stAll){rows=[sel,...L.filter(s=>s!==sel)]}
 const all=!!REG._stAll,limit=filtered?12:6,shown=all?rows:rows.slice(0,limit);
 let h=shown.map(s=>{const on=sel===s;return '<button type="button" class="chip'+(on?' on':'')+'" data-st="'+L.indexOf(s)+'" aria-pressed="'+(on?'true':'false')+'">'+esc(s)+'</button>'}).join('');
 if(rows.length>limit)h+='<button type="button" class="chip stmore" data-stmore="1" aria-expanded="'+(all?'true':'false')+'">'+(all?tx('Ver menos','Show less'):tx('Ver todas','Show all')+' ('+rows.length+')')+'</button>';
 if(filtered&&!rows.length)h='<span class="muted stnew">'+esc(tx('Tienda nueva: se enviará «'+v.trim()+'».','New store: «'+v.trim()+'» will be sent.'))+'</span>';
 return h}
function stPaint(){const b=document.getElementById('rstores');if(b)b.innerHTML=stPickHtml()}
window.stInput=el=>{REG.store=el.value;REG._stType=true;stPaint()};
document.addEventListener('click',e=>{const b=e.target&&e.target.closest?e.target.closest('#rstores button'):null;if(!b||!REG)return;
 if(b.dataset.stmore){REG._stAll=!REG._stAll;stPaint();return}
 if(b.dataset.st!==undefined){const s=stList()[+b.dataset.st];if(s===undefined)return;const el=document.getElementById('rstore');REG.store=s;REG._stType=false;REG._stAll=false;if(el){el.value=s;if(document.activeElement===el)el.blur()}stPaint()}});

window.regDraw=regDraw;function regDraw(){const b=$('regbox');if(!b)return;if(!REG){b.innerHTML='';return}const R=REG,cats=DOC.cats||[];
 const chip=(on,lbl,js)=>`<button type="button" class="chip${on?' on':''}" onclick="${js}">${esc(lbl)}</button>`;
 b.innerHTML=`<div class="card" id="regform"><h2>${t('reg')}</h2>${R.scan?`<div class="muted" style="color:#1d4ed8;margin-bottom:6px">${t('scanned')}</div>`:''}
 <button type="button" class="dl" id="vscan" style="background:#334155;margin-bottom:10px" onclick="vScan()">${t('scan')}</button>
 <div class="lbl">${t('buyer')}</div><div class="chips">${DOC.buyers.map(x=>chip(R.by===x,x,`REG.by='${esc(x)}';regDraw()`)).join('')}</div>
 <div class="lbl">${t('store')}</div>${stList().length?`<input id="rstore" maxlength="60" autocomplete="off" aria-label="${esc(t('store'))}" placeholder="${ES?'Elige abajo o escribe una tienda':'Choose below or type a store'}" value="${esc(R.store)}" oninput="stInput(this)"><div id="rstores" class="chips" role="group" aria-label="${ES?'Tiendas':'Stores'}">${stPickHtml()}</div>`:`<input id="rstore" maxlength="60" value="${esc(R.store)}" oninput="REG.store=this.value">`}
 <div class="g2"><div><div class="lbl">${t('date')}</div><input id="rdate" type="date" value="${esc(R.date)}" onchange="REG.date=this.value"></div><div><div class="lbl">${t('total')}</div><input id="rtot" type="number" inputmode="decimal" step="0.01" value="${R.total}" oninput="REG.total=this.value"></div></div>
 <div class="lbl">${t('tax')}</div><input id="rtax" type="number" inputmode="decimal" step="0.01" value="${R.tax}" oninput="REG.tax=this.value">
 <div class="lbl">${t('items')}</div>${R.items.map((it,i)=>`<div class="itr"><div class="g2"><input placeholder="${t('note')}" maxlength="40" value="${esc(it.n)}" oninput="REG.items[${i}].n=this.value"><input type="number" inputmode="decimal" step="0.01" placeholder="$0" value="${it.a}" oninput="REG.items[${i}].a=this.value"></div>
  <div class="chips">${P3N().map(([k,l])=>chip(it.own.includes(k),l,`regOwn(${i},'${k}')`)).join('')}<select onchange="REG.items[${i}].c=this.value">${cats.map(c=>`<option value="${esc(c.v)}"${c.v===it.c?' selected':''}>${esc(c.l)}</option>`).join('')}</select><button type="button" class="chip" onclick="REG.items.splice(${i},1);regDraw()">✕</button></div></div>`).join('')}
 <button type="button" class="chip" id="radd" onclick="REG.items.push({n:'',a:'',own:['Yo','Tony','Carlos'],c:(DOC.cats[0]||{}).v||''});regDraw()">${t('addItem')}</button>
 <div id="rerr" class="err2"></div><div class="g2" style="margin-top:10px"><button type="button" class="chip" style="min-height:46px" onclick="REG=null;regDraw()">${t('cancel')}</button><button type="button" class="dl" id="rsend" onclick="regSend()">${t('send')}</button></div></div>`}
window.tcPaid=async()=>{const mo=DOC.months[MI],x=mo.tc,b=$('vtcpay');if(!x)return;b.disabled=true;try{const{F,db}=await fsLib();await F.addDoc(F.collection(db,'shares',tok,'inbox'),{kind:'settle',by:x.from,month:mo.k,amount:x.amount,at:F.serverTimestamp()});localStorage.setItem('vtc-'+tok+'-'+mo.k,'1');draw()}catch(e){console.error(e);b.disabled=false;alert(t('sendErr'))}};
window.regOwn=(i,k)=>{const o=REG.items[i].own;const j=o.indexOf(k);if(j>=0){if(o.length>1)o.splice(j,1)}else o.push(k);regDraw()};
window.vFsLib=()=>fsLib();async function fsLib(){if(FS)return FS;const V='11.10.0',B=`https://www.gstatic.com/firebasejs/${V}/`;const [A,F]=await Promise.all([import(B+'firebase-app.js'),import(B+'firebase-firestore-lite.js')]);
 const app=A.getApps().length?A.getApp():A.initializeApp(window.FB_CONFIG);FS={A,F,app,db:F.getFirestore(app),B};return FS}
window.regSend=async()=>{const R=REG,e=$('rerr'),tot=r2(R.total),tax=r2(R.tax),items=R.items.filter(x=>+x.a>0).map(x=>({n:String(x.n||'').slice(0,40),a:r2(x.a),own:x.own.filter(k=>P3.includes(k)).slice(0,3),c:String(x.c||'').slice(0,60)}));
 if(!R.store.trim()||!(tot>0)){e.textContent=t('needT');return}if(r2(items.reduce((s,x)=>s+x.a,0)+tax)>tot+0.004){e.textContent=t('over');return}
 const btn=$('rsend');btn.disabled=true;btn.textContent=t('sending');
 try{const{F,db}=await fsLib();const d={by:R.by,store:(stMatch(R.store)||R.store.trim()).slice(0,60),date:/^\d{4}-\d{2}-\d{2}$/.test(R.date)?R.date:today(),total:tot,at:F.serverTimestamp(),scan:!!R.scan};if(tax>0)d.tax=tax;if(items.length)d.items=items;
  await F.addDoc(F.collection(db,'shares',tok,'inbox'),d);REG=null;localStorage.setItem('vsent-'+tok,(+localStorage.getItem('vsent-'+tok)||0)+1);regDraw();$('regok').textContent=t('sent')}
 catch(x){console.error(x);e.textContent=t('sendErr');btn.disabled=false;btn.textContent=t('send')}};
// escaneo (Firebase AI Logic + App Check, sin iniciar sesión). La foto no se guarda.
function vResize(file){return new Promise((ok,ko)=>{const u=URL.createObjectURL(file),im=new Image();im.onload=()=>{URL.revokeObjectURL(u);const W=im.naturalWidth,H=im.naturalHeight,cap=Math.max(W,H)>2*Math.min(W,H)?3000:1600,k=Math.min(1,cap/Math.max(W,H)),c=document.createElement('canvas');
 c.width=Math.round(W*k);c.height=Math.round(H*k);const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(im,0,0,c.width,c.height);const d=c.toDataURL('image/jpeg',0.8);c.width=c.height=0;ok(d.slice(d.indexOf(',')+1))};im.onerror=()=>{URL.revokeObjectURL(u);ko(new Error('image'))};im.src=u})}
const vPdf=file=>new Promise((ok,ko)=>{if(file.size>15*1024*1024)return ko(new Error('pdfsize'));const r=new FileReader();r.onload=()=>{const d=String(r.result);ok(d.slice(d.indexOf(',')+1))};r.onerror=()=>ko(new Error('image'));r.readAsDataURL(file)});
function vPrompt(){return `Eres un lector de recibos de compra (tiendas de EE.UU.). Lee la foto, captura o PDF y responde SOLO con JSON:
{"isReceipt":true,"store":"nombre corto","date":"AAAA-MM-DD o null","total":0.00,"tax":0.00,"items":[{"name":"nombre corto en español","amount":0.00,"category":"una de la lista"}]}
"total" es el total pagado (con impuestos); "tax" la suma del sales tax (0 si no hay); los "amount" son ANTES de impuesto. No incluyas subtotal, impuestos ni pagos como ítems.
Categorías permitidas (texto exacto): ${JSON.stringify((DOC.cats||[]).map(c=>c.v))}.
Publix (supermercado, comida) NUNCA es gasolina: usa la categoría «Compras» si existe en la lista, si no «🛒 Comida/Supermercado». «⛽ Gasolina» solo si el recibo es combustible / Publix Fuel.`}
window.vAI=window.vAI||(async(b64,mime)=>{const L=await fsLib(),[AC,AI]=await Promise.all([import(L.B+'firebase-app-check.js'),import(L.B+'firebase-ai.js')]);
 if(!L.ac){try{L.ac=AC.initializeAppCheck(L.app,{provider:new AC.ReCaptchaEnterpriseProvider('6LczjvEtAAAAAEaAHmwLEj2DUiWYY--kne8BH3ei'),isTokenAutoRefreshEnabled:true})}catch(e){console.warn(e)}}
 const ai=AI.getAI(L.app,{backend:new AI.GoogleAIBackend()});let last;
 for(let tr=0;tr<3;tr++){if(tr)await new Promise(r=>setTimeout(r,800*tr));for(const name of ['gemini-3.5-flash','gemini-3.8-flash']){try{const m=AI.getGenerativeModel(ai,{model:name,generationConfig:{responseMimeType:'application/json',temperature:0}});
  return (await m.generateContent([vPrompt(),{inlineData:{mimeType:mime,data:b64}}])).response.text()}catch(e){last=e;if(/404|not found/i.test(String(e&&e.message)))continue;if(/\[?4\d\d\b/.test(String(e&&e.message)))throw e;break}}}throw last});
function vPickCat(store,cat,cv){const L=cv||[];const isPub=/\bpublix\b/i.test(store||'');const isFuel=/fuel|gas\s*station|gasolina/i.test(store||'');
 const compras=L.find(c=>/compras/i.test(String(c).replace(/^\S+\s/,'')))||L.find(c=>/comida\/supermercado|food\/grocer/i.test(String(c)))||L[0]||'';
 const gas=L.find(c=>/gasolina|gasoline/i.test(String(c).replace(/^\S+\s/,'')));
 if(isPub&&!isFuel){if(cat&&L.includes(cat)&&!/gasolina|gasoline/i.test(String(cat)))return cat;return compras}
 if(cat&&L.includes(cat))return cat;return compras}
window.vScan=()=>{const i=document.createElement('input');i.type='file';i.accept='image/*,application/pdf';i.style.display='none';
 i.onchange=async()=>{const file=i.files&&i.files[0];i.remove();if(!file)return;const btn=$('vscan'),e=$('rerr');btn.disabled=true;btn.textContent=t('reading');
  try{const pdf=/pdf$/i.test(file.type)||/\.pdf$/i.test(file.name);const b64=pdf?await vPdf(file):await vResize(file);let s=String(await vAI(b64,pdf?'application/pdf':'image/jpeg')).trim().replace(/^```(?:json)?\s*|\s*```$/g,'');
   const o=JSON.parse(s.slice(s.indexOf('{'),s.lastIndexOf('}')+1));if(o.isReceipt===false)throw new Error('notreceipt');const cv=(DOC.cats||[]).map(c=>c.v);
   Object.assign(REG,{store:String(o.store||'').slice(0,60),date:/^\d{4}-\d{2}-\d{2}$/.test(o.date||'')?yfix(o.date):REG.date,total:+o.total>0?r2(o.total):'',tax:+o.tax>0&&+o.tax<+o.total?r2(o.tax):'',scan:true,
    items:(Array.isArray(o.items)?o.items:[]).filter(x=>+x.amount>0).slice(0,60).map(x=>({n:String(x.name||'').slice(0,40),a:r2(x.amount),own:['Yo','Tony','Carlos'],c:vPickCat(o.store,x.category,cv)}))});regDraw()}
  catch(x){console.warn('scan',x);regDraw();$('rerr').textContent=String(x&&x.message)==='pdfsize'?t('pdfBig'):t('scanErr')}};
 document.body.appendChild(i);i.click()};
const pt=s=>String(s??'').replace(/[−–—]/g,'-').replace(/[^\x00-\xff]/g,'').replace(/\s+/g,' ').trim();
// v96: «🧾 Detalle» = PDF único con cada compra y sus artículos (mismas reglas de privacidad que el resumen); se abre igual que el PDF
window.pdfDet=()=>{const mo=DOC.months[MI];if(!mo.r3||!mo.r3.det||!window.rep3Det)return;const b=rep3Det(mo.r3).output('blob'),nm=vPdfName(ES?'Detalle':'Detail',mo.k);if(window.PV_IOS&&window.pdfView){pdfView(new File([b],nm,{type:'application/pdf'}),{lang:ES?'es':'en'});return}const u=URL.createObjectURL(b),el=document.createElement('a');el.href=u;el.download=nm;document.body.append(el);el.click();el.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)};
window.pdf=()=>{if(DOC.months[MI].r3&&window.rep3PDF){const mo=DOC.months[MI],b=rep3PDF(mo.r3,mo.r3.det&&window.r3DetInto?o=>r3DetInto(o,mo.r3):undefined).output('blob'),nm=vPdfName((DOC.names||{})[DOC.who]||DOC.who,mo.k);if(window.PV_IOS&&window.pdfView){pdfView(new File([b],nm,{type:'application/pdf'}),{lang:ES?'es':'en'});return}const u=URL.createObjectURL(b),el=document.createElement('a');el.href=u;el.download=nm;document.body.append(el);el.click();el.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);return}
 const d=DOC,mo=d.months[MI],w=d.who,N=x=>d.names[x]||x,J=new jspdf.jsPDF({unit:'pt',format:'letter'}),X=48,R=564;let y=0;
 const head=()=>{J.setFillColor(37,99,235);J.rect(0,0,612,64,'F');J.setTextColor(255);J.setFont('helvetica','bold');J.setFontSize(18);J.text(pt(t('title',N(w),mo.label)),X,30);J.setFont('helvetica','normal');J.setFontSize(10);J.text(pt((()=>{const when=vWhen(d.updatedAt,{dateStyle:'medium'});return when?t('from',d.from,when):t('from0',d.from||'')})()),X,48);J.setTextColor(15,23,42);y=90};head();
 const need=h=>{if(y+h>742){J.addPage();y=48}};const W=[128,96,58,74,54,54,52],xs=[];let a=X;W.forEach(v=>{xs.push(a);a+=v});const hi=4+P3.indexOf(w);
 const line=(cells,bold,fill)=>{need(18);if(fill){J.setFillColor(...fill);J.rect(X,y-11,R-X,16,'F')}J.setFillColor(...(bold?[147,197,253]:[219,234,254]));J.rect(xs[hi],y-11,W[hi],16,'F');J.setFontSize(9.5);
  cells.forEach((c,i)=>{J.setFont('helvetica',bold||i===hi?'bold':'normal');const s=J.splitTextToSize(pt(c),W[i]-6)[0]||'';if(i<2||i===3)J.text(s,xs[i]+3,y);else J.text(s,xs[i]+W[i]-3,y,{align:'right'})});y+=16};
 const row=(l,v,b)=>{need(16);J.setFont('helvetica',b?'bold':'normal');J.setFontSize(10.5);J.text(pt(l),X,y);J.text(pt(v),R,y,{align:'right'});y+=15};
 const h2=s=>{need(40);y+=8;J.setFont('helvetica','bold');J.setFontSize(13);J.setTextColor(37,99,235);J.text(pt(s),X,y);J.setDrawColor(203,213,225);J.line(X,y+5,R,y+5);J.setTextColor(15,23,42);y+=20};
 h2(t('sum'));if(w==='Tony'){row(t('billsT'),f(mo.billsTotal));row(t('minus'),f(mo.share));row(t('toT'),f(mo.toTransfer),1);if(mo.paid)row(t('paidT'),f(mo.paid));row(t('pendT'),f(mo.pending),1);
  if(mo.bills&&mo.bills.length){h2(t('bills'));mo.bills.forEach(b=>row(b.n+(b.x?' ('+t('inclTF').replace('{0}',f(b.x))+')':'')+' ('+(b.paid?t('paidB'):t('pendB'))+')',f(b.a)))}}
 else{row(t('share'),f(mo.share));row(t('paid'),f(mo.paid));row(t('pend'),f(mo.pending),1)}
 h2(t('purch'));const mt={Yo:0,Tony:0,Carlos:0};
 // v77: cada compra en su bloque (igual que los PDF de la app)
 const pcard=(N,left,chip,extra,right)=>{const h=37+16*N;if(h<640)need(h+6);const top=y-8,hd=Math.min(h,752-top);
  J.setFillColor(248,250,252);J.setDrawColor(203,213,225);J.setLineWidth(0.7);J.roundedRect(X-8,top,R-X+16,hd,6,6,'FD');J.setFillColor(37,99,235);J.roundedRect(X-8,top,4,hd,2,2,'F');
  const yy=top+19;J.setFont('helvetica','bold');J.setFontSize(12.5);J.setTextColor(15,23,42);const L=J.splitTextToSize(pt(left),250)[0]||'';J.text(L,X+2,yy);let cx=X+2+J.getTextWidth(L)+8;
  if(pt(chip)){J.setFontSize(8.5);const c=J.splitTextToSize(pt(chip),140)[0]||'',cw=J.getTextWidth(c)+12;J.setFillColor(219,234,254);J.roundedRect(cx,yy-9.5,cw,13,6.5,6.5,'F');J.setTextColor(30,64,175);J.text(c,cx+6,yy);cx+=cw+6}
  if(extra){J.setFont('helvetica','italic');J.setFontSize(8.5);J.setTextColor(100,116,139);J.text(J.splitTextToSize(pt(extra),Math.max(20,R-90-cx))[0]||'',cx,yy)}
  J.setFont('helvetica','bold');J.setFontSize(14);J.setTextColor(15,23,42);J.text(pt(right),R,yy+0.5,{align:'right'});J.setLineWidth(1);y=top+40;return h<640?top+h:0};
 mo.purchases.forEach(p=>{const end=pcard(p.rows.length+2,fd(p.d)+' · '+p.s,p.c,p.by?TX.buyer+': '+p.by+' *':'',f(p.t));
  line([t('item'),t('cat'),t('amt'),t('shared'),...P3.map(N)],true,[241,245,249]);p.rows.forEach((r,j)=>line([r.n,r.c,f(r.a),r.sh,...P3.map(x=>r.v[x]?f(r.v[x]):'-')],false,j%2?[248,250,252]:null));
  line([t('ptot'),'','','',...P3.map(x=>f(p.tot[x]))],true,[226,232,240]);P3.forEach(x=>mt[x]+=p.tot[x]||0);y=Math.max(y+4,end+24)});
 if(mo.purchases.length)line([t('mtot'),'','','',...P3.map(x=>f(mt[x]))],true,[226,232,240]);
 const n=J.getNumberOfPages();for(let i=1;i<=n;i++){J.setPage(i);J.setFontSize(8);J.setTextColor(148,163,184);J.text(i+'/'+n,R,770,{align:'right'})}
 const b=J.output('blob');if(window.PV_IOS&&window.pdfView){pdfView(new File([b],vPdfName(N(w),mo.k),{type:'application/pdf'}),{lang:ES?'es':'en'});return}  // v91: en iPhone, visor (sin salir de la página)
 const u=URL.createObjectURL(b),el=document.createElement('a');el.href=u;el.download=vPdfName(N(w),mo.k);document.body.append(el);el.click();el.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)};
var tok;tok=new URLSearchParams(location.search).get('t')||'';
// v82: si la app del ícono se abriera sin ?t=, usa el último token de este teléfono y lo vuelve a poner en la dirección
try{if(/^[A-Za-z0-9_-]{20,}$/.test(tok))localStorage.setItem('v-tok',tok);else{const s=localStorage.getItem('v-tok');if(s&&/^[A-Za-z0-9_-]{20,}$/.test(s)){tok=s;history.replaceState(null,'','v.html?t='+encodeURIComponent(s))}}}catch(e){}
setLangV(VL);if(!/^[A-Za-z0-9_-]{20,}$/.test(tok))fail(TX.bad);
else if(window.__SHARE_DOC){DOC=window.__SHARE_DOC;nfDoc();invDoc();draw()}
else{try{const V='11.10.0',B=`https://www.gstatic.com/firebasejs/${V}/`;const [{initializeApp},F]=await Promise.all([import(B+'firebase-app.js'),import(B+'firebase-firestore-lite.js')]);
  const db=F.getFirestore(initializeApp(window.FB_CONFIG));const sn=await F.getDoc(F.doc(db,'shares',tok));if(!sn.exists())fail(TX.bad);else{DOC=sn.data();if(!DOC.months||!DOC.months.length)fail(TX.bad);else{nfDoc();invDoc();draw()}}}
 catch(e){console.error(e);fail(/permission/i.test(String(e&&e.code))?TX.bad:TX.err)}}

// v95: resumen de la casa (mismas cifras que los 3 PDF): Quién transfiere a quién, cada persona paga/recibe, y cómo se calcula cada pareja
function r3Card(R,N){const L=(window.R3L||{})[ES?'es':'en']||{},fl=(x,...a)=>String(x).replace(/\{(\d)\}/g,(_,i)=>a[i]),sg=(pr,n)=>n>0.004?fl(L.owes,N(pr.a),N(pr.b)):n<-0.004?fl(L.owes,N(pr.b),N(pr.a)):L.even;
 let h=`<div class="card sum" id="vsum"><h2>${esc(L.xfer)}</h2>`+(R.transfers.length?R.transfers.map(x=>`<div class="row r3x${x.from===R.who||x.to===R.who?' me':''}"><span>${esc(fl(L.x1,N(x.from),N(x.to)))}</span><b class="big">${f(x.amount)}</b></div>`).join(''):`<div class="muted">${esc(L.ok)}</div>`);
 h+=`<div class="r3p">${['Yo','Tony','Carlos'].map(p=>{const P=R.people[p];return `<div class="r3c${p===R.who?' me':''}"><b>${esc(N(p))}</b>${P.pays>0.004?`<div><span class="muted">${esc(L.pays)}</span> <b style="color:#b91c1c">${f(P.pays)}</b></div>`:''}${P.gets>0.004?`<div><span class="muted">${esc(L.gets)}</span> <b style="color:#15803d">${f(P.gets)}</b></div>`:''}${!(P.pays>0.004)&&!(P.gets>0.004)?`<div class="muted">${esc(L.even)}</div>`:''}<div class="muted">${esc(L.part)}: ${f(P.part)}</div></div>`}).join('')}</div></div>`;
 return h}
function r3How(R,N){const L=(window.R3L||{})[ES?'es':'en']||{},fl=(x,...a)=>String(x).replace(/\{(\d)\}/g,(_,i)=>a[i]),sg=(pr,n)=>n>0.004?fl(L.owes,N(pr.a),N(pr.b)):n<-0.004?fl(L.owes,N(pr.b),N(pr.a)):L.even;let h='';
 h+=`<div class="card" id="vhow"><h2>${esc(L.how)}</h2>${R.pairs.map(pr=>`<div class="r3pair"><b>${esc(fl(L.between,N(pr.a),N(pr.b)))}</b>${pr.lines.map(x=>`<div class="row"><span>${esc(x.l)}</span><span>${x.v<-0.004?'−':'+'}${f(Math.abs(x.v))}</span></div>`).join('')}<div class="row"><b>${esc(sg(pr,pr.net))}</b><b>${f(Math.abs(pr.net))}</b></div>${pr.paid!=null?`<div class="row"><span>${esc(pr.paidL||L.paid)}</span><span>−${f(pr.paid)}</span></div><div class="row"><b>${esc(L.pend)}: ${esc(sg(pr,pr.pend))}</b><b>${f(Math.abs(pr.pend))}</b></div>`:''}${pr.tc?`<div class="muted">${esc(L.tcNote)}</div>`:''}</div>`).join('')}</div>`;
 return h}
// v105: Cobros (pagos parciales a Joe) de esta persona
function r3Cob(R,N){const L=(window.R3L||{})[ES?'es':'en']||{};if(!R.cobros||!R.cobros.length)return'';
 return `<div class="card" id="vcob"><h2>${esc(L.cob||'Cobros')}</h2>${R.cobros.map(c=>`<div class="row"><span>${esc(c.dl)} · ${esc(N(c.who))}<div class="muted">${esc(c.s.join(', '))}</div></span><b>${f(c.a)}</b></div>`).join('')}<div class="row"><b>${esc(L.cobT||'Total')}</b><b>${f(R.cobros.reduce((s,c)=>s+c.a,0))}</b></div></div>`}
function r3Tot(R,hc){const L=(window.R3L||{})[ES?'es':'en']||{},P=['Yo','Tony','Carlos'];
 return `<div class="wrap"><table style="margin-top:12px">${R.hid.n?`<tr><td>${esc(String(L.hid).replace('{0}',R.hid.n))}</td>${P.map(x=>`<td${hc(x)}>${R.hid.sh[x]>0.004?f(R.hid.sh[x]):'—'}</td>`).join('')}</tr>`:''}<tr class="tot" id="r3tot"><td>${t('mtot')}</td>${P.map(x=>`<td${hc(x)}>${f(R.tot[x])}</td>`).join('')}</tr></table></div>`}
document.head.insertAdjacentHTML('beforeend','<style>.r3x{font-size:16px;align-items:center}.r3x.me span{font-weight:700}.r3p{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:10px}.r3c{background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px;font-size:13px}.r3c.me{border:2px solid #2563eb;background:#eff6ff}.r3pair{border-left:4px solid #2563eb;padding:4px 0 4px 10px;margin:8px 0 14px}</style>');
