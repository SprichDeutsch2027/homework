#!/usr/bin/env python3
"""Страницы курса DTZ B1 из JSON: часть урока (part1.json / part2.json) или домашний тест (hw.json, флаг --hw).

  python3 render_dtz.py part1.json --out part1.html --endpoint <ENDPOINT> --token <TOKEN>
  python3 render_dtz.py part2.json --out part2.html --audio audio --endpoint <ENDPOINT> --token <TOKEN>
  python3 render_dtz.py hw.json --hw --out homework_test.html --audio audio --endpoint <ENDPOINT> --token <TOKEN> [--site-url <адрес копии>]

Страница урока — рабочий лист: кнопки-буквы и поля для всех ответов, «Проверить» у каждого задания с ответами (ответы
закодированы, видны после проверки), оценка говорения преподавателем (A1/A2/B1 по Bewertungskriterien DTZ) и заметки,
Antwortbogen; «Сохранить результаты урока» отправляет отчёт и профиль .md преподавателю (тот же Google-скрипт, что у теста).
Плеер Hören (записи из audio/<id>.mp3 встраиваются; если записи нет — читает голос браузера), таймеры Sprechen.
Домашний тест: ответы, объяснения и тексты записей закодированы; проверка по разделам (засчитывается первая попытка),
затем правильные ответы, объяснения и тексты записей; отправка преподавателю (Google-скрипт навыка homework-test-builder):
письмо с отчётом, файлом профиля .md и записью голоса. Постоянные немецкие инструкции DTZ ставит этот скрипт.
Сезонное оформление — потом: python3 scripts/decor.py <файл> --state <состояние> (навык german-lesson-builder)."""
import argparse, base64, html, io, json, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dtz  # noqa: E402

E = lambda s: html.escape(str(s if s is not None else ""), quote=True)
NOTE = "Übungsmaterial im Format des Deutsch-Tests für Zuwanderer (DTZ) · kein offizielles Prüfungsmaterial"

HOEREN_INTRO = ("Sie hören Ansagen und Gespräche. Lesen Sie zuerst die Aufgabe, hören Sie dann den Text dazu. "
                "Sie hören jeden Text einmal. Für jede Aufgabe gibt es nur eine richtige Lösung.")
# постоянные инструкции — дословно по Modellsatz DTZ (Goethe-Institut / telc); в экзамене части называются «Aufgabe 1 … 5»
INSTR = {
    ("hoeren", 1): "Sie hören jetzt Ansagen am Telefon oder per Lautsprecher. Zu jedem Text gibt es eine Aufgabe. Bitte kreuzen Sie die richtige Antwort an.",
    ("hoeren", 2): "Sie hören jetzt Ansagen aus dem Radio. Zu jedem Text gibt es eine Aufgabe. Bitte kreuzen Sie die richtige Antwort an.",
    ("hoeren", 3): "Sie hören jetzt mehrere Gespräche. Zu jedem Gespräch lösen Sie zwei Aufgaben. Bitte kreuzen Sie die richtige Antwort an.",
    ("hoeren", 4): "Sie hören Aussagen zu einem Thema. Lesen Sie zunächst die Sätze a bis f. Sie haben dafür eine Minute Zeit. Entscheiden Sie dann beim Hören, welcher Satz zu welcher Aussage passt.",
    ("lesen", 1): "Lesen Sie die Aufgaben 1 bis 5 und den Text. {frage} Bitte kreuzen Sie die richtige Antwort an.",
    ("lesen", 2): "Lesen Sie zuerst die Aufgaben 6 bis 10 und suchen Sie dann in den Anzeigen a bis h: Welche Anzeige passt zu welcher Situation? Für eine Aufgabe gibt es keine Lösung. Kreuzen Sie in diesem Fall X an.",
    ("lesen", 3): "Lesen Sie die Meldungen und Mitteilungen und lösen Sie die Aufgaben 11 bis 16.",
    ("lesen", 4): "Lesen Sie zuerst die Aufgaben 17 bis 19 und suchen Sie dann die Informationen im Text.",
    ("lesen", 5): "Welche Wörter passen hier? Bitte kreuzen Sie die richtige Lösung an: a, b oder c.",
}
TITLE = {("hoeren", 1): "Ansagen am Telefon und Durchsagen", ("hoeren", 2): "Radioinformationen", ("hoeren", 3): "Gespräche",
         ("hoeren", 4): "Meinungsäußerungen", ("lesen", 1): "Kataloge, Register, Verzeichnisse", ("lesen", 2): "Anzeigen", ("lesen", 3): "Presse, formelle Mitteilungen",
         ("lesen", 4): "Informationsbroschüren", ("lesen", 5): "Formeller Brief"}
SCHREIBEN_I = "Wählen Sie eine Aufgabe aus: Aufgabe A oder Aufgabe B. Zeigen Sie, was Sie können: Schreiben Sie möglichst viel."
ICON = {"repeat": "🔁", "collage": "🖼️", "match": "🔗", "para": "🔁", "bild": "🗣️", "sprechen1": "🗣️", "sprechen3": "🗣️", "lesen": "📖",
        "hoeren": "🎧", "gram": "🧩", "schreiben": "✍️"}

UI = {
 "ru": {"plan": "План ответа", "rate": "Оценка преподавателя:", "notes": "заметки", "notes_ph": "ошибки, удачные фразы, что повторить", "tr_ph": "перевод на немецкий",
        "name_l": "Имя ученика или группы", "lang_t": "Sprechen · язык (Sprachliche Angemessenheit)", "save": "Сохранить результаты урока",
        "save_hint": "Отчёт и профиль .md придут преподавателю на почту и в таблицу.", "next_p2": "Дальше: Часть 2 →", "next_hw": "Дальше: домашнее задание →", "part": "Часть", "of": "из", "hw": "Домашнее задание", "repeat": "Повторение", "collage": "Визуальный словарь", "match": "Что с чем сочетается",
        "para": "Что значит то же самое?", "gram": "Grammatik kompakt", "schreiben": "Schreiben vorbereiten", "punkt": "Пункт", "idee": "Моя идея (по-немецки)",
        "satz": "Фраза", "woerter": "Wörter", "redemittel": "Redemittel", "ab": "Antwortbogen", "copy": "Antworten kopieren", "copied": "Скопировано ✓",
        "exam": "Режим экзамена: 1 раз", "speed": "Скорость", "stop": "■ Стоп", "text": "Text", "noaudio": "Записи нет — читает голос браузера",
        "plays_left": "осталось прослушиваний", "timer": "Таймер", "name": "Твоё имя", "check": "Проверить", "checked": "Проверено",
        "right": "Верно", "answer": "Правильный ответ", "transcript": "Текст записи", "words_t": "Слова урока", "hoeren_t": "Hören · аудирование",
        "lesen_t": "Lesen · чтение", "schreiben_t": "Schreiben · письмо", "sprechen_t": "Sprechen · запись ответа", "send": "Отправить преподавателю",
        "sending": "Отправляю…", "sent": "Отправлено ✓ Преподаватель получил результат.", "need_name": "Напиши своё имя вверху страницы.",
        "retry": "Отправить ещё раз", "server": "Ответ сервера: ", "fallback": "Не получилось отправить. Скопируй отчёт и пришли его преподавателю в мессенджере:",
        "copyrep": "Скопировать отчёт", "words": "слов", "pastes": "вставок из буфера", "choose": "Выбери задание:", "rec": "● Записать",
        "recstop": "■ Остановить", "recagain": "Записать заново", "mic_no": "Микрофон недоступен: запиши голосовое в мессенджере и отправь преподавателю.",
        "sec": "сек", "time_up": "Время вышло — так было бы на экзамене. Можно закончить.", "mirror": "Если кнопки не работают, открой тест по ссылке:",
        "ex_next": "Дальше", "ex_ok": "Понятно", "notchecked": "не проверялось", "result": "Результат", "min": "мин",
        "w_dir1": "Что значит слово?", "w_dir2": "Как это по-немецки?", "sp_hint": "Говори 60–90 секунд. Запись уйдёт вместе с заданием.",
        "plan_A": "Aufgabe A — её план мы составили на уроке."},
 "uk": {"plan": "План відповіді", "rate": "Оцінка викладача:", "notes": "нотатки", "notes_ph": "помилки, вдалі фрази, що повторити", "tr_ph": "переклад німецькою",
        "name_l": "Ім'я учня або групи", "lang_t": "Sprechen · мова (Sprachliche Angemessenheit)", "save": "Зберегти результати уроку",
        "save_hint": "Звіт і профіль .md прийдуть викладачеві на пошту й у таблицю.", "next_p2": "Далі: Частина 2 →", "next_hw": "Далі: домашнє завдання →", "part": "Частина", "of": "з", "hw": "Домашнє завдання", "repeat": "Повторення", "collage": "Візуальний словник", "match": "Що з чим поєднується",
        "para": "Що означає те саме?", "gram": "Grammatik kompakt", "schreiben": "Schreiben vorbereiten", "punkt": "Пункт", "idee": "Моя ідея (німецькою)",
        "satz": "Фраза", "woerter": "Wörter", "redemittel": "Redemittel", "ab": "Antwortbogen", "copy": "Antworten kopieren", "copied": "Скопійовано ✓",
        "exam": "Режим іспиту: 1 раз", "speed": "Швидкість", "stop": "■ Стоп", "text": "Text", "noaudio": "Запису немає — читає голос браузера",
        "plays_left": "залишилось прослуховувань", "timer": "Таймер", "name": "Твоє ім'я", "check": "Перевірити", "checked": "Перевірено",
        "right": "Правильно", "answer": "Правильна відповідь", "transcript": "Текст запису", "words_t": "Слова уроку", "hoeren_t": "Hören · аудіювання",
        "lesen_t": "Lesen · читання", "schreiben_t": "Schreiben · письмо", "sprechen_t": "Sprechen · запис відповіді", "send": "Надіслати викладачу",
        "sending": "Надсилаю…", "sent": "Надіслано ✓ Викладач отримав результат.", "need_name": "Напиши своє ім'я вгорі сторінки.",
        "retry": "Надіслати ще раз", "server": "Відповідь сервера: ", "fallback": "Не вдалося надіслати. Скопіюй звіт і надішли його викладачеві в месенджері:",
        "copyrep": "Скопіювати звіт", "words": "слів", "pastes": "вставок із буфера", "choose": "Обери завдання:", "rec": "● Записати",
        "recstop": "■ Зупинити", "recagain": "Записати знову", "mic_no": "Мікрофон недоступний: запиши голосове в месенджері й надішли викладачеві.",
        "sec": "с", "time_up": "Час вийшов — так було б на іспиті. Можна закінчити.", "mirror": "Якщо кнопки не працюють, відкрий тест за посиланням:",
        "ex_next": "Далі", "ex_ok": "Зрозуміло", "notchecked": "не перевірялося", "result": "Результат", "min": "хв",
        "w_dir1": "Що означає слово?", "w_dir2": "Як це німецькою?", "sp_hint": "Говори 60–90 секунд. Запис піде разом із завданням.",
        "plan_A": "Aufgabe A — її план ми склали на уроці."}}

