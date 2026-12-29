#!/usr/bin/env python3
"""🎧 Записи уроков и домашних тестов — новым голосом преподавателя (v5, Sprich-Stimme) на машинах GitHub (25.12.2026, преподаватель: «подключать новый движок ко всему, что на сайте»).
Кредитов Claude не тратит: .github/workflows/lesson-voice.yml запускается сам, когда в main приходит урок или тест.
Урок выходит сразу: вместо записей — «заготовки» (тишина с текстом внутри, метка «sdv0:», tools/lesson_tts.py), до готовности их читает голос браузера (site.js). Где лежит запись, не важно:
вшита в страницу (part1–3.html, тест в корне) или файлом (read_N.mp3, talk_*.mp3). Замена — байт в байт на том же месте, комментарий становится «sdv5:».
   lesson_v5.py scan [--root .]                 → что ждёт озвучки (код 0 — есть, 3 — нечего)
   lesson_v5.py next BASE FILE                  → FILE: следующие реплики [[id, текст, f|m]] для g3_synth.py (новые уроки — первыми); BASE/wav — готовые реплики, BASE/out — готовые записи
   lesson_v5.py build WAVDIR OUT                → OUT/<хеш записи>.mp3 (паузы и громкость — как в lesson_tts.py; тон и темп не меняются) + <хеш>.json (проверка)
   lesson_v5.py apply OUT                       → подставить в страницы рабочей папки; напечатать, что изменилось
Проверка — Whisper large-v3-turbo (дубли выбирал small): узнал меньше 0,85 — ещё две попытки новыми дублями, потом лучшая из трёх (≥ 0,6).
Скорость: на странице, где все записи новые, проигрыватель играет ×1 (раньше A1–A2 — ×0,9): преподаватель 24.12 — «без замедления»; 🐢 остаётся.
Голоса: f, m — v5 (принят преподавателем); f2, m2 — те же, а если в одной записи говорят двое одного пола — вторые голоса той же семьи (папка second в lesson-voice.yml: DE f1 и m2, EN ef1 и em6)."""
import base64, difflib, glob, hashlib, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, HERE)
from lesson_tts import sentences, text_tag, tts_text
ROOT = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else "."
TAG = re.compile(rb"sdv([05]?):([A-Za-z0-9+/=]+)"); B64 = re.compile(r"data:audio/(?:mpeg|mp3);base64,([A-Za-z0-9+/=]+)")
def tag(b):      # → (готова ли, язык, пункт) или None
    m = TAG.search(b[:60000])
    if not m: return None
    try: d = json.loads(base64.b64decode(m[2])); return m[1] == b"5", d["l"][:2], d["i"]
    except Exception: return None
