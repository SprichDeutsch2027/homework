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
    k = vkey(w.replace(" (Pl.)", "")); b = ART.sub("", k); return ("ex/" + cyrb53(k)) in AE or ("lex/" + cyrb53(k)) in A or k in ix or b != k and (b in ix or ("lex/" + cyrb53(b)) in A)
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
for l in [*open("tools/welt/ex_neu.txt"), *open("tools/welt/ex_c1.txt"), *open("tools/welt/ex_b2.txt")]:
    if l[0] != "#" and l.strip():
        w, x, u, r = [y.strip() for y in l.split(" | ")]; s0 = x.replace("*", ""); a = x.find("*"); n = x.find("*", a + 1) - a - 1; add(w, s0, a, n, u, r, 0); NEU.add(s0)
G2 = lambda s: re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", s)
kk = lambda w: (ART.sub("", w).strip()[:1].upper() if ART.match(w) else ART.sub("", w).strip()[:1]) + ART.sub("", w).strip()[1:]   # Arm и arm, Laden и laden — разные слова
TR = {}      # перевод слова — в той теме, где оно встретилось впервые
for p in glob.glob("words/data/topics/T*.json"):
    for w in json.load(open(p))["words"]:
        x = w.get("tr") or {}
        if x.get("uk") and x.get("ru"):
            TR.setdefault("=" + w["w"], (x, w.get("pos"))); TR.setdefault("k" + kk(w["w"]), (x, w.get("pos")))
SHOW = {170, 243, 246, 446, 200, 250, 273, 275, 492, 600, 629, 645, 649}; PL = {}      # слова, которые знает тренажёр (их можно класть в повторение)
for f in sorted(glob.glob("words/data/sprint/de_*.json")):
    d = json.load(open(f))
    for w in d["w"]: PL.setdefault(w[0].lower(), d["lv"])
