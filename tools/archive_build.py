#!/usr/bin/env python3
"""Архив упражнений (11.12, вместо «Школы»): упражнения выложенных уроков — отдельными карточками для страницы archive.html.

  python3 tools/archive_build.py            # пересобрать всё (lessons/*/ с check.json)
  python3 tools/archive_build.py --only <адрес урока>   # один урок (зовёт lesson_publish.py после выкладки)

Берутся только уроки с ответами (lessons/<адрес>/check.json, meta.check) и только упражнения с проверкой (режимы items и match):
лексика — номера 1.2–1.9 (без коллажа 1.1), грамматика — 2.x (без лото «Грамматическое лото») и 5.x («Тренировка правил»).
Не берутся: П «Повторение» (личное), разминка 0.x, говорение и перевод (3.x, 4.x), открытые задания.
Выход: archive/index.json — уроки (тема, уровень, язык, дата, слова урока) и их упражнения (номер, вид lex/gram, название, темы
Грамматики сайта, число пунктов); archive/x/<адрес>.json — HTML каждого упражнения (как на странице урока, без слоя интерактива).
Ответы в архив не копируются: страница берёт их из check.json урока (зашифрованы, как раньше) и показывает верный ответ
только у уроков старше 14 дней (правило «ключи — после домашки»); у новых — только ✓ / ✗."""
import argparse, glob, json, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lesson_check as LC   # decode()

SKIP_T = re.compile(r"лото|loto|lotto|bingo", re.I)


def topic(title):
    """Тема урока без «урок N», уровня и курса — как topic() на главной."""
    parts = [x.strip() for x in str(title or "").split(" · ")]
    keep = [re.sub(r"\((English|Deutsch)\s*[A-C]\d\)", "", x, flags=re.I).strip() for x in parts]
    keep = [x for x in keep if x and not re.fullmatch(r"((DTZ\s*)?(урок|lesson|lektion)\s*\d+.*|Starter|[A-C][12]|UA|RU|DTZ)", x, re.I)]
    return " · ".join(keep) or str(title or "")


class Ex(HTMLParser):
    """Находит div.ex верхнего уровня и их границы в исходном тексте."""
    def __init__(self, src):
        super().__init__(convert_charrefs=False); self.src = src; self.lines = [0]
        for m in re.finditer("\n", src): self.lines.append(m.end())
        self.depth = 0; self.start = None; self.out = []; self.dd = 0
    def pos(self):
        l, c = self.getpos(); return self.lines[l - 1] + c
    def handle_starttag(self, tag, attrs):
        if tag != "div": return
        self.dd += 1
        c = (dict(attrs).get("class") or "").split()
        if self.start is None and "ex" in c: self.start = self.pos(); self.depth = self.dd
    def handle_endtag(self, tag):
        if tag != "div": return
        if self.start is not None and self.dd == self.depth:
            end = self.src.find(">", self.pos()) + 1
            self.out.append(self.src[self.start:end]); self.start = None
        self.dd -= 1


def exercises(path):
    if not os.path.exists(path): return {}
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<!--ia-layer-->.*?<!--/ia-layer-->", "", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<script\b.*?</script>", "", s, flags=re.S | re.I)
    p = Ex(s); p.feed(s); res = {}
    for h in p.out:
        m = re.search(r'<span class="num">\s*([^<]+?)\s*</span>', h)
        if m: res.setdefault(m.group(1), h)
    return res


