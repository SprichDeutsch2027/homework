#!/usr/bin/env python3
"""Тест на уровень для нового ученика (23.12.2026, решение преподавателя; устройство — как у тестов на уровень к учебникам):
50 пунктов — мини-диалог из двух реплик и 4 варианта, по порядку уровней A1 (16) → A2 (14) → B1 (12) → B2 (8).
Блок сдан на 75 % и больше — идём дальше; меньше 40 % — тест сам заканчивается. Итог: с какого уровня начать и какие темы повторить.
Результат никуда не отправляется: кнопка «Скопировать для преподавателя».
Пункты — tools/level/de.txt и en.txt. Сборка: python3 tools/level_build.py  → level.html (адреса: level.html?t=de, level.html?t=en, &l=ru|uk)."""
import json, os, random
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..")
D = {}
for tl in ("de", "en"):
    rnd = random.Random("level-" + tl); L = []
    for l in open(os.path.join(H, "level", tl + ".txt"), encoding="utf-8"):
        if l.strip() and l[0] != "#":
            z = [x.strip() for x in l.split(" | ")]; o = z[3:]; assert len(z) == 7 and len(set(o)) == 4 and "___" in z[2], l
            k = o[:]; rnd.shuffle(k); L.append([z[0], z[1], z[2], k, k.index(o[0])])
    assert len(L) == 50; D[tl] = L
