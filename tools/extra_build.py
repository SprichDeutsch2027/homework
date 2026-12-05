#!/usr/bin/env python3
"""Доп. упражнения к уроку (05.12, правило преподавателя): лёгкая тренировка слов и грамматики — ТОЛЬКО интерактив.

  python3 tools/extra_build.py extra.json --out extra.html [--lesson part1.html part2.html part3.html] [--seed 7]
  затем: python3 tools/lesson_publish.py --repo homework_site --id <id урока> --extra extra.html --extra-title "<тема> · додаткові вправи" --push

Страница открывается зарегистрированному ученику после сданной домашки (site.js, xLock). Каждое задание проверяется сразу, без кнопки:
  choice — тест: выбрать вариант (пропуск «___» в предложении);   drag — перетащить слово из банка в пропуск (или нажать слово, потом пропуск);
  match  — соединить линией слово и перевод / начало и конец;        order — сложить предложение из кирпичиков (тянуть или нажимать);
  sort   — разложить слова по колонкам (der / die / das, Akkusativ / Dativ …);  cards — карточки новых слов (переворот, 🔊; без счёта).
Лексика — та же тема, но слова, которых НЕ было в упражнениях урока (--lesson печатает «⚠ было в уроке: …»); грамматика — ключевая тема урока, по одному правилу на задание.

Формат extra.json:
{"title": "Wochenende planen", "lang": "uk", "tl": "de", "level": "B1", "rule": "G09 · Futur I",
 "words": [{"w": "der Ausflug", "t": "екскурсія", "x": "Wir machen einen Ausflug."}],          ← новые слова темы (карточки + проверка «не было в уроке»)
 "ex": [
  {"type": "choice", "title": "…", "task": "…", "items": [{"q": "Morgen ___ wir ins Kino.", "o": ["gehen", "geht"], "a": 0, "n": "пояснення (необов'язково)"}]},
  {"type": "drag",   "title": "…", "task": "…", "bank": ["Ausflug", "Picknick", "Zelt"], "items": [{"q": "Wir planen ein ___ am See.", "a": "Picknick"}]},
  {"type": "match",  "title": "…", "task": "…", "pairs": [["der Ausflug", "екскурсія"], ["das Zelt", "намет"]]},
  {"type": "order",  "title": "…", "task": "…", "items": [{"parts": ["am Sonntag", "wir", "machen", "einen Ausflug"], "a": "Am Sonntag machen wir einen Ausflug."}]},
  {"type": "sort",   "title": "…", "task": "…", "cols": ["der", "die", "das"], "items": [["Ausflug", 0], ["Reise", 1], ["Zelt", 2]]},
  {"type": "cards",  "title": "…", "task": "…"}                                                   ← карточки из "words"
 ]}
Правила (проверяет скрипт): 4–8 пунктов в задании (sort — 6–12 слов, cards — из words), 5–8 заданий, минимум 3 разных типа, ни одного задания «напиши»."""
import argparse, base64, html, json, random, re, sys

T = {"uk": {"intro": "Легке тренування після уроку: тільки вибрати, перетягнути або з'єднати. Кожна відповідь перевіряється одразу.",
            "words": "🆕 Нові слова теми", "exs": "🎮 Вправи", "score": "Правильно з першої спроби", "again": "↺ Ще раз", "done": "Готово!", "all": "Усі вправи виконано",
            "flip": "Натисни на картку — переклад", "tap": "Тягни або натисни слово, потім — місце", "ph": "Клади шматочки сюди…", "foot": "Додатково"},
     "ru": {"intro": "Лёгкая тренировка после урока: только выбрать, перетащить или соединить. Каждый ответ проверяется сразу.",
            "words": "🆕 Новые слова темы", "exs": "🎮 Упражнения", "score": "Верно с первой попытки", "again": "↺ Ещё раз", "done": "Готово!", "all": "Все упражнения выполнены",
            "flip": "Нажми на карточку — перевод", "tap": "Тяни или нажми слово, потом — место", "ph": "Клади кусочки сюда…", "foot": "Дополнительно"}}
ICON = {"choice": "☑️", "drag": "🧲", "match": "🔗", "order": "🧱", "sort": "🗂️", "cards": "🃏"}
STARS = {"cards": "★", "choice": "★", "match": "★", "drag": "★★", "sort": "★★", "order": "★★"}

