#!/usr/bin/env python3
"""Тренажёр из уроков (11.12, просьба преподавателя): темы тренажёра = темы выложенных уроков, слова — те, что были в уроке,
с картинками из домашнего теста (клетки коллажа), примерами и переводом из урока. Отдельно темы для тренажёра не генерируются.

  python3 tools/lx_trainer_build.py            # пересобрать всё
Источники: lessons.json (урок → тест ДЗ), страница теста ДЗ (раздел «Тема урока»: картинка + слово + пример + перевод, зашифровано ключом теста),
meta.json урока (words: слово, перевод, пример — и слова без картинки), meta.words2 (перевод на украинский и русский от навыка, если есть).
Второй язык перевода: урок на русском → украинский по правилам (tools/ruuk/ruuk_batch.js); на украинском → русский из словаря тем (words/data/topics).
Выход: words/data_lx/ (немецкий) и words/data_lx_en/ (английский) в формате данных тренажёра: meta.json, stufen.json (без «Послушай и выбери» —
слова не озвучиваются, пока нет своего голоса), index.json, topics/T###.json; картинки — words/img/lx/<урок>/<слово>.webp.
Номера тем постоянные (words/data_lx/ids.json): новая тема получает следующий номер, старые не сдвигаются (прогресс учеников не теряется).
Прежние 750 тем (words/data/, data_en/) не удаляются — это план лексики курса, тренажёр их больше не показывает."""
import base64, glob, io, json, os, re, subprocess, sys, unicodedata
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W = os.path.join(ROOT, "words")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archive_build import topic as topic_name
import pic_bank

ART = re.compile(r"^(der|die|das|the|a|an|to)\s+", re.I)
LVN = {"Starter": ("A1", 1), "A1": ("A1", 1), "A2": ("A2", 2), "B1": ("B1", 3), "B2": ("B2", 4), "C1": ("C1", 5), "C2": ("C1", 5)}


def enc(s, key):
    b = s.encode(); k = key.encode(); return base64.b64encode(bytes(x ^ k[i % len(k)] for i, x in enumerate(b))).decode()


def dec(s, key):
    b = base64.b64decode(s); k = key.encode(); return bytes(x ^ k[i % len(k)] for i, x in enumerate(b)).decode("utf-8")


def wkey(w):
    w = unicodedata.normalize("NFC", re.sub(r"\s*\(.*?\)\s*", " ", str(w))).strip()
    w = w.split(",")[0].strip()
    return ART.sub("", w).strip().lower()


def level(l):
    m = re.search(r"Starter|[ABC][12]", " ".join(str(x or "") for x in (l.get("level"), l.get("stufe"), l.get("slug"))), re.I)
    v = m.group(0) if m else "A1"; v = "Starter" if v.lower() == "starter" else v.upper()
    return LVN.get(v, ("A1", 1))


def hw_items(path):
    """Слова с картинками из теста ДЗ: [(слово, картинка data:, перевод, пример, перевод примера)]."""
    if not os.path.exists(path): return []
    s = open(path, encoding="utf-8").read()
    m = re.search(r'"id":\s*"([^"]+)"', s)
    if not m: return []
    key = enc(m.group(1), "k")[:12]; out = []
    for it in re.finditer(r'\{"dir": "(\w)", "o": (\[[^\]]*\]), "a": "([^"]+)", "x": "([^"]+)", "dl": "[^"]*", "img": "(data:image/[^"]+)"', s):
        try:
            o = json.loads(it.group(2)); a = int(dec(it.group(3), key)); x = json.loads(dec(it.group(4), key))
            out.append((o[a], it.group(5), x.get("tr", ""), x.get("ex", ""), x.get("et", "")))
        except Exception: continue
    return out


