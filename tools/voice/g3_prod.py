# Sprich-Stimme, Г6 (заготовка, 23.12): боевая озвучка сайта новым голосом (клон Qwen3-TTS 0.6B Base по образцам g3_ref/v2) — те же файлы, что сейчас:
#   темы — words/audio/<язык>/<f|m>/<sha1(ключ)[:12]>.mp3 (texts_<язык>.json, каждая фраза обоими голосами, 128 кбит/с; как build.py),
#   словарь — words/audio/<язык>/lex/<cyrb53(ключ)>.mp3 (женский голос, 128 кбит/с; как lex.py),
#   примеры и слова пути — words/audio/<язык>/ex/<cyrb53(ключ)>.mp3 (голос — как в exs_list_*.json, 128 кбит/с; как exs.py; папка из чата «Розморозка» 23.12).
# Сайт НЕ меняется: результат — папка-зеркало words/audio (артефакт Actions). Замена mp3 на сайте — только после «да» преподавателя (решение 3).
#   python3 tools/voice/g3_prod.py plan de 20 OUTDIR [--only themes|lex|ex] [--topics 1-5] [--max K]
#        → OUTDIR/part_00.json … part_19.json: [[id, текст, f|m, уровень, путь, кбит/с], …] (уровень — по теме, где фраза встретилась впервые; словарь — уровень слова)
#   python3 tools/voice/g3_prod.py pack WAVDIR LIST.json SITEDIR   → «как диктор» (g3_dictor: темп и паузы уровня; отдельные слова — без изменений)
#        + mp3 (фильтр build.FILTER, 24 кГц моно) по путям сайта: SITEDIR/<язык>/<f|m|lex>/<имя>.mp3; сводка — SITEDIR/pack_<имя списка>.json
#   python3 tools/voice/g3_prod.py cover SITEDIR de                → сколько записей готово против плана (темы — пары f+m, как index.json)
# Озвучка между plan и pack — g3_synth.py qwen_cl … --list (TAKES=3, перезапуск процесса каждые 20 записей) — workflow voice-prod.yml (ветка voice-check).
import hashlib, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "..", "words"); sys.path.insert(0, HERE)
vid = lambda k: hashlib.sha1(k.encode()).hexdigest()[:12]          # как build.py
LEVELS_LEX = ["A1", "A2", "B1", "B2"]

KBPS = 128      # 29.12: было 48 / 40 — решение преподавателя «не хочу, чтоб качество аудио было экономным»; при 48 согласные расплываются (g3_hiss.py)
def flat(s):
    s = re.sub(r"<[^>]+>", "", s); s = re.sub(r"[„“”\"«»\\]", "", s)
    return re.sub(r"\s+", " ", s).lower()

def theme_levels(tl, keys, topics=None):
    """уровень каждой фразы — уровень первой темы, где она встречается (тема, тексты темы, грамматика темы); не нашлась — A2."""
    base = "data" if tl == "de" else "data_en"; lv, left = {}, set(keys)
    ns = sorted(int(f[1:4]) for f in os.listdir(os.path.join(W, base, "topics")) if re.match(r"T\d{3}\.json$", f))
    for n in ns:
        if not left: break
        if topics and n not in topics: continue
        t = json.load(open(os.path.join(W, base, "topics", f"T{n:03d}.json"))); blob = [json.dumps(t, ensure_ascii=False)]
        for sub in (os.path.join(W, "data", "tx", tl, f"T{n:03d}.json"), os.path.join(W, base, "gram", f"T{n:03d}.json")):
            if os.path.exists(sub): blob.append(open(sub).read())
        b = flat(" ".join(blob)); level = (t.get("level") or "A2").split("-")[0]
        for k in [k for k in left if k in b]: lv[k] = level; left.discard(k)
    for k in left: lv[k] = "A2"
    return lv