def one(slug, G):
    d = os.path.join(ROOT, "lessons", slug)
    try: M = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    except Exception: return None
    if M.get("review") or not M.get("check") or not os.path.exists(os.path.join(d, "check.json")): return None   # урок-повторение — копии, в архив не идут
    try: C = LC.decode(json.load(open(os.path.join(d, "check.json"), encoding="utf-8")), slug)
    except Exception as e: print("  ✗", slug, "check.json:", e); return None
    html = {}
    for f in sorted(glob.glob(os.path.join(d, "part*.html"))) + sorted(glob.glob(os.path.join(d, "drill*.html"))):
        for k, v in exercises(f).items(): html.setdefault(k, v)
    tl = C.get("tl") or ("en" if slug.startswith(("en", "be")) else "de")
    xs, H = [], {}
    for num, E in C.get("ex", {}).items():
        if E.get("m") not in ("items", "match") or not E.get("a"): continue
        if not re.fullmatch(r"[125]\.\d+", num) or num == "1.1" or SKIP_T.search(E.get("t", "")): continue
        if num not in html: continue
        kind = "lex" if num.startswith("1.") else "gram"
        gr = list(dict.fromkeys((E.get("gram") or []) + [i["g"] for i in E["a"] if i.get("g")]))
        if kind == "gram" and not gr: gr = list(C.get("kg") or [])
        gr = [g for g in gr if g in G.get(tl, {})]
        xs.append([num, kind, E.get("t", ""), gr, len(E["a"])]); H[num] = html[num]
    if not xs: return None
    words = [w.get("w") for w in M.get("words", []) if w.get("w")]
    item = {"s": slug, "th": topic(M.get("title")), "ti": M.get("title", ""), "lv": M.get("level") or M.get("stufe") or "", "st": M.get("stufe", ""),
            "tl": tl, "l1": M.get("lang", "ru"), "d": M.get("date", ""), "kg": [g for g in (C.get("kg") or []) if g in G.get(tl, {})],
            "w": words[:30], "x": xs}
    os.makedirs(os.path.join(ROOT, "archive", "x"), exist_ok=True)
    json.dump({"s": slug, "tl": tl, "l1": item["l1"], "ex": H}, open(os.path.join(ROOT, "archive", "x", slug + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return item


def all_ex(slug):
    """Все упражнения урока по частям (для отметок «пройдено», воскресного отчёта и урока-повторения): [[номер, название, часть]]."""
    d = os.path.join(ROOT, "lessons", slug); out = []
    for f in sorted(glob.glob(os.path.join(d, "part*.html"))):
        part = int(re.search(r"part(\d)", f).group(1))
        for num, h in exercises(f).items():
            if num in ("П", "1.1") or num.startswith("0."): continue
            m = re.search(r"<h2[^>]*>(.*?)</h2>", h, re.S)
            t = re.sub(r"<[^>]+>", " ", m.group(1)) if m else ""
            t = re.sub(r"\s+", " ", t.replace(num, "", 1)).strip(" ★☆·")
            t = re.sub(r"^[^\w«(]+", "", t)[:60]
            out.append([num, t, part])
    return out


RULE_SEC = re.compile(r'<div class="sec">[^<]*📌[^<]*</div>\s*(?=<div class="(?:rule|reading)">)')


def rules(slug, G):
    """📌 Правило урока ТАБЛИЦАМИ (12.12, просьба преподавателя): памятки с таблицами (div.rule — промты v3.3 / Starter 3.4 и другие навыки;
    или div.reading с <table>) из всех частей урока → [{p, g, c, h}]: часть, темы Грамматики сайта, подписи таблиц, HTML блока.
    Тема: ключевая грамматика урока (check.json kg) или самая частая тема его грамматических упражнений, плюс темы по подписям таблиц."""
    d = os.path.join(ROOT, "lessons", slug)
    try: M = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    except Exception: return None, None
    if M.get("review"): return None, None                       # урок-повторение — копии
    C = {}
    if os.path.exists(os.path.join(d, "check.json")):
        try: C = LC.decode(json.load(open(os.path.join(d, "check.json"), encoding="utf-8")), slug)
        except Exception: C = {}
    tl = C.get("tl") or ("en" if slug.startswith(("en", "be")) else "de")
    ok = set(G.get(tl, {}))
    base = [g for g in (C.get("kg") or []) if g in ok]
    if not base:
        cnt = {}
        for num, E in (C.get("ex") or {}).items():
            if re.match(r"[25]\.", num):
                for g in E.get("gram") or []: cnt[g] = cnt.get(g, 0) + 1
        base = [g for g, n in sorted(cnt.items(), key=lambda x: -x[1]) if g in ok and n >= 2][:2]
    out = []
    for f in sorted(glob.glob(os.path.join(d, "part*.html"))):
        s = open(f, encoding="utf-8").read()
        s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        for m in RULE_SEC.finditer(s):
            st = m.end(); dd = 0; end = None                 # первый div верхнего уровня после заголовка 📌
            for t in re.finditer(r"<(/?)div\b[^>]*>", s[st:]):
                dd += -1 if t.group(1) else 1
                if dd == 0: end = st + t.end(); break
            if not end: continue
            h = s[st:end]
            if 'class="rule"' not in h[:30] and "<table" not in h: continue        # абзацы без таблиц (до версии 3.3) не берём
            h = re.sub(r"<script\b.*?</script>", "", h, flags=re.S | re.I)
            caps = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<caption>(.*?)</caption>", h, re.S)]
            if not caps:                                                         # без caption — первый жирный заголовок памятки
                b = re.search(r"<b>(.*?)</b>", h, re.S)
                if b: caps = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", b.group(1))).strip()[:60]]
            caps = [c for c in caps if c]
            g = list(dict.fromkeys(base + LC.kw_gram(" · ".join(caps), tl, ok)))[:4]
            out.append({"p": int(re.search(r"part(\d)", f).group(1)), "g": g, "c": caps[:4], "n": h.count("<table"), "h": h})
    if not out: return None, tl
    return {"s": slug, "th": topic(M.get("title")), "lv": M.get("level") or M.get("stufe") or "", "tl": tl, "l1": M.get("lang", "ru"),
            "d": M.get("date", ""), "R": out}, tl


def build_rules(slugs, only, G):
    rp = os.path.join(ROOT, "archive", "rules.json")
    old = {}
    if only and os.path.exists(rp):
        try: old = {l["s"]: l for l in json.load(open(rp, encoding="utf-8"))["L"]}
        except Exception: old = {}
    for s in slugs:
        it, _ = rules(s, G)
        if it: old[s] = it
        else: old.pop(s, None)
    L = sorted(old.values(), key=lambda l: (l["tl"], l["d"]))
    used = {(l["tl"], g) for l in L for r in l["R"] for g in r["g"]}
    names = {tl: {g: G[tl][g] for (t2, g) in sorted(used) if t2 == tl and g in G[tl]} for tl in ("de", "en")}
    json.dump({"v": 1, "L": L, "G": names}, open(rp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"Таблицы правил: {sum(len(l['R']) for l in L)} памяток из {len(L)} уроков → archive/rules.json")


def gram_names():
    G = {}
    for tl in ("de", "en"):
        try: G[tl] = {t["id"]: {"ru": t.get("ru") or t.get("t"), "uk": t.get("uk") or t.get("t"), "t": t.get("t", ""), "lv": t.get("lv", "")}
                      for t in json.load(open(os.path.join(ROOT, "words", "data", "gram", tl + ".json"), encoding="utf-8"))}
        except Exception: G[tl] = {}
    return G


def main():
    a = argparse.ArgumentParser(); a.add_argument("--only"); x = a.parse_args()
    G = gram_names(); ip = os.path.join(ROOT, "archive", "index.json")
    old = {}
    if x.only and os.path.exists(ip):
        try: old = {l["s"]: l for l in json.load(open(ip, encoding="utf-8"))["L"]}
        except Exception: old = {}
    slugs = [x.only] if x.only else sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "lessons", "*")) if os.path.isdir(p))
    for s in slugs:
        it = one(s, G)
        if it: old[s] = it; print(f"  ✓ {s}: {len(it['x'])} упр. ({sum(1 for e in it['x'] if e[1] == 'lex')} лексика, {sum(1 for e in it['x'] if e[1] == 'gram')} грамматика)")
        elif s in old and not os.path.exists(os.path.join(ROOT, "lessons", s)): del old[s]
    L = sorted(old.values(), key=lambda l: (l["tl"], l["d"]), reverse=False)
    used = {(l["tl"], g) for l in L for e in l["x"] for g in e[3]} | {(l["tl"], g) for l in L for g in l["kg"]}
    names = {tl: {g: G[tl][g] for (t2, g) in sorted(used) if t2 == tl and g in G[tl]} for tl in ("de", "en")}
    json.dump({"v": 1, "L": L, "G": names}, open(ip, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    xp = os.path.join(ROOT, "archive", "lessons_ex.json")
    X = json.load(open(xp, encoding="utf-8")) if x.only and os.path.exists(xp) else {}
    for s in slugs:
        if os.path.isdir(os.path.join(ROOT, "lessons", s)): X[s] = all_ex(s)
    json.dump(X, open(xp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    build_rules(slugs, x.only, G)
    try: import subprocess; subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gram_index.py"), ROOT], check=False)      # темы «Грамматики» — в Архив (13.12)
    except Exception as e: print("gram_index:", e)
    print(f"Архив: {len(L)} уроков, {sum(len(l['x']) for l in L)} упражнений → archive/index.json")


if __name__ == "__main__":
    main()