def base_dict(tl):
    """Переводы слов из 750 тем (uk + ru) — для второго языка, если урок был на украинском."""
    d = {}
    for f in glob.glob(os.path.join(W, "data" if tl == "de" else "data_en", "topics", "T*.json")):
        try:
            for w in json.load(open(f, encoding="utf-8")).get("words", []):
                if w.get("tr") and w.get("tr").get("uk") and w.get("tr").get("ru"): d.setdefault(wkey(w["w"]), w["tr"])
        except Exception: pass
    return d


def ru2uk(xs):
    xs = list(dict.fromkeys(x for x in xs if x))
    if not xs: return {}
    try:
        r = subprocess.run(["node", os.path.join(ROOT, "tools", "ruuk", "ruuk_batch.js")], input=json.dumps(xs), capture_output=True, text=True, timeout=600)
        return dict(zip(xs, json.loads(r.stdout)))
    except Exception as e:
        print("  ⚠ ruuk:", e); return {}


def save_img(uri, slug, k):
    a = k.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    rel = f"img/lx/{slug}/{re.sub(r'[^0-9a-z_-]+', '_', a)[:40] or 'w'}.webp"   # имя файла только латиницей
    p = os.path.join(W, rel)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im = Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1]))).convert("RGB")
        if im.width > 360: im = im.resize((360, round(im.height * 360 / im.width)), Image.LANCZOS)
        im.save(p, "WEBP", quality=78)
    return rel


