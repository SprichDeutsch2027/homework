// Письмо — нить сюжета. Слово в письме проявляется, когда ученик его выучил: 0 — клякса, 1 — слово встречалось и названо верно один раз, 2 — верно в двух разных ситуациях (или вставлено при чтении).
// Предложение вокруг слов проступает вместе с ними. Состояние: localStorage sd_stadt_g {de|en:{s: сцен пройдено, f: [выборы], g: [слова, вставленные при чтении], z: [предложения, показанные сценой], v: [что ученик уже видел чётким]}}
const K='sd_stadt_g',J=()=>{try{return JSON.parse(localStorage.getItem(K)||'{}')||{}}catch(e){return{}}},X_=p=>window.SDX?SDX(p):p;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),el=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e},misch=a=>a.map(x=>[Math.random(),x]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
export const stand=tl=>({s:0,f:[],g:[],z:[],v:[],...J()[tl]});
export const sichern=(tl,o)=>{const a=J();a[tl]=o;try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}};
const T={};export const text=tl=>T[tl]||(T[tl]=fetch(`stadt/t/${tl}/brief.json?v=20`).then(r=>r.json()));
// 1 — письмо, 2 — последняя страница из записной книжки Эльзы (со сцены 6)
export const kap=tl=>Math.min(8,Math.max(1,Math.ceil(stand(tl).s/5)));
// страницы глав: название (укр, рус), дата, обращение, подпись — немецкий и английский
const BL=[0,[['Лист','Письмо'],['Winterstadt, 28. Dezember 1987','Winterstadt, December 28, 1987'],['Lieber A.,','Dear A.,'],['E.','E.']],
  [['Записник','Записная книжка'],['Silvester 1987','New Year’s Eve 1987'],['Mein letzter Tag in Winterstadt','My last day in Winterstadt'],['','']],
  [['Перший лист','Первое письмо'],['Hamburg, 10. Januar 1988','Hamburg, January 10, 1988'],['Lieber Anton,','Dear Anton,'],['Deine Elsa','Yours, Elsa']],
  [['П’ятий лист','Пятое письмо'],['Hamburg, 20. August 1988','Hamburg, August 20, 1988'],['Lieber Anton,','Dear Anton,'],['Elsa','Elsa']],
  [['Щоденник','Дневник'],['Winterstadt, 3. Februar 1988','Winterstadt, February 3, 1988'],['Liebes Tagebuch,','Dear Diary,'],['K.','K.']],
  [['Лист онуці','Письмо внучке'],['Hamburg, im September','Hamburg, in September'],['Liebe Mia,','Dear Mia,'],['Deine Oma','Love, Grandma']],
  [['Відповідь Ельзи','Ответ Эльзы'],['Hamburg, 27. Dezember','Hamburg, December 27'],['Lieber Anton,','Dear Anton,'],['Elsa','Elsa']],
  [['Лист Антона','Письмо Антона'],['Winterstadt, 31. Dezember','Winterstadt, December 31'],['Liebe Elsa,','Dear Elsa,'],['Dein Anton','Yours, Anton']]];
