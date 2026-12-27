#!/usr/bin/env python3
"""750 станций 3D-метро (27.12.2026): из тем, банка примеров и списка записей → welt/t/NNN.json и welt/t/index.json.
Берём только слова, у которых есть запись, перевод на оба языка и предложение, записанное новым голосом. python3 tools/welt/stationen.py СПИСОК_ЗАПИСЕЙ(git ls-tree ветки audio) [--need очередь.json]"""
import json, glob, re, sys, os
from collections import Counter
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); os.chdir(R); sys.path.insert(0, "tools/voice"); from lex import cyrb53, vkey
A = {l.strip()[len("words/audio/de/"):-4] for l in open(sys.argv[1]) if l.startswith("words/audio/de/") and l.strip().endswith(".mp3")}
v5 = set(json.load(open("words/audio/de/v5.json"))) | {"ex/" + h for h in ()}; ix = json.load(open("words/audio/de/index.json")); EX = {"ex/" + h for h in json.load(open("words/audio/de/ex.json"))}
AE = A | EX; ART = re.compile(r"^(der|die|das)\s+", re.I); clean = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()
def said(w):   # запись слова: сама, без артикля — тоже годится
    k = vkey(w); b = ART.sub("", k); return ("ex/" + cyrb53(k)) in AE or ("lex/" + cyrb53(k)) in A or k in ix or b != k and (b in ix or ("lex/" + cyrb53(b)) in A)
heard = lambda s: ("ex/" + cyrb53(vkey(s))) in v5 or vkey(s) in ix
BAD = {clean(l.split("|")[-1].split("\t")[0]) for l in open("tools/ex/bad.txt")} if os.path.exists("tools/ex/bad.txt") else set()
UK = json.load(open("tools/welt/ex_uk.json")) if os.path.exists("tools/welt/ex_uk.json") else {}; NOUK = {}
E = {}
def add(k, s, a, n, u, r, q):
    s0 = clean(s)
    u = u or UK.get(s0, "")
    if r and s0 not in BAD: E.setdefault(k.lower(), {}).setdefault(s0, (a, n, u, r, q))
for f in glob.glob("words/data/exs/de/*.json"):
    for k, v in json.load(open(f)).items():
        for x in v: add(k, x[0], x[1], x[2], x[3], x[4], {"a": 0, "s": 1, "t": 2}.get(x[5], 2))
def gap(s, w):   # форма слова в предложении: само слово или с окончанием
    b = ART.sub("", w); m = re.search(r"(?<!\w)" + re.escape(b) + r"(?!\w)", s) or re.search(r"(?<!\w)" + re.escape(b) + r"(e|en|n|s|es|er|em|t|te|st)?(?!\w)", s, re.I); return (m.start(), m.end() - m.start()) if m else None
for f in glob.glob("words/data/sprint/de_*.json"):
    for w in json.load(open(f))["w"]:
        if w[4]:
            g = gap(clean(w[4]), w[0]); g and add(w[0], w[4], g[0], g[1], w[5], w[6], 1)
NEU = set()      # примеры, написанные для бедных станций (tools/welt/ex_neu.txt)
for l in open("tools/welt/ex_neu.txt"):
    if l[0] != "#" and l.strip():
        w, x, u, r = [y.strip() for y in l.split(" | ")]; s0 = x.replace("*", ""); a = x.find("*"); n = x.find("*", a + 1) - a - 1; add(w, s0, a, n, u, r, 0); NEU.add(s0)
G2 = lambda s: re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", s)
TR = {}      # перевод слова — в той теме, где оно встретилось впервые
for p in glob.glob("words/data/topics/T*.json"):
    for w in json.load(open(p))["words"]:
        x = w.get("tr") or {}
        if x.get("uk") and x.get("ru"):
            for k in ("=" + w["w"], w["w"].lower(), (w.get("k") or "").lower()): TR.setdefault(k, (x, w.get("pos")))
