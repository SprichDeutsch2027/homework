# Страница «Живой диалог» (29.12): диалоги начитки (la — радость, lb — сочувствие; ж и м по очереди) — «сейчас» (как боевая озвучка: лучший из 3 дублей) против «ближе к людям» (отбор из 16 дублей по А1–А5 + vivid). 2 × 2 порядка.
#   python3 build9.py ПАПКА_ДУБЛЕЙ(g3-sel_*) ПАПКА_СЕЙЧАС_Ж ПАПКА_СЕЙЧАС_М OUT.html KEY.json PICKS.json
import base64, glob, html, json, os, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from g3_guard import level, shift
from g3_micro import load, feats
from g3_vivid import vivid, score
from g3_whisper_check import norm, wer
from dlg_pause import gap, trim
root, nf, nm, outp, keyp, pickp = sys.argv[1:7]; NOW = {"f": nf, "m": nm}; T = {k: v["text"] for d in (nf, nm) for k, v in json.load(open(d + "/meta_de.json")).items() if isinstance(v, dict) and "text" in v}
if not os.path.exists(pickp):
    import g3_synth
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    W = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2); PK = {}; rise = getattr(g3_synth, "final_rise", None); need = getattr(g3_synth, "needs_rise", None)
    for ab in ("la", "lb"):
        for i in range(10):
            g = "fm"[i % 2]; k = f"de_{ab}{i:02d}{g}"; R = []
            if feats(load(f"{NOW[g]}/{k}.wav"), T[k]) is None: PK[k] = {"f": f"{NOW[g]}/{k}.wav", "n": 0}; continue      # слишком коротко, мерить нечего — как сейчас
            for f in sorted(glob.glob(f"{root}/*/qwen_cl_all/{k}__*.wav")) + [f"{NOW[g]}/{k}.wav"]:
                x = load(f); r = feats(x, T[k]); s = shift(x, 24000, "de", g)
                if not r or s is None: continue
                r.update(f=f, s=score(r, g), sh=s, dur=len(x) / 24000)
                if need and rise and need("de", T[k]):
                    try: r["s"] += 0 if rise(x.astype(np.float32), 24000) >= 2 else 3
                    except Exception as e: r["note"] = repr(e)[:80]
                R.append(r)
            R.sort(key=lambda r: r["s"] + max(0, abs(r["sh"]) - 2) * .7); best = None
            for r in R:
                h = " ".join(q.text for q in W.transcribe(resample_poly(load(r["f"]), 2, 3).astype("float32"), language="de", beam_size=5, without_timestamps=True)[0]); n = lambda z: "".join(norm(z.replace("2", "zwei")))
                if n(h) == n(T[k]): best = r; break
            now = feats(load(f"{NOW[g]}/{k}.wav"), T[k]); best = best or dict(now, f=f"{NOW[g]}/{k}.wav", s=score(now, g)); PK[k] = {"f": best["f"], "score": best["s"], "now": score(now, g), "n": len(R), "r": {q: best[q] for q in ("effort", "lift", "glide", "jit", "creak", "f0")}, "r0": {q: now[q] for q in ("effort", "lift", "glide", "jit", "creak", "f0")}}; print(k, len(R), os.path.basename(best["f"]), f"{PK[k]['now']:.1f} → {best['s']:.1f}", flush=True)
    json.dump(PK, open(pickp, "w"), ensure_ascii=False, indent=0)
PK = json.load(open(pickp))
def dlg(ab, new):
    z = []; K = [f"de_{ab}{i:02d}{'fm'[i % 2]}" for i in range(10)]
    for i, k in enumerate(K):
        a, sr = sf.read(PK[k]["f"] if new else f"{NOW[k[-1]]}/{k}.wav", dtype="float32"); a = trim(level(vivid(a, sr, .4) if new else a, sr), sr); z.append(a)
        if i < 9: z.append(np.zeros(int(gap(T[k], T[K[i + 1]]) * sr), np.float32))
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(a, np.concatenate(z), 24000, subtype="PCM_24"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-ac", "1", "-c:a", "libmp3lame", "-b:a", "160k", b], check=True); return base64.b64encode(open(b, "rb").read()).decode()
N = {"la": "Радостная новость: новая квартира", "lb": "Грустная новость: экзамен"}; M = {(d, v): dlg(d, v == "new") for d in N for v in ("now", "new")}
R = random.Random(29124); A = [("la", ["now", "new"]), ("lb", ["new", "now"])]; B = [(d, o[::-1]) for d, o in A]; key, rows = {}, []
for n, (d, o) in enumerate(A + B, 1):
    key[n] = {"id": d, "А": o[0], "Б": o[1]}; au = "".join(f'<label>Вариант {c}<audio controls preload="none" src="data:audio/mpeg;base64,{M[d, l]}"></audio></label>' for c, l in zip("АБ", o))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А живее"), ("Б", "Б живее"), ("=", "Одинаково"))))
    rows.append(f'<section><h2>{n}. {html.escape(N[d])}</h2><div class="ab">{au}</div><fieldset><legend>Где больше похоже на живых людей?</legend>{bt}</fieldset></section>')
json.dump(key, open(keyp, "w"), ensure_ascii=False, indent=1); t = open(HERE + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              "Голоса и слова одни и те же. В одном варианте реплики выбраны как сейчас на сайте, в другом из многих озвучек взята та, что ближе к живым людям: сила голоса, свобода громкости, подвижность речи, меньше хрипоты. Где какой, перемешано."),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", "Диалогов два, каждый встретится дважды в разном порядке. Это займёт около 4 минут."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "два немецких диалога, каждый в двух вариантах, А и Б, каждая пара дважды"),
             ("Мужской голос: что живее</title>", "Живой диалог</title>"), ("<h1>Мужской голос: что живее", "<h1>Живой диалог"), ("'Мужской голос: '", "'Живой диалог: '"), ("'ft1'", "'lv1'")):
    assert a in t, a; t = t.replace(a, b)
open(outp, "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print(key, os.path.getsize(outp) // 1024, "КБ")
