# Страница на слух (28.12, запуск 19:20): темп A1 — v5 (как сейчас) против v5 с образцом, замедленным atempo 0,70 (g3_ref/v5at70). 6 пар (ж и м), каждая дважды в разном порядке; считать только совпавшие ответы.
#   python3 tools/voice/ft_page/build2.py "ШАБЛОН_СТАРОГО" "ШАБЛОН_НОВОГО" OUT.html KEY.json      шаблоны — папки qwen_cl
import base64, glob, html, json, os, random, subprocess, sys, tempfile
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from build import FILTER_LV
from g3_guard import level
P, T = {}, {}
for l, pat in zip(("old", "new"), sys.argv[1:3]):
    for d in glob.glob(pat):
        for k, v in json.load(open(d + "/meta_de.json")).items():
            if isinstance(v, dict) and os.path.exists(f"{d}/{k}.wav"): P[l, k] = f"{d}/{k}.wav"; T[k] = v["text"]
def mp3(f):
    x, sr = sf.read(f); a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(a, level(x, sr), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-af", FILTER_LV, "-ac", "1", "-ar", "24000", "-b:a", "64k", b], check=True); return base64.b64encode(open(b, "rb").read()).decode()
R = random.Random(28124); used = set()
K = sorted(k for k in T if ("old", k) in P and ("new", k) in P and k not in used and len(T[k].split()) >= 4)
S = [k for e, n, v in ((".", 2, "f"), (".", 2, "m"), ("?", 1, "f"), ("?", 1, "m")) for k in R.sample([k for k in K if T[k][-1] == e and k[-1] == v and k[:-1] not in {x[:-1] for x in []}], n)]; O = [["old", "new"], ["new", "old"]] * 3; R.shuffle(O); A = list(zip(S, O)); R.shuffle(A); B = [(k, o[::-1]) for k, o in A]; R.shuffle(B)
while B[0][0] == A[-1][0]: R.shuffle(B)
key, rows = {}, []; M = {p: mp3(P[p]) for k in S for p in (("old", k), ("new", k))}
for n, (k, o) in enumerate(A + B, 1):
    key[n] = {"id": k, "text": T[k], "А": o[0], "Б": o[1]}
    au = "".join(f'<label>Вариант {c}<audio controls preload="none" src="data:audio/mpeg;base64,{M[l, k]}"></audio></label>' for c, l in zip("АБ", o))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А лучше"), ("Б", "Б лучше"), ("=", "Одинаково"))))
    rows.append(f'<section><h2 lang="de">{n}. {html.escape(T[k])}</h2><div class="ab">{au}</div><fieldset><legend>Что лучше для начинающих?</legend>{bt}</fieldset></section>')
json.dump(key, open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
t = open(HERE + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              "Простые предложения уровня A1, голоса сайта. Один вариант — как сейчас, другой — тот же голос, но говорит спокойнее и медленнее (речь не растянута, так говорит сам голос). Где какой, перемешано. Что лучше для урока начинающих: понятно и при этом живо?"),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", "Предложений шесть, женский и мужской голос. Каждое встретится дважды, в разном порядке: так видно, что выбор не случайный. Это займёт около 3 минут."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "6 простых немецких предложений уровня A1 в двух темпах, А и Б, каждая пара дважды в разном порядке"),
             ("Слушатель отмечает, какой звучит живее", "Слушатель отмечает, какой лучше для начинающих"), ("Мужской голос: что живее</title>", "Темп для начинающих</title>"), ("<h1>Мужской голос: что живее", "<h1>Темп для начинающих"),
             ("'Мужской голос: '", "'Темп A1: '"), ("'ft1'", "'ft4'")):
    assert a in t, a; t = t.replace(a, b)
open(sys.argv[3], "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print(len(rows), [key[n]["text"][:20] + key[n]["А"] for n in key], os.path.getsize(sys.argv[3]) // 1024)
