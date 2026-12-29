# Диалоги тем 4–6 «сейчас» (записи сайта) и «свои голоса» (реплики героев — выбранные дубли), паузы как на сайте (gtxGap).
#   python3 dlg_build.py tl PICKS.json OUTDIR      PICKS: {"<tl>_<тема>a_<строка>": "путь к wav"}
import json, re, subprocess, sys, os, tempfile
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import FILTER_LV
from g3_guard import level
tl, picks, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]; os.makedirs(out, exist_ok=True)
D = json.load(open(os.environ.get("DLG", "dlg.json")))      # {"<tl>_<текст>": [{w, s, g, id, f — mp3 сайта}]}
def gap(a, b):
    w = lambda s: re.findall(r"[^\W_]+", s.lower())
    if a["w"] == b["w"]: return .2
    if re.match(r"(h+m+|well|um|uh)(?!\w)" if tl == "en" else r"(h+m+|na ja|tja|ähm)(?!\w)", b["s"], re.I): return .6
    q = w(b["s"].split("?")[0]) if "?" in b["s"][:26] else []
    if q and len(q) <= 4 and set(q) <= set(w(a["s"])): return .2
    return .15 if a["s"].endswith("?") and re.search(r"\s(oder|or)\s", a["s"]) else .35
def dec(f):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "24000", "-"], capture_output=True); return np.frombuffer(r.stdout, np.float32)
def prod(wav, mp3):      # как боевая озвучка (g3_prod): ровная громкость → FILTER_LV → mp3 48 кбит/с
    a, sr = sf.read(wav, dtype="float32"); a = level(a, sr)
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        sf.write(t.name, a, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-af", FILTER_LV, "-ac", "1", "-ar", "24000", "-b:a", "48k", mp3], check=True)
res = {}
for k, L in D.items():
    if not k.startswith(tl + "_"): continue
    for var in ("now", "cast"):
        parts = []
        for i, ln in enumerate(L):
            key = f"{k}_{i:02d}"; f = ln["f"]
            if var == "cast" and key in picks:
                f = os.path.join(out, key + "_cast.mp3"); prod(picks[key], f)
            parts.append(dec(f))
            if i + 1 < len(L): parts.append(np.zeros(int(gap(ln, L[i + 1]) * 24000), np.float32))
        z = np.concatenate(parts); w = os.path.join(out, f"{k}_{var}.mp3")
        with tempfile.NamedTemporaryFile(suffix=".wav") as t:
            sf.write(t.name, z, 24000); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-b:a", "64k", w], check=True)
        res[f"{k}_{var}"] = round(len(z) / 24000, 1)
print(res)