def lex_items(tl):
    """все слова словаря A1–B2, которые сейчас озвучены в lex/ (тот же отбор, что lex.todo(), но без пропуска готовых — это перезапись)."""
    from lex import cyrb53, vkey
    d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json"))); have = json.load(open(os.path.join(W, "audio", tl, "index.json")))
    seen, out = set(), []
    for e in d["L"]:
        lem, lv = e[0], e[1]
        if lv not in LEVELS_LEX or not (e[2] or e[3]): continue
        k = vkey(lem)
        if not k or k in seen or k in have or len(k) > 40 or len(k.split()) > 3 or re.search(r"[0-9]", k): continue
        seen.add(k); out.append((k, lem, lv, cyrb53(k)))
    return out

def ex_items(tl):
    """папка ex/ (exs.py, чат «Розморозка» 23.12): предложения банка примеров (words/data/exs) и слова пути с артиклем (words/data/sprint).
    Имена файлов — cyrb53(vkey(текст)); какие есть — words/audio/<язык>/ex.json (или сама папка ex/). Текст восстанавливается по имени из тех же источников,
    что у exs.py. Голос: предложения — f/m по очереди (как exs.py), слова — f. Уровень предложений — A2 (пути 0–A2), слова — без «как диктор»."""
    import glob
    from lex import cyrb53, vkey
    d = os.path.join(W, "audio", tl, "ex"); ix = os.path.join(W, "audio", tl, "ex.json")
    have = set(json.load(open(ix))) if os.path.exists(ix) else set(f[:-4] for f in os.listdir(d)) if os.path.isdir(d) else set()
    if not have: return []
    # 24.12 (15:40): тексты и голоса (f / m) — ровно те, которыми записаны нынешние файлы (все прежние exs_list_*.json из истории main → g3_ex_texts_<язык>.json);
    #   раньше для DE 273 и EN 1279 записей текст не находился, а f / m расходился с сайтом
    kn = os.path.join(HERE, f"g3_ex_texts_{tl}.json"); known = json.load(open(kn)) if os.path.exists(kn) else {}
    cand = {}
    for f in sorted(glob.glob(os.path.join(W, "data", "exs", tl, "*.json"))):
        for es in json.load(open(f)).values():
            for e in es: cand.setdefault(cyrb53(vkey(e[0])), (e[0], "s"))
    for f in sorted(glob.glob(os.path.join(W, "data", "sprint", f"{tl}_*.json"))):
        for r in json.load(open(f)).get("w", []):
            w = re.sub(r"\s*\((?!s\)).*?\)", "", r[0]).strip()
            if w: cand.setdefault(cyrb53(vkey(w)), (w, "w"))
            if len(r) > 4 and r[4]: cand.setdefault(cyrb53(vkey(r[4])), (r[4], "s"))
    # 24.12 (запуск 15:20): ядро B2–C1 (exs.py mkcore) — слова без скобок вовсе и предложения из tools/ex/<язык>_5*.txt
    for f in sorted(glob.glob(os.path.join(W, "data", "sprint", f"{tl}_*.json"))):
        for r in json.load(open(f)).get("w", []):
            w = re.sub(r"\s*\(.*?\)", "", r[0]).strip()
            if w: cand.setdefault(cyrb53(vkey(w)), (w, "w"))
    try:
        sys.path.insert(0, os.path.join(W, "..", "tools")); from ex_multi import parse
        for f in sorted(glob.glob(os.path.join(W, "..", "tools", "ex", f"{tl}_*.txt"))):
            for l in open(f, encoding="utf8"):
                if " | " in l and l[0] != "#":
                    for x in parse(l.strip())[0]: cand.setdefault(cyrb53(vkey(x[1])), (x[1], "s"))
    except Exception as e: print("⚠ tools/ex:", e, file=sys.stderr)
    # тексты и голос из списков озвучки и переозвучки (чат «Розморозка») — тексты и голос из списков озвучки tools/voice/exs_list_*.json в main
    #   (без них EN не находилось 1279 из 5669, DE 273 из 11781).
    lists = {}
    for f in sorted(glob.glob(os.path.join(W, "..", "tools", "voice", f"exs_list_{tl}*.json"))):
        for r in json.load(open(f)):
            if len(r) >= 2 and r[0] not in cand: lists.setdefault(r[0], (r[1], r[2] if len(r) > 2 and r[2] in ("f", "m") else "f"))
    # последний запас: любая строка из данных сайта этого языка (words/data/**: exs, groza, wk, sprint, gram…) и полей tools/ex/*.txt с тем же ключом vkey —
    #   тот же ключ = тот же произносимый текст. 24.12: без этого EN не находилось 1279 из 5669, DE 271 из 11781.
    left = set(h for h in have if h not in cand and h not in lists)
    if left:
        def walk(o):
            if not left: return
            if isinstance(o, str):
                for t in {o, re.sub(r"\s*\(.*?\)", "", o).strip(), re.sub(r"\s*\((?!s\)).*?\)", "", o).strip()}:
                    h = cyrb53(vkey(t))
                    if h in left: left.discard(h); lists[h] = (t, "f")
            elif isinstance(o, list): [walk(x) for x in o]
            elif isinstance(o, dict): [walk(k) or walk(v) for k, v in o.items()]
        for f in sorted(glob.glob(os.path.join(W, "data", "**", "*.json"), recursive=True)):
            if f"/{tl}/" in f or os.path.basename(f).startswith(f"{tl}_") or os.path.basename(f) == f"{tl}.json":
                try: walk(json.load(open(f)))
                except Exception: pass
        for f in sorted(glob.glob(os.path.join(W, "..", "tools", "ex", "*.txt"))):
            for l in open(f, encoding="utf8"): walk(re.split(r"\s*\|\s*", l.strip()))
        k = 0
        for h, (t, v) in list(lists.items()):
            if len(t.split()) > 2 and h in have and h not in cand: lists[h] = (t, "m" if k % 2 else "f"); k += 1
    out, ns, miss = [], 0, []
    for h in sorted(have):
        if h in known: out.append((h, *known[h])); continue
        if h not in cand:
            if h in lists: out.append((h, lists[h][0], lists[h][1]))
            else: miss.append(h)
            continue
        text, k = cand[h]
        if k == "s": out.append((h, text, "m" if ns % 2 else "f")); ns += 1
        else: out.append((h, text, "f"))
    if miss: print(f"⚠ ex/{tl}: текст не найден для {len(miss)} из {len(have)} записей (данные exs/sprint не те, что при озвучке) — их не перезаписываем", file=sys.stderr)
    return out