CSS = """:root{--paper:#FFFDF8;--ink:#2F2C28;--muted:#857E73;--acc:#E39A2D;--accsoft:#FBF0D6;--accline:#F2CF8E;--hand:#3D6CB5;--gap:#B9B1A3;--ok:#4E9A5B;--okbg:#E3F1E4;--bad:#C0573E;--badbg:#F8E3DD}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16.5px/1.6 "Golos Text","Segoe UI",Roboto,Arial,sans-serif}
.page{max-width:900px;margin:0 auto;padding:34px 34px 30px}
.chap{display:flex;align-items:flex-end;gap:18px;border-bottom:1.5px solid var(--acc);padding-bottom:6px;margin-bottom:18px}
.chap h1{flex:1;margin:0;font-weight:400;font-size:32px;line-height:1.2;color:var(--acc)}
.bubble{width:54px;height:54px;border:2px solid var(--acc);border-radius:50% 50% 50% 8px;display:grid;place-items:center;color:var(--acc);font-size:26px;font-weight:600;margin-bottom:-28px;background:var(--paper)}
.xt-intro{color:var(--muted);margin:0 0 6px}.sec{font-size:13px;letter-spacing:1.4px;text-transform:uppercase;color:var(--muted);margin:28px 0 4px}
.ex{display:grid;grid-template-columns:1fr;margin:14px 0 26px}.ex h2{display:flex;align-items:center;gap:8px;margin:0 0 4px;font-size:19px;font-weight:600;color:var(--acc)}
.stars{color:var(--acc);font-size:17px;letter-spacing:-2px;min-width:42px;text-align:right}
.num{display:inline-grid;place-items:center;min-width:30px;height:30px;padding:0 7px;border-radius:15px;background:var(--acc);color:#fff;font-size:15px;font-weight:600}
.task{font-weight:600;margin:0 0 4px 50px}.hint{margin:0 0 8px 50px;font-size:13.5px;color:#5B43C7;font-weight:600}.xb{margin-left:50px}
.xt-bar{display:flex;align-items:center;gap:10px;margin:8px 0 0 50px;min-height:30px}.xt-sc{font-weight:700}.xt-sc.full{color:var(--ok)}
.xt-re{font:600 14px inherit;font-family:inherit;border:2px solid var(--acc);color:var(--acc);background:#fff;border-radius:16px;padding:3px 12px;cursor:pointer}
.it{padding:6px 0;border-bottom:1px dashed var(--accline)}.it:last-child{border-bottom:0}.it .n{display:inline-block;min-width:26px;color:var(--muted)}
.gp{display:inline-block;min-width:90px;min-height:1.45em;vertical-align:-4px;border-bottom:2px solid var(--gap);text-align:center;color:var(--hand);font-weight:600;padding:0 6px;border-radius:6px 6px 0 0;transition:background .2s}
.gp.over{background:#EEE9FF;border-bottom-color:#7357F6}.gp.ok{background:var(--okbg);border-bottom-color:var(--ok);color:#2F6B3A}
.opts{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 2px 26px}
.op,.chip,.tile{font:inherit;font-size:15.5px;padding:3px 12px;border:2px solid var(--accline);background:#fff;border-radius:12px 8px 12px 7px/8px 12px 7px 12px;cursor:pointer;color:var(--ink);box-shadow:2px 3px 0 var(--accsoft);user-select:none;-webkit-user-select:none;touch-action:none}
.op:hover,.chip:hover,.tile:hover{border-color:var(--acc)}.op.ok{border-color:var(--ok);background:var(--okbg);color:#2F6B3A;font-weight:600}
.op.bad{border-color:var(--bad);background:var(--badbg);color:#A2412B;text-decoration:line-through;cursor:default}.opts.done .op{cursor:default}
.note{display:block;font-size:14px;color:var(--muted);margin:2px 0 0 26px}
.bank{display:flex;flex-wrap:wrap;gap:8px;padding:10px;margin:2px 0 10px;background:var(--accsoft);border-radius:14px 8px 16px 6px/8px 16px 6px 14px;min-height:48px}
.chip.sel,.tile.sel{border-color:#7357F6;background:#EEE9FF}.chip.gone{display:none}
.hold{opacity:.3}.fly{position:fixed;z-index:9000;pointer-events:none;transform:rotate(-2deg);box-shadow:4px 6px 0 rgba(0,0,0,.12)}
.shake{animation:sh .45s}@keyframes sh{20%{transform:translateX(-6px)}40%{transform:translateX(6px)}60%{transform:translateX(-4px)}80%{transform:translateX(4px)}}
.mt{position:relative;display:grid;grid-template-columns:minmax(0,1fr) 90px minmax(0,1fr);gap:8px 0;user-select:none;-webkit-user-select:none}
.mt svg{position:absolute;left:0;top:0;pointer-events:none;overflow:visible}
.ml,.mr{grid-column:1;padding:5px 12px;border:2px solid var(--accline);background:#fff;border-radius:12px 8px 12px 7px/8px 12px 7px 12px;cursor:pointer;position:relative;touch-action:none}.mr{grid-column:3}
.ml.on,.mr.on{border-color:#7357F6;background:#EEE9FF}.ml.ok,.mr.ok{border-color:var(--ok);background:var(--okbg);cursor:default}.ml.no,.mr.no{border-color:var(--bad);background:var(--badbg)}
.ans{min-height:46px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 8px;margin:4px 0 6px;background:#fff;border:2px dashed var(--accline);border-radius:14px 8px 16px 6px/8px 16px 6px 14px}
.ans:empty::before{content:attr(data-ph);color:var(--muted);font-size:14px}.ans .tile{border-color:var(--acc);background:#FFF7E6}
.ans.ok{border-style:solid;border-color:var(--ok);background:var(--okbg)}.ans.bad{border-style:solid;border-color:var(--bad);background:var(--badbg)}
.tb{display:flex;flex-wrap:wrap;gap:6px;min-height:10px}.ph{display:inline-block;height:32px;border-radius:8px;background:#EEE9FF;border:2px dashed #7357F6}
.cols{display:grid;gap:10px}.col{border:2px dashed var(--accline);border-radius:14px 8px 16px 6px/8px 16px 6px 14px;padding:6px 8px 10px;min-height:110px;background:#fff}
.col h3{margin:0 0 6px;font-size:16px;color:var(--acc);text-align:center}.col.over{border-color:#7357F6;background:#F6F3FF}.col .chip{margin:3px;border-color:var(--ok);background:var(--okbg);cursor:default}
.cards{display:flex;flex-wrap:wrap;gap:10px}.card{width:180px;min-height:96px;perspective:600px;cursor:pointer}
.card .in{position:relative;width:100%;min-height:96px;transition:transform .45s;transform-style:preserve-3d}.card.f .in{transform:rotateY(180deg)}
.card .fa,.card .ba{position:absolute;inset:0;display:grid;place-items:center;text-align:center;padding:8px;border:2px solid var(--accline);border-radius:14px 8px 16px 6px/8px 16px 6px 14px;background:#fff;backface-visibility:hidden;-webkit-backface-visibility:hidden}
.card .ba{transform:rotateY(180deg);background:var(--accsoft);font-size:14.5px}.card b{font-size:17px}.say{border:0;background:none;cursor:pointer;font-size:16px}
.xt-total{margin:26px 0 0;padding:12px 16px;border-radius:16px;background:var(--accsoft);font-weight:700;text-align:center}
.foot{display:flex;justify-content:flex-end;gap:10px;border-top:1px solid var(--accline);margin-top:30px;padding-top:6px;font-size:13px;color:var(--muted)}.foot b{color:var(--ink);font-weight:600}
@media (max-width:640px){.page{padding:22px 14px}.task,.hint,.xb,.xt-bar{margin-left:0}.mt{grid-template-columns:minmax(0,1fr) 46px minmax(0,1fr)}.card{width:calc(50% - 5px)}}"""

