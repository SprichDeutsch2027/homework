#!/usr/bin/env python3
"""Плеер Hören с проверкой звука для страниц блока a2exam.py (Goethe A2: домашнее, часть 3 урока, Modelltest).

17.12.2026, пожелание преподавателя: ученик сказал, что не сделал аудирование, потому что «не было звука»,
а прежний плеер засчитывал прослушивание на каждое нажатие ▶ (даже если звук не пошёл) и в отчёт не писал ничего.

Что делает скрипт со страницей (повторный запуск заменяет прежнюю вставку, страница не портится):
- под каждым плеером: строка состояния («Запись загружается», «🔊 Звук идёт», «Остановлено системой», «Звук не запустился»),
  индикатор громкости самой записи (огибающая mp3 считается здесь, звук не идёт через Web Audio — на iPhone он
  тогда глох бы в беззвучном режиме), время «0:12 / 0:57» и полоса;
- прослушивание засчитывается, только когда запись реально прозвучала 3 секунды; ■ в последнем прослушивании не гаснет;
  счётчик новый (старые «сгоревшие» нажатия не учитываются);
- перед первым плеером — «🔈 Проверка звука»: короткая фраза тем же голосом, что и Hören (tools/a2_player_check.mp3,
  прослушивания не тратит; 17.12 вечером заменила писклявый сигнал), и «Слышу ✓ / Не слышу»;
- под каждой записью — «⬇ Скачать запись», если в странице не играет: с --mp3-dir/--mp3-url это обычный mp3-файл на сайте
  (открывается и во встроенных браузерах Telegram/Instagram), без них — файл из самой страницы; в отчёт — «скачана N»;
  «Не слышу» и ошибка запуска показывают, что проверить; страница внутри Telegram / Instagram предупреждает;
  если браузер знает, куда идёт звук (Chrome на компьютере), — пишет устройство;
- в отчёт — строка «Звук: …» и по каждой части Hören: сколько раз запись звучала, до конца ли, ошибки запуска;
  в профиль .md — строка «Звук Hören»; часть, запись которой ни разу не звучала, не попадает в «Слабые части экзамена».

Чего страница знать не может: громкость телефона и в динамик или в наушники идёт звук — поэтому проверка «Слышу».

Запуск: python3 homework_site/tools/a2_player.py <страница.html> [ещё …]   (нужен ffmpeg)
mp3 записей кладутся в audio/a2 этого клона сайта и уходят на сайт вместе со страницей (site_publish.py — git add -A,
lesson_publish.py — add audio/a2); --no-mp3 — без файлов на сайте.
"""
import argparse, base64, hashlib, re, subprocess, sys, tempfile, os, math, struct

START = 'Q(".player").forEach(p=>{'
END = 'else tts(C.lines[id]||[],end)}});'
MS, ME = "/*A2P2>*/", "/*<A2P2*/"
CSS_MS, CSS_ME = "/*A2P2css>*/", "/*<A2P2css*/"

