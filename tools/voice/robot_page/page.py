S="/tmp/claude-0/-home-claude-homework/24c05e0b-77a1-5210-ae5e-9d5006b818fb/scratchpad/"
d=open(S+"robot_data.json").read().replace("<","\\u003c")
h=r'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Человек или робот?</title>
<meta name="claude:search" content="Слепая проверка голоса: 24 короткие немецкие и английские фразы, часть прочитали живые люди, часть озвучил голосовой движок. Слушатель отвечает «человек» или «робот», нажимает на слова, которые его выдали, и выбирает причину. Ниже три диалога для отметок по репликам. Ответы сохраняются.">
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@600&family=Golos+Text:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#0d1030);--ink:light-dark(#14163a,#eef0ff);--mut:light-dark(#565a80,#b3b7dc);--ac:light-dark(#2b3fd6,#8f9dff);--on:light-dark(#fff,#0d1030);--hot:light-dark(#d43a1f,#ff8a70);--line:light-dark(#d5d8ee,#343a70);--card:light-dark(#eef0ff,#191e4e);--band:light-dark(#2b3fd6,#1b2580)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 "Golos Text",system-ui,sans-serif;overflow-x:clip}
header{background:var(--band);color:#fff;padding:22px 16px 26px}header>div,main{max-width:860px;margin:0 auto}
h1{font:600 clamp(28px,6.5vw,44px)/1.1 Unbounded,sans-serif;margin:0 0 8px}h2{font:600 25px/1.2 Unbounded,sans-serif;margin:44px 0 6px}h3{font-size:18px;margin:24px 0 6px}
header p{margin:0;max-width:62ch}main{padding:18px 16px 70px}.mut{color:var(--mut);margin:0 0 12px;max-width:66ch}
button{font:600 16px/1.2 "Golos Text",system-ui,sans-serif;min-height:46px;padding:8px 14px;border-radius:10px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
button:focus-visible,textarea:focus-visible{outline:3px solid var(--hot);outline-offset:2px}button.on{background:var(--ac);border-color:var(--ac);color:var(--on)}button.bad.on{background:var(--hot);border-color:var(--hot)}button:disabled{opacity:.55;cursor:default}
#nav{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:14px}#nav button{min-height:34px;width:34px;padding:0;font-size:14px;border-radius:8px}#nav button.done{background:var(--card);border-color:var(--ac)}#nav button.cur{background:var(--ac);color:var(--on)}
#card{background:var(--card);border-radius:18px;padding:18px}
#wave{display:flex;align-items:center;gap:2px;height:150px;width:100%;border:0;background:none;padding:0;position:relative}#wave i{flex:1;background:var(--ac);border-radius:3px;opacity:.45}#wave i.p{opacity:1}
#wave span{position:absolute;inset:0;margin:auto;width:78px;height:78px;border-radius:50%;background:var(--hot);color:var(--on);display:grid;place-items:center}#wave svg{width:34px;height:34px;fill:currentColor}#wave.playing span{opacity:.18}
.r{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.big button{flex:1 1 130px;min-height:56px;font-size:18px}
.w button{font-size:20px;font-weight:400;padding:6px 10px}.t{font-size:15px;color:var(--mut);margin:14px 0 0}
textarea{width:100%;min-height:60px;font:17px/1.4 "Golos Text",system-ui,sans-serif;padding:10px;border-radius:10px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink)}
#res{background:var(--band);color:#fff;border-radius:18px;padding:18px;margin-top:18px}#res b{font:600 30px/1.1 Unbounded,sans-serif;display:block;margin-bottom:6px}#res li{margin:3px 0}#res button{background:#fff;color:#14163a;border-color:#fff}
.l{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:4px 12px;align-items:center;border-top:1px solid var(--line);padding:8px 0}.l small{color:var(--mut);display:block;font-size:14px}.l .why{grid-column:1/-1;margin:2px 0 6px}.l.play{background:var(--card)}
.l>button:first-child{width:46px;padding:0}.why button{min-height:40px;font-size:15px;font-weight:400}
#sv{position:sticky;bottom:0;background:var(--bg);color:var(--mut);padding:6px 0;margin:0;min-height:34px}[hidden]{display:none!important}
</style></head><body>
<header><div><h1>Человек или робот?</h1><p>24 короткие фразы вперемешку: часть сказали живые немцы и американцы, часть – наш движок. Слушайте в наушниках и отвечайте по первому ощущению.</p></div></header>
<main>
<div id="nav" aria-label="Фразы"></div>
<section id="card">
<button id="wave" aria-label="Слушать"></button>
<p class="t" id="lang"></p>
<div class="r big" id="ans"><button data-a="human">Человек</button><button data-a="robot" class="bad">Робот</button><button data-a="unsure">Не уверен</button></div>
<p class="t">Нажмите на слова, где слышен робот</p><div class="r w" id="words"></div>
<p class="t">Что выдало</p><div class="r why" id="why"></div>
<textarea id="note" aria-label="Своими словами" placeholder="Своими словами, если хочется"></textarea>
<div class="r"><button id="prev">Назад</button><button id="next" class="on">Дальше</button></div>
</section>
<section id="res" hidden><b id="score"></b><div id="scoretxt"></div><button id="show">Показать ответы</button><div id="list"></div></section>
<h2>Наши диалоги целиком</h2>
<p class="mut">Здесь всё озвучил движок. Включите диалог и отметьте реплики, в которых слышен робот. Остальные не трогайте.</p>
<div id="dlg"></div>
<h2>Общее впечатление</h2><textarea id="all" aria-label="Общее впечатление" placeholder="Чего сильнее всего не хватает до живого человека?"></textarea>
<p class="mut" style="margin-top:26px;font-size:14px">Живые записи: Tatoeba (Auride, CC BY-SA 4.0; MisterTrouser, Them, Yeti, CC BY 4.0), Berlin EmoDB 2.0 (CC BY 4.0), CREMA-D (ODbL). Обрезаны тишина, выровнена громкость, частота звука у всех фраз одинаковая; ко всем добавлен одинаковый тихий фон, чтобы шум комнаты не подсказывал ответ.</p>
<p id="sv" role="status"></p>
</main>
<script id="data" type="application/json">'''+d+r'''</script>
<script>
{
const D=JSON.parse(document.getElementById('data').textContent),$=i=>document.getElementById(i),M={},N=D.c.length;let k=0,db=null,ver=null,seq=null,au=new Audio();
const W=['Ровная интонация','Интонация не та','Ударение не там','Слишком быстро','Слишком медленно','Нет пауз','Слова по отдельности','Нет эмоции','Эмоция наигранная','Металл или эхо','Слишком чисто','Ошибка в слове'];
const PL='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>',PA='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';
const say=t=>$('sv').textContent=t,m=i=>M[i]||(M[i]={v:'',w:[],why:[],note:''});
const Q={};function save(i){if(!db){say('Ответы сейчас не сохраняются. Обновите страницу или напишите их в чат.');return}clearTimeout(Q[i]);Q[i]=setTimeout(async()=>{try{await db.doc('marks/'+i).set({...m(i),t:Date.now()});say('Сохранено')}catch(e){say('Не сохранилось, нажмите ещё раз.')}},350)}
const tog=(a,x)=>{const j=a.indexOf(x);j<0?a.push(x):a.splice(j,1)};
$('nav').innerHTML=D.c.map((c,j)=>`<button data-n="${j}" aria-label="Фраза ${j+1}">${j+1}</button>`).join('');
$('why').innerHTML=W.map((w,j)=>`<button data-w="${j}">${w}</button>`).join('');
function wave(){const p=!au.paused&&!seq;$('wave').classList.toggle('playing',p);$('wave').innerHTML=D.c[k][3].map(v=>`<i style="height:${Math.max(4,v)}%"></i>`).join('')+`<span>${p?PA:PL}</span>`}
function draw(){const c=D.c[k],x=m(c[0]);$('lang').textContent=`Фраза ${k+1} из ${N} · ${c[1]==='de'?'немецкий':'английский'}`;
 $('words').replaceChildren(...c[2].split(' ').map((w,j)=>{const b=document.createElement('button');b.textContent=w;b.dataset.x=j;b.className='bad'+(x.w.includes(j)?' on':'');return b}));
 $('ans').querySelectorAll('button').forEach(b=>{b.classList.toggle('on',b.dataset.a===x.v);b.disabled=!!ver});$('why').querySelectorAll('button').forEach(b=>b.classList.toggle('on',x.why.includes(W[b.dataset.w])));
 if(document.activeElement!==$('note'))$('note').value=x.note||'';paint();wave()}
function paint(){document.querySelectorAll('#nav button').forEach((b,j)=>{b.classList.toggle('done',!!m(D.c[j][0]).v);b.classList.toggle('cur',j===k)});const n=D.c.filter(c=>m(c[0]).v).length;$('res').hidden=n<N;if(n===N&&!ver){$('score').textContent='Все фразы оценены';$('scoretxt').textContent='После показа ответов оценки «человек / робот» больше не меняются.'}
 document.querySelectorAll('.l').forEach(l=>{const x=M[l.dataset.l],o=x&&x.v==='robot';l.querySelector('[data-b]').classList.toggle('on',!!o);l.querySelector('.why').hidden=!o;l.querySelectorAll('[data-lw]').forEach(b=>b.classList.toggle('on',!!x&&x.why.includes(W[b.dataset.lw])))})}
let AU=null;const load=fetch('audio.json').then(r=>r.json()).then(j=>{AU={};for(const i in j)AU[i]=URL.createObjectURL(new Blob([Uint8Array.from(atob(j[i]),c=>c.charCodeAt(0))],{type:'audio/mpeg'}));say('')}).catch(()=>say('Звук не загрузился, обновите страницу.'));
function play(i,s){if(!AU){say('Звук загружается, нажмите ещё раз через пару секунд.');return}seq=s||null;au.src=AU[i];au.play().catch(()=>say('Нажмите ещё раз, чтобы включить звук.'))}
function go(j){if(!au.paused)au.pause();k=(j+N)%N;draw()}
D.d.forEach((d,q)=>{const s=document.createElement('section');const h=document.createElement('h3');h.textContent=(d.tl==='de'?'Немецкий: ':'Английский: ')+d.t;const b=document.createElement('button');b.textContent='Слушать весь диалог';b.dataset.all=q;b.className='on';s.append(h,b);
 d.l.forEach(l=>{const r=document.createElement('div');r.className='l';r.dataset.l=l[0];r.innerHTML=`<button data-p="${l[0]}" aria-label="Слушать реплику">▶</button><div><small></small><span></span></div><button class="bad" data-b="${l[0]}">Робот</button><div class="r why" hidden>${W.map((w,j)=>`<button data-lw="${j}">${w}</button>`).join('')}</div>`;r.querySelector('small').textContent=l[1];r.querySelector('span').textContent=l[2];s.append(r)});$('dlg').append(s)});
async function reveal(){try{ver=await(await fetch('key.json')).json()}catch(e){say('Ответы не загрузились, нажмите ещё раз.');return}
 const hu=D.c.filter(c=>ver[c[0]]==='human'),ro=D.c.filter(c=>ver[c[0]]!=='human'),f=(L,v)=>L.filter(c=>m(c[0]).v===v).length;
 $('score').textContent=`${f(ro,'human')} из ${ro.length} наших фраз приняты за человека`;$('scoretxt').textContent=`Живых людей вы узнали в ${f(hu,'human')} фразах из ${hu.length}, за робота приняли ${f(hu,'robot')}.`;$('show').hidden=true;
 const u=document.createElement('ol');const T={human:'человек',robot:'робот',unsure:'не уверен'};D.c.forEach(c=>{const li=document.createElement('li');li.textContent=`${c[2]} – ${ver[c[0]]==='human'?'человек':'наш движок'}, вы: ${T[m(c[0]).v]||'нет ответа'}`;u.append(li)});$('list').replaceChildren(u);draw()}
$('show').onclick=async()=>{await reveal();if(ver){m('shown').v='1';save('shown')}};
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset,i=D.c[k][0];
 if(d.n)go(+d.n);else if(b.id==='prev')go(k-1);else if(b.id==='next')go(k+1);
 else if(b.id==='wave'){if(!au.paused&&!seq)au.pause();else play(i)}
 else if(d.a){if(ver)return;m(i).v=d.a;save(i);draw()}
 else if(d.x){tog(m(i).w,+d.x);save(i);draw()}
 else if(d.w){tog(m(i).why,W[d.w]);save(i);draw()}
 else if(d.p){play(d.p,{one:d.p})}
 else if(d.all){const q=+d.all;if(seq&&seq.q===q&&!au.paused){au.pause();return}play(D.d[q].l[0][0],{q,j:0})}
 else if(d.b){const x=m(d.b);x.v=x.v==='robot'?'':'robot';save(d.b);paint()}
 else if(d.lw){const l=b.closest('.l').dataset.l;tog(m(l).why,W[d.lw]);save(l);paint()}});
const mark=()=>{const c=seq&&!au.paused?(seq.one||D.d[seq.q].l[seq.j][0]):'';document.querySelectorAll('.l').forEach(l=>l.classList.toggle('play',l.dataset.l===c));document.querySelectorAll('[data-all]').forEach(b=>b.textContent=seq&&!au.paused&&seq.q===+b.dataset.all?'Остановить':'Слушать весь диалог')};
['play','pause'].forEach(v=>au.addEventListener(v,()=>{wave();mark()}));
au.addEventListener('ended',()=>{wave();if(seq&&seq.q!=null&&seq.j+1<D.d[seq.q].l.length){const s={q:seq.q,j:seq.j+1};play(D.d[s.q].l[s.j][0],s)}else{seq=null;mark()}});
au.addEventListener('timeupdate',()=>{if(!seq&&au.duration)$('wave').querySelectorAll('i').forEach((x,j)=>x.classList.toggle('p',j/64<au.currentTime/au.duration))});
au.addEventListener('error',()=>say('Звук не загрузился, обновите страницу.'));
$('note').addEventListener('input',e=>{const i=D.c[k][0];m(i).note=e.target.value;save(i)});$('all').addEventListener('input',e=>{m('all').note=e.target.value;save('all')});
draw();
(async()=>{try{db=await window.claude?.use?.('db');if(!db){say('Ответы сейчас не сохраняются. Обновите страницу или напишите их в чат.');return}const s=await db.collection('marks').get();s.docs.forEach(d=>{if(!(d.id in M)||!M[d.id].v&&!M[d.id].note){const x=d.data();M[d.id]={v:x.v||'',w:[...(x.w||[])],why:[...(x.why||[])],note:x.note||''}}});if(M.all&&!$('all').value)$('all').value=M.all.note;const f=D.c.findIndex(c=>!m(c[0]).v);k=f<0?0:f;draw();if(M.shown?.v)reveal()}catch(e){say('Прежние ответы не загрузились, обновите страницу.')}})();
}
</script></body></html>'''
open(S+"robot/index.html","w").write(h)