def plan(tl, n, outdir, only=None, topics=None, mx=None, ids=None, start=0):
    T = json.load(open(os.path.join(HERE, f"texts_{tl}.json"))); items = []
    if only in (None, "themes"):
        lv = theme_levels(tl, list(T), topics)
        for k, text in T.items():
            if topics and lv.get(k) is None: continue
            for sx in ("f", "m"):
                items.append([f"{tl}_{sx}_{vid(k)}", text, sx, lv[k], f"{tl}/{sx}/{vid(k)}.mp3", KBPS])
    if only in (None, "lex"):
        for k, lem, lv, h in lex_items(tl):
            items.append([f"{tl}_lex_{h}", lem, "f", lv, f"{tl}/lex/{h}.mp3", KBPS])
    if only in (None, "ex"):
        for h, text, v in ex_items(tl):
            items.append([f"{tl}_ex_{h}", text, v, "A2", f"{tl}/ex/{h}.mp3", KBPS])
    if ids: items = [x for x in items if x[0] in ids]      # --ids FILE: только недостающее (список id из check/missing)
    if mx: items = items[:mx]
    # части — по очереди (i::n): длинные фразы тем и короткие слова поровну на каждой машине
    os.makedirs(outdir, exist_ok=True)
    for i in range(n): json.dump(items[i::n], open(os.path.join(outdir, f"part_{tl}_{start + i:03d}.json"), "w"), ensure_ascii=False)
    from collections import Counter
    print(tl, len(items), "записей:", dict(Counter(x[4].split("/")[1] for x in items)), "уровни:", dict(Counter(x[3] for x in items)), "→", n, "частей")
    return items