CSS = """
:root{--paper:#FFFDF8;--ink:#2F2C28;--muted:#857E73;--acc:#E39A2D;--accsoft:#FBF0D6;--accline:#F2CF8E;--hand:#3D6CB5;--gap:#B9B1A3;--sheet:#F3F2EF;--ok:#1E8E5A;--bad:#C0473B}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16.5px/1.7 "Golos Text","Segoe UI",Roboto,Arial,sans-serif}
.page{max-width:900px;margin:0 auto;padding:34px 34px 30px}
.chap{display:flex;align-items:flex-end;gap:18px;border-bottom:1.5px solid var(--acc);padding-bottom:6px;margin-bottom:10px}
.chap h1{flex:1;margin:0;font-weight:400;font-size:34px;line-height:1.2;color:var(--acc)}
.bubble{width:54px;height:54px;border:2px solid var(--acc);border-radius:50% 50% 50% 8px;display:grid;place-items:center;color:var(--acc);font-size:24px;font-weight:600;margin-bottom:-28px;background:var(--paper)}
.sub{color:var(--muted);font-size:14px;margin:0 0 22px}
.sec{font-size:13px;letter-spacing:1.4px;text-transform:uppercase;color:var(--muted);margin:30px 0 4px}
.ex{margin:14px 0 30px;break-inside:avoid}
.ex h2{display:flex;align-items:center;gap:8px;margin:0 0 4px;font-size:19px;font-weight:600;color:var(--acc)}
.num{display:inline-grid;place-items:center;min-width:30px;height:30px;padding:0 7px;border-radius:15px;background:var(--acc);color:#fff;font-size:15px;font-weight:600}
.task{font-weight:600;margin:0 0 8px 46px}.it{margin-left:46px}.it p{margin:0;padding:3px 0}.n{display:inline-block;min-width:30px;font-weight:600}
.gap{display:inline-block;min-width:150px;border-bottom:1px solid var(--gap);height:1.1em;vertical-align:-2px}.gap.l{display:block;min-width:0;width:100%;height:1.6em}
.box{background:var(--accsoft);padding:8px 12px;border-radius:4px;margin:8px 0}.box p{margin:0;padding:1px 0}.box b{color:var(--acc)}
.reading{background:#fff;border:1px solid var(--accline);box-shadow:3px 4px 0 var(--accsoft);padding:14px 20px;margin:6px 0 10px}.reading p{margin:0 0 7px}
.collage,.pic img{display:block;width:100%;height:auto;border:1px solid var(--accline);border-radius:4px;box-shadow:3px 4px 0 var(--accsoft);background:#fff}
.match{display:grid;grid-template-columns:minmax(0,1.4fr) 42px minmax(0,1fr);gap:6px 12px;align-items:center}
.lt{width:34px;height:30px;border:1.5px solid var(--accline);border-radius:5px;text-align:center;font:600 17px "Golos Text",sans-serif;color:var(--hand);text-transform:lowercase}
.sheet{background:var(--sheet);border:1px solid #DDDAD3;border-radius:8px;padding:14px 18px 10px;margin:8px 0 6px}
.sh-h{font-weight:700;font-size:15px;letter-spacing:.3px;margin-bottom:2px}.sh-i{font-style:italic;margin:0 0 10px;color:#3E3A35}
.q{margin:10px 0 2px}.q .nr{display:inline-grid;place-items:center;min-width:28px;height:26px;border-radius:6px;background:#2F2C28;color:#fff;font-size:13px;font-weight:700;margin-right:8px;padding:0 5px}
.ch{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 8px 36px}
.ch button{border:1.5px solid #CFCAC0;background:#fff;border-radius:8px;padding:4px 10px;font:15px "Golos Text",sans-serif;color:var(--ink);cursor:pointer;text-align:left}
.ch button b{color:var(--acc);margin-right:6px}.ch button.on{border-color:var(--hand);background:#EAF0FA}
.ch button.ok{border-color:var(--ok);background:#E5F5EC}.ch button.bad{border-color:var(--bad);background:#FBE9E7}.ch button.right{outline:2px dashed var(--ok)}
.ch.letters button{min-width:38px;text-align:center}.ch.col{flex-direction:column;align-items:flex-start}
.wg{width:100%;border-collapse:collapse;background:#fff;font-size:15px}.wg td{border:1px solid #D8D3C8;padding:5px 9px;vertical-align:top}.wg td:first-child{white-space:nowrap;font-weight:600;width:1%}
.wg caption{font-weight:700;padding:4px;text-align:left}
.ads{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px;margin:8px 0}
.ad{background:#fff;border:1px solid #D8D3C8;border-radius:6px;padding:8px 11px;font-size:14.5px;line-height:1.5}.ad b{display:block;font-size:15px}.ad .lb{float:right;font-weight:700;color:var(--acc)}
.txt{background:#fff;border:1px solid #D8D3C8;border-radius:6px;padding:10px 14px;margin:8px 0;font-size:15.5px}.txt h4{margin:0 0 4px;font-size:15px}.txt p{margin:0 0 6px}
.gapnr{font-weight:700;color:var(--acc)}
.player{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0 4px}
.pb{border:0;background:var(--acc);color:#fff;border-radius:18px;padding:5px 14px;font:600 14.5px "Golos Text",sans-serif;cursor:pointer}.pb:disabled{background:#CFCAC0;cursor:default}
.pc{font-size:13px;color:var(--muted)}.ctl{display:flex;flex-wrap:wrap;gap:12px;align-items:center;font-size:14px;margin:4px 0 6px;color:var(--muted)}
.tm{border:1.5px solid var(--accline);background:#fff;border-radius:16px;padding:3px 12px;font:600 14px "Golos Text",sans-serif;cursor:pointer;color:var(--ink)}
.stick{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:8px 0}.stick div{background:#FFF6C9;border:1px solid #EBD889;padding:10px;text-align:center;font-weight:600;transform:rotate(-1deg)}
.stick div:nth-child(2n){transform:rotate(1.2deg)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:8px 0}.cards div{background:#fff;border:1px dashed var(--acc);border-radius:8px;padding:10px;text-align:center}
table.plan{width:100%;border-collapse:collapse;margin:8px 0}table.plan td,table.plan th{border:1px solid var(--accline);padding:6px 8px;text-align:left;vertical-align:top}table.plan th{color:var(--acc)}
.abt{width:100%;border-collapse:collapse;font-size:14px}.abt td{border:1px solid #D8D3C8;padding:3px 6px;text-align:center;min-width:34px}.abt td.l{text-align:left;font-weight:600;white-space:nowrap}
.btn{border:0;background:var(--acc);color:#fff;border-radius:8px;padding:9px 18px;font:600 15.5px "Golos Text",sans-serif;cursor:pointer;margin:6px 0}.btn:disabled{background:#CFCAC0}.nav{text-align:center}.nav a.btn{display:inline-block;text-decoration:none;font-size:17px;padding:12px 26px}
.why{margin:2px 0 8px 36px;padding:6px 10px;border-left:3px solid var(--acc);background:var(--accsoft);font-size:14px;line-height:1.45;border-radius:0 6px 6px 0}
.tr{margin:6px 0;padding:8px 12px;background:#fff;border:1px dashed #CFCAC0;border-radius:6px;font-size:14.5px}.tr p{margin:0 0 3px}
.score{font-weight:700;color:var(--hand);margin:6px 0}
textarea{width:100%;font:16px/1.6 "Golos Text",sans-serif;padding:10px;border:1.5px solid var(--accline);border-radius:6px;background:#fff}
input.name{font:17px "Golos Text",sans-serif;padding:7px 10px;border:1.5px solid var(--accline);border-radius:6px;width:100%;max-width:360px}
.mirror{background:#FFF4CC;border:2px solid #C0573E;border-radius:10px;padding:10px 14px;margin:18px 0}.mirror a{color:#A2412B;font-weight:600;word-break:break-all}
.foot{display:flex;justify-content:space-between;gap:10px;border-top:1px solid var(--accline);margin-top:30px;padding-top:6px;font-size:12.5px;color:var(--muted)}.foot b{color:var(--ink);font-weight:600}
.hidden{display:none}
input.ans,textarea.ans{width:100%;font:15.5px "Golos Text",sans-serif;padding:5px 8px;border:1.5px solid var(--accline);border-radius:5px;background:#fff;color:var(--hand);margin:2px 0 6px}
.box.plan{background:#EEF4EA}.box.plan b{color:#4E7A3A}
.rate{margin:8px 0;padding:8px 10px;border:1px dashed #9DB3D6;border-radius:8px;background:#F4F7FC;font-size:14px}.rate b{color:var(--hand)}
.rt{display:inline-block;margin:2px 10px 4px 0}.rt select{font:14px "Golos Text",sans-serif;padding:2px 4px}
input.lt.ok{border-color:var(--ok);background:#E5F5EC}input.lt.bad{border-color:var(--bad);background:#FBE9E7}
@media (max-width:700px){.page{padding:20px 14px}.task,.it{margin-left:0}.ch,.why{margin-left:0}.stick{grid-template-columns:repeat(2,1fr)}.match{grid-template-columns:1fr 40px 1fr}}
@media print{@page{size:A4;margin:14mm}body{background:#fff;font-size:11pt}.page{max-width:none;padding:0}.player,.ctl,.btn,.tm{display:none}.ex,.sheet,.txt,.ad{break-inside:avoid}}
"""


