/* Комната ученика (29.12.2026): Мия просит переставить вещи — «Stell die Lampe auf den Tisch!», потом спрашивает «Wo steht die Lampe jetzt?», потом командует ученик, а вещь летит сама.
   После просьб — свободная расстановка. Порядок хранится в sd_stadt_z {t, v:{de,en}, L:[[предмет, опора, x, z, на чём, свет]]}. Фразы — tools/stadt/zimmer.txt, движок предметов — ding.js. */
import{Dinge,TRAG}from'./ding.js?v=13';
const K='sd_stadt_z',lies=()=>{try{return JSON.parse(localStorage.getItem(K)||'')||{}}catch(e){return{}}};
export const besuche=tl=>(lies().v||{})[tl]||0;
export async function zimmer(X){
  const{B,TL,ui,tr,W,G,St,Ko,SIT,TEST,el,esc,satz,redet,wahl,leer,pause,warte,ping,wieBitte,mensch,kopf,fort,einst,schw,alleWeg,klang,ist,karte,IX,hoch}=X,ue=a=>a[ui==='ru'?2:1];
  St.still();klang(0);leer();document.querySelector('#punkte').innerHTML='';await schw(1);alleWeg();const[o,Z]=await Promise.all([B.zeig('zimmer'),fetch(`stadt/t/${TL}/zimmer.json?v=13`).then(r=>r.json())]);if(!ist())return;
  einst(0);document.body.classList.add('zm');const S=lies();S.v=S.v||{};const nr=S.v[TL]||0,V_=Z.v[nr],D=new Dinge(B,o);window.DD=D;const N=V_?V_.b.length*1+1:0;kopf(tr('Моя кімната','Моя комната'),V_?`${nr+1}/${Z.v.length}`:'',N,0);
  const weg=()=>{document.body.classList.remove('zm');D.weg();document.querySelector('#nm')?.remove()},sag=k=>{const L=Z.m[k];return L[Math.random()*L.length|0]};
  const sichern=()=>{const s=lies();s.t=Date.now();s.v=S.v;s.L=D.stand();try{localStorage.setItem(K,JSON.stringify(s))}catch(e){}Ko.melde()};
  // Мия у дальней стены: место под ней занято
  const mx=hoch()?-.1:-.3,mz=-5.1,m=await mensch('female-adult-11','Mia');m.stell(mx,mz,.05);await m.spiel('idle',{ein:0});D.sperr=[{x:mx,z:mz,rx:.27,rz:.24}];m.schau('du');
  for(const pass of[0,1])for(const[n,f,x,z,tg,li]of S.L||[]){if(!tg===!pass)continue;const q=tg&&D.finde(tg),t=await D.neu(n,q?null:f||'boden',x,z,q);if(t)t.licht=li??t.licht}
  // вещи прежних визитов, если ученик пришёл с другим языком или на новом устройстве
  const spaeter=[];for(let i=0;i<nr&&i<Z.v.length;i++)for(const n of Z.v[i].neu)if(!D.finde(n)){await D.neu(n,'boden');for(const b of[Z.v[i].i,...Z.v[i].b])if(b.n===n){spaeter.push(b);break}}
  if(!ist())return weg();
  const wort=n=>Z.w[n],name=(t,s=1)=>{document.querySelector('#nm')?.remove();const w=wort(t.n);if(!w)return;const e=el('div','gl',`<b lang="${TL}">${X.art(w[0])}</b><small>${esc(ue(w))}</small>`);e.id='nm';document.body.append(e);const f=()=>{if(!e.isConnected)return;const q=t.p.clone();q.y+=t.y+t.j.h*(1-t.j.fu)+.06;const p=B.proj(q);e.style.left=Math.max(e.offsetWidth/2+8,Math.min(innerWidth-e.offsetWidth/2-8,p.x))+'px';e.style.top=Math.max(64,p.y)+'px';requestAnimationFrame(f)};f();if(s)St.sprich(TL,w[0]);return e};
  const orte=(b,fest)=>{const t=D.finde(b.n);if(b.r==='fl'){if(!fest&&b.z.includes('fach'))D.raeume(t);const C=D.F.filter(f=>b.z.split(',').includes(f.id)&&(!f.max||t.j.h<=f.max)).map(F=>[F,D.frei(t,F,F.mx,F.mz)]).filter(c=>c[1]).sort((a,c)=>Math.hypot(a[1][0]-a[0].mx,a[1][1]-a[0].mz)-Math.hypot(c[1][0]-c[0].mx,c[1][1]-c[0].mz)),F=C.length?C[0][0]:D.F.find(f=>b.z.split(',').includes(f.id)),q=C.length?C[0][1]:[F.mx,F.mz];return{F,x:q[0],z:q[1],y:F.y}}if(b.r==='ort'){const[x,z]=b.z.split(',').map(Number),F=D.F.find(f=>f.id==='boden'),q=D.frei(t,F,x,z)||[x,z];return{F,x:q[0],z:q[1],y:0}}
    const q=D.finde(b.z);if(b.r==='auf')return{F:q.fl,x:q.p.x,z:q.p.z+TRAG[q.n][1],y:q.p.y+TRAG[q.n][0],trag:q};const k={neben:[q.rx+t.rx+.05,0],vor:[0,q.rz+t.rz+.05],hinter:[0,-q.rz-t.rz-.05]}[b.r];let f=null;for(const s of b.r==='neben'?[1,-1]:[1]){f=D.frei(t,q.fl,q.p.x+k[0]*s,q.p.z+k[1],.25);if(f)break}if(!f&&fest){for(const F of[q.fl,...D.F]){f=D.frei(t,F,F===q.fl?q.p.x:F.mx,F===q.fl?q.p.z:F.mz,2.4);if(f)return{F,x:f[0],z:f[1],y:F.y}}}return{F:q.fl,x:f?f[0]:q.p.x+k[0],z:f?f[1]:q.p.z+k[1],y:q.fl.y}};
  for(const b of spaeter){if(!['fl','ort'].includes(b.r)&&!D.finde(b.z))continue;const t=D.finde(b.n),q=orte(b,1);t.fl=q.F;t.trag=q.trag||null;t.p.set(q.x,q.y,q.z);t.z.copy(t.p)}if(spaeter.length)sichern();
  // взгляд плавно к точке, если её не видно (телефон)
  const blick=(x,y,z)=>{const p=B.proj(D.L[0].p.clone().set(x,y,z)),rand=Math.min(90,innerWidth*.2);if(p.x>rand&&p.x<innerWidth-rand||B.rand<.02)return;const a=B.schau,e=Math.max(-B.rand,Math.min(B.rand,a+(p.x-innerWidth/2)/innerWidth*2));let t=0;const f=d=>{if(D.h){B.tick=B.tick.filter(x=>x!==f);return}t=Math.min(1,t+d*1.8);B.schau=a+(e-a)*t*t*(3-2*t);if(t>=1)B.tick=B.tick.filter(x=>x!==f)};B.tick.push(f)};
  const stimmt=b=>{const t=D.finde(b.n);if(!t)return false;if(b.r==='fl')return!t.trag&&b.z.split(',').includes(t.fl.id);if(b.r==='ort'){const[x,z,r]=b.z.split(',').map(Number);return!t.trag&&t.fl.id==='boden'&&Math.hypot(t.z.x-x,(t.z.z-z)*.8)<r}const q=D.finde(b.z);return!!q&&(b.r==='auf'?t.trag===q:D.bei(t,q)[b.r])};
  const tipp=b=>{const t=D.finde(b.n),q=orte(b);D.tipp={x:q.x,y:q.y,z:q.z,b:t.rx,t:t.rz};t.zeig=1;blick(q.x,q.y,q.z)},ruhig=b=>{D.tipp=null;const t=D.finde(b.n);if(t)t.zeig=0};
  const antw=(L,ok_)=>new Promise(ok=>{let f=0;const b=wahl(X.misch(L).map(a=>({ok:a[0],h:`<span lang="${TL}">${esc(a[1])}</span>`,f:k=>{if(b.classList.contains('fest'))return;if(a[0]){k.className='ja';k.innerHTML+=`<small>${esc(ui==='ru'?a[3]:a[2])}</small>`;b.classList.add('fest');ping();St.sprich(TL,a[1]).fertig.then(()=>ok(f))}else if(!k.className){f++;k.className='nein';k.innerHTML+=`<small>${esc(ui==='ru'?a[5]:a[4])}</small>`;wieBitte(m)}}})))});
  let na=null;D.beiNimm=t=>{na=name(t,0);m.schau(t.p)};D.beiTipp=t=>{name(t);W.merk(wort(t.n)[0],1,SIT.ding);const e=document.querySelector('#nm');setTimeout(()=>e?.remove(),2200)};
  let warteAb=null;D.beiAb=(t,ok)=>{setTimeout(()=>{if(na)na.remove()},700);m.schau('du');sichern();if(ok&&warteAb)setTimeout(()=>warteAb&&warteAb(t),TEST?120:520)};
  await schw(0);if(!ist())return weg();m.laune=.9;await redet(m,sag('hallo'));if(!ist())return weg();
  let gut=0,alle=0;const t0=G.a.s;
  if(V_){
    // новые вещи падают на пол
    {let i=0;for(const n of V_.neu)if(!D.finde(n)){const t=await D.neu(n,'boden',-.35+.45*i++,-3.05);t.y=1.1;t.fall=1;await warte(.45);if(!ist())return weg()}await pause(700);sichern()}
    for(let i=0;i<V_.b.length;i++){const b=V_.b[i],t=D.finde(b.n);let f=0;if(!stimmt(b)){leer();blick(t.p.x,t.p.y,t.p.z);await redet(m,b.t);if(!ist())return weg();m.spiel('listen',{ein:.5});const hilfe=setTimeout(()=>{f<2&&tipp(b)},TEST?9e5:16000);
        await new Promise(ok=>{warteAb=t=>{if(!ist())return ok();if(t.n!==b.n)return;if(stimmt(b)){warteAb=null;ok();return}f++;ping(0);m.laune=.1;m.spiel('nein',{mal:1}).then(()=>setTimeout(()=>m.ruhe(),1500));const s=sag('nein');zeileWie(s);if(f>1)tipp(b)};X.abbruch(ok)});clearTimeout(hilfe);ruhig(b);if(!ist())return weg();alle++;if(!f){gut++;G.plus(1)}W.merk(wort(b.n)[0],!f,SIT.auftrag);ping();m.laune=.9;m.spiel('ja',{mal:1});await redet(m,sag('gut'));await pause(500);if(!ist())return weg()}
      if(b.f){D.an=false;m.schau(t.p);await redet(m,b.f);if(!ist())return weg();const g=await antw(b.a);D.an=true;alle++;if(!g){gut++;G.plus(1)}W.merk(wort(b.n)[0],!g,SIT.satz);m.schau('du');await pause(700);if(!ist())return weg()}
      sichern();W.sichern();fort(i+1)}
    // теперь командует ученик
    {const b=V_.i,t=D.finde(b.n);D.an=false;t.zeig=1;await redet(m,sag('jetzt'));if(!ist())return weg();const q=orte(b);tipp(b);const g=await antw(b.s);alle++;if(!g){gut++;G.plus(1)}W.merk(wort(b.n)[0],!g,SIT.form);leer();ruhig(b);m.schau(t.p);await D.trage(t,q.F,q.x,q.z,q.trag);m.schau('du');D.an=true;await warte(.5);if(!ist())return weg();sichern()}
    S.v[TL]=nr+1;sichern();W.sichern();fort(N);m.laune=1;await redet(m,sag('ende'));if(!ist())return weg();await pause(900);leer()}
  // свободная расстановка
  const f=el('div','gl karte zk',`<div class="txt"><h3>${V_?`${gut}/${alle} · ${X.MUENZE}${G.a.s-t0}`:tr('Став, як подобається','Ставь, как нравится')}</h3></div>`),kn=el('div','tu'),a=el('button','neben',tr('У місто','В город')),b2=el('button','haupt',tr('Ще з Мією','Ещё с Мией'));kn.append(a);if((S.v[TL]||0)<Z.v.length)kn.append(b2);f.append(kn);unten_().append(f);function unten_(){return document.querySelector('#unten')}
  const r=await new Promise(ok=>{a.onclick=()=>ok(0);b2.onclick=()=>ok(1);X.abbruch(()=>ok(-1))});sichern();weg();leer();if(r<0||!ist())return;return r?X.nochmal():karte();
  function zeileWie(s){const z=document.querySelector('.satz');if(!z)return;z.querySelector('.wie')?.remove();z.append(el('span','wie',`<b lang="${TL}">${esc(s[0])}</b> <small>${esc(ue(s))}</small>`));if(St.hat(TL,s[0])){const a=St.sprich(TL,s[0]);m.sag(s[0],a.audio,{dauer:a.dauer});a.fertig.then(()=>m.still())}}
}