key = lambda lang, it: hashlib.md5(json.dumps([lang, it["lines"], it.get("slow"), it.get("long")], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
def can(it):
    return {ln.get("sp", "f") for ln in it["lines"]} <= {"f", "m", "f2", "m2"}
def who(it, ln):      # второй голос — только когда в одной записи говорят двое одного пола
    v = ln.get("sp", "f"); return v if len(v) > 1 and v[0] in {x.get("sp", "f") for x in it["lines"]} else v[0]
def side(d):      # «Читай далі» и «Розмова»: тексты лежат рядом — озвучиваются и записи без метки
    o = {}
    for n in ("read", "talk"):
        p = f"{d}/{n}.json"
        if os.path.exists(p):
            try: A = __import__(n + "_build").audio(json.load(open(p, encoding="utf-8")))
            except Exception as e: print("⚠", p, e); continue
            for it in A["items"]: o[f"{d}/{it['id']}.mp3"] = (A["lang"][:2], it)
    return o
def scan():      # → [(файл, язык, пункт, хеш)] — ждут озвучки
    W = []
    for p in sorted(glob.glob(f"{ROOT}/*.html") + glob.glob(f"{ROOT}/lessons/*/*.html")):
        s = open(p, encoding="utf-8", errors="ignore").read()
        for m in B64.finditer(s):
            t = tag(base64.b64decode(m[1][:80000]))
            if t and not t[0] and can(t[2]): W.append((p, t[1], t[2], key(t[1], t[2])))
    for d in sorted(glob.glob(f"{ROOT}/lessons/*/")):
        for p, (lang, it) in side(d.rstrip("/")).items():
            if can(it) and not (os.path.exists(p) and (t := tag(open(p, "rb").read())) and t[0]): W.append((p, lang, it, key(lang, it)))
    D = lambda p: (re.findall(r"\d{4}-\d\d-\d\d", p) or ["0"])[-1]
    return sorted(W, key=lambda w: (D(w[0]), not re.search(r"(read|talk)_\w+\.mp3$", w[0])), reverse=True)      # новые уроки — первыми, «Читай далі» — после частей урока
def parts(t):      # реплика целиком — живее; длинная — по предложениям, до 160 букв
    o = []
    for s in sentences(t):
        if o and len(o[-1]) + len(s) < 160: o[-1] += " " + s
        else: o.append(s)
    return o or [t]
def units(lang, it): return [(ln, [(hashlib.md5(f"{lang}|{who(it, ln)}|{p}".encode()).hexdigest()[:12], p) for p in (sentences(ln["t"]) if it.get("slow") else parts(ln["t"]))]) for ln in it["lines"]]
def items():
    S = {}
    for p, lang, it, h in scan(): S.setdefault(h, (lang, it))
    return S
def nxt(base, f):      # следующий кусок работы: реплики самых новых уроков, до 12 штук и 500 букв, один язык → f; печатает язык и « 2» для вторых голосов (пусто — всё сделано)
    from collections import Counter
    mp = f"{base}/miss.txt"; bad = {h for h, n in Counter(open(mp).read().split() if os.path.exists(mp) else []).items() if n > 1}; tl, C, k = "", {}, 0
    for lang, it in items().values():
        if tl and lang != tl.split()[0] or final(f"{base}/out", key(lang, it)): continue
        U = [(h, p, who(it, ln)) for ln, P in units(lang, it) for h, p in P]
        if any(h in bad for h, _, _ in U): continue
        for h, p, v in U:
            if os.path.exists(f"{base}/wav/{h}.wav") or h in C or tl and tl.endswith(" 2") != (len(v) > 1): continue      # вторые голоса — отдельным куском (свои образцы)
            if C and (len(C) >= 12 or k + len(p) > 500): break
            tl = lang + (" 2" if len(v) > 1 else ""); C[h] = [h, p, v[0]]; k += len(p)
        else: continue
        break
    json.dump(list(C.values()), open(f, "w"), ensure_ascii=False); print(tl)
def missed(base, f): open(f"{base}/miss.txt", "a").write("".join(x[0] + "\n" for x in json.load(open(f)) if not os.path.exists(f"{base}/wav/{x[0]}.wav")))
def final(out, h):      # запись готова или три попытки уже были
    try: j = json.load(open(f"{out}/{h}.json")); return j["ok"] or j.get("n", 3) >= 3
    except Exception: return False
def build(wd, out):
    import numpy as np, soundfile as sf
    from faster_whisper import WhisperModel
    from num2words import num2words
    os.makedirs(out, exist_ok=True); wm = None
    def norm(x, lang):
        x = re.sub(r"\b(\d+)\.(?=\s+[A-ZÄÖÜ])", lambda m: num2words(int(m[1]), lang=lang, to="ordinal") + ("n" if lang == "de" else ""), x); x = re.sub(r"\d+", lambda m: num2words(int(m[0]), lang=lang), x)
        return re.sub(r"[^\wäöüß]", "", x.lower()).replace("ß", "ss")
    def trim(w, sr):
        i = np.where(np.abs(w) > .012)[0]; return w[max(i[0] - int(.03 * sr), 0):i[-1] + int(.08 * sr)] if len(i) else w
    for H, (lang, it) in items().items():
        if final(out, H): continue
        old = json.load(open(f"{out}/{H}.json")) if os.path.exists(f"{out}/{H}.json") else {"n": 0, "s": 0}
        seg, cue, prev, sr, miss = [], [], None, 24000, None; gap = .6 if it.get("slow") or it.get("long") else .35
        for ln, P in units(lang, it):
            W = []
            for h, p in P:
                f = f"{wd}/{h}.wav"
                if not os.path.exists(f): miss = p; break
                a, sr = sf.read(f, dtype="float32"); W += ([np.zeros(int(gap * sr), "f")] if W else []) + [trim(a, sr)]
            if miss: break
            x = np.concatenate(W); sp = ln.get("sp", "f")
            if prev is not None: seg.append(np.zeros(int((.7 if sp != prev else .45) * sr), "f"))
            if ln.get("you"): t0 = sum(map(len, seg)) / sr; gp = round(len(x) / sr * 1.5 + 1, 2); cue.append([round(t0 + .15, 2), round(t0 + .15 + gp, 2)]); seg.append(np.zeros(int(gp * sr), "f"))
            seg.append(x); prev = sp
        if miss: continue
        w = np.concatenate(seg); mp = f"{out}/{H}.new.mp3"
        with tempfile.TemporaryDirectory() as t:
            sf.write(f"{t}/a.wav", w, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{t}/a.wav", "-af", "adelay=150,loudnorm=I=-18:TP=-2:LRA=11,apad=pad_dur=0.3", "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "128k", *text_tag(it, lang, "sdv5"), mp], check=True)
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        wm = wm or WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "4")))
        heard = " ".join(s.text.strip() for s in wm.transcribe(a, language=lang, beam_size=5, condition_on_previous_text=False)[0]); text = " ".join(tts_text(ln["t"], lang) for ln in it["lines"])
        s = round(difflib.SequenceMatcher(None, norm(heard, lang), norm(text, lang), autojunk=False).ratio(), 3)
        n = old["n"] + 1; new = {"s": s, "id": it["id"], "cue": cue, "sek": round(len(w) / sr, 1), "heard": heard, "text": text}
        if s > old["s"]: os.replace(mp, mp.replace(".new", "")); old = new
        else: os.remove(mp)
        ok = old["s"] >= .85 or n >= 3 and old["s"] >= .6      # 25.12: другой записи больше нет (урок выходит без Pocket TTS) — после трёх попыток берём лучшую
        json.dump({**old, "ok": ok, "n": n}, open(f"{out}/{H}.json", "w"), ensure_ascii=False); print("✓" if ok else "✗", it["id"], s, heard[:90], flush=True)
        if not ok and n < 3: [os.remove(f"{wd}/{h}.wav") for _, P in units(lang, it) for h, _ in P if os.path.exists(f"{wd}/{h}.wav")]      # ещё раз — новыми дублями
