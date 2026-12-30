# Страница «Кастинг голосов» (30.12, И5): на каждую роль несколько голосов, одна и та же реплика, порядок перемешан, без подписей. Слушатель выбирает лучший или «ни один».
#   python3 build11.py CONF.json OUT.html KEY.json [ЗАГОЛОВОК]
#   CONF: [{"id": "de_girl", "title": "Немецкий: девочка 9–11 лет", "q": "вопрос под ролью", "takes": [{"id": "gk1_2", "f": "путь.wav"}, …]}, …]
import base64, html, json, os, random, subprocess, sys, tempfile
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from g3_guard import level
from dlg_pause import trim
C, outp, keyp = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]; title = sys.argv[4] if len(sys.argv) > 4 else "Кастинг голосов"
def mp3(p):
    a, sr = sf.read(p, dtype="float32"); a = trim(level(a, sr), sr); x, y = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".mp3"); sf.write(x, a, sr, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", x, "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", y], check=True); return base64.b64encode(open(y, "rb").read()).decode()
R = random.Random(301211); key, rows = {}, []
for n, r in enumerate(C, 1):
    T = r["takes"][:]; R.shuffle(T); key[n] = {"id": r["id"], **{str(i): t["id"] for i, t in enumerate(T, 1)}}
    au = "".join(f'<label>Голос {i}<audio controls preload="none" src="data:audio/mpeg;base64,{mp3(t["f"])}"></audio></label>' for i, t in enumerate(T, 1))
    opts = [(str(i), f"Голос {i}") for i in range(1, len(T) + 1)] + [("0", "Ни один")]
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{v}" value="{v}"><label for="p{n}{v}">{s}</label>' for v, s in opts)
    rows.append(f'<section><h2>{n}. {html.escape(r["title"])}</h2><div class="ab">{au}</div><fieldset><legend>{html.escape(r.get("q", "Какой голос лучше всего подходит этой роли — звучит как живой носитель этого возраста?"))}</legend>{bt}</fieldset></section>')
json.dump(key, open(keyp, "w"), ensure_ascii=False, indent=1); t = open(HERE + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              "Для каждой роли — несколько новых голосов, все читают одну и ту же реплику. Подписей нет, порядок перемешан. Выберите голос, который звучит как живой носитель этого возраста; если ни один не подходит — «Ни один»."),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", f"Ролей {len(C)}. Это займёт около {max(3, len(C) * 2)} минут. Лучше в наушниках."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "роли героев диалогов, на каждую — несколько голосов на выбор"),
             ("Слушатель отмечает, какой звучит живее", "Слушатель выбирает лучший голос для каждой роли"), ("Мужской голос: что живее</title>", title + "</title>"), ("<h1>Мужской голос: что живее", "<h1>" + title), ("'Мужской голос: '", "'Кастинг: '"), ("'ft1'", "'cast1'")):
    assert a in t, a; t = t.replace(a, b)
open(outp, "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print(key, os.path.getsize(outp) // 1024, "КБ")
