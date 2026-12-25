#!/usr/bin/env python3
"""🎧 Аудио на странице урока (21.12.2026, просьба преподавателя): короткие аудиоупражнения в Частях 1–3.

В разметке урока пункт аудиоупражнения содержит метку записи:
    <p><span class="n">1.</span><span class="au" data-au="p1-1"></span> Was hat Anna vergessen? [das Handtuch / den Schlüssel]</p>
Скрипт:
- ставит вместо метки кнопки 🔊 (слушать / остановить) и 🐢 (медленнее, ×0,75);
- кладёт mp3 из --audio (их делает tools/lesson_tts.py) прямо в страницу (страница самодостаточна: сайт, архив, файл);
  записи нет — плеер прочтёт текст из audio.json голосом браузера (и скрипт об этом пишет);
- ВИДЕОУРОК: нажатие 🔊 у преподавателя или у ученика запускает ту же запись у обоих одновременно (и ■ — останавливает у обоих).
  Звук играет у каждого в своём браузере (чисто, без потерь звонка), команда идёт тем же каналом, что ответы упражнений:
  событие «ia:change» {x: {au: …}} → mn.js → собеседнику → window.__ia.patch (часть «au», как «dtz» у render_dtz.py).
  Если браузер собеседника не дал запустить звук сам — у него всплывает кнопка «🔊 Натисни, щоб почути запис».
- караоке (23.12): у записи есть <id>.cue.json (lesson_tts.py, реплики "you") — в паузах появляется «🎤 Твоя реплика» с дорожкой времени, потом звучит образец;
- скорость: для Starter / A1 / A2 — ×0,9 (тон сохраняется), с B1 — ×1; 🐢 — ×0,75.
Повторный запуск заменяет прежний слой (<!--au-layer--> … <!--/au-layer-->); interact.py и decor.py слой не трогают.
Порядок: … → decor.py → interact.py → au_layer.py → публикация.

  python3 homework_site/tools/au_layer.py part1.html --audio audio --json audio.json --level A2 [--lang de]
  python3 homework_site/tools/au_layer.py part1.html --report        что на странице: метки, кнопки, записи внутри
"""
import argparse, base64, html, json, os, re, sys

MS, ME = "<!--au-layer-->", "<!--/au-layer-->"

CSS = r""".au-w{display:inline-flex;gap:4px;vertical-align:middle;margin:0 6px 0 2px;white-space:nowrap}
.au-b,.au-s{display:inline-flex;align-items:center;justify-content:center;cursor:pointer;user-select:none;-webkit-user-select:none;border-radius:999px;
 border:1.5px solid var(--acc,#E39A2D);background:#FFF6E2;line-height:1;transition:background .15s,box-shadow .15s,transform .1s;outline:none}
.au-b{min-width:34px;height:30px;font-size:17px;padding:0 8px}.au-s{min-width:26px;height:24px;font-size:13px;padding:0 5px;border-color:var(--accline,#F2CF8E);background:#fff;opacity:.85}
.au-b:hover,.au-s:hover,.au-b:focus-visible,.au-s:focus-visible{box-shadow:0 0 0 3px rgba(227,154,45,.25)}.au-b:active,.au-s:active{transform:scale(.94)}
.au-b.on{background:#FFE08A;animation:auP 1.1s ease-in-out infinite}.au-s.on{background:#E8F3FF;border-color:#2F7FC8;opacity:1}
@keyframes auP{0%,100%{box-shadow:0 0 0 0 rgba(227,154,45,.45)}50%{box-shadow:0 0 0 6px rgba(227,154,45,0)}}
.au-toast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:100000;background:#2F2C28;color:#fff;border:0;border-radius:999px;
 padding:12px 20px;font:600 16px/1.2 inherit;box-shadow:0 8px 24px rgba(0,0,0,.25);cursor:pointer}
.au-who{position:fixed;left:50%;top:14px;transform:translateX(-50%);z-index:100000;background:#FFF6E2;border:1.5px solid #E39A2D;color:#5B4A2E;border-radius:999px;
 padding:6px 14px;font:14px/1.2 inherit;pointer-events:none;opacity:0;transition:opacity .3s}.au-who.show{opacity:1}
.au-you{position:fixed;left:50%;top:14px;transform:translate(-50%,-12px);z-index:100001;min-width:210px;overflow:hidden;background:linear-gradient(180deg,#F4FFF9,#DDF6EA);
 border:2px solid #2BA57A;color:#16795A;border-radius:999px;padding:10px 24px;font:700 17px/1.2 inherit;text-align:center;box-shadow:0 10px 28px rgba(43,165,122,.32);pointer-events:none;opacity:0;transition:opacity .2s,transform .3s cubic-bezier(.2,.9,.3,1.3)}
.au-you.show{opacity:1;transform:translate(-50%,0)}.au-you i{position:absolute;left:0;bottom:0;height:4px;width:100%;transform-origin:0 50%;transform:scaleX(var(--k,1));background:#2BA57A}
@media print{.au-you{display:none!important}}
@media print{.au-s{display:none!important}.au-b{border:0;background:none;animation:none}}"""

