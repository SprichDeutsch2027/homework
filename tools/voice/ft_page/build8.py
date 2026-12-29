# Страница «Нынешний движок или новый» (29.12, запуск 19:20): диалоги начитки голосом сайта v5, ж и м по очереди — Qwen3-TTS (как сейчас, лучший из 3 дублей) против VoxCPM2 (образец v5 с текстом, 25 шагов, 48 кГц; из 2 дублей — верный по словам и ближе к голосу). Оба mp3 128 кбит/с. 2 диалога × 2 порядка.
#   python3 build8.py QWEN_Ж QWEN_М VOX_Ж VOX_М EVAL.json МЕТКА_Ж МЕТКА_М OUT.html KEY.json      QWEN — папки qwen_cl (run 52475187151), VOX — артефакты vox-r2_v5_prompt_* (run 52568164486), EVAL — итог g3_vox_eval.py
import base64, html, json, os, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from g3_guard import level
from dlg_pause import gap, trim
qf, qm, vf, vm, evp, lf, lm, outp, keyp = sys.argv[1:10]; Q = {"f": qf, "m": qm}; V = {"f": vf, "m": vm}; LB = {"f": lf, "m": lm}
T = {k: v["text"] for k, v in json.load(open(vf + "/meta_de.json")).items()}; E = json.load(open(evp)); pick = {}
def best(g, k):     # верный по словам, ближе к голосу; если верного нет — ближе к голосу
    c = [(v["wer"] == 0, v["spk"], v["f"]) for kk, v in E.items() if kk.startswith(LB[g] + "|" + k + "__")]
    f = max(c)[2]; pick[k] = os.path.basename(f); return os.path.join(V[g], os.path.basename(f))
def mp3(x, sr):
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(a, x, sr, subtype="PCM_24"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", b], check=True); return base64.b64encode(open(b, "rb").read()).decode()
def dlg(ab, eng):
    z = []; K = [f"de_{ab}{i:02d}" for i in range(10)]; SR = None
    for i, k in enumerate(K):
        g = "fm"[i % 2]; p = f"{Q[g]}/{k}{g}.wav" if eng == "qwen" else best(g, k + g); a, sr = sf.read(p, dtype="float32"); SR = SR or sr; assert sr == SR; z.append(trim(level(a, sr), sr))
        if i < 9: z.append(np.zeros(int(gap(T[k + "f"], T[K[i + 1] + "f"]) * sr), np.float32))
    return mp3(np.concatenate(z), SR)
N = {"la": "Радостная новость: новая квартира", "lb": "Грустная новость: экзамен"}; M = {(d, v): dlg(d, v) for d in N for v in ("qwen", "vox")}
R = random.Random(291228); A = [(d, R.choice([["qwen", "vox"], ["vox", "qwen"]])) for d in N]; B = [(d, o[::-1]) for d, o in A]; key, rows = {}, []
for n, (d, o) in enumerate(A + B, 1):
    key[n] = {"id": d, "А": o[0], "Б": o[1]}
    au = "".join(f'<label>Вариант {c}<audio controls preload="none" src="data:audio/mpeg;base64,{M[d, l]}"></audio></label>' for c, l in zip("АБ", o))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А лучше"), ("Б", "Б лучше"), ("=", "Одинаково"))))
    rows.append(f'<section><h2>{n}. {html.escape(N[d])}</h2><div class="ab">{au}</div><fieldset><legend>Где речь живее и чище, больше похожа на живых немцев?</legend>{bt}</fieldset></section>')
key["pick"] = pick; json.dump(key, open(keyp, "w"), ensure_ascii=False, indent=1); t = open(HERE + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              ("Слова и голоса в обоих вариантах те же, что сейчас на сайте. Отличается только то, чем они озвучены: нынешней программой или новой (она даёт более подробный звук)." if lf.startswith("v5") else "Слова в обоих вариантах те же. Один вариант — голоса, как сейчас на сайте; другой — новая программа озвучки со своими, немного другими голосами (женщина и мужчина).") + " Где какой, перемешано. Слушайте целиком: живость, согласные (s, sch, z, ch, t), паузы. Лучше в наушниках."),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", "Диалогов два, каждый встретится дважды в разном порядке. Это займёт около 4 минут."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "два немецких диалога, каждый в двух вариантах озвучки, А и Б, каждая пара дважды"),
             ("Слушатель отмечает, какой звучит живее", "Слушатель отмечает, какой вариант лучше"), ("Мужской голос: что живее</title>", "Нынешний или новый движок</title>"), ("<h1>Мужской голос: что живее", "<h1>Нынешний или новый движок"), ("'Мужской голос: '", "'Движок: '"), ("'ft1'", "'vx1'")):
    assert a in t, a; t = t.replace(a, b)
open(outp, "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print({k: v for k, v in key.items() if k != "pick"}, os.path.getsize(outp) // 1024, "КБ")
