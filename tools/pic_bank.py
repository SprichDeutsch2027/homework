#!/usr/bin/env python3
"""Общая база картинок к словам (24.12.2026, просьба преподавателя): тренажёр и новые уроки берут картинки отсюда,
недостающие рисует Gemini листами 5×3 (один лист = 15 слов), лист режется на карточки.

  python3 tools/pic_bank.py build                       # words/data/bank.json: слово → картинка (уроки, темы 1–6, свои листы)
  python3 tools/pic_bank.py need [--n 15] [--json]      # очередь: слова тренажёра из уроков без картинки (новые уроки первыми)
  python3 tools/pic_bank.py batch --sheets 10           # tools/pic_sheets/NNN.json: 15 слов на лист, сцены (scene) вписать
  python3 tools/pic_bank.py page --out page.html        # страница с запросами для преподавателя (незаконченные листы)
  python3 tools/pic_bank.py take 7 ЛИСТ.png [--bad 3,9] # готовый лист № 7 → карточки в базу; плохие вернутся в очередь
  python3 tools/pic_bank.py cut ЛИСТ.jpg ЛИСТ.json       # нарезать лист; ЛИСТ.json = [{"tl","key","w","tr","bad":true?}, …] по рядам
  python3 tools/pic_bank.py find de "das Regal" "eng"   # есть ли картинка (код 1 — чего-то нет)
  python3 tools/pic_bank.py collage de СЛОВА.txt --out collage.jpg [--cols 5]   # коллаж урока из базы, с подписями (строка = слово)
  python3 tools/pic_bank.py contact ЛИСТ.json … --out contact.jpg   # проверка глазами
  python3 tools/pic_bank.py drop img/bank/de/wort.webp  # неудачную карточку убрать, слово вернётся в очередь
После cut: python3 tools/lx_trainer_build.py (сам берёт из базы картинки словам без своей).
Значение важнее написания: картинка подставляется, только если переводы слова совпадают хотя бы одним словом (Schloss — замок / замок)."""
import argparse, glob, json, os, re, sys, unicodedata

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W = os.path.join(ROOT, "words"); BANK = os.path.join(W, "data", "bank.json")
ART = re.compile(r"^(der|die|das|the|a|an|to|sich)\s+", re.I)
STOP = set("и в на с по к у о за из от до для не the a бути быть чтото щось ктото хтось мн ед що что".split())


def key(w):
    """Ключ слова: без транскрипции, скобок, форм и артикля."""
    w = unicodedata.normalize("NFC", str(w)); w = re.sub(r"</?u>", "", w)
    w = re.sub(r"\s/[^/]*/", " ", w); w = re.sub(r"\(.*?(\)|$)", " ", w)
    w = re.split(r"[;,]|\s–\s|\s\+\s", w)[0]
    w = re.sub(r"\s+", " ", w).strip(" .!?…").lower()
    return ART.sub("", w).strip()


def toks(tr):
    s = " ".join(str(v) for v in tr.values()) if isinstance(tr, dict) else str(tr or "")
    return {t[:5] for t in re.findall(r"[а-яіїєґё]+", re.sub(r"[’'ʼ]", "", s.lower())) if t not in STOP and len(t) > 1}


def load():
    try: return json.load(open(BANK, encoding="utf-8"))
    except Exception: return {"de": {}, "en": {}}


def save(b):
    b = {tl: {k: b[tl][k] for k in sorted(b[tl])} for tl in ("de", "en")}
    json.dump(b, open(BANK, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


def look(b, tl, w, tr=None):
    """Картинка слова с тем же значением или None."""
    t = toks(tr)
    for e in b.get(tl, {}).get(key(w), []):
        if not t or not e.get("t") or t & set(e["t"]): return e["i"]
    return None


def topics(d): 
    for f in sorted(glob.glob(os.path.join(W, d, "topics", "T*.json"))): yield json.load(open(f, encoding="utf-8"))


def add(b, tl, w, tr, img, src):
    L = b[tl].setdefault(key(w), [])
    if any(e["i"] == img for e in L): return False
    L.append({"w": w, "t": sorted(toks(tr)), "i": img, "s": src}); return True


def build():
    b = load(); n = 0
    for d, tl, src in (("data_lx", "de", "lesson"), ("data_lx_en", "en", "lesson"), ("data", "de", "chalk"), ("data_en", "en", "chalk")):
        for t in topics(d):
            for w in t["words"]:
                if w.get("img") and "/bank/" not in w["img"] and os.path.exists(os.path.join(W, w["img"])): n += add(b, tl, w["w"], w.get("tr"), w["img"], src)
    save(b); print(f"база: +{n}; de {len(b['de'])}, en {len(b['en'])} слов"); return b


SH = os.path.join(ROOT, "tools", "pic_sheets")


def sheets():
    return [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(SH, "*.json")))]


