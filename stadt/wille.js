// «Намерение»: где бы ученик ни стоял на улице — говорит или пишет, что хочет сделать, и мир это делает: идёт, садится, смотрит, машет, звонит, заходит в нужную дверь.
// Поле и узнавание — erkenn.js; намерения — tools/stadt/wille.txt → bau_wille.py → stadt/t/{de,en}/wille.json; процессы — X.ablauf?.(id) и t/<язык>/ablauf.json (если есть). Память: st_wille {de|en:{id:сколько раз}}.
import{T,V}from'./buehne.js?v=34';import{hoeren,gesagt,trifft,norm,nahe}from'./erkenn.js?v=34';
const S=p=>`<svg viewBox="0 0 24 24">${p}</svg>`,MIK=S('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0M12 18v3"/>'),STI=S('<path d="M4 20l1-4.500L16.500 4l3.500 3.500L8.500 19zM14 6.500l3.500 3.500"/>'),ZU=S('<path d="M6 6l12 12M18 6 6 18"/>'),PF=S('<path d="M5 5l8 7-8 7zM14 5l6 7-6 7"/>');
const hyp=Math.hypot,wink=a=>Math.atan2(Math.sin(a),Math.cos(a)),K='st_wille',les=()=>{try{return JSON.parse(localStorage.getItem(K)||'{}')||{}}catch(e){return{}}};
const DAT={},hol=(X,n)=>DAT[X.TL+n]??=fetch(`stadt/t/${X.TL}/${n}.json?v=34`).then(r=>r.ok?r.json():null).catch(()=>null);
// чего рядом искать: вид → слова-вещи улицы (viertel.js, worte)
const ART={brunnen:['brunnen'],tanne:['tanne'],mann:['mann'],baum:['baum','tanne'],laterne:['laterne'],halt:['halt','bushalt'],stand:['stand','kiosk','obststand','fischstand'],plakat:['saeule'],fluss:['fluss','bruecke','teich','steg'],eimer:['eimer'],briefkasten:['briefkasten'],taxi:['taxi'],rad:['rad'],schiff:['schiff','boot'],schwan:['schwan'],ampel:['ampel']},NAH={brunnen:2.7,tanne:3.2,fluss:2.6,schiff:4,stand:2.4,halt:2,taxi:2.4};
const GEHT={de:['geh*','ging*','lauf*','fahr*','komm*','muss','will','mocht*','wurd* gern*','spazier*','such*','brauch*','mach* mich auf','setz* mich in','schau* vorbei'],en:['go','going','walk*','head*','run*','drive','need','want','like to','love to','look* for','stop by','swing by','get to','take me','visit*']},FRAG={de:['wo ist','wo finde','wo gibt','wo liegt','wie komm*','wie find*','weg zu*','wissen sie wo','weisst du wo'],en:['where is','wheres','where can','where are','how do get','how can get','way to','know where']},NICHT={de:/\b(nicht|kein\w*|nie|niemals|lieber nicht)\b/i,en:/\b(not|don['’]?t|never|no longer|won['’]?t|can['’]?t)\b/i};
// слова ключа процесса, которые ничего не решают
const LEER_=new Set('ich will mochte muss kann mein meine meinen meinem einen eine ein einem einer der die das den dem des zum zur im in am an auf zu bitte mir mich und fur von was etwas gern wurde habe hab ist es bei mit aus i want to need a an the my for id like would some at on of and is it im have me can get do with from up'.split(' '));
const kern=k=>(norm(k).match(/[a-z0-9]+/g)||[]).filter(w=>!LEER_.has(w)).map(w=>w.length>6?w.slice(0,-2)+'*':w.length>3?w+'*':w);
// насколько точно узнано: сколько групп и какие длинные слова в них сработали
const wert=(G,s)=>G.reduce((n,g)=>n+3+Math.max(0,...g.filter(p=>trifft([[p]],s)).map(p=>p.replace(/[* ]/g,'').length)),0);
export async function wille(X,LT,lebt,G){const D=await hol(X,'wille');if(!D||!lebt())return;const{el,esc,tr,ui,St,B}=X,VI=G.VI(),ue=a=>a?.[ui==='ru'?2:1]||'',ru=ui==='ru'?1:0,SR=(window.SpeechRecognition||window.webkitSpeechRecognition)&&(()=>{try{return localStorage.getItem('st_mik')!=='0'}catch(e){return true}})(),hat=()=>les()[X.TL]||{};
  hol(X,'ablauf');document.querySelectorAll('#wille,#wlfx,#wlh,#wlw,#wlt').forEach(e=>e.remove());
  const k=el('button','gl'+(SR?'':' st'),SR?MIK:STI),fx=el('div',''),me=G.me;k.id='wille';fx.id='wlfx';k.setAttribute('aria-label',tr('Скажи, що робиш','Скажи, что делаешь'));document.body.append(fx,k);
  let an=0,nr=0,tief=0,tsoll=0,still_=0,tippe=null,naechst=X.TEST?5:26,dr=null,offen=null;const Z=new Set;
  const sperr=v=>{an=v;document.body.classList.toggle('wlan',!!v)};
  /* ── что рядом ── */
  const ab=q=>hyp(q.x-VI.p.x,q.z-VI.p.z),worte=a=>VI.worte.filter(w=>(ART[a]||[a]).includes(w.n)).map(w=>w.p);
  const leut=max=>[...LT.alle.filter(m=>m.z!=='tuer').map(m=>m.p),...B.leute.filter(p=>p.gast&&!p.weg)].filter((p,i,a)=>p.o.visible&&a.indexOf(p)===i&&ab(p.o.position)<max).sort((a,b)=>{const w=p=>{const q=p.o.position,s=Math.abs(wink(Math.atan2(-(q.x-VI.p.x),-(q.z-VI.p.z))-VI.gier));return ab(q)+(s>1?6:0)+(p.gast?14:0)};return w(a)-w(b)})[0]||null;
  const frei=(q,d)=>{const w0=Math.atan2(VI.p.x-q.x,VI.p.z-q.z);for(const r of[d,d+.7,d+1.5])for(const a of[0,.4,-.4,.8,-.8,1.3,-1.3,2,-2,3])if(VI.frei(q.x+Math.sin(w0+a)*r,q.z+Math.cos(w0+a)*r,.34))return V(q.x+Math.sin(w0+a)*r,0,q.z+Math.cos(w0+a)*r);return null};
  const bank=()=>{const L=VI.baenke().filter(b=>!B.leute.some(p=>p.o.visible&&hyp(p.o.position.x-b.x,p.o.position.z-b.z)<.6)).sort((a,b)=>ab(a)-ab(b));return L[0]};
  const laden=()=>G.wege().laeden.filter(q=>VI.frei(q.x,q.z,.3)).sort((a,b)=>ab(a)-ab(b))[0];
  const naechste=a=>{if(a==='person'){const p=leut(26);return p&&{v:p.o.position,p}}if(a==='bank'){const b=bank();return b&&{v:V(b.x,.5,b.z),b}}if(a==='laden'){const l=laden();return l&&{v:V(l.bx,1.4,l.bz),s:V(l.x,0,l.z)}}const q=worte(a).sort((x,y)=>ab(x)-ab(y))[0];return q&&{v:q}};
  /* ── движение: идти, повернуться, сесть ── */
  // дорога до точки; ученик сам пошёл в другую сторону — 0
  const lauf=(q,v=2.6)=>new Promise(ok=>{let f=0;VI.halt=false;VI.an_=null;VI.gehZu(q,{v}).then(()=>{f=1});const a=VI.auto,i=setInterval(()=>{if(VI.auto===a&&lebt())return;clearInterval(i);ok(lebt()?f:0)},90)});
  const dreh=(g,n,s=1.1)=>new Promise(ok=>{dr={g0:VI.gier,g,n0:VI.neig,n:n??VI.neig,t:0,s,ok}}),zuP=(q,s=.9,h=1.62)=>{const l=ab(q)||1;return dreh(VI.gier+wink(Math.atan2(-(q.x-VI.p.x),-(q.z-VI.p.z))-VI.gier),Math.max(-.7,Math.min(.8,Math.atan(((q.y||1.3)-h)/l))),s)};
  const vorn=(m,w=0)=>{const s=Math.sin(VI.gier+w),c=Math.cos(VI.gier+w);for(let l=m;l>.8;l-=.6){const q=V(VI.p.x-s*l,0,VI.p.z-c*l);if(VI.frei(q.x,q.z,.34)&&VI.sicht(VI.p,q))return q}for(const a of[.5,-.5,1,-1])for(let l=m;l>1.5;l-=1){const q=V(VI.p.x-Math.sin(VI.gier+w+a)*l,0,VI.p.z-Math.cos(VI.gier+w+a)*l);if(VI.frei(q.x,q.z,.34)&&VI.sicht(VI.p,q))return q}return null};
  const setz=async()=>{const b=bank();if(!b||ab(b)>60)return 0;const s=Math.sin(b.w),c=Math.cos(b.w);if(!await lauf(V(b.x+s*.95,0,b.z+c*.95)))return 0;await dreh(VI.gier+wink(b.w+Math.PI-VI.gier),-.03,1.2);const a=VI.p.clone(),e=V(b.x+s*.3,0,b.z+c*.3);tsoll=.46;let t=0;await new Promise(ok=>{const f=d=>{t=Math.min(1,t+d/.8);VI.p.lerpVectors(a,e,t);if(t>=1||!lebt()){weg_(f);ok()}};neu_(f)});return 1};
  const neu_=f=>{Z.add(f)},weg_=f=>{Z.delete(f)};
  /* ── то, что видно только ученику ── */
  const FX=(n,s=2600)=>{if(n==='ruettel'){B.cv?.animate([0,9,-8,6,-4,0].map((x,i)=>({transform:`translate(${x}px,${i%2?5:0}px) scale(1.03)`})),{duration:520});return}fx.className='';void fx.offsetWidth;fx.className=n;clearTimeout(fx.t);fx.t=setTimeout(()=>{fx.className=''},s)};
  const kugel=()=>{const m=new T.Mesh(new T.SphereGeometry(.055,14,10),new T.MeshStandardMaterial({color:'#f4f8ff',roughness:1}));VI.o.g.add(m);return m};
  const wurf=q=>new Promise(ok=>{const m=kugel(),a=V(VI.p.x-Math.sin(VI.gier)*.5,1.3-tief,VI.p.z-Math.cos(VI.gier)*.5),e=V(q.x,Math.max(1.2,q.y||1.4),q.z),l=a.distanceTo(e);let t=0;const f=d=>{t+=d*9/Math.max(3,l);m.position.lerpVectors(a,e,Math.min(1,t)).y+=Math.sin(Math.min(1,t)*Math.PI)*l*.09;if(t>=1){m.scale.setScalar(1+(t-1)*9);m.material.transparent=true;m.material.opacity=Math.max(0,1-(t-1)*3);if(t>1.35||!lebt()){weg_(f);VI.o.g.remove(m);ok()}}};neu_(f)});
  const fund=x=>{const a=vorn(1.5)||VI.p,m=x==='muenze'?new T.Mesh(new T.CylinderGeometry(.045,.045,.012,20),new T.MeshStandardMaterial({color:'#f2c14e',metalness:.8,roughness:.3})):new T.Group;if(x!=='muenze'){const M=new T.MeshStandardMaterial({color:'#b5283a',roughness:.95});for(const[w,h,d,X_,Z_,g]of[[.1,.035,.12,0,0,0],[.022,.028,.09,-.038,-.095,.1],[.022,.028,.1,-.013,-.1,0],[.022,.028,.095,.013,-.1,-.04],[.022,.028,.08,.038,-.09,-.12],[.026,.028,.075,.066,-.02,-.7]]){const q=new T.Mesh(new T.CapsuleGeometry(Math.min(w,d)/2,Math.max(w,d)-Math.min(w,d)*.7,4,10),M);q.rotation.set(Math.PI/2,0,g);q.scale.z=h/Math.min(w,d);q.position.set(X_,.02,Z_);m.add(q)}}m.position.set(a.x,.05,a.z);m.rotation.y=VI.gier+.4;VI.o.g.add(m);return new Promise(ok=>{let t=0;const e=()=>V(VI.p.x-Math.sin(VI.gier)*.45,1.1-tief,VI.p.z-Math.cos(VI.gier)*.45),f=d=>{t+=d;if(t>1.5){m.position.lerp(e(),1-Math.exp(-d*7))}if(t>2.3||!lebt()){weg_(f);VI.o.g.remove(m);ok()}};neu_(f)})};
  let hd=null;const handyWeg=()=>{const h=hd;hd=null;if(h){h.classList.remove('da');setTimeout(()=>h.remove(),400)}};
  const HB={mia:()=>`<i class="ab">M</i><b>Mia</b><em class="kl"></em>`,uhr:()=>{const d=new Date,l=X.TL==='de'?'de-DE':'en-US';return`<strong>${d.toLocaleTimeString(l,{hour:'numeric',minute:'2-digit'})}</strong><em lang="${X.TL}">${d.toLocaleDateString(l,{weekday:'long',day:'numeric',month:'long'})}</em>`},foto:()=>{let u='';try{B.r.render(B.s,B.c);u=B.r.domElement.toDataURL('image/jpeg',.72)}catch(e){}return`<div class="bi" style="background-image:url(${u})"></div>`},text:()=>`<b>Mia</b><p class="ich" lang="${X.TL}">${X.TL==='de'?'Bin gleich da!':'Be there in a bit!'}</p><p>👍</p>`,wetter:()=>`${S('<path d="M12 3v18M4.200 7.500l15.600 9M19.800 7.500l-15.600 9M9.500 4.500 12 7l2.500-2.500M9.500 19.500 12 17l2.500 2.500"/>')}<strong>${X.TL==='de'?'−2 °C':'28 °F'}</strong><em lang="${X.TL}">${X.TL==='de'?'leichter Schneefall':'light snow'}</em>`,musik:()=>`${S('<path d="M9 18V5l11-2v13M9 18a2.500 2.500 0 1 1-5 0 2.500 2.500 0 0 1 5 0zM20 16a2.500 2.500 0 1 1-5 0 2.500 2.500 0 0 1 5 0z"/>')}<em class="kl"></em>`,akku:()=>`<strong>7 %</strong><u class="akk"></u>`,stumm:()=>`${S('<path d="M6 16V11a6 6 0 0 1 9-5.200M18 10v6l1.500 2H8M10 20.500h4M4 4l16 16"/>')}<em lang="${X.TL}">${X.TL==='de'?'lautlos':'silent'}</em>`};
  const handy=n=>{handyWeg();const h=hd=el('div',n,`<div>${HB[n]?.()||''}</div>`);h.id='wlh';document.body.append(h);requestAnimationFrame(()=>requestAnimationFrame(()=>h.classList.add('da')))};
  /* ── места: дойти (можно сразу) и, если нужно, войти ── */
  const ortId=o=>X.IX[X.TL].find(x=>x[1]===o)?.[0]??(VI.neuN?.[o]?o:null);
  async function geh(o,t=VI.wo[o],nm=VI.name(o)){if(!t)return 0;if(ab(t.v)<2)return 1;const w=el('div','gl',`<b lang="${X.TL}">${esc(nm)}</b><button class="spr">${PF}<span>${tr('Одразу туди','Сразу туда')}</span></button>`);document.querySelector('#wlw')?.remove();w.id='wlw';if(ab(t.v)>7)document.body.append(w);VI.setzZiel(t,nm);let s=0;w.querySelector('button').onclick=async()=>{if(s)return;s=1;w.remove();await X.schw(1);if(!lebt())return;VI.p.set(t.v.x,0,t.v.z);VI.vx=VI.vz=0;if(t.nn)VI.gier=Math.atan2(t.nn.x,t.nn.z);VI.auto=null;await X.schw(0)};const r=await lauf(t.v,3.3);w.remove();if(s)await X.warte(.8);if(lebt())VI.setzZiel(null);if(!lebt()||!(r||s))return 0;if(t.nn)await zuP(V(t.p.x,1.6,t.p.z));return 1}
  async function rein(o){const id=ortId(o);if(id==null)return 0;if(VI.wo[o]){if(!await geh(o))return 0;const t=VI.wo[o];if(t.nn)VI.oeffne({x:t.p.x,z:t.p.z,nx:t.nn.x,nz:t.nn.z});await X.warte(.7)}if(!lebt())return 0;X.leer();raus();X.besuch(id);return'weg'}
  // куда идти глазами ученика: g прямо, l, r, z назад; 1 — далеко
  const richt=t=>{const L=VI.weg(VI.p,t.v),n=VI.laenge(VI.p,L),e=L.find(q=>ab(q)>5)||L[L.length-1],a=wink(Math.atan2(-(e.x-VI.p.x),-(e.z-VI.p.z))-VI.gier),b=Math.abs(a);return(b<.65?'g':b>2.35?'z':a<0?'r':'l')+(n>38?1:0)};
  /* ── одно действие: «zu:brunnen», «dreh:180», «fx:atem» … → 0 не вышло, 'weg' ушли с улицы ── */
  async function tat(a){const[n,x,y]=a.split(':');switch(n){
    case'vor':{const q=vorn(+x);if(!q){await dreh(VI.gier+Math.PI*.6,0);const r=vorn(+x);return r?lauf(r,+y||2.5):1}return lauf(q,+y||2.5).then(()=>1)}
    case'zurueck':{const s=Math.sin(VI.gier),c=Math.cos(VI.gier);for(let l=+x;l>.4;l-=.4){const q=V(VI.p.x+s*l,0,VI.p.z+c*l);if(!VI.frei(q.x,q.z,.34))continue;const p=VI.p.clone();let t=0;await new Promise(ok=>{const f=d=>{t=Math.min(1,t+d*1.1/l);VI.p.lerpVectors(p,q,t);if(t>=1||!lebt()){weg_(f);ok()}};neu_(f)});break}return 1}
    case'seite':{const q=vorn(1.6,x==='l'?Math.PI/2:-Math.PI/2);if(q){const p=VI.p.clone();let t=0;await new Promise(ok=>{const f=d=>{t=Math.min(1,t+d*1.4);VI.p.lerpVectors(p,q,t);if(t>=1||!lebt()){weg_(f);ok()}};neu_(f)})}return 1}
    case'zu':{const z=naechste(x);if(!z||ab(z.v)>(+y||70))return 0;const q=z.s||(z.p?null:frei(z.v,NAH[x]||1.5));if(z.p){if(!await lauf(frei(z.v,1.9)||z.v))return 0}else if(!q||(ab(q)>.6&&!await lauf(q)))return 0;await zuP(z.p?V(z.v.x,1.5,z.v.z):z.v);return 1}
    case'blick':{const z=naechste(x);if(!z||ab(z.v)>60)return 0;await zuP(z.p?V(z.v.x,1.5,z.v.z):z.v);return 1}
    case'dreh':await dreh(VI.gier+(+x)*Math.PI/180,0,Math.max(.8,Math.abs(+x)/130));return 1;
    case'kopf':await dreh(VI.gier,+x,1);return 1;
    case'um':await dreh(VI.gier+1.5,.05,1.5);await dreh(VI.gier-3,.05,2.4);await dreh(VI.gier+1.5,0,1.3);return 1;
    case'nick':for(let i=0;i<2;i++){await dreh(VI.gier,-.16,.28);await dreh(VI.gier,.02,.28)}return 1;
    case'schuettel':for(const s of[.16,-.32,.32,-.16])await dreh(VI.gier+s,VI.neig,.26);return 1;
    case'tief':tsoll=+x;await X.warte(.8);return 1;
    case'auf':tsoll=0;if(tief>.1){const q=vorn(1);if(q)await lauf(q)}return 1;
    case'sitz':return setz();
    case'huepf':for(let i=0;i<(+x||1);i++){tsoll=-.28;await X.warte(.22);tsoll=0;await X.warte(.26)}return 1;
    case'steh':VI.auto=null;VI.vx=VI.vz=0;VI.tasten.clear();return 1;
    case'fx':FX(x,+y||undefined);await X.warte(.5);return 1;
    case'fund':{const p=fund(x);tsoll=.8;await dreh(VI.gier,-.62,.9);await p;tsoll=0;return 1}
    case'handy':handy(x);await X.warte(.8);return 1;
    case'karte':document.querySelector('#gang .mini:not(.gross) canvas')?.onpointerup?.();return 1;
    case'wurf':{const z=naechste(x)||{v:vorn(7)||V(0,1,0)};await zuP(z.p?V(z.v.x,1.4,z.v.z):z.v.clone().setY(1.7),.6);FX('hand:'.slice(0,4),500);await wurf(z.p?V(z.v.x,1.3,z.v.z):z.v.clone().setY(1.6));return 1}
    case'taler':X.G.chip?.animate([{transform:'scale(1)'},{transform:'scale(1.25)'},{transform:'scale(1)'}],{duration:700});return 1;
    case'zahl':return X.G.minus(+x||1)?1:0;
    case'tram':VI.fahrt?.();return 1;
    case'geh':return geh(x);
    case'ort':return rein(x);
    case'heim':{if(!await geh('heim',{v:V(-3.2,0,-.45),p:V(-4.6,0,-.45),nn:V(1,0,0),id:'heim'},X.TL==='de'?'Zuhause':'Home'))return 0;raus();X.leer();X.zimmer();return'weg'}
    case'rede':{const p=leut(26);if(!p||!VI.beiTipp)return 0;const m=LT.alle.find(m=>m.p===p);if(!m)return 0;await zuP(V(p.o.position.x,1.4,p.o.position.z));LT.halt(p);await X.warte(.4);const h=p.kopf.getWorldPosition(V()),c=B.proj(h.setY(h.y*.6));sperr(0);X.leer();return VI.beiTipp(c.x,c.y)?'weg':0}
  }return 1}
  /* ── ответ мира ── */
  const er=t=>{X.satz(t,'').classList.add('wer_');return St.sprich(X.TL,t[0]).fertig},mia=t=>{if(!hd)handy('mia');X.satz(t,'Mia');return St.sprich(X.TL,t[0]).fertig};
  async function antwort(w,r){const[wer,gf,bew]=r,t=r[3];if(wer==='M')return mia(t);if(wer!=='P')return er(t);const p=leut(24);if(!p)return er(D.S.niemand);const fern=w.a.includes('fern');LT.halt(p);p.schau('du');if(fern){VI.auto=null;VI.halt=true;VI.an_=p;p.dreh(Math.atan2(VI.p.x-p.o.position.x,VI.p.z-p.o.position.z),450);await X.warte(.6)}else if(!await G.treffen(p,me))return;if(!lebt())return;p.laune=gf==='aerger'||gf==='wut'?0:.8;if(gf)p.gefuehl=gf;if(bew){const c=await p.spiel(bew,{mal:1});await X.warte(Math.min(1.5,c.duration*.6))}await X.redet(p,t);if(gf)setTimeout(()=>{p.gefuehl=null},1500);return p}
  const los=p=>{if(p&&p!==true&&p.o){LT.los(p);p.laune=.25}if(lebt())G.weiter()};
  /* ── что он хотел? ── */
  async function suche(s){const o=[];let b=null;const nein=NICHT[X.TL].test(s);for(const w of D.W){if(!trifft(w.m,s))continue;const n=wert(w.m,s);if(nein&&!w.m.some(g=>g.some(p=>/^(nicht|kein|not|dont|cant|nie|never)/.test(p)&&trifft([[p]],s))))continue;if(!b||n>b.n)b={n,w}}
    for(const q of D.O){if(!trifft([q.m],s))continue;const fr=trifft([FRAG[X.TL]],s);if(!fr&&!trifft([GEHT[X.TL]],s))continue;const n=wert([q.m],s)+(fr?12:4);if(!nein&&(!b||n>b.n))b={n,o:q,fr}}
    const A=X.ablauf&&(await hol(X,'ablauf'))?.A;if(A&&!nein)for(const a of A){let n=0;for(const ph of[...(a.k||[]),a.t?.[0]].filter(Boolean)){const k=kern(ph);if(!k.length||(k.length<2&&k[0].length<5)||!trifft(k.map(x=>[x]),s))continue;n=Math.max(n,wert(k.map(x=>[x]),s)+(k.length>1?4:0))}if(n&&b?.w&&/^(tun|will)$/.test(b.w.th))n+=5;if(n&&(!b||n>b.n))b={n,a}}
    return b||(nein?{nein:1}:null)}
  const merke=(id,wort)=>{const o=les(),h=o[X.TL]??={},neu=!h[id];h[id]=(h[id]||0)+1;try{localStorage.setItem(K,JSON.stringify(o))}catch(e){}if(wort)X.W.merk(wort,1,X.SIT.auftrag);if(neu)X.G.plus(1);X.W.sichern();return neu};
  // тонкость слова и счёт — под ответом мира; касание убирает
  async function nuance(n,neu){if(!lebt())return;if(n||neu){const z=Object.keys(hat()).length,e=el('div','gl wln',`${n?`<span>${esc(n[ru]).replace(/^([^—]{2,40}) — /,`<b>$1</b> — `)}</span>`:''}${neu?`<i>★ ${z}</i>`:''}`);X.unten().append(e);await new Promise(ok=>{X.unten().onclick=ev=>{if(!ev.target.closest('.rei'))ok()};setTimeout(ok,X.TEST?500:Math.min(6500,2200+(n?.[ru].length||0)*45));const i=setInterval(()=>{if(!e.isConnected||!lebt()){clearInterval(i);ok()}},200)});X.unten().onclick=null}if(lebt())X.leer()}
  async function mache(f,r){const muster=(l)=>r.H?.length||r.U?.length?l:null;
    if(f.a){const w=f.a;if(!await gesagt(X,me,r,null))return;merke('abl_'+w.id,null);sperr(0);raus();X.leer();X.ablauf(w.id);return'weg'}
    if(f.o){const q=f.o,t=VI.wo[q.o],auf=X.TL==='de'?`Auf ${q.p[0]}!`:`Off ${q.p[0]}!`;if(!await gesagt(X,me,r,null))return;
      if(f.fr){const PD=await hol(X,'passant'),p=t&&leut(26);if(!t)return er(D.S.fehlt).then(()=>nuance(null,0));const R=PD?.R?.sie?.[richt(t)];if(p&&R){LT.halt(p);if(!await G.treffen(p,me))return;const d=richt(t)[0];if(d!=='g')p.spiel(d==='l'&&p.sex==='m'?'zeigl':'zeigr',{mal:1});const R2=PD.R.sie[richt(t)];await X.redet(p,R2);await nuance(D.S.fragn,merke('frag_'+q.o,q.p[0]));los(p)}else{await er(D.S.niemand);await nuance(null,merke('frag_'+q.o,q.p[0]))}if(!lebt())return;VI.setzZiel(t,VI.name(q.o));let L=null,n=0;const w=VI.weiseL=()=>{if(ab(t.v)<3){VI.weiseL=null;VI.setzZiel(null);return[]}if(!L||++n%24===0)L=VI.weg(VI.p,t.v);return L};return}
      const neu=merke('geh_'+q.o,q.p[0]);er([auf,`Гайда ${q.p[1]}!`,`Вперёд ${q.p[2]}!`]);const g=geh(q.o),a=/^(zum|zur|ins|in|an|auf)\b/.exec(q.p[0])?.[1],n=X.TL==='de'?D.S['n_'+(a||'zum')]:D.S.n_to;await X.warte(2);await nuance(n,neu);sperr(0);if(!t){const id=ortId(q.o);if(id!=null){raus();X.besuch(id);return'weg'}return}await g;return}
    const w=f.w;if(!await gesagt(X,me,r,muster(w.l[0])))return;const neu=!hat()[w.id];
    // мир делает; уходит в другое место — сначала ответ, потом дорога
    const fort=w.a.find(a=>/^(ort|heim|rede|geh)/.test(a)),vor_=w.a.filter(a=>a!==fort&&a!=='fern');X.leer();
    if(vor_.some(a=>/^(zu|vor|sitz|zurueck)/.test(a)))VI.halt=false;let ok=1;for(const a of vor_){ok=await tat(a);if(!lebt())return;if(!ok)break}
    if(!ok){await er(D.S.fehlt);await nuance(w.n,0);return}
    const p=w.r?await antwort(w,w.r):null;if(!lebt())return;await nuance(w.n,merke(w.id,w.k));handyWeg();fx.className='';los(p);if(!lebt())return;if(VI.neig>.25||VI.neig<-.3)dreh(VI.gier,0,1.2);
    if(fort){sperr(0);const e=await tat(fort);if(e==='weg')return'weg';if(!e&&lebt()&&/^rede/.test(fort)){await er(D.S.niemand);await nuance(null,0)}}}
  /* ── понятно сказано, но мир этого не умеет: добрый ответ и похожее, что он умеет ── */
  async function nichts(r,f){if(!await gesagt(X,me,r,null))return;const gut=!r.U?.length;await er(f?.nein?D.S.lass:X.misch(gut?D.S.gut:D.S.fremd)[0]);if(!lebt())return;if(f?.nein){await nuance(null,0);return}
    const T_=(norm(r.t).match(/[a-z]{4,}/g)||[]).filter(w=>!LEER_.has(w)&&!/^(mein|dein|eine|dies|the|that|this|want|going)/.test(w)).map(w=>w.slice(0,5)),L=D.W.map(w=>[nahe(w.m,r.t)*2+T_.filter(t=>norm(w.l[0][0]).includes(t)).length+(w.h&&umher().includes(w.h)?.4:0)+Math.random()*.2,w]).sort((a,b)=>b[0]-a[0]).slice(0,3).map(x=>x[1]),b=el('div','fk wlf');const wahl=new Promise(ok=>{for(const w of L){const c=el('button','',`<span lang="${X.TL}">${esc(w.l[0][0])}</span>`);c.onclick=()=>ok(w.l[0][0]);b.append(c)}const i=setInterval(()=>{if(!b.isConnected||!lebt()){clearInterval(i);ok(null)}},250);setTimeout(()=>ok(null),X.TEST?6000:14000)});b.style.justifyContent='center';X.unten().append(b);const s=await wahl;if(!lebt())return;X.leer();return s}
  /* ── намерения к тому, что рядом ── */
  const umher=()=>{const U=[];if(leut(9))U.push('person');const b=bank();if(b&&ab(b)<9)U.push('bank');const l=laden();if(l&&ab(l)<5)U.push('laden');for(const a in ART)if(worte(a).some(q=>ab(q)<(a==='fluss'?14:9)))U.push(a);return U};
  const vorschlag=n=>{const U=umher(),h=hat(),L=X.misch(D.W.filter(w=>!h[w.id])),a=[];for(const u of U){const w=L.find(w=>w.h===u&&!a.includes(w));if(w)a.push(w)}const v=X.misch(a).slice(0,Math.max(1,n-1));for(const w of L)if(v.length<n&&!w.h&&!v.includes(w))v.push(w);return v};
  async function auf(text=''){if(an||!lebt()||X.unten().children.length)return;sperr(1);tippWeg();VI.auto=null;const ich=++nr;let s=text;   // новое намерение прямо в дороге отменяет прежнее
    try{for(;;){X.leer();const o=el('div','wlp'),z=Object.keys(hat()).length,kopf=el('div','wlk',`<b>${tr('Що ти зробиш?','Что ты сделаешь?')}</b>${z?`<i>★ ${z}</i>`:''}<button aria-label="${tr('Закрити','Закрыть')}">${ZU}</button>`);o.append(kopf);X.unten().append(o);kopf.querySelector('button').onclick=()=>{offen?.();X.leer()};
        const h=hoeren(X,me,{halter:o,text:s,tipps:s?[]:vorschlag(innerWidth<760?2:3).map(w=>w.l[0][0]),platz:X.TL==='de'?'Ich …':'I …'});offen=()=>o.querySelector('.frei')?._zu?.(null);const r=await h;offen=null;if(!lebt())return;if(!r)break;
        const f=await suche(r.t)||(norm(r.t)!==norm(r.roh)?await suche(r.roh):null);if(!lebt())return;X.leer();
        if(f&&!f.nein){if(await mache(f,r)==='weg')return;break}
        const w=await nichts(r,f);if(!lebt())return;if(!w)break;s=w}
    }finally{if(ich===nr){sperr(0);if(lebt())X.leer();handyWeg()}still_=0;naechst=X.TEST?8:50}}
  /* ── подсказка по бездействию ── */
  const tippWeg=()=>{tippe?.remove();tippe=null};
  const tipp=()=>{const w=vorschlag(1)[0];if(!w)return;const e=tippe=el('button','gl',`<b lang="${X.TL}">${esc(w.l[0][0])}</b><small>${esc(ue(w.l[0]))}</small>`);e.id='wlt';e.onclick=()=>auf(w.l[0][0]);document.body.append(e);setTimeout(()=>{if(tippe===e)tippWeg()},X.TEST?6000:11000)};
  const raus=()=>{tippWeg();handyWeg();document.querySelector('#wlw')?.remove();document.body.classList.remove('wlan')};
  const taste=e=>{if(e.key!=='Enter'||e.repeat||an||VI.halt||document.activeElement&&document.activeElement!==document.body||document.querySelector('#beutel,#journal,#miss,#zeit,#plan'))return;e.preventDefault();auf()};addEventListener('keydown',taste);
  k.onclick=()=>auf();X.wille=auf;
  const tick=d=>{if(!lebt()){B.tick=B.tick.filter(f=>f!==tick);removeEventListener('keydown',taste);raus();k.remove();fx.remove();return}
    for(const f of[...Z])f(d);if(dr){const e=dr;e.t=Math.min(1,e.t+d/e.s);const q=e.t*e.t*(3-2*e.t);VI.gier=wink(e.g0+(e.g-e.g0)*q);VI.neig=e.n0+(e.n-e.n0)*q;VI.ruhig=0;if(e.t>=1){dr=null;e.ok()}}
    if(!an&&VI.v>.5&&tsoll)tsoll=0;tief+=(tsoll-tief)*(1-Math.exp(-d*(tsoll<0||tief<0?14:5)));if(Math.abs(tief)>.004){B.cam.p.y-=tief;B.cam.b.y-=tief}
    const voll=X.unten().children.length>0||VI.halt;k.classList.toggle('weg',!!an||voll);if(an||voll||VI.v>.15||VI.auto||tief>.1&&still_<0){still_=0;if(tippe&&(an||voll||VI.v>.6))tippWeg()}else if((still_+=d)>naechst&&!tippe){still_=0;naechst=X.TEST?12:70;tipp()}};
  B.tick.push(tick)}
