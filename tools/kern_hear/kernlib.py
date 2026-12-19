#!/usr/bin/env python3
"""Sprich-Kern · общее для «слуха» (hear.py), сводки (digest.py), обучения (train.py) и дообучения (finetune.py) — v1, 15.12.2026. Только stdlib.

Ночной переслух (hear.py) пишет рядом с дневником data/<день>/<ученик>.night — по строке на фразу (или склейку соседних обрывков):
  {"id": первая фраза, "ids": [все фразы склейки], "stu", "l", "ex", "les", "dur", "day": как услышал урок, "dw": слова урока [[слово, нач, кон, увер.]],
   "night": как услышал ночной проход, "nw": его слова, "lang"/"l1"/"pl1": если фраза оказалась на русском / украинском, "rd": что расслышал 📖 браузер,
   "clip": клип склейки, "m": модель ночного прохода, "pw": сколько слов урока было в подсказке}
decide() решает, какой текст считать верным (метка), без преподавателя:
  • поправка преподавателя — всегда правда (how=teacher);
  • урок и ночь совпали — agree; разошлись — берётся вариант, который поддержал браузер 📖, иначе более уверенный;
  • расхождения в артиклях и окончаниях (грамматика ученика) без поддержки 📖 не исправляются: остаётся, как услышал урок, — чтобы «слух» не учился «причёсывать» ошибки;
  • расхождения только в грамматике — kept (оставлено, как услышал урок); совсем разные варианты без явного перевеса — disagree (метки нет).
"""
import difflib, json, os, re, time, datetime

FILL = re.compile(r"^(äh+m*|ähm+|öhm|ehm+|hm+|mhm|uh+m*|um+|er+m*|erm|aha)$", re.I)
GRAM = set(("der die das den dem des ein eine einen einem einer eines kein keine keinen keinem keiner mein meine meinen meinem meiner "
            "dein deine deinen deinem deiner sein seine seinen seinem seiner ihr ihre ihren ihrem ihrer unser unsere unseren unserem unserer "
            "a an the this that these those his her its their my your our").split())
SLAV = {"ru", "uk", "be", "pl", "bg"}


def jl(p):
    out = []
    try:
        for line in open(p, encoding="utf-8"):
            try: out.append(json.loads(line))
            except Exception: pass
    except FileNotFoundError: pass
    return out


def norm(w): return re.sub(r"[^\wäöüßÄÖÜ'-]", "", str(w).lower()).replace("’", "'").strip("-'")
def words(s): return [x for x in (norm(w) for w in str(s).split()) if x and not FILL.match(x)]
def mean_p(W):
    P = [float(w[3]) for w in W or [] if norm(w[0]) and not FILL.match(norm(w[0]))]
    return round(sum(P) / len(P), 3) if P else 0.0


def gramish(a, b):
    """Расхождение — это грамматика ученика (артикль, местоимение, окончание), а не ослышка?"""
    A, B = [norm(x) for x in a], [norm(x) for x in b]
    if not A or not B: return all(x in GRAM for x in A + B)
    if all(x in GRAM for x in A + B): return True
    if len(A) == len(B) and all(x == y or (x in GRAM and y in GRAM) or (min(len(x), len(y)) >= 4 and x[:max(3, min(len(x), len(y)) - 2)] == y[:max(3, min(len(x), len(y)) - 2)])
                                for x, y in zip(A, B)): return True
    return False


def start_end(r):
    """Начало и конец фразы в секундах (по часам страницы, если есть; иначе — по времени записи)."""
    c = r.get("ctx") or {}
    if c.get("t0") and c.get("t1"): return c["t0"] / 1000.0, c["t1"] / 1000.0
    try: t = datetime.datetime.fromisoformat(r["t"]).timestamp()
    except Exception: t = 0.0
    end = t - (r.get("ms") or 0) / 1000.0
    return end - (r.get("dur") or 0) - 0.72, end


