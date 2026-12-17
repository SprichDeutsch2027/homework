#!/usr/bin/env python3
"""Sprich-Kern · эпизоды урока (16.12.2026, план «Sprich-Kern на уроках», этап 1).

Эпизод — «трудность ученика → ход преподавателя → результат». Этот скрипт без всякого «интеллекта» вырезает кандидатов из «чёрного ящика»:
  • ошибка в пункте (ans st=bad): что ответил ученик, ключ; что в это время сказал преподаватель (расшифровка .tchx его кусков речи),
    что сказал ученик (.jsonl); помощь (💡, табличка, 💭); чем кончилось: исправил ли сам и с какой попытки, или вписал преподаватель;
    как пошли следующие 3 пункта того же упражнения (с первой попытки или нет);
  • вопрос преподавателя в говорении (кусок речи с «?» в упражнении Части 3): сколько потом говорил ученик (секунд, слов);
  • «Итог урока» (kind debrief) — целиком.
Подписывает эпизоды (грань грамматики, тип хода, удача, чистый текст объяснения) вечерний разбор Claude → kb/ep/<день>.jsonl; базы — kb_build.py.

  python3 tools/episodes.py <папка kern> [ГГГГ-ММ-ДД …]   (без дней — дни с журналом, у которых ещё нет kb/raw/<день>.jsonl, и сегодня)
Пишет kb/raw/<день>.jsonl (кандидаты, по одному на строку, с id). Повторный запуск за день — перезаписывает (подписи в kb/ep не трогает).
facet_guess / facet_p — предварительная грань (tools/facet_train.py, если модель принята): только подсказка разбору.
pending_text: true — речь преподавателя в этом эпизоде ещё не расшифрована (Mac расшифровывает, когда свободен): подписывать позже.
"""
import collections, datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessons as LS

K = LS.K; DATA = LS.DATA; KB = os.path.join(K, "kb"); RAW = os.path.join(KB, "raw")

def texts(day, stu_f):
    TXall = {o.get("id") for o in LS.jl(os.path.join(DATA, day, stu_f + ".tchx"))}
    TX = {o["id"]: o for o in LS.jl(os.path.join(DATA, day, stu_f + ".tchx")) if o.get("id") and o.get("text")}
    T = []
    for r in LS.jl(os.path.join(DATA, day, stu_f + ".tch")):
        c = r.get("ctx") or {}; t0 = c.get("t0") or r.get("at") or 0
        T.append({"id": r["id"], "pending": r["id"] not in TXall, "t0": t0, "t1": c.get("t1") or t0 + float(r.get("dur") or 0) * 1000, "kind": r.get("kind"), "ex": str(c.get("ex") or ""), "sess": c.get("sess", ""),
                  "text": (TX.get(r["id"]) or {}).get("text", ""), "lang": (TX.get(r["id"]) or {}).get("lang", ""), "dur": r.get("dur", 0)})
    U = []
    for r in LS.jl(os.path.join(DATA, day, stu_f + ".jsonl")):
        c = r.get("ctx") or {}; t0 = c.get("t0") or LS.ms_of(r.get("t", "")); U.append({"t0": t0, "t1": c.get("t1") or t0 + float(r.get("dur") or 0) * 1000, "text": r.get("text", ""), "ex": str(c.get("ex") or ""), "dur": r.get("dur", 0)})
    return T, U

