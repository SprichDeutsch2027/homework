"""Галерея анимаций Школы для проверки глазами: рисует scAnim всех шагов и заданий выбранных тем на одной странице.
Запуск: python3 tools/school/gallery.py de/2/mathe en/2/math [--shot out.png]  → words/_gallery.html (в git не идёт)
--json файл.json — вместо тем взять список анимаций [{"k":…}, …] (образцы новых видов).
--shot — снимок всей страницы через Playwright (сервер поднимается сам), ширина 420 (как телефон с запасом)."""
import json, os, sys, glob, html, subprocess, time
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
D = os.path.join(R, "words", "data", "school")
args = sys.argv[1:]; shot = None; items = []
if "--shot" in args: i = args.index("--shot"); shot = args[i + 1]; del args[i:i + 2]
if "--json" in args:
    i = args.index("--json"); L = json.load(open(args[i + 1])); del args[i:i + 2]
    items += [("образец", f"#{k}", a) for k, a in enumerate(L)]
for p in args:
    for f in sorted(glob.glob(os.path.join(D, p, "*.json"))):
        d = json.load(open(f)); tid = d["id"]
        for k, s in enumerate(d["steps"]):
            if s.get("anim"): items.append((tid, f"шаг {k + 1}: {s['say']}", s["anim"]))
        for k, q in enumerate(d["quiz"]):
            if q.get("anim"): items.append((tid, f"задание {k + 1}: {q['q']}", dict(q["anim"], _ok=q["opts"][q["ok"]])))
cells = "".join(f'<div class="cell" data-ok="{html.escape(a.pop("_ok", ""))}"><b>{html.escape(t)}</b><small>{html.escape(c)}</small><div class="scanim" data-a="{html.escape(json.dumps(a, ensure_ascii=False))}"></div><code>{html.escape(a.get("k", ""))}</code></div>' for t, c, a in items)
open(os.path.join(R, "words", "_gallery.html"), "w").write(f"""<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="app.css">
<style>body{{font-family:Onest,system-ui;margin:8px;background:#faf8f3}}.cell{{border:1px solid #ddd;border-radius:10px;padding:6px;margin:6px 0;background:#fff}}.cell small{{display:block;color:#666;font-size:12px}}code{{font-size:11px;color:#999}}
.sa *{{animation-duration:0s!important;animation-delay:0s!important}}</style><body><p>{len(items)} анимаций</p>{cells}
<script src="school.js"></script><script>document.querySelectorAll('.scanim').forEach(e=>{{try{{e.innerHTML=scAnim(JSON.parse(e.dataset.a))||'<p style="color:red">ПУСТО</p>'}}catch(x){{e.innerHTML='<p style="color:red">ОШИБКА '+x+'</p>'}}}})</script>""")
print(len(items), "анимаций → words/_gallery.html")
if shot:
    from playwright.sync_api import sync_playwright
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8765", "-d", R], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(.8)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(viewport={"width": 420, "height": 800}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://localhost:8765/words/_gallery.html"); pg.wait_for_timeout(600)
            bad = pg.evaluate("[...document.querySelectorAll('.scanim')].filter(e=>!e.querySelector('svg,.sah')).length")
            over = pg.evaluate("""[...document.querySelectorAll('.scanim svg')].map((s,i)=>{const v=s.viewBox.baseVal;let o=0;s.querySelectorAll('text,circle,rect,path,ellipse').forEach(e=>{try{const b=e.getBBox();if(b.x<v.x-2||b.y<v.y-2||b.x+b.width>v.x+v.width+2||b.y+b.height>v.y+v.height+2)o++}catch(x){}});return o?i+':'+o:''}).filter(Boolean)""")
            leak = pg.evaluate("""[...document.querySelectorAll('.cell')].map((c,i)=>{const ok=c.dataset.ok;if(!ok)return '';const t=[...c.querySelectorAll('.scanim text,.scanim b,.scanim span,.scanim p')].map(e=>e.textContent.trim());return t.some(x=>x===ok||x==='= '+ok)?i+':'+ok:''}).filter(Boolean)""")
            pg.screenshot(path=shot, full_page=True); b.close()
            print("пустых:", bad, "| ошибок:", errs or 0, "| выход за рамку (номер:сколько):", over or "нет", "| ответ виден в анимации:", leak or "нет")
    finally: srv.terminate()
