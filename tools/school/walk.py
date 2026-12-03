"""Прохождение тем Школы в Playwright до экрана результата. Запуск: python3 tools/school/walk.py de/2/mathe en/2/math [--w 360]
Каждая тема: все шаги (🌐, 🙋 ×2, Далее), словарик, задания (нечётные — верно, чётные — неверно), экран «Правильно: N из M».
Проверяет: нет ошибок страницы, анимация есть у каждого шага с anim, кнопки не вылезают за ширину экрана, результат совпадает с ожидаемым.
Язык подсказок чередуется uk / ru. Сервер поднимается сам."""
import json, os, sys, glob, subprocess, time
from playwright.sync_api import sync_playwright
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
args = sys.argv[1:]; W = 360
if "--w" in args: i = args.index("--w"); W = int(args[i + 1]); del args[i:i + 2]
files = [f for p in args for f in sorted(glob.glob(os.path.join(R, "words", "data", "school", p, "*.json")))]
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8767", "-d", R], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(.8)
bad = []; t0 = time.time()
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n, f in enumerate(files):
            d = json.load(open(f)); tl, g, subj = f.split(os.sep)[-4:-1]; lg = "uk" if n % 2 == 0 else "ru"
            ctx = b.new_context(viewport={"width": W, "height": 780}); pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.add_init_script(f"try{{localStorage.setItem('wr_ui_l','{lg}')}}catch(e){{}};window.speechSynthesis&&(speechSynthesis.speak=()=>{{}})")
            pg.goto(f"http://localhost:8767/words/#/school/{tl}/{g}/{subj}/{d['id']}"); pg.wait_for_selector("#bnext", timeout=8000)
            for k, st in enumerate(d["steps"]):
                pg.wait_for_function(f"document.querySelector('#scb').textContent === {json.dumps(st['say'])}", timeout=4000)
                if st.get("anim") and not pg.query_selector("#sca svg, #sca .sah"): bad.append(f"{d['id']} шаг {k + 1}: нет анимации")
                pg.click("#btr"); pg.click("#beasy"); pg.click("#beasy")
                help_ = pg.inner_text("#sch")
                if st["easy"][1][lg] not in help_: bad.append(f"{d['id']} шаг {k + 1}: «Ещё проще» не показано ({lg})")
                wide = pg.evaluate(f"[...document.querySelectorAll('#sct button, .scanim svg, .scanim .sah')].filter(e=>e.getBoundingClientRect().right>{W}+1).length")
                if wide: bad.append(f"{d['id']} шаг {k + 1}: {wide} элементов шире экрана")
                pg.click("#bnext")
            pg.wait_for_selector("#bq"); nw = len(pg.query_selector_all(".scw"))
            if nw != len(d["words"]): bad.append(f"{d['id']}: слов {nw} из {len(d['words'])}")
            pg.click("#bq"); exp = 0
            for k, q in enumerate(d["quiz"]):
                pg.wait_for_selector("#scq .gro"); right = k % 2 == 0
                if q.get("anim") and not pg.query_selector("#sca svg, #sca .sah"): bad.append(f"{d['id']} задание {k + 1}: нет анимации")
                if not right and len(q["opts"]) < 2: right = True
                pg.click(f"#scq .gro[data-k='{q['ok']}']" if right else f"#scq .gro:not([data-k='{q['ok']}'])"); exp += right
                if q["why"][lg] not in pg.inner_text("#sch"): bad.append(f"{d['id']} задание {k + 1}: нет объяснения")
                pg.click("#qn")
            pg.wait_for_selector("#qr"); res = pg.inner_text("#scb")
            if not res.split(":")[1].strip().startswith(f"{exp} "): bad.append(f"{d['id']}: результат «{res}», ждали {exp}")
            if errs: bad.append(f"{d['id']}: ошибки {errs}")
            print(f"✓ {tl}/{g}/{subj}/{d['id']} ({lg}) — {res}"); ctx.close()
        # страница класса: все темы — ссылки
        pg = b.new_page(viewport={"width": W, "height": 780})
        for tl, g in sorted({tuple(f.split(os.sep)[-4:-2]) for f in files}):
            pg.goto(f"http://localhost:8767/words/#/school/{tl}/{g}"); pg.wait_for_selector(".scsub"); pg.wait_for_timeout(300)
            print(f"страница {tl}/{g}: готовых ссылок {len(pg.query_selector_all('.sctops li.ready a'))}, «готовим» {len(pg.query_selector_all('.scsoon'))}")
        b.close()
finally: srv.terminate()
print(f"\n{len(files)} тем за {time.time() - t0:.0f} с. Замечаний: {len(bad)}"); [print(" -", x) for x in bad]