JS = r"""(()=>{const D=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(document.getElementById("xt-data").textContent.trim()),c=>c.charCodeAt(0))));
const L=D.L,tl=D.tl,KEY="sd_xt_"+location.pathname,ST=(()=>{try{return JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){return{}}})();
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(ST))}catch(e){}},esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
const KID=["#0E9F78","#0B8FD0","#E0A100","#E8641B","#DC3F5B","#7357F6"];
function say(t){try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=tl==="en"?"en-US":"de-DE";u.rate=.9;speechSynthesis.speak(u)}catch(e){}}
const gapHtml=q=>esc(q).replace(/_{3,}/,'<span class="gp">&nbsp;</span>');
const near=(root,sel,X,Y,el)=>{const h=el&&el.closest&&el.closest(sel);if(h&&root.contains(h))return h;let best=null,bd=36;root.querySelectorAll(sel).forEach(g=>{const r=g.getBoundingClientRect(),dx=Math.max(r.left-X,0,X-r.right),dy=Math.max(r.top-Y,0,Y-r.bottom),d=Math.hypot(dx,dy);if(d<bd){bd=d;best=g}});return best};
/* общий перенос: pointer-события, «призрак», цель — элемент с data-drop; без движения — это нажатие */
function dragger(root,{pick,drop,tap,over}){let st=null,gh=null;
 root.addEventListener("pointerdown",e=>{const el=e.target.closest(pick);if(!el||e.button||el.classList.contains("gone")||root.closest(".ex").classList.contains("lock"))return;st={el,x:e.clientX,y:e.clientY,mv:false}});
 root.addEventListener("pointermove",e=>{if(!st)return;if(!st.mv){if(Math.hypot(e.clientX-st.x,e.clientY-st.y)<6)return;st.mv=true;try{root.setPointerCapture(e.pointerId)}catch(er){}
  const r=st.el.getBoundingClientRect();st.dx=e.clientX-r.left;st.dy=e.clientY-r.top;gh=st.el.cloneNode(true);gh.classList.add("fly");gh.classList.remove("sel");gh.style.width=r.width+"px";document.body.appendChild(gh);st.el.classList.add("hold")}
  e.preventDefault();gh.style.left=e.clientX-st.dx+"px";gh.style.top=e.clientY-st.dy+"px";if(over)over(st.el,document.elementFromPoint(e.clientX,e.clientY),e)});
 const end=e=>{if(!st)return;const s=st;st=null;if(gh)gh.remove();gh=null;s.el.classList.remove("hold");if(over)over(null,null,e);
  if(!s.mv){tap(s.el);return}const t=document.elementFromPoint(e.clientX,e.clientY);drop(s.el,t,e)};
 root.addEventListener("pointerup",end);root.addEventListener("pointercancel",()=>{if(gh)gh.remove();gh=null;if(st)st.el.classList.remove("hold");st=null;if(over)over(null,null)})}
function score(k,ex,box){const s=ST[k]||{};const n=box.n,ok=box.ok;const sc=ex.querySelector(".xt-sc");
 sc.textContent=`${L.score}: ${ok} / ${n}`+(box.left?"":" · "+L.done);sc.classList.toggle("full",!box.left&&ok===n);
 if(!box.left&&!s.d){ST[k]={d:1,ok,n};save();try{if(window.sitePts&&ok)window.sitePts.add("xt:"+location.pathname+":"+k,Math.min(ok+(ok===n?2:0),12),document.title)}catch(e){}total()}}
function total(){const n=D.ex.filter(x=>x.type!=="cards").length,d=Object.keys(ST).length;const t=document.querySelector(".xt-total");if(t)t.textContent=d>=n?"🎉 "+L.all:`✓ ${d} / ${n}`}
const R={
 cards(x,b){b.innerHTML=`<p class="hint">${L.flip}</p><div class="cards">${D.words.map(w=>`<div class="card"><div class="in"><div class="fa"><span><b lang="${tl}">${esc(w.w)}</b> <button class="say" data-s="${esc(w.w.replace(/,.*$/,""))}">🔊</button></span></div><div class="ba"><span>${esc(w.t)}${w.x?`<br><i lang="${tl}">${esc(w.x)}</i>`:""}</span></div></div></div>`).join("")}</div>`;
  b.querySelectorAll(".card").forEach(c=>c.onclick=e=>{if(e.target.closest(".say")){say(e.target.closest(".say").dataset.s);return}c.classList.toggle("f")});return null},
 choice(x,b,box){b.innerHTML=x.items.map((it,i)=>`<div class="it" data-i="${i}"><span class="n">${i+1}.</span><span lang="${tl}">${gapHtml(it.q)}</span><div class="opts">${it.o.map((o,j)=>`<button type="button" class="op" data-j="${j}" lang="${tl}">${esc(o)}</button>`).join("")}</div></div>`).join("");
  b.querySelectorAll(".it").forEach(r=>{const it=x.items[+r.dataset.i];let miss=0;r.querySelectorAll(".op").forEach(o=>o.onclick=()=>{const os=r.querySelector(".opts");if(os.classList.contains("done")||o.classList.contains("bad"))return;
   if(+o.dataset.j===it.a){o.classList.add("ok");os.classList.add("done");const g=r.querySelector(".gp");if(g){g.textContent=it.o[it.a];g.classList.add("ok")}if(!miss)box.ok++;box.left--;if(it.n)os.insertAdjacentHTML("afterend",`<span class="note">${esc(it.n)}</span>`);box.upd()}
   else{o.classList.add("bad");miss++;if(it.n&&!r.querySelector(".note"))os.insertAdjacentHTML("afterend",`<span class="note">${esc(it.n)}</span>`)}})});return x.items.length},
 drag(x,b,box){b.innerHTML=`<p class="hint">${L.tap}</p><div class="bank">${x.bank.map((w,i)=>`<span class="chip" data-w="${esc(w)}" tabindex="0" lang="${tl}">${esc(w)}</span>`).join("")}</div>`+x.items.map((it,i)=>`<div class="it" data-i="${i}"><span class="n">${i+1}.</span><span lang="${tl}">${gapHtml(it.q).replace('<span class="gp">','<span class="gp" data-drop="'+i+'">')}</span></div>`).join("");
  const miss={},sel={c:null};const put=(c,g)=>{if(!g||g.classList.contains("ok"))return;const i=+g.dataset.drop,it=x.items[i];
   if(c.dataset.w===it.a){g.textContent=it.a;g.classList.add("ok");c.classList.add("gone");if(!miss[i])box.ok++;box.left--;box.upd()}else{miss[i]=1;c.classList.add("shake");g.classList.add("shake");setTimeout(()=>{c.classList.remove("shake");g.classList.remove("shake")},460)}};
  dragger(b,{pick:".chip",tap:c=>{if(sel.c)sel.c.classList.remove("sel");sel.c=sel.c===c?null:c;if(sel.c)c.classList.add("sel")},drop:(c,t,e)=>put(c,near(b,".gp[data-drop]",e.clientX,e.clientY,t)),
   over:(c,t,e)=>{b.querySelectorAll(".gp.over").forEach(g=>g.classList.remove("over"));const g=c&&e&&near(b,".gp[data-drop]",e.clientX,e.clientY,t);if(c&&g&&!g.classList.contains("ok"))g.classList.add("over")}});
  b.addEventListener("click",e=>{const g=e.target.closest("[data-drop]");if(g&&sel.c){put(sel.c,g);sel.c.classList.remove("sel");sel.c=null}});
  b.addEventListener("keydown",e=>{const c=e.target.closest(".chip");if(c&&(e.key==="Enter"||e.key===" ")){e.preventDefault();c.click();if(sel.c)sel.c.classList.remove("sel");sel.c=c;c.classList.add("sel")}});return x.items.length},
 match(x,b,box){const n=x.pairs.length;b.innerHTML=`<div class="mt"><svg></svg>${x.pairs.map((p,i)=>`<div class="ml" data-i="${i}" style="grid-row:${i+1}" lang="${tl}">${esc(p[0])}</div><div class="mr" data-j="${x.R[i]}" style="grid-row:${i+1}">${esc(x.pairs[x.R[i]][1])}</div>`).join("")}</div>`;
  const mt=b.querySelector(".mt"),svg=mt.querySelector("svg"),done={};let sel=null,tmp=null,flash=null;
  const pt=(el,s)=>{const r=el.getBoundingClientRect(),m=mt.getBoundingClientRect();return[s==="l"?r.right-m.left:r.left-m.left,r.top-m.top+r.height/2]};
  const cur=(a,c)=>{const dx=Math.max(20,(c[0]-a[0])/2);return`M${a[0]} ${a[1]} C${a[0]+dx} ${a[1]} ${c[0]-dx} ${c[1]} ${c[0]} ${c[1]}`};
  function draw(){svg.setAttribute("width",mt.scrollWidth);svg.setAttribute("height",mt.scrollHeight);let s="";
   Object.keys(done).forEach(i=>{const a=pt(mt.querySelector(`.ml[data-i="${i}"]`),"l"),c=pt(mt.querySelector(`.mr[data-j="${i}"]`),"r");s+=`<path d="${cur(a,c)}" stroke="${KID[i%6]}" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="${a[0]}" cy="${a[1]}" r="5" fill="${KID[i%6]}"/><circle cx="${c[0]}" cy="${c[1]}" r="5" fill="${KID[i%6]}"/>`});
   if(flash)s+=`<path d="${cur(flash[0],flash[1])}" stroke="#C0573E" stroke-width="3" stroke-dasharray="7 6" fill="none"/>`;if(tmp)s+=`<path d="M${tmp[0][0]} ${tmp[0][1]} L${tmp[1][0]} ${tmp[1][1]}" stroke="#857E73" stroke-width="2.5" stroke-dasharray="5 5" fill="none"/>`;svg.innerHTML=s}
  const miss={};function link(l,r){const i=+l.dataset.i,j=+r.dataset.j;if(i===j){done[i]=1;l.classList.add("ok");r.classList.add("ok");if(!miss[i])box.ok++;box.left--;box.upd()}
   else{miss[i]=1;flash=[pt(l,"l"),pt(r,"r")];l.classList.add("no");r.classList.add("no");setTimeout(()=>{flash=null;l.classList.remove("no");r.classList.remove("no");draw()},650)}sel=null;mt.querySelectorAll(".on").forEach(e=>e.classList.remove("on"));draw()}
  const tap=el=>{if(el.classList.contains("ok"))return;const isL=el.classList.contains("ml");if(sel&&sel.classList.contains("ml")!==isL){isL?link(el,sel):link(sel,el);return}
   mt.querySelectorAll(".on").forEach(e=>e.classList.remove("on"));sel=sel===el?null:el;if(sel)el.classList.add("on")};
  let st=null;mt.addEventListener("pointerdown",e=>{const el=e.target.closest(".ml,.mr");if(!el||el.classList.contains("ok")||e.button)return;st={el,x:e.clientX,y:e.clientY,mv:false}});
  mt.addEventListener("pointermove",e=>{if(!st)return;if(!st.mv){if(Math.hypot(e.clientX-st.x,e.clientY-st.y)<7)return;st.mv=true;try{mt.setPointerCapture(e.pointerId)}catch(er){}}
   const m=mt.getBoundingClientRect();tmp=[pt(st.el,st.el.classList.contains("ml")?"l":"r"),[e.clientX-m.left,e.clientY-m.top]];draw();e.preventDefault()});
  mt.addEventListener("pointerup",e=>{if(!st)return;const s=st;st=null;tmp=null;if(!s.mv){tap(s.el);return}const t=(document.elementFromPoint(e.clientX,e.clientY)||{closest:()=>null}).closest(".ml,.mr");
   if(t&&!t.classList.contains("ok")&&t.classList.contains("ml")!==s.el.classList.contains("ml"))s.el.classList.contains("ml")?link(s.el,t):link(t,s.el);else draw()});
  if(window.ResizeObserver)new ResizeObserver(draw).observe(mt);draw();return n},
 order(x,b,box){b.innerHTML=`<p class="hint">${L.tap}</p>`+x.items.map((it,i)=>`<div class="it" data-i="${i}"><span class="n">${i+1}.</span><div class="ans" data-ph="${esc(L.ph)}"></div><div class="tb">${it.S.map(k=>`<span class="tile" data-k="${k}" tabindex="0" lang="${tl}">${esc(it.parts[k])}</span>`).join("")}</div></div>`).join("");
  const nrm=s=>s.toLowerCase().replace(/[.,!?;:„“"]/g," ").replace(/\s+/g," ").trim();
  b.querySelectorAll(".it").forEach(r=>{const it=x.items[+r.dataset.i],ans=r.querySelector(".ans"),tb=r.querySelector(".tb");let miss=0,fin=false;
   const home=t=>{const k=+t.dataset.k,a=[...tb.children].find(c=>it.S.indexOf(+c.dataset.k)>it.S.indexOf(k));a?a.before(t):tb.appendChild(t)};
   const chk=()=>{ans.classList.remove("bad");if(tb.querySelector(".tile"))return;const v=[...ans.children].map(t=>t.textContent).join(" ");
    if(nrm(v)===nrm(it.a)){fin=true;ans.classList.add("ok");ans.insertAdjacentHTML("afterend",`<span class="note" lang="${tl}">${esc(it.a)}</span>`);if(!miss)box.ok++;box.left--;box.upd()}else{miss++;ans.classList.add("bad")}};
   const spot=(z,X,Y)=>{for(const c of z.querySelectorAll(".tile:not(.hold)")){const q=c.getBoundingClientRect();if(Y<q.top-4)return c;if(Y<=q.bottom+4&&X<q.left+q.width/2)return c}return null};
   let ph=null;dragger(r,{pick:".tile",tap:t=>{if(fin)return;t.parentElement===tb?ans.appendChild(t):home(t);chk()},
    over:(t,el,e)=>{if(!t){if(ph&&!ph.parentNode)ph=null;return}if(!ph){ph=document.createElement("span");ph.className="ph";ph.style.width=t.offsetWidth+"px"}const z=el&&el.closest&&el.closest(".ans,.tb");
     if(z&&z.closest(".it")===r){const s=spot(z,e.clientX,e.clientY);s?s.before(ph):z.appendChild(ph)}else if(ph.parentNode)ph.remove()},
    drop:t=>{if(fin){if(ph)ph.remove();ph=null;return}if(ph&&ph.parentNode){if(ph.parentNode===tb){ph.remove();home(t)}else ph.replaceWith(t)}ph=null;chk()}})});return x.items.length},
 sort(x,b,box){b.innerHTML=`<p class="hint">${L.tap}</p><div class="bank">${x.items.map((w,i)=>`<span class="chip" data-i="${i}" tabindex="0" lang="${tl}">${esc(w[0])}</span>`).join("")}</div><div class="cols" style="grid-template-columns:repeat(${x.cols.length},minmax(0,1fr))">${x.cols.map((c,j)=>`<div class="col" data-drop="${j}"><h3 lang="${tl}">${esc(c)}</h3></div>`).join("")}</div>`;
  const miss={},sel={c:null};const put=(c,col)=>{if(!col)return;const i=+c.dataset.i;if(+col.dataset.drop===x.items[i][1]){col.appendChild(c);c.classList.remove("sel");c.style.cursor="default";c.dataset.done=1;if(!miss[i])box.ok++;box.left--;box.upd()}
   else{miss[i]=1;c.classList.add("shake");col.classList.add("shake");setTimeout(()=>{c.classList.remove("shake");col.classList.remove("shake")},460)}};
  dragger(b,{pick:".bank .chip",tap:c=>{if(sel.c)sel.c.classList.remove("sel");sel.c=sel.c===c?null:c;if(sel.c)c.classList.add("sel")},drop:(c,t)=>put(c,t&&t.closest("[data-drop]")),
   over:(c,t)=>{b.querySelectorAll(".col.over").forEach(g=>g.classList.remove("over"));const g=t&&t.closest&&t.closest("[data-drop]");if(c&&g)g.classList.add("over")}});
  b.addEventListener("click",e=>{const col=e.target.closest("[data-drop]");if(col&&sel.c){put(sel.c,col);if(sel.c)sel.c.classList.remove("sel");sel.c=null}});return x.items.length}};
document.querySelectorAll(".ex.xt").forEach(ex=>{const k=ex.dataset.k,x=D.ex[+k],b=ex.querySelector(".xb");
 const run=()=>{const box={ok:0,n:0,left:0,upd:()=>score(k,ex,box)};const n=R[x.type](x,b,box);if(n==null){ex.querySelector(".xt-bar").remove();return}box.n=box.left=n;
  const sc=ex.querySelector(".xt-sc");sc.textContent=ST[k]?`✓ ${ST[k].ok} / ${ST[k].n}`:`0 / ${n}`};
 run();const re=ex.querySelector(".xt-re");if(re)re.onclick=()=>run()});
total()})();"""


