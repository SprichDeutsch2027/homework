# Sprich-Stimme (30.12, отзыв преподавателя: «интонация при вопросах, восклицаниях, разочаровании, радости, любопытстве не отыграна — всё одинаково»):
# насколько дубль «сыгран» по ремарке — сдвиг от нейтрального чтения той же реплики тем же голосом в нужную сторону; выбор лучшего дубля.
#   python3 g3_act.py EVAL.json МЕТКА НЕЙТР_МЕТКА СПИСОК.json OUT.json [мин_голос]
#   EVAL — итог g3_vox_eval.py (в нём и выразительные, и нейтральные дубли); СПИСОК — реплики с ремаркой (5-е поле); нейтральные — та же реплика без ремарки.
#   TEACH=1 (31.12, правило преподавателя: «если я начитываю — делай выводы и привноси новое в движок») — выбор по выводам из его начитки 29–30.12 (№ 12–19; один человек — подсказка, решает слух):
#     скука и досада — ровная мелодика, темп обычный; радость — громкостью, а не высотой; переспрос — резко вверх; главное слово (6-е поле списка) — выше и громче, а всё после него сразу ниже и тише.
#   Признаки дубля: высота (пт от нейтральной), размах (пт), темп (слоги/с), громкость (дБ), подъём в конце (пт; последние 0,3 с к середине).
import json, os, sys, re, numpy as np, soundfile as sf, parselmouth
E, lab, neu, lp, outp = sys.argv[1:6]; mins = float(sys.argv[6]) if len(sys.argv) > 6 else .70
E = json.load(open(E)); L = {x[0]: x for x in json.load(open(lp))}
# 31.12: \binterested — раньше «uninterested» засчитывалось как любопытство
# направление по словам ремарки: (высота, размах, темп, громкость, подъём в конце)
DIR = [(r"joy|thrill|bursting|delight|excited|cheerful|happy|proud|laugh|prais", (1, 1, .5, 1, 0)),
       (r"astonish|disbeliev|surprise", (1, 1.5, 0, .5, .5)),
       (r"curious|impatient|eager|\binterested|question|asking", (.5, .5, .3, .3, 1)),
       (r"sad|dejected|disappoint|insecure|worried|doubt|hesitant|quiet|tired|sleepy", (-1, -1, -1, -1, 0)),
       (r"frustrat|bitter|annoy", (0, 1, 0, 1, -.5)),
       (r"sympath|caring|concern|gentle|soft|reassur|encourag|warm|touched|relieved|grateful|nostalg|affection", (-.3, 0, -.7, -.5, 0))]
TEACH = os.environ.get("TEACH") == "1"
if TEACH:
    DIR = [(r"angry", (.7, .5, 0, 1.5, 0)), (r"bored|flat|uninterested|unimpressed|frustrat|bitter|annoy", (0, -1.5, 0, 0, 0)),
           (r"joy|thrill|bursting|delight|excited|cheerful|happy|proud|laugh|prais", (.3, .3, .3, 1.5, 0)),
           (r"astonish|disbelie|surprise|jumps up", (.7, 1, 0, .5, 1.5))] + [x for x in DIR if not re.search("joy|astonish|frustrat", x[0])]
