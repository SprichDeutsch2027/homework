#!/usr/bin/env python3
"""Sprich-Kern · обучение «слуха» на поправках преподавателя и дневнике (15.12.2026). Только stdlib.

python3 train.py [папка kern] → model/hear_model.json (его берёт видеоурок: hear.js → /model) и печатает, что выучено.
Из поправок «на самом деле сказал …» (fixes.jsonl):
  • ученик сказал ВЕРНО (как в ключе), а Whisper записал иначе — пара «слышит → на самом деле» (asr): сайт исправляет запись и засчитывает ответ;
    общая для языка — когда та же пара подтверждена хотя бы 2 раза, у этого ученика — сразу;
  • ученик сказал С ОШИБКОЙ, а Whisper «причесал» её до правильного — слово попадает в «подозрительные» (sus) этого ученика:
    если оно же снова прозвучит неуверенно, сайт не засчитает ответ сам (только запишет).
Поправки 📖 (rd) — 📖 у ученика слушает распознаванием браузера; что он расслышал, пишется рядом (data/<день>/<ученик>.rdlog, при включённом 🧠).
  Та же фраза у Whisper (или ваша поправка): где браузер записал иначе, а Whisper / вы — слово из ключа, получается пара «браузер слышит → сказано»;
  у ученика — с 2 раз, общая — с 3 раз (ваша поправка считается за 2). Слова, в которых ученик сам ошибается (sus), не трогаются.
  Точность 📖 (prof.rd_acc) — доля слов, в которых браузер совпал с Whisper / вами.
Подсказки 💭 (data/<день>/<ученик>.hint: показано / ученик потом сказал сам): hints[задание] — слова, которые ученики сказали после подсказки
  (их модель и сайт потом предлагают охотнее), hint_good — такие слова по всем заданиям, hint_stat — доля сказанного по источникам
  (модель, сайт, вместе) за 7 дней и по дням: так видно, учится ли модель.
Профиль ученика (prof) — за 30 дней: фраз, минут речи, доля верных, частые ошибки (по сводкам), слова с запинкой и неуверенные (произношение).
Закономерности ошибок учащихся (patterns.json) дописывает вечерний разбор Claude — здесь они только переносятся в модель (счётчики).
v7 (15.12) — «слух» учится сам, без ручных поправок:
  • поправки преподавателя к свободной речи (без ключа) тоже дают пары «слышит → на самом деле» (раньше пропадали);
  • автоматические пары из ночного переслуха (data/<день>/<ученик>.night, kernlib.decide): урок услышал X, ночная модель (и 📖 браузер) — Y,
    при уверенности ≥ 0.75; грамматика ученика (артикли, окончания) не трогается. У ученика — с 2 раз, общая — с 3 раз и минимум в 2 дня;
  • end_ms — сколько ждать тишины, прежде чем считать фразу законченной: у тех, чьи фразы урок часто режет на обрывки (склейки ночи), — дольше;
  • hear_stat — как «слух» слышит по дням: уверенность слов, доля исправленного ночью, склейки, фразы на русском / украинском, дообучение (ft).
"""
import datetime, difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try: import kernlib as KL
except Exception: KL = None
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
free_all, free_stu = Counter(), defaultdict(Counter)          # v7: поправки к свободной речи — ослышки, но в обычных словах: в силу только с повтора
for i, f in FX.items():
    r = REC.get(i)
    if not r or not f.get("actual") or f.get("ok"): continue
    heard, actual, keys, l, stu = words(r.get("text", "")), words(f["actual"]), r.get("ctx", {}).get("key") or [], r.get("l", "de"), r.get("stu", "")
    kw = [words(re.sub(r"\([^)]*\)", " ", k)) for k in keys]
    correct = not keys or any(actual == k for k in kw) or any(" ".join(actual) in " ".join(k) for k in kw if k)   # v7: без ключа поправка — чистая ослышка «слуха»
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=heard, b=actual, autojunk=False).get_opcodes():
        if tag != "replace" or i2 - i1 > 3 or j2 - j1 > 3: continue
        h, a = " ".join(heard[i1:i2]), " ".join(actual[j1:j2])
        if not keys: free_all[(l, h, a)] += 1; free_stu[stu][(h, a)] += 1
        elif correct: asr_all[(l, h, a)] += 1; asr_stu[stu][(h, a)] += 1
        else: sus[stu][h] += 1
