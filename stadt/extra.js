// Два занятия, где вежливость меняет происходящее (extra.txt): «Торг у прилавка» — цена живая: вежливо и верно — падает, грубо или невыгодно — растёт;
// «Гости дома» — житель города приходит в гости, пять шагов от двери до двери, его настроение видно. geh('basar'|'gaeste',{wo,uhr,weiter,nr}) → 'ok' | 'weg'
export function extra(X){
  const{el,esc,tr,ui,St,SIT,G,misch,ping,warte,pause,redet,leer,unten,thema,stellen,PL,hoch,zN,nah,einst,kopf,schw,alleWeg,mensch,MUENZE}=X,FD={},r_=ui==='ru'?1:0,ue=a=>a[ui==='ru'?2:1]||'',de=()=>X.TL==='de',NK='st_ex';
  const daten=async()=>FD[X.TL]??=await fetch(`stadt/t/${X.TL}/extra.json?v=31`).then(r=>r.json());
  // истории идут по кругу, каждая — своя для языка
  const zahl=k=>{try{return(JSON.parse(localStorage.getItem(NK)||'{}')||{})[X.TL+k]||0}catch(e){return 0}},zahlM=k=>{try{const o=JSON.parse(localStorage.getItem(NK)||'{}')||{};o[X.TL+k]=(o[X.TL+k]||0)+1;localStorage.setItem(NK,JSON.stringify(o))}catch(e){}};
  const euro=n=>de()?`${n} €`:`€${n}`,NAME={basar:['Handeln','Haggling'],gaeste:['Besuch','A guest']},AUF={basar:['Збий ціну: чемно й без помилок','Сбей цену: вежливо и без ошибок'],gaeste:['До тебе гість. Прийми його привітно','К тебе гость. Прими его приветливо']};
  // табличка в углу: цена с картинкой вещи или лицо гостя; исчезает сама, если ученик ушёл
  function tafel(me,cls,html){document.querySelector('#exk')?.remove();const t=el('div','gl '+cls,html);t.id='exk';document.body.append(t);const iv=setInterval(()=>{if(me!==X.lauf||!t.isConnected){clearInterval(iv);t.remove()}},250);return t}
  function preisschild(me,H){const t=tafel(me,'preis',`<i style="background-image:url(stadt/w/${H.bild}.webp)"></i><div><b>${euro(H.p)}</b><s></s></div>`),b=t.querySelector('b'),s=t.querySelector('s');let p=H.p,iv=0;
    return{get p(){return p},setz(d){if(!d)return;const a=p,z=p+=d,t0=performance.now();clearInterval(iv);t.classList.remove('ab','auf');void t.offsetWidth;t.classList.add(d<0?'ab':'auf');s.textContent=z<H.p?euro(H.p):'';const f=el('em','',`${d<0?'−':'+'}${Math.abs(d)}`);t.append(f);setTimeout(()=>f.remove(),1700);
      iv=setInterval(()=>{const k=Math.min(1,(performance.now()-t0)/750);b.textContent=euro(Math.round(a+(z-a)*(1-(1-k)**3)));if(k>=1){clearInterval(iv);setTimeout(()=>t.classList.remove('ab','auf'),700)}},40)},weg(){t.remove()}}}
  const gesicht=m=>`<svg viewBox="0 0 24 24" class="${m>.62?'g':m>.34?'m':'s'}"><circle cx="12" cy="12" r="10"/><path d="M8.600 9.200v1M15.400 9.200v1M7.600 15Q12 ${(15+(m-.42)*8).toFixed(1)} 16.400 15"/></svg>`;
  function stimmung(me){let m=.6;const t=tafel(me,'stim',gesicht(m));return{get m(){return m},setz(d){m=Math.max(0,Math.min(1,m+d));t.innerHTML=gesicht(m);t.classList.remove('ab','auf');void t.offsetWidth;t.classList.add(d>0?'ab':'auf')},weg(){t.remove()}}}
  // одна реплика жителя → ответ ученика. a: [1 верно | 0 ошибка формы | 2 верно, но грубо, фраза, uk, ru, …]; после грубости житель отвечает (folge), и ту же ситуацию надо исправить
  async function runde(w,s,me,laune,folge){let f=0,grob=0,L=misch(s.a);const R=s.a.find(a=>a[0]===1),sagt=async t=>{await redet(w,t);return me===X.lauf};w.laune=laune();if(!await sagt(s.t))return null;
    while(true){w.spiel('listen',{ein:.5});const a=await new Promise(ok=>{const b=X.wahl(L.map(a=>({ok:a[0]===1?1:0,h:`<span lang="${X.TL}">${esc(a[1])}</span>`,f:async k=>{if(b.classList.contains('fest')||k.className)return;if(!a[0]){f++;L=L.filter(x=>x!==a);await X.erklaer(w,b,k,a[1],R[1],ui==='ru'?a[5]:a[4]);if(me===X.lauf)w.laune=laune();return}
        k.className=a[0]===1?'ja':'grob';k.innerHTML+=`<small>${esc(ue(a.slice(1)))}</small>`;b.classList.add('fest');if(a[0]===1){ping();w.laune=.85}else w.laune=.05;St.sprich(X.TL,a[1]).fertig.then(()=>ok(a))}})));[...b.children].forEach((k,i)=>k.dataset.a=L[i][0])});
      if(me!==X.lauf)return null;if(a[0]===1){w.spiel('ja',{mal:1});await pause(550);leer();return{f,grob}}
      grob++;L=L.filter(x=>x!==a);await pause(500);leer();folge(a);w.laune=0;w.spiel('nein',{mal:1});await warte(.5);if(me!==X.lauf)return null;w.laune=.03;if(!await sagt(s.x))return null;w.laune=laune()}}
  // вход: место, житель издалека подходит к ученику
  async function auftritt(me,art,H,o,n){const z=await thema(H.o);await schw(1);X.klang(0);alleWeg();const ort=await X.B.zeig(z.ort),p0=PL[z.ort]||stellen(ort),w=await mensch(H.wer[0],H.wer[1]);if(me!==X.lauf)return null;kopf(NAME[art][de()?0:1],o.uhr||'',n,0);w.stell(p0.v[0],p0.v[1],0);X.dazu(w);await w.spiel('idle',{ein:0});X.B.schritt(.01,1);einst(hoch()?.3:.2);const wx=hoch()?0:p0.w[0],wz=hoch()?zN():p0.w[1];return{w,ort,wz,hin:async()=>{nah(w,wz);w.schau('du');await Promise.race([w.geh([[wx,wz]],{ende:-.04}),warte(4)]);nah(w,wz);return me===X.lauf}}}
  const auftrag=async t=>{const k=el('div','gl aufg',`<i>★</i><span>${esc(t)}</span>`);unten().append(k);await pause(1900);k.remove()};
  // итог: дальше — в день или на карту; ещё — следующая история
  const ergebnis=(h,bild,sub,R,o,mehr)=>new Promise(ok=>{leer();const e=el('div','gl erg exe',`${bild}<h2 lang="${X.TL}">${esc(h)}</h2><p>${sub}</p><div class="rh">${R.map(([b,s])=>`<div><b>${b}</b><span>${s}</span></div>`).join('')}</div>`),k=el('div','kn'),b=el('button','haupt',o.weiter||tr('Далі','Дальше'));b.onclick=()=>ok(0);if(!o.weiter){const a=el('button','neben',mehr);a.onclick=()=>ok(1);k.append(a)}k.append(b);e.append(k);unten().append(e)});
  /* ── торг ── */
  async function basar(o){const me=X.neu(o.wo||'ab=basar'),D=(await daten()).b,H=D[(o.nr??zahl('b'))%D.length],n=H.s.length,A=await auftritt(me,'basar',H,o,n);if(!A)return'weg';const{w,ort}=A,t0=G.a.s;
    // сначала — сама вещь: где она лежит и как называется
    if(H.d){einst(0);const P=X.punkte([H.d],ort);await schw(0);if(me!==X.lauf)return P.weg(),'weg';P[0].b.classList.add('zeig');await warte(.5);await St.sprich(X.TL,H.w[0]).fertig;await pause(900);P.weg();if(me!==X.lauf)return'weg';X.B.schau=0;einst(hoch()?.3:.2)}else await schw(0);
    if(!await A.hin())return'weg';await auftrag(AUF.basar[r_]);if(me!==X.lauf)return'weg';const P=preisschild(me,H);let la=.5,gut=0,grob=0;
    for(let i=0;i<n;i++){const s=H.s[i];if(i&&s.p){P.setz(s.p);la=Math.min(.8,la+.1)}const r=await runde(w,s,me,()=>la,a=>{la=Math.max(.12,la-.3);P.setz(a[4])});if(!r)return'weg';if(!r.f&&!r.grob){gut++;G.plus(1)}grob+=r.grob;X.fort(i+1)}
    w.laune=.95;await redet(w,H.z);if(me!==X.lauf)return'weg';w.spiel('wink',{mal:1});await pause(800);if(me!==X.lauf)return'weg';const ge=H.p-P.p;P.weg();X.W.merk(H.w[0],gut>1,SIT.gespraech);G.plus(2+(grob?0:2));if((X.IX.waren||[]).some(x=>x[1]===H.n))G.kauf(H.n);X.W.sichern();if(o.nr==null)zahlM('b');
    const m=await ergebnis(de()?'Abgemacht!':"It's a deal!",`<i class="ding" style="background-image:url(stadt/w/${H.bild}.webp)"></i>`,`<span lang="${X.TL}">${esc(H.w[0])}</span> · ${esc(ue(H.w))}`,[[euro(P.p),tr('ціна','цена')],[euro(Math.max(0,ge)),tr('зекономлено','сэкономлено')],[MUENZE+(G.a.s-t0),'Taler']],o,tr('Ще одна річ','Ещё одна вещь'));if(me!==X.lauf)return'weg';leer();return m?basar({...o,nr:undefined}):'ok'}
  /* ── гости ── */
  const klingel=()=>{ping();setTimeout(()=>ping(),380)};
  async function gaeste(o){const me=X.neu(o.wo||'ab=gaeste'),D=(await daten()).g,H=D[(o.nr??zahl('g'))%D.length],n=H.s.length,A=await auftritt(me,'gaeste',H,o,n);if(!A)return'weg';const{w}=A,t0=G.a.s;w.o.visible=false;await schw(0);if(me!==X.lauf)return'weg';klingel();await auftrag(AUF.gaeste[r_]);if(me!==X.lauf)return'weg';w.o.visible=true;if(!await A.hin())return'weg';w.laune=.7;w.spiel('wink',{mal:1});await warte(.8);if(me!==X.lauf)return'weg';
    const M=stimmung(me);let gut=0,grob=0;for(let i=0;i<n;i++){const r=await runde(w,H.s[i],me,()=>M.m*.9,()=>M.setz(-.38));if(!r)return'weg';if(!r.f&&!r.grob){gut++;G.plus(1)}grob+=r.grob;M.setz(r.grob?.14:.1);X.fort(i+1)}
    w.laune=Math.max(.5,M.m);await redet(w,H.z);if(me!==X.lauf)return'weg';w.spiel('wink',{mal:1});await pause(700);if(me!==X.lauf)return'weg';leer();const m0=M.m;M.weg();w.schau(null);w.geh([[.9,-6]]);G.plus(1+(grob?0:2));X.W.sichern();if(o.nr==null)zahlM('g');await warte(.9);if(me!==X.lauf)return'weg';
    const m=await ergebnis((m0>.62?['Ein schöner Besuch!','A lovely visit!']:m0>.34?['Das war doch nett!','That was nice!']:['Na ja …','Oh well …'])[de()?0:1],`<div class="ges">${gesicht(m0)}</div>`,esc(H.t[r_]),[[`${gut}/${n}`,tr('з першого разу','с первого раза')],[MUENZE+(G.a.s-t0),'Taler']],o,tr('Ще один гість','Ещё один гость'));if(me!==X.lauf)return'weg';leer();return m?gaeste({...o,nr:undefined}):'ok'}
  const geh=(name,o={})=>name==='gaeste'?gaeste(o):basar(o);
  // отдельный адрес ?ab=basar|gaeste: после занятия — карта города
  const allein=async(name,o)=>{if(await geh(name,o)==='ok')X.karte()};
  return{geh,allein,daten}}