JS = r"""(()=>{"use strict";if(window.__auLayer)return;window.__auLayer=1;
const D=JSON.parse(document.getElementById("au-data").textContent),UK=(document.documentElement.lang||"").slice(0,2)!=="ru";
const T=UK?{tap:"🔊 Натисни, щоб почути запис",you:"🗣️ Твоя репліка",peer:"🎧 Запис увімкнено разом",slow:"повільніше",play:"слухати / зупинити"}:{tap:"🔊 Нажми, чтобы услышать запись",you:"🗣️ Твоя реплика",peer:"🎧 Запись включена вместе",slow:"медленнее",play:"слушать / остановить"};
const A=new Audio();A.preload="auto";let cur=null,toast=null,whoT=0;
const btns=id=>Array.from(document.querySelectorAll('.au-b[data-au="'+id+'"],.au-s[data-au="'+id+'"]'));
const mark=(id,slow,on)=>btns(id).forEach(b=>b.classList.toggle("on",on&&(b.classList.contains("au-b")||slow)));
let youB=null;
function you(){const Q=cur&&!cur.tts&&(D.q||{})[cur.id],t=A.currentTime,c=Q&&Q.find(z=>t>=z[0]&&t<z[1]);
 if(!c){if(youB)youB.classList.remove("show");return}
 if(!youB){youB=document.createElement("div");youB.className="au-you";youB.setAttribute("role","status");youB.append(T.you,document.createElement("i"));document.body.appendChild(youB)}
 if(!youB.classList.contains("show"))youB.classList.add("show");youB.style.setProperty("--k",((c[1]-t)/(c[1]-c[0])).toFixed(3))}
function tick(){you();if(cur)requestAnimationFrame(tick)}
function done(){if(youB)youB.classList.remove("show");if(cur)mark(cur.id,cur.slow,false);cur=null}
A.addEventListener("ended",done);A.addEventListener("pause",()=>{if(A.ended||!cur||cur.tts||Date.now()-cur.t0<400)return;done()});   /* пауза системой (звонок, блокировка) */
function who(){let w=document.querySelector(".au-who");if(!w){w=document.createElement("div");w.className="au-who";w.textContent=T.peer;document.body.appendChild(w)}
 w.classList.add("show");clearTimeout(whoT);whoT=setTimeout(()=>w.classList.remove("show"),2500)}
function stop(){try{A.pause()}catch(e){}try{speechSynthesis.cancel()}catch(e){}done()}
function tts(id,slow){const L=(D.t||{})[id];if(!L||!window.speechSynthesis)return done();speechSynthesis.cancel();
 const vs=speechSynthesis.getVoices(),pre=D.lang.slice(0,2).toLowerCase();let i=0;cur.tts=1;
 const nx=()=>{if(!cur||cur.id!==id||i>=L.length)return done();const u=new SpeechSynthesisUtterance(L[i++]);u.lang=D.lang;
  const v=vs.find(x=>x.lang.toLowerCase().startsWith(pre));if(v)u.voice=v;u.rate=(slow?.75:D.rate)*.95;u.onend=()=>setTimeout(nx,350);speechSynthesis.speak(u)};nx()}
function play(id,slow,remote){stop();cur={id,slow,t0:Date.now()};mark(id,slow,true);const src=(D.a||{})[id];
 if(!src){tts(id,slow);return}
 if(A.getAttribute("src")!==src)A.src=src;try{A.currentTime=0}catch(e){}A.preservesPitch=true;A.mozPreservesPitch=true;A.webkitPreservesPitch=true;
 A.playbackRate=slow?.75:D.rate;const p=A.play();if((D.q||{})[id])requestAnimationFrame(tick);
 if(p&&p.catch)p.catch(()=>{done();if(remote)ask(id,slow)});if(remote)who()}
function ask(id,slow){if(toast)toast.remove();toast=document.createElement("button");toast.type="button";toast.className="au-toast";toast.textContent=T.tap;
 toast.onclick=()=>{toast.remove();toast=null;play(id,slow,false)};document.body.appendChild(toast);setTimeout(()=>{if(toast){toast.remove();toast=null}},15000)}
/* видеоурок: команда собеседнику тем же каналом, что ответы упражнений (interact.py → mn.js) */
let n=0;const emit=c=>{try{document.dispatchEvent(new CustomEvent("ia:change",{detail:{x:{au:{s:[["c",c+":"+(Date.now()%1e9)+":"+(++n)]],d:[]}}}}))}catch(e){}};
const seen=new Set();
function recv(c){if(typeof c!=="string"||seen.has(c))return;seen.add(c);const m=c.split(":");if(m[0]==="p"&&(D.a[m[1]]||(D.t||{})[m[1]]))play(m[1],m[2]==="1",true);else if(m[0]==="s")stop()}
const wrap=()=>{let ia=window.__ia,own=false;if(!ia){ia=window.__ia={v:2,ready:false,patch:()=>0,setAll:()=>0,mem:()=>{},full:()=>({})};own=true}
 if(ia._au)return;ia._au=1;const P=ia.patch;
 ia.patch=function(x){let k=P.apply(ia,arguments)||0;const p=x&&x.au;if(p&&Array.isArray(p.s))p.s.slice(0,5).forEach(e=>{if(Array.isArray(e)&&e[0]==="c")recv(e[1])});return k};
 if(own){ia.ready=true;try{document.dispatchEvent(new CustomEvent("ia:ready"))}catch(e){}}};
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",()=>setTimeout(wrap,0));else setTimeout(wrap,0);
function act(e){const b=e.target.closest&&e.target.closest(".au-b,.au-s");if(!b)return;e.preventDefault();e.stopPropagation();
 const id=b.dataset.au,slow=b.classList.contains("au-s");
 if(cur&&cur.id===id&&!!cur.slow===slow){stop();emit("s:"+id);return}
 play(id,slow,false);emit("p:"+id+":"+(slow?1:0))}
document.addEventListener("click",act,true);
document.addEventListener("keydown",e=>{if((e.key==="Enter"||e.key===" ")&&e.target.closest&&e.target.closest(".au-b,.au-s"))act(e)},true);
document.querySelectorAll(".au-b").forEach(b=>b.title=T.play);document.querySelectorAll(".au-s").forEach(b=>b.title=T.slow);
})();"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+"); ap.add_argument("--audio", default="audio"); ap.add_argument("--json", action="append", default=[])
    ap.add_argument("--level", default="A2"); ap.add_argument("--lang", default=""); ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    texts, lang = {}, a.lang
    for j in a.json:
        d = json.load(open(j, encoding="utf-8")); lang = lang or d.get("lang", "de")
        for it in d.get("items", []): texts[it["id"]] = [ln.get("t", "") for ln in it.get("lines", [])]
    lang = lang or "de"
    rate = 0.9 if re.match(r"(?i)(starter|a1|a2|stufe [1-4]\b)", a.level) else 1.0
    bad = 0
    for page in a.pages:
        s = open(page, encoding="utf-8").read()
        s = re.sub(re.escape(MS) + r".*?" + re.escape(ME), "", s, flags=re.S)
        if a.report:
            ids = re.findall(r'class="au(?:-b)?" data-au="([\w-]+)"', s)
            print(f"{page}: меток и кнопок 🔊 — {len(set(ids))}: {', '.join(sorted(set(ids))) or '—'}"); continue
        # кнопки на место меток (и пересборка уже поставленных)
        s = re.sub(r'<span class="au-w">.*?</span></span>', lambda m: '<span class="au" data-au="%s"></span>' % re.search(r'data-au="([\w-]+)"', m.group(0)).group(1), s)
        ids = list(dict.fromkeys(re.findall(r'<span class="au" data-au="([\w-]+)"></span>', s)))
        if not ids: print(f"{page}: меток <span class=\"au\" data-au=\"…\"></span> нет — слой не нужен"); open(page, "w", encoding="utf-8").write(s); continue
        s = re.sub(r'<span class="au" data-au="([\w-]+)"></span>',
                   r'<span class="au-w"><span class="au-b" data-au="\1" role="button" tabindex="0" aria-label="🔊">🔊</span><span class="au-s" data-au="\1" role="button" tabindex="0" aria-label="🐢">🐢</span></span>', s)
        A, Tx, Q = {}, {}, {}
        for i in ids:
            mp = os.path.join(a.audio, i + ".mp3")
            cq = os.path.join(a.audio, i + ".cue.json")
            if os.path.exists(mp) and os.path.exists(cq): Q[i] = json.load(open(cq))
            if os.path.exists(mp): A[i] = "data:audio/mpeg;base64," + base64.b64encode(open(mp, "rb").read()).decode()
            elif i in texts: Tx[i] = texts[i]; print(f"  ВНИМАНИЕ {i}: mp3 нет — страница прочтёт голосом браузера (запусти lesson_tts.py и этот скрипт снова)")
            else: print(f"  ОШИБКА {i}: нет ни mp3, ни текста в --json — кнопка будет молчать"); bad += 1
        loc = {"de": "de-DE", "en": "en-US"}.get(lang, lang)
        data = json.dumps({"lang": loc, "rate": rate, "a": A, "t": Tx, "q": Q}, ensure_ascii=False).replace("</", "<\\/")
        layer = (f'{MS}<style>{CSS}</style><script type="application/json" id="au-data">{data}</script><script>{JS}</script>{ME}')
        s = s.replace("</body>", layer + "</body>", 1) if "</body>" in s else s + layer
        open(page, "w", encoding="utf-8").write(s)
        kb = sum(len(v) for v in A.values()) * 3 // 4 // 1024
        print(f"{page}: 🎧 {len(ids)} записей ({len(A)} mp3 внутри, ≈{kb} КБ; голосом браузера — {len(Tx)}" + (f", караоке — {len(Q)}" if Q else "") + f"), скорость ×{rate}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
