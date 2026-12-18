#!/usr/bin/env python3
"""Sprich-Kern · что реально успели на уроке (16.12.2026, план «Sprich-Kern на уроках», этап 1; по просьбе преподавателя).

Из «чёрного ящика» (data/<день>/<ученик>.jrnl — журнал урока из box.js/play.js, .tch — речь преподавателя, .jsonl — речь ученика)
по каждому уроку (sess): сколько минут шло каждое упражнение, сколько пунктов сделано, верно с первой попытки, сколько помощи,
сколько говорил преподаватель и сколько ученик, 👍/👎 — и статус упражнения: сделано / частично / пропущено / не дошли.
Сверху — по частям урока (Часть 1 / 2 / 3).

  python3 tools/lessons.py <папка kern> [ГГГГ-ММ-ДД …]      (без дней — последние 7 дней с журналом)
Пишет: reports/<день>/lessons.json (подробно) и reports/<день>/lessons.md (коротко, по-русски) — их читает вечерний разбор и kb_build.py.
17.12: в конце lessons.md — «Связь (🩺 видеоурок)» по ученикам (обрывы, слабая связь и чья сторона — из ev net / drop / drop_s meet.js v39); подробно — reports/<день>/net.json.
Только стандартная библиотека; ничего не отправляет.
"""
import collections, datetime, json, os, re, sys
try:
    from zoneinfo import ZoneInfo; TZK = ZoneInfo("Europe/Kyiv")
except Exception: TZK = datetime.timezone(datetime.timedelta(hours=2))

K = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA, REP = os.path.join(K, "data"), os.path.join(K, "reports")
CAP_MS = 20 * 60e3                   # одно упражнение на экране дольше 20 мин подряд — дальше не считается (забыли переключить, перерыв)

def jl(p):
    out = []
    try:
        for ln in open(p, encoding="utf-8"):
            try: out.append(json.loads(ln))
            except Exception: pass
    except OSError: pass
    return out

def ms_of(iso):
    try: return datetime.datetime.fromisoformat(iso).timestamp() * 1000
    except Exception: return 0

def lesson_of(page):
    """'en11_U7_A1_2026-12-15/part2.html' → курс, юнит, уровень, часть."""
    folder, _, fn = (page or "").rpartition("/")
    m = re.match(r"([a-z]+)(\d*)_(U\d+|L\d+)?_?([A-C]\d|Starter|B2|MSA)?", folder or "", re.I)
    part = re.search(r"part(\d+)", fn or "")
    return {"les": folder, "course": (m.group(1) if m else ""), "cn": (m.group(2) if m else ""), "unit": (m.group(3) or "") if m else "",
            "level": (m.group(4) or "") if m else "", "part": int(part.group(1)) if part else 0, "fn": fn}

def part_of_ex(ex, page_part):
    m = re.match(r"(\d+)\.", str(ex or ""))
    return int(m.group(1)) if m else page_part

def sessions(day):
    dd = os.path.join(DATA, day); S = collections.defaultdict(list)
    if not os.path.isdir(dd): return {}
    for fn in os.listdir(dd):
        if fn.endswith(".jrnl"):
            for e in jl(os.path.join(dd, fn)):
                if e.get("sess"): S[e["sess"]].append(e)
    return S

def speech(day, stu_f):
    """речь преподавателя (.tch) и ученика (.jsonl) этого дня: [(t_ms, dur_s, ex, page)]"""
    dd = os.path.join(DATA, day); T, U = [], []
    for r in jl(os.path.join(dd, stu_f + ".tch")):
        if r.get("kind") != "speech": continue
        c = r.get("ctx") or {}; T.append((c.get("t0") or r.get("at") or ms_of(r.get("t", "")), float(r.get("dur") or 0), str(c.get("ex") or ""), c.get("page") or "", c.get("sess") or ""))
    for r in jl(os.path.join(dd, stu_f + ".jsonl")):
        if r.get("rec"): continue                                  # «слух» v20: эта фраза уже посчитана из .pend
        c = r.get("ctx") or {}; U.append((c.get("t0") or ms_of(r.get("t", "")), float(r.get("dur") or 0), str(c.get("ex") or ""), "", ""))
    skip = {o.get("id") for o in jl(os.path.join(dd, stu_f + ".pendx")) if o.get("skip")}        # ночь сочла пустой (шум)
    for r in jl(os.path.join(dd, stu_f + ".pend")):                # «слух» v20: на уроке только запись — речь ученика видна сразу, текст — после ночи
        if r.get("id") in skip: continue
        c = r.get("ctx") or {}; U.append((c.get("t0") or ms_of(r.get("t", "")), float(r.get("dur") or 0), str(c.get("ex") or ""), "", ""))
    return T, U

