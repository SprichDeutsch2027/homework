#!/usr/bin/env python3
"""🧱 Урок из короткого текста (26.12.2026, решение преподавателя: тратить меньше, качество не терять).

  python3 tools/lesson_make.py pick --theme "<тема>" --tl de|en --level A2 --l1 ru|uk --lesson <номер урока ученика> [--seen адрес,адрес] --out DIR
      Ищет готовый урок этой темы у ДРУГИХ учеников (--seen — адреса прошлых уроков этого: они не берутся, а их пункты помечаются «уже делал»).
      Пишет DIR/lesson.txt — все упражнения, нужные уроку с этим номером, по порядку, сразу в формате ниже:
        ✅ «| keep» — берётся целиком, скрипт сам поставит заголовок, ключ и запись · ✏️ — что не по правилам, строками «!» · 🆕 — написать.
      Дальше правится только этот файл: прочитай, замени строки под «!» и сами «!» убери. «#» — справка, на страницу не идёт.
      Заимствование выключено (tools/borrow.txt = off) или готового урока нет — файл тот же, но везде 🆕. --from <адрес> — восстановить lesson.txt этого урока с сайта (действует всегда). Коллаж, картинка к тексту и картинки 1.10 готового урока — файлами рядом.
  python3 tools/lesson_make.py make DIR [--state christmas] [--only]   — DIR/lesson.txt → part1–3.html, keys1–3.md, audio1–3.json, words2.txt, plan-строка.
      Скрипт сам ставит HTML, номера, звёзды, задания, порядок частей и место верного ответа, ключи, слои сайта; печатает ex_lint по частям.
      --only — собрать то, что есть (без него отсутствие упражнения — ошибка).
  python3 tools/lesson_make.py format   — этот текст.
  python3 tools/lesson_make.py block 3.2 r32.txt --tl en --l1 uk [--level B1]   — одно упражнение для навыков, которые пишут HTML сами (Business, English Starter): 1.9, 3.2, 3.6–3.9 в формате ниже (без «== …»)
      → r32.html (готовый div.ex: вставить в страницу), r32.json (реплики для audioN.json), r32.key.md (ключ).

ФОРМАТ lesson.txt. «== 1.5 | scene: … | task: …» — упражнение (scene — сцена, task и title — свои вместо обычных), ниже строки пунктов.
В строке поля — через « || »: also: другие верные / why: пояснение в ключ / k: образец / h: начала фраз / x: 🏫 😎 🤨 (до ответа, верно, неверно) / re: слово: предложение.
«== 2.1 | keep» — готовое упражнение как есть; строка «=2» среди новых — готовый пункт 2 как есть (кроме 1.2 и 2.6).
Везде: [*верный / нет / нет] — место ставит скрипт (без * порядок остаётся); {ответ} — пропуск; <<сочетание 1.2|как стоит в фразе>>; ▲ — новая реплика; строка с «<» — готовый HTML.
  words      слово | справка (мн. ч., Perfekt; можно пусто) | украинский | русский | пример | перевод примера;  второй ярус — с «+ » впереди. Коллаж — по порядку миниатюр
  1.0        🎯 что нужно сказать (на L1) [*верное предложение. / неверное. / неверное.] || why: почему — пунктов 5 (Starter — 4), варианты — целыми предложениями (REGELN, раздел 5)
  3.14       🎯 „фраза с …“ || k: целиком — первые три предложения из 1.0        П, 2.8, 3.5  текст на L1 => ответ || also: … || why: роль / ловушка
  1.2        🏥 левая | правая                      1.3  абзацы, пропуск {форма|подсказка на L1}         1.11  утверждение => ✅ || why: слова Текста;  с B1 п. 4: 🗣️ Erzähl den Text in drei Sätzen: Zuerst … · Dann … · Am Ende … => образец
  1.9        who: 👨 Jonas, 👩 Paula в заголовке;  🏥 Начало … [a / b / c] || s: шаги || s: шаги || s: шаги || k: образец / образец / образец
             шаги: три вопроса ученику, в каждом пропущено одно ключевое слово: «📺 Wie {oft} schaust du Krimis?; 🌙 …{…}…?; …{…}…?» — без отдельных фраз. Пунктов 3. Говорящих ставит скрипт. «=2» — пункт 2 готового урока как есть
  1.5        Имя: реплика {форма<словарная форма};  «+ слово» — лишнее в рамке
  1.6        семья слов: ■ … ▲ … {слово} (слово коллажа) || why: семья ·  лишнее: сочетание … [a / b / *лишнее] || k: фразы ·  письмо: mail: Lena | Jonas | тема, затем «строка с ошибкой => верная строка || why: …»
  1.7, 2.12, 2.13   A x1_7_1 👩 подпись ~ подпись при повторе | f: текст записи (голоса f m f2 m2);  x1_7_1 | вопрос [*… / … / …] || x: …;  x1_7_1 | текст с {пропуском}
  1.10       перевод или объяснение | предложение с {der Vertrag};  картинки — cell1.jpg … cell6.jpg в DIR
  2.0        „строка Текста дословно“ вопрос [*… / … / …]      📌 | gram: G03   HTML таблиц: table.rt, div.rs, p.rx
  2.1, 2.3   ■ … ▲ … ___ … [*… / …] · с {пропуском}       2.4  слово -> предложение с местами ^ и верным ^*
  2.5        части | верным | порядком || also: … / … || re: weil: предложение        2.6  начало | конец;  «- лишний конец || why: …»
  3.0        ask: 🙏 Попроси … · слово; слово || x3_0_1 f || „фраза“ [*🙏 Bitte / …];  4-й: x3_0_4 | f | Kran · ken · kas · se | вопрос [*Kran / …]  или  pair schon|schön
  3.1        x3_1_1 👨 m 😀 | реплика собеседника | вопрос [🕗 … / 📅 … / 📦 …] || h: начало; начало || h: … || h: … || k: ответ / ответ / ответ
  3.2        @ ☎️ | название | что сделать | 👨‍💼 | итог!;  show | 📷 | кто ты и чего хочешь (1–2 шага, только в начале);  hear r1 | m | реплика — из неё понятно, что ответить;  say r1 | начало; начало | образец;
             pick r2 | ✅ … / ❌ … (сразу после hear с вопросом);  ветки — hear r2 on0, say r2 on1 …;  ПОСЛЕ разговора: quiz on0 | вопрос? | *верный / нет / нет | 🔊 слова реплики;  write | вопрос? | Uhr | 5; fünf | 🔊 слова реплики;  end on0 | что рассказать | 📷 … / 💶 …
  3.3        x3_3_1 👨 m | проблема | совет робота | 👎 nein — образец || h: если 👍; … || h: если 👎; …
  3.4        вопрос (в 3-м — [🫖 … / ☕ …]) || k: образец     3.15  📱 ситуация на L1 | 👩 подруга, du | 4 слова через ; | 2 дополнительных через ; || k: образец   (3 пункта, у каждого свой собеседник)
  3.6–3.9    room | 📺 🛋️ | вопрос ученику? => рассказ: Neulich habe ich {🕵️ einen Krimi|😂 eine Serie|🦁 einen Tierfilm} *angeschaut*. || k: образец;  3 таких строки;  loto: слово | слово (4–6, в конце истории);  end: Jetzt die ganze Geschichte!   небо: room night day evening snow city
  3.10, 3.11 sit: ситуация одной строкой (3.11 — тезис);  пункт || k: образец;  loto: a | b | c (две строки);  side: начало фразы. Шкалы 3.10 и ЗА / ПРОТИВ 3.11 ставит скрипт
Starter (--level Starter): тот же формат, короче. words — 7-е поле «как читать»;  == phrases — фраза | перевод | скажу или услышу | номера упражнений (4 строки);
  1.9 — первой строкой образец «0. 🛋️ Предложение. — Вопрос? — Ответ.»;  строки 2.0 — дословно из чата 1.5;  1.10 — всегда перевод;  3.0 — 2 фразы и звук;
  перевод под репликой 3.1, 3.3 (tr: проблема || tr: совет) и под вопросом 3.6–3.9 и пунктом 3.10, 3.11 (и после sit: у 3.11) — || tr: …"""
import argparse, base64, glob, html, json, os, random, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import lesson_check as LC
from archive_build import topic

