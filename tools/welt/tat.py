#!/usr/bin/env python3
"""tools/welt/{waage,folge,ton}.txt → welt/tat.json — задания с действием для B2–C1.
w: ⚖️ [линия, голос, имя, вопрос, [[за?1:0, фраза, uk, ru]×4], вывод [de, uk, ru], [неверные фразы], правило, тема]
f: 🔧 [линия, голос, имя, инструкция, [[шаг, uk, ru, картинка]×3], итог, [неверные], правило, тема]
t: ✉️ [линия, голос, голос «на Вы», [подпись ведомства de, uk, ru], ты, Вы, официально, [неверные], правило, тема]"""
import json, re
def rows(f):
    h = None; R = []
    for l in open(f"tools/welt/{f}.txt"):
        l = l.rstrip("\n")
        if not l.strip() or l[0] == "#" and not l.startswith("## "): continue
        z = [x.strip() for x in l.split("|")]
        if l.startswith("## "): h = [l[3:].split("|")[0].split(), z[1:], []]; R.append(h)
        else: h[2].append(z)
    return R
def gap(s):
    m = re.search(r"\{(.*?)\}", s); o = m[1].split(";"); assert len(o) == 3 and len(set(o)) == 3, s
    return [s.replace(m[0], x) for x in o]
W = []; F = []; T = []
for h, _, r in rows("waage"):
    assert [x[0] for x in r] == ["?", "+", "+", "-", "-", "="], h; v = r[5]; g = gap(v[1]); assert all(len(x) == 4 for x in r[:5]) and len(v) == 6, h
    W.append([h[0], h[1], h[2], r[0][1:4], [[int(x[0] == "+"), *x[1:4]] for x in r[1:5]], [g[0], v[2], v[3]], g[1:], v[4], v[5]])
for h, _, r in rows("folge"):
    assert [x[0] for x in r] == ["A", "1", "2", "3", "="], h; v = r[4]; g = gap(v[1]); assert len(v) == 6 and all(len(x) == 5 for x in r[1:4]), h
    F.append([h[0], h[1], h[2], r[0][1:4], [[x[1], x[2], x[3], f"img/bank/de/tat_{x[4]}.webp"] for x in r[1:4]], [g[0], v[2], v[3]], g[1:], v[4], v[5]])
for h, a, r in rows("ton"):
    assert [x[0] for x in r] == ["f", "s", "a"], h; v = r[2]; g = gap(v[1]); assert len(v) == 6, h
    T.append([h[0], h[1], a[0].split()[1], a[1:4], r[0][1:4], r[1][1:4], [g[0], v[2], v[3]], g[1:], v[4], v[5]])
K = {  # общие реплики: голос + имя
 "wfq": ["Und was ist jetzt dein Fazit?", "То який твій висновок?", "Так какой твой вывод?"], "wmq": ["Hm. Und zu welchem Schluss kommst du?", "Гм. І якого висновку ти доходиш?", "Хм. И к какому выводу ты приходишь?"],
 "wfn": ["Moment, spricht das wirklich dafür? Hör noch mal hin!", "Стривай, це точно аргумент «за» чи «проти»? Послухай ще раз!", "Погоди, это точно аргумент «за» или «против»? Послушай ещё раз!"], "wmn": ["Überleg noch mal: Ist das ein Vorteil oder ein Nachteil?", "Подумай ще раз: це перевага чи недолік?", "Подумай ещё раз: это преимущество или недостаток?"],
 "wfd": ["Danke, jetzt sehe ich viel klarer!", "Дякую, тепер мені все набагато ясніше!", "Спасибо, теперь мне всё гораздо яснее!"], "wmd": ["Stimmt, so hatte ich das noch gar nicht gesehen.", "Справді, з цього боку я ще не дивився.", "Верно, с этой стороны я ещё не смотрел."],
 "ffn": ["Halt, noch nicht! Hör noch einmal genau hin.", "Стій, ще не час! Послухай ще раз уважно.", "Стой, ещё рано! Послушай ещё раз внимательно."], "fmn": ["Stopp! Davor fehlt noch etwas.", "Стоп! Перед цим ще чогось бракує.", "Стоп! Перед этим ещё чего-то не хватает."],
 "ffq": ["Geschafft! Und wie war das jetzt noch mal?", "Готово! А тепер розкажи, як це було?", "Готово! А теперь расскажи, как это было?"], "fmq": ["Sauber gearbeitet! Fass das bitte kurz zusammen.", "Чиста робота! Підсумуй це коротко.", "Чистая работа! Подведи короткий итог."],
 "ffd": ["Genau so macht man das. Vielen Dank!", "Саме так це й роблять. Дуже дякую!", "Именно так это и делают. Большое спасибо!"], "fmd": ["Perfekt, auf dich ist Verlass!", "Чудово, на тебе можна покластися!", "Отлично, на тебя можно положиться!"],
 "tf+": ["Alles klar, ich weiß Bescheid!", "Усе ясно, я в курсі!", "Всё ясно, я в курсе!"], "tf-": ["Hä, warum denn so förmlich? Wir kennen uns doch!", "Га, чого так офіційно? Ми ж знайомі!", "Э, почему так официально? Мы же знакомы!"],
 "tsf+": ["Vielen Dank, dass Sie mir das sagen.", "Дуже дякую, що ви мені це сказали.", "Большое спасибо, что вы мне это сказали."], "tsf-": ["Hm, das klingt in meinen Ohren etwas seltsam.", "Гм, для мене це звучить трохи дивно.", "Хм, для меня это звучит немного странно."],
 "tsm+": ["Danke für den Hinweis, das ist sehr freundlich.", "Дякую, що сказали, це дуже люб’язно.", "Спасибо, что сказали, это очень любезно."], "tsm-": ["So spricht man aber nicht mit mir.", "Зі мною так не розмовляють.", "Со мной так не разговаривают."],
 "ta+": ["Ihr Schreiben ist bei uns eingegangen.", "Ваш лист до нас надійшов.", "Ваше письмо к нам поступило."], "ta-": ["Bitte formulieren Sie das sachlich und förmlich.", "Будь ласка, сформулюйте це по суті й офіційно.", "Пожалуйста, сформулируйте это по существу и официально."]}
seen = set()
for x in [y[3][0] for y in W + F] + [a[1] for y in W for a in y[4]] + [y[5][0] for y in W + F] + [s[0] for y in F for s in y[4]] + [z[0] for y in T for z in y[4:7]] + [k[0] for k in K.values()]: assert x not in seen, x; seen.add(x)
ids = {x["id"] for x in json.load(open("words/data/gram/de.json"))}
for y in W + F + T: assert y[-1] in ids, y[-1]
json.dump({"w": W, "f": F, "t": T, "k": K}, open("welt/tat.json", "w"), ensure_ascii=False, separators=(",", ":")); json.dump(sorted(seen), open("/tmp/tat_say.json", "w"), ensure_ascii=False)
print(len(W), len(F), len(T), "· фраз:", len(seen))