def ready(out, h):
    try: j = json.load(open(f"{out}/{h}.json"))
    except Exception: return None
    return j if j["ok"] and os.path.exists(f"{out}/{h}.mp3") else None
def apply(out):
    n = 0
    for p in sorted(glob.glob(f"{ROOT}/*.html") + glob.glob(f"{ROOT}/lessons/*/*.html")):
        s = s0 = open(p, encoding="utf-8", errors="surrogateescape").read()
        if "data:audio/" not in s: continue
        Q, st = {}, [0, 0]      # новые «караоке»-паузы; [новых, прежних] записей на странице
        def rep(m):
            nonlocal n
            t = tag(base64.b64decode(m[1][:80000])); j = t and not t[0] and can(t[2]) and ready(out, key(t[1], t[2]))
            st[0 if j or t and t[0] else 1] += 1
            if not j: return m[0]
            n += 1
            if j["cue"]: Q[t[2]["id"]] = j["cue"]
            return "data:audio/mpeg;base64," + base64.b64encode(open(f"{out}/{key(t[1], t[2])}.mp3", "rb").read()).decode()
        s = B64.sub(rep, s)
        if s == s0: continue
        m = re.search(r'(<script type="application/json" id="au-data">)(.*?)(</script>)', s, re.S)
        if m:
            d = json.loads(m[2].replace("<\\/", "</")); d.setdefault("q", {}).update({k: v for k, v in Q.items() if k in d["a"]})
            if not st[1]: d["rate"] = 1.0
            s = s[:m.start(2)] + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + s[m.end(2):]
        elif not st[1]: s = re.sub(r'("auRate":\s*)0?\.\d+', r"\g<1>1", s)
        open(p, "w", encoding="utf-8", errors="surrogateescape").write(s); print(f"{p}: новых {st[0]}, прежних {st[1]}")
    for d in sorted(glob.glob(f"{ROOT}/lessons/*/")):
        d = d.rstrip("/"); C = {}
        for p, (lang, it) in side(d).items():
            t = tag(open(p, "rb").read()) if os.path.exists(p) else None; h = key(lang, it); w = os.path.basename(p).split("_")[0]; c = C.setdefault(w, [0, 0, 0])
            if t and t[0]: c[0] += 1; continue
            if can(it) and ready(out, h): open(p, "wb").write(open(f"{out}/{h}.mp3", "rb").read()); c[0] += 1; c[2] += 1; n += 1
            else: c[1] += 1
        if any(c[2] for c in C.values()):      # сбросить память браузера и играть без замедления (lesen.html, talk.html)
            mp = f"{d}/meta.json"; me = json.load(open(mp, encoding="utf-8")); raw = open(mp, encoding="utf-8").read(); ind = re.match(r"\{\n( +)", raw)
            for w, c in C.items():
                if c[2] and isinstance(me.get(w), dict):
                    P = [os.path.exists(p) for p in side(d) if os.path.basename(p).startswith(w)]; me[w]["a"] = next((i for i, x in enumerate(P) if not x), len(P)) if w == "read" else len(P) if all(P) else 0
                    me[w]["v"] = me[w].get("v", 1) + 1; me[w]["n"] = 0 if c[1] else 1; print(f"{d}/{w}: новых {c[0]}, прежних {c[1]}")
            json.dump(me, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=len(ind[1]) if ind else None, separators=None if ind else ((",", ":") if '":"' in raw else None))
    print("заменено записей:", n)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "scan":
        W = scan(); [print(p, it["id"]) for p, _, it, _ in W]; print("ждут озвучки:", len(W), "· разных:", len({w[3] for w in W})); sys.exit(0 if W else 3)
    {"next": lambda: nxt(sys.argv[2], sys.argv[3]), "missed": lambda: missed(sys.argv[2], sys.argv[3]), "build": lambda: build(sys.argv[2], sys.argv[3]), "apply": lambda: apply(sys.argv[2])}[c]()
