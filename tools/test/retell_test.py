#!/usr/bin/env python3
"""🗣 «Перекази» (retell.html): новый текст → чтение → слово одним нажатием ложится в Корзинку (язык текста), английский текст,
файлы .txt/.docx/.pdf, ссылка «поделиться» → «Зберегти собі», облако (lx_sd_retell), круг на большом экране и телефон.
Запуск: python3 tools/test/retell_test.py [репо] [папка для снимков]"""
import os, sys, json, mimetypes, functools, tempfile
print = functools.partial(print, flush=True)
from playwright.sync_api import sync_playwright
REPO = sys.argv[1] if len(sys.argv) > 1 else "."
SHOT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/retell_shots"
os.makedirs(SHOT, exist_ok=True)
BASE = "http://site.test/homework/"
CLOUD = {}
def route(r):
    u = r.request.url
    if u.startswith(BASE):
        q = u[len(BASE):].split("?")[0].split("#")[0]; p = os.path.join(REPO, q + "index.html" if q == "" or q.endswith("/") else q)
        if os.path.isfile(p): return r.fulfill(path=p, content_type=("text/javascript" if p.endswith(".mjs") else mimetypes.guess_type(p)[0]) or "application/octet-stream")
        return r.fulfill(status=404, body="nf")
    if "script.google.com" in u:
        if r.request.method == "GET": return r.fulfill(status=200, body=json.dumps({"v": 23}), headers={"content-type": "application/json"})
        d = json.loads(r.request.post_data or "{}")
        if d.get("type") == "get": return r.fulfill(status=200, body=json.dumps({"ok": True, "data": {k: CLOUD[k] for k in d.get("keys", []) if k in CLOUD}}), headers={"content-type": "application/json"})
        if d.get("type") == "put": CLOUD[d["key"]] = d["data"]; return r.fulfill(status=200, body='{"ok":true}', headers={"content-type": "application/json"})
        return r.fulfill(status=200, body='{"ok":false}', headers={"content-type": "application/json"})
    return r.abort()

DE = "Mein Wochenende\n\nAm Samstag bin ich früh aufgestanden. Ich habe meine Großmutter besucht und wir haben zusammen Kuchen gebacken.\nAm Sonntag war das Wetter schlecht, deshalb bin ich zu Hause geblieben und habe ein Buch gelesen."
EN = "Last summer we travelled to the seaside. The weather was wonderful and the children spent every afternoon on the beach."
tmp = tempfile.mkdtemp()
import docx
dd = docx.Document(); dd.add_paragraph("Die Reise nach Berlin"); dd.add_paragraph("Wir sind mit dem Zug gefahren. Die Fahrt hat vier Stunden gedauert."); dd.save(os.path.join(tmp, "reise.docx"))
from reportlab.pdfgen import canvas
cv = canvas.Canvas(os.path.join(tmp, "brief.pdf")); y = 800
for l in ["Liebe Anna,", "vielen Dank für deinen Brief. Ich freue mich sehr,", "dass du uns im Mai besuchen möchtest.", "", "Viele Grüße, Maria"]:
    cv.drawString(60, y, l); y -= 18
cv.save()
open(os.path.join(tmp, "notiz.txt"), "w", encoding="utf-8").write("Heute lerne ich neue Wörter.")

probs = 0
def bad(m):
    global probs; probs += 1; print("✗", m)
