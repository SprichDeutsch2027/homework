#!/usr/bin/env python3
"""🧺 Кошик: свои слова, «Додати в Кошик?» при выделении, слова видеоурока (bkx.js). Файлы с диска, облако и Gemini — подставные.
Запуск: python3 tools/test/basket_words_test.py [репо] [chromium|webkit] [папка для снимков]"""
import os, sys, json, mimetypes, functools
print = functools.partial(print, flush=True)
from playwright.sync_api import sync_playwright
REPO = sys.argv[1] if len(sys.argv) > 1 else "."; ENG = sys.argv[2] if len(sys.argv) > 2 else "chromium"; SHOT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bk_shots"
os.makedirs(SHOT, exist_ok=True); BASE = "http://site.test/homework/"; LES = "de88_U11_A2_2026-12-22"
CLOUD, GEM, TEACH = {}, [], {"on": False}
def route(r):
    u = r.request.url
    if u.startswith(BASE):
        q = u[len(BASE):].split("?")[0].split("#")[0]; p = os.path.join(REPO, q + "index.html" if q == "" or q.endswith("/") else q)
        return r.fulfill(path=p, content_type=mimetypes.guess_type(p)[0] or "application/octet-stream") if os.path.isfile(p) else r.fulfill(status=404, body="nf")
    J = lambda o: r.fulfill(status=200, body=json.dumps(o), headers={"content-type": "application/json", "access-control-allow-origin": "*", "access-control-allow-headers": "*"})
    if "script.google.com" in u:
        if r.request.method == "GET": return J({"v": 25})
        d = json.loads(r.request.post_data or "{}")
        if d.get("type") == "get": return J({"ok": True, "data": {k: CLOUD[k] for k in d.get("keys", []) if k in CLOUD}})
        if d.get("type") == "put": CLOUD[d["key"]] = d["data"]; return J({"ok": True})
        if d.get("type") == "meet": return J({"ok": TEACH["on"]})
        return J({"ok": False})
    if "generativelanguage" in u:
        if r.request.method == "OPTIONS": return J({})
        p = json.loads(r.request.post_data)["contents"][0]["parts"][0]["text"]; GEM.append(p)
        o = {"l": [{"w": "einen Vertrag unterschreiben", "uk": "підписати договір", "ru": "подписать договор"}, {"w": "ein Flugzeug kaufen", "uk": "купити літак", "ru": "купить самолёт"}]} if "Fragment" in p else \
            {"l": [{"i": i + 1, "w": {"Bewerbungsgesprech": "das Bewerbungsgespräch"}.get(l.split(". ", 1)[1].split(" → ")[0], l.split(". ", 1)[1].split(" → ")[0]), "uk": "укр" + str(i), "ru": "рус" + str(i)} for i, l in enumerate(x for x in p.split("instructions.\n")[-1].split("\n") if x.strip())]}
        return J({"candidates": [{"content": {"parts": [{"text": json.dumps(o, ensure_ascii=False)}]}}]})
    return r.abort()
NANO = """window.__np=[];window.LanguageModel={availability:async()=>window.__nav||'available',create:async o=>{if(o.monitor){const f={};o.monitor({addEventListener:(n,h)=>f.h=h});f.h&&f.h({loaded:.5})}await new Promise(r=>setTimeout(r,80));window.__nav='available';
 const S={clone:async()=>S,destroy(){},prompt:async(p,q)=>{__np.push(p);if(!q.responseConstraint)throw 1;const m=p.match(/entry: "([^"]*)"/);if(m)return JSON.stringify({correct:{'Bewerbungsgesprech':'das Bewerbungsgespräch','der Miete':'der Miete','die Kaution':'der Kaution'}[m[1]]||m[1]});
 return JSON.stringify({l:[{w:'einen Mietvertrag unterschreiben'},{w:'die neue Wohnung'},{w:'ein Flugzeug kaufen'}]})}};return S}};
window.Translator={availability:async()=>'available',create:async o=>({translate:async s=>'['+o.sourceLanguage+'>'+o.targetLanguage+'] '+(o.targetLanguage==='de'?'Wohnung':'переклад')})};"""
bad = 0
def ck(c, m, x=""):
    global bad; bad += 0 if c else 1; print("✓" if c else "✗", m, "" if c else x)
