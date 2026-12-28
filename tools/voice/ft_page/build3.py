# Страница на слух (28.12, запуск 19:20): один голос m6, одно предложение, два верных дубля — «ближе к чтецам Tatoeba» и «выразительнее»
# (g3_mcheck.py). 6 пар, каждая дважды в разном порядке; считать только совпавшие ответы. Проверяет саму меру «расстояние до человека».
#   python3 tools/voice/ft_page/build3.py MCHECK.json "ПАПКА_ДУБЛЕЙ_ШАБЛОН" OUT.html KEY.json      дубли — qwen_cl_all (run 52259633632)
import base64, glob, html, json, os, random, subprocess, sys, tempfile
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from build import FILTER_LV
from g3_guard import level
C = json.load(open(sys.argv[1]))["pick"]; F = {os.path.basename(f)[:-4]: f for d in glob.glob(sys.argv[2]) for f in glob.glob(d + "/*.wav")}
def mp3(f):
    x, sr = sf.read(f); a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(a, level(x, sr), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-af", FILTER_LV, "-ac", "1", "-ar", "24000", "-b:a", "64k", b], check=True); return base64.b64encode(open(b, "rb").read()).decode()
R = random.Random(28123); O = [["close", "expr"], ["expr", "close"]] * 3; R.shuffle(O); A = list(zip(C, O)); R.shuffle(A); B = [(c, o[::-1]) for c, o in A]; R.shuffle(B)
while B[0][0]["id"] == A[-1][0]["id"]: R.shuffle(B)
M = {(c["id"], l): mp3(F[c[l]]) for c in C for l in ("close", "expr")}
key, rows = {}, []
for n, (c, o) in enumerate(A + B, 1):
    key[n] = {"id": c["id"], "text": c["text"], "А": o[0], "Б": o[1], "files": {l: c[l] for l in o}}
    au = "".join(f'<label>Вариант {s}<audio controls preload="none" src="data:audio/mpeg;base64,{M[c["id"], l]}"></audio></label>' for s, l in zip("АБ", o))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А живее"), ("Б", "Б живее"), ("=", "Одинаково"))))
    rows.append(f'<section><h2 lang="de">{n}. {html.escape(c["text"])}</h2><div class="ab">{au}</div><fieldset><legend>Что звучит живее?</legend>{bt}</fieldset></section>')
json.dump(key, open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
t = open(HERE + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              "Оба варианта — нынешний мужской голос сайта, одно и то же предложение, прочитанное два раза по-разному. Слушайте как обычный человек: где больше похоже на живого немца?"),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", "Предложений шесть. Каждое встретится дважды, в разном порядке: так видно, что выбор не случайный. Это займёт около 3 минут."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "6 немецких предложений нынешним мужским голосом, два чтения А и Б, каждая пара дважды в разном порядке"),
             ("Мужской голос: что живее</title>", "Мужской голос: два чтения</title>"), ("<h1>Мужской голос: что живее", "<h1>Мужской голос: два чтения"),
             ("'Мужской голос: '", "'Два чтения: '"), ("'ft1'", "'ft3'")):
    assert a in t, a; t = t.replace(a, b)
open(sys.argv[3], "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print(len(rows), [key[n]["text"][:18] + " " + key[n]["А"] for n in key], os.path.getsize(sys.argv[3]) // 1024, "КБ")
