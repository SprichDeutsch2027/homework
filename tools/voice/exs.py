#!/usr/bin/env python3
"""Озвучка предложений и слов банка примеров (words/data/exs → ❄ «Розморозка», 23.12.2026, преподаватель: «проследи, чтоб озвучка слов и предложений была хорошей»).
   python3 tools/voice/exs.py list           → tools/voice/exs_list_<de|en>.json: [[имя файла, текст, f|m]…] — предложения слов пути без записи (LIM ниже)
   python3 tools/voice/exs.py words          → exs_list_<de|en>w.json: слова пути A1–B1 целиком, с артиклем
   python3 tools/voice/exs.py index          → words/audio/<язык>/ex.json — список записей для say.js (после добавления mp3)
   python3 tools/voice/exs.py de 3 10 OUT    → часть 3 из 10 в папку OUT (GitHub Actions: .github/workflows/voice-exs.yml, запуск — правка tools/voice/exs_run.txt в ветке feat/…)
Файл: words/audio/<язык>/ex/<cyrb53(ключ)>.mp3 (ключ — vkey, как у словаря), 64 кбит/с. Голос — нынешний голос сайта (voices.json), женский и мужской поровну.
Проверка: Whisper small слышит то же предложение (≥ 0,9; до 4 дублей), нет лишнего звука после паузы в конце, темп 1,6–9 слогов/с (быстрее 6,6 — замедляем до 6,2). Не прошло — файла нет, тренажёр скажет голосом браузера.
Готовые записи отмечает tools/ex_build.py (7-е поле примера)."""
import difflib, glob, json, os, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", ".."); sys.path.insert(0, HERE)
from lex import cyrb53, vkey
LIM = {"de": {"0": 4, "A1": 4, "A2": 3, "B1": 1}, "en": {"0": 4, "A1": 4, "A2": 3, "B1": 1}}
ART = re.compile(r"^(der|die|das|to|the|an?)\s+", re.I)

def mklist():
    need()
    for tl, lim in LIM.items():
        E = {}; [E.update(json.load(open(f))) for f in glob.glob(f"{R}/words/data/exs/{tl}/*.json")]; have = json.load(open(f"{R}/words/audio/{tl}/index.json")); out, seen = [], set()
        for lv, n in lim.items():
            for r in json.load(open(f"{R}/words/data/sprint/{tl}_{lv}.json"))["w"]:
                for s in [e[0] for e in E.get(ART.sub("", r[0]).strip().lower(), [])][:n] + ([r[4]] if r[4] else []):
                    k = vkey(s)
                    if k in seen or k in have or not 2 < len(s.split()) < 15: continue
                    seen.add(k); h = cyrb53(k)
                    if not os.path.exists(f"{R}/words/audio/{tl}/ex/{h}.mp3"): out.append([h, s, "m" if len(out) % 2 else "f"])
        json.dump(out, open(f"{HERE}/exs_list_{tl}.json", "w"), ensure_ascii=False, separators=(",", ":")); print(tl, len(out), "предложений,", sum(len(x[1]) for x in out), "символов")

def mkwords():      # слова пути A1–B1 целиком, с артиклем («der Vertrag») — у кого нет записи темы; играет и Корзинка
    need()
    lx = {t: {f[:-4] for f in os.listdir(f"{R}/words/audio/{t}/lex")} for t in ("de", "en")}
    for tl in ("de", "en"):
        have = json.load(open(f"{R}/words/audio/{tl}/index.json")); out, seen = [], set()
        for lv in ("0", "A1", "A2", "B1"):
            for r in json.load(open(f"{R}/words/data/sprint/{tl}_{lv}.json"))["w"]:
                w = re.sub(r"\s*\((?!s\)).*?\)", "", r[0]).strip(); k = vkey(w)
                if k != vkey(r[0]) or not k or k in seen or k in have or re.search(r"[/…]|\.\.\.", w) or cyrb53(k) in lx[tl]: continue
                seen.add(k); h = cyrb53(k)
                if not os.path.exists(f"{R}/words/audio/{tl}/ex/{h}.mp3"): out.append([h, w, "f"])
        json.dump(out, open(f"{HERE}/exs_list_{tl}w.json", "w"), ensure_ascii=False, separators=(",", ":")); print(tl, "слов:", len(out))