norm = lambda s: re.sub(r"\s+", " ", str(s or "").lower().replace("ё", "е")).strip()
RANK = {"Starter": 0, "A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5}
E = lambda s: html.escape(s, quote=False)

# что нужно уроку: по номеру урока ученика (навык немецкого и английского, правки №11–№23)
FREE = {1: "3.6", 2: "3.10", 3: "3.7", 4: "3.11", 5: "3.9", 0: "3.8"}


ST = lambda lv_: str(lv_ or "").lower().startswith("st")                           # Starter: тот же сценарий, но короче — нет 1.2, 1.3, 1.6, 1.11, 2.3; пунктов до 4 (REGELN, раздел 3)


def need(n, level=""):
    odd = n % 2 == 1
    if ST(level):
        return [["1.0", "П", "1.1", "1.9", "1.5", "1.7", "1.12"], ["1.10", "2.0", "📌", "2.1", "2.4", "2.5", "2.6", "2.8", "2.12", "2.13"],
                ["3.0", "3.2" if odd else "3.1"] + (["3.3", "3.4"] if odd else ["3.15"]) + ["3.5", FREE[n % 6] if n % 6 else "3.6", "3.14"]]
    # 27.12 (пакет недельной перепроверки, «Применить»): 🎧 — одно на часть и не в конце части: 1.7 сразу после 1.5;
    # в Части 2 нечётный урок 2.12, чётный 2.13 — сразу после 2.5; второе 🎧 — в домашнее (1.3 🎧). За 21–27.12 🎧 сделаны в 5 из 75 случаев.
    return [["1.0", "П", "1.1", "1.2", "1.9", "1.3", "1.11", "1.5", "1.7", "1.6", "1.12"],
            ["1.10", "2.0", "📌", "2.1", "2.4" if odd else "2.3", "2.5", "2.12" if odd else "2.13", "2.6", "2.8"],
            ["3.0", "3.2" if odd else "3.1"] + (["3.3", "3.4"] if odd else ["3.15"]) + ["3.5", FREE[n % 6], "3.14"]]


OWN = {"П": "всегда своё: вчера / давно / почва / ошибка ученика", "1.0": "тест по новой теме: 5 предложений (Starter — 4), у каждого 3 варианта, верный один", "1.12": "ставит скрипт", "3.0": "фразы урока", "3.14": "первые три (Starter — две) фразы из 1.0"}
KIND16 = {1: "✉️ письмо с ошибками", 2: "🚫 что лишнее", 0: "🌳 семья слов"}


def lv(m):
    x = re.search(r"Starter|[ABC][12]", f"{m.get('level', '')} {m.get('stufe', '')} {m.get('slug', '')}", re.I)
    return (x.group(0).capitalize() if x.group(0).lower() == "starter" else x.group(0).upper()) if x else ""


def strip(h):
    for a in ("ia", "au", "fx", "hl", "dc"): h = re.sub(rf"<!--{a}-layer-->.*?<!--/{a}-layer-->", "", h, flags=re.S)
    h = re.sub(r"<!--sd-boot-->.*?<!--/sd-boot-->|<!--dc-ground-->.*?<!--/dc-ground-->|<!--lnav-->.*?<!--/lnav-->|<!--/fxk-->", "", h, flags=re.S)
    h = re.sub(r'<span class="au-w"><span class="au-b" data-au="([^"]+)".*?🐢</span></span>', r'<span class="au" data-au="\1"></span>', h, flags=re.S)
    return re.sub(r'<span class="hl-q".*?</span>', "", h, flags=re.S)


def blocks(h):
    out = {}
    for b in re.findall(r'<div class="ex.*?(?=<div class="ex[ "]|<div class="sec|<div class="lvl|<div class="foot|$)', strip(h), re.S):
        n = re.search(r'class="num[^>]*>\s*([^<]+?)\s*<', b)
        if n: out[n.group(1)] = b
    r = re.search(r'<div class="rule">.*?</div>\s*(?=<div class="(?:sec|lvl|ex))', strip(h), re.S)
    if r: out["📌"] = r.group(0)
    return out


def plain(s):
    s = re.sub(r'<span class="fx-k" data-k="([^"]*)"[^>]*>(.*?)</span>(?=[^<]*(?:<|$))', r"\2", s, flags=re.S)
    s = re.sub(r'<br\s*/?>', " ⏎ ", s); s = re.sub(r'<img[^>]*>', "", s)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def show(num, b, key):
    """упражнение готового урока → строки: текст пункта и его ответ"""
    A = (key or {}).get("a", []); ans = lambda i: (A[i]["a"] + ("  || also: " + " / ".join(A[i]["alt"]) if A[i].get("alt") else "")) if i < len(A) else ""
    if num == "📌": return [re.sub(r"\n+", "", b)]
    if num == "1.1": return ["(коллаж — файлом collage.*)"]
    if 'class="match"' in b:
        c = re.findall(r'<div><span class="n">([^<]+)</span>(.*?)</div>', b, re.S); L = [x for x in c if x[0][0].isdigit()]; R = {x[0][0]: plain(x[1]) for x in c if not x[0][0].isdigit()}
        t = " ".join(x["a"] for x in A) if (key or {}).get("m") == "text" else ""
        k = {int(a): l for a, l in re.findall(r"(\d+)\s*([a-l])\b", t)} or {i + 1: x["a"] for i, x in enumerate(A)}
        return [f"{plain(x)} | {R.get(k.get(i + 1), '?')}" for i, (_, x) in enumerate(L)] + [f"- {v}" for l, v in R.items() if l not in k.values()] + ([t.split("Зай")[-1][:200]] if "Зай" in t or "Лишн" in t else [])
    if num == "1.3":
        i = iter(range(99)); f = lambda m: "{" + ans(next(i)).split("  ||")[0] + "|" + m.group(1) + "}"
        return [plain(re.sub(r'<span class="sn">.*?</span>\s*<span class="hint">\(([^<]*)\)</span>\s*<span class="gap"></span>', f, p)) for p in re.findall(r"<p>(.*?)</p>", b[b.find('class="reading"'):], re.S)]
    out = []
    for at, p in items(b):
        d = "  ".join(f"{k}={html.unescape(v)}" for k, v in re.findall(r'data-(\w+)="([^"]*)"', at)); i = len(out)
        out.append(plain(p.replace("</span>", "</span> ")).replace(f"{i + 1}.", "", 1).strip() + (f"  «{d}»" if d else "") + (f"  => {ans(i)}" if ans(i) else ""))
    x = re.search(r'class="box bank"[^>]*>(.*?)</div>', b, re.S)
    return out + (["рамка: " + plain(x.group(1))] if x else [])


L1TEXT = {"П", "1.3", "1.10", "2.0", "2.8", "3.5", "3.15"}                          # в пунктах есть язык ученика: при другом L1 «keep» нельзя
AUD = {"1.7", "1.8", "2.12", "2.13", "3.0", "3.1", "3.2", "3.3"}                     # запись, сцена по шагам: брать целиком (keep) или пунктами (=1)


def items(b): return [z for z in re.findall(r'<p\b([^>]*)>((?:(?!</p>).)*?<span class="n">.*?)</p>', b, re.S) if '<span class="n">0.</span>' not in z[1]]


def sample(b):                                                                      # образец «0.» (1.9 у Starter)
    m = re.search(r'<p\b[^>]*><span class="n">0\.</span>(.*?)</p>', b, re.S); return ["0. " + plain(m[1].replace("</span>", "</span> ", 1))] if m else []


def fmt(num, b, key):
    """упражнение готового урока → строки формата lesson.txt; None — так не записать, тогда показать через show()"""
    A = (key or {}).get("a", []); out = sample(b) if num == "1.9" else []
    if num in ("1.2", "2.6"): return [z for z in show(num, b, key) if " | " in z or z.startswith("- ")]
    if num in ("1.3", "📌"): return show(num, b, key)
    if num in AUD or not A: return None
    if num == "1.6" and "fx-mail" in b:
        hd = re.search(r'<span class="mh">(.*?)</span>', b, re.S); w = re.findall(r"<b>(.*?)</b>", hd[1]) if hd else []
        if len(w) != 3: return None
        out.append("mail: " + " | ".join(plain(z) for z in w))
        for i, (at, h) in enumerate(items(b)):
            m = re.search(r'<span class="mail-l">(.*?)</span>', h, re.S)
            if not m or i >= len(A): return None
            out.append(f"{plain(m[1])} => {A[i]['a']}" + (" || also: " + " / ".join(A[i]["alt"]) if A[i].get("alt") else "") + (" || why: " + A[i]["n"] if A[i].get("n") else ""))
        return out
    for i, (at, h) in enumerate(items(b)):
        k = A[i] if i < len(A) else {"a": ""}; a = k["a"]; tail = (" || also: " + " / ".join(k["alt"]) if k.get("alt") else "") + (" || why: " + k["n"] if k.get("n") else "")
        h = re.sub(r'<span class="n">\d+\.</span>', "", h, count=1).replace('<span class="gap"></span>', "\x07"); h = re.sub(r'<span class="fx-k" data-k="([^"]*)"[^>]*>(.*?)</span>', lambda m: f"\x05{m[1]}|{m[2]}\x06", h, flags=re.S)
        if num == "1.9":
            st = re.search(r'data-steps="([^"]*)"', at)
            if not st: return None
            out.append(plain(h.replace("</span>", " </span>", 1)) + "".join(" || s: " + v for v in html.unescape(st[1]).split("|")) + " || k: " + " / ".join([a] + k.get("alt", []))); continue
        h = re.sub(r'<span class="(?:who|fx-tr)">(.*?)</span>', lambda m: m[1] + (": " if "who" in m[0] else " | "), h, flags=re.S)
        h = re.sub(r'(?:<br\s*/?>)?\s*<span class="gap l"></span>', "", h) if num in ("П", "2.8", "3.5", "2.5") or "fx-mail" in at else h
        g = h.count("\x07")
        if g > 1 or (g and "[" in h): return None
        h = h.replace("\x07", "{" + a.replace("\\", "") + "}"); sl = "①②③④⑤"
        if num == "2.4":
            w = re.search(r'<span class="put">(.*?)</span>\s*→', h)
            if not w or a[:1] not in sl: return None
            t = re.sub("[" + sl + "]", lambda m: "^*" if m[0] == a[0] else "^", plain(h[w.end():])); out.append(f"{plain(w[1])} -> {t}{tail}"); continue
        if num in FREE.values():
            m = re.search(r'(?:<br\s*/?>)?\s*<span class="hint">(.*?)</span>', h, re.S)
            if m: h = h.replace(m[0], ""); tail += " || tr: " + plain(m[1])
            h = re.sub(r"<br\s*/?>(?:Lehrer|Teacher|Викладач|Преподаватель): .*$", "", h, flags=re.S)
        t = plain(re.sub(r'(<span class="(?:fx-src|emo)">.*?)</span>', r"\1 </span>", h, flags=re.S)).replace(" ⏎ ▲", " ▲").replace("\x05", "<<").replace("\x06", ">>").strip(" ⏎")
        if num == "2.5":
            q = [z.strip() for z in t.split(" / ")]; rj = lambda z: re.sub(r"[ ,.!?]", "", z).lower()
            def dfs(rest, left): return [] if not left else next((([z] + v) for z in left if rest.startswith(rj(z)) for v in [dfs(rest[len(rj(z)):], [w for w in left if w is not z])] if v is not None), None)
            o = dfs(rj(a), q)
            if o is None or len(o) != len(q) or a[-1:] != ".": return None
            for c in re.finditer(r",", a):
                pre = rj(a[:c.start()]); s_ = ""
                for j, z in enumerate(o):
                    s_ += rj(z)
                    if s_ == pre: o[j] = z.rstrip(",") + ","
            x = re.search(r'data-re="([^"]*)"', at); out.append(" | ".join(o) + tail + (" || re: " + html.unescape(x[1]) if x else "")); continue
        if num == "1.11": out.append(t.replace("[✅ / ❌]", "").strip() + f" => {a}{tail}"); continue
        if num in ("П", "2.8", "3.5"): out.append(f"{t} => {a}{tail}"); continue
        m = re.search(r"\[([^\[\]]+ / [^\[\]]+)\]", t)
        if m and num in ("1.6", "2.0", "2.1", "2.3"):
            v = [z.strip() for z in m[1].split(" / ")]
            if a not in v: return None
            t = t[:m.start()] + "[" + " / ".join("*" + z if z == a else z for z in v) + "]" + t[m.end():]
        elif num in ("3.4", "3.6", "3.7", "3.8", "3.9", "3.10", "3.11"): out.append(f"{t} || k: {a}" + "".join(" / " + z for z in k.get("alt", [])) + ("" if num == "3.4" else "".join(re.findall(r" \|\| tr: .*$", tail)))); continue
        out.append(t + tail)
    x = re.search(r'class="box bank"[^>]*>(.*?)</div>', b, re.S)
    if num == "1.5" and x:
        n = lambda z: re.sub(r"[^a-zäöüß]", "", z.lower()); an = [n(k["a"]) for k in A]; bank = [z.strip() for z in plain(x[1]).split(" · ")]
        out += ["+ " + z for z in bank if not any(n(z)[:4] == q[:4] or n(z)[-4:] == q[-4:] for q in an)]
    return out or None


def lint(path, level):
    o = subprocess.run([sys.executable, "-I", os.path.join(HERE, "uebungen", "ex_lint.py"), path, "--level", level], capture_output=True, text=True); r = {}
    if "Traceback" in o.stderr: sys.exit("✗ ex_lint.py упал, упражнения не проверены: " + o.stderr.strip().split("\n")[-1])      # 28.12: раньше падение выглядело как «✗ 0 · ⚠ 0»
    o = o.stdout
    for s, n, t in re.findall(r"^\s*([✗⚠]) ([\dП.]+): (.*)$", o, re.M): r.setdefault(n, []).append((s, t))
    return r


def extra(n, b, level):
    """правила последних правок, которых не видит ex_lint.py: старое упражнение выглядит чистым, а по-новому так уже не пишут"""
    c = len(re.findall(r'<span class="n">[1-9]\d*\.</span>', b)); r = []; st = ST(level)
    if n in ("1.7", "2.12") and 'class="hl' not in b: r.append("аудирование на смысл, а не «какое слово ты услышал»: одна запись на п. 1–2, верный ответ другими словами (№15), сцена по шагам (REGELN 6)")
    if n == "2.13" and len(set(re.findall(r'data-au="([^"]+)"', b))) > 1: r.append("нужна одна запись на все вопросы (Starter 25–35 слов, 3 вопроса)" if st else "нужна одна длинная запись (A1–A2 60–110 слов, B1+ 130–220) и 4 вопроса (REGELN 5)")
    if n == "3.3" and 'class="hl' not in b: r.append("сцена по шагам «робот-советчик», 2 пункта вместо 3 (REGELN 5 и 6)")
    if n == "2.13" and c < 4 and not st: r.append("4 вопроса к одной длинной записи, сейчас меньше (REGELN 5)")
    if n == "3.3" and 'class="hl' in b and ("🤖" not in b or c != 2): r.append("«робот-советчик»: проблема → совет робота → 👍 / 👎 → свой совет; 2 пункта (REGELN 6)")
    if n == "3.5" and 'class="gap l"' not in b: r.append("3 предложения на языке ученика — перевод вслух, а не выбор обращения")
    if n == "3.2" and "fx-rolle" not in b: r.append("ролевая карточка — пьеса по шагам (REGELN 6)")
    if n == "2.6" and st and "data-scene" not in b and c != 4: r.append("4 начала и 5 концов: лишний — близнец верного (REGELN 2 и 3)")
    if n == "2.6" and c != 6 and not st: r.append("6 начал и 8 концов одной формы, одна ситуация; два лишних — близнецы верных (REGELN 2)")
    if n in ("2.8", "2.4", "2.5") and "data-scene" not in b: r.append("одна история или одно сообщение вместо отдельных фраз, у div.it — data-scene (№16, №19)")
    if n == "1.2" and len({z.strip().split()[-1][-2:] in ("en", "rn", "ln") for z in re.findall(r'<span class="n">[a-h]\.</span>(.*?)</div>', b)}) > 1: r.append("правые части разного вида: ответ виден без смысла (REGELN 2)")
    if n == "1.11" and level[:1] in "BC" and c < 4: r.append("с B1 — четвёртый пункт: пересказ в трёх предложениях")
    if n == "3.4" and re.search(r"→|⚠️ \+|❓", b): r.append("вопрос — целым предложением на изучаемом языке, без ребусов из эмодзи (24.12)")
    if n in ("3.6", "3.7", "3.8", "3.9") and "fx-story" not in b and "fx-rolle" not in b: r.append("история из картинок: вопрос → рассказ с пропусками и шаблонами → плёнка (28.12, REGELN 10)")
    if n == "3.2" and "fx-rolle" in b and "data-do=" in b.split("fx-rs", 1)[-1]: r.append("разговор ведёт собеседник: что сказать — из его слов, вопросы о содержании — после разговора (28.12, REGELN 9)")
    return r


STOP = set("ich du er sie es wir ihr der die das ein eine einen und oder ist sind hat habe haben mit für auf in im am an zu nicht mein meine dein deine i you he she it we they the a an and or is are to of in on my your with do does not".split())
bag = lambda s: {w for w in re.findall(r"[a-zäöüß]{3,}", s.lower()) if w not in STOP}


def borrow_off():                                                                  # tools/borrow.txt: первое слово off — готовые уроки не берутся, всё пишется заново
    f = os.path.join(ROOT, "tools", "borrow.txt")
    return os.path.exists(f) and open(f, encoding="utf-8").read().split()[:1] == ["off"]


def pick(x):
    own = x.src.strip().strip("/").split("/")[-1]; off = borrow_off() and not own; want = norm(topic(x.theme)); seen = {s.strip() for s in x.seen.split(",") if s.strip()}; C = []
    for mp in glob.glob(os.path.join(ROOT, "lessons", "*", "meta.json")):
        d = os.path.dirname(mp); s = os.path.basename(d); M = json.load(open(mp, encoding="utf-8"))
        if own and s != own or off: continue
        if not own and (M.get("review") or norm(topic(M.get("title"))) != want or s in seen or not s.startswith(x.tl[:2])): continue
        if lv(M) in RANK: C.append((abs(RANK[lv(M)] - RANK[x.level]), s, d, M))
    if own and not C: print(f"✗ урока {own} на сайте нет"); return 1
    ND = need(x.lesson, x.level); flat = [n for p in ND for n in p]; best = []
    for dist, s, d, M in C:
        L, B, K = {}, {}, {}
        for p in ("part1.html", "part2.html", "part3.html"):
            f = os.path.join(d, p)
            if os.path.exists(f): L.update(lint(f, x.level)); B.update(blocks(open(f, encoding="utf-8").read()))
        ck = os.path.join(d, "check.json")
        if os.path.exists(ck): K = LC.decode(json.load(open(ck, encoding="utf-8")), s).get("ex", {})
        ok = sum(1 for n in flat if n in B and not any(q[0] == "✗" for q in L.get(n, [])))
        best.append((dist, -ok, s, d, M, L, B, K))
    best.sort(key=lambda z: (z[0], z[1], z[2])); dist, ok, s, d, M, L, B, K = best[0] if best else (0, 0, "", "", {}, {}, {}, {})
    old = {}                                                                       # что ученик уже делал: пункты его прошлых уроков (--seen)
    for q in seen:
        for f in sorted(glob.glob(os.path.join(ROOT, "lessons", q, "part?.html"))):
            for n, b in blocks(open(f, encoding="utf-8").read()).items():
                for p in re.findall(r"<p\b[^>]*>((?:(?!</p>).)*?<span class=\"n\">.*?)</p>", b, re.S): old[plain(p)] = (q, n)
    os.makedirs(x.out, exist_ok=True); W = open(os.path.join(x.out, "lesson.txt"), "w", encoding="utf-8"); P = lambda t="": W.write(t + "\n"); cnt = {"✅": [], "✏️": [], "🆕": []}
    P(f"# источник: {s} · {lv(M)} · язык {M.get('lang')} · другие: {', '.join(z[2] for z in best[1:]) or 'нет'}" if s else ("# ЗАИМСТВОВАНИЕ ВЫКЛЮЧЕНО решением преподавателя (tools/borrow.txt): каждое упражнение пишется заново по промту, навыку и REGELN.md; упражнения других уроков не ищи и не бери" if off else "# готового урока на эту тему нет: всё пишется заново") + " (формат — lesson_make.py format)")
    P(f"# урок: {x.level} · номер {x.lesson} · язык ученика {x.l1} · " + ("размер Starter" if ST(x.level) else f"1.6 — {KIND16[x.lesson % 3]}"))
    if s: P("# уровень другой: длину фраз, формы и слова проверить по уровню ученика" if dist else "# уровень тот же")
    P("\n== words"); s or P("! написать: 10 слов коллажа и 4 второго яруса («+»), седьмым полем — как читать" if ST(x.level) else "! написать: 15 слов коллажа и 8 второго яруса («+»)"); cl = lambda z: re.sub(r"\s*/[^/]*/|\s*\([^)]*\)| \+ .*", "", z).strip(); w2 = {cl(w["w"]): w for w in M.get("words2", [])}
    for w in M.get("words", []): q = w2.get(cl(w["w"])) or {M.get("lang"): w.get("tr", "")}; P(f"{'+ ' if w.get('k') == 's' else ''}{cl(w['w'])} | {w.get('f') or ' '.join(re.findall(r'/[^/]+/|[(][^)]*[)]', w['w']))} | {q.get('uk', '')} | {q.get('ru', '')} | {w.get('ex', '')} | {w.get('ext', '') if M.get('lang') == x.l1 else '—'}")
    if ST(x.level): P("\n== phrases"); P("! 4 фразы темы: фраза | перевод | скажу или услышу | номера упражнений")
    for pi, part in enumerate(ND, 1):
        P(f"\n######## ЧАСТЬ {pi}")
        for n in part:
            bad = [t for q, t in L.get(n, []) if q == "✗"]; soft = [t for q, t in L.get(n, []) if q == "⚠"]
            if n in B: bad += extra(n, B[n], x.level)
            for t in (show(n, B[n], K.get(n)) if n in B and n not in OWN and n[:1] != "📌" else []):
                g = bag(t.split("  «")[0])
                for o_, (q, m) in old.items():
                    h = bag(o_)
                    if len(g) > 3 and len(h) > 3 and len(g & h) / min(len(g), len(h)) >= .6: bad.append(f"ученик это уже делал ({q}, {m}): «{t[:50]}» — замени"); break
            v = "🆕" if n in OWN or n not in B else "✏️" if bad else "✅"
            cnt[v].append(n); same = M.get("lang") == x.l1 or n not in L1TEXT; keep = v == "✅" and not dist and same and n not in ("1.1", "1.12", "📌")
            mine = {norm(re.sub(r"^(der|die|das|an?|the) ", "", w["w"])) for w in M.get("words", [])} if n == "1.10" and n in B else set()
            alien = [i for i, k in enumerate((K.get(n) or {}).get("a", []), 1) if mine and not any(norm(re.sub(r"^(der|die|das|an?|the) ", "", k["a"]))[:7] in m for m in mine)]
            if alien and v == "✅": keep = False
            F = fmt(n, B[n], K.get(n)) if n in B and v != "🆕" else None; S = show(n, B[n], K.get(n)) if n in B and v != "🆕" and not F else []; no = not F and n in B and v != "🆕" and n != "1.1"
            P(f"\n== {n}" + (" | keep" if keep else " | gram: ?" if n == "📌" else "")); P(f"# {v} {OWN.get(n, '')}")
            if n == "1.6" and v == "✏️": P(f"! вид по номеру урока — {KIND16[x.lesson % 3]}")
            for z in list(dict.fromkeys(re.sub(r"^п\. \d+: |вариант \d: ", "", re.sub(r"^п\. \d+: ", "", z)).replace("не у каждой фразы и вопроса есть говорящий", "нет говорящих: допиши в заголовок «| who: 👨 Имя, 👩 Имя» — имена расставит скрипт; пример") for z in bad + soft))[:8]: P(("# ⚠ " if keep else "! ") + z)
            if alien: P(f"! п. {', '.join(map(str, alien))} — слова прошлого урока источника: замени словами прошлого урока этого ученика (они и номера клеток — в prev.txt; картинку скопируй в cell<номер>.jpg)")
            if n == "1.6" and keep and x.lesson % 3 != {"fx-mail": 1, "fx-odd": 2}.get((re.search("fx-mail|fx-odd", B[n]) or [""])[0], 0): P(f"# вид не по номеру урока ({KIND16[x.lesson % 3]}): взять можно, если в прошлом уроке ученика был другой")
            if v == "✅" and not keep and not alien and n not in ("1.1", "1.12", "📌"): P("! " + ("другой уровень: длина фраз, формы, слова" if dist else "перевести с языка источника на язык ученика"))
            if v == "🆕" and n == "1.1": P("# коллаж — файлом collage.* в эту папку: collage_reuse.py или Gemini")
            elif v == "🆕" and n != "1.12": P("! написать")
            if no and not keep: P("! пункт как есть — строка «=1», «=2» …; новый — по формату")
            for z in F or S: P(("# " if keep or no else "") + z)
    rest = [n for n in B if n not in flat and re.match(r"[1-3]\.", n)]
    if rest: P("\n######## ЗАПАС: упражнения источника, которых в этом уроке нет (материал)")
    for n in rest:
        P(f"\n## {n}"); [P("# " + z) for z in fmt(n, B[n], K.get(n)) or show(n, B[n], K.get(n))]
    W.close()
    for num, pat, name in (("1.1", r'class="collage"[^>]*src="data:image/(\w+);base64,([^"]+)"', "collage"), ("3.4", r'src="data:image/(\w+);base64,([^"]+)"', "text_picture")):
        m = re.search(pat, B.get(num, ""))
        if m: open(os.path.join(x.out, f"{name}.{m.group(1)}"), "wb").write(base64.b64decode(m.group(2)))
    for i, m in enumerate(re.finditer(r'src="data:image/(\w+);base64,([^"]+)"', B.get("1.10", "")), 1): open(os.path.join(x.out, f"cell{i}.{m.group(1)}"), "wb").write(base64.b64decode(m.group(2)))
    last = max((q for q in seen if os.path.exists(os.path.join(ROOT, "lessons", q, "meta.json"))), key=lambda q: int((re.search(r"_U(\d+)", q) or [0, 0])[1]), default="")
    if last:                                                                       # прошлый урок ученика: слова и картинки без подписей — для 1.10 (п. 5–6), 1.9 (п. 3), П
        m = re.search(r'class="collage"[^>]*src="data:image/(\w+);base64,([^"]+)"', open(os.path.join(ROOT, "lessons", last, "part1.html"), encoding="utf-8").read()); LM = json.load(open(os.path.join(ROOT, "lessons", last, "meta.json"), encoding="utf-8")); W1 = LM.get("words2", [])
        cc = [f for g in ("/root/.claude/skills/synced/*", os.path.expanduser("~/.claude/skills/**")) for f in glob.glob(g + "/homework-test-builder/hw_scripts/collage_cells.py", recursive=True)]
        if m and cc:
            c = os.path.join(x.out, "prev." + m.group(1)); open(c, "wb").write(base64.b64decode(m.group(2))); subprocess.run([sys.executable, cc[0], c, "--out", os.path.join(x.out, "prev"), "--grid", "2x5" if ST(lv(LM)) else "3x5"], capture_output=True)
        open(os.path.join(x.out, "prev.txt"), "w", encoding="utf-8").write(f"# прошлый урок ученика: {last}; картинка слова N — prev/cellNN.jpg (все сразу — prev/check.jpg)\n" + "\n".join(f"{i}. {w['w']} | {w.get(x.l1, '')}" for i, w in enumerate(W1, 1)) + "\n")
    json.dump({"src": s, "theme": topic(M.get("title")) if s else x.theme, "level": x.level, "l1": x.l1, "tl": x.tl, "lesson": x.lesson, "words": M.get("words"), "words2": M.get("words2")}, open(os.path.join(x.out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Источник: {s} ({lv(M)}, {'тот же уровень' if not dist else 'другой уровень'})" if s else "Заимствование упражнений выключено решением преподавателя: всё 🆕, пиши заново по промту, навыку и REGELN.md. Восстановить lesson.txt уже выложенного урока этого ученика — --from <адрес урока>" if off else "Готового урока на эту тему нет: всё 🆕"); [print(f"  {k} {len(v)}: {', '.join(v)}") for k, v in cnt.items()]; print("→", os.path.join(x.out, "lesson.txt")); return 0


# ---------------------------------------------------------------- сборка
T = {"ru": {"1.0": ("🎯", "★", "Сегодня я смогу", "Прочитай, что нужно сказать, и выбери верное предложение. Тема новая — ошибаться можно. Потом скажи его вслух."),
 "П": ("🔁", "★★", "Повторение", "Переведи на немецкий — по одному предложению."),
 "1.1": ("🖼️", "★", "Визуальный словарь", "Прочитай каждое слово вслух и переведи."),
 "1.2": ("🔗", "★", "Что с чем сочетается", "Соедини начало слева с продолжением справа, чтобы получилось естественное сочетание. Напиши номер и букву: 1 — c."),
 "1.9": ("🙋", "★", "Слово про меня", "Выбери карточку. Двое друзей задают тебе три вопроса. Впиши в вопрос пропущенное слово — первая буква уже есть — и нажми Enter (не помнишь — просто Enter). Ответь вслух."),
 "1.3": ("📖", "★", "Текст с подсказками", "Прочитай текст и вставь слова из коллажа в нужной форме. В скобках — значение слова."),
 "1.11": ("✅", "★", "Правда или нет?", "Что сказано в тексте? Нажми ✅ или ❌ и покажи в тексте, где это написано."),
 "1.5": ("💬", "★★", "Слово в новой истории", "Вставь слово из рамки в нужной форме. Два слова лишние."),
 "1.6": ("🌳", "★★", "Семья слов", "Впиши родственное слово: оно из той же семьи, что и слово в скобках."),
 "1.6m": ("✉️", "★★", "Письмо с ошибками", "В каждой строке письма одна калька с родного языка — так по-немецки не говорят. Найди её и напиши строку правильно."),
 "1.6o": ("🚫", "★★", "Что лишнее", "С каким словом это не сочетается? Нажми его, а с остальными скажи фразу."),
 "1.7": ("🎧", "★", ["Реакция", "Другими словами", "Правда?", "Что из этого следует?"], "Послушай запись и выбери ответ. Потом скажи эту мысль вслух."),
 "1.12": ("🧺", "★", "Слова в Корзинку", "Нажми на слова, которые хочешь выучить как следует: они лягут в Корзинку и в тренажёр. Нажмёшь ещё раз — слово уйдёт. Совет: {} — так слова запомнятся быстрее."),
 "1.10": ("🧠", "★", "Вспомни слово", "Посмотри на картинку и перевод. Впиши слово вместе с der, die или das и прочитай предложение вслух. Две последние картинки — из прошлого урока."),
 "1.10d": ("🧠", "★", "Вспомни слово", "Посмотри на картинку и прочитай объяснение. Впиши слово вместе с der, die или das и прочитай предложение вслух. Две последние картинки — из прошлого урока."),
 "2.0": ("🔎", "★", "Найди в тексте", "Прочитай строку из текста, найди ответ прямо в ней и нажми его."),
 "2.1": ("🔀", "★", "Выбери ответ", "Прочитай разговор и выбери, что подходит."), "2.3": ("💬", "★", "Ответь", "Ответь на вопрос: впиши то, чего не хватает. Слова возьми из вопроса."),
 "2.4": ("📍", "★", "Куда поставить слово?", "Куда в предложении поставить слово слева? Перетащи его на место."),
 "2.5": ("🧩", "★★", "Собери предложение", "Собери шесть шагов истории — каждое предложение целиком. Запятую и точку поставь сам."),
 "2.6": ("✂️", "★★", "Половинки", "Соедини начало слева с концом справа — подходит только один конец. Два конца лишние."),
 "2.8": ("🪤", "★★★", "Перевод-ловушка", "Перешли это сообщение по-немецки — по одному предложению. Осторожно: дословный перевод здесь не работает."),
 "2.12": ("🎧", "★", "Что это значит?", "Послушай запись и выбери ответ. Потом скажи эту мысль вслух."),
 "2.13": ("🎧", "★★", "Послушай до конца", "Послушай запись до конца и выбери ответ. Можно послушать два раза."),
 "3.0": ("🗣️", "★", "Фразы урока", "Скажи фразу без подсказки, потом послушай и выбери, что это."),
 "3.1": ("🎬", "★", "Дополни диалог", "Послушай собеседника, выбери карточку и ответь полными предложениями. Начала фраз на карточке помогут."),
 "3.2": ("🎭", "★", "Ролевая карточка", "Послушай собеседника и ответь ему по-немецки вслух. Не знаешь, как сказать, — нажми 💡. После разговора — несколько вопросов о нём."),
 "3.3": ("🆘", "★", "Что делать, если …?", "Послушай проблему и совет робота. Реши, поможет ли он, и дай свой совет вслух: начало фразы — на карточке."),
 "3.4": ("🖼️", "★", "Расскажи по картинке", "Посмотри на картинку и ответь на вопросы. В третьем выбери вариант и расскажи, что будет дальше."),
 "3.15": ("🎬", "★★★", "Три дубля", "Расскажи коротко каждому. Четыре слова — обязательно, слова с «+» — по желанию."),
 "3.5": ("📝", "★★", "Скажи по-немецки", "Скажи по-немецки — по одному предложению."),
 "3.6": ("💭", "★★", "Мой опыт", "Ответь на вопрос. Потом собери рассказ о себе: нажимай на пропуски и выбирай или впиши своё. В конце расскажи всю историю по картинкам."),
 "3.7": ("📱", "★★", "Голосовое сообщение", "Друг спрашивает — ответь. Собери сообщение: нажимай на пропуски и выбирай или впиши своё. В конце скажи всё одним сообщением на 40–60 секунд."),
 "3.8": ("🔁", "★★", "Перескажи от другого лица", "Ты — этот человек. Ответь на вопрос, собери рассказ: нажимай на пропуски и выбирай. В конце расскажи всю историю по картинкам."),
 "3.9": ("🎙️", "★★", "Мини-монолог", "Ответь на вопрос. Потом собери рассказ о себе: нажимай на пропуски и выбирай или впиши своё. В конце расскажи всю историю по картинкам."),
 "3.10": ("🌡️", "★★★", "Шкала мнений", "Угадай оценку преподавателя, потом поставь свою (1 — совсем нет, 5 — полностью да) и объясни почему."),
 "3.11": ("⚔️", "★★★", "Дебаты", "Выбери сторону. Приведи два аргумента и пример из жизни."),
 "3.14": ("🎯", "★", "Теперь я могу", "Договори фразу вслух и отметь, как получилось."),
 "part": ["Лексика", "Грамматика", "Говорение"], "of": "Часть {} из 3", "key": "ключ", "open": "образцы", "nokey": "ключа нет", "also": "также", "extra": "Лишние", "re": "иначе", "pic": "Картинка к тексту",
 "dict": ("Словарь коллажа", "Словарь второго яруса", "| Слово | Перевод | Пример | Перевод примера |"),
 "tip": ["учи глагол вместе с существительным", "учи слова парами", "найди слову противоположное", "повесь слово на вещь дома", "нарисуй к слову маленький рисунок", "придумай подсказку по первой букве", "покажи слово движением", "представь место и назови всё, что в нём есть", "ищи короткие слова внутри длинного", "скажи слово вслух три раза за день"],
 "sec": {"П": "🔁 Повторение", "1.1": "📚 Ввод лексики", "1.5": "✍️ Отработка слов", "1.7": "🎧 На слух", "1.10": "🧠 Вспомни слова", "2.0": "🔎 Как это работает", "📌": "📌 Правило урока", "2.1": "🧩 Грамматика", "2.12": "🎧 На слух", "3.0": "💬 Говорение по опорам", "3.5": "🔁 Перевод", "free": "🗣️ Свободная речь"}},
"uk": {"1.0": ("🎯", "★", "Сьогодні я зможу", "Прочитай, що треба сказати, і вибери правильне речення. Тема нова — помилятися можна. Потім скажи його вголос."),
 "П": ("🔁", "★★", "Повторення", "Переклади німецькою — по одному реченню."),
 "1.1": ("🖼️", "★", "Візуальний словник", "Прочитай кожне слово вголос і переклади."),
 "1.2": ("🔗", "★", "Що з чим поєднується", "З’єднай початок зліва з продовженням справа, щоб вийшло природне сполучення. Напиши номер і букву: 1 — c."),
 "1.9": ("🙋", "★", "Слово про мене", "Обери картку. Двоє друзів ставлять тобі три запитання. Впиши в запитання пропущене слово — перша літера вже є — і натисни Enter (не пам’ятаєш — просто Enter). Відповідай уголос."),
 "1.3": ("📖", "★", "Текст із підказками", "Прочитай текст і встав слова з колажу в потрібній формі. У дужках — значення слова."),
 "1.11": ("✅", "★", "Правда чи ні?", "Що сказано в тексті? Натисни ✅ або ❌ і покажи в тексті, де це написано."),
 "1.5": ("💬", "★★", "Слово в новій історії", "Встав слово з рамки в потрібній формі. Два слова зайві."),
 "1.6": ("🌳", "★★", "Сім’я слів", "Впиши споріднене слово: воно з тієї самої сім’ї, що й слово в дужках."),
 "1.6m": ("✉️", "★★", "Лист із помилками", "У кожному рядку листа одна калька з рідної мови — так німецькою не кажуть. Знайди її й напиши рядок правильно."),
 "1.6o": ("🚫", "★★", "Що зайве", "З яким словом це не поєднується? Натисни його, а з іншими скажи фразу."),
 "1.7": ("🎧", "★", ["Реакція", "Іншими словами", "Правда?", "Що з цього випливає?"], "Послухай запис і вибери відповідь. Потім скажи цю думку вголос."),
 "1.12": ("🧺", "★", "Слова в Кошик", "Натисни на слова, які хочеш вивчити як слід: вони ляжуть у Кошик і в тренажер. Натиснеш ще раз — слово зникне. Порада: {} — так слова запам’ятаються швидше."),
 "1.10": ("🧠", "★", "Згадай слово", "Подивись на картинку й переклад. Впиши слово разом із der, die або das і прочитай речення вголос. Дві останні картинки — з минулого уроку."),
 "1.10d": ("🧠", "★", "Згадай слово", "Подивись на картинку й прочитай пояснення. Впиши слово разом із der, die або das і прочитай речення вголос. Дві останні картинки — з минулого уроку."),
 "2.0": ("🔎", "★", "Знайди в тексті", "Прочитай рядок із тексту, знайди відповідь прямо в ньому й натисни її."),
 "2.1": ("🔀", "★", "Обери відповідь", "Прочитай розмову й обери, що підходить."), "2.3": ("💬", "★", "Дай відповідь", "Дай відповідь на запитання: впиши те, чого бракує. Слова візьми із запитання."),
 "2.4": ("📍", "★", "Куди поставити слово?", "Куди в реченні поставити слово ліворуч? Перетягни його на місце."),
 "2.5": ("🧩", "★★", "Збери речення", "Збери шість кроків історії — кожне речення повністю. Коми й крапку постав самостійно."),
 "2.6": ("✂️", "★★", "Половинки", "З’єднай початок зліва з кінцем справа — підходить лише один. Два кінці зайві."),
 "2.8": ("🪤", "★★★", "Переклад-пастка", "Перешли це повідомлення німецькою — по одному реченню. Обережно: дослівний переклад тут не працює."),
 "2.12": ("🎧", "★", "Що це означає?", "Послухай запис і вибери відповідь. Потім скажи цю думку вголос."),
 "2.13": ("🎧", "★★", "Послухай до кінця", "Послухай запис до кінця й вибери відповідь. Можна послухати двічі."),
 "3.0": ("🗣️", "★", "Фрази уроку", "Скажи фразу без підказки, потім послухай і вибери, що це."),
 "3.1": ("🎬", "★", "Доповни діалог", "Послухай співрозмовника, вибери картку й дай відповідь повними реченнями. Початки фраз на картці допоможуть."),
 "3.2": ("🎭", "★", "Рольова картка", "Послухай співрозмовника й відповідай йому німецькою вголос. Не знаєш, як сказати, — натисни 💡. Після розмови — кілька запитань про неї."),
 "3.3": ("🆘", "★", "Що робити, якщо …?", "Послухай проблему й пораду робота. Виріши, чи допоможе вона, і дай свою пораду вголос: початок фрази — на картці."),
 "3.4": ("🖼️", "★", "Розкажи за картинкою", "Подивись на картинку й дай відповідь на запитання. У третьому вибери варіант і розкажи, що буде далі."),
 "3.15": ("🎬", "★★★", "Три дублі", "Розкажи коротко кожному. Чотири слова — обов’язково, слова з «+» — за бажанням."),
 "3.5": ("📝", "★★", "Скажи німецькою", "Скажи німецькою — по одному реченню."),
 "3.6": ("💭", "★★", "Мій досвід", "Відповідай на запитання. Потім склади розповідь про себе: натискай на пропуски й обирай або впиши своє. Наприкінці розкажи всю історію за картинками."),
 "3.7": ("📱", "★★", "Голосове повідомлення", "Друг питає — відповідай. Склади повідомлення: натискай на пропуски й обирай або впиши своє. Наприкінці скажи все одним повідомленням на 40–60 секунд."),
 "3.8": ("🔁", "★★", "Перекажи від іншої особи", "Ти — ця людина. Відповідай на запитання, склади розповідь: натискай на пропуски й обирай. Наприкінці розкажи всю історію за картинками."),
 "3.9": ("🎙️", "★★", "Міні-монолог", "Відповідай на запитання. Потім склади розповідь про себе: натискай на пропуски й обирай або впиши своє. Наприкінці розкажи всю історію за картинками."),
 "3.10": ("🌡️", "★★★", "Шкала думок", "Вгадай оцінку викладача, потім постав свою (1 — зовсім ні, 5 — цілком так) і поясни чому."),
 "3.11": ("⚔️", "★★★", "Дебати", "Вибери сторону. Наведи два аргументи й приклад із життя."),
 "3.14": ("🎯", "★", "Тепер я можу", "Договори фразу вголос і познач, як вийшло."),
 "part": ["Лексика", "Граматика", "Говоріння"], "of": "Частина {} з 3", "key": "ключ", "open": "зразки", "nokey": "ключа немає", "also": "також", "extra": "Зайві", "re": "інакше", "pic": "Картинка до тексту",
 "dict": ("Словник колажу", "Словник другого ярусу", "| Слово | Переклад | Приклад | Переклад прикладу |"),
 "tip": ["вчи дієслово разом з іменником", "вчи слова парами", "знайди слову протилежне", "повісь слово на річ удома", "намалюй до слова маленький малюнок", "вигадай підказку за першою буквою", "покажи слово рухом", "уяви місце й назви все, що в ньому є", "шукай короткі слова всередині довгого", "скажи слово вголос тричі за день"],
 "sec": {"П": "🔁 Повторення", "1.1": "📚 Введення лексики", "1.5": "✍️ Відпрацювання слів", "1.7": "🎧 На слух", "1.10": "🧠 Згадай слова", "2.0": "🔎 Як це працює", "📌": "📌 Правило уроку", "2.1": "🧩 Граматика", "2.12": "🎧 На слух", "3.0": "💬 Говоріння за опорами", "3.5": "🔁 Переклад", "free": "🗣️ Вільне мовлення"}}}
TS = {"ru": {"П": (0, 0, 0, "Переведи на немецкий — по одному предложению. Здесь слова и правила прошлых уроков."),
 "1.1": (0, 0, 0, "Прочитай каждое слово вслух и скажи, что это."),
 "1.5": (0, 0, 0, "Перетащи слово в пропуск и прочитай переписку вслух. Если нужно, измени слово. Одно слово лишнее."),
 "1.10": (0, 0, 0, "Посмотри на картинку и перевод. Впиши слово вместе с der, die или das и прочитай предложение вслух. Последняя картинка — из прошлого урока."),
 "2.0": (0, 0, "Найди форму", "Прочитай строку из переписки, найди ответ прямо в ней и нажми его."),
 "2.5": (0, 0, 0, "Собери четыре шага истории — каждое предложение целиком. Начни с большой буквы и поставь точку."),
 "2.6": (0, 0, 0, "Соедини начало слева с концом справа — подходит только один конец. Один конец лишний."),
 "2.8": (0, 0, 0, "Переведи записку на немецкий — по одному предложению. Осторожно: дословный перевод здесь не работает."),
 "3.6": (0, 0, "Про меня", "Ответь на вопрос. Потом собери рассказ о себе: нажимай на пропуски и выбирай или впиши своё. В конце расскажи всю историю по картинкам."),
 "3.7": (0, 0, 0, "Друг спрашивает — ответь. Собери сообщение: нажимай на пропуски и выбирай. В конце скажи всё одним сообщением."),
 "3.9": (0, 0, 0, "Ответь на вопрос. Потом собери рассказ о себе: нажимай на пропуски и выбирай или впиши своё. В конце расскажи всю историю по картинкам."),
 "3.10": (0, 0, 0, "Угадай оценку преподавателя, потом поставь свою (1 — совсем нет, 5 — полностью да) и коротко скажи почему."),
 "3.11": (0, 0, 0, "Выбери сторону. Скажи два аргумента и пример о себе — короткими фразами.")},
"uk": {"П": (0, 0, 0, "Переклади німецькою — по одному реченню. Тут слова й правила минулих уроків."),
 "1.1": (0, 0, 0, "Прочитай кожне слово вголос і скажи, що це."),
 "1.5": (0, 0, 0, "Перетягни слово в пропуск і прочитай листування вголос. Якщо треба, зміни слово. Одне слово зайве."),
 "1.10": (0, 0, 0, "Подивись на картинку й переклад. Впиши слово разом із der, die або das і прочитай речення вголос. Остання картинка — з минулого уроку."),
 "2.0": (0, 0, "Знайди форму", "Прочитай рядок із листування, знайди відповідь прямо в ньому й натисни її."),
 "2.5": (0, 0, 0, "Збери чотири кроки історії — кожне речення повністю. Почни з великої літери й постав крапку."),
 "2.6": (0, 0, 0, "З’єднай початок зліва з кінцем справа — підходить лише один. Один кінець зайвий."),
 "2.8": (0, 0, 0, "Переклади записку німецькою — по одному реченню. Обережно: дослівний переклад тут не працює."),
 "3.6": (0, 0, "Про мене", "Відповідай на запитання. Потім склади розповідь про себе: натискай на пропуски й обирай або впиши своє. Наприкінці розкажи всю історію за картинками."),
 "3.7": (0, 0, 0, "Друг питає — відповідай. Склади повідомлення: натискай на пропуски й обирай. Наприкінці скажи все одним повідомленням."),
 "3.9": (0, 0, 0, "Відповідай на запитання. Потім склади розповідь про себе: натискай на пропуски й обирай або впиши своє. Наприкінці розкажи всю історію за картинками."),
 "3.10": (0, 0, 0, "Вгадай оцінку викладача, потім постав свою (1 — зовсім ні, 5 — цілком так) і коротко скажи чому."),
 "3.11": (0, 0, 0, "Вибери сторону. Скажи два аргументи й приклад про себе — короткими фразами.")}}
PHR = {"ru": ("Фразы темы", "| Фраза | Перевод | Скажу / услышу | Где в уроке |", "Как читать"), "uk": ("Фрази теми", "| Фраза | Переклад | Скажу / почую | Де в уроці |", "Як читати")}
EN = [("на немецкий", "на английский"), ("по-немецки", "по-английски"), ("німецькою", "англійською"), ("слово вместе с der, die или das", "слово по-английски (где нужно — с a, an или the)"), ("слово разом із der, die або das", "слово англійською (де треба — з a, an або the)")]
W = {"de": {"aim": "😎 klar! / 🙂 fast / 🌱 noch nicht", "tip": "Ist der Tipp gut?", "yn": ("ja", "nein"), "und": "Und du?", "t": "Lehrer", "i": "Ich", "you": "Du", "pro": "👍 dafür / 👎 dagegen", "q": ("„", "“")},
     "en": {"aim": "😎 sure! / 🙂 almost / 🌱 not yet", "tip": "Is the tip good?", "yn": ("yes", "no"), "und": "And you?", "t": "Teacher", "i": "Me", "you": "You", "pro": "👍 for / 👎 against", "q": ("“", "”")}}
QT = re.compile(r"[„“](.*?)[“”]")


def titles(l1, tl, level=""):
    t = json.loads(json.dumps(T.get(l1, T["uk"])))
    if ST(level):
        for n, v in TS.get(l1, TS["uk"]).items(): t[n] = [b or a for a, b in zip(t[n], v)]
        t["1.10d"] = t["1.10"]                                                       # новичку — всегда перевод, а не объяснение
    if tl == "en":
        s = json.dumps(t, ensure_ascii=False)
        for a, b in EN: s = s.replace(a, b)
        t = json.loads(s)
    return t


def middle(v):
    """вариант, который похож на остальные больше, чем они друг на друга (или None): по нему угадывают верный"""
    from difflib import SequenceMatcher as Q
    w = [y.lower().split() for y in v]; r = [sum(Q(None, a, b, False).ratio() for j, b in enumerate(w) if j != i) for i, a in enumerate(w)]; k = sorted(range(len(v)), key=lambda i: -r[i])
    return v[k[0]] if len(v) > 2 and r[k[0]] - r[k[1]] > .02 else None


class Mk:
    def __init__(s, d):
        s.d = d; s.M = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8")); s.t = titles(s.M["l1"], s.M["tl"], s.M["level"]); s.st = ST(s.M["level"]); s.w = W.get(s.M["tl"], W["de"]); s.R = random.Random(f"{s.M['theme']}|{s.M['lesson']}|{s.M['level']}")
        s.key = {1: [], 2: [], 3: []}; s.au = {1: [], 2: [], 3: []}; s.warn = []; s.colloc = []
        s.words = []; s.ex = []; cur = None
        for line in open(os.path.join(d, "lesson.txt"), encoding="utf-8"):
            line = line.rstrip("\n")
            if line.startswith("#") or not line.strip(): continue
            m = re.match(r"==\s*(\S+)\s*(.*)$", line)
            if m: cur = {"n": m.group(1), "h": "| " + m.group(2).strip("| "), "o": dict(z.strip().split(": ", 1) for z in m.group(2).strip("| ").split(" | ") if ": " in z), "L": []}; s.ex.append(cur); continue
            if line.startswith("!"): s.warn.append(f"{cur['n']}: осталась пометка «{line[:60]}»"); continue
            cur["L"].append(line.strip())
        for e in s.ex:
            if "| keep" in e.get("h", ""): e["o"]["keep"] = "1"
        for e in [e for e in s.ex if e["n"] == "words"]:
            for z in e["L"]:
                q = [y.strip() for y in z.lstrip("+ ").split("|")] + [""] * 7; s.words.append({"r": q[6], "w": q[0], "f": q[1], "uk": q[2], "ru": q[3], "ex": q[4], "ext": q[5], "k": "s" if z.startswith("+") else "c"})

        s.phr = [[y.strip() for y in z.split("|")] for e in s.ex if e["n"] == "phrases" for z in e["L"]]

    # --- мелочи
    def f(s, line):
        p = [z.strip() for z in line.split(" || ")]; o = {}
        for z in p[1:]:
            m = re.match(r"(also|why|re|tr|h|x|s|k|i): ?(.*)$", z, re.S)
            if m: o.setdefault(m.group(1), []).append(m.group(2))
            else: o.setdefault("_", []).append(z)
        return p[0], o

    def rich(s, t):
        t = E(t).replace(" ⏎ ", "<br>"); t = re.sub(r"&lt;&lt;(.+?)\|(.+?)&gt;&gt;", lambda m: f'<span class="fx-k" data-k="{m.group(1)}">{m.group(2)}</span>', t)
        return t.replace(" ▲ ", "<br>▲ ")

    def gaps(s, t):
        """{ответ<словарная форма} → пропуск; вернуть html и ответы"""
        a = []; 
        t = re.sub(r"\{([^{}]+)\}", lambda m: "\x01" + (a.append(m.group(1).split("<")) or ""), t)
        return s.rich(t).replace("\x01", '<span class="gap"></span>'), a

    def places(s, n, ks):
        """место верного варианта: по кругу, перемешано, не подряд больше двух одинаковых"""
        for _ in range(500):
            r = [s.R.randrange(k) for k in ks]                                     # у пунктов с 4 вариантами верный хотя бы раз — четвёртый; каждое место — не реже одного раза
            if (len(set(r)) < min(max(ks), n)) or max(r.count(v) for v in r) > n // 2 + n % 2: continue
            if all(not (r[i] == r[i + 1] == r[i + 2]) for i in range(n - 2)) and (n < 3 or len(set(r)) > 1) and r[0:1] != [0] * (s.R.random() < .7): return r
        return r

    def choice(s, t, pos=None):
        """[*верный / нет / нет] → [перемешано]; без звёздочки порядок остаётся"""
        m = re.search(r"\[([^\[\]]+ / [^\[\]]+)\]", t)
        if not m: return t, None, None
        o = [z.strip() for z in m.group(1).split(" / ")]; r = [z for z in o if z.startswith("*")]
        if not r: return t, None, None
        w = [z for z in o if z not in r]; s.R.shuffle(w); k = min(pos if pos is not None else 0, len(w)); right = r[0][1:].strip(); w.insert(k, right)
        return t[:m.start()] + "[" + " / ".join(w) + "]" + t[m.end():], right, k

    def pos(s, L):
        k = [len(re.search(r"\[([^\[\]]+)\]", z).group(1).split(" / ")) if re.search(r"\[\*?[^\[\]]+ / ", z) else 3 for z in L]; return s.places(len(L), k)

    def wrap(s, n, body, o, side="", wide=False):
        U = s.M["lesson"]; ic, st, ti, ta = s.t[{"1.6": "1.6m" if o.get("kind") == "m" else "1.6o" if o.get("kind") == "o" else "1.6", "1.10": "1.10" if U % 2 else "1.10d"}.get(n, n)]
        ti = o.get("title", ti[U % 4] if isinstance(ti, list) else ti); ta = o.get("task", ta).replace("{}", s.t["tip"][(U - 1) % 10])
        return (f'<div class="ex{" wide" if wide else ""}"><h2><span class="stars">{st}</span><span class="num">{n}</span><span>{o.get("ico", ic)}</span>{E(ti)}</h2><div><p class="task">{E(ta)}</p>\n{body}\n</div>'
                + ("" if wide else f'<div class="side">{side}</div>') + "</div>\n"), ti

    def it(s, ps, o): return f'<div class="it"{" data-scene=" + chr(34) + html.escape(o["scene"]) + chr(34) if o.get("scene") else ""}>\n' + "\n".join(ps) + "\n</div>"

    def keyadd(s, part, n, title, lines, op=False):
        s.key[part].append(f"▶ **{n} {title}{'' if op else ' — ' + s.t['key']}**" + (f" — {s.t['open']}" if op else "") + "\n" + "\n".join(lines) + "\n")

    def tail(s, a, o):
        al = [z for y in o.get("also", []) for z in y.split(" / ")]
        return a + (f" ({s.t['also']}: {' / '.join(al)})" if al else "") + (" — " + "; ".join(o["why"]) if o.get("why") else "")

    def src(s):
        if not hasattr(s, "_src"):
            d = os.path.join(ROOT, "lessons", s.M["src"]); B = {}
            for f in sorted(glob.glob(os.path.join(d, "part?.html"))): B.update(blocks(open(f, encoding="utf-8").read()))
            s._src = (B, LC.decode(json.load(open(os.path.join(d, "check.json"), encoding="utf-8")), s.M["src"]).get("ex", {}))
        return s._src

    def speak(s, v, who):
        """шаги без имён → спрашивают двое по очереди: A, B, A (who: 👨 Jonas, 👩 Paula); старые фразы с вопросом без пропуска — прежний порядок"""
        if not who or re.search(r"^\S+ \w+: ", v): return v
        a, b = [z.strip() for z in who.split(",")]; z = [y.strip() for y in v.split(";") if y.strip()]; out, k, cur = [], 0, a
        if all(y.endswith("?") and "{" in y for y in z): return "; ".join(f"{(a, b)[i % 2]}: {y}" for i, y in enumerate(z))
        for i, y in enumerate(z):
            if y.endswith("?"): out.append(f"{a if k == 0 else b}: {s.w['und'] + ' ' if k == 0 and not y.startswith(('Und', 'And')) and len(y) < 38 else ''}{y}"); k += 1; cur = b
            else: out.append(f"{cur}: {y}"); cur = b if cur == a else a
        return "; ".join(out)

    # --- готовое целиком (keep) и готовыми пунктами (=N)
    def adopt(s, part, num, h):
        """записи готового пункта: тексты — из метки mp3 в audioN.json, сам mp3 — в audio/"""
        if not hasattr(s, "_au"):
            s._au = {}
            for f in sorted(glob.glob(os.path.join(ROOT, "lessons", s.M["src"], "part?.html"))):
                m = re.search(r'id="au-data">(.*?)</script>', open(f, encoding="utf-8").read(), re.S)
                if m: s._au.update(json.loads(m[1].replace("<\\/", "</")).get("a", {}))
        have = {q["id"] for q in s.au[part]}
        for a in dict.fromkeys(re.findall(r'data-au="([^"]+)"', h)):
            if a in have or a not in s._au: continue
            b = base64.b64decode(s._au[a].split(",", 1)[1]); os.makedirs(os.path.join(s.d, "audio"), exist_ok=True); p = os.path.join(s.d, "audio", a + ".mp3")
            m = re.search(rb"sdv[05]?:([A-Za-z0-9+/=]+)", b[:60000])
            if not os.path.exists(p): open(p, "wb").write(b)
            if m: s.au[part].append(dict(json.loads(base64.b64decode(m[1]))["i"], id=a))

    def keep(s, e, part):
        n, o = e["n"], dict(e["o"]); B, K = s.src(); b = B[n]; k = K.get(n) or {"a": []}; l1 = json.load(open(os.path.join(ROOT, "lessons", s.M["src"], "meta.json"), encoding="utf-8")).get("lang")
        ti = plain(re.search(r"<h2[^>]*>.*?</span>\s*<span[^>]*>[^<]*</span>\s*<span[^>]*>[^<]*</span>(.*?)</h2>", b, re.S)[1])
        if l1 != s.M["l1"] or o.get("title") or o.get("task"):
            hd, ti = s.wrap(n, "", o); h2 = re.search(r"<h2>.*?</h2>", hd, re.S)[0]; ta = re.search(r'<p class="task">.*?</p>', hd, re.S)[0]
            b = re.sub(r"<h2.*?</h2>", lambda m: h2, b, count=1, flags=re.S); b = re.sub(r'<p class="task">.*?</p>', lambda m: ta, b, count=1, flags=re.S)
        s.adopt(part, n, b); z = [s.tail(a["a"], {"also": [" / ".join(a["alt"])] if a.get("alt") else [], "why": [a["n"]] if a.get("n") else []}) for a in k["a"]]
        if n == "1.3" or (s.st and n == "1.5"): s.text = plain(re.sub(r'<span class="gap"></span>', lambda m, it=iter(a["a"] for a in k["a"]): next(it), re.sub(r'<span class="(?:sn|hint|who|n)">.*?</span>', "", b)))
        if 'class="match"' in b: s.key[part].append(f"▶ **{n} {ti} — {s.t['key']}**\n" + (k["a"][0]["a"] if k.get("m") == "text" else ", ".join(f"{i}{a['a']}" for i, a in enumerate(k["a"], 1)) + ".") + "\n")
        else: s.keyadd(part, n, re.sub(r" — (образцы|зразки|ключ)$", "", ti), [f"{i}. {v}" for i, v in enumerate(z, 1)], k.get("m") == "open")
        return b

    def mix(s, e, part):
        """строки «=2» среди новых: пункт 2 готового упражнения встаёт на своё место"""
        n = e["n"]; B, K = s.src(); it = items(B[n]); A = (K.get(n) or {"a": []})["a"]; new = [z for z in e["L"] if not re.fullmatch(r"=\d", z)]; nk = len(s.key[part])
        num = [z for z in e["L"] if re.fullmatch(r"=\d", z) or not re.match(r"A x|\+ |- |<|k: |loto: |sit: |side: ", z)]
        b = s.build(dict(e, L=new), part) if new else s.build({"n": "2.1", "o": e["o"], "L": []}, part); own = items(b); kl = [z for z in s.key[part][nk].split("\n")] if new else []; R, KL = [], []
        for i, z in enumerate(num, 1):
            m = re.fullmatch(r"=(\d)", z)
            if m: at, h = it[int(m[1]) - 1]; a = A[int(m[1]) - 1]; k = s.tail(a["a"], {"also": [" / ".join(a["alt"])] if a.get("alt") else [], "why": [a["n"]] if a.get("n") else []}); s.adopt(part, n, h)
            else: at, h = own.pop(0); k = re.sub(r"^\d+\. ", "", next(q for q in kl if re.match(r"\d+\. ", q))); kl.remove(next(q for q in kl if re.match(r"\d+\. ", q)))
            R.append(f"<p{at}>" + re.sub(r'<span class="n">\d+\.</span>', f'<span class="n">{i}.</span>', h, count=1) + "</p>"); KL.append(f"{i}. {k}")
        first = re.search(r'<div class="it"[^>]*>', b)[0]; hd, ti = s.wrap(n, first + "\n" + "\n".join(R) + "\n</div>", e["o"]); bank = re.search(r'<div class="side">.*?</div>\s*</div>', b, re.S); loto = re.search(r'<table class="loto">.*?</table>', b, re.S)
        if bank and "bank" in bank[0]: s.warn.append(f"{n}: «=N» не добавляет слово в рамку — впиши его строкой «+ слово»")
        if loto: hd = hd.replace("\n</div>\n</div>", "\n</div>\n" + loto[0] + "\n</div>", 1)
        rest = [q for q in kl if q.strip() and not q.startswith("▶")]; s.key[part][nk:] = [f"▶ **{n} {ti} — {s.t['key']}**\n" + "\n".join(KL + rest) + "\n"]
        return hd

    # --- упражнения
    def build(s, e, part):
        if e["o"].get("keep"): return s.keep(e, part)
        if e["n"] not in ("1.9", "1.2", "2.6") and any(re.fullmatch(r"=\d", z) for z in e["L"]): return s.mix(e, part)
        n, o, L = e["n"], e["o"], e["L"]; N = lambda i: f'<span class="n">{i}.</span>'; raw = [z for z in L if z.startswith("<")]; own = [z[3:] for z in L if z.startswith("k: ")]
        L = [z for z in L if not z.startswith("<") and not z.startswith("k: ")]
        if n == "📌": return '<div class="rule">\n' + "\n".join(raw) + "\n</div>\n"
        if n == "1.1":
            c = glob.glob(os.path.join(s.d, "collage.*"))
            c = [z for z in c if not z.endswith(".txt")]
            if not c: s.warn.append("1.1: нет файла collage.* — на странице список миниатюр")
            b, ti = s.wrap(n, f'<div class="it"><img class="collage" src="{uri(c[0])}" alt="Коллаж: {E(s.M["theme"])}"></div>' if c else s.it([f"<p>{N(i)}{E(z)}</p>" for i, z in enumerate(L or [w["w"] for w in s.words if w["k"] == "c"], 1)], o), o, wide=True); return b
        if n == "1.0" and any(re.search(r"\[\*?[^\[\]]+ / ", z) for z in L):              # 28.12: тест по новой теме — три варианта целого предложения, верное зеленеет
            ps, ks = [], []; P = s.pos(L); mid = long = 0
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); q, a, _ = s.choice(t, P[i - 1]); v = [y.strip() for y in re.search(r"\[([^\[\]]+)\]", q).group(1).split(" / ")]
                if not a: raise ValueError(f"п. {i}: верное предложение без «*»")
                if re.search(r" — |[()]", a): raise ValueError(f"п. {i}: в предложении нет скобок и « — » — ключ прочитает его не целиком")
                mid += middle(v) == a; long += len(a) > max(len(y) for y in v if y != a) + 3
                ps.append(f'<p class="fx-three">{N(i)}{s.rich(q)}</p>'); ks.append(f"{i}. " + s.tail(a, oo))
                if not oo.get("why"): s.warn.append(f"1.0 п. {i}: нет why — почему неверны два других")
            if mid > len(L) // 2: s.warn.append(f"1.0: в {mid} из {len(L)} пунктов верное похоже на оба неверных больше, чем они друг на друга, — его видно без немецкого (REGELN, раздел 5: «цепочка»)")
            if long > len(L) // 2: s.warn.append(f"1.0: в {long} из {len(L)} пунктов верное — самое длинное")
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n in ("1.0", "3.14"):
            btn = f"[{s.w['aim']}]" if n == "1.0" else "[🟢 / 🟡 / 🔴]"
            ps = [f'<p class="fx-aim">{N(i)}{re.sub("([„“].*?[“”])", r"<b>\1</b>" if n == "1.0" else r"\1", E(z.split(" || ")[0]))} {btn}</p>' for i, z in enumerate(L, 1)]
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, [f"{i}. " + (s.f(z)[1].get("k") or [QT.search(z).group(1)])[0] for i, z in enumerate(L, 1)], True); return b
        if n in ("П", "2.8", "3.5"):
            ps, ks = [], []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); q, a = t.split(" => "); ps.append(f'<p>{N(i)}{s.rich(q)}<br><span class="gap l"></span></p>'); ks.append(f"{i}. " + s.tail(a, oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n in ("1.2", "2.6"):
            P = [re.split(r" \| ", s.f(z)[0]) for z in L if not z.startswith("- ")]; X = [s.f(z[2:]) for z in L if z.startswith("- ")]; right = [p[1] for p in P] + [z[0] for z in X]; ix = list(range(len(right)))
            for _ in range(900):
                s.R.shuffle(ix)
                if all(ix[k] != k for k in range(len(P))) and all(abs(ix.index(k) - ix.index(k + 1)) > 1 for k in range(len(P) - 1)) and not (s.st and X and ix[-1] >= len(P)): break
            ab = "abcdefghijkl"; pos = {v: ab[k] for k, v in enumerate(ix)}; c = []
            for k in range(len(right)):
                if k < len(P):
                    m = re.match(r"^([^\w\s„…]+)\s*(.*)$", P[k][0]) if n == "1.2" else None
                    c.append(f'<div>{N(k + 1)}' + (f'<span class="emo">{m.group(1)}</span>{E(m.group(2))}' if m else E(P[k][0])) + '</div><div class="cb"></div>')
                else: c.append('<div></div><div></div>')
                c.append(f'<div><span class="n">{ab[k]}.</span>{E(right[ix[k]])}</div>')
            b, ti = s.wrap(n, '<div class="match">\n' + "\n".join(c) + "\n</div>", o, wide=True)
            ks = [", ".join(f"{k + 1}{pos[k]}" for k in range(len(P))) + "."]
            if X: ks.append(f"{s.t['extra']}: " + "; ".join(f"{pos[len(P) + k]} — {(z[1].get('why') or [''])[0]}" for k, z in enumerate(X)))
            if n == "1.2": s.colloc = [re.sub(r"^[^\w\s]+\s*", "", p[0]) + " " + p[1] for p in P]
            s.keyadd(part, n, ti, ks); return b
        if n == "1.3":
            a = []; ps = []
            for z in L:
                def g(m): a.append(m.group(1)); return f"\x02{len(a)}\x03{m.group(2)}\x04"
                t = s.rich(re.sub(r"\{([^{}|]+)\|([^{}]+)\}", g, z)); ps.append("<p>" + re.sub("\x02(\\d+)\x03(.*?)\x04", r'<span class="sn">(\1)</span><span class="hint">(\2)</span> <span class="gap"></span>', t) + "</p>")
            s.text = " ".join(re.sub(r"<<[^|]*\|(.*?)>>", r"\1", re.sub(r"\{([^{}|]+)\|[^{}]+\}", r"\1", z)) for z in L)
            b, ti = s.wrap(n, '<div class="reading">\n' + "\n".join(ps) + "\n</div>", o, wide=True); s.keyadd(part, n, ti, [f"{i}. {v}" for i, v in enumerate(a, 1)]); return b
        if n == "1.11":
            ps, ks = [], []
            for i, z in enumerate(L, 1): t, oo = s.f(z); q, a = t.split(" => "); ps.append(f"<p>{N(i)}{s.rich(q)}{'' if q.startswith('🗣️') else ' [✅ / ❌]'}</p>"); ks.append(f"{i}. " + s.tail(a, oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n == "1.5":
            ps, ks, bank = [], [], [z[2:] for z in L if z.startswith("+ ")]; who = []
            for i, z in enumerate([z for z in L if not z.startswith("+ ")], 1):
                t, oo = s.f(z); w, q = t.split(": ", 1); who += [w] * (w not in who); h, a = s.gaps(q); bank.append(a[0][-1]); ks.append(f"{i}. " + s.tail(a[0][0], oo))
                ps.append(f'<p class="fx-msg{" fx-me" if who.index(w) else ""}">{N(i)}<span class="who">{E(w)}</span>{h}</p>')
            if s.st: s.text = " ".join(re.sub(r"<<[^|]*\|(.*?)>>", r"\1", re.sub(r"\{([^{}<]+)(?:<[^{}]*)?\}", r"\1", s.f(z)[0].split(": ", 1)[1])) for z in L if not z.startswith("+ "))
            bank.sort(key=lambda z: norm(re.sub(r"^(der|die|das|sich) ", "", z)))
            b, ti = s.wrap(n, s.it(ps, o), o, side=f'<div class="box bank"><p>{" · ".join(E(z) for z in bank)}</p></div>'); s.keyadd(part, n, ti, ks); return b
        if n == "1.6" and L[0].startswith("mail: "):
            a, z_, su = [y.strip() for y in L[0][6:].split(" | ")]; ps, ks = [], []; o = dict(o, kind="m"); V, A_, B_ = ("Von", "An", "Betreff") if s.M["tl"] == "de" else ("From", "To", "Subject")
            for i, z in enumerate(L[1:], 1):
                t, oo = s.f(z); q, c = t.split(" => "); hd = f'<span class="mh">✉️ {V}: <b>{E(a)}</b> · {A_}: <b>{E(z_)}</b> · {B_}: <b>{E(su)}</b></span>' if i == 1 else ""
                ps.append(f'<p class="fx-mail">{N(i)}{hd}<span class="mail-l">{E(q)}</span><br><span class="gap l"></span></p>'); ks.append(f"{i}. " + s.tail(c, oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n == "1.6" and any("[" in z for z in L):
            P = s.pos(L); ps, ks = [], []; o = dict(o, kind="o")
            for i, z in enumerate(L, 1): t, oo = s.f(z); t, a, _ = s.choice(t, P[i - 1]); ps.append(f'<p class="fx-odd">{N(i)}{E(t)}</p>'); ks.append(f"{i}. {a}" + (" — " + oo["k"][0] if oo.get("k") else ""))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n in ("1.6", "2.3") and not any("[*" in z for z in L):
            ps, ks = [], []
            for i, z in enumerate(L, 1): t, oo = s.f(z); h, a = s.gaps(t); ps.append(f'<p class="fx-step">{N(i)}{h}</p>'); ks.append(f"{i}. " + s.tail(a[0][0], oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n == "1.9":
            ps, ks = [], []; sm = [re.match(r"^0\. ([^\w\s]+)\s*(.*)$", z) for z in L if z.startswith("0. ")]; L = [z for z in L if not z.startswith("0. ")]
            ps += [f'<p><span class="n">0.</span><span class="emo">{m[1]}</span>{E(m[2])}</p>' for m in sm if m]
            for i, z in enumerate(L, 1):
                if re.fullmatch(r"=\d", z):                                         # «=2» — пункт 2 готового урока как есть
                    B, K = s.src(); at, body = re.findall(r'<p class="fx-say"([^>]*)>(.*?)</p>', B[n], re.S)[int(z[1]) - 1]; q = re.sub(r"^\d\.", "", plain(body))
                    z = q + "".join(" || s: " + v for v in html.unescape(re.search(r'data-steps="([^"]*)"', at).group(1)).split("|")) + " || k: " + K[n]["a"][int(z[1]) - 1]["a"]
                t, oo = s.f(z); m = re.match(r"^([^\w\s]+)\s*(.*)$", t); st = html.escape("|".join(s.speak(v, o.get("who", "")) for v in oo["s"]))
                ps.append(f'<p class="fx-say" data-steps="{st}">{N(i)}<span class="emo">{m.group(1)}</span>{E(m.group(2))}</p>'); ks.append(f"{i}. {oo['k'][0]}")
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks, True); return b
        if n == "1.12":
            q = "Які слова залишаємо в Кошику?" if s.M["l1"] == "uk" else "Какие слова оставляем в Корзинке?"      # 28.12: вопрос и слова урока кнопками (рисует fx_layer.py), не пустые поля
            b, ti = s.wrap(n, s.it([f'<p class="fx-own" data-tl="{s.M["tl"]}">{N(1)}<b class="fx-oq">{q}</b></p>'], o), o); s.key[part].append(f"▶ **{n} {ti}** — {s.t['nokey']}\n"); return b
        if n in ("1.7", "2.12", "2.13", "1.8"):
            A = {}; Q = []; ps, ks = [], []
            for z in L:
                m = re.match(r"A (\S+) (\S+) (.+?) \| (.+)$", z)
                if m:
                    ln = [{"sp": a, "t": t.strip()} for a, t in re.findall(r"(f2|m2|f|m): (.*?)(?=\s(?:f2|m2|f|m): |$)", m.group(4))]; A[m.group(1)] = (m.group(2), m.group(3).split(" ~ "), ln)
                    s.au[part].append(dict({"id": m.group(1), "lines": ln}, **({"long": True} if n == "2.13" else {})))
                else: Q.append(z)
            P = s.pos(Q); seen = {}
            for i, z in enumerate(Q, 1):
                t, oo = s.f(z); aid, q = t.split(" | ", 1); ic, cap, ln = A[aid]; seen[aid] = seen.get(aid, -1) + 1; c = cap[min(seen[aid], len(cap) - 1)]; q, a, k = s.choice(q, P[i - 1])
                head = f'<span class="hl-r"><span class="au" data-au="{aid}"></span><span class="hl-v">{ic}</span><span class="hl-c">{E(c)}</span></span>'
                if a is None: h, g = s.gaps(q); ps.append(f'<p class="hl">{N(i)}{head}<span class="hl-r"><span class="hl-t">✍️ {h}</span></span></p>'); a = g[0][0]
                else:
                    x = (oo.get("x") or [""])[0].split(); opt = q[q.rindex("["):]; qq = q[:q.rindex("[")].strip()
                    rx = f'<span class="hl-x" data-a="{x[0]}" ' + " ".join(f'data-r{j + 1}="{x[1] if j == k else x[2]}"' for j in range(len(opt.split(" / ")))) + "></span>" if len(x) == 3 else ""
                    ps.append(f'<p class="hl">{N(i)}{head}<span class="hl-r">{rx}<span class="hl-t">{E(qq)}</span></span>{E(opt)}</p>')
                ks.append(f"{i}. " + s.tail(a, oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks + [f"🎧 {i}: „{' '.join(l['t'] for l in v[2])}“" for i, v in A.items()]); return b
        if n == "1.10":
            ps, ks = [], []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); tr, q = t.split(" | "); h, a = s.gaps(q); c = glob.glob(os.path.join(s.d, f"cell{i}.*"))
                if not c: s.warn.append(f"1.10 п. {i}: нет картинки cell{i}.jpg")
                ps.append(f'<p>{N(i)}' + (f'<img src="{uri(c[0])}" class="fx-card">' if c else "") + f'<span class="fx-tr">{E(tr)}</span>{h}</p>'); ks.append(f"{i}. " + s.tail(a[0][0], oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n in ("2.0", "2.1"):
            P = s.pos(L); ps, ks = [], []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); t, a, _ = s.choice(t, P[i - 1]); m = re.match(r"^([„“].*?[“”])\s*(.*)$", t) if n == "2.0" else None; h, g = s.gaps(m.group(2) if m else t)
                if m and m.group(1).strip("„“” ") not in s.text: s.warn.append(f"2.0 п. {i}: строки нет в {'чате 1.5' if s.st else 'Тексте 1.3'} дословно")
                ps.append(f'<p class="{"fx-find" if n == "2.0" else "fx-step"}">{N(i)}' + (f'<span class="fx-src">{E(m.group(1))}</span>' if m else "") + h + "</p>"); ks.append(f"{i}. " + s.tail(a + (" · " + g[0][0] if g else ""), oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n == "2.4":
            ps, ks = [], []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); w, q = t.split(" -> "); k = [0, 0]
                def c(m): k[0] += 1; k[1] = k[0] if m.group(0) == "^*" else k[1]; return "①②③④⑤"[k[0] - 1]
                q = s.rich(re.sub(r"\^\*?", c, q)); q = re.sub("([①②③④⑤])", r'<span class="slot">\1</span>', q); ps.append(f'<p class="fx-step">{N(i)}<span class="put">{E(w)}</span> → {q}</p>'); ks.append(f"{i}. " + s.tail("①②③④⑤"[k[1] - 1], oo))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n == "2.5":
            ps, ks = [], []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); p = t.split(" | "); ask = p[-1].strip() == "?"; p = p[:-1] if ask else p; low = [w for w in p]; a = " ".join(p); a = a.replace(" ,", ","); a = a[0].upper() + a[1:] + ("?" if ask else "."); q = [w.strip(", ").strip() for w in low]   # «… | ?» — вопрос: «?» всегда последним
                for _ in range(400):
                    s.R.shuffle(q)
                    if all(q[k] != p[k].strip(", ") for k in range(len(q))) and not any(q[k] == p[j].strip(", ") and q[k + 1] == p[j + 1].strip(", ") for k in range(len(q) - 1) for j in range(len(p) - 1)): break
                re_ = f' data-re="{html.escape(oo["re"][0])}"' if oo.get("re") else ""
                ps.append(f'<p class="fx-step"{re_}>{N(i)}{" / ".join(E(w) for w in q + (["?"] if ask else []))}<br><span class="gap l"></span></p>'); ks.append(f"{i}. " + s.tail(a, oo) + (f" — {s.t['re']}: {oo['re'][0].split(': ', 1)[1]}" if re_ else ""))
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n == "3.0":
            ps, ks = [], []; P = s.pos(L)
            for i, z in enumerate(L, 1):
                t, oo = s.f(z)
                if t.startswith("ask: "):
                    au, q = oo["_"]; aid, sp = au.split(); q2, a, _ = s.choice(q, P[i - 1]); ph = QT.search(q).group(1); s.au[part].append({"id": aid, "lines": [{"sp": sp, "t": ph}]})
                    ps.append(f'<p class="fx-pre" data-ask="{html.escape(t[5:])}">{N(i)}<span class="au" data-au="{aid}"></span> {E(q2)}</p>'); ks.append(f"{i}. {a}")
                else:
                    m = re.match(r"pair (\S+)\|(\S+)", t)
                    if m: ps.append(f'<p class="fx-ear" data-tl="{s.M["tl"]}" data-pair="{m.group(1)}|{m.group(2)}">{N(i)}</p>'); ks.append(f"{i}. {m.group(1)} / {m.group(2)}"); continue
                    aid, sp, w, q = [y.strip() for y in t.split(" | ")]; s.au[part].append({"id": aid, "lines": [{"sp": sp, "t": w.replace(" · ", "")}]}); r = re.search(r"\*([^ \]/]+)", q).group(1)
                    ps.append(f'<p class="fx-find">{N(i)}<span class="au" data-au="{aid}"></span><span class="fx-src">{E(w)}</span>{E(q.replace("*", ""))}</p>'); ks.append(f"{i}. {r}")
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks); return b
        if n == "3.2":
            body, au, ks = rolle(L, "x3_2_", s.R, N(1)); s.au[part] += au
            b, ti = s.wrap(n, s.it([body], o), o); s.keyadd(part, n, ti, ["1. " + " · ".join(ks)], True); return b
        if n == "3.1":
            ps, ks = [], []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); au, li, q = [y.strip() for y in t.split(" | ", 2)]; aid, ic, sp, *rx = au.split(); s.au[part].append({"id": aid, "lines": [{"sp": sp, "t": li}]}); op = q[q.rindex("["):]; q = q[:q.rindex("[")].strip(); A_, Z_ = s.w["q"]
                ps.append(f'<p class="hl fx-say" data-h="{html.escape("|".join(oo["h"]))}">{N(i)}<span class="hl-r"><span class="au" data-au="{aid}"></span><span class="hl-v">{ic}</span><span class="hl-b">{A_}{E(li)}{Z_}{"<i>" + E(oo["tr"][0]) + "</i>" if oo.get("tr") else ""}</span></span><span class="hl-r"><span class="hl-x" data-a="{ic}" ' + " ".join(f'data-r{j}="{(rx or ["🙂"])[0]}"' for j in (1, 2, 3)) + f'></span><span class="hl-t">{E(q)}</span></span>{E(op)}</p>'); ks.append(f"{i}. {oo['k'][0]}")
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks, True); return b
        if n == "3.15":
            ps, ks = [], []; w0 = ""
            sp = []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); m = re.match(r"^(\S+)\s+(.*?) \| (.+?(?:\|\S.*?)*) \| (.+?) \| (.+)$", t)
                if not m: raise SystemExit("3.15: строка — «📱 ситуация | 👩 подруга, du | слово; слово; слово; слово | доп.; доп. || k: образец»: " + t[:80])
                em, si, who, o1, o2 = m.groups()
                sp.append(f'<span class="fx-tk" data-w="{html.escape(who)}" data-o="{html.escape(o1 + "|" + o2)}"><span class="emo">{em}</span>{E(si)}</span>'); ks.append(f"{i}. {oo['k'][0]}")
            b, ti = s.wrap(n, s.it([f'<p class="fx-takes" data-s="{"20,20,20" if s.st else "30,30,30"}">{N(1)}' + "\n".join(sp) + "</p>"], o), o); s.keyadd(part, n, ti, ["1. " + " / ".join(k[3:] for k in ks)], True); return b
        if n == "3.3":
            ps, ks = [], []
            for i, z in enumerate(L, 1):
                t, oo = s.f(z); au, pr, tip, ans = [y.strip() for y in t.split(" | ")]; aid, ic, sp = au.split(); s.au[part].append({"id": aid, "lines": [{"sp": sp, "t": pr}, {"sp": "m2" if sp[0] == "f" else "f2", "t": tip}]}); good = ans.startswith("👍"); tr = [f"<i>{E(y)}</i>" for y in oo.get("tr", [])] + ["", ""]
                ps.append(f'<p class="hl fx-say" data-h="{html.escape("|".join(oo["h"]))}">{N(i)}<span class="hl-r"><span class="au" data-au="{aid}"></span><span class="hl-v">{ic}</span><span class="hl-b">{s.w["q"][0]}{E(pr)}{s.w["q"][1]}{tr[0]}</span></span><span class="hl-r"><span class="hl-x" data-a="🤖" data-r1="{"😎" if good else "🤯"}" data-r2="{"🤨" if good else "😎"}"></span><span class="hl-b">{s.w["q"][0]}{s.rich(tip)}{s.w["q"][1]}{tr[1]}</span></span><span class="hl-r"><span class="hl-t">{s.w["tip"]}</span></span>[👍 {s.w["yn"][0]} / 👎 {s.w["yn"][1]}]</p>'); ks.append(f"{i}. {ans}")
            b, ti = s.wrap(n, s.it(ps, o), o); s.keyadd(part, n, ti, ks, True); return b
        if n == "3.4":
            c = glob.glob(os.path.join(s.d, "text_picture.*")); ps, ks = [], []
            if not c: s.warn.append("3.4: нет файла text_picture.*")
            for i, z in enumerate(L, 1): t, oo = s.f(z); ps.append(f"<p>{N(i)}{s.rich(t)}</p>"); ks.append(f"{i}. {oo['k'][0]}")
            b, ti = s.wrap(n, (f'<div class="pic"><img src="{uri(c[0])}" alt="Картинка к тексту: {E(s.M["theme"])}"></div>\n' if c else "") + s.it(ps, o), o); s.keyadd(part, n, ti, ks, True); return b
        if n in ("3.6", "3.7", "3.8", "3.9") and any(" => " in z for z in L):       # 28.12: вопрос → рассказ с пропусками → плёнка (REGELN, раздел 10)
            body, ks = story(L, N(1)); b, ti = s.wrap(n, s.it([body], o), o); s.keyadd(part, n, ti, ks, True); return b
        ps, ks = [], []                                                             # свободная речь: 3.6–3.11
        lot = [z[6:].split(" | ") for z in L if z.startswith("loto: ")]; sit = [z[5:] for z in L if z.startswith("sit: ")]; side = [z[6:] for z in L if z.startswith("side: ")]
        tr = lambda oo: f'<br><span class="hint">{E(oo["tr"][0])}</span>' if oo.get("tr") else ""
        for i, z in enumerate([z for z in L if not re.match("loto: |sit: |side: ", z)], 1): 
            t, oo = s.f(z); sc = f"<br>{s.w['t']}: [1 / 2 / 3 / 4 / 5]<br>{s.w['i']}: [1 / 2 / 3 / 4 / 5]" if n == "3.10" else ""; ps.append(f"<p>{N(i)}{s.rich(t)}{tr(oo)}{sc}</p>"); ks.append(f"{i}. {(oo.get('k') or [''])[0]}")
        if n == "3.11": ps.insert(0, f"<p>{s.w['you']}: [{s.w['pro']}]</p>")
        body = "".join(f'<p class="sit">{E(s.f(z)[0])}{tr(s.f(z)[1])}</p>\n' for z in sit) + s.it(ps, o) + ('\n<table class="loto">' + "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in lot) + "</table>" if lot else "")
        b, ti = s.wrap(n, body, o, side="".join(f"<p>{E(z)}</p>" for z in side)); s.keyadd(part, n, ti, ks + own, True); return b


def rolle(L, pre, R, num):
    """3.2 — разговор, который ведёт собеседник (28.12, REGELN, раздел 9): строки lesson.txt → (p.fx-rolle, записи, ключ). Вопросы о содержании — после разговора."""
    h0 = [z.strip() for z in L[0][2:].split(" | ")]; out = []; ks = []; au = []; H = []; q_ = []
    for z in L[1:]:
        m = re.match(r"(show|say|hear|quiz|pick|write|end)((?: r\d| on\d)*) \| (.*)$", z)
        if not m: raise SystemExit(f"✗ 3.2: строка не по формату (show, hear, say, pick, quiz, write, end): {z}")
        k, a, r = m.groups(); r = [y.strip() for y in r.split(" | ")]; at = "".join(f' data-{"r" if y[0] == "r" else "on"}="{y.lstrip("ron")}"' for y in a.split()); Q = lambda x: html.escape(x)
        if k in ("quiz", "write"):                                                  # 🔊 — слова из реплики, о которой вопрос
            w = r.pop()[2:].strip() if r[-1].startswith("🔊") else ""; c = [y for y in H if w and w in y[1]]
            if len(c) != 1: raise SystemExit(f"✗ 3.2: «{r[0]}» — в конце нужны слова ровно одной реплики: | 🔊 {w or '…'} (нашлось {len(c)})")
            at += f' data-src="{c[0][0]}"'; q_.append(k)
        elif q_ and k != "end": raise SystemExit("✗ 3.2: вопросы о содержании (quiz, write) — после всего разговора")
        if k == "show": out.append(f'<span class="fx-rs"{at} data-k="show"><span class="emo">{r[0]}</span>{E(r[1])}</span>')
        if k == "say": out.append(f'<span class="fx-rs"{at} data-k="ask" data-h="{Q(r[0])}" data-m="{Q(r[1])}"><span class="emo">🎤</span></span>'); ks.append(r[1])
        if k == "hear": H.append((f"{pre}{len(H) + 1}", r[1])); out.append(f'<span class="fx-rs"{at} data-k="hear"><span class="au" data-au="{H[-1][0]}"></span>{E(r[1])}</span>'); au.append({"id": H[-1][0], "lines": [{"sp": r[0], "t": r[1]}]}); ks.append("🎧 " + r[1])
        if k == "quiz":
            w = r[1].split(" / "); y = [v for v in w if v[0] == "*"][0]; R.shuffle(w); out.append(f'<span class="fx-rs"{at} data-k="quiz" data-o="{Q("|".join(v.lstrip("*") for v in w))}" data-y="{w.index(y)}">{E(r[0])}</span>'); ks.append(f"❓ {r[0]} ✔ {y[1:]}")
        if k == "pick": out.append(f'<span class="fx-rs"{at} data-k="pick" data-o="{Q("|".join(r[0].split(" / ")))}"><span class="emo">🎤</span></span>')
        if k == "write": out.append(f'<span class="fx-rs"{at} data-k="write" data-u="{Q(r[1])}" data-a="{Q(r[2])}">{E(r[0])}</span>'); ks.append(f"❓ {r[0]} ✍️ " + r[2].split(";")[0])
        if k == "end": out.append(f'<span class="fx-rs"{at} data-k="end" data-{"l" if " / " in r[1] and r[1].startswith("🎯") else "o"}="{Q("|".join(r[1].lstrip("🎯 ").split(" / ")))}">{E(r[0])}</span>')
    return f'<p class="fx-rolle" data-e="{h0[0]}" data-t="{html.escape(h0[1])}" data-do="{html.escape(h0[2])}" data-who="{h0[3]}" data-end="{html.escape(h0[4])}">{num}\n' + "\n".join(out) + "</p>", au, ks


def story(L, num):
    """3.6–3.9 — история из картинок (28.12, REGELN, раздел 10): строки lesson.txt → (p.fx-story, ключ)"""
    out, ks = [], []; lot = " | ".join(z[6:] for z in L if z.startswith("loto: ")); fin = next((z[5:] for z in L if z.startswith("end: ")), "")
    for z in [z for z in L if not re.match("loto: |end: ", z)]:
        t, *oo = z.split(" || "); q, st = t.split(" => "); sk, pic, q = [y.strip() for y in q.split(" | ")]; ks.append(next((y[3:] for y in oo if y.startswith("k: ")), "")); tr = next((y[4:] for y in oo if y.startswith("tr: ")), "")
        plain_ = re.sub(r"\{[^}]*\}", "…", st).replace("*", ""); out.append(f'<span class="fx-sc" data-sky="{sk}" data-pic="{pic}" data-s="{html.escape(st)}" data-p="{html.escape(plain_)}">{E(q)}' + (f' <span class="hint">{E(tr)}</span>' if tr else "") + "</span>")
    return f'<p class="fx-story"' + (f' data-end="{html.escape(fin)}"' if fin else "") + (f' data-l="{html.escape("|".join(y.strip() for y in lot.split("|")))}"' if lot else "") + f">{num}\n" + "\n".join(out) + "</p>", ["1. " + " ".join(ks)]


def uri(p):
    k = os.path.splitext(p)[1][1:].replace("jpg", "jpeg"); return f"data:image/{k};base64," + base64.b64encode(open(p, "rb").read()).decode()


SIZE = {"1.0": 5, "П": 4, "1.2": 8, "1.9": 3, "1.5": 6, "1.6": 4, "1.7": 3, "1.10": 6, "2.0": 3, "2.1": 6, "2.3": 6, "2.4": 6, "2.5": 6, "2.6": 6, "2.8": 4, "2.12": 3, "2.13": 4, "3.0": 4, "3.1": 3, "3.3": 2, "3.4": 3, "3.15": 3, "3.5": 3, "3.14": 3}

SIZE_ST = {"1.0": 4, "П": 4, "1.9": 3, "1.5": 4, "1.7": 3, "1.10": 4, "2.0": 3, "2.1": 4, "2.4": 4, "2.5": 4, "2.6": 4, "2.8": 4, "2.12": 3, "2.13": 3, "3.0": 3, "3.1": 3, "3.3": 2, "3.4": 3, "3.15": 3, "3.5": 3, "3.14": 2, "3.6": 3, "3.7": 3, "3.9": 3, "3.10": 3, "3.11": 3}


def make(x):
    s = Mk(x.dir); M = s.M; parts = need(M["lesson"], M["level"]); have = {e["n"]: e for e in s.ex if e["L"] or e["o"].get("keep") or e["n"] in ("1.1", "1.12")}; css = open(os.path.join(HERE, "lesson_style.css"), encoding="utf-8").read(); used = [n for p in parts for n in p]
    if (have.get("📌") or {"o": {}})["o"].get("gram", "").strip() in ("", "?"): s.warn.append("📌: в заголовке нет «| gram: G03» — номер ключевой темы каталога (по нему сайт ведёт повторение)")
    left = [z for z in s.warn if "осталась пометка" in z]
    if left and not x.only: print("✗ не доделано:"); [print("  ", z) for z in left]; return 1
    miss = [n for n in used if n not in have and n not in ("1.1", "1.12")]
    if miss and not x.only: print("✗ нет упражнений:", ", ".join(miss)); return 1
    more = [n for n in have if n not in used and n not in ("words", "phrases")]
    if more: print("⚠ лишние для урока с этим номером, на страницу не идут:", ", ".join(more))
    for n, k in (SIZE_ST if s.st else SIZE).items():
        if n in have and have[n]["o"].get("keep"): continue
        c = len([z for z in have.get(n, {"L": []})["L"] if not re.match(r"A x|\+ |- |mail: |<|k: |0\. |loto: |sit: |side: ", z)])
        if n in have and n in used and c != k: s.warn.append(f"{n}: пунктов {c}, по правилам {k}")
    open(os.path.join(x.dir, "plan.md"), "a", encoding="utf-8").write(f"\nГрамматика урока: {(have.get('📌') or {'o': {}})['o'].get('gram', '')}\n")   # ключевая тема — для lesson_publish.py
    sec = s.t["sec"]; dc = sorted(glob.glob("/root/.claude/skills/synced/*/german-starter-lesson-builder/scripts/decor.py")) + sorted(glob.glob(os.path.expanduser("~/.claude/skills/**/german-starter-lesson-builder/scripts/decor.py"), recursive=True))
    run = lambda *a: subprocess.run([sys.executable, *a], capture_output=True, text=True); done = []
    for pi, part in enumerate(parts, 1):
        if x.only and not any(n in have for n in part): continue
        of = s.t["of"].format(pi); b = f'<div class="page">\n<div class="chap"><h1>{E(M["theme"])}</h1><div class="bubble">{pi}</div></div>\n'
        for n in part:
            if x.only and n not in have: continue
            fr = "free" if n in FREE.values() else n
            if fr in sec: b += f'<div class="sec">{sec[fr]}</div>\n'
            elif n == "2.13" and "2.12" not in part and "2.12" in sec: b += f'<div class="sec">{sec["2.12"]}</div>\n'   # 27.12: 🎧 Части 2 — одно, в чётный урок это 2.13
            try: b += s.build(have.get(n) or {"n": n, "o": {}, "L": []}, pi)
            except Exception as e:
                if not M.get("src") and any(re.match(r"=\d", l) for l in have.get(n, {}).get("L", [])): print(f"✗ {n}: строка «=N» берёт пункт готового урока, а урок пишется без источника — напиши пункт"); return 1
                print(f"✗ {n}: строка не по формату ({type(e).__name__}: {e}) — python3 tools/lesson_make.py format" + (f"\n   в упражнении {len(have[n]['L'])} строк, первая: {have[n]['L'][0][:90]}" if n in have and have[n]["L"] else "")); return 1
        b += f'<div class="foot"><span>{E(M["theme"])} · {of} · {s.t["part"][pi - 1]}</span><b>{M["level"]}</b></div>\n</div>'
        f = os.path.join(x.dir, f"part{pi}.html"); done.append(f)
        open(f, "w", encoding="utf-8").write(f'<!DOCTYPE html>\n<html lang="{M["l1"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(M["theme"])} · {of}</title><style>{css}</style></head><body>{b}</body></html>')
        body = "\n".join(s.key[pi]); D = s.t["dict"]
        if pi == 1 and s.words:
            rd = any(w["r"] for w in s.words); PH = PHR.get(M["l1"], PHR["uk"]); hd = D[2] + (f" {PH[2]} |" if rd else "") + "\n|" + "---|" * (5 if rd else 4)
            row = lambda w: f"| {w['w']}{', ' + w['f'] if w['f'] else ''} | {w[M['l1']] if M['l1'] in w else w['uk']} | {w['ex']} | {w['ext']} |" + (f" {w['r']} |" if rd else "")
            for k, ti in (("c", D[0]), ("s", D[1])):
                if any(w["k"] == k for w in s.words): body += f"\n**{ti}**\n\n{hd}\n" + "\n".join(row(w) for w in s.words if w["k"] == k) + "\n"
            if s.phr: body += f"\n**{PH[0]}**\n\n{PH[1]}\n|---|---|---|---|\n" + "\n".join("| " + " | ".join(z) + " |" for z in s.phr) + "\n"
            elif s.st: s.warn.append("phrases: нет четырёх фраз темы («== phrases»)")
            open(os.path.join(x.dir, "words2.txt"), "w", encoding="utf-8").write("\n".join(f"{re.sub(r' *[(].*?[)]| [+] .*', '', w['w'])} | {w['uk']} | {w['ru']}" for w in s.words) + "\n")
            c = sum(w["k"] == "c" for w in s.words)
            if c != (10 if s.st else 15): s.warn.append(f"слов коллажа {c}, нужно {10 if s.st else 15}")
            if any(not w["uk"] or not w["ru"] for w in s.words): s.warn.append("words: нет перевода на один из языков — тренажёр сайта ждёт оба")
        open(os.path.join(x.dir, f"keys{pi}.md"), "w", encoding="utf-8").write(body)
        aj = os.path.join(x.dir, f"audio{pi}.json"); json.dump({"lang": M["tl"], "items": s.au[pi]}, open(aj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if s.au[pi]:
            q = run(os.path.join(HERE, "lesson_tts.py"), aj, "--lint"); [s.warn.append(f"🎧 {z.strip()}") for z in q.stdout.split("\n") if "ОШИБК" in z or "✗" in z]
            q = run(os.path.join(HERE, "lesson_tts.py"), aj, "--out", os.path.join(x.dir, "audio"))
            if q.returncode: s.warn.append("🎧 заготовки записей не сделаны: " + (q.stderr or q.stdout)[-160:])
        if dc: run(dc[-1], f, "--state", x.state)
        else: s.warn.append("нет decor.py: страницы без сезонных рисунков")
        for q in ([os.path.join(HERE, "interact.py"), f], [os.path.join(HERE, "fx_layer.py"), f], [os.path.join(HERE, "au_layer.py"), f, "--audio", os.path.join(x.dir, "audio"), "--json", aj, "--level", M["level"], "--lang", M["tl"]], [os.path.join(HERE, "scene_layer.py"), f]):
            if "au_layer" in q[0] and "data-au" not in open(f, encoding="utf-8").read(): continue
            r = run(*q)
            if r.returncode: print("✗", os.path.basename(q[0]), (r.stderr or r.stdout)[-300:])
        L = lint(f, M["level"]); print(f"Часть {pi}: упражнений {len(part)} · записей {len(s.au[pi])} · ✗ {sum(q == '✗' for v in L.values() for q, _ in v)} · ⚠ {sum(q == '⚠' for v in L.values() for q, _ in v)}")
        for n, v in L.items(): [print(f"   {q} {n}: {t}") for q, t in v]
        r = run(os.path.join(HERE, "fx_layer.py"), "--report", f).stdout; [print("   ⚠", z.strip()) for z in re.findall(r"⚠[^;\n]*", r)][:0]
    ks = [open(f.replace("part", "keys").replace(".html", ".md"), encoding="utf-8").read() for f in done]; pg = [open(f, encoding="utf-8").read() for f in done]
    res, w = LC.build(ks, M["tl"], "", pg); print("Ключи:", len(res["ex"]), "упражнений"); [print("   ⚠", z) for z in list(w) + s.warn]
    txt = " ".join(plain(re.sub(r"<style.*?</style>|<script.*?</script>", "", strip(h), flags=re.S)) for h in pg); bad = re.findall(r"\S*[іїєґІЇЄҐ]\S*" if M["l1"] == "ru" else r"\S*[ыэёъЫЭЁЪ]\S*", txt)
    if bad: print("   ⚠ буквы другого языка:", ", ".join(dict.fromkeys(bad))[:200])
    return 0


def block(x):
    """одно упражнение из строк lesson.txt → HTML, записи, ключ — для навыков со своей вёрсткой (28.12)"""
    if x.num not in ("1.9", "3.2", "3.6", "3.7", "3.8", "3.9"): print("✗ block умеет 1.9, 3.2, 3.6–3.9"); return 1
    d = tempfile.mkdtemp(); json.dump({"theme": os.path.basename(x.file), "lesson": x.lesson, "level": x.level, "tl": x.tl, "l1": x.l1}, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"))
    head = f"== {x.num}" + (f" | who: {x.who}" if x.who else "") + "\n"; open(os.path.join(d, "lesson.txt"), "w", encoding="utf-8").write(head + open(x.file, encoding="utf-8").read())
    s = Mk(d); part = int(x.num[0]); b = s.build(s.ex[0], part); o = re.sub(r"\.txt$", "", x.file)
    open(o + ".html", "w", encoding="utf-8").write(b); open(o + ".key.md", "w", encoding="utf-8").write("\n".join(s.key[part])); json.dump({"lang": x.tl, "items": s.au[part]}, open(o + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for z in s.warn: print("⚠", z)
    r_ = subprocess.run([sys.executable, "-I", os.path.join(HERE, "uebungen", "ex_lint.py"), o + ".html", "--level", x.level], capture_output=True, text=True).stdout; print("\n".join(z for z in r_.split("\n") if re.search(r"[✗⚠] " + re.escape(x.num) + ":", z)) or "ex_lint: замечаний нет")
    print(f"{o}.html · записей {len(s.au[part])} · {o}.key.md"); return 0


def main():
    a = argparse.ArgumentParser(); q = a.add_subparsers(dest="c", required=True)
    p = q.add_parser("pick"); p.add_argument("--theme", required=True); p.add_argument("--tl", default="de"); p.add_argument("--level", required=True); p.add_argument("--l1", default="uk"); p.add_argument("--lesson", type=int, required=True); p.add_argument("--seen", default=""); p.add_argument("--from", dest="src", default=""); p.add_argument("--out", default="reuse")
    m = q.add_parser("make"); m.add_argument("dir"); m.add_argument("--state", default="snow"); m.add_argument("--only", action="store_true"); q.add_parser("format"); b = q.add_parser("block"); b.add_argument("num"); b.add_argument("file"); b.add_argument("--tl", default="en"); b.add_argument("--l1", default="uk"); b.add_argument("--level", default="A2"); b.add_argument("--lesson", type=int, default=1); b.add_argument("--who", default=""); x = a.parse_args(); sys.exit(print(__doc__) if x.c == "format" else pick(x) if x.c == "pick" else block(x) if x.c == "block" else make(x))


if __name__ == "__main__": main()