JS = r"""
/* 17.12: плеер с проверкой звука (tools/a2_player.py) — состояние, индикатор громкости записи, честный счёт прослушиваний, строки в отчёт и профиль */
const SND=(()=>{const uk=/[іїєґ]/i.test(U.left||"");const T=uk?{
 chk:"🔈 Перевірка звуку",chkTxt:"Перед аудіюванням натисни кнопку — прозвучить коротка фраза німецькою. Прослуховування на це не витрачаються.",
 play:"▶ Перевірити звук",again:"перевірити ще раз",yes:"Чую ✓",no:"Не чую",ask:"Чуєш голос?",ok:"✓ Звук перевірено",
 help:"Що перевірити: ① гучність кнопками збоку телефона (гучність медіа, а не дзвінка); ② чи не підключені Bluetooth-навушники до іншого пристрою; ③ на комп'ютері — значок динаміка і вихід звуку; ④ відкрий сторінку в Chrome або Safari, а не всередині Telegram чи Instagram. Потім натисни «Перевірити звук» ще раз. Якщо нічого не допомагає — завантаж запис (⬇ під плеєром) і ввімкни її в плеєрі телефона.",
 inapp:"⚠️ Сторінка відкрита всередині застосунку (Telegram, Instagram…). Там звук іноді не працює — відкрий її в Chrome або Safari (⋮ або ··· → «Відкрити в браузері»).",
 load:"⏳ Запис завантажується…",on:"🔊 Звук іде",onSub:"зараз має бути чути голос",tts:"читає голос браузера",wait:"⏳ Підвантажується…",
 stop:"■ Зупинено",sys:"⏸ Зупинено системою (дзвінок, блокування екрана)",sysSub:"натисни ▶",done:"✓ Прослухано до кінця",
 fail:"⚠️ Звук не запустився",failSub:"прослуховування не зараховано. Перевір звук угорі або завантаж запис ⬇ і послухай її в плеєрі телефона",short:"не зараховано: менше 3 секунд",
 dev:"звук іде на: ",first:"Спочатку перевір звук ↑",
 rep:"Звук",rcOk:"перевірка — чую ✓",rcNo:"перевірка — «не чую»",rcNone:"перевірку не робили",heard:"звучав",times:"раз",of:"з",full:"до кінця",
 never:"запис не звучав",err:"помилок запуску",dl:"⬇ Завантажити запис",dlr:"завантажено",nh:" (запис не звучав — не зараховувати)",md:"Звук Hören: "}:{
 chk:"🔈 Проверка звука",chkTxt:"Перед аудированием нажми кнопку — прозвучит короткая фраза по-немецки. Прослушивания на это не тратятся.",
 play:"▶ Проверить звук",again:"проверить ещё раз",yes:"Слышу ✓",no:"Не слышу",ask:"Слышишь голос?",ok:"✓ Звук проверен",
 help:"Что проверить: ① громкость кнопками сбоку телефона (громкость медиа, а не звонка); ② не подключены ли Bluetooth-наушники к другому устройству; ③ на компьютере — значок динамика и выход звука; ④ открой страницу в Chrome или Safari, а не внутри Telegram или Instagram. Потом нажми «Проверить звук» ещё раз. Если ничего не помогает — скачай запись (⬇ под плеером) и включи её в плеере телефона.",
 inapp:"⚠️ Страница открыта внутри приложения (Telegram, Instagram…). Там звук иногда не работает — открой её в Chrome или Safari (⋮ или ··· → «Открыть в браузере»).",
 load:"⏳ Запись загружается…",on:"🔊 Звук идёт",onSub:"сейчас должен быть слышен голос",tts:"читает голос браузера",wait:"⏳ Подгружается…",
 stop:"■ Остановлено",sys:"⏸ Остановлено системой (звонок, блокировка экрана)",sysSub:"нажми ▶",done:"✓ Прослушано до конца",
 fail:"⚠️ Звук не запустился",failSub:"прослушивание не засчитано. Проверь звук вверху или скачай запись ⬇ и послушай её в плеере телефона",short:"не засчитано: меньше 3 секунд",
 dev:"звук идёт на: ",first:"Сначала проверь звук ↑",
 rep:"Звук",rcOk:"проверка — слышу ✓",rcNo:"проверка — «не слышу»",rcNone:"проверку не делали",heard:"звучала",times:"раз",of:"из",full:"до конца",
 never:"запись не звучала",err:"ошибок запуска",dl:"⬇ Скачать запись",dlr:"скачана",nh:" (запись не звучала — не засчитывать)",md:"Звук Hören: "};
 ST.s=ST.s&&typeof ST.s==="object"?ST.s:{};ST.s.p=ST.s.p||{};
 const rec=id=>ST.s.p[id]=ST.s.p[id]||{n:0,f:0,e:0,mx:0},hm=()=>{const d=new Date();return d.getHours()+":"+String(d.getMinutes()).padStart(2,"0")};
 const fmt=s=>Math.floor(s/60)+":"+String(Math.floor(s%60)).padStart(2,"0"),esc=s=>String(s).replace(/[<&]/g,c=>c==="<"?"&lt;":"&amp;");
 const BARS='<span class="a2m" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>',K5=[.55,.85,1,.8,.6];
 const meter=(el,lv)=>el.querySelectorAll(".a2m i").forEach((b,i)=>{const h=lv>0?Math.min(1,lv*K5[i]*(0.85+Math.random()*0.3)):0;b.style.height=(3+h*15)+"px";b.classList.toggle("on",h>0.08)});
 const lvl=(env,t)=>env?(+env.charAt(Math.min(env.length-1,Math.floor(t*10)))||0)/9:0.6;
 const inapp=/Telegram|Instagram|FBAN|FBAV|FB_IAB|MicroMessenger|Line\/|WhatsApp|Viber|; wv\)/i.test(navigator.userAgent||"");
 const dev=async()=>{try{const md=navigator.mediaDevices;if(!md||!md.enumerateDevices)return"";const l=(await md.enumerateDevices()).filter(d=>d.kind==="audiooutput"&&d.label);
  const d=l.find(x=>x.deviceId==="default")||l[0];return d?d.label.replace(/^(Default|По умолчанию|За замовчуванням)\s*-\s*/i,""):""}catch(e){return""}};
 const players=Q(".player"),secOf=p=>{const s=p.closest(".sheet"),q=s&&s.querySelector("[data-q]");return q?q.dataset.q.split("-")[0]:""};
 /* проверка звука — перед первым плеером */
 let box=null;const sync=()=>{players.forEach(p=>{const st=p.querySelector(".a2st");if(st&&st.dataset.idle==="1")st.textContent=ST.s.ok==="yes"?"":T.first})};
 if(players.length&&C.voicechk){const first=players[0],at=first.closest(".sheet")||first;at.insertAdjacentHTML("beforebegin",
  '<div class="a2snd"><div class="a2sh"><b>'+T.chk+'</b> <span class="a2sx">'+T.chkTxt+'</span></div>'+(inapp?'<div class="a2warn">'+T.inapp+'</div>':'')+
  '<div class="a2sr"><button class="a2sb">'+T.play+'</button>'+BARS+'<span class="a2sq" hidden>'+T.ask+' <button class="a2y">'+T.yes+'</button> <button class="a2n">'+T.no+'</button></span></div><div class="a2sm"></div></div>');
  box=at.previousElementSibling;const sb=box.querySelector(".a2sb"),sq=box.querySelector(".a2sq"),sm=box.querySelector(".a2sm"),ch=new Audio(C.voicechk);let raf=0;
  const done=()=>{if(ST.s.ok==="yes"){box.classList.add("ok");box.querySelector(".a2sh").innerHTML='<b>'+T.ok+'</b> <span class="a2sx">('+ST.s.at+')</span> <a href="#" class="a2re">'+T.again+'</a>';
    box.querySelector(".a2re").onclick=e=>{e.preventDefault();box.classList.remove("ok");box.querySelector(".a2sh").innerHTML='<b>'+T.chk+'</b> <span class="a2sx">'+T.chkTxt+'</span>'}}};
  const anim=()=>{meter(box,ch.paused?0:0.9);if(!ch.paused)raf=requestAnimationFrame(anim)};
  sb.onclick=()=>{sm.textContent="";sm.className="a2sm";sq.hidden=true;ch.currentTime=0;const pr=ch.play();
   ch.onplaying=()=>{cancelAnimationFrame(raf);anim();dev().then(n=>{if(n)sm.textContent="🎧 "+T.dev+n})};
   ch.onended=()=>{cancelAnimationFrame(raf);meter(box,0);sq.hidden=false};
   if(pr&&pr.catch)pr.catch(e=>{ST.s.ok="no";ST.s.at=hm();ST.s.ce=(e&&e.name)||"Error";save();sm.className="a2sm bad";sm.innerHTML="<b>"+T.fail+"</b> ("+esc(ST.s.ce)+"). "+T.help;sync()})};
  box.querySelector(".a2y").onclick=()=>{ST.s.ok="yes";ST.s.at=hm();save();sq.hidden=true;sm.className="a2sm";sm.textContent="";done();sync()};
  box.querySelector(".a2n").onclick=()=>{ST.s.ok="no";ST.s.at=hm();save();sq.hidden=true;sm.className="a2sm bad";sm.textContent=T.help;sync()};
  done()}
 /* плееры */
 players.forEach(p=>{const id=p.dataset.id,btn=p.querySelector(".pb"),pc=p.querySelector(".pc"),au=p.querySelector("audio"),env=p.dataset.env||"",S=rec(id);ST.t[id]=S.n;
  p.insertAdjacentHTML("beforeend",BARS+'<span class="a2tm"></span><span class="a2bar"><b></b></span>'+(au?'<a class="a2dl" target="_blank" rel="noopener">'+T.dl+'</a>':'')+'<div class="a2st" data-idle="1"></div>');
  const dl=p.querySelector(".a2dl");if(dl){const nm=()=>"Goethe A2 - Lektion "+C.lesson+" - "+name(secOf(p)||id)+".mp3";dl.href=p.dataset.mp3||au.src;
   dl.onclick=e=>{S.d=(S.d||0)+1;save();dl.download=nm();if(p.dataset.mp3)return;e.preventDefault();
    fetch(au.src).then(r=>r.blob()).then(b=>{const u=URL.createObjectURL(b),a=document.createElement("a");a.href=u;a.download=nm();document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(u);a.remove()},5000)}).catch(()=>{location.href=au.src})}}
  const tm=p.querySelector(".a2tm"),bar=p.querySelector(".a2bar b"),st=p.querySelector(".a2st");
  const lim=()=>{const ex=$("a2-exam")&&$("a2-exam").checked;return ex?+p.dataset.exam:+p.dataset.plays};
  let on=false,counted=false,user=false,raf=0;
  const dur=()=>au&&isFinite(au.duration)&&au.duration?au.duration:(+p.dataset.dur||0);
  const say=(cls,txt,sub)=>{st.dataset.idle="";st.className="a2st "+cls;st.innerHTML=txt+(sub?' <small>— '+sub+'</small>':"")};
  const show=()=>{const L=lim();if(L){const left=Math.max(0,L-S.n);pc.textContent=U.left+": "+left;btn.disabled=!on&&left<=0}else{pc.textContent=S.n?"▶ ×"+S.n:"";btn.disabled=false}
   if(au){const d=dur(),t=au.currentTime||0;tm.textContent=fmt(t)+" / "+(d?fmt(d):"…");bar.style.width=(d?Math.min(100,100*t/d):0)+"%"}};
  const anim=()=>{if(!on)return;meter(p,au?(au.paused?0:lvl(env,au.currentTime)):0.6);show();raf=requestAnimationFrame(anim)};
  const fin=(k,e)=>{if(!on&&k!=="fail")return;on=false;cancelAnimationFrame(raf);meter(p,0);btn.textContent="▶";btn.classList.remove("on");
   if(k==="done")say("ok",T.done);else if(k==="sys")say("bad",T.sys,T.sysSub);else if(k==="fail")say("bad",T.fail,T.failSub+(e?" ("+esc(e)+")":""));
   else say("",T.stop,counted?"":T.short);save();show()};
  const count=()=>{if(!counted){counted=true;S.n++;ST.t[id]=S.n;save();show()}};
  if(au){au.addEventListener("playing",()=>{if(!on)return;say("on",T.on,T.onSub);cancelAnimationFrame(raf);anim();
     dev().then(n=>{if(n&&on)say("on",T.on,T.onSub+" · 🎧 "+T.dev+esc(n))})});
   au.addEventListener("waiting",()=>{if(on)say("",T.wait)});
   au.addEventListener("timeupdate",()=>{if(!on)return;const t=au.currentTime;S.mx=Math.max(S.mx||0,Math.round(t));if(t>=3)count()});
   au.addEventListener("pause",()=>{if(on&&!user&&!au.ended)fin("sys")});
   au.addEventListener("ended",()=>{if(!on)return;count();S.f=(S.f||0)+1;fin("done")});
   au.addEventListener("error",()=>{if(!on)return;S.e=(S.e||0)+1;S.en="MediaError "+((au.error&&au.error.code)||"");fin("fail",S.en)});
   au.addEventListener("loadedmetadata",show)}
  if($("a2-exam"))$("a2-exam").addEventListener("change",()=>{S.n=0;ST.t[id]=0;save();show()});
  btn.onclick=()=>{if(on){user=true;if(au){au.pause();au.currentTime=0}else speechSynthesis.cancel();fin("stop");return}
   const L=lim();if(L&&S.n>=L)return;on=true;counted=false;user=false;btn.textContent="■";btn.classList.add("on");btn.disabled=false;
   if(!au){count();say("on",T.on,T.tts);anim();tts(C.lines[id]||[],()=>{S.f=(S.f||0)+1;fin("done")});return}
   say("",T.load);au.playbackRate=rate();au.preservesPitch=true;try{au.currentTime=0}catch(e){}
   const pr=au.play();if(pr&&pr.catch)pr.catch(e=>{S.e=(S.e||0)+1;S.en=(e&&e.name)||"Error";fin("fail",S.en)});
   setTimeout(()=>{if(on&&au.currentTime<0.3)say("",T.wait)},4000)};
  show()});
 sync();
 const heard=sec=>{const ps=players.filter(p=>secOf(p)===sec);return !ps.length||ps.every(p=>rec(p.dataset.id).n>0)};
 const one=p=>{const r=rec(p.dataset.id),L=+p.dataset.plays||0;return (r.n?T.heard+" "+r.n+(L?" "+T.of+" "+L:" "+T.times)+(r.f?", "+T.full+" "+r.f:""):T.never)+(r.d?", "+T.dlr+" "+r.d:"")};
 const parts=()=>{const o=[],m={};players.forEach(p=>{const s=secOf(p)||p.dataset.id;if(!m[s]){m[s]=[];o.push(s)}m[s].push(p)});return o.map(s=>[s,m[s]])};
 const name=s=>{try{return /^[HL]\d/.test(s)?lab(s):s}catch(e){return s}};
 const chk=()=>ST.s.ok==="yes"?T.rcOk+" ("+ST.s.at+")":ST.s.ok==="no"?T.rcNo+" ("+ST.s.at+(ST.s.ce?", "+ST.s.ce:"")+")":T.rcNone;
 return {heard,nh:T.nh,
  lines:()=>{if(!players.length)return[];const L=["",T.rep+": "+chk()];parts().forEach(([s,ps])=>{const e=ps.reduce((a,p)=>a+(rec(p.dataset.id).e||0),0),en=ps.map(p=>rec(p.dataset.id).en).filter(Boolean)[0];
   L.push("  "+name(s)+": "+(ps.length>1?ps.map((p,i)=>(i+1)+") "+one(p)).join("; "):one(ps[0]))+(e?" · "+T.err+": "+e+(en?" ("+en+")":""):""))});return L},
  md:()=>players.length?T.md+chk()+" · "+parts().map(([s,ps])=>name(s)+": "+ps.map(one).join("; ")).join(" · "):""}})();
"""