def enc(s, key):
    b = s.encode("utf-8"); k = key.encode("utf-8")
    return base64.b64encode(bytes(x ^ k[i % len(k)] for i, x in enumerate(b))).decode()


def img_uri(path, base, maxw=1600):
    if not path: return None
    p = path if os.path.isabs(path) else os.path.join(base, path)
    if not os.path.exists(p):
        print(f"ВНИМАНИЕ: картинки {path} нет — блок без неё"); return None
    raw = open(p, "rb").read()
    from PIL import Image
    try: animated = getattr(Image.open(p), "n_frames", 1) > 1
    except Exception: animated = False
    if animated and len(raw) > 1_500_000:   # анимация: GIF → анимированный WebP (меньше в 3–4 раза, движение сохраняется)
        from PIL import ImageSequence
        src = Image.open(p); fr = [f.convert("RGB") for f in ImageSequence.Iterator(src)]
        du = [f.info.get("duration", 100) for f in ImageSequence.Iterator(Image.open(p))]
        buf = io.BytesIO(); fr[0].save(buf, "WEBP", save_all=True, append_images=fr[1:], duration=du, loop=0, quality=80, method=6)
        raw = buf.getvalue(); p = p.rsplit(".", 1)[0] + ".webp"
    if len(raw) < 900_000 or animated:
        mime = {"png": "image/png", "gif": "image/gif", "webp": "image/webp"}.get(p.rsplit(".", 1)[-1].lower(), "image/jpeg")
        return f"data:{mime};base64," + base64.b64encode(raw).decode()
    from PIL import Image
    im = Image.open(p).convert("RGB")
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def paras(text):
    out = []
    for blk in re.split(r"\n\s*\n", str(text).strip()):
        if blk.startswith("## "): out.append(f"<h4>{E(blk[3:])}</h4>")
        else: out.append("<p>" + "<br>".join(E(x) for x in blk.split("\n")) + "</p>")
    return "".join(out)