def groups(recs, max_gap=1.2, max_gap_lc=2.0, max_dur=25.0, max_n=4):
    """Соседние обрывки одной фразы (ученик думал дольше 0,72 с — урок разрезал предложение) → склейки."""
    R = sorted(recs, key=lambda r: start_end(r)[0]); G = []
    for r in R:
        if G:
            g = G[-1]; p = g[-1]; s0, _ = start_end(r); _, e1 = start_end(p); gap = s0 - e1
            same = r.get("stu") == p.get("stu") and r.get("l") == p.get("l") and (r.get("ctx") or {}).get("ex") == (p.get("ctx") or {}).get("ex")
            lc = bool(re.match(r"^[a-zäöüß]", (r.get("text") or "").strip()))
            if same and len(g) < max_n and sum(x.get("dur", 0) for x in g) + r.get("dur", 0) <= max_dur and -0.8 <= gap <= (max_gap_lc if lc else max_gap):
                g.append(r); continue
        G.append([r])
    return G


def night_all(K, days=None):
    """id → ночная запись (и для всех фраз склейки — та же запись)."""
    D = os.path.join(K, "data"); out = {}
    for day in sorted(os.listdir(D)) if os.path.isdir(D) else []:
        if days and day not in days: continue
        dd = os.path.join(D, day)
        if not os.path.isdir(dd): continue
        for fn in os.listdir(dd):
            if fn.endswith(".night"):
                for o in jl(os.path.join(dd, fn)):
                    o["dayd"] = day
                    for i in o.get("ids") or [o.get("id")]: out[i] = o
    return out


def side(K, name):
    out = {}
    for o in jl(os.path.join(K, name)):
        if o.get("id"): out[o["id"]] = {**out.get(o["id"], {}), **o}
    return out


def decide(n, fx=None):
    """→ (how, conf, текст метки). fx — поправка преподавателя к первой фразе (или None)."""
    day = " ".join(w[0] for w in n.get("dw") or []) or n.get("day", "")
    if fx and fx.get("actual") and not fx.get("ok"): return "teacher", 1.0, fx["actual"].strip()
    if fx and fx.get("ok"): return "teacher", 1.0, day
    if n.get("skip"): return "skip", 0.0, ""
    if n.get("lang") and n.get("lang") != n.get("l") and n.get("l1"): return "lang", float(n.get("pl1") or 0.6), n["l1"].strip()
    DW, NW = n.get("dw") or [], n.get("nw") or []
    if not NW: return "none", 0.0, ""
    d, m = [norm(w[0]) for w in DW], [norm(w[0]) for w in NW]
    rd = words(n.get("rd", ""))
    pd, pn = mean_p(DW), mean_p(NW)
    if [x for x in d if x and not FILL.match(x)] == [x for x in m if x and not FILL.match(x)]:
        return "agree", round(min(1.0, max(pd, pn) + 0.1), 3), " ".join(w[0] for w in NW)
    sm = difflib.SequenceMatcher(a=d, b=m, autojunk=False)
    if sm.ratio() < 0.45:
        if rd and difflib.SequenceMatcher(a=rd, b=m, autojunk=False).ratio() >= 0.7: return "rd", round(min(0.95, max(0.8, pn + 0.15)), 3), " ".join(w[0] for w in NW)
        if pn >= 0.8 and pn >= pd + 0.25: return "night", round(pn - 0.05, 3), " ".join(w[0] for w in NW)
        return "disagree", 0.0, ""
    out, P, how, rdhit, diff = [], [], "agree", 0, 0
    rds = " " + " ".join(rd) + " "
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            out += [w[0] for w in NW[j1:j2]]; P += [max(float(DW[i][3]), float(NW[j][3])) for i, j in zip(range(i1, i2), range(j1, j2))]; continue
        A, B = DW[i1:i2], NW[j1:j2]; diff += 1
        sa, sb = " ".join(norm(w[0]) for w in A), " ".join(norm(w[0]) for w in B)
        if rd and sb and (" " + sb + " ") in rds and not (sa and (" " + sa + " ") in rds): take = "n"; rdhit += 1
        elif rd and sa and (" " + sa + " ") in rds and not (sb and (" " + sb + " ") in rds): take = "d"; rdhit += 1
        elif gramish([w[0] for w in A], [w[0] for w in B]): take = "d"                 # грамматика ученика — оставляем, как услышал урок
        else: take = "n" if mean_p(B) >= mean_p(A) else "d"
        S = B if take == "n" else A
        if take == "n": how = "rd" if rdhit else "night"
        out += [w[0] for w in S]; P += [float(w[3]) for w in S]
    conf = sum(P) / len(P) if P else 0.0
    if rdhit: conf = min(1.0, max(conf + 0.1, 0.8))                # два разных распознавателя сошлись
    if diff and how == "agree": how = "kept"                         # разошлись только в грамматике ученика — оставлено, как услышал урок
    return how, round(conf, 3), " ".join(out)


