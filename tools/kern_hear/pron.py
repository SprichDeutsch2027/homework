#!/usr/bin/env python3
"""Sprich-Kern · произношение по звукам (16.12.2026, план «Sprich-Kern на уроках», этап 6, шаг 1 — без обучения).

Что делает: берёт слова, которые ученик сказал на уроке (дневник «слуха» data/<день>/<ученик>.jsonl — слова Whisper со временем и уверенностью,
звук фразы clips/<день>/<id>.m4a), вырезает каждое слово и распознаёт в нём ЗВУКИ (фонемы) моделью wav2vec2, обученной на фонемах
(facebook/wav2vec2-xlsr-53-espeak-cv-ft, многоязычная, ≈1,2 ГБ). Эталон — та же модель на записи этого слова из словаря сайта
(words/audio/<язык>/lex/<хеш>.mp3 — голос Sprich Deutsch): оба в одних и тех же «звуках», поэтому сравнение честное без таблиц IPA.
Разница по звукам: замена (ü → u), пропуск, лишний звук. Копится по ученику и по всем: какие звуки чаще всего не получаются, примеры слов.

  venv/bin/python tools/pron.py <папка kern> [--days 3] [--max 1200]
Запускает сам hear.py ночью, когда Mac свободен (урок начался — останавливает). Нужны torch и transformers (hear.py ставит их сам один раз).
Пишет: data/<день>/<ученик>.pron (по слову), model/pron_model.json (сводка за 30 дней), reports/<день>/pron.md (коротко — для вечернего разбора).
Честно: эталон — синтезированный голос, а модель не идеальна; поэтому смотрим только на звуки, где расхождение повторяется во многих словах.
"""
import collections, datetime, difflib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request, wave

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
K = os.path.abspath(ARGS[0] if ARGS else os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA, CLIPS, MODEL, REP = (os.path.join(K, d) for d in ("data", "clips", "model", "reports"))
CACHE = os.path.join(K, "pron"); os.makedirs(os.path.join(CACHE, "ref"), exist_ok=True)
CFG = {"pron_model": "facebook/wav2vec2-xlsr-53-espeak-cv-ft", "site": "https://sprichdeutsch2027.github.io/homework/"}
try: CFG.update(json.load(open(os.path.join(K, "kern.json"))))
except Exception: pass
def opt(name, d):
    for a in sys.argv:
        if a.startswith(f"--{name}="): return type(d)(a.split("=", 1)[1])
    if f"--{name}" in sys.argv:
        i = sys.argv.index(f"--{name}")
        if i + 1 < len(sys.argv): return type(d)(sys.argv[i + 1])
    return d
DAYS, MAXW = opt("days", 3), opt("max", 1200)
def log(*a): print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "pron:", *a, flush=True)
def jl(p):
    out = []
    try:
        for ln in open(p, encoding="utf-8"):
            try: out.append(json.loads(ln))
            except Exception: pass
    except OSError: pass
    return out

M32 = 0xFFFFFFFF
def imul(a, b): return ((a & M32) * (b & M32)) & M32
def cyrb53(s):                           # копия voH() из words/voice.js — имя файла записи словаря
    h1, h2 = 0xdeadbeef, 0x41c6ce57
    b = s.encode("utf-16-le")
    for c in (b[i] | b[i + 1] << 8 for i in range(0, len(b), 2)):
        h1 = imul(h1 ^ c, 2654435761); h2 = imul(h2 ^ c, 1597334677)
    h1 = imul(h1 ^ (h1 >> 16), 2246822507) ^ imul(h2 ^ (h2 >> 13), 3266489909)
    h2 = imul(h2 ^ (h2 >> 16), 2246822507) ^ imul(h1 ^ (h1 >> 13), 3266489909)
    n = 4294967296 * (2097151 & h2) + (h1 & M32); d = "0123456789abcdefghijklmnopqrstuvwxyz"; out = ""
    while True:
        n, r = divmod(n, 36); out = d[r] + out
        if not n: return out

def decode(path):
    """любой звук → float32 16 кГц моно (macOS: afconvert; иначе ffmpeg)"""
    import numpy as np
    tmp = tempfile.mktemp(suffix=".wav")
    try:
        if shutil.which("afconvert"): subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", path, tmp], check=True, capture_output=True, timeout=60)
        else: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ar", "16000", "-ac", "1", tmp], check=True, capture_output=True, timeout=60)
        with wave.open(tmp) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    except Exception: return None
    finally:
        if os.path.exists(tmp): os.remove(tmp)