def pack(wavdir, lst, site):
    import soundfile as sf
    import g3_dictor
    from build import FILTER_LV; from g3_guard import level as even      # 24.12: ровная громкость вместо loudnorm
    L = json.load(open(lst)); meta = {}
    for f in os.listdir(wavdir):
        if f.startswith("meta_") and f.endswith(".json"): meta.update(json.load(open(os.path.join(wavdir, f))))
    rep = {"ok": 0, "missing": [], "error": []}
    for iid, text, v, level, rel, kbps in L:
        src = os.path.join(wavdir, iid + ".wav")
        if not os.path.exists(src): rep["missing"].append(iid); continue
        try:
            a, sr = sf.read(src, dtype="float32")
            if len(text.split()) > 2: a, _ = g3_dictor.shape(a, sr, iid[:2], level, v)
            dst = os.path.join(site, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
            with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
                sf.write(tmp.name, even(a, sr), sr)
                if os.environ.get("RAW"):      # 29.12: исходник без сжатия — чтобы больше не озвучивать заново ради качества файла
                    r = os.path.join(os.environ["RAW"], rel[:-4] + ".flac"); os.makedirs(os.path.dirname(r), exist_ok=True); sf.write(r, a, sr, subtype="PCM_16")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-af", FILTER_LV, "-ac", "1", "-ar", "24000",
                                "-c:a", "libmp3lame", "-b:a", f"{kbps}k", dst], check=True)
            rep["ok"] += 1
        except Exception as e:
            rep["error"].append([iid, str(e)[:200]])
    m = [meta[i[0]] for i in L if i[0] in meta and "per" in meta[i[0]]]
    rep["per_mean"] = round(sum(x["per"] for x in m) / len(m), 4) if m else None
    rep["takes_mean"] = round(sum(len(x.get("takes", [1])) for x in m) / len(m), 2) if m else None
    os.makedirs(site, exist_ok=True)
    json.dump(rep, open(os.path.join(site, "pack_" + os.path.basename(lst)), "w"), ensure_ascii=False, indent=0)
    print("готово", rep["ok"], "из", len(L), "; нет записи", len(rep["missing"]), "; ошибок", len(rep["error"]), "; PER", rep["per_mean"], "; дублей", rep["takes_mean"])

def cover(site, tl):
    T = json.load(open(os.path.join(HERE, f"texts_{tl}.json")))
    ok = lambda rel: os.path.exists(os.path.join(site, rel))
    pairs = sum(ok(f"{tl}/f/{vid(k)}.mp3") and ok(f"{tl}/m/{vid(k)}.mp3") for k in T)
    lx = lex_items(tl); nl = sum(ok(f"{tl}/lex/{h}.mp3") for *_, h in lx)
    ex = ex_items(tl); ne = sum(ok(f"{tl}/ex/{h}.mp3") for h, *_ in ex)
    print(f"{tl}: темы — пар f+m {pairs} из {len(T)}; словарь {nl} из {len(lx)}; примеры ex/ {ne} из {len(ex)}")

def main():
    a = sys.argv[1:]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if a[0] == "plan":
        tp = opt("--topics"); topics = None
        if tp: lo, _, hi = tp.partition("-"); topics = set(range(int(lo), int(hi or lo) + 1))
        plan(a[1], int(a[2]), a[3], opt("--only"), topics, int(opt("--max")) if opt("--max") else None, set(json.load(open(opt("--ids")))) if opt("--ids") else None, int(opt("--start") or 0))
    elif a[0] == "pack": pack(a[1], a[2], a[3])
    elif a[0] == "cover": cover(a[1], a[2])
    else: raise SystemExit(__doc__)

if __name__ == "__main__":
    main()