def slug(s): return re.sub(r"[^\w.-]+", "_", str(s or "ученик"), flags=re.U).strip("_")[:40] or "uchenik"

def one(sess, E):
    E.sort(key=lambda e: e.get("t", 0)); stu = next((e.get("stu") for e in E if e.get("stu")), "")
    t0 = next((e["t"] for e in E if e.get("ev") == "start"), E[0].get("t", 0)); t1 = next((e["t"] for e in reversed(E) if e.get("ev") == "end"), E[-1].get("t", 0))
    OUT = {}                                                   # страница → состав
    for e in E:
        if e.get("ev") == "outline" and isinstance(e.get("ex"), list): OUT[e.get("page", "")] = e["ex"]
    X = collections.OrderedDict()                              # (page, ex) → статистика
    def x(page, ex):
        k = (page, str(ex))
        if k not in X: X[k] = {"page": page, "ex": str(ex), "ms": 0.0, "first": None, "views": 0, "items": {}, "lamp": 0, "oops": 0, "hint": 0, "hit": 0, "rate": 0, "say": 0, "tsay": 0,
                                "t_ms": 0.0, "s_ms": 0.0, "name": "", "kind": ""}
        return X[k]
    V = [e for e in E if e.get("ev") == "view"]
    for i, v in enumerate(V):
        nxt = V[i + 1]["t"] if i + 1 < len(V) else t1
        st = x(v.get("page", ""), v.get("ex", "")); st["views"] += 1; st["ms"] += max(0, min(CAP_MS, nxt - v["t"]))
        st["first"] = st["first"] if st["first"] is not None else v["t"]; st["name"] = st["name"] or v.get("name", ""); st["kind"] = st["kind"] or v.get("kind", "")
    for e in E:
        ev = e.get("ev");
        if ev in ("lamp", "oops", "hint", "hit", "say", "tsay"): x(e.get("page", ""), e.get("ex", ""))[ev] += 1
        elif ev == "rate": x(e.get("page", ""), e.get("ex", ""))["rate"] += int(e.get("v") or 0)
        elif ev == "ans":
            it = x(e.get("page", ""), e.get("ex", ""))["items"].setdefault(str(e.get("i")), {"seq": [], "key": e.get("key", "")})
            it["seq"].append({"t": e.get("t"), "st": e.get("st", ""), "a": e.get("a", ""), "by": e.get("by", ""), "bad": e.get("bad", 0)}); it["key"] = it["key"] or e.get("key", "")
    # речь по упражнениям: преподаватель (.tch этого урока) и ученик (.jsonl по времени урока)
    T, U = speech(day_of(t0), slug(stu))
    for (tt, dur, ex, page, ss) in T:
        if ss == sess or (not ss and t0 <= tt <= t1 + 60e3):
            k = next((kk for kk in X if kk[1] == ex and (not page or kk[0] == page)), None)
            if k: X[k]["t_ms"] += dur * 1000
    for (tt, dur, ex, _, _) in U:
        if t0 <= tt <= t1 + 60e3:
            k = next((kk for kk in X if kk[1] == ex), None)
            if k: X[k]["s_ms"] += dur * 1000
    # итог по упражнениям
    res = []
    for (page, ex), s in X.items():
        I = s["items"]; ans = [v for v in I.values() if any(q["a"] for q in v["seq"])]
        okf = sum(1 for v in ans if v["seq"] and v["seq"][0]["st"] == "ok" and not v["seq"][0]["bad"])
        ok = sum(1 for v in ans if v["seq"][-1]["st"] == "ok"); bad = sum(1 for v in ans if max(q["bad"] for q in v["seq"]) > 0)
        by_t = sum(1 for v in ans if v["seq"][-1]["by"] == "t")
        n = next((o.get("n", 0) for o in OUT.get(page, []) if str(o.get("num")) == ex), 0) or len(I)
        res.append({"page": page, "ex": ex, "name": s["name"], "kind": s["kind"], "min": round(s["ms"] / 60000, 1), "items": n, "answered": len(ans), "ok": ok, "first_ok": okf, "had_bad": bad,
                    "by_teacher": by_t, "help": {k: s[k] for k in ("lamp", "oops", "hint", "hit") if s[k]}, "rate": s["rate"], "t_min": round(s["t_ms"] / 60000, 1), "s_min": round(s["s_ms"] / 60000, 1),
                    "first": s["first"], "wrong": [{"a": v["seq"][q]["a"], "key": v["key"]} for v in ans for q in range(len(v["seq"])) if v["seq"][q]["st"] == "bad"][:20]})
    # статус: сделано / частично / пропущено / не дошли — по составу страниц (outline)
    seen = {(r["page"], r["ex"]): r for r in res}; rows = []
    pages = list(OUT.keys()) or sorted({r["page"] for r in res})
    last_first = {p: max([r["first"] or 0 for r in res if r["page"] == p] or [0]) for p in pages}
    for p in pages:
        L = OUT.get(p) or [{"num": r["ex"], "kind": r["kind"], "name": r["name"], "n": r["items"]} for r in res if r["page"] == p]
        for o in L:
            ex = str(o.get("num")); r = seen.get((p, ex))
            if o.get("kind") == "memo" and not r: continue
            if r:
                n = r["items"]; frac = (r["answered"] / n) if n else None
                st = ("done" if (frac is not None and frac >= .6) or (frac is None and r["min"] >= 1) else
                      "partial" if (frac or 0) > 0 or r["min"] >= .4 else "skipped")
            else:
                later = any((p_, e_) for (p_, e_) in seen if p_ == p and _num(e_) > _num(ex))
                r = {"page": p, "ex": ex, "name": o.get("name", ""), "kind": o.get("kind", ""), "min": 0, "items": o.get("n", 0), "answered": 0}; st = "skipped" if later else "not_reached"
            r = dict(r, status=st, part=part_of_ex(ex, lesson_of(p)["part"])); r.pop("first", None); rows.append(r)
    meta = lesson_of(pages[0] if pages else "")
    parts = collections.OrderedDict()
    for r in rows:
        P = parts.setdefault(r["part"], {"part": r["part"], "min": 0, "n": 0, "done": 0, "partial": 0, "skipped": 0, "not_reached": 0})
        P["min"] = round(P["min"] + r["min"], 1); P["n"] += 1; P[r["status"]] += 1
    return {"sess": sess, "stu": stu, "start": datetime.datetime.fromtimestamp(t0 / 1000, TZK).isoformat(timespec="minutes"), "min": round((t1 - t0) / 60000, 1),
            "les": meta["les"], "course": meta["course"] + meta["cn"], "level": meta["level"], "unit": meta["unit"], "parts": list(parts.values()), "ex": rows,
            "rates": {r["ex"]: r["rate"] for r in rows if r.get("rate")}}