def mkcore():       # 24.12: ядро B2–C1 — слова и выражения без записи (…3w) и предложения, написанные для них (…3)
    need()
    sys.path.insert(0, f"{R}/tools"); from ex_multi import parse
    for tl, FS in (("de", ("de_5f", "de_5g")), ("en", ("en_5d",))):
        IX = json.load(open(f"{R}/words/audio/{tl}/index.json")); A = f"{R}/words/audio/{tl}/"; ok = lambda k: k in IX or any(os.path.exists(f"{A}{d}/{cyrb53(k)}.mp3") for d in ("ex", "lex")); S, W = {}, {}
        for f in FS:
            for l in open(f"{R}/tools/ex/{f}.txt", encoding="utf8"):
                if " | " in l and l[0] != "#":
                    for x in parse(l.strip())[0]: S[vkey(x[1])] = x[1]
        for lv in ("B2", "C1"):
            d = json.load(open(f"{R}/words/data/sprint/{tl}_{lv}.json"))
            for r in d["w"][:d["core"]]:
                w = re.sub(r"\s*\(.*?\)", "", r[0]).strip(); k = vkey(w); b = ART.sub("", k)
                if not re.search(r"[/…]|\.\.\.", w) and not ok(k) and not (b != k and ok(b)): W[k] = w
                if r[4] and tl == "de" and len(r[4].split()) < 15: S.setdefault(vkey(r[4]), r[4])
        Z = [[cyrb53(k), s, "m" if i % 2 else "f"] for i, (k, s) in enumerate(S.items()) if not ok(k)]; Y = [[cyrb53(k), w, "f"] for k, w in W.items()]
        for n, L in ((f"{tl}3", Z), (f"{tl}3w", Y)): json.dump(L, open(f"{HERE}/exs_list_{n}.json", "w"), ensure_ascii=False, separators=(",", ":")); print(n, len(L), L[:3])

def mkforms():      # 24.12: 🔥 Кузница (forge.js) — цепочка трёх форм и предложения глаголов и предлогов (…4)
    ex = lambda e: re.sub(r"[{}]", "", e["p"] + e["f"] + e["q"])
    for tl in ("de", "en"):
        D = json.load(open(f"{R}/words/data/forms/{tl}.json")); have = json.load(open(f"{R}/words/audio/{tl}/ex.json")); S = {}
        for v in D["verbs"]:
            c = f"{v['i']}, {v['p']}, {'ist' if 's' in v['a'] else 'hat'} {v['q']}" if tl == "de" else f"{v['i']}, {v['p'].replace('/', ', ')}, {v['q']}"
            for x in [c] + [ex(e) for e in v["x"]]: S.setdefault(vkey(x), x)
        for r in D["prep"]: S.setdefault(vkey(ex(r["x"])), ex(r["x"]))
        L = [[cyrb53(k), x, "m" if i % 2 else "f"] for i, (k, x) in enumerate(S.items()) if cyrb53(k) not in have]
        json.dump(L, open(f"{HERE}/exs_list_{tl}4.json", "w"), ensure_ascii=False, separators=(",", ":")); print(f"{tl}4", len(L), L[:3])

def need():         # 25.12: записи живут в ветке audio, в main их нет
    if not all(os.path.isdir(f"{R}/words/audio/{t}/ex") and len(os.listdir(f"{R}/words/audio/{t}/ex")) > 1000 for t in ("de", "en")): sys.exit("нет записей рядом: сначала python3 tools/audio/push.py --pull")

def index():        # words/audio/<язык>/ex.json — какие записи есть (их ищет say.js)
    need()
    for tl in ("de", "en"):
        L = sorted(f[:-4] for f in os.listdir(f"{R}/words/audio/{tl}/ex") if f.endswith(".mp3")) if os.path.isdir(f"{R}/words/audio/{tl}/ex") else []
        json.dump(L, open(f"{R}/words/audio/{tl}/ex.json", "w"), separators=(",", ":")); print(tl, "записей:", len(L))

