# Страница «Где шипит?» (29.12): реплики диалогов тем 4 и 6 DE — те самые файлы, что играли на странице «Диалоги» (тема 4 — с продавцом mo2, тема 6 — записи сайта); преподаватель нажимает слова, где слышит шипение или нечёткость.
#   python3 build7.py dlg.json ПАПКА_CAST OUT.html KEY.json
import base64, html, json, os, re, sys
D = json.load(open(sys.argv[1])); C = sys.argv[2]; key = {}; out = []
b64 = lambda f: base64.b64encode(open(f, "rb").read()).decode()
for k, h in (("de_4a", "Диалог 1. Лампа на блошином рынке"), ("de_6a", "Диалог 2. Семейное фото")):
    rows = []
    for i, l in enumerate(D[k]):
        c = f"{C}/{k}_{i:02d}_cast.mp3"; f = c if k == "de_4a" and os.path.exists(c) else l["f"]; n = f"{1 if k == 'de_4a' else 2}.{i + 1}"; key[n] = {"text": l["s"], "who": l["w"], "file": os.path.basename(f)}
        ws = "".join(f'<button type="button" class="w" aria-pressed="false">{html.escape(w)}</button>' for w in l["s"].split())
        rows.append(f'<li data-n="{n}"><button type="button" class="p" aria-label="Слушать реплику {n}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z"/></svg></button><div class="ws" lang="de">{ws}</div><audio preload="none" src="data:audio/mpeg;base64,{b64(f)}"></audio></li>')
    out.append(f'<section><div class="hd"><h2>{h}</h2><button type="button" class="all">Слушать подряд</button></div><ol>{"".join(rows)}</ol></section>')
json.dump(key, open(sys.argv[4], "w"), ensure_ascii=False, indent=0)
open(sys.argv[3], "w").write("""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Где шипит</title>
<meta name="claude:search" content="Страница прослушивания: реплики двух немецких диалогов по одной. Слушатель нажимает слова, в которых слышит шипение или нечёткий согласный, и копирует итог для чата.">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#0b1726);--ink:light-dark(#10223a,#e8eef6);--sky:#4fb3e8;--acc:#ff7a1a;--line:light-dark(#c5d8e6,#2b4560)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
header{background:var(--sky);color:#10223a;padding:32px 16px 28px}header div,main{max-width:900px;margin:0 auto}h1{font:600 clamp(32px,6vw,46px)/1.05 Outfit,sans-serif;margin:0 0 12px}header p{margin:4px 0;max-width:62ch}
main{padding:8px 16px 48px}section{padding:20px 0;border-bottom:1px solid var(--line)}h2{font:600 20px/1.3 Outfit,sans-serif;margin:0}.hd{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;margin-bottom:10px}
ol{list-style:none;margin:0;padding:0}li{display:grid;grid-template-columns:48px 1fr;gap:12px;align-items:center;padding:8px 0}li.on .p{background:var(--sky)}
button{font:600 16px/1.4 Inter,sans-serif;color:inherit;background:none;border:2px solid var(--line);border-radius:8px;min-height:44px;padding:8px 14px;cursor:pointer}
.p{width:48px;height:48px;padding:0;border-radius:50%;display:grid;place-items:center}.p svg{width:24px;fill:currentColor}.ws{display:flex;flex-wrap:wrap;gap:6px}.w{padding:8px 10px;font-weight:400;font-size:17px}
.w[aria-pressed=true],#cp{background:var(--acc);border-color:var(--acc);color:#10223a;font-weight:600}button:focus-visible{outline:3px solid var(--sky);outline-offset:2px}
textarea{width:100%;min-height:110px;font:16px/1.5 Inter,sans-serif;padding:10px;margin:8px 0;border:2px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}
</style></head><body><header><div><h1>Где шипит</h1><p>Нажмите ▶, послушайте реплику и нажмите слова, в которых слышите шипение или нечёткий согласный. Ещё одно нажатие снимает отметку.</p><p>Реплик 21, всего около минуты звука. Ничего не слышно — просто идите дальше. Лучше в тех же наушниках или колонках, что и раньше.</p></div></header>
<main>""" + "".join(out) + """<section><h2>Ваш итог</h2><p>Скопируйте его в чат. Можно дописать, на что похоже: свист, шелест, «каша», щелчок.</p><textarea id="sum" aria-label="Итог для чата" readonly></textarea><button id="cp" type="button">Скопировать итог</button> <span id="ok" role="status"></span></section></main>
<script>{
const $=(s,r=document)=>[...r.querySelectorAll(s)],s=document.getElementById('sum'),ok=document.getElementById('ok'),W=$('.w'),K='hs1';let run=0;
const upd=()=>{const o=$('li').map(l=>{const w=$('.w',l).map((b,i)=>b.getAttribute('aria-pressed')==='true'?b.textContent.replace(/[.,!?]/g,''):'').filter(Boolean);return w.length?l.dataset.n+' '+w.join(', '):''}).filter(Boolean);s.value='Шипит: '+(o.join('; ')||'нигде не слышу')};
const save=()=>{upd();try{localStorage.setItem(K,JSON.stringify(W.map(b=>+(b.getAttribute('aria-pressed')==='true'))))}catch{}};
try{JSON.parse(localStorage.getItem(K)||'[]').forEach((v,i)=>v&&W[i]?.setAttribute('aria-pressed','true'))}catch{}
W.forEach(b=>b.onclick=()=>{b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true');save()});
const stop=()=>{run++;$('audio').forEach(a=>{a.pause();a.currentTime=0});$('li.on').forEach(l=>l.classList.remove('on'))};
const play=l=>new Promise(r=>{const a=l.querySelector('audio');l.classList.add('on');a.onended=()=>{l.classList.remove('on');r()};a.play().catch(()=>{l.classList.remove('on');r()})});
$('.p').forEach(b=>b.onclick=()=>{const l=b.closest('li'),w=l.classList.contains('on');stop();if(!w)play(l)});
$('.all').forEach(b=>b.onclick=async()=>{const w=$('li.on').length;stop();if(w)return;const m=run;for(const l of $('li',b.closest('section'))){if(m!==run)return;await play(l);await new Promise(r=>setTimeout(r,350))}});
document.getElementById('cp').onclick=async()=>{try{await navigator.clipboard.writeText(s.value);ok.textContent='Скопировано'}catch{s.select();ok.textContent='Выделено: скопируйте вручную'}};upd();
}</script></body></html>""")
print(len(key), os.path.getsize(sys.argv[3]) // 1024, "КБ")