// насколько видно слово
export function grad(W,o,w,thema){if(o.g.includes(w))return 2;const st=W.stand(w);if(st==='kann')return 2;const r=W.sieh(w),n=r?[2,4,8,16,32].filter(b=>r[2]&b).length:0;return n>=2?2:n||st!=='neu'||W.fertig(thema)?1:0}
export async function zahl(tl,W,kap=1){const o=stand(tl),L=(await text(tl)).filter(x=>x.k===kap).flatMap(x=>x.t.filter(Array.isArray));return[L.filter(q=>grad(W,o,q[1],q[2])===2).length,L.length]}
const wirr=n=>Array.from({length:n},()=>'aeioumnrvw'[Math.random()*10|0]).join('');
/* открыть письмо. neu — предложение, которое показывает сцена; lesen — вставить оставшиеся слова; onort — «слово живёт тут» с кнопкой */
export async function brief({spielk,TL,ui,tr,W,St,ALLE,IX,art,ping,SIT,neu=0,lesen=0,hinweis=null,onort=null,onweg=null,kap=1,wechsel=0,danach=''}){
  document.querySelector('#brief')?.remove();const ALL_=await text(TL),S=ALL_.filter(x=>x.k===kap),nr0=ALL_.findIndex(x=>x.k===kap),o=stand(TL),fertig=o.s>=kap*5;if(neu&&!o.z.includes(neu-1)){o.z.push(neu-1);sichern(TL,o)}
  const P=el('div','');P.id='brief';P.innerHTML=`<div class="tisch" style="background-image:url(${X_('stadt/o/brief_t.webp')})"></div><div class="kopfb"><b></b><button class="zu rund" aria-label="${tr('Закрити','Закрыть')}"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div><div class="roll"><div class="blatt" style="background-image:url(${X_('stadt/o/brief_p.webp')})"></div></div><div class="hilf"></div>`;if(spielk)P.querySelector('.kopfb').insertBefore(spielk(),P.querySelector('.zu'));document.body.append(P);
  const bl=P.querySelector('.blatt'),hf=P.querySelector('.hilf'),kopf=P.querySelector('.kopfb b');const BK=BL[kap],TI=tr(...BK[0]),L_=TL==='de'?0:1,keys=S.flatMap(x=>x.t.filter(Array.isArray)),alles=fertig;let frisch=[],spans=[];
  const G=q=>alles?2:grad(W,o,q[1],q[2]);
  function mal(){bl.innerHTML='';spans=[];frisch=[];const dat=el('p','dat'+(o.s>=2||alles?'':' g0'),BK[1][L_]),an=el('p','an',BK[2][L_]);bl.append(dat,an);let vor=0;const p=el('p','');bl.append(p);
    S.forEach((x,i)=>{const Q=x.t.filter(Array.isArray),n=Q.filter(q=>G(q)===2).length;let k=o.z.includes(i+nr0)||alles?2:Q.length?(n===Q.length?2:n?1:Q.some(q=>G(q)===1)?.5:0):i===S.length-1?0:Math.min(vor,1);vor=k;const s=el('span','sz g'+(k===2?2:k===1?1:0));s.lang=TL;
      for(const q of x.t){if(!Array.isArray(q)){s.append(document.createTextNode(q));continue}const g=G(q),w=el('span','wt g'+g,esc(g?q[0]:wirr(q[0].length)));w.q=q;if(g===2&&!o.v.includes(q[1])){w.classList.add('neu');frisch.push([w,q])}w.onclick=e=>{e.stopPropagation();zeigWort(w)};s.append(w);spans.push(w)}
      if(neu===i+nr0+1)s.classList.add('hell');s.onclick=()=>{if(k===2)zeigSatz(x,s)};x.el=s;p.append(s,' ')});
    bl.append(el('p','un',BK[3][L_]));
    bl.append(el('p','sz g0 rest',Array.from({length:26},()=>wirr(3+Math.random()*7|0)).join(' ')));
    kopf.textContent=`${TI} · ${keys.filter(q=>G(q)===2).length}/${keys.length}`}
  const h=(t)=>{hf.innerHTML='';if(t)hf.append(t)};
  function zeigSatz(x,s){bl.querySelectorAll('.an_').forEach(e=>e.classList.remove('an_'));s.classList.add('an_');const t=x.t.map(q=>Array.isArray(q)?q[0]:q).join('');St.sprich(TL,t);h(el('div','gl hz_',`<span>${esc(ui==='ru'?x.ru:x.uk)}</span>`))}
  function zeigWort(w){const q=w.q,g=G(q);bl.querySelectorAll('.an_').forEach(e=>e.classList.remove('an_'));w.classList.add('an_');if(g===2){St.sprich(TL,q[1]);return h(el('div','gl hz_',`<b lang="${TL}">${art(q[1])}</b><span>${esc(ui==='ru'?q[4]:q[3])}</span>`))}
    const x=IX[TL].find(x=>x[0]===q[2]),nm=(ALLE.find(a=>a[0]===q[2])?.[1]||'').split(':')[0],c=el('div','gl hz_ ort_',`<i style="background-image:url(${X_(`stadt/o/${x[1]}_k.webp`)})"></i><span>${g?tr('Ще одна вдала спроба — і слово проявиться','Ещё одна удача — и слово проявится'):tr('Це слово живе тут','Это слово живёт здесь')}<b lang="${TL}">${esc(nm)}</b></span>`);if(onort){const b=el('button','haupt',tr('Піти туди','Пойти туда'));b.onclick=()=>{zu();onort(q[2])};c.append(b)}h(c)}
  const zu=()=>{P.remove()};mal();P.classList.toggle('buch',kap===2||kap===5);
  // со второй главы на карте все найденные страницы: ‹ предыдущая, следующая ›
  if(wechsel>1&&onort){const zu_=k=>{zu();brief({...arguments[0],kap:k})},kn=(k,t,d)=>{const b=el('button','rund seite',`<svg viewBox="0 0 24 24"><path d="${d}"/></svg>`);b.setAttribute('aria-label',t);b.disabled=k<1||k>wechsel;b.onclick=()=>zu_(k);return b},t=P.querySelector('.kopfb b');t.before(kn(kap-1,tr('Попередня сторінка','Предыдущая страница'),'M15 5l-7 7 7 7'));t.after(kn(kap+1,tr('Наступна сторінка','Следующая страница'),'M9 5l7 7-7 7'))}
  requestAnimationFrame(()=>P.classList.add('da'));
  // новые слова проступают по одному
  const zeig=async()=>{for(const[w,q]of frisch.slice(0,18)){await new Promise(r=>setTimeout(r,window.STADT_SCHNELL?30:420));w.classList.remove('neu');w.classList.add('kommt');ping(1)}o.v=[...new Set([...o.v,...frisch.map(f=>f[1][1])])];sichern(TL,o)};
  if(hinweis)h(el('div','gl hz_',`<span>${esc(ui==='ru'?hinweis[1]:hinweis[0])}</span>`));else if(!lesen&&!fertig)h(el('div','gl hz_',`<span>${frisch.length?tr('Нові слова проявилися!','Новые слова проявились!'):tr('Торкнися слова','Коснись слова')}${danach?`<br><small>${tr('Історія продовжиться після теми','История продолжится после темы')} <b lang="${TL}">${esc(danach)}</b></small>`:''}</span>`));
  if(neu)setTimeout(()=>S[neu-1-nr0]?.el?.scrollIntoView({block:'center',behavior:'smooth'}),500);
  if(!lesen){zeig();const b=el('button','haupt weiter',tr('Далі','Дальше'));if(!onort){P.append(b);P.querySelector('.zu').hidden=true}await new Promise(ok=>{b.onclick=P.querySelector('.zu').onclick=()=>{zu();ok()};P.querySelector('.tisch').onclick=()=>{if(onort){zu();ok()}}});onweg?.();return{}}
  // дочитать: оставшиеся слова (и не меньше четырёх) вставить самому
  P.querySelector('.zu').hidden=true;o.v=[...new Set([...o.v,...frisch.map(f=>f[1][1])])];sichern(TL,o);spans.forEach(w=>w.classList.remove('neu'));let L=spans.filter(w=>G(w.q)<2);if(L.length<4)L=[...L,...misch(spans.filter(w=>!L.includes(w))).slice(0,4-L.length)];L=spans.filter(w=>L.includes(w)).slice(0,15);S.forEach(x=>{x.el.classList.remove('g0','g1');x.el.classList.add('g2')});let gut=0;for(const w of L){w.className='wt lk';w.innerHTML='&nbsp;'}
  for(const w of L){w.classList.add('jetzt');w.scrollIntoView({block:'center',behavior:'smooth'});const q=w.q,s=S.find(x=>x.t.includes(q)),A=misch([q,...misch(keys.filter(k=>k[1]!==q[1]&&!s.t.includes(k))).slice(0,2)]);let f=0;await new Promise(ok=>{const d=el('div','gl hz_ les',`<span>${esc(ui==='ru'?s.ru:s.uk)}</span>`),r=el('div','ant drei');A.forEach(k=>{const b=el('button','',esc(k[0]));b.lang=TL;b.dataset.ok=k===q?1:0;b.onclick=()=>{if(k===q){b.className='ja';r.classList.add('fest');ping(1);w.textContent=q[0];w.className='wt g2 kommt';W.merk(q[1],!f,SIT.satz);if(!f)gut++;if(!o.g.includes(q[1]))o.g.push(q[1]);setTimeout(ok,window.STADT_SCHNELL?60:650)}else{f++;b.className='nein';ping(0)}};r.append(b)});d.append(r);h(d)})}
  o.v=[...new Set([...o.v,...keys.map(q=>q[1])])];sichern(TL,o);W.sichern();kopf.textContent=`${TI} · ${keys.length}/${keys.length}`;
  // письмо звучит целиком: предложение за предложением
  let halt=0;const b=el('button','haupt weiter',tr('Далі','Дальше'));const ende=new Promise(ok=>{b.onclick=()=>{halt=1;St.still();ok()}});P.append(b);h(null);
  (async()=>{for(const x of S){if(halt)return;bl.querySelectorAll('.an_').forEach(e=>e.classList.remove('an_'));x.el.classList.add('an_');x.el.scrollIntoView({block:'center',behavior:'smooth'});h(el('div','gl hz_',`<span>${esc(ui==='ru'?x.ru:x.uk)}</span>`));await St.sprich(TL,x.t.map(q=>Array.isArray(q)?q[0]:q).join('')).fertig;await new Promise(r=>setTimeout(r,250))}})();
  await ende;zu();return{gut,alle:L.length}}