def shuffled(seq, rnd, bad=None, tries=200):
    """перестановка индексов, не совпадающая с исходным порядком (и без условий bad)"""
    idx = list(range(len(seq)))
    for _ in range(tries):
        rnd.shuffle(idx)
        if len(idx) < 2 or (idx != sorted(idx) and not (bad and bad(idx))): return idx[:]
    return idx[:]


def toks(s):
    return re.sub(r"[.,!?;:„“\"]", " ", s.lower()).split()


def check(spec):
    err, warn = [], []
    ex = spec.get("ex", [])
    if not 5 <= len(ex) <= 8: warn.append(f"заданий {len(ex)} — нужно 5–8")
    types = {x.get("type") for x in ex}
    if len(types - {"cards"}) < 3: err.append("нужно минимум 3 разных типа интерактива (choice, drag, match, order, sort)")
    for k, x in enumerate(ex, 1):
        t = x.get("type")
        if t not in ICON: err.append(f"+{k}: тип «{t}» — нет такого (только интерактив: {', '.join(ICON)})"); continue
        n = len(x.get("items", x.get("pairs", []))) if t != "cards" else len(spec.get("words", []))
        lo, hi = (6, 12) if t == "sort" else (4, 8) if t != "cards" else (4, 16)
        if not lo <= n <= hi: err.append(f"+{k} {t}: пунктов {n} — нужно {lo}–{hi}")
        if t == "choice":
            for i, it in enumerate(x["items"], 1):
                if not 2 <= len(it.get("o", [])) <= 4 or not 0 <= it.get("a", -1) < len(it.get("o", [])): err.append(f"+{k}.{i}: варианты 2–4 и номер ответа a")
                if len(set(it.get("o", []))) != len(it.get("o", [])): err.append(f"+{k}.{i}: варианты повторяются")
                if "___" not in it.get("q", "") and len(it.get("q", "")) > 0 and not it["q"].rstrip().endswith("?"): warn.append(f"+{k}.{i}: нет пропуска «___» (ок, если это вопрос)")
        if t == "drag":
            bank = x.get("bank", [])
            if len(set(bank)) != len(bank): err.append(f"+{k}: в банке повторы — каждое слово один раз")
            for i, it in enumerate(x["items"], 1):
                if it.get("a") not in bank: err.append(f"+{k}.{i}: ответа «{it.get('a')}» нет в банке")
                if it.get("q", "").count("___") != 1: err.append(f"+{k}.{i}: нужен ровно один пропуск «___»")
            if len(bank) > len(x["items"]) + 2: warn.append(f"+{k}: лишних слов в банке больше 2")
        if t == "match":
            l = [p[0] for p in x["pairs"]]; r = [p[1] for p in x["pairs"]]
            if len(set(l)) != len(l) or len(set(r)) != len(r): err.append(f"+{k}: в парах повторы")
        if t == "order":
            for i, it in enumerate(x["items"], 1):
                if len(it.get("parts", [])) < 3: err.append(f"+{k}.{i}: меньше 3 кирпичиков")
                a, p = toks(it.get("a", "")), toks(" ".join(it.get("parts", [])))
                if sorted(a) != sorted(p): err.append(f"+{k}.{i}: кирпичики не складываются в ответ «{it.get('a')}»")
        if t == "sort":
            for i, w in enumerate(x["items"], 1):
                if not 0 <= w[1] < len(x.get("cols", [])): err.append(f"+{k}.{i}: колонка {w[1]} — нет такой")
        if t in ("drag", "choice", "order", "match", "sort") and re.search(r"напиш|впиш|write|напиши", x.get("task", ""), re.I):
            err.append(f"+{k}: в доп. упражнениях не пишут — только выбрать / перетащить / соединить")
    return err, warn