CSS = """
.a2x .pb.on{background:#B5523B}
.a2x .a2m{display:inline-flex;align-items:flex-end;gap:2px;height:20px;width:25px}
.a2x .a2m i{display:block;width:3px;height:3px;border-radius:2px;background:#CFCAC0;transition:height .09s}.a2x .a2m i.on{background:#3E9B5F}
.a2x .a2tm{font:13px ui-monospace,Menlo,monospace;color:#857E73;min-width:82px}
.a2x .a2bar{flex:1 1 110px;max-width:240px;height:6px;border-radius:3px;background:#ECE7DC;overflow:hidden}.a2x .a2bar b{display:block;height:100%;width:0;background:#E39A2D}
.a2x .a2dl{font-size:13px;color:#857E73;text-decoration:underline;white-space:nowrap}.a2x .a2dl:hover{color:#E39A2D}
.a2x .a2st{flex-basis:100%;min-height:18px;font-size:13.5px;color:#857E73}.a2x .a2st small{font-size:12.5px;font-weight:400}
.a2x .a2st.on{color:#2E7D4F;font-weight:600}.a2x .a2st.ok{color:#2E7D4F}.a2x .a2st.bad{color:#B03A2E;font-weight:600}
.a2x .a2snd{margin:8px 0 10px;padding:9px 12px;border:1px solid #D8D3C8;border-left:4px solid #E39A2D;border-radius:6px;background:#FFFDF8;font-size:14.5px}
.a2x .a2snd.ok{border-left-color:#3E9B5F;background:#F3FAF5;padding:6px 12px}.a2x .a2snd.ok .a2sr,.a2x .a2snd.ok .a2sm,.a2x .a2snd.ok .a2warn{display:none}
.a2x .a2sx{color:#857E73;font-size:13.5px}.a2x .a2re{font-size:13px;color:#857E73}
.a2x .a2sr{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:6px}
.a2x .a2sb,.a2x .a2y,.a2x .a2n{border:0;border-radius:16px;padding:5px 13px;font:600 14px "Golos Text",sans-serif;cursor:pointer;background:#E39A2D;color:#fff}
.a2x .a2y{background:#3E9B5F}.a2x .a2n{background:#B5523B}
.a2x .a2sm{margin-top:6px;font-size:13.5px;line-height:1.45;color:#857E73}.a2x .a2sm.bad{color:#8A2E22}
.a2x .a2warn{margin-top:6px;padding:6px 9px;border-radius:6px;background:#FBF0D6;font-size:13.5px}
"""


