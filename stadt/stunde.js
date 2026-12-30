// Темы 101–750 в городе: место из своего мира (stadt/t/stunde.json), хозяин ведёт разговор словами темы, картинки, сборка фраз, быстрый повтор, а в конце — живой разговор, если тема есть среди двухсот.
// За один визит — 10 слов; тема закрыта, когда побывало в работе ≥70 % её слов.
export function stunde(X,BE){
  const{el,esc,tr,ui,St,SIT,G,misch,pause,redet,leer,unten,thema,stellen,PL,hoch,zN,nah,einst,kopf,schw,alleWeg,mensch,MUENZE,ping}=X,r_=ui==='ru'?1:0,L1=w=>w[1+r_]||w[1]||w[2]||'',kurz=w=>L1(w).split(/[,;]/)[0].replace(/\s*\(.*?\)/,'').trim(),FD={};let ORTE=null;
  const orte=async()=>ORTE||(ORTE=await fetch('stadt/t/stunde.json?v=14').then(r=>r.json()));
  const worte=async id=>FD[X.TL+id]??=(await fetch(X.TL==='de'?`welt/t/${String(id).padStart(3,'0')}.json?v=14`:`stadt/t/en/w${id}.json?v=14`).then(r=>r.json())).w.filter(w=>w[0]&&L1(w));
  const roh=w=>w.replace(/^(der|die|das|an?|the|some|to|sich) /i,''),satzDa=w=>w[3]&&w[3]!==w[0]&&w[4]>=0;
  const stand=async id=>{const L=await worte(id);return[L.filter(w=>X.W.stand(w[0])!=='neu').length,L.length]};
  const gibt=async id=>!!(await orte())[X.TL]?.[id];
  // слова этого визита: новые — от простых к трудным, потом те, которым пора вернуться
  function waehle(L){const R={A1:0,A2:1,B1:2,B2:3,C1:4,C2:5},neu=L.filter(w=>X.W.stand(w[0])==='neu').map((w,i)=>[(R[w[9]]??3)+(satzDa(w)?0:1.4)+(w[10]?0:.3)+i*.01,w]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]),alt=misch(L.filter(w=>X.W.stand(w[0])!=='neu')).sort((a,b)=>(X.W.stand(a[0])==='heute'?0:1)-(X.W.stand(b[0])==='heute'?0:1));return misch([...neu.slice(0,10),...alt].slice(0,10)).sort((a,b)=>(satzDa(a)?0:1)-(satzDa(b)?0:1))}
  // карточка слова в руках у хозяина
  const karte=(w,cls='')=>{const k=el('div','gl stk '+cls,`${w[10]?`<i style="background-image:url(words/${w[10]})"></i>`:''}<div><b lang="${X.TL}">${X.art(w[0])}</b><span>${esc(L1(w))}</span></div>`);return k};
  const sagt=async(p,t)=>{const q=St.sprich(X.TL,t);p.sag(t,q.audio,{dauer:q.dauer});await q.fertig;p.still();p.ruhe()};
  // выбор из трёх; ошибка объясняется тут же
  const drei=(p,L,ok,sag,cls='drei')=>new Promise(fertig=>{let f=0;const b=X.wahl(misch(L).map(w=>({ok:w===ok?1:0,h:sag(w),f:k=>{if(b.classList.contains('fest')||k.className)return;if(w===ok){k.className='ja';b.classList.add('fest');ping();p.laune=.8;St.sprich(X.TL,ok[0]).fertig.then(()=>fertig(f))}else{f++;X.erklaer(p,b,k,'','','',{art:'wort',l1:`„${w[0]}“ — ${esc(L1(w))}.`,zeig:0})}}})),cls)});
  const andere=(w,L,n,q=()=>true)=>{const g=x=>/^[A-ZÄÖÜ]/.test(roh(x[0])),v=misch(L.filter(x=>x!==w&&kurz(x)!==kurz(w)&&x[0]!==w[0]&&q(x)));return v.sort((a,b)=>((b[8]===w[8])-(a[8]===w[8]))*2+((g(b)===g(w))-(g(a)===g(w)))).slice(0,n)};
  // 1 · что это на картинке: хозяин называет слово, ученик показывает картинку
  async function bild(p,w,L,me){const A=misch(L.filter(x=>x!==w&&x[10]&&x[10]!==w[10]&&kurz(x)!==kurz(w))).sort((a,b)=>(a[8]===w[8])-(b[8]===w[8])).slice(0,2);if(A.length<2)return null;const z=X.satz([w[0],'',''],p.name,{stumm:1,html:X.art(w[0])});await sagt(p,w[0]);if(me!==X.lauf)return null;const f=await drei(p,[w,...A],w,x=>`<i style="background-image:url(words/${x[10]})"></i>`,'bw');if(me!==X.lauf)return null;z.querySelector('.ue').textContent=L1(w);z.classList.add('zu');X.W.merk(w[0],!f,SIT.ding);await pause(500);return!f}
  // 2 · слово по значению
  async function sinn(p,w,L,me,s=SIT.form){const A=andere(w,L,2);if(A.length<2)return null;unten().append(el('div','gl satz ich',`<span class="wer">${tr('Як це буде?','Как это будет?')}</span><span>${esc(L1(w))}</span>`));const f=await drei(p,[w,...A],w,x=>`<span lang="${X.TL}">${esc(x[0])}</span>`);if(me!==X.lauf)return null;X.W.merk(w[0],!f,s);await pause(400);return!f}
  // 3 · предложение или выражение по словам
  async function bau(p,w,me){const t=satzDa(w)?[w[3],w[6],w[7]]:[w[0],w[1],w[2]],n=t[0].split(/\s+/).length;if(n<2||n>9)return null;const a=await BE().baue(p,t,me);if(me!==X.lauf)return null;X.W.merk(w[0],a>1,SIT.satz);await pause(350);return a>1}
  async function geh(id){const tag=X.tagF,me=X.neu(`ab=stunde&st=${id}`);if(tag)X.tag=tag;const O=await orte(),pid=O[X.TL]?.[id];if(!pid)return X.karte();const[z,L]=await Promise.all([thema(pid),worte(id)]),info=X.ALLE.find(x=>x[0]===id),s0=X.W.zahl(),t0=G.a.s,S=waehle(L);await schw(1);X.klang(0);alleWeg();const ort=await X.B.zeig(z.ort),p0=PL[z.ort]||stellen(ort),w=await mensch(z.wirt[0],z.wirt[1]);if(me!==X.lauf)return;
    const N=S.length+5;let i=0,gut=0,al=0;kopf(info[1].split(':')[0],info[3],N,0);const zaehl=r=>{if(r!=null){al++;if(r)gut++}X.fort(++i)};
    w.stell(p0.v[0],p0.v[1],0);X.dazu(w);await w.spiel('idle',{ein:0});w.schau('du');X.B.schritt(.01,1);einst(hoch()?.3:.2);nah(w,p0.w[1]);await schw(0);w.laune=.9;const wx=hoch()?0:p0.w[0],wz=hoch()?zN():p0.w[1];await Promise.race([w.geh([[wx,wz]],{ende:-.04}),X.warte(4)]);nah(w,wz);if(me!==X.lauf)return;
    {const g=X.IX.weg[X.TL][/female/.test(z.wirt[0])?'f2':'m2'];await redet(w,g[(X.W.tag+id)%g.length]);if(me!==X.lauf)return;await pause(300);leer()}
    // разговор темы: каждое слово — в своей фразе, задания чередуются
    for(let k=0;k<S.length;k++){const x=S[k],neu=X.W.stand(x[0])==='neu';let r=null;w.laune=.5;const kt=neu?karte(x):null;if(kt&&!satzDa(x)){unten().append(kt);await sagt(w,x[0]);if(me!==X.lauf)return;await pause(650);leer()}
      const ART=satzDa(x)?(k%3===1?['bild','frage','bau']:k%3===2?['bau','frage','sinn']:['frage','bau','sinn']):k%2?['bau','bild','sinn']:['bild','sinn','bau'];
      for(const a of ART){r=a==='frage'?await X.frage(w,x,L):a==='bild'?(x[10]?await bild(w,x,L,me):null):a==='bau'?await bau(w,x,me):await sinn(w,x,L,me);if(me!==X.lauf)return;if(r!=null)break}
      if(neu&&satzDa(x)){leer();unten().append(kt);await pause(1500)}
      zaehl(r);leer();if(k%4===3)w.spiel(k%8===3?'ja':'wink',{mal:1})}
    // быстрый повтор: пять слов без опоры
    for(const x of misch(S).slice(0,5)){const r=await sinn(w,x,L,me,SIT.weg);if(me!==X.lauf)return;zaehl(r);leer()}
    // живой разговор на эту тему
    if(id<=200)try{const D=await BE().daten(),t=D.t[id];if(t&&(t.v==='f')===/female/.test(z.wirt[0])){await BE().gespraech(w,t,D,me);if(me!==X.lauf)return;await pause(400);leer()}}catch(e){}
    X.W.sichern();const[da,alle]=await stand(id);X.W.thema(id,Math.round(gut/Math.max(1,al)*100));if(da/alle<.7&&X.W.m.t[id])X.W.m.t[id][3]=Math.round(da/alle*100);else if(X.W.m.t[id])X.W.m.t[id].length=3;X.W.sichern();G.plus(5);w.spiel('wink',{mal:1});w.laune=1;const s1=X.W.zahl(),e=el('div','gl erg',`<h2 lang="${X.TL}">${esc(info[1].split(':')[0])}</h2><div class="rh"><div><b>${gut}/${al}</b><span>${tr('з першого разу','с первого раза')}</span></div><div><b>${da}/${alle}</b><span>${tr('слів теми','слов темы')}</span></div><div class="tl"><b>${MUENZE}${G.a.s-t0}</b><span>Taler</span></div></div><div class="bk"><span style="width:${da/alle*100}%"></span></div>`),k=el('div','kn'),a=el('button','neben',da<alle?tr('Ще слова теми','Ещё слова темы'):tr('Повторити','Повторить')),b=el('button','haupt',tag?tr('Далі: мій день','Дальше: мой день'):tr('Карта','Карта'));k.append(a,b);e.append(k);unten().append(e);a.onclick=()=>geh(id);b.onclick=()=>tag?tag():X.karte()}
  return{geh,gibt,stand,worte}}