def ok(m): print("✓", m)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for (W, H, mob, lang, acc) in [(1600, 900, False, "uk", True), (390, 844, True, "ru", False)]:
        c = b.new_context(viewport={"width": W, "height": H}, is_mobile=mob, has_touch=mob, permissions=["clipboard-read", "clipboard-write"])
        c.route("**/*", route)
        init = f"localStorage.setItem('wr_ui_l','{lang}');"
        if acc: init += "if(!localStorage.getItem('sd_acc'))localStorage.setItem('sd_acc', JSON.stringify({nick:'anna',tok:'t1'}));localStorage.setItem('sd_own','anna');"
        c.add_init_script(init)
        pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        tag = f"{W}x{H} {lang}"
        pg.goto(BASE + "retell.html"); pg.wait_for_timeout(2200)
        ring = pg.evaluate("document.documentElement.classList.contains('ru-lens')")
        print(f"— {tag}: круг/линза = {ring}")
        pg.screenshot(path=f"{SHOT}/{W}_1_list.png")
        # новый текст
        pg.goto(BASE + "retell.html#new"); pg.wait_for_timeout(1500)
        pg.fill("#tx", DE); pg.wait_for_timeout(200)
        on = pg.evaluate("[...document.querySelectorAll('[data-tl].on')].map(b=>b.dataset.tl).join()")
        (ok if on == "de" else bad)(f"{tag}: язык угадан как {on!r}")
        pg.screenshot(path=f"{SHOT}/{W}_2_new.png")
        pg.click("#ed button[type=submit]"); pg.wait_for_timeout(1500)
        st = pg.evaluate("JSON.parse(localStorage.getItem('sd_rt'))")
        (ok if st and len(st["items"]) == 1 and st["items"][0]["t"] == "Mein Wochenende" else bad)(f"{tag}: сохранён, название {st and st['items'][0]['t']!r}")
        n = pg.evaluate("document.querySelectorAll('.rt-tx li').length"); (ok if n == 2 else bad)(f"{tag}: абзацев {n} (заголовок не повторяется)")
        # слово одним нажатием
        w = pg.query_selector(".rt-tx .w:text-is('Großmutter')")
        if not w: bad(f"{tag}: нет слова Großmutter")
        else:
            w.scroll_into_view_if_needed(); bb = w.bounding_box()
            (pg.touchscreen.tap if mob else pg.mouse.click)(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2); pg.wait_for_timeout(2500)
            bk = pg.evaluate("JSON.parse(localStorage.getItem('sd_basket')||'[]')")
            hit = [x for x in bk if x["w"] == "Großmutter"]
            (ok if hit and hit[0]["tl"] == "de" else bad)(f"{tag}: Großmutter в Корзинке: {hit[:1]}")
            if hit: (ok if hit[0].get("tr", {}).get(lang) else bad)(f"{tag}: перевод {hit[0].get('tr')}")
            g = pg.evaluate("(document.querySelector('.rt-got')||{}).textContent"); (ok if g and "1" in g else bad)(f"{tag}: счётчик {g!r}")
            pg.screenshot(path=f"{SHOT}/{W}_3_read.png")
        # глагол из текста
        w = pg.query_selector(".rt-tx .w:text-is('gebacken')")
        if w:
            pg.mouse.click(5, 300) if not mob else pg.touchscreen.tap(5, 300); w.evaluate("e => e.scrollIntoView({block: 'center'})"); pg.wait_for_timeout(700); bb = w.bounding_box()
            (pg.touchscreen.tap if mob else pg.mouse.click)(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2); pg.wait_for_timeout(2200)
            bk = pg.evaluate("JSON.parse(localStorage.getItem('sd_basket')||'[]')"); hit = [x for x in bk if x["w"] == "gebacken"]
            (ok if hit else bad)(f"{tag}: gebacken → {hit[0].get('lem') if hit else None} {hit[0].get('tr') if hit else ''}")
        # ссылка
        pg.evaluate("window.siteWordsExport.copy = t => { window.__clip = t; return true }")
        pg.evaluate("document.querySelector('#bar [data-a=share]').click()"); pg.wait_for_timeout(1200)
        msg = pg.evaluate("document.getElementById('msg').textContent")
        link = pg.evaluate("window.__clip || ''")
        if "#s=" not in link and "#s=" in msg: link = msg[msg.index("http"):]
        (ok if "#s=" in link else bad)(f"{tag}: ссылка {len(link)} знаков, сообщение {msg!r}")
        # английский текст
        pg.goto(BASE + "retell.html#new"); pg.wait_for_timeout(1200); pg.fill("#tx", EN); pg.click("#ed button[type=submit]"); pg.wait_for_timeout(1200)
        w = pg.query_selector(".rt-tx .w:text-is('wonderful')"); w.evaluate("e => e.scrollIntoView({block: 'center'})"); pg.wait_for_timeout(500); bb = w.bounding_box()
        (pg.touchscreen.tap if mob else pg.mouse.click)(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2); pg.wait_for_timeout(2200)
        bk = pg.evaluate("JSON.parse(localStorage.getItem('sd_basket')||'[]')"); hit = [x for x in bk if x["w"] == "wonderful"]
        (ok if hit and hit[0]["tl"] == "en" else bad)(f"{tag}: wonderful (en) → {hit[:1]}")
        # файлы
        for fn, want in [("reise.docx", "Zug gefahren"), ("brief.pdf", "Brief. Ich freue"), ("notiz.txt", "neue Wörter")]:
            pg.goto(BASE + "retell.html"); pg.wait_for_timeout(1000)
            pg.set_input_files("#file", os.path.join(tmp, fn)); pg.wait_for_timeout(3500 if fn.endswith("pdf") else 1200)
            v = pg.evaluate("(document.getElementById('tx')||{}).value||''"); t = pg.evaluate("(document.getElementById('ti')||{}).value||''")
            (ok if want in v else bad)(f"{tag}: {fn} → {t!r} / {v[:90]!r}")
            if fn.endswith("pdf"): pg.screenshot(path=f"{SHOT}/{W}_4_pdf.png")
        # открыть ссылку в «чужом» браузере
        c2 = b.new_context(viewport={"width": W, "height": H}, is_mobile=mob, has_touch=mob); c2.route("**/*", route); c2.add_init_script(f"localStorage.setItem('wr_ui_l','{lang}')")
        p2 = c2.new_page(); p2.on("pageerror", lambda e: errs.append("ученик: " + str(e)[:200]))
        p2.goto(link.replace("https://sprichdeutsch2027.github.io/homework/", BASE)); p2.wait_for_timeout(1800)
        h2 = p2.evaluate("(document.querySelector('.rt-read h2')||{}).textContent||''"); (ok if "Mein Wochenende" in h2 else bad)(f"{tag}: ссылка открылась у ученика: {h2!r}")
        p2.screenshot(path=f"{SHOT}/{W}_5_shared.png")
        p2.evaluate("document.querySelector('#bar [data-a=keep]').click()"); p2.wait_for_timeout(800)
        s2 = p2.evaluate("JSON.parse(localStorage.getItem('sd_rt')||'null')"); (ok if s2 and len(s2["items"]) == 1 else bad)(f"{tag}: ученик сохранил себе: {s2 and len(s2['items'])}")
        c2.close()
        # список
        pg.goto(BASE + "retell.html"); pg.wait_for_timeout(1500); pg.screenshot(path=f"{SHOT}/{W}_6_list.png")
        nl = pg.evaluate("document.querySelectorAll('.rt-it').length"); (ok if nl == 2 else bad)(f"{tag}: в списке {nl}")
        if acc:
            cl = json.loads(CLOUD.get("lx_sd_retell", "null") or "null"); (ok if cl and len(cl["items"]) == 2 else bad)(f"{tag}: облако lx_sd_retell — {cl and len(cl['items'])} текста")
        # меню сайта: раздел есть
        has = pg.evaluate("!!document.querySelector('.sb-tab[data-k=retell]')"); (ok if has else bad)(f"{tag}: вкладка «Перекази» в меню")
        if errs: bad(f"{tag}: JS: {errs[:3]}")
        c.close()
    # второе устройство той же учётки — тексты из облака
    c = b.new_context(viewport={"width": 1280, "height": 800}); c.route("**/*", route)
    c.add_init_script("localStorage.setItem('sd_acc', JSON.stringify({nick:'anna',tok:'t2'}));localStorage.setItem('sd_own','anna')")
    pg = c.new_page(); pg.goto(BASE + "retell.html"); pg.wait_for_timeout(2500)
    nl = pg.evaluate("document.querySelectorAll('.rt-it').length"); (ok if nl == 2 else bad)(f"второе устройство: в списке {nl}")
    c.close()
    # главная: карточка раздела
    c = b.new_context(viewport={"width": 390, "height": 844}); c.route("**/*", route); pg = c.new_page(); pg.goto(BASE); pg.wait_for_timeout(1500)
    (ok if pg.query_selector('a.sec[href="retell.html"]') else bad)("главная: карточка «Перекази»"); pg.screenshot(path=f"{SHOT}/hub_390.png", full_page=True); c.close()
    b.close()
print("проблем:", probs)
sys.exit(1 if probs else 0)
