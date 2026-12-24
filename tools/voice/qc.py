#!/usr/bin/env python3
"""Проверка уже выложенных записей слов (24.12.2026, преподаватель: «контролировать, чтоб озвучка была хорошей — как именно решай сам»).
   python3 tools/voice/qc.py de 0 8 /tmp/out   → часть 0 из 8: qc_de_0.json — [[папка/файл, слово, что услышано small, что услышано medium, темп, причина]…] только подозрительные
   python3 tools/voice/qc.py merge ПАПКА       → tools/voice/qc_bad.json {de: {файл: слово}, en: …} и exs_list_<язык>qw.json (очередь на переозвучку exs.py)
Слушаем все записи словаря (lex/) и слова тем (f/). Запись под подозрением, если ни Whisper small, ни medium не услышали это слово (сравниваем и по звучанию: Kölner Phonetik / Metaphone — омофоны не ошибка),
темп вне 1,4–10 слогов/с или запись почти немая. GitHub Actions: .github/workflows/voice-qc.yml, запуск — правка tools/voice/qc_run.txt в ветке feat/…; на сайт ничего не пишет."""
import difflib, glob, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", ".."); sys.path.insert(0, HERE)
from lex import cyrb53, vkey
from exs import norm
ART = re.compile(r"^(der|die|das|to|the|an?)\s+", re.I)
def cologne(w):
    w = re.sub("[^a-zäöüß]", "", w.lower()).translate(str.maketrans({"ä": "a", "ö": "o", "ü": "u", "ß": "s"})).replace("ph", "f"); o = []
    for i, c in enumerate(w):
        p, n = w[i - 1] if i else "", w[i + 1] if i + 1 < len(w) else ""
        if c in "aeiouyj": d = "0"
        elif c == "h": continue
        elif c in "bp": d = "1"
        elif c in "dt": d = "8" if n and n in "csz" else "2"
        elif c in "fvw": d = "3"
        elif c in "gkq": d = "4"
        elif c == "c": d = "4" if n and n in "ahkloqrux" and p not in "sz" else "8"
        elif c == "x": d = "48"
        elif c == "l": d = "5"
        elif c in "mn": d = "6"
        elif c == "r": d = "7"
        else: d = "8"
        o.append(d)
    s = re.sub(r"(.)\1+", r"\1", "".join(o)); return s[:1] + s[1:].replace("0", "")
def words(tl):
    T = {}; X = set(os.listdir(f"{R}/words/audio/{tl}/lex")); IX = json.load(open(f"{R}/words/audio/{tl}/index.json"))
    for p in glob.glob(f"{R}/words/data/sprint/{tl}_*.json"):
        for r in json.load(open(p)).get("w", []):
            if not isinstance(r, list): continue
            for w in {r[0], ART.sub("", r[0]), re.sub(r"\s*\(.*?\)", "", r[0])}:
                k = vkey(w); h = cyrb53(k) + ".mp3"
                if h in X: T["lex/" + h] = w
                if k in IX and len(k.split()) < 4 and os.path.exists(f"{R}/words/audio/{tl}/f/{IX[k]}.mp3"): T[f"f/{IX[k]}.mp3"] = w
    return sorted(T.items())
def main(tl, i, n, out):
    import numpy as np
    from faster_whisper import WhisperModel
    if tl == "en": from jellyfish import metaphone as ph
    phon = cologne if tl == "de" else lambda s: ph(re.sub("[^a-z ]", "", s.lower())).replace(" ", "")
    th = int(os.environ.get("THREADS", "4")); ws = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=th); wm = None; L = words(tl)[i::n]; os.makedirs(out, exist_ok=True); bad = []; t0 = time.time(); print(tl, i, "записей", len(L), flush=True)
    def same(h, w):
        a, b = norm(h, tl), norm(w, tl); s = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(); pa, pb = phon(h), phon(w); return s >= .86 or bool(pa) and pa == pb or difflib.SequenceMatcher(None, pa, pb, autojunk=False).ratio() >= .9 and s >= .7, s
    def hear(m, x): return " ".join(s.text for s in m.transcribe(x, language=tl, beam_size=5, condition_on_previous_text=False, without_timestamps=True)[0]).strip()
    for z, (f, w) in enumerate(L):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{R}/words/audio/{tl}/{f}", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout; a = np.frombuffer(raw, np.float32)
        pk = float(np.abs(a).max()) if len(a) else 0; idx = np.where(np.abs(a) > .02)[0]; dur = (idx[-1] - idx[0]) / 16000 if len(idx) > 1 else 0; syl = max(1, len(re.findall(r"[aeiouyäöü]+", w.lower()))); rate = syl / dur if dur else 99
        if pk < .05 or not dur: bad.append([f, w, "", "", 0, "немая"]); continue
        x = np.concatenate([np.zeros(6400, np.float32), a, np.zeros(8000, np.float32)]); h1 = hear(ws, x); ok, s = same(h1, w); h2 = ""
        if not ok:
            wm = wm or WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=th); h2 = hear(wm, x); ok, s2 = same(h2, w)
        if not ok: bad.append([f, w, h1, h2, round(rate, 1), "не то слово"])
        elif not 1.4 <= rate <= 11: bad.append([f, w, h1, h2, round(rate, 1), "темп"])
        if z % 100 == 99: print(tl, i, z + 1, round(time.time() - t0), "с, подозрительных", len(bad), flush=True)
    json.dump(bad, open(f"{out}/qc_{tl}_{i}.json", "w"), ensure_ascii=False); print("готово", tl, i, len(L), "подозрительных", len(bad))
def merge(d):
    O = {}
    for tl in ("de", "en"):
        A = sorted(x for p in glob.glob(f"{d}/**/qc_{tl}_*.json", recursive=True) for x in json.load(open(p))); O[tl] = {x[0]: x[1:] for x in A}; Q = [[cyrb53(vkey(x[1])), x[1], "f"] for x in A if x[5] != "темп" or x[4] < 1.3 or x[4] > 11.2]      # запись словаря — на место старой, запись темы — в ex/ (она главнее)
        json.dump(Q, open(f"{HERE}/exs_list_{tl}qw.json", "w"), ensure_ascii=False, separators=(",", ":")); print(tl, "подозрительных", len(A), "на переозвучку", len(Q))
    json.dump(O, open(f"{HERE}/qc_bad.json", "w"), ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    a = sys.argv[1:]; merge(a[1]) if a[0] == "merge" else main(a[0], int(a[1]), int(a[2]), a[3])
