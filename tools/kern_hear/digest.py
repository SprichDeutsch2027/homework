#!/usr/bin/env python3
"""Sprich-Kern · вечерняя сводка дня для разбора (15.12.2026). Только stdlib (Python 3.8+).

python3 digest.py [папка kern]  → reports/<день>/digest.json для каждого дня, где есть новые фразы (после прошлого разбора),
печатает короткий итог. python3 digest.py [папка] --done — разбор закончен: эти фразы помечаются разобранными (не пройдёт — завтра возьмутся снова). Сводка — сжатая (страховка лимитов вечернего разбора): по ученику не больше 30 ошибок по ключу,
25 фраз свободной речи, 20 запинок, 30 «неуверенных» слов. Поправки преподавателя (fixes.jsonl) заменяют услышанное.
Известные закономерности (model/patterns.json — их дописывает вечерний разбор) сразу подписывают ошибки гранями грамматики.
v7 (15.12): если фразу уже переслушал ночной проход «слуха» (data/<день>/<ученик>.night) и метка надёжна (kernlib.decide, ≥ 0.75), берётся она:
обрывки одной фразы — одной склейкой, русская / украинская вставка — с пометкой [рус./укр.]. По ученику — "hear": сколько исправлено ночью, склеено, на рус./укр.
"""
import datetime, difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try: import kernlib as KL
except Exception: KL = None
from collections import Counter, defaultdict

K = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else os.path.dirname(os.path.abspath(__file__)) + "/..")
if not os.path.isdir(os.path.join(K, "data")) and os.path.isdir(os.path.join(K, "kern", "data")): K = os.path.join(K, "kern")
DATA, REP, MODEL = (os.path.join(K, d) for d in ("data", "reports", "model"))
os.makedirs(REP, exist_ok=True); os.makedirs(MODEL, exist_ok=True)
CAP = {"bad": 30, "free": 25, "hes": 20, "low": 30}
FILL = re.compile(r"^(äh+m*|ähm+|öhm|ehm+|hm+|mhm|uh+m*|um+|er+m*|erm)$", re.I)

def jl(path):
    out = []
    try:
        for line in open(path, encoding="utf-8"):
            try: out.append(json.loads(line))
            except Exception: pass
    except FileNotFoundError: pass
    return out
def side(name):
    d = {}
    for o in jl(os.path.join(K, name)):
        if o.get("id"): d[o["id"]] = {**d.get(o["id"], {}), **o}
    return d
def norm(w): return re.sub(r"[^\wäöüßÄÖÜ'-]", "", str(w).lower()).replace("’", "'")
def words(s): return [x for x in (norm(w) for w in str(s).split()) if x and not FILL.match(x)]
def ops(said, key):
    a, b = words(said), words(key); R = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag != "equal": R.append([tag, " ".join(a[i1:i2]), " ".join(b[j1:j2])])
    return R
def best_key(said, keys):
    ks = [k for k in keys or [] if k]
    if not ks: return ""
    return max(ks, key=lambda k: difflib.SequenceMatcher(a=words(said), b=words(re.sub(r"\([^)]*\)", " ", k))).ratio())