def sput(s): json.dump(s, open(os.path.join(SH, f"{s['n']:03d}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def fresh():
    """Уроки последних 3 дней без домашнего: их слова получат картинки из своего коллажа, рисовать рано."""
    import datetime
    d = (datetime.date.today() - datetime.timedelta(days=3)).isoformat()
    return {l["slug"] for l in json.load(open(os.path.join(ROOT, "lessons.json"), encoding="utf-8")) if not l.get("hw") and l.get("date", "") >= d}


def need():
    b = load(); out = []; seen = {(i["tl"], i["key"]) for s in sheets() if not s["done"] for i in s["items"]}; new = fresh()
    for d, tl in (("data_lx", "de"), ("data_lx_en", "en")):
        for t in topics(d):
            if set(t.get("lx", [])) & new: continue
            date = max([re.sub(r".*?(\d{4}-\d\d-\d\d)$", r"\1", s) for s in t.get("lx", [])] or [""])
            for w in t["words"]:
                if not w.get("tr") or w.get("img") or look(b, tl, w["w"], w["tr"]): continue      # без tr — слово показано в другой теме
                k = (tl, key(w["w"]))
                if k in seen: continue
                seen.add(k); out.append({"tl": tl, "key": k[1], "w": w["w"], "tr": w["tr"], "ex": (w.get("ex") or {}).get(tl, ""), "theme": t["name"], "lvl": w["lvl"], "date": date})
    out.sort(key=lambda x: (x["date"], x["theme"]), reverse=True); return out


def fname(k):
    for a, c in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")): k = k.replace(a, c)
    return re.sub(r"[^0-9a-z]+", "_", k).strip("_")[:48] or "w"


def cut(sheet, spec, cols=5):
    """Режет по светлым линиям между миниатюрами; поля листа не мешают."""
    import numpy as np
    from PIL import Image
    im = Image.open(sheet).convert("RGB")
    if im.width != 1800: im = im.resize((1800, round(im.height * 1800 / im.width)), Image.LANCZOS)      # карточка ≈ 300 px
    L = json.load(open(spec, encoding="utf-8")) if isinstance(spec, str) else spec; rows = -(-len(L) // cols)
    g = np.asarray(im.convert("L")).astype(float); H, Wd = g.shape
    def lines(axis, n, size):
        med = np.median(g, axis=axis); light = (g > 246).mean(axis=axis); step = size / n; res = [0]
        for i in range(1, n):
            c = int(i * step); r = int(step * .14); best = None
            for x in range(c - r, c + r):           # тонкая серая линия: темнее соседей с обеих сторон
                dk = min(med[max(0, x - 7)], med[min(size - 1, x + 7)]) - med[x]
                if dk > 6 and (best is None or dk > best[0]): best = (dk, x)
            if best: res.append(best[1]); continue
            seg = light[c - r:c + r]; w = np.where(seg >= seg.max() - .01)[0]      # линии нет — середина самой белой полосы
            res.append(c - r + int(w[len(w) // 2]))
        return res + [size]
    X, Y = lines(0, cols, Wd), lines(1, rows, H); b = load(); done = 0
    for i, s in enumerate(L):
        if s.get("bad"): continue
        x, y = i % cols, i // cols; m = 9
        c = im.crop((X[x] + m, Y[y] + m, X[x + 1] - m, Y[y + 1] - m))
        a = np.asarray(c.convert("L")); my = np.where((a < 243).mean(1) > .01)[0]; mx = np.where((a < 243).mean(0) > .01)[0]
        if len(my) and len(mx): c = c.crop((mx[0], my[0], mx[-1] + 1, my[-1] + 1))
        side = max(c.size) if (np.asarray(c.convert("L"))[[0, -1]] > 240).mean() > .5 or c.width / c.height > 1.25 or c.height / c.width > 1.25 else 0
        if side:                                    # рисунок без фона — на белый квадрат, чтобы карточки были одного вида
            q = Image.new("RGB", (side + 12, side + 12), "white"); q.paste(c, ((side + 12 - c.width) // 2, (side + 12 - c.height) // 2)); c = q
        rel = f"img/bank/{s['tl']}/{fname(s['key'])}.webp"; j = 2
        while os.path.exists(os.path.join(W, rel)): rel = f"img/bank/{s['tl']}/{fname(s['key'])}_{j}.webp"; j += 1
        os.makedirs(os.path.dirname(os.path.join(W, rel)), exist_ok=True); c.save(os.path.join(W, rel), "WEBP", quality=80)
        add(b, s["tl"], s["w"], s["tr"], rel, "gemini"); s["img"] = rel; done += 1
    save(b)
    if isinstance(spec, str): json.dump(L, open(spec, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"карточек: {done} из {len(L)}")


def batch(n):
    """Новые листы из очереди; сцены (поле scene) вписывает Claude."""
    q = need(); k = max([s["n"] for s in sheets()] or [0]); import datetime; made = []
    for i in range(n):
        part = q[i * 15:(i + 1) * 15]
        if len(part) < 15: break
        made.append({"n": k + 1 + i, "date": datetime.date.today().isoformat(), "done": False,
              "items": [{"tl": x["tl"], "key": x["key"], "w": x["w"], "tr": x["tr"], "ex": re.sub("</?u>", "", x["ex"]), "scene": ""} for x in part]})
    os.makedirs(SH, exist_ok=True)
    for s in made: sput(s)
    print("новые листы:", [s["n"] for s in made]); return made


def prompt(s):
    sc = [f"({i + 1}) {x['scene']}" for i, x in enumerate(s["items"])]
    return ("Erstelle ein Bild im Querformat 16:9: genau 15 gleich große quadratische Miniaturen in einem exakten Raster, 3 Reihen mit je 5. Einheitlicher freundlicher, moderner Illustrationsstil "
            "mit klaren Farben. Jede Miniatur ist ein eigenes quadratisches Bild mit farbigem Hintergrund, ringsum gleich breiter weißer Rand, dazwischen dünne gerade hellgraue Trennlinien. "
            "Absolut kein Text, keine Buchstaben, keine Zahlen, keine Logos, keine Überschrift, keine Beschriftung. "
            + " ".join(f"Reihe {r + 1}: " + "; ".join(sc[r * 5:r * 5 + 5]) + "." for r in range(3)))


def page(out):
    """Страница для преподавателя: невыполненные листы с кнопкой «Копировать»."""
    S = [s for s in sheets() if not s["done"]]
    D = [{"n": s["n"], "p": prompt(s), "w": [re.sub(r"\s*(/[^/]*/|\(.*)", "", x["w"]).strip() + " — " + (x["tr"].get("ru") or "").split(";")[0] for x in s["items"]]} for s in S]
    h = open(os.path.join(ROOT, "tools", "pic_sheets", "page.html"), encoding="utf-8").read()
    open(out, "w", encoding="utf-8").write(h.replace("/*DATA*/[]", json.dumps(D, ensure_ascii=False).replace("</", "<\\/")).replace("{{LEFT}}", str(len(need())))); print(out, "листов:", len(D))


def take(n, img, bad):
    """Готовый лист от преподавателя: нарезать, отметить выполненным; плохие карточки (номера) возвращаются в очередь."""
    s = json.load(open(os.path.join(SH, f"{n:03d}.json"), encoding="utf-8"))
    for i, x in enumerate(s["items"]): x["bad"] = (i + 1) in bad
    cut(img, s["items"]); s["done"] = True; sput(s)


def contact(specs, out):
    """Контактный лист для проверки глазами: карточка + слово."""
    from PIL import Image, ImageDraw, ImageFont
    L = [s for p in specs for j in [json.load(open(p, encoding="utf-8"))] for s in (j["items"] if isinstance(j, dict) else j) if s.get("img")]; rows = -(-len(L) // 5)
    im = Image.new("RGB", (5 * 250, rows * 262), "#777"); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(ROOT, "fonts", "pdf", "Onest-Regular.ttf"), 15)
    for i, s in enumerate(L):
        x, y = i % 5 * 250, i // 5 * 262; p = Image.open(os.path.join(W, s["img"])); p.thumbnail((240, 232)); im.paste(p, (x + 5, y + 4)); d.text((x + 6, y + 239), s["key"][:30], font=f, fill="white")
    im.save(out, quality=88); print(out, im.size)


def drop(paths):
    """Убрать неудачную карточку из базы и с диска — слово вернётся в очередь."""
    b = load()
    for r in paths:
        r = re.sub(r"^words/", "", r)
        if not r.startswith("img/bank/"): print("не из базы Gemini, не трогаю:", r); continue
        for tl in b:
            for k in list(b[tl]):
                b[tl][k] = [e for e in b[tl][k] if e["i"] != r]
                if not b[tl][k]: del b[tl][k]
        if os.path.exists(os.path.join(W, r)): os.remove(os.path.join(W, r))
        print("убрано:", r)
    save(b)


def collage(tl, words, out, cols=5):
    from PIL import Image, ImageDraw, ImageFont
    b = load(); cw, ch, cap = 320, 270, 46; rows = -(-len(words) // cols)
    miss = [w for w in words if not look(b, tl, w)]
    if miss: print("нет в базе:", "; ".join(miss)); return 1
    im = Image.new("RGB", (cols * cw, rows * (ch + cap)), "white"); d = ImageDraw.Draw(im)
    fp = os.path.join(ROOT, "fonts", "pdf", "Onest-Regular.ttf")
    for i, w in enumerate(words):
        x, y = i % cols * cw, i // cols * (ch + cap); p = Image.open(os.path.join(W, look(b, tl, w))).convert("RGB"); p.thumbnail((cw - 20, ch - 14)) if p.width > cw - 20 or p.height > ch - 14 else None
        k = min((cw - 20) / p.width, (ch - 14) / p.height); p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
        im.paste(p, (x + (cw - p.width) // 2, y + 8 + (ch - 14 - p.height) // 2)); fs = 27
        while True:
            f = ImageFont.truetype(fp, fs)
            if d.textlength(w, font=f) < cw - 16 or fs < 13: break
            fs -= 1
        d.text((x + cw / 2, y + ch + cap / 2 - 2), w, font=f, fill="#222", anchor="mm"); d.rectangle((x, y, x + cw - 1, y + ch + cap - 1), outline="#d5d9de")
    im.save(out, quality=92); print(out, im.size); return 0


if __name__ == "__main__":
    P = argparse.ArgumentParser(); S = P.add_subparsers(dest="c", required=True)
    S.add_parser("build"); a = S.add_parser("need"); a.add_argument("--n", type=int, default=0); a.add_argument("--json", action="store_true")
    a = S.add_parser("cut"); a.add_argument("sheet"); a.add_argument("spec"); a.add_argument("--cols", type=int, default=5)
    a = S.add_parser("find"); a.add_argument("tl"); a.add_argument("words", nargs="+")
    a = S.add_parser("collage"); a.add_argument("tl"); a.add_argument("words"); a.add_argument("--out", default="collage.jpg"); a.add_argument("--cols", type=int, default=5)
    a = S.add_parser("contact"); a.add_argument("specs", nargs="+"); a.add_argument("--out", default="contact.jpg")
    a = S.add_parser("drop"); a.add_argument("paths", nargs="+")
    a = S.add_parser("batch"); a.add_argument("--sheets", type=int, default=10)
    a = S.add_parser("page"); a.add_argument("--out", default="page.html")
    a = S.add_parser("take"); a.add_argument("n", type=int); a.add_argument("img"); a.add_argument("--bad", default="")
    o = P.parse_args()
    if o.c == "build": build()
    elif o.c == "need":
        q = need(); r = q[:o.n] if o.n else q
        if o.json: print(json.dumps(r, ensure_ascii=False, indent=1))
        else: print(f"в очереди: {len(q)} (de {sum(x['tl'] == 'de' for x in q)}, en {sum(x['tl'] == 'en' for x in q)})"); [print(f"{x['tl']} · {x['w']} — {x['tr'].get('ru')} · {x['ex']} · [{x['theme']}, {x['lvl']}]") for x in (r if o.n else [])]
    elif o.c == "cut": cut(o.sheet, o.spec, o.cols)
    elif o.c == "batch": batch(o.sheets)
    elif o.c == "page": page(o.out)
    elif o.c == "take": take(o.n, o.img, {int(x) for x in o.bad.split(",") if x})
    elif o.c == "contact": contact(o.specs, o.out)
    elif o.c == "drop": drop(o.paths)
    elif o.c == "find":
        b = load(); R = [(w, look(b, o.tl, w)) for w in o.words]; [print(w, "→", i or "нет") for w, i in R]; sys.exit(any(not i for _, i in R))
    else: sys.exit(collage(o.tl, [l.strip() for l in open(o.words, encoding="utf-8") if l.strip()], o.out, o.cols))