def _num(ex):
    try: return tuple(int(p) for p in re.findall(r"\d+", str(ex))[:3])
    except Exception: return (0,)

def day_of(ms): return datetime.datetime.fromtimestamp((ms or 0) / 1000, TZK).strftime("%Y-%m-%d")

ST = {"done": "сделано", "partial": "частично", "skipped": "пропущено", "not_reached": "не дошли"}
def md(day, L):
    out = [f"# Что успели на уроках · {day}", ""]
    for s in L:
        out.append(f"## {s['stu'] or 'ученик'} · {s['les'] or '?'} · {s['start'][11:16]} · {s['min']} мин")
        out.append("По частям: " + "; ".join(f"Часть {p['part']} — {p['min']} мин, сделано {p['done']}/{p['n']}" + (f", частично {p['partial']}" if p['partial'] else "") +
                                             (f", пропущено {p['skipped']}" if p['skipped'] else "") + (f", не дошли {p['not_reached']}" if p['not_reached'] else "") for p in s["parts"]))
        for r in s["ex"]:
            extra = []
            if r.get("answered"): extra.append(f"пунктов {r['answered']}/{r['items']}, с 1-й попытки {r.get('first_ok', 0)}")
            if r.get("t_min") or r.get("s_min"): extra.append(f"говорил преп. {r.get('t_min', 0)} / уч. {r.get('s_min', 0)} мин")
            if r.get("help"): extra.append("помощь " + ", ".join(f"{k} {v}" for k, v in r["help"].items()))
            if r.get("rate"): extra.append("👍" if r["rate"] > 0 else "👎")
            out.append(f"- {r['ex']} {r.get('name', '')[:40]} — {ST[r['status']]}, {r['min']} мин" + (" · " + "; ".join(extra) if extra else ""))
        out.append("")
    return "\n".join(out)