def pcm(mp3: bytes, rate=8000):
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        f.write(mp3); path = f.name
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
    finally:
        os.unlink(path)
    return struct.unpack("<%dh" % (len(raw) // 2), raw), rate


def envelope(mp3: bytes):
    """Громкость записи по 0,1 с: строка цифр 0–9 (9 — самое громкое место записи) и длительность."""
    s, rate = pcm(mp3)
    step = rate // 10
    db = []
    for i in range(0, len(s), step):
        ch = s[i:i + step]
        rms = math.sqrt(sum(x * x for x in ch) / max(1, len(ch))) or 1e-9
        db.append(20 * math.log10(rms / 32768))
    top = max(db) if db else 0
    env = "".join(str(max(0, min(9, round((d - (top - 40)) / 40 * 9)))) for d in db)
    return env, round(len(s) / rate, 1)


def patch(path, chime, mp3_dir=None, mp3_url=None):
    t = open(path, encoding="utf-8").read()
    # 1) скрипт плеера
    if MS in t:
        i, j = t.index(MS), t.index(ME) + len(ME)
    else:
        i = t.find(START)
        j = t.find(END, i)
        if i < 0 or j < 0 or t.count(START) != 1:
            raise SystemExit(f"{path}: блок плеера a2exam.py не найден — страница другого вида")
        j += len(END)
    t = t[:i] + MS + JS.strip() + ME + t[j:]
    # 2) сигнал проверки — в конфиг страницы (C.chime): объявляется сразу после C
    t = re.sub(r'/\*A2P2c>\*/.*?/\*<A2P2c\*/', '', t, flags=re.S)
    t = t.replace(MS, '/*A2P2c>*/C.voicechk="' + chime + '";/*<A2P2c*/' + MS, 1)
    # 3) отчёт и профиль
    rep_old = 'wrong(sec).forEach(q=>L.push("  ✗ "+qname(q)+": "+(ST.a[q]||"—")+ot(q,ST.a[q])+" → "+K.keys[q]+ot(q,K.keys[q])))});'
    if "L.push(...SND.lines());" not in t:
        if t.count(rep_old) != 1:
            raise SystemExit(f"{path}: строка отчёта не найдена")
        t = t.replace(rep_old, rep_old + "L.push(...SND.lines());")
    weak_old = 'weak=ex.filter(s=>pct(s)<60).map(lab)'
    if weak_old in t:
        t = t.replace(weak_old, 'weak=ex.filter(s=>pct(s)<60&&SND.heard(s)).map(lab)')
    parts_old = 'parts=ex.map(s=>lab(s)+" "+pct(s)+" %")'
    if parts_old in t:
        t = t.replace(parts_old, 'parts=ex.map(s=>lab(s)+" "+pct(s)+" %"+(SND.heard(s)?"":SND.nh))')
    notes_old = '"Заметки: ",""'
    if "SND.md()" not in t and notes_old in t:
        t = t.replace(notes_old, '...(SND.md()?[SND.md()]:[]),"Заметки: ",""', 1)
    # 4) огибающая каждой записи
    out, pos = [], 0
    for m in re.finditer(r'<div class="player"[^>]*>', t):
        head = re.sub(r'\s+data-(env|dur|mp3)="[^"]*"', "", m.group(0))
        body = t[m.end():t.find("</div>", m.end())]          # внутри плеера нет вложенных div
        a = re.search(r'<audio[^>]*src="data:audio/mpeg;base64,([A-Za-z0-9+/=]+)"', body)
        if a:
            mp3 = base64.b64decode(a.group(1))
            env, dur = envelope(mp3)
            extra = ""
            if mp3_dir and mp3_url:
                pid = re.search(r'data-id="([^"]+)"', head)
                fn = f"{pid.group(1) if pid else 'rec'}-{hashlib.md5(mp3).hexdigest()[:8]}.mp3"
                os.makedirs(mp3_dir, exist_ok=True)
                open(os.path.join(mp3_dir, fn), "wb").write(mp3)
                extra = f' data-mp3="{mp3_url.rstrip("/")}/{fn}"'
            head = head[:-1] + f' data-env="{env}" data-dur="{dur}"{extra}>'
        out += [t[pos:m.start()], head]
        pos = m.end()
    t = "".join(out) + t[pos:]
    # 5) стили
    t = re.sub(re.escape(CSS_MS) + r".*?" + re.escape(CSS_ME), "", t, flags=re.S)
    k = t.find("</style>")
    t = t[:k] + CSS_MS + CSS.strip() + CSS_ME + t[k:]
    open(path, "w", encoding="utf-8").write(t)
    n_pl, n_env, n_mp3 = t.count('class="player"'), t.count("data-env="), t.count("data-mp3=")
    print(f"{path}: плееров {n_pl}, огибающих {n_env}, mp3 на сайте {n_mp3}")


def check_uri():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "a2_player_check.mp3")
    if not os.path.isfile(f):
        raise SystemExit("нет tools/a2_player_check.mp3 (проверочная фраза) — git pull клона сайта")
    return "data:audio/mpeg;base64," + base64.b64encode(open(f, "rb").read()).decode()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--mp3-dir", default=os.path.join(here, "..", "audio", "a2"),
                    help="куда положить mp3 для «Скачать запись» (по умолчанию audio/a2 этого клона сайта)")
    ap.add_argument("--mp3-url", default="https://sprichdeutsch2027.github.io/homework/audio/a2/", help="адрес этой папки на сайте")
    ap.add_argument("--no-mp3", action="store_true", help="не класть mp3 на сайт: «Скачать запись» отдаёт файл из самой страницы")
    x = ap.parse_args()
    if x.no_mp3: x.mp3_dir = x.mp3_url = None
    c = check_uri()
    for f in x.pages:
        patch(f, c, x.mp3_dir, x.mp3_url)