LV = {"0": 0, "S": 0, "A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5}; FL = {}; ENDS = ("", "e", "en", "n", "er", "es", "s", "em", "t", "te", "st", "et", "ten", "test")
for k, v in PL.items():
    b = ART.sub("", k)
    if " " not in b:
        for z in {b} | ({b[:-2] + e for e in ENDS} | {"ge" + b[:-2] + "t", "ge" + b} if b.endswith("en") and len(b) > 4 else {b + e for e in ENDS}): FL[z] = min(FL.get(z, 9), LV.get(v, 3))
def hard(s, a, n, lv):   # насколько предложение труднее уровня темы: чужие длинные слова и слова выше уровня
    t = s[:a] + " " + s[a + n:]; h = 0
    for x in re.findall(r"[A-Za-zÄÖÜäöüß]+", t):
        if len(x) > 3: d = FL.get(x.lower(), 1 + min(3, len(x) // 4)) - LV.get(lv, 3); h += max(0, d)
    return min(4, h) if LV.get(lv, 3) < 5 else 0
def sinn(u, r, U, R_):   # то ли значение: перевод предложения содержит корень перевода слова (Umzug: «хода», а не «переезд»)
    for a, b in ((u, U), (r, R_)):
        T = re.findall(r"[а-яёіїєґ’']+", (b or "").lower())
        for x in re.findall(r"[а-яёіїєґ’']+", re.sub(r"\([^)]*\)", " ", (a or "").lower())):
            if len(x) < 3 or x in ("для", "что", "щось", "что-то", "кого", "себе", "себя", "бути", "быть"): continue
            k = x[:3] if len(x) < 5 else x[:4] if len(x) < 8 else x[:5]
            if any(y.startswith(k) or len(k) > 3 and k in y for y in T): return True
    return False
FREMD = []; MISS = []; WEG = [[y.strip() for y in l.split(" | ")] for l in open("tools/welt/ex_weg.txt") if l[0] != "#" and " | " in l]; SI = {}
for l in open("tools/welt/sinn.txt"):
    if l[0] != "#" and " | " in l:
        w_, t_, u_, r_ = [y.strip() for y in l.split(" | ")]
        for z in t_.split(","): SI[int(z), w_] = (u_, r_)
UG = Counter(); UM = {"die Maschine": ("машина, верстат", "машина, станок")}
SW = {}      # переводы и уровни из списков тренажёра (B2–C2 в темах часто без своего перевода)
for f in sorted(glob.glob("words/data/sprint/de_*.json")):
    for w in json.load(open(f)).get("w", []): SW.setdefault(w[0], (w[1], w[2]))
rk = lambda w: LV.get(PL.get(w.lower(), "C1"), 5) if PL.get(w.lower()) != "C2" else 6      # трудность слова
WANT = {}      # слова B2–C1, которым нужна запись: очередь озвучки
import subprocess
BK = json.load(open("words/data/bank.json"))["de"]; IM = set(subprocess.check_output(["git", "ls-files", "words/img"], text=True).split("\n")) | set(glob.glob("words/img/bank/de/*"))      # рисунки могут быть не выгружены на диск
sys.path.insert(0, "tools"); import pic_bank as PB; sys.path.insert(0, "tools/welt"); import kompo
def pic(w, u, r):     # картинка базы — только если совпало значение (начало перевода)
    k = ART.sub("", w).lower()
    for o in BK.get(k, []) + BK.get(w.lower(), []) + BK.get(PB.key(w), []):      # ключ базы — без sich и артикля
        if o["s"] == "chalk": continue      # детские рисунки мелом — другой стиль
        t = (u + " " + r).lower().replace("’", "").replace("'", "")
        if any(z and z in t for z in o.get("t", [])) and "words/" + o["i"] in IM: return o["i"]
    return ""
Z2 = {}; O2 = []      # sinn2.txt: значение слова именно на этой станции; пока примера нет в записях — слово без примера, но не с чужим
for l in open("tools/welt/sinn2.txt"):
    if l[0] != "#" and l.strip():
        z = [x.strip() for x in l.split("|")]; Z2[int(z[0]), z[1]] = z[2:] + [""] * (8 - len(z))
def S2(i, out):
    for x in out:
        z = Z2.get((i, x[0]))
        if not z: continue
        u, r, s, su, sr, pc = z[:6]; x[1] = u or x[1]; x[2] = r or x[2]; a = s.index("*"); c = s.replace("*", ""); n = s.index("*", a + 1) - a - 1; O2.append((i, x[0], heard(c)))
        if heard(c): x[3:8] = [c, a, n, su, sr]
        elif u or pc and pc != "~": x[3:8] = [x[0], 0, len(x[0]), x[1], x[2]]      # прежний пример — про другое значение
        if pc and pc != "!": x[10] = "" if pc in "-~" else pc
I = []; ALLW = set(); need = Counter(); C = Counter(); os.makedirs("welt/t", exist_ok=True)
for p in sorted(glob.glob("words/data/topics/T*.json")):
    t = json.load(open(p)); W = []; SOLO = []; US = set(); order = []; cs = (t.get("sets") or {}).get("course") or {}
    pri = {n: i for i, n in enumerate((cs.get("core") or []) + (cs.get("chest") or []))}
    for i, w in enumerate(t["words"]):
        for q in ("ex", "me"):
            x = w.get(q)
            if isinstance(x, dict) and "<u>" in (x.get("de") or ""):
                m = re.search(r"<u>(.*?)</u>", x["de"]); s = clean(x["de"]); a = s.find(clean(m[1]));  a >= 0 and x["de"].count("<u>") == 1 and add(w["w"], x["de"], a, len(clean(m[1])), x.get("uk"), x.get("ru"), -1)
        tr, ps = TR.get("=" + w["w"]) or TR.get("k" + kk(w["w"])) or ({}, None); u, r = SI.get((t["id"], w["w"])) or UM.get(w["w"]) or (tr.get("uk") and tr.get("ru") and (tr["uk"], tr["ru"])) or SW.get(w["w"]) or (None, None); H = t["level"] in ("B2", "C1") and rk(w["w"]) >= 4 
        if not (u and r) or u == "-": continue
        if said(w["w"]) and len(w["w"]) <= 40: kd = w.get("pos") or ps; SOLO.append([pri.get(w["n"], 99 + i), [w["w"], G2(u).split(";")[0].strip(), G2(r).split(";")[0].strip(), w["w"], 0, len(w["w"]), G2(u).split(";")[0].strip(), G2(r).split(";")[0].strip(), ("p" if " " in ART.sub("", re.sub(r"^sich ", "", w["w"])) else {"phr": "p", "adj": "a", "adv": "a"}.get(kd or ("n" if ART.match(w["w"]) else "v" if re.search(r"(en|ern|eln)$", w["w"]) and w["w"][0].islower() else "a"), (kd or "n")[0])), PL.get(w["w"].lower(), "")]])
        L = {**E.get(w["w"].lower(), {}), **E.get((w.get("k") or "").lower(), {})}; ok = [(q, abs(len(s.split()) - 6), s, a, n, U, R_) for s, (a, n, U, R_, q) in L.items() if heard(s) and not any(z[0] == w["w"] and s.startswith(z[1]) for z in WEG) and 3 <= len(s.split()) <= 11 and "{" not in U + R_ and n > 1 and s.count(s[a:a + n]) == 1 and (a < 2 or s[a - 1] in "„»«" or s[a - 2] in ".!?:–" or " " in ART.sub("", w["w"]) or s[a].isupper() == ART.sub("", w["w"])[0].isupper())]
        if not said(w["w"]): need["слово"] += 1; 
        if H and not said(w["w"]) and u and r: WANT.setdefault(t["id"], []).append(w["w"])
        if not ok and H and said(w["w"]) and len(w["w"]) <= 34:      # трудное слово без записанного предложения: на станции его слышат и переводят
            v = ART.sub("", w["w"]); W.append((pri.get(w["n"], 99 + i) + 20, False, [w["w"], G2(u).split(";")[0].strip(), G2(r).split(";")[0].strip(), w["w"], 0, len(w["w"]), G2(u).split(";")[0].strip(), G2(r).split(";")[0].strip(), "p" if " " in v else {"phr": "p", "adj": "a", "adv": "a"}.get(w.get("pos") or "n", (w.get("pos") or "n")[0]), PL.get(w["w"].lower(), "")], True)); continue
        if not ok or not said(w["w"]): order.append((pri.get(w["n"], 99 + i), w["w"], bool(ok), said(w["w"]), [s for s in L][:1])); continue
        ok.sort(key=lambda x: (not x[5], not sinn(u, r, x[5], x[6]), hard(x[2], x[3], x[4], t["level"]) + (x[0] > 0) + min(4, UG[x[2]])) + x); q, _, s, a, n, U, R_ = next((x for x in ok if x[2] not in US), ok[0]); US.add(s); k = w.get("pos") or ps or ("n" if ART.match(w["w"]) else "p" if " " in w["w"] else "v" if re.search(r"(en|ern|eln)$", w["w"]) and w["w"][0].islower() else "a")
        sm = sinn(u, r, U, R_)
        if not sm and (t["id"], w["w"]) in SI: order.append((0, w["w"] + " НЕТ ПРИМЕРА", 0, 1, [])); MISS.append((t["id"], w["w"], u)); continue
        sm or FREMD.append((t["id"], t["name"], w["w"], u, s, R_)); W.append((pri.get(w["n"], 99 + i) + (0 if sm else 12), not U, [w["w"], G2(u).split(";")[0].strip(), G2(r).split(";")[0].strip(), s, a, n, U, R_, {"phr": "p", "adj": "a", "adv": "a"}.get(k, k[0]), PL.get(w["w"].lower(), "")], sm))
    t["id"] in SHOW and print(t["id"], t["name"], len(W), [(o[1], o[3]) for o in sorted(order, key=lambda o: o[0])][:26]); W.sort(key=lambda x: (x[1], x[0])); t["level"] in ("B2", "C1") and W.sort(key=lambda x: (0 if rk(x[2][0]) >= 4 else 1 if rk(x[2][0]) == 3 else 2 if rk(x[2][0]) == 2 else 3, x[1], x[0])); GW = [x for x in W if x[3]]; L = [x[2] for x in GW] + [x[2] for x in W if not x[3]][:max(0, 8 - len(GW))]; t["level"] in ("B2", "C1") and (L := [x for x in L if rk(x[0]) >= 3] + [x for x in L if rk(x[0]) < 3][:max(2, 8 - sum(rk(x[0]) >= 3 for x in L))]); ph = [x for x in L if x[8] == "p"][:4]; seen = set(); out = []
    for x in L[:14 - len(ph)] + ph + L:      # одно предложение — одно слово: два слова с одной фразой рядом не ставим
        if x[0] not in seen and len(out) < 14 and x[3] not in {y[3] for y in out}: seen.add(x[0]); out.append(x); UG[x[3]] += 1; x[6] or NOUK.update({x[3]: x[7]})
    # остальные слова темы: сначала с предложением в нужном значении, потом «соло»; в каждой восьмёрке поровну тех и других, пока хватает
    sB = {y[3] for y in out}; A2 = []; B2_ = []
    for _, _, x, sm in sorted(W, key=lambda x: x[0]):
        if x[0] not in seen and sm and x[3] != x[0] and x[3] not in sB and UG[x[3]] < 6: seen.add(x[0]); sB.add(x[3]); A2.append(x); UG[x[3]] += 1; x[6] or NOUK.update({x[3]: x[7]})
    for _, x in sorted(SOLO, key=lambda x: x[0]):
        if x[0] not in seen: seen.add(x[0]); B2_.append(x)
    rt = len(A2) / max(1, len(A2) + len(B2_)); ac = 0.0
    while A2 or B2_:
        ac += rt; ta = A2 and (ac >= 1 or not B2_); out.append((A2 if ta else B2_).pop(0)); ac -= 1 if ta else 0
    PC = [x.append(pic(x[0], x[1], x[2])) for x in out]; S2(t["id"], out); [x.__setitem__(0, x[0].replace(" (Pl.)", "")) or x[3].endswith(" (Pl.)") and (x.__setitem__(3, x[0]) or x.__setitem__(5, len(x[0]))) for x in out if "(Pl.)" in x[0]]; KP = [x.append([z[0], z[1], z[4]]) for x in out for z in [kompo.split(x[0])] if z]; C[len(out)] += 1; ALLW.update(x[0] for x in out); json.dump({"id": t["id"], "n": t["name"], "l": t["line"], "lv": t["level"], "w": out}, open(f"welt/t/{t['id']:03d}.json", "w"), ensure_ascii=False, separators=(",", ":")); I.append([t["id"], t["name"], t["line"], t["level"], len(out)])
json.dump({"n": len(ALLW)}, open("welt/t/n.json", "w")); json.dump(I, open("welt/t/index.json", "w"), ensure_ascii=False, separators=(",", ":")); print(sorted(C.items())); print("меньше 8:", [(x[0], x[4]) for x in I if x[4] < 8])
json.dump(NOUK, open("/tmp/nouk.json", "w"), ensure_ascii=False); print("без украинского перевода:", len(NOUK))
json.dump(FREMD, open("/tmp/fremd.json", "w"), ensure_ascii=False); print("другое значение или вольный перевод:", len(FREMD))
print("нет примера в нужном значении:", MISS)
json.dump(WANT, open("/tmp/want.json", "w"), ensure_ascii=False)
print("уточнено значений:", len(O2), "с записью", sum(o[2] for o in O2), "нет на станции:", [k for k in Z2 if not any(o[:2] == k for o in O2)])
json.dump([[i, w, z[2].replace("*", ""), z[3], z[4]] for (i, w), z in Z2.items() if not heard(z[2].replace("*", ""))], open("/tmp/want2.json", "w"), ensure_ascii=False)