# ---- v7: автоматические поправки из ночного переслуха (без преподавателя) ----
auto_all, auto_stu, auto_days = Counter(), defaultdict(Counter), defaultdict(set)
HS7 = defaultdict(lambda: {"n": 0, "pd": 0.0, "pn": 0.0, "fixed": 0, "agree": 0, "disagree": 0, "merged": 0, "l1": 0, "lab": 0, "pr": 0})
SEG = defaultdict(lambda: [0, 0])                             # ученик → [склеек, фраз] за 30 дней
NI = KL.night_all(K) if KL else {}
lim30 = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
for gid, n in {o["id"]: o for o in NI.values() if o.get("id")}.items():
    if n.get("skip"): continue
    day, stu, l = n.get("dayd") or gid[:10], n.get("stu", ""), n.get("l", "de")
    how, conf, text = KL.decide(n, FX.get(gid) if len(n.get("ids") or [gid]) == 1 else None)
    h = HS7[day]; k = len(n.get("ids") or [gid]); h["n"] += k; h["pd"] += KL.mean_p(n.get("dw")) * k; h["pn"] += KL.mean_p(n.get("nw")) * k
    h["merged"] += k > 1; h["l1"] += how == "lang"; h["agree"] += how == "agree"; h["disagree"] += how == "disagree"; h["pr"] += 1 if n.get("pw") else 0
    if conf >= 0.75 and how not in ("disagree", "skip", "none", "lang"): h["lab"] += 1
    if day >= lim30: SEG[stu][0] += k > 1; SEG[stu][1] += k
    if how not in ("night", "rd") or conf < 0.75: continue
    h["fixed"] += 1
    a, b = words(n.get("day", "")), words(text)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag != "replace" or i2 - i1 > 3 or j2 - j1 > 3: continue
        hh, aa = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        if hh == aa or KL.gramish(a[i1:i2], b[j1:j2]) or any(x in sus[stu] for x in b[j1:j2]): continue
        auto_all[(l, hh, aa)] += 1; auto_stu[stu][(hh, aa)] += 1; auto_days[(l, hh, aa)].add(day)
# ---- поправки 📖: браузер ученика ↔ Whisper (или поправка преподавателя) по той же фразе ----
RDL = defaultdict(list)
for day in sorted(os.listdir(DATA)) if os.path.isdir(DATA) else []:
    for fn in os.listdir(os.path.join(DATA, day)):
        if fn.endswith(".rdlog"):
            for o in jl(os.path.join(DATA, day, fn)): RDL[o.get("stu", "")].append(o)
rd_stu, rd_all, rd_acc = defaultdict(Counter), Counter(), defaultdict(lambda: [0, 0])
GRAM = set("der die das den dem des ein eine einen einem einer eines kein keine keinen keinem keiner mein meine meinen meinem meiner sein seine seinen seinem seiner ihr ihre ihren ihrem ihrer".split())
def rdn(w): return norm(w).replace("ß", "ss")
for i, r in REC.items():
    c = r.get("ctx", {}); t0, t1, stu = c.get("t0"), c.get("t1"), r.get("stu", "")
    if not t0 or not t1 or stu not in RDL: continue
    br = [o for o in RDL[stu] if t0 - 1500 <= o.get("at", 0) <= t1 + 5000]
    if not br: continue
    f = FX.get(i, {}); ref = f.get("actual") if f.get("actual") and not f.get("ok") else r.get("text", ""); w8 = 2 if f.get("actual") or f.get("ok") else 1
    hb = [rdn(w) for w in " ".join(o["text"] for o in sorted(br, key=lambda o: o["at"])).split() if rdn(w)]
    ha = [rdn(w) for w in str(ref).split() if rdn(w)]
    if not hb or not ha: continue
    kw = {rdn(w) for k in (c.get("key") or []) for w in re.sub(r"\([^)]*\)", " ", k).split()}
    sm = difflib.SequenceMatcher(a=hb, b=ha, autojunk=False)
    if sm.ratio() < 0.4: continue                             # не та фраза
    same = sum(b - a for tag, a, b, _, _ in sm.get_opcodes() if tag == "equal"); rd_acc[stu][0] += same; rd_acc[stu][1] += max(len(ha), 1)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "replace" or i2 - i1 > 3 or j2 - j1 > 3: continue
        h, a = " ".join(hb[i1:i2]), " ".join(ha[j1:j2])
        if h == a or (w8 == 1 and not all(x in kw for x in ha[j1:j2])): continue     # без вашей поправки — только если Whisper услышал слово из ключа
        if any(x in sus[stu] for x in ha[j1:j2]): continue
        if w8 == 1 and (set(hb[i1:i2]) <= GRAM or (i2 - i1 == 1 and j2 - j1 == 1 and min(len(h), len(a)) >= 5 and h[:-2] == a[:-2])): continue   # артикль / окончание — это грамматика ученика, не «слух»: только с вашей поправкой
        rd_stu[stu][(h, a)] += w8; rd_all[(h, a)] += w8