_W = []
def focus(f, text, word):      # насколько выделено главное слово: (пик над серединой фразы, пт) + (насколько голос после него ниже, пт, и тише, дБ / 2); None — слово не найдено
    from g3_focus import feats as wf, n
    from scipy.signal import resample_poly
    if not _W:
        from faster_whisper import WhisperModel
        _W.append(WhisperModel("large-v3-turbo", device="cpu", compute_type="int8"))
    x, sr = sf.read(f, dtype="float32"); g = np.gcd(sr, 16000)
    ws = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in _W[0].transcribe(resample_poly(x, 16000 // g, sr // g).astype("float32"), language=os.path.basename(f)[:2], beam_size=5, word_timestamps=True)[0] for w in s.words]
    hn = [n(w["w"]) for w in ws]
    if n(word) not in hn: return None
    i = hn.index(n(word)); F = wf(x, sr, ws); e = next((j for j in range(i, len(ws)) if re.search(r"[.!?…]$", ws[j]["w"])), len(ws) - 1)      # «после» — только до конца того же предложения
    a = [q for q in F[i + 1:e + 1] if q["pk"] is not None]
    if F[i]["pk"] is None: return None
    r = min(F[i]["pk"], 8)
    if a: r += min(max(F[i]["pk"] - max(q["pk"] for q in a), -6), 8) + min(max(F[i]["db"] - max(q["db"] for q in a), -8), 10) / 2
    return float(r)
def feats(f):
    x, sr = sf.read(f, dtype="float32"); s = parselmouth.Sound(x, sr); p = s.to_pitch(time_step=.01, pitch_floor=65, pitch_ceiling=500).selected_array["frequency"]
    v = np.flatnonzero(p > 0); st = 12 * np.log2(p[v] / 100.0); I = s.to_intensity(time_step=.01).values[0]
    tail = st[v >= v[-1] - 30] if len(v) else np.zeros(1)
    return dict(f0=float(np.median(st)), rng=float(np.percentile(st, 95) - np.percentile(st, 5)), loud=float(np.percentile(I, 90)), rise=float(np.median(tail) - np.median(st)))
def take(l, k): return [(kk, v) for kk, v in E.items() if kk.startswith(f"{l}|{k}__")]
R, sel, act = {}, {}, []
for k, x in L.items():
    d = np.zeros(5); n = 0; desc = x[4] if len(x) > 4 else ""
    for pat, w in DIR:
        if re.search(pat, desc): d += np.array(w); n += 1
    d = d / max(1, n)
    N = take(neu, k)
    if not N: continue
    nf = [feats(v["f"]) | {"tempo": v["tempo"]} for _, v in N]; base = {q: np.mean([z[q] for z in nf]) for q in nf[0]}
    best = None; foc = x[5] if TEACH and len(x) > 5 else ""
    fn = [q for q in (focus(v["f"], v["text"], foc) for _, v in N) if q is not None] if foc else []
    for kk, v in take(lab, k):
        z = feats(v["f"]) | {"tempo": v["tempo"]}; dv = np.array([z["f0"] - base["f0"], z["rng"] - base["rng"], (z["tempo"] - base["tempo"]) * 2, (z["loud"] - base["loud"]) / 2, z["rise"] - base["rise"]])
        sc = float(dv @ d); fo = focus(v["f"], v["text"], foc) if foc else None
        if foc: sc = .5 * sc + (fo - np.mean(fn) if fo is not None and fn else fo if fo is not None else -5)
        h = re.sub(r"\bna ?ja\b", "naja", v["heard"].lower()); okw = v["wer"] == 0 or re.sub(r"\W", "", v["heard"].lower()) == re.sub(r"\W", "", v["text"].lower()) or (re.sub(r"\bna ?ja\b", "naja", v["text"].lower()).replace("…", "").split() and v["wer"] <= .26 and "naja" in h)
        ok = okw and v["spk"] >= (mins - .15 if v["dur"] < 1.5 else mins); R[kk] = dict(score=round(sc, 2), ok=ok, spk=round(v["spk"], 3), wer=v["wer"], d=[round(float(q), 2) for q in dv], **({"focus": fo, "focus0": round(float(np.mean(fn)), 2) if fn else None} if foc else {}))
        act.append((desc, sc))
        if ok and (best is None or sc > best[1]): best = (kk, sc)
    if best is None:   # верного нет — ближе к голосу среди верных по словам, иначе любой
        c = [(v["wer"] == 0, v["spk"], kk) for kk, v in take(lab, k)]; best = (max(c)[2], None) if c else None
    if best: sel[k] = dict(take=best[0].split("|")[1], score=best[1])
sc_all = [s for _, s in act]
json.dump(dict(sel=sel, takes=R, mean_score=round(float(np.mean(sc_all)), 3) if sc_all else None), open(outp, "w"), ensure_ascii=False, indent=0)
print("реплик", len(sel), "средний сдвиг в сторону ремарки", round(float(np.mean(sc_all)), 2) if sc_all else None, "выбранных:", round(float(np.mean([s["score"] for s in sel.values() if s["score"] is not None] or [0])), 2))