HTML = r'''<!DOCTYPE html>
<html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>Тест на рівень · Sprich Deutsch</title><link rel="icon" type="image/png" sizes="32x32" href="img/app/favicon-32.png?v=2"><link rel="stylesheet" href="fonts/fonts.css?v=2">
<style>
:root{--ink:#1C2238;--mute:#636A82;--paper:#F4F5F9;--line:#E2E5EE;--v:#7357F6;--vd:#5B41DB;--ok:#16795A;--wash:#EFEAFF}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.5 'Onest',system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:720px;margin:0 auto;padding:22px 18px 90px}
h1{font:700 clamp(27px,5vw,40px)/1.1 'Unbounded','Onest',sans-serif;letter-spacing:-.03em;margin:18px 0 8px;text-wrap:balance}
p{margin:0 0 14px}.sub{color:var(--mute);max-width:58ch}
.card{background:#fff;border:1px solid var(--line);border-radius:22px;padding:24px;margin:16px 0}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
button{font:600 16px 'Onest',sans-serif;color:var(--ink);cursor:pointer}
.b{min-height:48px;padding:0 20px;border-radius:15px;border:1px solid var(--line);background:#fff}.b:hover,.b:focus-visible{border-color:var(--v);outline:none}
.b.main{background:var(--v);border-color:var(--v);color:#fff;min-height:54px;padding:0 28px}.b.main:hover{background:var(--vd)}
.b.on{background:var(--ink);border-color:var(--ink);color:#fff}
.track{display:grid;grid-template-columns:16fr 14fr 12fr 8fr;gap:6px;margin:6px 0 18px}.track div{font-size:13px;color:var(--mute);font-weight:600}
.track i{display:block;height:8px;border-radius:9px;background:var(--line);overflow:hidden;margin-bottom:4px}.track i:after{content:"";display:block;height:100%;width:var(--w,0%);background:var(--v);border-radius:9px;transition:width .3s}
.say{font-size:clamp(19px,2.8vw,23px);line-height:1.45;margin:0 0 6px;padding:11px 16px;border-radius:18px 18px 18px 6px;background:var(--wash);width:fit-content;max-width:92%}
.say+.say{margin-left:auto;border-radius:18px 18px 6px 18px;background:#E3F1FC}
.gap{display:inline-block;min-width:74px;border-bottom:3px solid var(--v)}
.opts{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:22px 0 12px}.opts .b{min-height:58px;font-size:18px;overflow-wrap:anywhere;padding:8px 14px}
@media(max-width:480px){.opts{grid-template-columns:1fr}.card{padding:18px}}
.idk{border:0;background:none;color:var(--mute);padding:10px;text-decoration:underline;text-underline-offset:3px}
.big{font:700 clamp(46px,11vw,76px)/1 'Unbounded','Onest',sans-serif;color:var(--v);letter-spacing:-.04em;margin:4px 0 10px}
table{border-collapse:collapse;width:100%;margin:8px 0 16px}td{padding:9px 6px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}td:last-child{text-align:right;font-weight:600}
.tags{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 16px}.tags span{padding:5px 13px;border-radius:999px;background:var(--wash);color:var(--vd);font-weight:600;font-size:15px}
.q{animation:in .28s ease-out}@keyframes in{from{opacity:0;transform:translateX(14px)}to{opacity:1;transform:none}}@media(prefers-reduced-motion:reduce){.q{animation:none}}
</style></head><body><main id="m"></main>
<script type="application/json" id="d">__DATA__</script>
<script>(()=>{"use strict";
const D=JSON.parse(document.getElementById("d").textContent),Q=new URLSearchParams(location.search),M=document.getElementById("m"),LV=["A1","A2","B1","B2"];
let L=Q.get("l")||(()=>{try{return localStorage.getItem("sd_level_l")}catch(e){return null}})()||"uk",tl=Q.get("t")==="en"?"en":"de",A=[],i=0;if(L!=="ru")L="uk";
const T={uk:{h:"Який у тебе рівень?",s:"50 коротких діалогів: від простого до складного. Обери слово, яке пасує. Не знаєш — так і скажи, вгадувати не треба. Якщо стане заважко, тест закінчиться сам.",de:"Німецька",en:"Англійська",go:"Почати",idk:"Не знаю",r:"Починай з рівня",mid:"Частину цього рівня ти вже знаєш.",top:"Усі чотири рівні складено.",rep:"Що повторити",none:"Помилок майже немає.",cp:"Скопіювати для викладача",ok:"Скопійовано ✓",ag:"Пройти ще раз",no:"не перевіряли",t:"Тест на рівень",note:"Тест перевіряє граматику й читання. Говоріння викладач послухає на першому уроці."},
ru:{h:"Какой у тебя уровень?",s:"50 коротких диалогов: от простого к сложному. Выбери слово, которое подходит. Не знаешь — так и скажи, угадывать не надо. Если станет слишком трудно, тест закончится сам.",de:"Немецкий",en:"Английский",go:"Начать",idk:"Не знаю",r:"Начинай с уровня",mid:"Часть этого уровня ты уже знаешь.",top:"Все четыре уровня сданы.",rep:"Что повторить",none:"Ошибок почти нет.",cp:"Скопировать для преподавателя",ok:"Скопировано ✓",ag:"Пройти ещё раз",no:"не проверяли",t:"Тест на уровень",note:"Тест проверяет грамматику и чтение. Речь преподаватель послушает на первом уроке."}};
const E=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e},B=(x,c,f)=>{const b=E("button","b "+(c||""),x);b.type="button";b.onclick=f;return b};
const cnt=b=>{const I=D[tl].map((q,k)=>[q,k]).filter(z=>z[0][0]===b),a=I.filter(z=>A[z[1]]!=null);return{n:I.length,d:a.length,ok:a.filter(z=>A[z[1]]===z[0][4]).length,bad:a.filter(z=>A[z[1]]!==z[0][4]).map(z=>z[0][1])}};
function start(){document.documentElement.lang=L;const t=T[L];document.title=t.t+" · Sprich Deutsch";M.textContent="";A=[];i=0;
 M.append(E("h1","",t.h),E("p","sub",t.s));const c=E("div","card"),r=E("div","row");["de","en"].forEach(k=>r.append(B(t[k],tl===k?"on":"",()=>{tl=k;start()})));
 const r2=E("div","row");r2.style.margin="16px 0 0";r2.append(B(t.go,"main",quest));["uk","ru"].forEach(k=>r2.append(B(k==="uk"?"Українською":"По-русски",L===k?"on":"",()=>{L=k;try{localStorage.setItem("sd_level_l",k)}catch(e){}start()})));c.append(r,r2);M.append(c)}
function track(){const w=E("div","track");LV.forEach(b=>{const c=cnt(b),d=E("div"),k=E("i");k.style.setProperty("--w",100*c.d/c.n+"%");d.append(k,b);w.append(d)});return w}
function quest(){const q=D[tl][i],t=T[L];M.textContent="";M.append(track());const c=E("div","card q");
 q[2].split(/\s*(?=[■▲])/).filter(Boolean).forEach(s=>{const p=E("p","say"),z=s.replace(/^[■▲]\s*/,"").split("___");p.lang=tl;p.append(z[0]);if(z.length>1)p.append(E("span","gap"),z[1]);c.append(p)});
 const o=E("div","opts");q[3].forEach((x,k)=>{const b=B(x,"",()=>ans(k));b.lang=tl;o.append(b)});const n=E("button","idk",t.idk);n.type="button";n.onclick=()=>ans(-1);c.append(o,n);M.append(c)}
function ans(k){const b=D[tl][i][0];A[i]=k;i++;if(i>=50)return done();if(D[tl][i][0]!==b){const c=cnt(b);if(c.ok/c.n<.4)return done()}quest()}
function done(){const t=T[L],R=LV.map(b=>[b,cnt(b)]);let lv=null,mid=false;for(const[b,c]of R){if(c.d<c.n||c.ok/c.n<.75){lv=b;mid=c.d===c.n&&c.ok/c.n>=.5;break}}const top=!lv;lv=lv||"C1";
 const F={};R.forEach(([b,c])=>{if(top||LV.indexOf(b)<=LV.indexOf(lv))c.bad.forEach(x=>F[x]=(F[x]||0)+1)});const W=Object.keys(F).slice(0,12);
 M.textContent="";const c=E("div","card q");c.append(E("p","sub",t.r),E("div","big",lv));if(top||mid)c.append(E("p","",top?t.top:t.mid));
 const tb=E("table");R.forEach(([b,x])=>{const r=E("tr");r.append(E("td","",b),E("td","",x.d?x.ok+" / "+x.n+" · "+Math.round(100*x.ok/x.n)+" %":t.no));tb.append(r)});c.append(tb,E("p","sub",t.rep));
 const g=E("div","tags");(W.length?W:[t.none]).forEach(x=>g.append(E("span","",x)));c.append(g,E("p","sub",t.note));
 const txt=t.t+" · "+t[tl]+"\n"+t.r+": "+lv+"\n"+R.map(([b,x])=>b+": "+(x.d?x.ok+"/"+x.n:t.no)).join(" · ")+"\n"+t.rep+": "+(W.join("; ")||"—");
 const r=E("div","row"),cp=B(t.cp,"main",async()=>{try{await navigator.clipboard.writeText(txt)}catch(e){const a=E("textarea");a.value=txt;document.body.append(a);a.select();document.execCommand("copy");a.remove()}cp.textContent=t.ok});r.append(cp,B(t.ag,"",start));c.append(r);M.append(c);window.__level={lv,txt}}
document.addEventListener("keydown",e=>{const o=M.querySelectorAll(".opts .b");if(o.length&&/^[1-4]$/.test(e.key))o[+e.key-1].click()});start()})();</script></body></html>
'''
open(os.path.join(R, "level.html"), "w", encoding="utf-8").write(HTML.replace("__DATA__", json.dumps(D, ensure_ascii=False).replace("</", "<\\/")))
print("level.html:", {k: len(v) for k, v in D.items()})