def tail(a, sr, gap=.24):       # короткий звук (< 0,5 с) после паузы в самом конце → место обрезки, с
    import numpy as np
    h = int(sr * .01); e = np.array([np.sqrt(np.mean(a[i:i + h] ** 2) + 1e-12) for i in range(0, len(a) - h, h)]); v = e > e.max() * 10 ** (-30 / 20); idx = np.where(v)[0]
    if len(idx) < 5: return None
    run = np.split(idx, np.where(np.diff(idx) > gap / .01)[0] + 1)
    return (run[-2][-1] + 6) * .01 if len(run) > 1 and len(run[-1]) < 50 else None

NUM = {"de": "null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf".split(), "en": "zero one two three four five six seven eight nine ten eleven twelve".split()}
def num(m, tl):     # Whisper пишет числа цифрами: «dreißig» → «30», «75.», «7,35»
    try:
        from num2words import num2words
        return num2words(int(m[1]), lang=tl, to="ordinal" if m[2] else "cardinal") + ("" if not m[2] else " ")
    except Exception: return NUM[tl][int(m[1])] if int(m[1]) < 13 else m[1]
def norm(s, tl): return re.sub(r"[^a-z0-9äöü]", "", re.sub(r"\b(\d+)(\.(?= \w)|st\b|nd\b|rd\b|th\b)?", lambda m: num(m, tl), s.lower()).replace("ß", "ss"))

def main(lst, i, n, out):
    tl = lst[:2]; word = lst.endswith("w")
    import numpy as np, scipy.signal as ss, soundfile as sf
    from build import engine, tts_text, FILTER, VOICES
    from faster_whisper import WhisperModel
    L = json.load(open(f"{HERE}/exs_list_{lst}.json"))[i::n]; os.makedirs(out, exist_ok=True); wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "4"))); t0 = time.time(); rep = []
    for z, (h, text, sx) in enumerate(L):
        f = engine(*VOICES[tl][sx]); best = None; want = norm(text, tl); syl = max(1, len(re.findall(r"[aeiouyäöü]+", text.lower())))
        for k in range(9 if lst.endswith("qw") else 5 if word else 4):
            a, sr = f(tts_text(text) + ("." if word and not re.search(r"[.!?]$", text) else "")); a = np.asarray(a, np.float32); idx = np.where(np.abs(a) > .012)[0]
            if len(idx) < sr * .2: continue
            a = a[max(0, idx[0] - int(.04 * sr)):idx[-1] + int(.1 * sr)]; c = tail(a, sr, .16 if word else .24)
            if c: a = a[:int(c * sr)].copy(); m = int(.03 * sr); a[-m:] *= np.linspace(1, 0, m)
            x = ss.resample_poly(a, 16000, sr).astype(np.float32); heard = " ".join(s.text for s in wm.transcribe(x, language=tl, beam_size=5, condition_on_previous_text=False)[0]); sim = difflib.SequenceMatcher(None, norm(heard, tl), want, autojunk=False).ratio(); rate = syl / (len(a) / sr); ok = 1.6 <= rate <= 9; q = (ok, not c, sim)
            if ok and sim >= .97 and not c: best = (q, a, sr, heard, rate); break
            if not best or (ok, sim - (.03 if c else 0)) > (best[0][0], best[0][2] - (0 if best[0][1] else .03)): best = (q, a, sr, heard, rate)
        good = bool(best and best[0][0] and best[0][2] >= .9); rep.append([h, text, sx, round(best[0][2], 3) if best else 0, round(best[4], 1) if best else 0, "" if good else "ПРОПУСК: " + (best[3] if best else "")])
        if good:
            with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
                sf.write(tmp.name, best[1], best[2]); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-af", (f"atempo={max(.75, 6.2 / best[4]):.3f}," if best[4] > 6.6 else "") + FILTER, "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "128k", f"{out}/{h}.mp3"], check=True)
        if z % 20 == 19: print(tl, i, z + 1, "/", len(L), round(time.time() - t0), "с, пропущено", sum(1 for r in rep if r[5]), flush=True)
    json.dump(rep, open(f"{out}/rep_{lst}_{i}.json", "w"), ensure_ascii=False)

if __name__ == "__main__":
    a = sys.argv[1:]; mklist() if a[0] == "list" else mkwords() if a[0] == "words" else mkcore() if a[0] == "core" else mkforms() if a[0] == "forms" else index() if a[0] == "index" else main(a[0], int(a[1]), int(a[2]), a[3])