def run(day):
    S = LS.sessions(day); out = []
    for sess, E in S.items():
        E.sort(key=lambda e: e.get("t", 0)); stu = next((e.get("stu") for e in E if e.get("stu")), ""); T, U = texts(day, LS.slug(stu))
        T = [t for t in T if not t["sess"] or t["sess"] == sess]
        page = next((e.get("page") for e in E if e.get("page")), ""); meta = LS.lesson_of(page)
        A = collections.defaultdict(list)
        for e in E:
            if e.get("ev") == "ans": A[(e.get("page"), str(e.get("ex")), str(e.get("i")))].append(e)
        oral = {str(o.get("num")) for e in E if e.get("ev") == "outline" for o in (e.get("ex") or []) if o.get("oral")}
        # 1) ошибки в пунктах
        for (pg, ex, i), L in A.items():
            for j, e in enumerate(L):
                if e.get("st") != "bad" or (j and L[j - 1].get("st") == "bad" and L[j - 1].get("a") == e.get("a")): continue
                tb = e["t"]; fix = next((q for q in L[j + 1:] if q.get("st") == "ok"), None); te = fix["t"] if fix else tb + 120e3
                nxt = []
                for (pg2, ex2, i2), L2 in sorted(A.items(), key=lambda kv: LS._num(kv[0][2])):
                    if pg2 == pg and ex2 == ex and LS._num(i2) > LS._num(i) and L2 and L2[0]["t"] > tb: nxt.append({"i": i2, "first_ok": L2[0].get("st") == "ok" and not L2[0].get("bad"), "final": L2[-1].get("st")})
                out.append({"id": f"{day}_{sess[-6:]}_{ex}_{i}_{j}", "type": "error", "day": day, "sess": sess, "stu": stu, "les": meta["les"], "level": meta["level"], "course": meta["course"] + meta["cn"],
                            "page": pg, "ex": ex, "item": i, "said": e.get("a", ""), "key": e.get("key", ""), "by": e.get("by", ""),
                            "attempts": [q.get("a", "") for q in L[j:j + 6]], "fixed": bool(fix), "fixed_by": (fix or {}).get("by", ""), "sec_to_fix": round((te - tb) / 1000) if fix else None,
                            "teacher": [{"text": t["text"], "lang": t["lang"], "sec": t["dur"]} for t in T if t["kind"] == "speech" and tb - 8e3 <= t["t0"] <= te + 3e3][:6],
                            "pending_text": any(t["pending"] for t in T if t["kind"] == "speech" and tb - 8e3 <= t["t0"] <= te + 3e3),     # речь ещё не расшифрована — подписывать позже
                            "student": [u["text"] for u in U if tb - 8e3 <= u["t0"] <= te + 3e3][:6],
                            "help": [q.get("ev") for q in E if q.get("ev") in ("lamp", "oops", "hint") and tb - 5e3 <= q.get("t", 0) <= te + 3e3][:6],
                            "next": nxt[:3]})
        # 2) вопросы преподавателя в говорении
        for t in T:
            if t["kind"] != "speech" or not t["text"] or "?" not in t["text"] or not (t["ex"] in oral or re.match(r"3\.", t["ex"])): continue
            ans_ = [u for u in U if t["t1"] <= u["t0"] <= t["t1"] + 60e3]
            out.append({"id": f"{day}_{sess[-6:]}_q_{t['id'][-6:]}", "type": "question", "day": day, "sess": sess, "stu": stu, "les": meta["les"], "level": meta["level"], "ex": t["ex"],
                        "q": t["text"], "lang": t["lang"], "student": [u["text"] for u in ans_][:6], "student_sec": round(sum(float(u["dur"] or 0) for u in ans_), 1),
                        "student_words": sum(len((u["text"] or "").split()) for u in ans_)})
        # 3) «Итог урока»
        for t in T:
            if t["kind"] == "debrief" and t["text"]:
                out.append({"id": f"{day}_{sess[-6:]}_debrief_{t['id'][-6:]}", "type": "debrief", "day": day, "sess": sess, "stu": stu, "les": meta["les"], "level": meta["level"], "text": t["text"], "lang": t["lang"]})
    # «Итог урока», записанный уже после конца сессии (sess в ctx может быть пустым) — тоже
    seen = {o["id"] for o in out}
    for fn in os.listdir(os.path.join(DATA, day)) if os.path.isdir(os.path.join(DATA, day)) else []:
        if not fn.endswith(".tch"): continue
        T, _ = texts(day, fn[:-4])
        for t in T:
            i_ = f"{day}_debrief_{t['id'][-6:]}"
            if t["kind"] == "debrief" and t["text"] and not any(o["id"].endswith(t["id"][-6:]) for o in out) and i_ not in seen:
                out.append({"id": i_, "type": "debrief", "day": day, "sess": t["sess"], "stu": fn[:-4], "text": t["text"], "lang": t["lang"]})
    return out

def main():
    days = [a for a in sys.argv[2:] if re.match(r"\d{4}-\d\d-\d\d$", a)]
    if not days and os.path.isdir(DATA):
        J = sorted(d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d) and any(f.endswith((".jrnl", ".tch")) for f in os.listdir(os.path.join(DATA, d))))
        days = [d for d in J if not os.path.isfile(os.path.join(RAW, d + ".jsonl"))] + J[-3:]      # и последние 3 дня заново: ночью дорасшифровывается речь
        days = sorted(set(days))
    os.makedirs(RAW, exist_ok=True); tot = 0
    try: import facet_train as KF       # этап 5: предварительная грань ошибки — подсказка вечернему разбору (подпись решает разбор)
    except Exception: KF = None
    for day in days:
        L = run(day)
        if not L: continue
        if KF is not None:
            for o in L:
                if o["type"] != "error": continue
                try:
                    g = KF.guess(K, o.get("said", ""), o.get("key", ""), o.get("ex", ""), o.get("level", ""))
                    if g.get("ok"): o["facet_guess"] = g["facet"]; o["facet_p"] = g["p"]
                except Exception: pass
        with open(os.path.join(RAW, day + ".jsonl"), "w", encoding="utf-8") as f:
            for o in L: f.write(json.dumps(o, ensure_ascii=False) + "\n")
        c = collections.Counter(o["type"] for o in L); tot += len(L)
        lab = os.path.join(KB, "ep", day + ".jsonl"); done = {o.get("id") for o in LS.jl(lab)}
        print(f"{day}: эпизодов {len(L)} (ошибок {c['error']}, вопросов {c['question']}, итогов {c['debrief']}); не подписано {sum(1 for o in L if o['id'] not in done)}"
              f" (из них ждут расшифровки речи {sum(1 for o in L if o['id'] not in done and o.get('pending_text'))}) → kb/raw/{day}.jsonl")
    if not tot: print("эпизодов нет")

if __name__ == "__main__": main()