WHY = {"s:gone": "у ученика пропадал интернет", "s:up": "интернет ученика плохо отправлял", "s:net": "слабая сеть у ученика", "s:cpu": "устройство ученика перегружено",
       "s:bg": "у ученика была свёрнута вкладка", "t:up": "ваш интернет плохо отправлял", "t:cpu": "ваш компьютер был перегружен", "both": "плохо в обе стороны", "rtt": "большая задержка"}
def netsum(day):
    """17.12: связь за день по ученикам — из журнала урока: обрывы (end → start), 🩺 замеры meet.js (ev net / drop / drop_s)."""
    dd = os.path.join(DATA, day); R = []
    if not os.path.isdir(dd): return R
    for fn in sorted(os.listdir(dd)):
        if not fn.endswith(".jrnl"): continue
        E = sorted(jl(os.path.join(dd, fn)), key=lambda e: e.get("t", 0)); stu = next((e.get("stu") for e in E if e.get("stu")), fn[:-5])
        gaps, last_end = [], None
        for e in E:
            if e.get("ev") == "end": last_end = e.get("t", 0)
            elif e.get("ev") == "start" and last_end:
                g = (e.get("t", 0) - last_end) / 1000
                if g < 1800: gaps.append((last_end, round(g)))
                last_end = None
        N = [e for e in E if e.get("ev") == "net"]; why = collections.Counter(w for e in N for w in e.get("why") or [])
        rtt = [max((e.get("me") or {}).get("r", 0), (e.get("s") or {}).get("r", 0)) for e in N]
        ds = [e for e in E if e.get("ev") == "drop_s"]; off = sum(1 for e in ds if e.get("on") is False or e.get("nev"))
        if not gaps and not N: continue
        R.append({"stu": stu, "drops": len(gaps), "drop_s": sum(g for _, g in gaps), "drop_max": max([g for _, g in gaps] or [0]),
                  "drops_at": [datetime.datetime.fromtimestamp(t / 1000, TZK).strftime("%H:%M") + f"+{g}с" for t, g in gaps][:12],
                  "net_n": len(N), "bad_n": sum(1 for e in N if e.get("why")), "why": dict(why.most_common()), "rtt_med": sorted(rtt)[len(rtt) // 2] if rtt else None,
                  "s_offline": off})
    return R
def net_md(R):
    if not R: return ""
    out = ["## Связь (🩺 видеоурок)"]
    for r in R:
        a = [f"обрывов {r['drops']}" + (f" (всего {r['drop_s']} с, самый долгий {r['drop_max']} с: {', '.join(r['drops_at'])})" if r["drops"] else "")]
        if r["net_n"]: a.append(f"замеров со слабой связью {r['bad_n']} из {r['net_n']}" + (": " + "; ".join(f"{WHY.get(k, k)} — {v}" for k, v in r["why"].items()) if r["why"] else ""))
        if r["rtt_med"]: a.append(f"задержка ~{r['rtt_med']} мс")
        if r["s_offline"]: a.append(f"у ученика перед обрывом пропадала или менялась сеть — {r['s_offline']} раз")
        out.append(f"- {r['stu']}: " + "; ".join(a))
    return "\n".join(out) + "\n"

def main():
    days = [a for a in sys.argv[2:] if re.match(r"\d{4}-\d\d-\d\d$", a)]
    if not days:
        days = sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d) and any(f.endswith(".jrnl") for f in os.listdir(os.path.join(DATA, d)))])[-7:] if os.path.isdir(DATA) else []
    n = 0
    for day in days:
        S = sessions(day)
        if not S: continue
        L = [one(k, v) for k, v in S.items() if len(v) >= 3]
        L = [s for s in L if s["ex"]]
        if not L: continue
        d = os.path.join(REP, day); os.makedirs(d, exist_ok=True)
        json.dump(L, open(os.path.join(d, "lessons.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        NS = netsum(day)
        if NS: json.dump(NS, open(os.path.join(d, "net.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(os.path.join(d, "lessons.md"), "w", encoding="utf-8").write(md(day, L) + net_md(NS)); n += len(L)
        print(f"{day}: уроков {len(L)} → reports/{day}/lessons.md")
    if not n: print("уроков с журналом нет")

if __name__ == "__main__": main()
