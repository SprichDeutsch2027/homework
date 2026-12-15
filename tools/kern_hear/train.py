#!/usr/bin/env python3
"""Sprich-Kern · обучение «слуха» на поправках преподавателя и дневнике (15.12.2026). Только stdlib.

python3 train.py [папка kern] → model/hear_model.json (его берёт видеоурок: hear.js → /model) и печатает, что выучено.
Из поправок «на самом деле сказал …» (fixes.jsonl):
  • ученик сказал ВЕРНО (как в ключе), а Whisper записал иначе — пара «слышит → на самом деле» (asr): сайт исправляет запись и засчитывает ответ;
    общая для языка — когда та же пара подтверждена хотя бы 2 раза, у этого ученика — сразу;
  • ученик сказал С ОШИБКОЙ, а Whisper «причесал» её до правильного — слово попадает в «подозрительные» (sus) этого ученика:
    если оно же снова прозвучит неуверенно, сайт не засчитает ответ сам (только запишет).
Профиль ученика (prof) — за 30 дней: фраз, минут речи, доля верных, частые ошибки (по сводкам), слова с запинкой и неуверенные (произношение).
Закономерности ошибок учащихся (patterns.json) дописывает вечерний разбор Claude — здесь они только переносятся в модель (счётчики).
"""
import datetime, difflib, json, os, re, sys
from collections import Counter, defaultdict
K = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)) + "/..")
if not os.path.isdir(os.path.join(K, "data")) and os.path.isdir(os.path.join(K, "kern", "data")): K = os.path.join(K, "kern")
DATA, REP, MODEL = (os.path.join(K, d) for d in ("data", "reports", "model")); os.makedirs(MODEL, exist_ok=True)
def jl(p):
    out = []
    try:
        for line in open(p, encoding="utf-8"):
            try: out.append(json.loads(line))
            except Exception: pass
    except FileNotFoundError: pass
    return out
def norm(w): return re.sub(r"[^\wäöüßÄÖÜ'-]", "", str(w).lower())
def words(s): return [x for x in (norm(w) for w in str(s).split()) if x]
FX = {}
for o in jl(os.path.join(K, "fixes.jsonl")): FX[o["id"]] = {**FX.get(o["id"], {}), **o}
REC = {}
for day in sorted(os.listdir(DATA)) if os.path.isdir(DATA) else []:
    for fn in os.listdir(os.path.join(DATA, day)):
        if fn.endswith(".jsonl"):
            for r in jl(os.path.join(DATA, day, fn)): REC[r["id"]] = r
asr_all, asr_stu, sus = Counter(), defaultdict(Counter), defaultdict(Counter)
for i, f in FX.items():
    r = REC.get(i)
    if not r or not f.get("actual") or f.get("ok"): continue
    heard, actual, keys, l, stu = words(r.get("text", "")), words(f["actual"]), r.get("ctx", {}).get("key") or [], r.get("l", "de"), r.get("stu", "")
    if not keys: continue                                     # без ключа не понять, кто ошибся — ученик или «слух»
    kw = [words(re.sub(r"\([^)]*\)", " ", k)) for k in keys]
    correct = any(actual == k for k in kw) or any(" ".join(actual) in " ".join(k) for k in kw if k)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=heard, b=actual, autojunk=False).get_opcodes():
        if tag != "replace" or i2 - i1 > 3 or j2 - j1 > 3: continue
        h, a = " ".join(heard[i1:i2]), " ".join(actual[j1:j2])
        if correct: asr_all[(l, h, a)] += 1; asr_stu[stu][(h, a)] += 1
        else: sus[stu][h] += 1
M = {"v": 1, "updated": datetime.datetime.now().isoformat(timespec="seconds"), "asr": defaultdict(list), "stu": {}}
for (l, h, a), n in asr_all.items():
    if n >= 2: M["asr"][l].append([h, a, n])
lim = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
P = defaultdict(lambda: {"phrases": 0, "sec": 0.0, "ok": 0, "keyed": 0, "ops": Counter(), "hes": Counter(), "low": Counter(), "days": set()})
for day in sorted(os.listdir(REP)) if os.path.isdir(REP) else []:
    if day < lim or not os.path.isfile(os.path.join(REP, day, "digest.json")): continue
    D = json.load(open(os.path.join(REP, day, "digest.json"), encoding="utf-8"))
    for stu, s in D.get("students", {}).items():
        p = P[stu]; p["days"].add(day); p["phrases"] += s["phrases"]; p["sec"] += s["speak_min"] * 60
        v = s.get("verdicts", {}); p["ok"] += v.get("ok", 0); p["keyed"] += v.get("ok", 0) + v.get("bad", 0)
        for o in s.get("top_ops", []): p["ops"][f"{o['said'] or '∅'} → {o['key'] or '∅'}" + (f" [{o['facet']}]" if o.get("facet") else "")] += o["n"]
        for h in s.get("hesitations", []): p["hes"][norm(h["after"])] += 1
        for u in s.get("unsure_words", []): p["low"][norm(u["w"])] += u["n"]
for stu in set(P) | set(asr_stu) | set(sus):
    p = P[stu]
    M["stu"][stu] = {"asr": [[h, a, n] for (h, a), n in asr_stu[stu].most_common(40)], "sus": [h for h, n in sus[stu].most_common(40)],
                     "prof": {"days": len(p["days"]), "phrases": p["phrases"], "speak_min": round(p["sec"] / 60), "ok_rate": round(p["ok"] / p["keyed"], 2) if p["keyed"] else None,
                              "top_errors": [k for k, n in p["ops"].most_common(12)], "hesitate_on": [k for k, n in p["hes"].most_common(10)], "unsure": [k for k, n in p["low"].most_common(12)]}}
pp = os.path.join(MODEL, "patterns.json")
M["patterns"] = len(json.load(open(pp, encoding="utf-8"))) if os.path.isfile(pp) else 0
M["asr"] = dict(M["asr"])
json.dump(M, open(os.path.join(MODEL, "hear_model.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"модель: поправок слуха общих {sum(len(v) for v in M['asr'].values())}, по ученикам {sum(len(s['asr']) for s in M['stu'].values())}, "
      f"подозрительных слов {sum(len(s['sus']) for s in M['stu'].values())}, профилей {len(M['stu'])}, закономерностей {M['patterns']}")