def lesson_overlap(spec, pages):
    txt = " ".join(re.sub(r"<[^>]+>", " ", open(p, encoding="utf-8").read()) for p in pages).lower()
    out = []
    for w in spec.get("words", []):
        core = re.sub(r"^(der|die|das|a|an|the|to)\s+", "", w["w"].split(",")[0].strip().lower())
        if core and re.search(r"(?<![a-zäöüß])" + re.escape(core) + r"(?![a-zäöüß])", txt): out.append(w["w"])
    return out


def build(spec, seed=7):
    rnd = random.Random(seed); lang = spec.get("lang", "uk"); L = T[lang]; e = html.escape
    D = {"L": L, "tl": spec.get("tl", "de"), "words": spec.get("words", []), "ex": []}
    for x in spec["ex"]:
        x = json.loads(json.dumps(x))
        if x["type"] == "choice":
            for it in x["items"]:
                o = it["o"]; order = shuffled(o, rnd); ans = o[it["a"]]; it["o"] = [o[i] for i in order]; it["a"] = it["o"].index(ans)
        if x["type"] == "drag": x["bank"] = [x["bank"][i] for i in shuffled(x["bank"], rnd)]
        if x["type"] == "match": x["R"] = shuffled(x["pairs"], rnd, bad=lambda idx: any(i == j for i, j in enumerate(idx)))
        if x["type"] == "order":
            for it in x["items"]: it["S"] = shuffled(it["parts"], rnd, bad=lambda idx: idx[0] == 0)
        if x["type"] == "sort": x["items"] = [x["items"][i] for i in shuffled(x["items"], rnd)]
        D["ex"].append(x)
    data = base64.b64encode(json.dumps(D, ensure_ascii=False).encode("utf-8")).decode()
    exs = "".join(f'<div class="ex wide xt" data-k="{k}"><h2><span class="stars">{STARS[x["type"]]}</span><span class="num">+{k + 1}</span><span>{ICON[x["type"]]}</span>{e(x.get("title", ""))}</h2>'
                  f'<div><p class="task">{e(x.get("task", ""))}</p><div class="xb"></div><div class="xt-bar"><span class="xt-sc"></span><button type="button" class="xt-re">{L["again"]}</button></div></div></div>\n'
                  for k, x in enumerate(D["ex"]))
    cards_first = any(x["type"] == "cards" for x in D["ex"][:1])
    title = spec.get("title", "")
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} · {L['foot']}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600;700&display=swap" rel="stylesheet"><style>
{CSS}
</style></head><body><div class="page"><div class="chap"><h1>{e(title)}</h1><div class="bubble">+</div></div>
<p class="xt-intro">{L['intro']}</p>
{'' if cards_first else ''}<div class="sec">{L['exs']}</div>
{exs}<div class="xt-total"></div>
<div class="foot"><span>{L['foot']}</span><b>{e(spec.get('level', ''))}</b>{(' · ' + e(spec['rule'])) if spec.get('rule') else ''}</div></div>
<script type="application/octet-stream" id="xt-data">{data}</script><script>{JS}</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec"); ap.add_argument("--out", required=True); ap.add_argument("--lesson", nargs="*", default=[]); ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    err, warn = check(spec)
    if a.lesson:
        ov = lesson_overlap(spec, a.lesson)
        if ov: warn.append("было в уроке (замени на слова темы, которых в упражнениях урока не было): " + ", ".join(ov))
    for w in warn: print("  ⚠", w)
    if err:
        for x in err: print("  ✗", x)
        sys.exit("доп. упражнения не собраны — исправь extra.json")
    open(a.out, "w", encoding="utf-8").write(build(spec, a.seed))
    kinds = ", ".join(f"{x['type']}" for x in spec["ex"])
    print(f"{a.out}: {len(spec['ex'])} заданий ({kinds}); новых слов {len(spec.get('words', []))}")


if __name__ == "__main__":
    main()