# ---- подсказки 💭 ----
HS, HT, HG = defaultdict(lambda: defaultdict(lambda: [0, 0])), defaultdict(lambda: defaultdict(lambda: [0, 0])), defaultdict(lambda: [0, 0])
lim7 = (datetime.date.today() - datetime.timedelta(days=7)).isoformat(); lim14 = (datetime.date.today() - datetime.timedelta(days=14)).isoformat()
for day in sorted(os.listdir(DATA)) if os.path.isdir(DATA) else []:
    for fn in os.listdir(os.path.join(DATA, day)):
        if not fn.endswith(".hint"): continue
        for o in jl(os.path.join(DATA, day, fn)):
            w, ev, src, task = str(o.get("w", "")).strip(), o.get("ev"), o.get("s", "k"), o.get("task", "")
            if not w: continue
            i = 1 if ev == "hit" else 0
            if day >= lim14: HS[day][src][i] += 1
            HT[task][w][i] += 1; HG[w.lower()][i] += 1
def rate(a): return round(a[1] / a[0], 2) if a[0] else None
M_hints = {t: [w for w, a in sorted(W.items(), key=lambda x: (-x[1][1], -rate(x[1]) if x[1][0] else 0)) if a[1] >= 1][:10] for t, W in HT.items()}
M_hints = {t: L for t, L in M_hints.items() if L}
M_good = [w for w, a in sorted(HG.items(), key=lambda x: -x[1][1]) if a[1] >= 2 and a[1] / max(a[0], 1) >= .25][:40]
s7 = {k: [0, 0] for k in ("ai", "k", "both")}
for day, D in HS.items():
    if day >= lim7:
        for k, a in D.items(): s7.setdefault(k, [0, 0]); s7[k][0] += a[0]; s7[k][1] += a[1]
M = {"v": 1, "updated": datetime.datetime.now().isoformat(timespec="seconds"), "asr": defaultdict(list), "stu": {}}
for (l, h, a), n in asr_all.items():
    if n >= 2: M["asr"][l].append([h, a, n])
have = {(l, p[0]) for l, L in M["asr"].items() for p in L}
for (l, h, a), n in free_all.most_common(200):
    if n >= 3 and (l, h) not in have: M["asr"][l].append([h, a, n]); have.add((l, h))
for (l, h, a), n in auto_all.most_common(200):              # v7: из ночного переслуха — с 3 раз и минимум в 2 дня
    if n >= 3 and len(auto_days[(l, h, a)]) >= 2 and (l, h) not in have: M["asr"][l].append([h, a, n]); have.add((l, h))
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
M["rd"] = {"de": [[h, a, n] for (h, a), n in rd_all.most_common(60) if n >= 3]}
for stu in set(P) | set(asr_stu) | set(sus) | set(rd_stu) | set(rd_acc):
    p = P[stu]
    M["stu"][stu] = {"rd": [[h, a, n] for (h, a), n in rd_stu[stu].most_common(60) if n >= 2],
                     "asr": ([[h, a, n] for (h, a), n in asr_stu[stu].most_common(40)] + [[h, a, n] for (h, a), n in (free_stu[stu] + auto_stu[stu]).most_common(60)
                             if n >= 2 and h not in {x for x, _ in asr_stu[stu]}])[:60], "sus": [h for h, n in sus[stu].most_common(40)],
                     "end_ms": 720 if SEG[stu][1] < 30 else (1200 if SEG[stu][0] / SEG[stu][1] > 0.25 else 1000 if SEG[stu][0] / SEG[stu][1] > 0.12 else 720),
                     "prof": {"days": len(p["days"]), "phrases": p["phrases"], "speak_min": round(p["sec"] / 60), "ok_rate": round(p["ok"] / p["keyed"], 2) if p["keyed"] else None,
                              "top_errors": [k for k, n in p["ops"].most_common(12)], "hesitate_on": [k for k, n in p["hes"].most_common(10)], "unsure": [k for k, n in p["low"].most_common(12)],
                              "rd_acc": round(rd_acc[stu][0] / rd_acc[stu][1], 2) if rd_acc[stu][1] >= 20 else None}}
