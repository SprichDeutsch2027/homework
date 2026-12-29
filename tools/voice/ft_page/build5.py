# Страница «Диалоги: голоса героев» — пары «сейчас / свои голоса», каждая дважды в разном порядке. python3 dlg_page.py DIR OUT.html KEY.json  (DIR — mp3 <tl>_<тема>a_<now|cast>.mp3)
import base64, json, random, sys, html
d, outp, keyp = sys.argv[1:4]
TT = {"de_4a": ("Тема 4 · на блошином рынке", "Max, Lisa и продавец лампы"), "de_6a": ("Тема 6 · семья", "Lilli и бабушка Gisela"),
      "en_4a": ("Тема 4 · на блошином рынке (английский)", "Max, Lisa и продавец"), "en_6a": ("Тема 6 · семья (английский)", "Lilli и бабушка")}
D = [k for k in TT if __import__("os").path.exists(f"{d}/{k}_cast.mp3")]
R = random.Random(29121); b64 = lambda f: base64.b64encode(open(f, "rb").read()).decode()
M = {(k, v): b64(f"{d}/{k}_{v}.mp3") for k in D for v in ("now", "cast")}
O = [["now", "cast"], ["cast", "now"]]; A = []
for k in D:
    o = R.choice(O); A.append((k, o))
B = [(k, o[::-1]) for k, o in A]; R.shuffle(A); R.shuffle(B)
while B[0][0] == A[-1][0]: R.shuffle(B)
key, rows = {}, []
for n, (k, o) in enumerate(A + B, 1):
    key[n] = {"id": k, "А": o[0], "Б": o[1]}
    au = "".join(f'<label>Вариант {c}<audio controls preload="none" src="data:audio/mpeg;base64,{M[k, l]}"></audio></label>' for c, l in zip("АБ", o))
    bt = "".join(f'<input type="radio" name="p{n}" id="p{n}{i}" value="{t}"><label for="p{n}{i}">{s}</label>' for i, (t, s) in enumerate((("А", "А лучше"), ("Б", "Б лучше"), ("=", "Одинаково"))))
    rows.append(f'<section><h2>{n}. {html.escape(TT[k][0])}</h2><p class="sub">{html.escape(TT[k][1])}</p><div class="ab">{au}</div><fieldset><legend>Какой диалог звучит живее и естественнее?</legend>{bt}</fieldset></section>')
json.dump(key, open(keyp, "w"), ensure_ascii=False, indent=1)
t = open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/page.html").read()
for a, b in (("Один вариант читает движок до обучения, другой после. Где какой, специально перемешано. Слушайте как обычный человек: где больше похоже на живого немца?",
              "Диалоги из тем сайта целиком, с живыми паузами, как на кнопке «Послушать весь диалог». В одном варианте все говорят голосами сайта, как сейчас. В другом у девочки, бабушки и продавца свои голоса — те, что вы выбрали на слух 28.12. Где какой, перемешано."),
             ("Предложения выбраны случайно. Это займёт 2–3 минуты.", "Каждый диалог встретится дважды, в разном порядке: так видно, что выбор не случайный. Это займёт 5–6 минут."),
             ("10 немецких предложений мужским голосом, каждое в двух вариантах, А и Б", "диалоги тем 4 и 6 (немецкий и английский), каждый в двух вариантах, А и Б, каждая пара дважды"),
             ("Слушатель отмечает, какой звучит живее", "Слушатель отмечает, какой диалог звучит живее"), ("Мужской голос: что живее</title>", "Диалоги: голоса героев</title>"), ("<h1>Мужской голос: что живее", "<h1>Диалоги: голоса героев"),
             ("'Мужской голос: '", "'Диалоги: '"), ("'ft1'", "'dl1'"), ("h2{font:600 20px/1.3 Outfit,sans-serif;margin:0 0 12px}", "h2{font:600 20px/1.3 Outfit,sans-serif;margin:0 0 4px}\n.sub{margin:0 0 12px;font-size:14px}")):
    assert a in t, a; t = t.replace(a, b)
open(outp, "w").write(t.replace("<!--ROWS-->", "\n".join(rows))); print(len(rows), key)
