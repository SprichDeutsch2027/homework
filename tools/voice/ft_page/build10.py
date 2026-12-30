# Страница «VoxCPM2: просто или по рецепту» (30.12, запуск 09:20) — заготовка на случай ответа «новый движок» на странице 8.
# Те же 2 диалога начитки (la — радость, lb — сочувствие), ж и м по очереди, свои голоса VoxCPM2 (vxb ж, vxa м), образец с текстом.
#   «просто» — образцы vxb / vxa как есть (круг 2, = страница 8);
#   «рецепт» — образец того же голоса медленнее (s85) + для чувства — свой образец-дубль с этим чувством (круги 3–4).
#   python3 build10.py CONF.json OUT.html KEY.json
#   CONF: {"eval": [json…], "dirs": {метка: папка}, "A": {"la_f": метка, "la_m": …, "lb_f": …, "lb_m": …}, "B": {…}, "names": {"A": "просто", "B": "рецепт"}}
#   CONF может задать "picks": {метка: {реплика: дубль}} — готовый выбор (например, из g3_act.py).
#   Дубль: верный по словам (Whisper turbo), из верных — ближе к своему голосу; если верного нет — ближе к голосу.
import base64, html, json, os, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from g3_guard import level
from dlg_pause import gap, trim
C, outp, keyp = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
E = {}
for p in C["eval"]: E.update(json.load(open(p)))
pick = {}
def best(lab, k):
    P = C.get("picks", {}).get(lab, {})
    if k in P: pick[f"{lab}|{k}"] = dict(take=P[k], forced=True); return os.path.join(C["dirs"][lab], P[k] + ".wav")
    c = [(v["wer"] == 0, v["spk"], kk.split("|")[1]) for kk, v in E.items() if kk.startswith(lab + "|" + k + "__")]
    assert c, (lab, k); w = max(c); pick[f"{lab}|{k}"] = dict(take=w[2], ok=bool(w[0]), spk=round(w[1], 3)); return os.path.join(C["dirs"][lab], w[2] + ".wav")
def mp3(x, sr):
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(a, x, sr, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", b], check=True); return base64.b64encode(open(b, "rb").read()).decode(), len(x) / sr
T = {}
for lab, d in C["dirs"].items():
    for mf in os.listdir(d):
        if mf.startswith("meta_"): T.update({k: v["text"] for k, v in json.load(open(os.path.join(d, mf))).items()})
def dlg(ab, var):
    z = []; K = [f"de_{ab}{i:02d}" for i in range(10)]; SR = None
    for i, k in enumerate(K):
        g = "fm"[i % 2]; a, sr = sf.read(best(C[var][f"{ab}_{g}"], k + g), dtype="float32"); SR = SR or sr; assert sr == SR
        z.append(trim(level(a, sr), sr))
        if i < 9: z.append(np.zeros(int(gap(T[k + g], T[K[i + 1] + "mf"[(i + 1) % 2]]) * sr), np.float32))
    return mp3(np.concatenate(z), SR)
N = {"la": "Радостная новость: новая квартира", "lb": "Грустная новость: экзамен"}; M = {(d, v): dlg(d, v) for d in N for v in "AB"}
R = random.Random(C.get("seed", 301209)); A = [(d, R.choice([["A", "B"], ["B", "A"]])) for d in N]; B = [(d, o[::-1]) for d, o in A]; key, rows = {}, []
for n, (d, o) in enumerate(A + B, 1):
    key[n] = {"id": d, "А": C["names"][o[0]], "Б": C["names"][o[1]]}
    au = "".join(f'<label>Вариант {c}<audio controls preload="none" src="data:audio/mpeg;base64,{M[d, l][0]}"></audio></label>' for c, l in zip("АБ", o))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А лучше"), ("Б", "Б лучше"), ("=", "Одинаково"))))
    rows.append(f'<section><h2>{n}. {html.escape(N[d])}</h2><div class="ab">{au}</div><fieldset><legend>{html.escape(C.get("legend", "Где разговор звучит живее и естественнее — с чувством, как у живых немцев?"))}</legend>{bt}</fieldset></section>')
key["pick"] = pick; key["dur"] = {f"{d}_{v}": round(M[d, v][1], 1) for d, v in M}; json.dump(key, open(keyp, "w"), ensure_ascii=False, indent=1); t = open(HERE + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              C.get("intro", "Голоса и слова в обоих вариантах одни и те же — это новая программа озвучки. Отличается манера: в одном варианте голос читает всё одинаково, в другом — спокойнее и с чувством по смыслу (радость, сочувствие). Где какой, перемешано. Слушайте целиком, лучше в наушниках.")),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", "Диалогов два, каждый встретится дважды в разном порядке. Это займёт около 4 минут."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "два немецких диалога, каждый в двух вариантах, А и Б, каждая пара дважды"),
             ("Слушатель отмечает, какой звучит живее", "Слушатель отмечает, какой вариант лучше"), ("Мужской голос: что живее</title>", C.get("title", "Новый движок: с чувством или ровно") + "</title>"), ("<h1>Мужской голос: что живее", "<h1>" + C.get("title", "Новый движок: с чувством или ровно")), ("'Мужской голос: '", "'" + C.get("tag", "Чувство") + ": '"), ("'ft1'", "'" + C.get("store", "vx2") + "'")):
    assert a in t, a; t = t.replace(a, b)
open(outp, "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print({k: v for k, v in key.items() if k != "pick"}, os.path.getsize(outp) // 1024, "КБ")