def main():
    L = json.load(open(os.path.join(ROOT, "lessons.json"), encoding="utf-8"))
    idp = os.path.join(W, "data_lx", "ids.json")
    ids = json.load(open(idp, encoding="utf-8")) if os.path.exists(idp) else {"de": {}, "en": {}}
    raw = {"de": [], "en": []}
    for l in sorted(L, key=lambda x: (x.get("date", ""), x.get("slug", ""))):
        slug = l["slug"]; tl = "en" if re.match(r"(en|be)\d", slug) else "de"
        try: M = json.load(open(os.path.join(ROOT, "lessons", slug, "meta.json"), encoding="utf-8"))
        except Exception: M = {}
        hwf = os.path.join(ROOT, os.path.basename(str(l.get("hw") or "").split("?")[0])) if l.get("hw") else ""
        items = hw_items(hwf) if hwf else []
        mw = M.get("words", []); w2 = {wkey(x.get("w", "")): x for x in M.get("words2", [])}
        if not items and not mw: continue
        lv, st = level(l); l1 = M.get("lang") or l.get("lang") or "ru"
        raw[tl].append(dict(slug=slug, th=topic_name(l.get("title")), lv=lv, st=st, l1=l1, items=items, mw=mw, w2=w2))
    for tl, lessons in raw.items():
        out = os.path.join(W, "data_lx" if tl == "de" else "data_lx_en"); os.makedirs(os.path.join(out, "topics"), exist_ok=True)
        B = base_dict(tl); ids.setdefault(tl, {})
        # перевод RU → UK одним пакетом
        need = []
        for x in lessons:
            if x["l1"] != "ru": continue
            for it in x["items"]: need += [it[2], it[4]]
            for w in x["mw"]: need += [w.get("tr", ""), w.get("ext", "")]
        U = ru2uk(need)
        T = {}
        for x in lessons:
            tid = ids[tl].get(x["th"])
            if not tid: tid = max([0] + list(ids[tl].values())) + 1; ids[tl][x["th"]] = tid
            t = T.setdefault(tid, {"id": tid, "name": x["th"], "lv": x["lv"], "st": x["st"], "lessons": [], "W": {}})
            t["lessons"].append(x["slug"])
            def tr2(tr, k):
                o = {x["l1"]: tr}
                w2 = x["w2"].get(k)
                if w2: o = {"uk": w2.get("uk") or tr, "ru": w2.get("ru") or tr}
                other = "uk" if x["l1"] == "ru" else "ru"
                if not o.get(other): o[other] = (B.get(k) or {}).get(other) or (U.get(tr) if x["l1"] == "ru" else None) or tr   # словарь тем точнее перевода по правилам для одиночных слов
                return o
            def exo(ex, et):
                if not ex: return None
                o = {tl: ex, x["l1"]: et}; other = "uk" if x["l1"] == "ru" else "ru"
                o[other] = (U.get(et) if x["l1"] == "ru" else None) or et
                return o
            for w, img, tr, ex, et in x["items"]:
                k = wkey(w)
                if not k or k in t["W"]: continue
                t["W"][k] = {"w": w, "k": k, "tr": tr2(tr, k), "ex": exo(ex, et), "img": save_img(img, x["slug"], k)}
            for m in x["mw"]:
                k = wkey(m.get("w", ""))
                if not k or k in t["W"] or not m.get("tr"): continue
                ex = m.get("ex", ""); ex = re.sub(r"\b(" + re.escape(ART.sub("", m["w"]).split(",")[0].strip()) + r")\b", r"<u>\1</u>", ex, count=1) if ex and "<u>" not in ex else ex
                t["W"][k] = {"w": m["w"].split(",")[0].strip(), "k": k, "tr": tr2(m["tr"], k), "ex": exo(ex, m.get("ext", ""))}
        first = {}; meta = []; index = {}; bank = pic_bank.load(); nb = 0      # 24.12: слову без своей картинки — из общей базы (words/data/bank.json, tools/pic_bank.py)
        for tid in sorted(T):
            t = T[tid]; words = []
            for n, (k, w) in enumerate(t["W"].items()):
                f = first.setdefault(k, tid)
                e = {"n": n, "w": w["w"], "k": k, "lvl": t["lv"], "first": f, "pos": "n" if re.match(r"(der|die|das)\s", w["w"]) else ""}
                if f == tid:
                    e["tr"] = w["tr"]
                    if w.get("ex"): e["ex"] = w["ex"]
                    pic = w.get("img") or pic_bank.look(bank, tl, w["w"], w["tr"])
                    if pic: e["img"] = pic; nb += not w.get("img")
                words.append(e); index.setdefault(w["w"].lower(), tid)
            idx = list(range(len(words))); core = idx[:15]; chest = idx[15:]
            sets = {"course": {"core": core, "chest": chest}, "easy": {"core": core, "chest": []},
                    "hard": {"core": core, "chest": [], "quick": []}, "harder": {"core": idx, "chest": [], "quick": []}}
            niv = t["lv"] + ".1"
            json.dump({"id": tid, "name": t["name"], "stufe": t["st"], "niveau": niv, "level": t["lv"], "line": "", "context": "", "cast": [], "ready": True,
                       "sets": sets, "down": [], "deferred": [], "words": words, "lx": t["lessons"]},
                      open(os.path.join(out, "topics", f"T{tid:03d}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
            meta.append({"id": tid, "name": t["name"], "stufe": t["st"], "niveau": niv, "level": t["lv"], "line": "", "ready": True, "n": len(words),
                         "img": sum(1 for w in words if w.get("img"))})
        json.dump({"topics": meta, "lx": 1}, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        json.dump(index, open(os.path.join(out, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        S = json.load(open(os.path.join(W, "data", "stufen.json"), encoding="utf-8"))
        for p in S["profiles"]: p["add"] = [a for a in p.get("add", []) if a != "audio"]
        json.dump(S, open(os.path.join(out, "stufen.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(f"{tl}: тем {len(meta)}, слов {sum(m['n'] for m in meta)}, с картинкой {sum(m['img'] for m in meta)} (из общей базы {nb})")
    json.dump(ids, open(idp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    pic_bank.build()      # картинки новых уроков — в общую базу


if __name__ == "__main__":
    main()

# 24.12: исправленные вручную переводы предложений (tools/ex/tr_lx.txt) — после каждой сборки
if __name__ == "__main__": import subprocess, sys as _s, os as _o; subprocess.run([_s.executable, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "lx_fix.py")])