M["hints"], M["hint_good"] = M_hints, M_good
M["hint_stat"] = {"7d": s7, "by_day": {d: {k: a for k, a in D.items()} for d, D in sorted(HS.items())}}
# ---- v7: как «слух» слышит по дням и дообучение ----
HSD = {}
for d, h in sorted(HS7.items())[-30:]:
    n = max(h["n"], 1)
    HSD[d] = {"phrases": h["n"], "p_day": round(h["pd"] / n, 3), "p_night": round(h["pn"] / n, 3), "fixed": h["fixed"], "agree": h["agree"], "disagree": h["disagree"],
              "merged": h["merged"], "l1": h["l1"], "labeled": h["lab"], "prompted": h["pr"]}
ft = {}
try: ft["active"] = json.load(open(os.path.join(MODEL, "asr_active.json"), encoding="utf-8"))
except Exception: ft["active"] = None
ft["log"] = KL.jl(os.path.join(MODEL, "ft_log.jsonl"))[-5:] if KL else []
try: ft["samples"] = len(KL.samples(K)) if KL else 0
except Exception: ft["samples"] = 0
M["hear_stat"] = {"by_day": HSD, "auto_pairs": sum(len(v) for v in M["asr"].values()), "ft": ft}
pp = os.path.join(MODEL, "patterns.json")
M["patterns"] = len(json.load(open(pp, encoding="utf-8"))) if os.path.isfile(pp) else 0
M["asr"] = dict(M["asr"])
json.dump(M, open(os.path.join(MODEL, "hear_model.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"модель: поправок слуха общих {sum(len(v) for v in M['asr'].values())}, по ученикам {sum(len(s['asr']) for s in M['stu'].values())}, "
      f"поправок 📖 {len(M['rd']['de'])} общих / {sum(len(s['rd']) for s in M['stu'].values())} по ученикам, "
      f"подсказки 💭 за 7 дней — сказал сам: модель {s7['ai'][1]}/{s7['ai'][0]}, сайт {s7['k'][1]}/{s7['k'][0]}, вместе {s7['both'][1]}/{s7['both'][0]}; выучено слов-помощников {len(M_good)}, заданий {len(M_hints)}; "
      f"подозрительных слов {sum(len(s['sus']) for s in M['stu'].values())}, профилей {len(M['stu'])}, закономерностей {M['patterns']}")
_ld = sorted(HSD)[-1] if HSD else None
_a = ft.get("active") or {}
_lt = next((o for o in reversed(ft["log"]) if o.get("ev") == "trained"), None)
print("слух учится сам: " + (f"ночной переслух за {_ld} — {HSD[_ld]['phrases']} фраз, уверенность слов {HSD[_ld]['p_day']} → {HSD[_ld]['p_night']}, "
      f"исправлено ночью {HSD[_ld]['fixed']}, склеено обрывков {HSD[_ld]['merged']}, на рус./укр. {HSD[_ld]['l1']}, спорных {HSD[_ld]['disagree']}; " if _ld else "ночного переслуха ещё не было; ")
      + f"фраз с надёжной меткой для дообучения {ft['samples']} (нужно 400); "
      + (f"дообученная модель с {_a.get('since', '')[:10]}: ошибок в словах {_a.get('wer_before')} → {_a.get('wer')}" if _a else "модель пока исходная")
      + (f"; последнее обучение {_lt['t'][:10]}: {'принято' if _lt.get('ok') else 'не лучше — не принято'}" if _lt else ""))