def samples(K, min_conf=0.75, min_words=2, max_dur=28.0, days=None):
    """Фразы с надёжной меткой — для обучения и проверки: [{id, clip, day, stu, l, text, conf, how, dur, words(подсказка)}]."""
    N, FX, seen, S = night_all(K, days), side(K, "fixes.jsonl"), set(), []
    for i, n in N.items():
        gid = n.get("id")
        if gid in seen: continue
        seen.add(gid)
        ids = n.get("ids") or [gid]
        fx = FX.get(gid) if len(ids) == 1 else None
        how, conf, text = decide(n, fx)
        if how in ("skip", "none", "disagree", "lang") or conf < min_conf or len(words(text)) < min_words or (n.get("dur") or 0) > max_dur: continue
        S.append({"id": gid, "clip": n.get("clip") or gid, "day": n.get("dayd") or gid[:10], "stu": n.get("stu", ""), "l": n.get("l", "de"), "text": text,
                  "conf": conf, "how": how, "dur": n.get("dur", 0), "words": n.get("pw_list") or []})
    # поправки преподавателя к фразам, которые ночь ещё не переслушала
    D = os.path.join(K, "data")
    for i, f in FX.items():
        if i in N or not (f.get("actual") or f.get("ok")): continue
        day = i[:10]; dd = os.path.join(D, day)
        if days and day not in days: continue
        if not os.path.isdir(dd): continue
        for fn in os.listdir(dd):
            if not fn.endswith(".jsonl"): continue
            for r in jl(os.path.join(dd, fn)):
                if r.get("id") == i:
                    text = f["actual"] if f.get("actual") and not f.get("ok") else r.get("text", "")
                    if len(words(text)) >= min_words and r.get("dur", 0) <= max_dur:
                        S.append({"id": i, "clip": i, "day": day, "stu": r.get("stu", ""), "l": r.get("l", "de"), "text": text.strip(), "conf": 1.0, "how": "teacher",
                                  "dur": r.get("dur", 0), "words": (r.get("ctx") or {}).get("words") or []})
    return S


def wer(hyp, ref):
    h, r = words(hyp), words(ref)
    if not r: return (0 if not h else len(h)), 0
    D = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, D[0] = D[0], i
        for j in range(1, len(h) + 1):
            cur = D[j]; D[j] = min(D[j] + 1, D[j - 1] + 1, prev + (r[i - 1] != h[j - 1])); prev = cur
    return D[len(h)], len(r)


def prompt_of(words_list, l):
    """Подсказка Whisper: слова урока (начальные формы) — не ключ, чтобы не «причёсывать» ошибки ученика."""
    W, seen = [], set()
    for w in words_list or []:
        w = re.sub(r"\s+", " ", str(w)).strip(" ,;.")
        if 1 < len(w) <= 40 and w.lower() not in seen: seen.add(w.lower()); W.append(w)
    if not W: return None
    return ", ".join(W[:40]) + "."          # 19.12: без «Wortschatz: » / «Vocabulary: » — на неразборчивом звуке Whisper продолжал заголовок списком (122 фразы из 1907 за 18.12)
