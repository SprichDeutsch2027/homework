# Страница «Чистые согласные» (29.12): диалоги начитки голосом сайта (v5, ж и м по очереди) — «сейчас» (mp3 48, как на сайте) против «чище» (mp3 160 + g3_dehiss). 2 диалога × 2 порядка.
#   python3 build6.py ПАПКА_Ж ПАПКА_М OUT.html KEY.json       папки qwen_cl (run 52475187151 g3-emo2_v5_f / _m)
import base64, html, json, os, random, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from g3_guard import level
from g3_dehiss import dehiss
from dlg_pause import gap, trim
df, dm, outp, keyp = sys.argv[1:5]; D = {"f": df, "m": dm}; T = {k: v["text"] for k, v in json.load(open(df + "/meta_de.json")).items() if isinstance(v, dict) and "text" in v}
def mp3(x, br):
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(a, x, 24000, subtype="PCM_24"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-ac", "1", "-c:a", "libmp3lame", "-b:a", br, b], check=True); return base64.b64encode(open(b, "rb").read()).decode()
def dlg(ab, new):
    z = []; K = [f"de_{ab}{i:02d}" for i in range(10)]
    for i, k in enumerate(K):
        g = "fm"[i % 2]; a, sr = sf.read(f"{D[g]}/{k}{g}.wav", dtype="float32"); a = trim(level(dehiss(a, sr) if new else a, sr), sr); z.append(a)
        if i < 9: z.append(np.zeros(int(gap(T[k + "f"], T[K[i + 1] + "f"]) * sr), np.float32))
    return mp3(np.concatenate(z), "160k" if new else "48k")
N = {"la": "Радостная новость: новая квартира", "lb": "Грустная новость: экзамен"}; M = {(d, v): dlg(d, v == "new") for d in N for v in ("now", "new")}
R = random.Random(29122); A = [(d, R.choice([["now", "new"], ["new", "now"]])) for d in N]; B = [(d, o[::-1]) for d, o in A]; key, rows = {}, []
for n, (d, o) in enumerate(A + B, 1):
    key[n] = {"id": d, "А": o[0], "Б": o[1]}
    au = "".join(f'<label>Вариант {c}<audio controls preload="none" src="data:audio/mpeg;base64,{M[d, l]}"></audio></label>' for c, l in zip("АБ", o))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А чище"), ("Б", "Б чище"), ("=", "Одинаково"))))
    rows.append(f'<section><h2>{n}. {html.escape(N[d])}</h2><div class="ab">{au}</div><fieldset><legend>Где согласные звучат чище, без шипения?</legend>{bt}</fieldset></section>')
json.dump(key, open(keyp, "w"), ensure_ascii=False, indent=1); t = open(HERE + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              "Голоса и слова в обоих вариантах одни и те же, отличается только чистота звука: один вариант такой, как сейчас на сайте, другой без сильного сжатия и с приглушённым шелестом. Где какой, перемешано. Слушайте s, sch, z, ch, t: лучше в наушниках."),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", "Диалогов два, каждый встретится дважды в разном порядке. Это займёт около 4 минут."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "два немецких диалога, каждый в двух вариантах чистоты звука, А и Б, каждая пара дважды"),
             ("Слушатель отмечает, какой звучит живее", "Слушатель отмечает, где согласные чище"), ("Мужской голос: что живее</title>", "Чистые согласные</title>"), ("<h1>Мужской голос: что живее", "<h1>Чистые согласные"), ("'Мужской голос: '", "'Согласные: '"), ("'ft1'", "'cl1'")):
    assert a in t, a; t = t.replace(a, b)
open(outp, "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print(key, os.path.getsize(outp) // 1024, "КБ")