class Phon:
    def __init__(self):
        import torch
        from transformers import AutoFeatureExtractor, AutoTokenizer, Wav2Vec2ForCTC
        self.torch = torch; m = CFG["pron_model"]
        self.fe = AutoFeatureExtractor.from_pretrained(m); self.tok = AutoTokenizer.from_pretrained(m, do_phonemize=False)
        self.m = Wav2Vec2ForCTC.from_pretrained(m).eval()
        try: torch.set_num_threads(max(1, (os.cpu_count() or 2) - 1))
        except Exception: pass
    def __call__(self, a):
        if a is None or len(a) < 16000 * 0.12: return []
        iv = self.fe(a, sampling_rate=16000, return_tensors="pt").input_values
        with self.torch.no_grad(): ids = self.m(iv).logits.argmax(-1)[0]
        return [p for p in self.tok.decode(ids).split() if p]

def norm(w): return re.sub(r"[^\wäöüß'-]", "", str(w).lower()).strip("'-")

REF = {}; REFP = os.path.join(CACHE, "ref_ph.json")
try: REF = json.load(open(REFP, encoding="utf-8"))
except Exception: REF = {}
def ref_ph(P, l, w):
    k = f"{l}|{w}"
    if k in REF: return REF[k]
    h = cyrb53(w); p = os.path.join(CACHE, "ref", l, h + ".mp3"); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        try:
            with urllib.request.urlopen(CFG["site"] + f"words/audio/{l}/lex/{h}.mp3", timeout=20) as r: open(p, "wb").write(r.read())
        except Exception: REF[k] = None; return None             # в словаре сайта записи нет — слово не оцениваем
    ph = P(decode(p)); REF[k] = ph or None; return REF[k]

