#!/usr/bin/env python3
"""Sprich-Kern · базы знаний из уроков (16.12.2026, план «Sprich-Kern на уроках», этап 2).

Входы: kb/raw/<день>.jsonl (кандидаты эпизодов, episodes.py), kb/ep/<день>.jsonl (их подписи — вечерний разбор Claude:
{id, facet, move:[…], success: 1|0|null, expl, good_q, insights:[…], note}), reports/<день>/lessons.json (lessons.py).
Выходы (kb/): explanations.json, moves.json, errors.json, passport.json, time_map.json, questions.json, insights.json, stats.json
и КБ.md — сжатая обезличенная выжимка (без имён и ников) для навыков уроков и перепроверки плана.

  python3 tools/kb_build.py <папка kern>
Ходы (move): recast (повторил правильно), prompt (подсказал начало / переспросил), metaling (указал на ошибку без ответа), rule (правило),
example (пример), l1 (сравнение с украинским / русским), elicit (вопрос «почему?»), board (доска / табличка / 💡), other.
"""
import collections, datetime, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessons as LS

K = LS.K; KB = os.path.join(K, "kb"); REP = LS.REP
def jl_dir(d):
    out = []
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".jsonl"): out += LS.jl(os.path.join(d, fn))
    return out
def dump(name, o): json.dump(o, open(os.path.join(KB, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def med(L): return round(statistics.median(L), 1) if L else None
def rate(a, b): return round(a / b, 2) if b else None
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^\w\s'’-]", " ", str(s or "").lower())).strip()

def main():
    os.makedirs(KB, exist_ok=True)
    RAW = {o["id"]: o for o in jl_dir(os.path.join(KB, "raw")) if o.get("id")}
    LAB = {}
    for o in jl_dir(os.path.join(KB, "ep")):
        if o.get("id"): LAB[o["id"]] = o                               # последняя подпись — главная (вечерний разбор мог уточнить)
    E = [dict(RAW[i], **{k: v for k, v in LAB[i].items() if k != "id"}) for i in LAB if i in RAW]
    # 1. банк объяснений и ходы исправления — по граням
    EX = collections.defaultdict(list); MV = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])); ER = collections.Counter(); ERL = {}
    for e in E:
        if e.get("type") != "error" or not e.get("facet"): continue
        f = e["facet"]; s = e.get("success")
        for m in (e.get("move") or ["other"]):
            if s in (0, 1): MV[f][m][0] += 1; MV[f][m][1] += s
        if e.get("expl"): EX[f].append({"expl": e["expl"], "move": e.get("move") or [], "success": s, "level": e.get("level", ""), "ex": f"{e.get('said', '')} → {e.get('key', '')}", "day": e.get("day", "")})
        k = (norm(e.get("said")), norm(e.get("key")), f); ER[k] += 1; ERL.setdefault(k, set()).add(e.get("level", ""))
    expl = {}
    for f, L in EX.items():
        groups = collections.OrderedDict()
        for x in L:
            g = groups.setdefault(norm(x["expl"])[:80], dict(x, n=0, ok=0, judged=0)); g["n"] += 1
            if x["success"] in (0, 1): g["judged"] += 1; g["ok"] += x["success"]
        best = sorted(groups.values(), key=lambda g: (-(g["ok"] / g["judged"] if g["judged"] else .5), -g["n"]))[:5]
        expl[f] = [{"expl": g["expl"], "move": g["move"], "used": g["n"], "success": rate(g["ok"], g["judged"]), "level": g["level"], "example": g["ex"]} for g in best]
    dump("explanations.json", expl)
    dump("moves.json", {f: {m: {"n": v[0], "success": rate(v[1], v[0])} for m, v in M.items()} for f, M in MV.items()})
    dump("errors.json", [{"said": k[0], "key": k[1], "facet": k[2], "n": n, "levels": sorted(x for x in ERL[k] if x)} for k, n in ER.most_common(300)])
    # 2. паспорт упражнений и карта времени — из того, что реально успели (lessons.json)
    P = collections.defaultdict(lambda: {"les": 0, "min": [], "items": [], "ans": 0, "n": 0, "first": 0, "help": 0, "by_t": 0, "done": 0, "st": collections.Counter(), "rate": 0, "t_min": [], "s_min": [], "names": collections.Counter()})
    TM = collections.defaultdict(lambda: {"les": 0, "min": [], "parts": collections.defaultdict(list)})
    days = sorted(d for d in os.listdir(REP) if re.match(r"\d{4}-\d\d-\d\d$", d)) if os.path.isdir(REP) else []
    for d in days:
        pth = os.path.join(REP, d, "lessons.json")
        try: SL = json.load(open(pth, encoding="utf-8")) if os.path.isfile(pth) else []
        except Exception: SL = []
        for s in SL:                                         # шаблон упражнений — язык и уровень курса, не номер урока
            c = (re.sub(r"\d+", "", s.get("course") or "") or "?") + "·" + (s.get("level") or "?"); T = TM[c]; T["les"] += 1; T["min"].append(s.get("min", 0))
            for p in s.get("parts", []): T["parts"][str(p["part"])].append(p["min"])
            for r in s.get("ex", []):
                k = c + "·" + r["ex"]; X = P[k]; X["les"] += 1; X["st"][r["status"]] += 1; X["names"][r.get("name", "")] += 1
                if r["status"] in ("done", "partial"):
                    X["min"].append(r.get("min", 0)); X["items"].append(r.get("items", 0)); X["ans"] += r.get("answered", 0); X["first"] += r.get("first_ok", 0)
                    X["help"] += sum((r.get("help") or {}).values()); X["by_t"] += r.get("by_teacher", 0); X["rate"] += r.get("rate", 0)
                    X["t_min"].append(r.get("t_min", 0)); X["s_min"].append(r.get("s_min", 0))
    pas = {}
    for k, X in P.items():
        pas[k] = {"name": X["names"].most_common(1)[0][0] if X["names"] else "", "lessons": X["les"], "status": dict(X["st"]), "done_rate": rate(X["st"]["done"], X["les"]),
                  "not_reached_rate": rate(X["st"]["not_reached"] + X["st"]["skipped"], X["les"]), "min_med": med(X["min"]),
                  "min_per_item": round(sum(X["min"]) / X["ans"], 2) if X["ans"] else None, "first_ok_rate": rate(X["first"], X["ans"]), "help_per_item": rate(X["help"], X["ans"]),
                  "by_teacher_rate": rate(X["by_t"], X["ans"]), "rate_sum": X["rate"], "teacher_min_med": med(X["t_min"]), "student_min_med": med(X["s_min"])}
    dump("passport.json", pas)
    dump("time_map.json", {c: {"lessons": T["les"], "lesson_min_med": med(T["min"]), "part_min_med": {p: med(v) for p, v in sorted(T["parts"].items())},
                               "often_not_reached": sorted([k.split("·")[-1] for k, v in pas.items() if k.startswith(c + "·") and v["lessons"] >= 3 and (v["not_reached_rate"] or 0) >= .5], key=LS._num)}
                           for c, T in TM.items()})
    # 3. вопросы для говорения и выводы из «Итога урока»
    Q = [e for e in E if e.get("type") == "question"]
    good = sorted([e for e in Q if e.get("good_q") or (e.get("student_words") or 0) >= 15], key=lambda e: -(e.get("student_words") or 0))
    dump("questions.json", [{"q": e.get("q_clean") or e.get("q"), "level": e.get("level", ""), "ex": e.get("ex", ""), "student_words": e.get("student_words"), "student_sec": e.get("student_sec")} for e in good[:200]])
    INS = [{"day": e.get("day", ""), "insight": x} for e in E if e.get("type") == "debrief" for x in (e.get("insights") or [])]
    dump("insights.json", INS[-300:])
    st = {"updated": datetime.datetime.now().isoformat(timespec="minutes"), "episodes_raw": len(RAW), "episodes_labeled": len(E), "facets": len(expl),
          "explanations": sum(len(v) for v in expl.values()), "errors": len(ER), "exercises": len(pas), "lessons": sum(T["les"] for T in TM.values()), "questions": len(good), "insights": len(INS)}
    dump("stats.json", st)
    # 4. выжимка для навыков уроков (без имён)
    L = [f"# База знаний Sprich-Kern из уроков · {st['updated'][:10]}", "",
         f"Уроков {st['lessons']}, эпизодов подписано {st['episodes_labeled']} из {st['episodes_raw']}. Всё — из реальных уроков; цифры малы, пока уроков мало.", ""]
    if expl:
        L += ["## Объяснения, которые срабатывают (по граням)", ""]
        for f, V in sorted(expl.items(), key=lambda kv: -sum(x["used"] for x in kv[1]))[:25]:
            for x in V[:2]: L.append(f"- **{f}** — «{x['expl'][:220]}» (ходы: {', '.join(x['move']) or '—'}; применено {x['used']}, удача {x['success'] if x['success'] is not None else '?'}; пример: {x['example'][:80]})")
        L.append("")
    if ER:
        L += ["## Частые ошибки (сказал → правильно)", ""] + [f"- {k[0]} → {k[1]} · {k[2]} · {n} раз" for k, n in ER.most_common(30)] + [""]
    hard = sorted([(k, v) for k, v in pas.items() if v["lessons"] >= 2], key=lambda kv: -(kv[1]["min_per_item"] or 0))[:15]
    if hard:
        L += ["## Упражнения: время и трудность (курс·уровень·номер)", ""] + [f"- {k} {v['name'][:30]} — уроков {v['lessons']}, сделано {v['done_rate']}, не дошли/пропущено {v['not_reached_rate']}, "
                                                                               f"{v['min_med']} мин, мин/пункт {v['min_per_item']}, с 1-й попытки {v['first_ok_rate']}, оценка {v['rate_sum']}" for k, v in hard] + [""]
    TMj = json.load(open(os.path.join(KB, "time_map.json"), encoding="utf-8"))
    if TMj:
        L += ["## Что успевают за урок", ""] + [f"- {c}: уроков {v['lessons']}, урок ~{v['lesson_min_med']} мин, части {v['part_min_med']}; часто не доходят: {', '.join(v['often_not_reached']) or '—'}" for c, v in TMj.items()] + [""]
    if good: L += ["## Вопросы, после которых ученик разговорился", ""] + [f"- ({e.get('level', '')}, {e.get('ex', '')}) {(e.get('q_clean') or e.get('q'))[:160]} → {e.get('student_words')} слов" for e in good[:15]] + [""]
    if INS: L += ["## Выводы преподавателя после уроков («Итог урока»)", ""] + [f"- {x['day']}: {x['insight'][:200]}" for x in INS[-20:]] + [""]
    open(os.path.join(KB, "КБ.md"), "w", encoding="utf-8").write("\n".join(L))
    print("базы:", ", ".join(f"{k} {v}" for k, v in st.items() if k != "updated"))

if __name__ == "__main__": main()