class Page:
    def __init__(s, doc, a):
        s.doc, s.a, s.hw = doc, a, a.hw
        s.l1 = doc.get("l1", "ru"); s.T = UI.get(s.l1, UI["ru"])
        s.base = os.path.dirname(os.path.abspath(a.file))
        s.keys, s.why, s.beleg, s.lines, s.audio, s.slots, s.sections, s.secname = {}, {}, {}, {}, {}, [], {}, {}
        s.stufe = int(doc.get("stufe", 1)); s.lesson = doc.get("lesson", 0)

    # ---- общие куски ----
    def choice(s, qid, opts, letters=False, col=False):
        b = "".join(f'<button type="button" data-v="{E(v)}">' + (f"<b>{E(v)}</b>{E(t)}" if t else E(v)) + "</button>" for v, t in opts)
        return f'<div class="ch{" letters" if letters else ""}{" col" if col else ""}" data-q="{E(qid)}">{b}</div>'

    def slot(s, sec, qid, nr, obj, label=None):
        s.slots.append((sec, qid, nr))
        grp = sec[0] if s.hw and sec[:1] in ("H", "L") else sec
        if "loesung" in obj: s.keys[qid] = obj["loesung"]
        if obj.get("warum"): s.why[qid] = obj["warum"]
        if obj.get("beleg"): s.beleg[qid] = obj["beleg"]
        s.sections.setdefault(grp, []).append(qid)

    def abc(s, obj):
        return [(l, o) for l, o in zip("abc", obj.get("optionen", []))]

    def player(s, tx):
        tid = tx["id"]; s.lines[tid] = [[ln.get("sp", "f"), ln.get("t", "")] for ln in tx.get("lines", [])]
        mp3 = os.path.join(s.a.audio, tid + ".mp3") if s.a.audio else None
        has = mp3 and os.path.exists(mp3)
        if has:
            hp = os.path.join(s.a.audio, tid + ".hash"); sys.path.insert(0, os.path.dirname(__file__))
            import tts_dtz
            if os.path.exists(hp) and open(hp).read().strip() != tts_dtz.text_hash(tx):
                print(f"ВНИМАНИЕ: запись {tid} не совпадает с текстом (текст менялся) — перезапусти tts_dtz.py"); has = False
        if has: s.audio[tid] = "data:audio/mpeg;base64," + base64.b64encode(open(mp3, "rb").read()).decode()
        else: print(f"Запись {tid}: нет mp3 — на странице голос браузера")
        return (f'<div class="player" data-t="{E(tid)}"><button type="button" class="pb">▶ {E(tx.get("label", s.T["text"]))}</button>'
                f'<span class="pc"></span>{"" if has else "<span class=pc>· " + E(s.T["noaudio"]) + "</span>"}</div>')

    def sheet(s, kind, teil, body, extra="", frage=""):
        ins = INSTR[(kind, teil)].replace("{frage}", frage or "Wo finden Sie etwas Passendes?")
        return (f'<div class="sheet"><div class="sh-h">{"Hören" if kind == "hoeren" else "Lesen"} · Aufgabe {teil} · {E(TITLE[(kind, teil)])}</div>'
                f'{extra}<p class="sh-i">{E(ins)}</p>{body}</div>')

    def q(s, nr, text):
        return f'<p class="q"><span class="nr">{E(nr)}</span>{E(text)}</p>'

    # ---- упражнения ----
    def ex_head(s, ex, title):
        return f'<div class="ex"><h2><span class="num">{E(ex.get("num", ""))}</span><span>{ICON.get(ex["type"], "")}</span>{E(ex.get("title") or title)}</h2>' + \
               (f'<p class="task">{E(ex["task"])}</p>' if ex.get("task") else "")

    def field(s, key, label, rows=1, ph=""):
        """поле ответа: сохраняется в браузере и уходит в отчёт урока"""
        if rows > 1: return f'<textarea class="ans" data-k="{E(key)}" data-l="{E(label)}" rows="{rows}" placeholder="{E(ph)}"></textarea>'
        return f'<input class="ans" data-k="{E(key)}" data-l="{E(label)}" placeholder="{E(ph)}" autocomplete="off">'

    def rate(s, num, crits):
        """оценка говорения преподавателем по Bewertungskriterien Modellsatz DTZ: A1 / A2 / B1 + заметки"""
        sel = "".join(f'<label class="rt">{E(lab)} <select class="ans" data-k="{E(num)}-{E(code)}" data-l="{E(num)} · {E(lab)}">'
                      '<option value="">—</option><option>A1</option><option>A2</option><option>B1</option></select></label>' for code, lab in crits)
        return (f'<div class="rate"><b>{E(s.T["rate"])}</b> {sel}'
                + s.field(f"{num}-notes", f"{num} · {s.T['notes']}", 2, s.T["notes_ph"]) + "</div>")

    def r_repeat(s, ex):
        return s.ex_head(ex, s.T["repeat"]) + f'<div class="it"><div class="reading"><p>{E(ex.get("text", ""))}</p></div>' + \
            s.field(f'{ex.get("num", "П")}-text', f'{ex.get("num", "П")} · {s.T["repeat"]}', 6, s.T["tr_ph"]) + "</div></div>"

    def r_collage(s, ex):
        u = img_uri(ex.get("image"), s.base)
        body = f'<img class="collage" src="{u}" alt="Collage">' if u else "".join(f"<p>{E(x)}</p>" for x in ex.get("lines", []))
        return s.ex_head(ex, s.T["collage"]) + f'<div class="it">{body}</div></div>'

    def r_match(s, ex):
        perm, key = dtz.match_order(ex, s.lesson); pairs = ex["pairs"]; sec = ex.get("num", "1.2")
        ends = [p[1] for p in pairs] + list(ex.get("extra", [])); L = "abcdefghijkl"; keys = key.split()
        rows = ""
        for i in range(len(ends)):
            if i < len(pairs):
                qid = f"{sec}-{i + 1}"; s.slots.append((sec, qid, str(i + 1))); s.sections.setdefault(sec, []).append(qid)
                s.keys[qid] = keys[i][len(str(i + 1)):]
                rows += f'<div><span class="n">{i + 1}.</span>{E(pairs[i][0])}</div><input class="lt" data-q="{E(qid)}" maxlength="1" aria-label="{i + 1}">'
            else:
                rows += '<div></div><span></span>'
            rows += f'<div><span class="n">{L[i]}.</span>{E(ends[perm[i]])}</div>'
        return s.ex_head(ex, s.T["match"]) + f'<div class="it match">{rows}</div></div>'

    def r_para(s, ex):
        sec = ex.get("num", "1.3"); out = ""
        for i, it in enumerate(ex["items"], 1):
            qid = f"{sec}-{i}"; s.slot(sec, qid, str(i), it)
            out += s.q(str(i), it["satz"]) + s.choice(qid, s.abc(it), col=True)
        return s.ex_head(ex, s.T["para"]) + f'<div class="it">{out}</div></div>'

    def timer(s, minutes):
        return f'<button type="button" class="tm" data-min="{minutes}">⏱ {minutes}:00</button>'

    def r_bild(s, ex):
        u = img_uri(ex.get("image"), s.base)
        pic = f'<div class="pic"><img src="{u}" alt="Situation"></div>' if u else ""
        w = f'<div class="box"><b>{E(s.T["woerter"])}:</b> {E(" · ".join(ex.get("woerter", [])))}</div>' if ex.get("woerter") else ""
        rm = (f'<div class="box"><b>{E(s.T["redemittel"])}:</b>' + "".join(
            (f'<p><b>{E(x.get("teil", ""))}:</b> {E(" · ".join(x.get("de", [])))}</p>' if isinstance(x, dict) else f"<p>{E(x)}</p>")
            for x in ex["redemittel"]) + "</div>") if ex.get("redemittel") else ""
        fr = "".join(f"<p><span class=n>{i}.</span>{E(x)}</p>" for i, x in enumerate(ex.get("fragen", []), 1))
        return (s.ex_head(ex, "Sprechen · Aufgabe 2 · Informationsaustausch") + '<div class="it">' + pic +
                '<div class="sheet"><div class="sh-h">Teil A</div><p class="sh-i">Sie haben in einer Zeitschrift ein Foto gefunden. Berichten Sie Ihrer Gesprächspartnerin / Ihrem Gesprächspartner kurz: Was sehen Sie auf dem Foto? Was für eine Situation zeigt dieses Bild?</p>' + w +
                '<div class="sh-h" style="margin-top:10px">Teil B</div><p class="sh-i">Erzählen Sie: Welche Erfahrungen haben Sie damit?</p>' + fr +
                f'<div class="ctl">{s.timer(6)}</div></div>{s.plan_box(ex.get("plan"))}{rm}' + s.rate(ex.get("num", "1.4"), [("2a", "2a · Foto"), ("2b", "2b · Erfahrungen")]) + '</div></div>')

    def r_sprechen1(s, ex):
        st = "".join(f"<div>{x}</div>" for x in ["Name", "Geburtsort", "Wohnort", "Arbeit / Beruf", "Familie", "Sprachen"])
        fr = "".join(f"<p><span class=n>{i}.</span>{E(x)}</p>" for i, x in enumerate(ex.get("fragen", []), 1))
        return (s.ex_head(ex, "Sprechen · Aufgabe 1 · Sich vorstellen") + '<div class="it"><div class="sheet"><div class="sh-h">Teil A</div>'
                f'<p class="sh-i">Stellen Sie sich bitte vor.</p><div class="stick">{st}</div><div class="sh-h">Teil B · Nachfragen</div>{fr}'
                f'<div class="ctl">{s.timer(4)}</div></div>' + s.plan_box(ex.get("plan")) + s.rm_box(ex.get("redemittel")) + s.rate(ex.get("num", "1.5"), [("1a", "1a · Vorstellen"), ("1b", "1b · Nachfragen")]) + '</div></div>')

    def r_sprechen3(s, ex):
        cards = "".join(f"<div>{E(x)}</div>" for x in ex.get("punkte", []))
        rm = s.rm_box(ex.get("redemittel"))
        return (s.ex_head(ex, "Sprechen · Aufgabe 3 · Gemeinsam etwas planen") + '<div class="it"><div class="sheet">'
                f'<p class="sh-i">{E(ex.get("situation", ""))} Planen Sie, was Sie tun können. Hier haben Sie einige Notizen:</p>'
                f'<div class="cards">{cards}</div><div class="ctl">{s.timer(6)}</div></div>{s.plan_box(ex.get("plan"))}{rm}' + s.rate(ex.get("num", "1.5"), [("3", "3 · Planen")]) + '</div></div>')

    def r_gram(s, ex):
        num = ex.get("num", "2.3")
        it = "".join(f'<p><span class="n">{i}.</span><b>{E(x.get("marke", ""))}</b> {E(x.get("satz", ""))}</p>'
                     + s.field(f"{num}-{i}", f'{num} · {i}. {x.get("marke", "")} {x.get("satz", "")}') for i, x in enumerate(ex["items"], 1))
        return s.ex_head(ex, s.T["gram"]) + f'<div class="it">{it}</div></div>'

    def plan_box(s, steps):
        """план ответа: по шагам, что сказать / написать и в каком порядке"""
        if not steps: return ""
        return f'<div class="box plan"><b>{E(s.T["plan"])}</b>' + "".join(f"<p><span class=n>{i}.</span>{E(x)}</p>" for i, x in enumerate(steps, 1)) + "</div>"

    def rm_box(s, items):
        if not items: return ""
        return f'<div class="box"><b>{E(s.T["redemittel"])}</b>' + "".join(
            (f'<p><b>{E(x.get("teil", ""))}:</b> {E(" · ".join(x.get("de", [])))}</p>' if isinstance(x, dict) else f"<p>{E(x)}</p>") for x in items) + "</div>"

    def aufgabe_html(s, au, with_rm=False):
        p = "".join(f"<p>• {E(x)}</p>" for x in au.get("punkte", []))
        return (f'<div class="sheet"><div class="sh-h">{E(au.get("titel", "Aufgabe"))}{(" · " + E(au["art"])) if au.get("art") else ""}</div>'
                f'<p class="sh-i">{E(au.get("situation", ""))}</p><p class="sh-i">Schreiben Sie etwas über folgende Punkte:</p>{p}</div>' + (s.plan_box(au.get("plan")) + s.rm_box(au.get("redemittel")) if with_rm else ""))

    def r_schreiben(s, ex):
        au = ex.get("aufgabe", {})
        num = ex.get("num", "2.4")
        rows = "".join(f"<tr><td>{E(x)}</td><td>{s.field(f'{num}-p{i}-idee', f'{num} · {x} · Idee')}</td><td>{s.field(f'{num}-p{i}-satz', f'{num} · {x} · Satz', 2)}</td></tr>"
                       for i, x in enumerate(au.get("punkte", []), 1))
        rm = ""
        for r in ex.get("redemittel", []):
            rm += f'<p><b>{E(r.get("teil", ""))}:</b> {E(" · ".join(r.get("de", [])))}</p>'
        return (s.ex_head(ex, s.T["schreiben"]) + f'<div class="it"><p class="sh-i">{E(SCHREIBEN_I)}</p>{s.aufgabe_html(au)}'
                + s.plan_box(ex.get("plan")) +
                f'<table class="plan"><tr><th>{E(s.T["punkt"])}</th><th>{E(s.T["idee"])}</th><th>{E(s.T["satz"])}</th></tr>{rows}</table>'
                + (f'<div class="box"><b>{E(s.T["redemittel"])}</b>{rm}</div>' if rm else "") + "</div></div>")

    def r_lesen(s, ex, sec):
        teil = ex["teil"]; its = dtz.items(ex); body = ""
        if teil == 1:
            wg = ex.get("wegweiser", {})
            rows = "".join(f"<tr><td>{E(z[0])}</td><td>{E(' · '.join(z[1:]) if len(z) > 1 else '')}</td></tr>" for z in wg.get("zeilen", []))
            body += f'<table class="wg"><caption>{E(wg.get("titel", ""))}</caption>{rows}</table>'
            bs = ex.get("beispiel")
            if bs:
                body += s.q("0", bs["situation"]) + '<div class="ch col">' + "".join(
                    f'<button type="button" class="{"on" if l == bs.get("loesung") else ""}" disabled><b>{l}</b>{E(o)}</button>' for l, o in zip("abc", bs.get("optionen", []))) + "</div>"
            for nr, kind, obj, opts in its:
                qid = f"{sec}-{nr}"; s.slot(sec, qid, nr, obj); body += s.q(nr, obj.get("situation", "")) + s.choice(qid, s.abc(obj), col=True)
        elif teil == 2:
            ads = "".join(f'<div class="ad"><span class="lb">{l}</span><b>{E(ad.get("titel", ""))}</b>{E(ad.get("text", ""))}</div>'
                          for l, ad in zip("abcdefgh", ex.get("anzeigen", [])))
            qs = ""
            bs = ex.get("beispiel")
            if bs: qs += s.q("0", bs["situation"]) + f'<div class="ch letters"><button type="button" class="on" disabled>{E(bs.get("loesung", ""))}</button></div>'
            for nr, kind, obj, opts in its:
                qid = f"{sec}-{nr}"; s.slot(sec, qid, nr, obj)
                qs += s.q(nr, obj.get("situation", "")) + s.choice(qid, [(l, "") for l in "abcdefghx"], letters=True)
            body += qs + f'<div class="ads">{ads}</div>'
        elif teil == 3:
            k = 0
            for tx in ex.get("texte", []):
                body += f'<div class="txt"><h4>{E(tx.get("titel", ""))}</h4>{paras(tx.get("text", ""))}</div>'
                for au in tx.get("aufgaben", []):
                    nr, kind, obj, opts = its[k]; k += 1; qid = f"{sec}-{nr}"; s.slot(sec, qid, nr, obj)
                    if kind == "rf": body += s.q(nr, obj.get("aussage", "")) + s.choice(qid, [("r", "richtig"), ("f", "falsch")])
                    else: body += s.q(nr, obj.get("stamm", "")) + s.choice(qid, s.abc(obj), col=True)
        elif teil == 4:
            body += f'<div class="txt"><h4>{E(ex.get("titel", ""))}</h4>{paras(ex.get("text", ""))}</div>'
            for nr, kind, obj, opts in its:
                qid = f"{sec}-{nr}"; s.slot(sec, qid, nr, obj); body += s.q(nr, obj.get("aussage", "")) + s.choice(qid, [("r", "richtig"), ("f", "falsch")])
        elif teil == 5:
            br = E(ex.get("brief", ""))
            br = re.sub(r"\[(\d{1,2})\]", lambda m: f'<span class="gapnr">({m.group(1)})</span> <span class="gap" style="min-width:90px"></span>', br)
            body += f'<div class="txt"><h4>{E(ex.get("titel", ""))}</h4>' + "".join(f"<p>{p}</p>" for p in br.split("\n") if p.strip()) + "</div>"
            bs = ex.get("beispiel")
            if bs: body += s.q("0", "Beispiel") + '<div class="ch">' + "".join(
                f'<button type="button" class="{"on" if l == bs.get("loesung") else ""}" disabled><b>{l}</b>{E(o)}</button>' for l, o in zip("abc", bs.get("optionen", []))) + "</div>"
            for nr, kind, obj, opts in its:
                qid = f"{sec}-{nr}"; s.slot(sec, qid, nr, obj); body += s.q(nr, "") + s.choice(qid, s.abc(obj))
        kon = f'<p class="sh-i">{E(ex["kontext"])}</p>' if ex.get("kontext") else ""
        return s.sheet("lesen", teil, body, kon, ex.get("frage", ""))

    def r_hoeren(s, ex, sec):
        teil = ex["teil"]; its = dtz.items(ex); body = ""; k = 0
        if teil == 4:
            body += f'<p class="sh-i">Thema: {E(ex.get("thema", ""))}</p><div class="box">' + "".join(
                f"<p><b>{l}</b> {E(t)}</p>" for l, t in zip("abcdef", ex.get("saetze", []))) + "</div>"
        bs = ex.get("beispiel")
        if bs and bs.get("lines"):   # Beispiel: прослушивается, ответ показан (как в экзамене)
            bs.setdefault("label", "Beispiel" + (f" · {bs['name']}" if bs.get("name") else ""))
            body += s.player(bs)
            if teil == 4: body += s.q("0", bs.get("name", "")) + f'<div class="ch letters"><button type="button" class="on" disabled>{E(bs.get("loesung", ""))}</button></div>'
            else: body += s.q("0", bs.get("stamm", "")) + '<div class="ch col">' + "".join(
                f'<button type="button" class="{"on" if l == bs.get("loesung") else ""}" disabled><b>{l}</b>{E(o)}</button>' for l, o in zip("abc", bs.get("optionen", []))) + "</div>"
        for j, tx in enumerate(ex.get("texte", []), 1):
            tx.setdefault("label", f"{s.T['text']} {j}" + (f" · {tx['name']}" if tx.get("name") else ""))
            body += s.player(tx)
            n_items = 2 if teil == 3 else 1
            for _ in range(n_items):
                nr, kind, obj, opts = its[k]; k += 1; qid = f"{sec}-{nr}"; s.slot(sec, qid, nr, obj)
                if kind == "rf": body += s.q(nr, obj.get("aussage", "")) + s.choice(qid, [("r", "richtig"), ("f", "falsch")])
                elif kind == "af": body += s.q(nr, tx.get("name", "")) + s.choice(qid, [(l, "") for l in "abcdef"], letters=True)
                else: body += s.q(nr, obj.get("stamm", "")) + s.choice(qid, s.abc(obj), col=True)
            body += f'<div class="tr hidden" data-tr="{E(tx["id"])}"></div>'
        return s.sheet("hoeren", teil, body)

    def r_exam(s, ex):
        sec = ex.get("num") or f'{"H" if ex["type"] == "hoeren" else "L"}{ex["teil"]}'
        inner = s.r_lesen(ex, sec) if ex["type"] == "lesen" else s.r_hoeren(ex, sec)
        title = f'{"Hören" if ex["type"] == "hoeren" else "Lesen"} · Aufgabe {ex["teil"]}' + (" · Folge 1" if ex["type"] == "hoeren" and not s.hw else "")
        ctl = ""
        if ex["type"] == "hoeren" and not s.hw:
            ctl = (f'<div class="ctl"><label><input type="checkbox" class="exmode"> {E(s.T["exam"])}</label>'
                   f'<label>{E(s.T["speed"])} <select class="spd"><option value="0.85">0,85</option><option value="1" selected>1</option></select></label>'
                   f'<button type="button" class="tm stopall">{E(s.T["stop"])}</button></div>')
        intro = f'<p class="sh-i">{E(HOEREN_INTRO)}</p>' if ex["type"] == "hoeren" else ""
        return s.ex_head(ex, title) + f'<div class="it">{ctl}{intro}{inner}</div></div>'

    # ---- сборка ----
    def lesson_body(s):
        d = s.doc; out = ""
        out += (f'<div class="ex"><p class="task" style="margin-left:0">{E(s.T["name_l"])}</p><input class="name" id="who" autocomplete="off"></div>')
        for ex in d["exercises"]:
            t = ex["type"]
            out += {"repeat": s.r_repeat, "collage": s.r_collage, "match": s.r_match, "para": s.r_para, "bild": s.r_bild,
                    "sprechen1": s.r_sprechen1, "sprechen3": s.r_sprechen3, "gram": s.r_gram, "schreiben": s.r_schreiben}.get(t, s.r_exam)(ex)
            sec = ex.get("num") or ""
            if t in ("hoeren", "lesen") and not ex.get("num"): sec = f'{"H" if t == "hoeren" else "L"}{ex["teil"]}'
            if sec in s.sections and sec not in s.secname:
                s.secname[sec] = f'{sec} · ' + {"match": ex.get("title") or s.T["match"], "para": ex.get("title") or s.T["para"]}.get(t, f'{"Hören" if t == "hoeren" else "Lesen"} Aufgabe {ex.get("teil", "")}')
                out = out[:-len("</div>")] + (f'<button type="button" class="btn chk" data-sec="{E(sec)}">{E(s.T["check"])}</button> '
                                              f'<span class="score" data-score="{E(sec)}"></span></div>')
        if any(e["type"] in ("bild", "sprechen1", "sprechen3") for e in d["exercises"]):
            out += (s.ex_head({"type": "bild", "num": "🗣️"}, s.T["lang_t"]) + '<div class="it">'
                    + s.rate("Sprechen", [("aus", "Aussprache / Intonation"), ("flu", "Flüssigkeit"), ("kor", "Korrektheit"), ("wor", "Wortschatz")]) + "</div></div>")
        if s.slots:
            secs = []
            for sec, qid, nr in s.slots:
                if not secs or secs[-1][0] != sec: secs.append((sec, []))
                secs[-1][1].append((qid, nr))
            rows = "".join(f'<tr><td class="l">{E(sec)}</td>' + "".join(f'<td data-ab="{E(q)}"><small>{E(n)}</small> <b></b></td>' for q, n in lst) + "</tr>" for sec, lst in secs)
            out += (f'<div class="ex"><h2><span class="num">✓</span>{E(s.T["ab"])}</h2><div class="it"><table class="abt">{rows}</table>'
                    f'<button type="button" class="btn" id="abcopy">{E(s.T["copy"])}</button> <span id="abmsg" class="pc"></span></div></div>')
        out += (f'<div class="sec">💾</div><div class="ex"><p class="pc">{E(s.T["save_hint"])}</p><button type="button" class="btn" id="send">{E(s.T["save"])}</button> <span id="msg"></span>'
                f'<div id="fb" class="hidden"><p>{E(s.T["fallback"])}</p><p id="err" class="pc"></p><textarea id="rep" rows="8"></textarea>'
                f'<button type="button" class="btn" id="repcopy">{E(s.T["copyrep"])}</button></div></div>')
        if s.a.next_url:   # переход дальше: часть 1 → часть 2 → домашнее задание
            lab = s.T["next_hw"] if s.doc.get("part", 1) >= s.doc.get("nparts", 2) else s.T["next_p2"]
            out += f'<div class="ex nav"><a class="btn" href="{E(s.a.next_url)}">{E(lab)}</a></div>'
        return out

    def hw_body(s):
        d, T = s.doc, s.T; out = f'<div class="ex"><p class="task" style="margin-left:0">{E(T["name"])}</p><input class="name" id="who" autocomplete="off"></div>'
        rnd = random.Random(dtz.seed_of("words", d.get("id")))
        W = d.get("words", [])
        if W:
            pos = dtz.positions(len(W), rnd); cards = ""
            for i, w in enumerate(W):
                qid = f"W-{i + 1}"; de2l1 = i % 2 == 0
                others = [x for x in W if x is not w]; rnd.shuffle(others); dist = others[:2]
                right = w["tr"] if de2l1 else w["w"]; opts = [(x["tr"] if de2l1 else x["w"]) for x in dist]; opts.insert(pos[i], right)
                s.keys[qid] = "abc"[pos[i]]; s.slots.append(("W", qid, str(i + 1))); s.sections.setdefault("W", []).append(qid)
                s.why[qid] = re.sub(r"</?u>", "", (w.get("why") or "") + ("\n" if w.get("why") else "") + f'{w["w"]} — {w["tr"]}. {w.get("ex", "")} — {w.get("ex_tr", "")}')
                cards += s.q(str(i + 1), (T["w_dir1"] + " " + w["w"]) if de2l1 else (T["w_dir2"] + " " + w["tr"])) + s.choice(qid, [(l, o) for l, o in zip("abc", opts)], col=True)
            out += self_sec("W", "🃏 " + T["words_t"], cards, T)
        hp = "".join(s.r_exam(dict(x, type="hoeren", num=f'H{x["teil"]}')) for x in d.get("hoeren", []))
        if hp: out += self_sec("H", "🎧 " + T["hoeren_t"], hp, T)
        lp = "".join(s.r_exam(dict(x, type="lesen", num=f'L{x["teil"]}')) for x in d.get("lesen", []))
        if lp: out += self_sec("L", "📖 " + T["lesen_t"], lp, T, timer=(6 * len(d.get("lesen", [])) if s.stufe == 3 else 0))
        sch = d.get("schreiben")
        if sch:
            au = sch.get("aufgaben", [])
            sel = "".join(f'<label style="margin-right:16px"><input type="radio" name="auf" value="{E(x.get("titel", "")[-1:])}"{" checked" if i == 0 else ""}> {E(x.get("titel", ""))}</label>' for i, x in enumerate(au))
            tm = f' {s.timer(30)}' if s.stufe == 3 else ""
            out += (f'<div class="sec">✍️ {E(T["schreiben_t"])}</div><div class="ex"><p class="sh-i">{E(SCHREIBEN_I)}</p>'
                    + "".join(s.aufgabe_html(x, with_rm=True) for x in au) + f'<p class="pc">{E(T["plan_A"])}</p><p><b>{E(T["choose"])}</b> {sel}{tm}</p>'
                    f'<textarea id="brief" rows="12" autocomplete="off" spellcheck="false" autocorrect="off" autocapitalize="off"></textarea>'
                    f'<p class="pc"><span id="wc">0</span> {E(T["words"])} · {E(T["words"])}: {E(dtz.STUFE[s.stufe]["words"])}</p></div>')
        sp = d.get("sprechen")
        if sp:
            pts = "".join(f"<p>• {E(x)}</p>" for x in sp.get("punkte", []))
            out += (f'<div class="sec">🎤 {E(T["sprechen_t"])}</div><div class="ex"><div class="sheet"><div class="sh-h">{E(sp.get("titel", ""))}</div>'
                    f'<p class="sh-i">{E(sp.get("task", ""))}</p>{pts}</div>{s.plan_box(sp.get("plan"))}{s.rm_box(sp.get("redemittel"))}<p class="pc">{E(T["sp_hint"])}</p>'
                    f'<button type="button" class="btn" id="rec">{E(T["rec"])}</button> <span id="rect" class="pc"></span><div id="recout"></div></div>')
        out += (f'<div class="sec">📨</div><div class="ex"><button type="button" class="btn" id="send">{E(T["send"])}</button> <span id="msg"></span>'
                f'<div id="fb" class="hidden"><p>{E(T["fallback"])}</p><p id="err" class="pc"></p><textarea id="rep" rows="8"></textarea>'
                f'<button type="button" class="btn" id="repcopy">{E(T["copyrep"])}</button></div></div>')
        # 08.12: резервной ссылки внизу страницы больше нет (--site-url принимается, но не выводится)
        return out

    def build(s):
        d = s.doc
        body = s.hw_body() if s.hw else s.lesson_body()
        title = d.get("title", "DTZ")
        part = f'{s.T["hw"]}' if s.hw else f'{s.T["part"]} {d.get("part", 1)} {s.T["of"]} {d.get("nparts", 2)}'
        bub = "🏠" if s.hw else str(d.get("part", 1))
        sub = f'DTZ B1 · Lektion {s.lesson} · {d.get("feld", "")} · {dtz.STUFE[s.stufe]["name"]}'
        key = "k" + format(dtz.seed_of("key", d.get("id", title), s.lesson), "x")
        secret = {"keys": s.keys, "why": s.why, "beleg": s.beleg, "lines": s.lines}   # ответы закодированы: видны только после «Проверить»
        words = [{"w": w.get("w"), "tr": w.get("tr")} for w in d.get("words", [])]
        cfg = {"hw": s.hw, "id": d.get("id") or f"dtz_U{s.lesson}_p{d.get('part', 1)}", "lesson": s.lesson, "title": title,
               "lessonName": d.get("lesson_name") or f"DTZ · Lektion {s.lesson} · {title}", "stufe": s.stufe,
               "plays": dtz.STUFE[s.stufe]["plays"] if s.hw else 0, "rate": dtz.STUFE[s.stufe]["rate"] if s.hw else 1,
               "endpoint": s.a.endpoint, "token": s.a.token, "k": key, "ui": s.T, "l1": s.l1, "sections": s.sections,
               "slots": [[a, b, c] for a, b, c in s.slots], "next": d.get("next", {}), "nwords": words,
               "auf": [x.get("titel", "") for x in (d.get("schreiben") or {}).get("aufgaben", [])],
               "sp": d.get("sprechen", {}).get("max_sec", 90) if d.get("sprechen") else 0}
        if s.hw: s.secname.update({"W": s.T["words_t"], "H": "Hören", "L": "Lesen"})
        cfg.update({"secname": s.secname, "part": d.get("part", 0)})
        js = JS.replace("__CFG__", json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")).replace("__SEC__", json.dumps(enc(json.dumps(secret, ensure_ascii=False), key))) \
               .replace("__AUD__", json.dumps(s.audio))
        return (f'<!DOCTYPE html><html lang="{E(s.l1)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>{E(title)} · {E(part)} · DTZ</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                f'<link href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600;700&family=Caveat:wght@500&display=swap" rel="stylesheet"><style>{CSS}</style></head><body>'
                f'<div class="page"><div class="chap"><h1>{E(title)}</h1><div class="bubble">{bub}</div></div><p class="sub">{E(sub)}</p>{body}'
                f'<div class="foot"><span>{E(NOTE)}</span><span>{E(title)} · {E(part)} · <b>DTZ B1</b></span></div></div><script>{js}</script></body></html>')


def self_sec(sid, title, body, T, timer=0):
    tm = f' <button type="button" class="tm" data-min="{timer}">⏱ {timer}:00</button>' if timer else ""
    return (f'<div class="sec">{E(title)}{tm}</div><div data-sec="{sid}">{body}<button type="button" class="btn chk" data-sec="{sid}">{E(T["check"])}</button>'
            f' <span class="score" data-score="{sid}"></span></div>')


JS = r"""(()=>{
const C=__CFG__,SEC=__SEC__,AUD=__AUD__,U=C.ui,$=id=>document.getElementById(id),QA=(s,r)=>Array.from((r||document).querySelectorAll(s));
/* 08.12: вместе с собеседником — во время урока сайт (mn.js) пересылает выбранное и вписанное: ученик и преподаватель видят ответы друг друга.
   Протокол слоя interact.py: window.__ia {patch, setAll, full, mem} и событие «ia:change»; часть «dtz» добавляется к нему (или создаёт его). */
const EXT=(()=>{let MEM=false,apply=()=>{},getAll=()=>({});const name="dtz";
 const wrap=()=>{let ia=window.__ia,own=false;if(!ia){ia=window.__ia={v:2,ready:false,patch:()=>0,setAll:()=>0,mem:()=>{},full:()=>({})};own=true}
  if(ia._dtz)return;ia._dtz=1;const P=ia.patch,A=ia.setAll,F=ia.full,M=ia.mem;
  ia.patch=function(x){let n=P.apply(ia,arguments)||0;const p=x&&x[name];if(p&&typeof p==="object"){const s={};(Array.isArray(p.s)?p.s:[]).slice(0,400).forEach(e=>{if(Array.isArray(e)&&typeof e[0]==="string")s[e[0]]=e[1]});apply(s,Array.isArray(p.d)?p.d.slice(0,400):[],false);n++}return n};
  ia.setAll=function(all){let n=A.apply(ia,arguments)||0;const v=all&&all[name];if(v&&typeof v==="object"){apply(v,[],true);n++}return n};
  ia.full=function(){const o=F.apply(ia,arguments)||{};o[name]=getAll();return o};
  ia.mem=function(on){MEM=!!on;return M.apply(ia,arguments)};
  if(own){ia.ready=true;try{document.dispatchEvent(new CustomEvent("ia:ready"))}catch(e){}}};
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",wrap);else setTimeout(wrap,0);
 return {mem:()=>MEM,on:(g,a)=>{getAll=g;apply=a},
  emit:(s,d)=>{try{document.dispatchEvent(new CustomEvent("ia:change",{detail:{x:{[name]:{s:s||[],d:d||[]}}}}))}catch(e){}}}})();
const dec=s=>{const b=Uint8Array.from(atob(s),c=>c.charCodeAt(0)),k=new TextEncoder().encode(C.k);return JSON.parse(new TextDecoder().decode(b.map((x,i)=>x^k[i%k.length])))};
let S=null;const sec=()=>S||(S=dec(SEC));
const esc=s=>String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;");
const LSK="dtz_"+C.id;let ST={};try{ST=JSON.parse(localStorage.getItem(LSK)||"{}")}catch(e){}
ST.a=ST.a||{};ST.t=ST.t||{};ST.done=ST.done||{};const save=()=>{if(EXT.mem())return;try{localStorage.setItem(LSK,JSON.stringify(ST))}catch(e){}};
const t0=Date.now();
/* ---- выбор ответа, поля, оценки ---- */
function pick(div,v,quiet){QA("button",div).forEach(b=>b.classList.toggle("on",b.dataset.v===v));ST.a[div.dataset.q]=v;if(!quiet)save();ab()}
QA(".ch[data-q]").forEach(div=>{div.addEventListener("click",e=>{const b=e.target.closest("button");if(!b||b.disabled)return;pick(div,b.dataset.v);EXT.emit([["a:"+div.dataset.q,b.dataset.v]])});
 if(ST.a[div.dataset.q])pick(div,ST.a[div.dataset.q],true)});
QA("input.lt").forEach(inp=>{if(ST.a[inp.dataset.q])inp.value=ST.a[inp.dataset.q];inp.addEventListener("input",()=>{inp.value=inp.value.toLowerCase().replace(/[^a-l]/g,"");ST.a[inp.dataset.q]=inp.value;save();ab();EXT.emit([["a:"+inp.dataset.q,inp.value]])})});
const tq={};let tqT=0;const tFlush=()=>{const s=Object.entries(tq).map(([k,v])=>["t:"+k,v]);Object.keys(tq).forEach(k=>delete tq[k]);if(s.length)EXT.emit(s)};
QA(".ans[data-k]").forEach(f=>{if(ST.t[f.dataset.k]!=null)f.value=ST.t[f.dataset.k];f.addEventListener(f.tagName==="SELECT"?"change":"input",()=>{ST.t[f.dataset.k]=f.value;save();
 tq[f.dataset.k]=String(f.value).slice(0,400);clearTimeout(tqT);tqT=setTimeout(tFlush,350)})});
/* ---- Antwortbogen ---- */
function ab(){QA("td[data-ab]").forEach(td=>{td.querySelector("b").textContent=ST.a[td.dataset.ab]||""})}
function abLine(){const g={};C.slots.forEach(([s,q,n])=>{(g[s]=g[s]||[]).push(n+(ST.a[q]||"–"))});return "Lektion "+C.lesson+" · Antworten: "+Object.entries(g).map(([s,v])=>s+": "+v.join(" ")).join(" | ")}
if($("abcopy"))$("abcopy").onclick=async()=>{const t=abLine();try{await navigator.clipboard.writeText(t);$("abmsg").textContent=U.copied}catch(e){prompt("",t)}};
ab();
/* ---- плеер ---- */
const A=new Audio();let tok=0;const PS={};
function voices(){return (speechSynthesis.getVoices()||[]).filter(x=>/^de/i.test(x.lang))}
function ttsPlay(lines,rate,done){const my=++tok;speechSynthesis.cancel();const vs=voices(),male=vs.find(v=>/male|mann|hans|stefan|conrad|markus|yannick|klaus|daniel|günter|jonas/i.test(v.name)&&!/female/i.test(v.name)),
 fem=vs.find(v=>/female|frau|anna|katja|hedda|marlene|petra|vicki|helena|amala|seraphina/i.test(v.name))||vs[0];let i=0;
 const nx=()=>{if(my!==tok)return;if(i>=lines.length){done&&done();return}const [sp,t]=lines[i++],u=new SpeechSynthesisUtterance(t);u.lang="de-DE";
  u.voice=(/^m/.test(sp)?(male||fem):fem)||null;u.pitch=/^m/.test(sp)&&!male?0.6:1;u.rate=0.95*rate;u.onend=()=>setTimeout(nx,350);speechSynthesis.speak(u)};nx()}
function stopAll(){tok++;try{A.pause()}catch(e){}try{speechSynthesis.cancel()}catch(e){}}
function limitOf(el){if(C.hw)return C.plays;const ex=el.closest(".ex"),m=ex&&ex.querySelector(".exmode");return m&&m.checked?1:0}
function rateOf(el){if(C.hw)return C.rate;const ex=el.closest(".ex"),s=ex&&ex.querySelector(".spd");return s?+s.value:1}
function pcText(id,lim){const n=(PS[id]||0);return lim?" "+Math.max(lim-n,0)+" · "+U.plays_left:(n?" ×"+n:"")}
QA(".player").forEach(p=>{const id=p.dataset.t,b=p.querySelector(".pb"),pc=p.querySelector(".pc");pc.textContent=pcText(id,limitOf(p));
 b.onclick=()=>{const lim=limitOf(p);if(lim&&(PS[id]||0)>=lim)return;stopAll();PS[id]=(PS[id]||0)+1;pc.textContent=pcText(id,lim);if(lim&&PS[id]>=lim)b.disabled=true;
  if(AUD[id]){A.src=AUD[id];try{A.preservesPitch=true}catch(e){}A.playbackRate=rateOf(p);A.play().catch(()=>ttsPlay(sec().lines[id]||[],rateOf(p)))}
  else ttsPlay(sec().lines[id]||[],rateOf(p))}});
QA(".exmode").forEach(m=>m.onchange=()=>{QA(".player",m.closest(".ex")).forEach(p=>{const id=p.dataset.t;PS[id]=0;p.querySelector(".pb").disabled=false;p.querySelector(".pc").textContent=pcText(id,limitOf(p))})});
QA(".stopall").forEach(b=>b.onclick=stopAll);
/* ---- таймеры ---- */
QA(".tm[data-min]").forEach(b=>{let iv=null,left=+b.dataset.min*60;const show=()=>b.textContent="⏱ "+Math.floor(left/60)+":"+String(left%60).padStart(2,"0");
 b.onclick=()=>{if(iv){clearInterval(iv);iv=null;return}iv=setInterval(()=>{left--;show();if(left<=0){clearInterval(iv);iv=null;b.textContent="⏱ 0:00 · "+U.time_up}},1000)}});
/* ---- имя ---- */
/* 08.12: вошёл на сайт — имя не спрашиваем: берётся имя учётной записи, поле прячется */
const nick=()=>{try{return(window.siteAcc&&window.siteAcc.nick&&window.siteAcc.nick())||""}catch(e){return""}};
const who=()=>nick()||(($("who")||{}).value||"").trim();if($("who")){if(ST.who)$("who").value=ST.who;$("who").oninput=()=>{ST.who=(($("who")||{}).value||"").trim();save()}}
const accWho=()=>{const n=nick(),w=$("who");if(!n||!w)return;w.value=n;if(w.dataset.acc)return;w.dataset.acc=1;w.hidden=true;
 if(!document.querySelector(".sd-who"))w.insertAdjacentHTML("afterend",'<span class="sd-who">✓ '+esc(n)+'</span>')};
document.addEventListener("DOMContentLoaded",()=>setTimeout(accWho,0));addEventListener("load",accWho);setTimeout(accWho,1500);setTimeout(accWho,4000);
/* ---- проверка разделов (первая попытка) ---- */
const res={};const WHO={W:"lyuda"};
function mark(sid,silent){const K=sec(),qs=C.sections[sid]||[];let ok=0;const ex=[];
 qs.forEach(q=>{const r=K.keys[q],g=ST.a[q],div=document.querySelector('.ch[data-q="'+q+'"]'),inp=document.querySelector('input.lt[data-q="'+q+'"]');if(g===r)ok++;
  if(inp){inp.disabled=true;inp.classList.add(g===r?"ok":"bad");if(g!==r&&inp.previousElementSibling)inp.previousElementSibling.insertAdjacentHTML("beforeend",' <span class="pc">→ '+esc(r)+'</span>')}
  if(div){QA("button",div).forEach(b=>{b.disabled=true;b.classList.remove("ok","bad","right");if(b.dataset.v===g)b.classList.add(g===r?"ok":"bad");else if(b.dataset.v===r)b.classList.add("right")});
   if(g!==r||sid==="W"){const w=[K.why[q],K.beleg[q]?"„"+K.beleg[q]+"“":""].filter(Boolean).join(" — ");
    if(w&&!(div.nextElementSibling&&div.nextElementSibling.classList.contains("why")))div.insertAdjacentHTML("afterend",'<p class="why">'+(g!==r?"<b>"+U.answer+": "+esc(r)+"</b> · ":"")+esc(w).replace(/\n/g,"<br>")+"</p>");
    if(g!==r&&K.why[q])ex.push({who:WHO[sid]||"igor",why:(K.why[q]||"").split("\n")[0],title:U.answer+": "+r})}}});
 res[sid]={ok,all:qs.length};const sc=document.querySelector('[data-score="'+sid+'"]');if(sc)sc.textContent=U.result+": "+ok+" / "+qs.length;
 const btn=document.querySelector('.chk[data-sec="'+sid+'"]');if(btn){btn.disabled=true;btn.textContent=U.checked}
 const box=document.querySelector('[data-sec="'+sid+'"]')?.closest(".ex")||document;
 if(sid==="H"||/hoeren|Hören/.test(C.secname[sid]||""))QA(".tr[data-tr]",C.hw?document:box).forEach(d=>{d.innerHTML="<b>"+U.transcript+"</b>"+(K.lines[d.dataset.tr]||[]).map(([sp,t])=>"<p>"+esc(t)+"</p>").join("");d.classList.remove("hidden")});
 if(!silent&&ex.length&&window.siteExplain)window.siteExplain(ex.slice(0,6),{next:U.ex_next,ok:U.ex_ok})}
QA(".chk").forEach(b=>b.onclick=()=>{ST.done[b.dataset.sec]=1;save();mark(b.dataset.sec);EXT.emit([["d:"+b.dataset.sec,1]])});
EXT.on(()=>{const o={};Object.entries(ST.a).forEach(([q,v])=>o["a:"+q]=v);Object.entries(ST.t).forEach(([k,v])=>o["t:"+k]=String(v).slice(0,400));Object.keys(ST.done).forEach(s=>o["d:"+s]=1);return o},
 (s,d,full)=>{const setA=(q,v)=>{if(QA('.chk[data-sec]').some(b=>ST.done[b.dataset.sec]&&(C.sections[b.dataset.sec]||[]).includes(q)))return;
   const div=document.querySelector('.ch[data-q="'+q+'"]'),inp=document.querySelector('input.lt[data-q="'+q+'"]');
   if(v==null){delete ST.a[q];if(div)QA("button",div).forEach(b=>b.classList.remove("on"));if(inp)inp.value="";return}
   if(div)pick(div,v,true);else if(inp){inp.value=v;ST.a[q]=v}},
  setT=(k,v)=>{const f=document.querySelector('.ans[data-k="'+k+'"]');if(!f||f===document.activeElement)return;if(v==null){delete ST.t[k];f.value=""}else{ST.t[k]=v;f.value=v}};
  if(full){Object.keys(ST.a).forEach(q=>{if(!("a:"+q in s))setA(q,null)});Object.keys(ST.t).forEach(k=>{if(!("t:"+k in s))setT(k,null)})}
  d.forEach(k=>{if(/^a:/.test(k))setA(k.slice(2),null);else if(/^t:/.test(k))setT(k.slice(2),null)});
  Object.entries(s).forEach(([k,v])=>{if(typeof v!=="string"&&typeof v!=="number")return;if(/^a:/.test(k)&&String(v).length<8)setA(k.slice(2),String(v));else if(/^t:/.test(k))setT(k.slice(2),String(v).slice(0,400))});
  Object.keys(s).forEach(k=>{const sid=k.slice(2);if(/^d:/.test(k)&&C.sections[sid]&&!ST.done[sid]){ST.done[sid]=1;mark(sid,true)}});save();ab()});
Object.keys(ST.done).forEach(s=>{if(C.sections[s])mark(s,true)});
const score=sid=>{if(res[sid])return res[sid].ok+"/"+res[sid].all;const K=sec(),qs=C.sections[sid]||[];
 return qs.filter(q=>ST.a[q]===K.keys[q]).length+"/"+qs.length+" ("+U.notchecked+")"};
/* ---- письмо и запись речи (домашний тест) ---- */
const br=$("brief"),paste={n:0};const wc=t=>(t.trim().match(/\S+/g)||[]).length;
if(br){if(ST.brief)br.value=ST.brief;$("wc").textContent=wc(br.value);br.oninput=()=>{ST.brief=br.value;save();$("wc").textContent=wc(br.value)};br.onpaste=()=>{paste.n++}}
const auf=()=>{const r=document.querySelector('input[name="auf"]:checked');return r?r.value:""};
let rec=null,blob=null,secs=0,tmr=null,rg=null,rgText="";
if($("rec"))$("rec").onclick=async()=>{if(rec&&rec.state==="recording"){rec.stop();return}
 if(!(navigator.mediaDevices&&window.MediaRecorder)){$("rect").textContent=U.mic_no;return}
 let st;try{st=await navigator.mediaDevices.getUserMedia({audio:true})}catch(e){$("rect").textContent=U.mic_no;return}
 const ty=["audio/webm;codecs=opus","audio/ogg;codecs=opus","audio/mp4","audio/webm"].find(t=>MediaRecorder.isTypeSupported&&MediaRecorder.isTypeSupported(t))||"";
 const ch=[];rec=new MediaRecorder(st,ty?{mimeType:ty,audioBitsPerSecond:32000}:{});rec.ondataavailable=e=>{if(e.data&&e.data.size)ch.push(e.data)};
 rec.onstop=()=>{clearInterval(tmr);st.getTracks().forEach(t=>t.stop());blob=new Blob(ch,{type:rec.mimeType||"audio/webm"});$("rec").textContent=U.recagain;
  $("recout").innerHTML="";const au=document.createElement("audio");au.controls=true;au.src=URL.createObjectURL(blob);$("recout").appendChild(au);try{rg&&rg.stop()}catch(e){}};
 secs=0;rec.start();$("rec").textContent=U.recstop;tmr=setInterval(()=>{secs++;$("rect").textContent=secs+" "+U.sec;if(secs>=C.sp+30)rec.stop()},1000);
 const R=window.SpeechRecognition||window.webkitSpeechRecognition;rgText="";if(R){try{rg=new R();rg.lang="de-DE";rg.continuous=true;rg.interimResults=false;
  rg.onresult=e=>{rgText=Array.from(e.results).map(r=>r[0].transcript).join(" ")};rg.start()}catch(e){rg=null}}};
/* ---- отчёт и профиль ---- */
const fmt=d=>d.toLocaleString("de-DE",{dateStyle:"short",timeStyle:"short"});
const ot=(q,v)=>{const b=document.querySelector('.ch[data-q="'+q+'"] button[data-v="'+v+'"]'),t=b?b.textContent.replace(/^[a-hrfx]/,"").trim():"";return t?" «"+t+"»":""};
const fields=re=>QA(".ans[data-k]").filter(f=>re.test(f.dataset.k)&&(ST.t[f.dataset.k]||"").trim()).map(f=>f.dataset.l+": "+ST.t[f.dataset.k].trim());
const ratings=()=>fields(/-(1a|1b|2a|2b|3|aus|flu|kor|wor)$/);
const notes=()=>fields(/-notes$/);
const written=()=>fields(/^(?!.*-(1a|1b|2a|2b|3|aus|flu|kor|wor|notes)$)/);
const secLabel=sid=>(C.secname&&C.secname[sid])||sid;
function results(L){const K=sec();Object.keys(C.sections).forEach(sid=>{const qs=C.sections[sid];L.push(secLabel(sid)+": "+score(sid));
  qs.forEach(q=>{const g=ST.a[q]||"—",r=K.keys[q];if(g!==r){const n=q.split("-").pop(),w=sid==="W"?(C.nwords[+n-1]||{}).w:"";L.push("  ✗ "+(sid==="W"?w:secLabel(sid)+" · "+n)+": "+g+ot(q,g)+" → "+r+ot(q,r))}})})}
const title=()=>C.hw?C.lessonName:C.lessonName+" · Часть "+C.part;
function report(){const L=[];L.push("=== "+title()+" ===","Имя: "+who(),"Дата: "+fmt(new Date()),"Время на странице: "+Math.round((Date.now()-t0)/60000)+" "+U.min,"");results(L);
 if(br)L.push("","Schreiben (Aufgabe "+auf()+"): "+wc(br.value)+" "+U.words+", "+U.pastes+": "+paste.n,br.value||"—");
 if(C.sp)L.push("","Sprechen: "+(blob?secs+" "+U.sec:"—")+(rgText?"; расшифровка браузера: "+rgText:""));
 const rt=ratings(),nt=notes(),wr=written();if(rt.length)L.push("","Sprechen — оценка преподавателя:",...rt);if(nt.length)L.push("","Заметки:",...nt);if(wr.length)L.push("","Письменные ответы:",...wr);
 const txt=L.join("\n");let h=0;for(const c of txt)h=(h*31+c.charCodeAt(0))>>>0;return txt+"\nКод: "+h.toString(16).padStart(8,"0")}
function weak(){const K=sec(),o={};Object.entries(C.sections).forEach(([sid,qs])=>{if(sid==="W")return;qs.forEach(q=>{const p=q.split("-")[0];o[p]=o[p]||[0,0];o[p][1]++;if(ST.a[q]===K.keys[q])o[p][0]++})});return o}
function profile(code){const K=sec(),d=new Date().toISOString().slice(0,10);
 if(!C.hw){const L=["# Профиль DTZ · "+who(),"","## Журнал","### "+d+" · урок "+C.lesson+" · часть "+C.part+" · "+C.title];results(L);
  const rt=ratings(),nt=notes(),wr=written();if(rt.length)L.push("Sprechen (оценка преподавателя): "+rt.map(x=>x.replace(/^Sprechen · /,"")).join(" · "));
  if(nt.length)L.push("Заметки: "+nt.join(" | "));if(wr.length)L.push("Письменные ответы:",...wr.map(x=>"- "+x));L.push("Код отчёта: "+code);return L.join("\n")}
 const wk=weak(),bad=(C.sections.W||[]).filter(q=>ST.a[q]!==K.keys[q]).map(q=>(C.nwords[+q.split("-").pop()-1]||{}).w).filter(Boolean);
 const parts=Object.entries(wk).map(([p,[o,a]])=>(p[0]==="H"?"Hören Aufgabe ":"Lesen Aufgabe ")+p.slice(1)+" "+Math.round(100*o/a)+" %").join(" · ");
 return ["# Профиль DTZ · "+who(),"","## Для следующего урока","Номер урока: "+((C.next&&C.next.U)||C.lesson+1),"Результаты теста урока "+C.lesson+": "+parts,
  "Слова на повторение: "+(bad.join(", ")||"—"),"Ошибки письма: (заполняется после «Оценки»)","Заметки: ","",
  "## Журнал","### "+d+" · урок "+C.lesson+" · домашний тест · "+C.title,"Слова: "+score("W")+" · Hören: "+(C.sections.H?score("H"):"—")+" · Lesen: "+(C.sections.L?score("L"):"—"),
  "Schreiben (Aufgabe "+auf()+", "+(br?wc(br.value):0)+" слов):","","~~~",(br&&br.value)||"—","~~~","","Sprechen: "+(blob?secs+" сек":"—")+(rgText?" · расшифровка браузера: "+rgText:""),"Код отчёта: "+code].join("\n")}
/* ---- отправка (Google-скрипт навыка homework-test-builder: письмо преподавателю + строка в таблице) ---- */
const b64=bl=>new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(String(r.result).split(",")[1]);r.onerror=no;r.readAsDataURL(bl)});
if($("send"))$("send").onclick=async()=>{const msg=$("msg");if(!who()){msg.textContent=U.need_name;$("who").focus();window.scrollTo(0,0);return}
 const txt=report(),code=txt.slice(-8),md=profile(code),safe=who().replace(/[^\p{L}\p{N}]+/gu,"_"),day=new Date().toISOString().slice(0,10);
 const all=Object.keys(C.sections).map(s=>secLabel(s)+" "+score(s));
 const p=C.hw?{v1:"Hören "+(C.sections.H?score("H"):"—"),v2:"Lesen "+(C.sections.L?score("L"):"—"),g1:"Слова "+(C.sections.W?score("W"):"—"),
   g2:"Sprechen "+(blob?secs+" "+U.sec:"—"),w0:"DTZ",t1:br?br.value:"",t1words:br?wc(br.value):0,t1paste:paste.n}
  :{v1:all.slice(0,2).join(" · ")||"—",v2:all.slice(2).join(" · ")||"—",g1:ratings().map(x=>x.replace(/^.*· /,"")).join(" ")||"—",g2:"",w0:"DTZ урок",t1:written().join("\n"),t1words:0,t1paste:0};
 Object.assign(p,{token:C.token,lesson:title(),name:who(),min:Math.round((Date.now()-t0)/60000),t2:"",t2words:0,t2paste:0,code,report:txt,md,
  mdName:"profil_dtz_"+safe+"_"+day+(C.hw?"":"_u"+C.lesson+"p"+C.part)+".md"});
 $("rep").value=txt;$("send").disabled=true;msg.textContent=U.sending;
 if(blob){try{const ext=(blob.type.match(/(webm|ogg|mp4)/)||["","webm"])[1];p.audio=await b64(blob);p.audioMime=blob.type||"audio/webm";p.audioName=C.id+"_"+safe+"_"+day+"."+(ext==="mp4"?"m4a":ext);p.audioSec=secs;p.spChrome=rgText}catch(e){}}
 const fail=m=>{msg.textContent="";$("send").disabled=false;$("send").textContent=U.retry;$("fb").classList.remove("hidden");$("err").textContent=U.server+m};
 if(!C.endpoint)return fail("—");p.sid=Date.now().toString(36)+Math.random().toString(36).slice(2,8);
 try{await fetch(C.endpoint,{method:"POST",mode:"no-cors",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify(p)})}catch(e){return fail(e&&e.message?e.message:String(e))}
 const jsonp=u=>new Promise((ok,no)=>{const cb="cb"+Math.random().toString(36).slice(2),s=document.createElement("script"),t=setTimeout(()=>{delete window[cb];s.remove();no(new Error("timeout"))},8000);
  window[cb]=r=>{clearTimeout(t);delete window[cb];s.remove();ok(r)};s.onerror=()=>{clearTimeout(t);delete window[cb];s.remove();no(new Error("check failed"))};s.src=u+(u.includes("?")?"&":"?")+"callback="+cb;document.head.appendChild(s)});
 let last="—";for(let i=0;i<8;i++){await new Promise(r=>setTimeout(r,i?2000:1200));
  try{const r=await jsonp(C.endpoint+"?check="+p.sid);if(r.status==="ok"){msg.textContent=U.sent;$("send").textContent="✓";return}
   if(r.status==="error")return fail(r.msg||"error");last="pending"}catch(e){last=e.message}}
 fail(last)};
if($("repcopy"))$("repcopy").onclick=async()=>{try{await navigator.clipboard.writeText($("rep").value)}catch(e){$("rep").select();document.execCommand("copy")}};
})();"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--out"); ap.add_argument("--hw", action="store_true")
    ap.add_argument("--audio", default="audio"); ap.add_argument("--endpoint", default=""); ap.add_argument("--token", default="")
    ap.add_argument("--site-url", default="")
    ap.add_argument("--next-url", default="", help="кнопка перехода в конце страницы урока: у части 1 — адрес части 2 (part2.html), у части 2 — адрес домашнего теста")
    a = ap.parse_args()
    doc = json.load(open(a.file, encoding="utf-8"))
    if not a.endpoint: print("ВНИМАНИЕ: без --endpoint страница не сможет отправить результаты (будет только «скопировать отчёт»)")
    pg = Page(doc, a); out = pg.build()
    for bad in ('"loesung"', '"beleg"', '"warum"', '"muster"'):
        if bad in out: sys.exit(f"СТОП: в странице оказалось поле {bad} — ответы не должны попадать в HTML")
    path = a.out or os.path.splitext(a.file)[0] + ".html"
    open(path, "w", encoding="utf-8").write(out)
    print(f"Готово: {path} · {len(out) // 1024} КБ · заданий с ответом: {len(pg.keys)} · записей: {len(pg.audio)} из {len(pg.lines)}")


if __name__ == "__main__":
    main()
