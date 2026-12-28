# 28.12 вечером — вторая страница: сборка build2.py (каждая пара дважды).
# Sprich-Stimme, Г4 (28.12): страница «Мужской голос: до и после обучения» — 10 случайных пар (DE м, v6 без надстройки / sft силой 1,5), порядок А/Б перемешан.
#   python3 tools/voice/ft_page/build.py FWA_DIR OUT.html KEY.json     FWA_DIR — артефакты g3-fw_{base,sft15}_dem_* (run 52259633632)
import base64, glob, html, json, os, random, subprocess, sys, tempfile
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from build import FILTER_LV
from g3_guard import level
D, out, keyf = sys.argv[1:4]; T, P = {}, {}
for l in ("base", "sft15"):
    for m in glob.glob(f"{D}/g3-fw_{l}_dem_*/qwen_cl/meta_de.json"):
        for k, v in json.load(open(m)).items():
            f = os.path.join(os.path.dirname(m), k + ".wav")
            if isinstance(v, dict) and os.path.exists(f): T[k] = v["text"]; P[l, k] = f
def mp3(f):
    x, sr = sf.read(f); a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(a, level(x, sr), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-af", FILTER_LV, "-ac", "1", "-ar", "24000", "-b:a", "64k", b], check=True); return base64.b64encode(open(b, "rb").read()).decode()
R = random.Random(281206); K = sorted(k for k in T if ("base", k) in P and ("sft15", k) in P)
S = [k for e, n in ((".", 6), ("?", 3), ("!", 1)) for k in R.sample([k for k in K if T[k][-1] == e], n)]; R.shuffle(S)
O = ["base", "sft15"] * 5; R.shuffle(O); key, rows = {}, []
for n, (k, first) in enumerate(zip(S, O), 1):
    ab = [first, "sft15" if first == "base" else "base"]; key[n] = {"id": k, "text": T[k], "A": ab[0], "B": ab[1]}
    au = "".join(f'<label>Вариант {c}<audio controls preload="none" src="data:audio/mpeg;base64,{mp3(P[l, k])}"></audio></label>' for c, l in zip("АБ", ab))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А живее"), ("Б", "Б живее"), ("=", "Одинаково"))))
    rows.append(f'<section><h2 lang="de">{n}. {html.escape(T[k])}</h2><div class="ab">{au}</div><fieldset><legend>Что звучит живее?</legend>{bt}</fieldset></section>')
json.dump(key, open(keyf, "w"), ensure_ascii=False, indent=1)
open(out, "w").write(open(os.path.join(HERE, "page.html")).read().replace("<!--ROWS-->", "\n".join(rows))); print(len(rows), os.path.getsize(out) // 1024, "КБ")
