#!/usr/bin/env python3
"""⚡ Слова-спринт (18.12): списки слов для интенсивного тренажёра (sprint.html) — от нуля до C2, активный и пассивный запас.

  python3 tools/sprint_build.py          # → words/data/sprint/{de,en}_{0,A1,A2,B1,B2,C1,C2}.json, {de,en}_P{…}.json + index.json

Активный запас (учим: узнать, выбрать, написать):
  «0» (с нуля) — 300 самых частых слов A1 со словарём перевода (ich, und, sein, haben …: их в темах курса нет как отдельных слов);
  DE — план лексики курса «10 ступеней» (words/data/topics, 750 тем): A1 / A2 / B1 — слова Goethe; B2–C2 — остальные слова тем
       (B2-C1, Basis, Haupt) по уровню темы, где слово впервые (но не ниже B2), в порядке тем курса; перевод uk / ru и пример из темы;
  EN — готовые темы курса (words/data_en/topics) + словарь уровней «Чтива» (words/data/read/en.json), пример — words/data/wk/en (Tatoeba).
Пассивный запас (только узнавать: слово → перевод) — P<уровень>:
  DE — письменные слова тем курса (Schrift); sprint.html добавляет к пассиву слова следующего уровня курса (их пока только узнают);
  EN — частотный словарь перевода (words/data/tr2/en, zipf 2.6–4.2), которого нет в активном: zipf ≥ 3.4 → PC1, ниже → PC2.
Строка слова: [слово, uk, ru, линия темы «01»…«25» (как в Корзинке), пример, пример uk, пример ru]."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from decent import rude, touchy
from path_build import patch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W = os.path.join(ROOT, "words")
OUT = os.path.join(W, "data", "sprint")
LVS = ["0", "A1", "A2", "B1", "B2", "C1", "C2"]
TAG = re.compile(r"</?u>")
ORD = {l: i for i, l in enumerate(LVS)}


def trH(s):
    h = 0x811c9dc5
    for ch in s: h ^= ord(ch); h = (h * 0x01000193) & 0xffffffff
    return h


def core(w):
    return re.sub(r"^(der|die|das|sich|to|the|a|an)\s+", "", w.lower().strip())


def zero(act, tl, n=300):
    """«0»: служебные и самые нужные слова с проверенным переводом (tools/sprint_core.py) + первые слова A1 курса до 300 (они уходят из A1)"""
    import sprint_core
    out = [[w, uk, ru, "", "", "", ""] for w, uk, ru in sprint_core.rows(tl)]; ks = set()
    for r in out:
        for v in re.split(r"\s*/\s*", r[0]): ks.add(core(re.sub(r"\s*\(.*?\)", "", v)))
    keep = []
    for r in act["A1"]:
        k = core(r[0])
        if k in ks: continue
        if len(out) < n: out.append(r); ks.add(k)
        else: keep.append(r)
    act["A1"] = keep; act["0"] = out


def de():
    meta = {t["id"]: t for t in json.load(open(os.path.join(W, "data", "meta.json"), encoding="utf-8"))["topics"]}
    act = {k: [] for k in LVS}; pas = {k: [] for k in LVS[1:]}; seen = set()
    zero_k = set()
    for f in sorted(glob.glob(os.path.join(W, "data", "topics", "T*.json"))):
        t = json.load(open(f, encoding="utf-8")); m = meta.get(t["id"], {}); line = str(m.get("line") or t.get("line") or ""); nv = (m.get("niveau") or "C2")[:2]
        for w in t["words"]:
            tr = w.get("tr") or {}
            if w.get("first") != t["id"] or not tr.get("uk") or not tr.get("ru"): continue
            k = w["w"].lower()
            if k in seen: continue
            seen.add(k); ex = w.get("ex") or {}
            row = [w["w"], tr["uk"], tr["ru"], line, TAG.sub("", ex.get("de", "")), ex.get("uk", ""), ex.get("ru", "")]
            lv = w.get("lvl")
            if lv in ("A1", "A2", "B1"): act[lv].append(row)
            elif lv == "Schrift": pas[max("B2", nv)].append(row)
            else: act[max("B2", nv)].append(row)
    zero(act, "de")
    # 18.12: словарь «Чтива» в пассив не берём — автоматический перевод ошибается (zur → «дрова», den → «день»); пассив — только слова курса
    return act, pas


OLD = set("thee thou thy thine ye hath doth art shalt wilt nay aye ere whilst o oh mr mrs ms dr st".split())


def en():
    act = {k: [] for k in LVS}; pas = {k: [] for k in LVS[1:]}; seen = set()
    for f in sorted(glob.glob(os.path.join(W, "data_en", "topics", "T*.json"))):        # готовые темы курса — первыми
        t = json.load(open(f, encoding="utf-8"))
        for w in t["words"]:
            lv = {"A1": "A1", "A2": "A2", "B1": "B1", "B2": "B2", "B2-C1": "B2"}.get(w.get("lvl")); tr = w.get("tr") or {}
            if not lv or w.get("first", t["id"]) != t["id"] or not tr.get("uk") or not tr.get("ru"): continue
            k = core(w["w"])
            if k in seen: continue
            seen.add(k); ex = w.get("ex") or {}
            act[lv].append([w["w"], tr["uk"], tr["ru"], str(t.get("line") or ""), TAG.sub("", ex.get("de", "")), ex.get("uk", ""), ex.get("ru", "")])
    wk = {}
    def wkget(k):
        b = "%03x" % (trH(k) % 1024)
        if b not in wk:
            p = os.path.join(W, "data", "wk", "en", f"w{b}.json"); wk[b] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        return wk[b].get(k) or {}
    for row in json.load(open(os.path.join(W, "data", "read", "en.json"), encoding="utf-8"))["L"]:
        w, lv, ru, uk = row[0], row[1], row[2], row[3]
        if lv not in act or lv == "0" or not ru or not uk or (lv == "A1" and len(w) < 3 and w not in ("go", "do", "be", "me", "my", "up")) or not re.fullmatch(r"[a-z][a-z' -]{1,30}", w) or w in OLD or w in seen or rude(w): continue
        seen.add(w); I = wkget(w); e = ([x for x in I.get("e") or [] if not touchy(*x)] or [[""]])[0]
        act[lv].append([w, uk, ru, str(I.get("t") or ""), e[0] if len(e) > 0 else "", e[2] if len(e) > 2 else "", e[1] if len(e) > 1 else ""])
    zero(act, "en"); seen |= {core(re.sub(r"\s*\(.*?\)", "", v)) for r in act["0"] for v in re.split(r"\s*/\s*", r[0])}
    rows = []
    for f in glob.glob(os.path.join(W, "data", "tr2", "en", "l*.json")):
        for v in json.load(open(f, encoding="utf-8")).values():
            if isinstance(v, list) and len(v) >= 4: rows.append(v)
    rows.sort(key=lambda v: -(v[3] or 0))
    for v in rows:
        w, ru, uk, z = v[0], v[1], v[2], (v[3] or 0) / 10
        if not (2.6 <= z <= 4.2) or not ru or not uk or not re.fullmatch(r"[a-z][a-z']{2,24}", w) or w in seen or w in OLD or rude(w): continue
        seen.add(w); pas["C1" if z >= 3.4 else "C2"].append([w, uk.split(";")[0][:60], ru.split(";")[0][:60], "", "", "", ""])
    return act, pas


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, "*.json")): os.remove(f)
    idx = {}
    for tl, fn in (("de", de), ("en", en)):
        act, pas = fn(); patch(act, tl); idx[tl] = {"a": {}, "p": {}}
        for lv, rows in act.items():
            json.dump({"tl": tl, "lv": lv, "w": rows}, open(os.path.join(OUT, f"{tl}_{lv}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
            idx[tl]["a"][lv] = len(rows)
        for lv, rows in pas.items():
            if not rows: continue
            json.dump({"tl": tl, "lv": lv, "p": 1, "w": rows}, open(os.path.join(OUT, f"{tl}_P{lv}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
            idx[tl]["p"][lv] = len(rows)
        print(tl, "активный", idx[tl]["a"], "· пассивный", idx[tl]["p"])
    json.dump(idx, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