state_p = os.path.join(REP, "state.json")
state = json.load(open(state_p)) if os.path.isfile(state_p) else {"mark": {}}
state.setdefault("mark", {}); state.setdefault("pending", {})
if "--done" in sys.argv:                 # вечерний разбор закончен (отчёт и письмо записаны) — эти фразы больше не берём
    state["mark"].update(state.pop("pending", {})); state["pending"] = {}
    json.dump(state, open(state_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("отмечено:", ", ".join(sorted(state["mark"]))); sys.exit(0)
pats = json.load(open(os.path.join(MODEL, "patterns.json"))) if os.path.isfile(os.path.join(MODEL, "patterns.json")) else []
def label(l, op):
    for p in pats:
        if p.get("l") in (None, l) and norm(p.get("wrong", "")) == norm(op[1]) and norm(p.get("right", "")) == norm(op[2]): return p.get("facet", "")
    return ""

V_, FX = side("verdicts.jsonl"), side("fixes.jsonl")
days = sorted(d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)) if os.path.isdir(DATA) else []
made = []
for day in days:
    mark = state["mark"].get(day, "")
    recs = []
    for fn in sorted(os.listdir(os.path.join(DATA, day))):
        if fn.endswith(".jsonl"): recs += [r for r in jl(os.path.join(DATA, day, fn)) if r.get("t", "") > mark]
    if not recs: continue
    recs.sort(key=lambda r: r["t"])
    S = defaultdict(lambda: {"n": 0, "sec": 0.0, "v": Counter(), "bad": [], "free": [], "hes": [], "low": Counter(), "lowx": {}, "fill": 0, "reps": 0, "wps": [],
                             "asr": [], "conf": 0, "ops": Counter(), "ex": Counter(), "les": set(), "nfix": 0, "merged": 0, "l1": 0, "nchk": 0})
    NI = KL.night_all(K, {day}) if KL else {}
    for r in recs:
        s = S[r.get("stu") or "?"]; s["n"] += 1; s["sec"] += r.get("dur", 0); c = r.get("ctx", {}); f = r.get("f", {})
        v = (V_.get(r["id"]) or {}).get("v") or "none"; fx = FX.get(r["id"]); said = r.get("text", "")
        n = NI.get(r["id"])
        if n and not n.get("skip"):
            if n.get("id") != r["id"]: s["merged"] += 1; continue      # обрывок — вошёл в склейку первой фразы
            s["nchk"] += len(n.get("ids") or [1])
            if len(n.get("ids") or []) > 1 and n.get("day"): said = n["day"]          # склейка: весь текст обрывков, как их услышал урок
            if not fx:
                how, conf, lab = KL.decide(n, None)
                if how == "lang": said = "[рус./укр.] " + lab; s["l1"] += 1
                elif how in ("night", "rd", "agree", "kept") and conf >= 0.75 and lab:
                    if KL.words(lab) != KL.words(said): s["nfix"] += 1
                    said = lab
        if fx and fx.get("actual") and not fx.get("ok"):
            s["asr"].append([said, fx["actual"]]); said = fx["actual"]
        elif fx and fx.get("ok"): s["conf"] += 1
        s["v"][v] += 1
        if c.get("ex"): s["ex"][c["ex"]] += 1
        if c.get("les"): s["les"].add(c["les"])
        if f.get("wps"): s["wps"].append(f["wps"])
        s["fill"] += len(f.get("fillers", [])); s["reps"] += len(f.get("reps", []))
        if c.get("key") and v in ("bad", "none") or (fx and fx.get("actual") and c.get("key")):
            k = best_key(said, c["key"]); O = ops(said, k)
            if O and len(s["bad"]) < CAP["bad"]:
                O = [o + [label(r.get("l"), o)] for o in O]
                s["bad"].append({"said": said, "key": k, "ex": c.get("ex"), "it": c.get("items"), "les": c.get("les"), "ops": O, "id": r["id"]})
                for o in O: s["ops"][(o[0], o[1], o[2])] += 1
        elif v == "free" or not c.get("key"):
            if len(words(said)) >= 3 and len(s["free"]) < CAP["free"]:
                s["free"].append({"said": said, "ex": c.get("ex"), "task": (c.get("task") or "")[:120], "id": r["id"]})
        W = r.get("words", [])
        for i, gap in f.get("pauses", []):
            if len(s["hes"]) < CAP["hes"] and 0 < i < len(W):
                s["hes"].append({"before": W[i - 1][0], "after": W[i][0], "pause": gap, "said": said[:160], "ex": c.get("ex")})
        for i in f.get("low", []):
            if i < len(W):
                w = norm(W[i][0]); s["low"][w] += 1
                s["lowx"].setdefault(w, {"w": W[i][0], "p": W[i][3], "said": said[:120]})
    out = {"day": day, "made": datetime.datetime.now().isoformat(timespec="seconds"), "students": {}}
    for stu, s in S.items():
        out["students"][stu] = {
            "phrases": s["n"], "speak_min": round(s["sec"] / 60, 1), "wps": round(sum(s["wps"]) / len(s["wps"]), 2) if s["wps"] else 0,
            "verdicts": dict(s["v"]), "lessons": sorted(s["les"]), "exercises": dict(s["ex"].most_common(12)), "fillers": s["fill"], "repeats": s["reps"],
            "top_ops": [{"op": k[0], "said": k[1], "key": k[2], "n": n, "facet": label(None, list(k))} for k, n in s["ops"].most_common(15)],
            "key_errors": s["bad"], "free_speech": s["free"], "hesitations": s["hes"],
            "unsure_words": [{**s["lowx"][w], "n": n} for w, n in s["low"].most_common(CAP["low"])],
            "teacher_fixes": {"heard_vs_actual": s["asr"][:20], "confirmed": s["conf"]},
            "hear": {"night_checked": s["nchk"], "night_fixed": s["nfix"], "merged_fragments": s["merged"], "l1_phrases": s["l1"]}}
    d = os.path.join(REP, day); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, "digest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    state["pending"][day] = recs[-1]["t"]; made.append(day)
    print(f"{day}: " + "; ".join(f"{k} — {v['phrases']} фраз, {v['speak_min']} мин, ошибок по ключу {len(v['key_errors'])}" for k, v in out["students"].items()))
json.dump(state, open(state_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("сводки:", ", ".join(made) if made else "новых фраз нет")