SHOW = {170, 243, 246, 446, 200, 250, 273, 275, 492, 600, 629, 645, 649}; I = []; need = Counter(); C = Counter(); os.makedirs("welt/t", exist_ok=True)
for p in sorted(glob.glob("words/data/topics/T*.json")):
    t = json.load(open(p)); W = []; order = []; cs = (t.get("sets") or {}).get("course") or {}
    pri = {n: i for i, n in enumerate((cs.get("core") or []) + (cs.get("chest") or []))}
    for i, w in enumerate(t["words"]):
        for q in ("ex", "me"):
            x = w.get(q)
            if isinstance(x, dict) and "<u>" in (x.get("de") or ""):
                m = re.search(r"<u>(.*?)</u>", x["de"]); s = clean(x["de"]); a = s.find(clean(m[1]));  a >= 0 and x["de"].count("<u>") == 1 and add(w["w"], x["de"], a, len(clean(m[1])), x.get("uk"), x.get("ru"), -1)
        tr, ps = TR.get("=" + w["w"]) or TR.get(w["w"].lower()) or TR.get((w.get("k") or "").lower()) or ({}, None); u, r = tr.get("uk"), tr.get("ru")
        if not (u and r): continue
        L = {**E.get(w["w"].lower(), {}), **E.get((w.get("k") or "").lower(), {})}; ok = [(q, abs(len(s.split()) - 6), s, a, n, U, R_) for s, (a, n, U, R_, q) in L.items() if heard(s) and 3 <= len(s.split()) <= 11 and "{" not in U + R_ and n > 1 and s.count(s[a:a + n]) == 1 and (a < 2 or s[a - 1] in "„»«" or s[a - 2] in ".!?:–" or " " in ART.sub("", w["w"]) or s[a].isupper() == ART.sub("", w["w"])[0].isupper())]
        if not said(w["w"]): need["слово"] += 1; 
        if not ok or not said(w["w"]): order.append((pri.get(w["n"], 99 + i), w["w"], bool(ok), said(w["w"]), [s for s in L][:1])); continue
        ok.sort(key=lambda x: (not x[5],) + x); q, _, s, a, n, U, R_ = ok[0]; k = w.get("pos") or ps or ("n" if ART.match(w["w"]) else "p" if " " in w["w"] else "v" if re.search(r"(en|ern|eln)$", w["w"]) and w["w"][0].islower() else "a")
        W.append((pri.get(w["n"], 99 + i), not U, [w["w"], G2(u).split(";")[0].strip(), G2(r).split(";")[0].strip(), s, a, n, U, R_, {"phr": "p", "adj": "a", "adv": "a"}.get(k, k[0])]))
    t["id"] in SHOW and print(t["id"], t["name"], len(W), [(o[1], o[3]) for o in sorted(order, key=lambda o: o[0])][:26]); W.sort(key=lambda x: (x[1], x[0])); L = [x[2] for x in W]; ph = [x for x in L if x[8] == "p"][:4]; seen = set(); out = []
    for x in L[:14 - len(ph)] + ph + L:
        if x[0] not in seen and len(out) < 14: seen.add(x[0]); out.append(x); x[6] or NOUK.update({x[3]: x[7]})
    C[len(out)] += 1; json.dump({"id": t["id"], "n": t["name"], "l": t["line"], "lv": t["level"], "w": out}, open(f"welt/t/{t['id']:03d}.json", "w"), ensure_ascii=False, separators=(",", ":")); I.append([t["id"], t["name"], t["line"], t["level"], len(out)])
json.dump(I, open("welt/t/index.json", "w"), ensure_ascii=False, separators=(",", ":")); print(sorted(C.items())); print("меньше 8:", [(x[0], x[4]) for x in I if x[4] < 8])
json.dump(NOUK, open("/tmp/nouk.json", "w"), ensure_ascii=False); print("без украинского перевода:", len(NOUK))
