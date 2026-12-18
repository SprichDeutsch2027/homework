#!/usr/bin/env python3
"""⚡ Слова-спринт (18.12): списки слов уровня для интенсивного тренажёра (sprint.html).

  python3 tools/sprint_build.py          # → words/data/sprint/{de,en}_{A1,A2,B1,B2}.json + index.json

Немецкий — план лексики курса «10 ступеней» (words/data/topics, 750 тем; слова уровней A1 / A2 / B1 — списки Goethe, B2 — «B2-C1»),
каждое слово один раз (в теме, где оно впервые), в порядке тем курса; перевод uk / ru и пример из темы.
Английский — сначала готовые темы курса (words/data_en/topics), потом словарь уровней «Чтива» (words/data/read/en.json: A1–B2, перевод ru / uk),
без устаревших и служебных букв; пример — из words/data/wk/en (Tatoeba), если есть.
Строка слова: [слово, uk, ru, линия темы «01»…«25» (как в Корзинке), пример, пример uk, пример ru]."""
import glob, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W = os.path.join(ROOT, "words")
OUT = os.path.join(W, "data", "sprint")
LV = {"A1": "A1", "A2": "A2", "B1": "B1", "B2-C1": "B2", "B2": "B2"}
TAG = re.compile(r"</?u>")


def trH(s):
    h = 0x811c9dc5
    for ch in s: h ^= ord(ch); h = (h * 0x01000193) & 0xffffffff
    return h


def de():
    meta = {t["id"]: t for t in json.load(open(os.path.join(W, "data", "meta.json"), encoding="utf-8"))["topics"]}
    out = {k: [] for k in ("A1", "A2", "B1", "B2")}; seen = set()
    for f in sorted(glob.glob(os.path.join(W, "data", "topics", "T*.json"))):
        t = json.load(open(f, encoding="utf-8")); line = str(meta.get(t["id"], {}).get("line") or t.get("line") or "")
        for w in t["words"]:
            lv = LV.get(w.get("lvl")); tr = w.get("tr") or {}
            if not lv or w.get("first") != t["id"] or not tr.get("uk") or not tr.get("ru"): continue
            k = w["w"].lower()
            if k in seen: continue
            seen.add(k); ex = w.get("ex") or {}
            out[lv].append([w["w"], tr["uk"], tr["ru"], line, TAG.sub("", ex.get("de", "")), ex.get("uk", ""), ex.get("ru", "")])
    return out


OLD = set("thee thou thy thine ye hath doth art shalt wilt nay aye ere whilst o oh mr mrs ms dr st".split())


def en():
    out = {k: [] for k in ("A1", "A2", "B1", "B2")}; seen = set()
    for f in sorted(glob.glob(os.path.join(W, "data_en", "topics", "T*.json"))):        # готовые темы курса — первыми
        t = json.load(open(f, encoding="utf-8"))
        for w in t["words"]:
            lv = LV.get(w.get("lvl")); tr = w.get("tr") or {}
            if not lv or w.get("first", t["id"]) != t["id"] or not tr.get("uk") or not tr.get("ru"): continue
            k = w["w"].lower()
            if k in seen: continue
            seen.add(k); ex = w.get("ex") or {}
            out[lv].append([w["w"], tr["uk"], tr["ru"], str(t.get("line") or ""), TAG.sub("", ex.get("de", "")), ex.get("uk", ""), ex.get("ru", "")])
    L = json.load(open(os.path.join(W, "data", "read", "en.json"), encoding="utf-8"))["L"]
    wk = {}
    def wkget(k):
        b = "%03x" % (trH(k) % 1024)
        if b not in wk:
            p = os.path.join(W, "data", "wk", "en", f"w{b}.json"); wk[b] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        return wk[b].get(k) or {}
    for row in L:
        w, lv, ru, uk = row[0], LV.get(row[1]), row[2], row[3]
        if not lv or not ru or not uk or not re.fullmatch(r"[a-z][a-z' -]{1,30}", w) or w in OLD or w in seen: continue
        seen.add(w); I = wkget(w); e = (I.get("e") or [[""]])[0]
        out[lv].append([w, uk, ru, str(I.get("t") or ""), e[0] if len(e) > 0 else "", e[2] if len(e) > 2 else "", e[1] if len(e) > 1 else ""])
    return out


def main():
    os.makedirs(OUT, exist_ok=True); idx = {}
    for tl, fn in (("de", de), ("en", en)):
        o = fn(); idx[tl] = {}
        for lv, rows in o.items():
            json.dump({"tl": tl, "lv": lv, "w": rows}, open(os.path.join(OUT, f"{tl}_{lv}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
            idx[tl][lv] = len(rows)
        print(tl, idx[tl])
    json.dump(idx, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