OWN = "vertrag, Kaution\nder Miete\numziehen — переїхати\nsich bewerben um\nBewerbungsgesprech\nessen; Kaution"
with sync_playwright() as p:
    b = getattr(p, ENG).launch(**({"executable_path": "/usr/bin/google-chrome", "args": ["--no-sandbox"]} if ENG == "chromium" else {}))
    def ctx(W, H, init="", mob=False, acc=True, lang="uk"):
        c = b.new_context(viewport={"width": W, "height": H}, is_mobile=mob, has_touch=mob); c.route("**/*", route)
        c.add_init_script(f"localStorage.setItem('wr_ui_l','{lang}');" + ("if(!localStorage.sd_acc)localStorage.setItem('sd_acc',JSON.stringify({nick:'anna',tok:'t1'}));localStorage.setItem('sd_own','anna');localStorage.setItem('sg_seen','basket,lpart,lesson');" if acc else "") + init)
        pg = c.new_page(); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)[:200])); return c, pg
    sv = lambda pg, k="sd_saved": json.loads(pg.evaluate(f"localStorage.{k}||'[]'"))
    show = lambda l: {o["w"]: (o["tr"]["uk"], (o.get("fx") or {}).get("n", "")) for o in l}
    for mode, W, H, mob in (("site", 1440, 900, False), ("site", 390, 800, True), ("nano", 1440, 900, False), ("gem", 1440, 900, False)):
        CLOUD.clear(); GEM.clear(); TEACH["on"] = mode == "gem"
        CLOUD["basket"] = json.dumps([{"w": "Haus", "lem": "Haus", "tr": {"uk": "дім", "ru": "дом"}, "ex": "", "tl": "de", "at": 1}])
        c, pg = ctx(W, H, NANO if mode == "nano" else ("localStorage.setItem('sd_ai_key','k');" if mode in ("gem",) else ""), mob); print(f"— свои слова · {mode} · {W}")
        pg.goto(BASE + "basket.html"); pg.wait_for_timeout(2500); pg.fill("#ownT", OWN); pg.click("#ownB"); pg.wait_for_timeout(6000 if mode != "nano" else 7500)
        l = sv(pg); s = show(l); print("  ", s); print("  ", pg.inner_text("#ownM"), "|", pg.inner_text("#ownA").replace("\n", " · "))
        ck("der Vertrag" in s and "die Kaution" in s and "die Miete" in s, "артикли и большая буква", s); ck(s.get("umziehen", [""])[0] == "переїхати", "свой перевод не тронут"); ck("Haus" in s, "старые слова на месте")
        ck(all(v[0] for k, v in s.items() if "gespr" not in k), "у всех есть перевод", s)
        if mode != "site": ck("das Bewerbungsgespräch" in s, "ИИ исправил написание", s); ck("der Kaution" not in s, "неверная правка маленькой модели отброшена")
        for _ in range(20):
            if {o["w"] for o in json.loads(CLOUD["basket"])} == {o["w"] for o in sv(pg)}: break
            pg.wait_for_timeout(300)
        s = show(sv(pg)); ck({o["w"] for o in json.loads(CLOUD["basket"])} == set(s), "облако = устройство", CLOUD["basket"][:300])
        if mode == "gem": ck(len(GEM) >= 1, "Gemini преподавателя вызван")
        pg.screenshot(path=f"{SHOT}/{ENG}_own_{mode}_{W}.png"); ck(not pg.errs, "без ошибок JS", pg.errs)
        ck(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), "нет горизонтальной прокрутки")
        if mode == "nano":
            pg.evaluate("siteBkx.undo(JSON.parse(localStorage.sd_saved).find(o=>o.w==='das Bewerbungsgespräch').q)"); pg.wait_for_timeout(300); ck("Bewerbungsgesprech" in show(sv(pg)), "↩ вернул написанное")
        c.close()
    # ключ преподавателя лежит на компьютере, но вошёл ученик → облачный Gemini не вызывается
    CLOUD.clear(); GEM.clear(); TEACH["on"] = False; c, pg = ctx(1200, 850, "localStorage.setItem('sd_ai_key','k');"); pg.goto(BASE + "basket.html"); pg.wait_for_timeout(2000); pg.fill("#ownT", "Vertrag"); pg.click("#ownB"); pg.wait_for_timeout(2500); ck(not GEM, "ученик не пользуется ключом преподавателя", GEM); c.close()
    # выделение → вопрос → выражения
    for mode, W, H, mob in (("site", 1440, 900, False), ("nano", 1440, 900, False), ("nano?", 390, 800, True), ("gem", 1100, 800, False)):
        CLOUD.clear(); GEM.clear(); TEACH["on"] = mode == "gem"; print(f"— выделение · {mode} · {W}")
        c, pg = ctx(W, H, (NANO + ("window.__nav='downloadable';" if mode == "nano?" else "")) if "nano" in mode else ("localStorage.setItem('sd_ai_key','k');" if mode == "gem" else ""), mob)
        pg.goto(BASE + "stats.html"); pg.wait_for_timeout(1500)
        pg.evaluate("""()=>{document.querySelector('main,body').insertAdjacentHTML('afterbegin','<p id=zz data-sdtl=de style="position:relative;z-index:5;background:#fff;font-size:18px;margin-top:120px">Nächste Woche muss Lena in die neue Wohnung umziehen. Heute will sie den Mietvertrag unterschreiben und die alte Wohnung kündigen.</p>');scrollTo(0,0)}""")
        sel = """([a,b])=>{const n=document.querySelector('#zz').firstChild,s=n.data,i=s.indexOf(a),j=s.indexOf(b)+b.length,r=document.createRange();r.setStart(n,i);r.setEnd(n,j);const g=getSelection();g.removeAllRanges();g.addRange(r)}"""
        pg.evaluate(sel, ["Heute", "kündigen"]); pg.wait_for_timeout(1500); pg.evaluate(sel, ["in die", "umziehen"]); pg.wait_for_timeout(200); pg.evaluate(sel, ["Heute", "kündigen"]); pg.wait_for_timeout(900)
        ck(pg.locator(".sxb:not([hidden]) [data-sx=bk]").count() == 1, "вопрос появился"); pg.screenshot(path=f"{SHOT}/{ENG}_q_{W}_{mode.strip('?')}.png")
        pg.click(".sxb [data-sx=bk]"); pg.wait_for_timeout(2500); row = lambda: [x.replace("\n", " — ") for x in pg.locator(".sbq-r").all_inner_texts()]; print("  ", row())
        if mode == "nano?":
            ck(pg.locator(".sbq-on").count() == 1 and not pg.evaluate("__np.length"), "модель без спроса не качается"); pg.click(".sbq-on"); pg.wait_for_timeout(1500); print("   после «Увімкнути»:", row())
        ck(any("unterschreiben" in x for x in row()), "есть выражение с unterschreiben"); ck(not any("Flugzeug" in x for x in row()), "выдуманное ИИ отброшено")
        pg.screenshot(path=f"{SHOT}/{ENG}_p_{W}_{mode.strip('?')}.png"); pg.locator(".sbq-r").nth(0).click(); pg.locator(".sbq-r").nth(1).click(); pg.click(".sbq-go"); pg.wait_for_timeout(1500)
        l = sv(pg); print("  ", show(l)); ck(len(l) == 2 and all(o["tr"]["uk"] and o["ex"] for o in l), "2 выражения в Кошику, с переводом и предложением", l); ck(pg.locator(".sbq").count() == 0, "окно закрылось"); ck(not pg.errs, "без ошибок JS", pg.errs); c.close()
    # после видеоурока
    fnv = lambda s: (lambda h: h)(functools.reduce(lambda h, ch: ((h ^ ord(ch)) * 16777619) & 0xffffffff, s, 2166136261))
    def b36(n):
        o = ""
        while n: n, r = divmod(n, 36); o = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + o
        return o
    t1 = "die Zusatzversicherung"; long_ = "Wenn ich krank bin, muss ich sofort meinen Chef anrufen und zum Arzt gehen."
    N = [dict(id="n1", by="t", t="der Beitrag — внесок\nsich krankmelden", at=1), dict(id="n2", by="t", t=t1, at=2, v=dict(h=b36(fnv(t1)), l=[dict(s=t1, w=t1, uk="додаткове страхування", ru="дополнительная страховка", n="")])),
         dict(id="n3", by="t", t=long_, at=3, w=1), dict(id="n4", by="t", w=2, t="", at=4, ai=dict(q="Rezept", w="das Rezept, -e", tr="рецепт", ex=[dict(s="Ich brauche ein Rezept.", t="")])), dict(id="n5", by="s", t="meine Notiz", at=5), dict(id="n6", by="t", t="gelöscht", at=6, x=1)]
    for lang, acc in (("uk", True), ("ru", True), ("uk", False)):
        CLOUD.clear(); print(f"— после видеоурока · {lang} · вход {acc}"); c, pg = ctx(1300, 850, "", False, acc, lang)
        pg.goto(BASE + "stats.html"); pg.wait_for_timeout(1200)
        pg.evaluate("([s,n])=>{localStorage.setItem('sd_mn:lessons/'+s+'/part1.html',JSON.stringify({items:n}));localStorage.setItem('sd_vl',JSON.stringify({[s]:{ms:1200000,at:Date.now()-5000,end:Date.now()}}))}", [LES, N])
        pg.goto(BASE + "stats.html"); pg.wait_for_timeout(5000); l = sv(pg, "sd_saved" if acc else "sd_basket"); les = [o for o in l if o.get("k") == "les"]; nt = [o for o in l if o.get("k") == "note"]
        print("   урок:", len(les), "заметки:", {o["w"]: o["tr"][lang] for o in nt}); M = json.load(open(f"{REPO}/lessons/{LES}/meta.json"))
        ck(len(les) >= len(M["words"]) - 2, "все слова урока", len(les)); ck({"der Beitrag", "sich krankmelden", t1, "das Rezept"} <= {o["w"] for o in l}, "все слова заметок"); ck(not any("Notiz" in o["w"] or "gelöscht" in o["w"] for o in l), "чужое и удалённое не попало")
        ck(sum(1 for o in l if not o["tr"][lang]) == 0, "перевод у всех", [o["w"] for o in l if not o["tr"][lang]])
        n0 = len(l)
        if acc:
            pg.evaluate("()=>{const l=JSON.parse(localStorage.sd_saved).filter(o=>o.w!=='der Beitrag');localStorage.sd_saved=JSON.stringify(l);siteAcc.put('basket',l);const v=JSON.parse(localStorage.sd_vl);for(const k in v)v[k].end=Date.now();localStorage.sd_vl=JSON.stringify(v)}"); pg.wait_for_timeout(1200)
            pg.goto(BASE + "stats.html"); pg.wait_for_timeout(3500); ck(len(sv(pg)) == n0 - 1, "убранное слово не возвращается", (n0, len(sv(pg))))
            if lang == "uk": pg.goto(BASE + "basket.html"); pg.wait_for_timeout(3000); pg.evaluate("localStorage.sd_bk_view='date'"); pg.reload(); pg.wait_for_timeout(3500); pg.screenshot(path=f"{SHOT}/{ENG}_after.png")
        ck(not pg.errs, "без ошибок JS", pg.errs); c.close()
    b.close()
print("ИТОГ:", "всё прошло" if not bad else f"✗ {bad}")