def main():
    days = sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)])[-DAYS:] if os.path.isdir(DATA) else []
    todo = []
    for day in days:
        dd = os.path.join(DATA, day)
        for fn in sorted(os.listdir(dd)):
            if not fn.endswith(".jsonl"): continue
            stu_f = fn[:-6]; done = {o.get("id") for o in jl(os.path.join(dd, stu_f + ".pron"))}
            for r in jl(os.path.join(dd, fn)):
                if r.get("id") and r["id"] not in done and r.get("words") and (r.get("l") or (r.get("ctx") or {}).get("l") or "de") in ("de", "en"): todo.append((day, stu_f, r))
    if not todo: log("новых фраз нет"); summarize(); return
    P = Phon(); n_w = 0; t0 = time.time(); log(f"фраз {len(todo)}")
    for day, stu_f, r in todo:
        if n_w >= MAXW: break
        l = r.get("l") or (r.get("ctx") or {}).get("l") or "de"; out = []
        clip = next((os.path.join(CLIPS, r["id"][:10], r["id"] + e) for e in (".m4a", ".wav") if os.path.exists(os.path.join(CLIPS, r["id"][:10], r["id"] + e))), None)
        a = decode(clip) if clip else None
        if a is not None:
            # слова с эталоном идут «пробегами» подряд: звуки распознаются на всём пробеге сразу и выравниваются с эталонами всех его слов —
            # так точнее, чем резать каждое слово по времени Whisper (на стыках слов режутся звуки)
            runs, cur = [], []
            for w in r.get("words") or []:
                try: word, s_, e_, p_ = w[0], float(w[1]), float(w[2]), float(w[3])
                except Exception: continue
                k = norm(word); ref = ref_ph(P, l, k) if len(k) >= 2 and p_ >= .6 else None
                if ref: cur.append((k, s_, e_, ref))
                elif cur: runs.append(cur); cur = []
            if cur: runs.append(cur)
            for run in runs:
                if n_w >= MAXW: break
                seg = a[max(0, int((run[0][1] - .08) * 16000)): int((run[-1][2] + .08) * 16000)]
                if len(seg) < 16000 * .3: continue
                got = P(seg); n_w += len(run)
                if not got: continue
                R, owner = [], []
                for wi, (k, _, _, ref) in enumerate(run): R += ref; owner += [wi] * len(ref)
                per = [{"w": k, "ref": ref, "got": [], "ops": [], "ed": 0} for (k, _, _, ref) in run]
                for t, i1, i2, j1, j2 in difflib.SequenceMatcher(a=R, b=got, autojunk=False).get_opcodes():
                    wi = owner[i1] if i1 < len(owner) else owner[-1]
                    if t == "insert": wi = owner[i1 - 1] if i1 else 0
                    per[wi]["got"] += got[j1:j2]
                    if t != "equal":
                        # замена через границу слов — каждому слову его часть
                        if t in ("replace", "delete") and owner[i2 - 1] != wi:
                            for wj in sorted({owner[i] for i in range(i1, i2)}):
                                part = [R[i] for i in range(i1, i2) if owner[i] == wj]; per[wj]["ops"].append([t, " ".join(part), " ".join(got[j1:j2]) if wj == wi else ""]); per[wj]["ed"] += len(part)
                        else: per[wi]["ops"].append([t, " ".join(R[i1:i2]), " ".join(got[j1:j2])]); per[wi]["ed"] += max(i2 - i1, j2 - j1)
                for x in per:
                    x["score"] = round(max(0.0, 1 - x.pop("ed") / max(len(x["ref"]), 1)), 2); out.append(x)
        with open(os.path.join(DATA, day, stu_f + ".pron"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": r["id"], "stu": r.get("stu", ""), "l": l, "words": out, "skip": "" if a is not None else "noclip"}, ensure_ascii=False) + "\n")
    json.dump(REF, open(REFP, "w", encoding="utf-8"), ensure_ascii=False)
    log(f"слов оценено {n_w} за {int(time.time() - t0)} с"); summarize()

def summarize():
    """сводка за 30 дней: по ученику и по всем — какие звуки не получаются (замена / пропуск), с примерами слов"""
    lim = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    S = collections.defaultdict(lambda: collections.defaultdict(lambda: {"n": 0, "err": 0, "as": collections.Counter(), "ex": collections.Counter()}))
    W = collections.defaultdict(lambda: [0, 0.0])
    for day in sorted(os.listdir(DATA)) if os.path.isdir(DATA) else []:
        if day < lim or not os.path.isdir(os.path.join(DATA, day)): continue
        for fn in os.listdir(os.path.join(DATA, day)):
            if not fn.endswith(".pron"): continue
            for o in jl(os.path.join(DATA, day, fn)):
                stu = o.get("stu") or fn[:-5]
                for x in o.get("words") or []:
                    W[stu][0] += 1; W[stu][1] += x.get("score", 0)
                    bad = collections.Counter()
                    for t, a, b in x.get("ops") or []:
                        for ph in a.split(): bad[ph] += 1; S[stu][ph]["as"][b or "∅"] += 1; S["*"][ph]["as"][b or "∅"] += 1; S[stu][ph]["ex"][x["w"]] += 1; S["*"][ph]["ex"][x["w"]] += 1
                    for ph in x.get("ref") or []:
                        for who in (stu, "*"): S[who][ph]["n"] += 1
                    for ph, c in bad.items():
                        for who in (stu, "*"): S[who][ph]["err"] += min(c, 1)
    out = {"updated": datetime.datetime.now().isoformat(timespec="minutes"), "model": CFG["pron_model"], "stu": {}}
    for who, D in S.items():
        L = sorted([(ph, v) for ph, v in D.items() if v["n"] >= 5], key=lambda kv: -kv[1]["err"] / kv[1]["n"])
        out["stu"][who] = {"words": W[who][0] if who != "*" else sum(v[0] for v in W.values()), "avg": round(W[who][1] / W[who][0], 2) if who != "*" and W[who][0] else None,
                           "hard": [{"ph": ph, "n": v["n"], "err": round(v["err"] / v["n"], 2), "as": [k for k, _ in v["as"].most_common(3)], "ex": [k for k, _ in v["ex"].most_common(5)]} for ph, v in L[:12]]}
    os.makedirs(MODEL, exist_ok=True); json.dump(out, open(os.path.join(MODEL, "pron_model.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    d = os.path.join(REP, datetime.date.today().isoformat()); os.makedirs(d, exist_ok=True)
    L = [f"# Произношение по звукам · {datetime.date.today().isoformat()}", "", "Оценка по сравнению с записью слова из словаря сайта; видны только повторяющиеся расхождения (звук ≥ 5 раз).", ""]
    for who, v in sorted(out["stu"].items(), key=lambda kv: kv[0] == "*"):
        if not v["hard"]: continue
        L.append(f"## {'все ученики' if who == '*' else who} · слов {v['words']}" + (f", в среднем {v['avg']}" if v.get("avg") is not None else ""))
        L += [f"- [{h['ph']}] — не так в {int(h['err'] * 100)}% из {h['n']} (звучит как: {', '.join(h['as'])}); слова: {', '.join(h['ex'])}" for h in v["hard"][:6] if h["err"] >= .25]
        L.append("")
    open(os.path.join(d, "pron.md"), "w", encoding="utf-8").write("\n".join(L))
    log("сводка: model/pron_model.json, reports/…/pron.md")

if __name__ == "__main__": main()
