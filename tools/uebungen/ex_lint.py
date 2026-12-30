#!/usr/bin/env python3
"""Проверка упражнений урока по правилам учебников (23.12.2026, решение преподавателя; правила — REGELN.md рядом).
Смотрит только то, что видно программе: история, форма выдаёт ответ, длина, части, строка 2.0 из Текста, число пунктов.
  python3 ex_lint.py part1.html [part2.html …] --level A1|A2|B1|B2|C1|Starter [--exam]
  python3 ex_lint.py part2.html --blind        только варианты грамматики, без предложений: угадай — и сверь (REGELN, 1а)
--exam — курсы с форматом экзамена (Goethe, DTZ, ЕПД): число пунктов и порядок 2.0 / 📌 не проверяются.
«✗» — исправить пункт и запустить снова (код выхода 1), «⚠» — посмотреть и решить.
"""
import datetime, html, json, os, re, sys

STORY = {"1.5", "1.6", "2.1", "2.3", "2.4", "2.5"}
N = {"1.0": 5, "1.5": 6, "1.6": 4, "2.0": 3, "2.1": 6, "2.3": 6, "2.4": 6, "2.5": 6, "2.6": 6, "2.8": 4}
NS = {"1.0": 4, "1.5": 4, "2.0": 3, "2.1": 4, "2.4": 4, "2.5": 4, "2.6": 4, "2.8": 4}
ART = set("der die das den dem des ein eine einen einem einer the a an my your his her our their this that mein meine meinen dein deine sein seine ihr ihre unser unsere".split())
PREP = set("in im ins an am ans auf aus bei beim mit nach vor zu zum zur von vom für gegen über um unter neben at on for with to from of by into about".split())
CONJ = set("und oder aber wenn weil dass ob als sonst trotzdem außerdem and or but because if when".split())


def clean(t):
    t = re.sub(r"<!--(ia|fx)-layer-->.*?<!--/\1-layer-->|<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<!--.*?-->", "", t, flags=re.S)
    return re.sub(r'data:image[^"]*', "", t)


def txt(s):
    s = re.sub(r"<span class=\"(?:n|emo|mh|who|sn|hint)\">.*?</span>", " ", s, flags=re.S)
    s = re.sub(r'<span class="gap[^"]*"[^>]*></span>', " ___ ", s)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def words(s): return re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", s)
def norm(s): return " ".join(w.lower() for w in re.findall(r"[^\W_]+|___", s))


def shape(e, lang):
    w = words(e)
    if not w: return "?"
    a = w[0].lower()
    if a in ART: return "артикль"
    if a in PREP: return "предлог"
    if a in CONJ: return "союз"
    if lang == "de":
        if len(w) == 1: return "одно слово"
        return "с большой буквы" if w[0][0].isupper() else "глагол/прочее"
    return "прочее"


# Выдуманные формы среди вариантов (REGELN, раздел 1а): такие ошибки вписывают, а не выбирают
FAKE = {"de": re.compile(r"^(?:ge(?:ver|be(?!t|ll|ug|sser)|ent(?!er)|zer|emp|miss)\w{3,}|ge(?!feiert|schmiert|ziert|friert)\w+iert|ge(?:ab|auf|aus|ein|um|an(?!del|gel|ker|twort))(?:ge)?\w{4,}"
                          r"|ge(?:bleib|sing|treff|schreib|seh|sprech|find|nehm|komm|lauf|fahr|ess|trink|les|geh|helf|werf|schlaf|trag|flieg|lass|geb)t|genehmt"
                          r"|(?:zwanzig|dreißig|vierzig|fünfzig|sechzig|siebzig|achtzig|neunzig)(?:eins?|zwei|drei|vier|fünf|sechs|sieben|acht|neun)|gutesten?)$"),
        "en": re.compile(r"^(?:goed|comed|buyed|eated|goodest|gooder|badder|maked|taked|thinked|bringed|runned|writed|gived|knowed|childs|mans|womans|interestinger|expensiver)$")}
REAL = {"geändert", "geeinigt", "geeignet", "geahnt", "gemietet", "mustn", "needn", "shouldn", "couldn", "wouldn", "hasn", "haven", "weren", "doesn"}


def fakes(opts, lang):
    try: from wordfreq import zipf_frequency as z           # нет пакета — только список выше
    except Exception: z = None
    sure, maybe = [], []
    for o in opts:
        for w in re.findall(r"[^\W\d_]+", o):
            l = w.lower()
            if re.search(r"[а-яіїєґ]", l) or len(l) < 4 or l in REAL or z and z(l, lang) >= 2.2: continue
            if FAKE[lang].match(l): sure.append(w)
            elif z and z(l, lang) < 1.0: maybe.append(w)
    return sure, maybe


STRANGE = {"ich": r"(?:bist|ist|sind|seid|hast|hat|haben|habt|willst|wollen|wollt|kannst|können|könnt|musst|müssen|müsst|darfst|dürfen|dürft|sollst|sollen|sollt|möchtest|möchten|möchtet|wirst|wird|werden|werdet)",
           "du": r"(?:bin|ist|sind|seid|habe|hat|haben|habt|will|wollen|wollt|kann|können|könnt|muss|müssen|müsst|darf|dürfen|dürft|soll|sollen|sollt|möchte|möchten|möchtet|werde|wird|werden|werdet)",
           "er|es|man|wer|jeder": r"(?:bin|bist|sind|seid|habe|hast|haben|habt|willst|wollen|wollt|kannst|können|könnt|musst|müssen|müsst|darfst|dürfen|dürft|sollst|sollen|sollt|möchtest|möchten|möchtet|werde|wirst|werden|werdet)",
           "wir": r"(?:bin|bist|ist|seid|habe|hast|hat|habt|will|willst|wollt|kann|kannst|könnt|muss|musst|müsst|darf|darfst|dürft|soll|sollst|sollt|möchte|möchtest|möchtet|werde|wirst|wird|werdet)"}
STRANGE_EN = {"i": "is|are|has|does", "he|she|it": "am|are|have|do", "we|they|you": "am|is|has|does"}


def strange(s, o, lang):
    """Варианты с чужим лицом рядом с подлежащим: Ich [bist / bin]."""
    m = re.search(r"\[[^\[\]]*/[^\[\]]*\]", s)
    if not m: return []
    L, R = words(s[:m.start()]), words(s[m.end():]); near = {w.lower() for w in (L[-1:] if not re.search(r"[.!?,:▲■]\s*$", s[:m.start()]) else [])}
    if lang == "de" and not near & {"ich", "du", "er", "es", "man", "wer", "jeder", "wir"} and len(R) and (not L or re.search(r"[.!?:▲■]\s*$", s[:m.start()])): near = {R[0].lower()}
    bad = []
    for subj, forms in (STRANGE if lang == "de" else STRANGE_EN).items():
        if near & set(subj.split("|")): bad += [z for z in o if len(words(z)) == 1 and re.fullmatch(forms, z.strip().lower())]
    return bad


def robot(o):
    """Что нажал бы тот, кто не знает языка: средний по похожести, самый длинный, особняком (или None)."""
    import difflib
    q = lambda a, b: difflib.SequenceMatcher(None, a.lower().split() if " " in a + b else a.lower(), b.lower().split() if " " in a + b else b.lower()).ratio()
    S = [sum(q(a, b) for b in o if b is not a) / max(1, len(o) - 1) for a in o]; k = sorted(range(len(o)), key=lambda i: -S[i])
    L = sorted(range(len(o)), key=lambda i: -len(o[i]))
    return (o[k[0]] if len(o) > 2 and S[k[0]] - S[k[1]] > .06 else None, o[L[0]] if len(o[L[0]]) - len(o[L[1]]) > 3 else None,
            o[k[-1]] if len(o) > 2 and S[k[-2]] - S[k[-1]] > .3 else None)


GRAM = {"1.0", "2.0", "2.1", "2.12", "2.2"}
def options(s): return [[z.strip() for z in q.split("/")] for q in re.findall(r"\[([^\[\]]*/[^\[\]]*)\]", s)]


def blind(files):
    for f in files:
        t = clean(open(f, encoding="utf-8").read()); n = 0
        for num, b, pos in exercises(t):
            if num not in GRAM: continue
            for k, (at, x) in enumerate([z for z in items(b) if 'class="n"' in z[1]], 1):
                for o in options(txt(x)):
                    n += 1; r = [f"{w}: «{z}»" for w, z in zip(("средний", "длинный", "особняком"), robot(o)) if z]
                    print(f"{num} п. {k}: " + " / ".join(o) + ("      🤖 " + ", ".join(r) if r else "      🤖 —"))
        print(f"{f}: вариантов {n}. Ответь, не глядя на страницу, потом сверь с ключами: робот или ты правы больше чем в половине — перепиши эти пункты (REGELN, раздел 1а)")


def exercises(t):
    for m in re.finditer(r'<span class="num">([^<]+)</span>(.*?)(?=<div class="ex[ "]|<div class="(?:sec|lvl|rule|foot|lnav)[ "]|$)', t, re.S):
        yield m.group(1).strip(), m.group(2), m.start()


def items(b): return re.findall(r'<p\b([^>]*)>(.*?)</p>', b, re.S)


def mind(t, X):
    """Часть 3: 🎬 «Три дубля» (fx-takes) и 👂 «Вухо» (fx-ear) — REGELN, раздел 7"""
    for at, b in re.findall(r'<p\b([^>]*\bfx-takes\b[^>]*)>(.*?)</p>', t, re.S):
        K = re.findall(r'<span class="fx-tk"([^>]*)>(.*?)(?=<span class="fx-tk"|$)', b, re.S); v = lambda s, k: html.unescape((re.search(k + r'="([^"]*)"', s) or [0, ""])[1])
        if len(K) != 3: X("3.15", f"пунктов {len(K)}, нужно 3 (30.12: не больше трёх, у каждого свой собеседник)")
        if not re.fullmatch(r"\d+(,\d+){0,2}", v(at, "data-s")): X("3.15", "data-s — секунды каждого пункта: 30,30,30")
        W = []
        for i, (k, s) in enumerate(K, 1):
            w = [z.strip() for z in v(k, "data-w").split("|") if z.strip()]; o = [[y.strip() for y in z.split(";") if y.strip()] for z in v(k, "data-o").split("|")]
            if len(w) != 1: X("3.15", f"пункт {i}: нужен один собеседник, а не {len(w)}")
            W += w[:1]
            if 'class="emo"' not in s: X("3.15", f"пункт {i}: нет эмодзи сцены (span.emo)")
            if len(o[0]) != 4: X("3.15", f"пункт {i}: слов {len(o[0])}, нужно 4")
            if len(o) != 2 or len(o[1]) != 2: X("3.15", f"пункт {i}: дополнительных слов {len(o[1]) if len(o) > 1 else 0}, нужно 2")
            if len(o) > 1 and set(o[0]) & set(o[1]): X("3.15", f"пункт {i}: дополнительное слово повторяет обязательное")
            if any(len(z.split()) > 4 for g in o for z in g): X("3.15", f"пункт {i}: опора длиннее 4 слов — это уже готовая фраза")
        if len(set(W)) != len(W): X("3.15", "собеседники повторяются")
    for at in re.findall(r'<p\b([^>]*\bfx-ear\b[^>]*)>', t):
        q = html.unescape((re.search(r'data-pair="([^"]*)"', at) or [0, ""])[1]); l = (re.search(r'data-tl="(\w+)"', at) or [0, "de"])[1]
        try: ix = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words", "audio", "pairs", "index.json"), encoding="utf-8"))
        except Exception: ix = {}
        if len(q.split("|")) != 2: X("3.0", "«Вухо»: data-pair — два слова через |")
        elif ix.get(l) and q not in ix[l]["p"]: X("3.0", f"пары «{q}» нет в записях; есть: " + ", ".join(ix[l]["p"]))


def story(t, starter, exam, out):
    """3.6–3.9 «История из картинок» (p.fx-story) — REGELN, раздел 10"""
    CY = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґ]")
    for num, b, pos in exercises(t):
        X = lambda s: out.append(("✗", num, s)); W = lambda s: out.append(("⚠", num, s)); m = re.search(r'<p\b([^>]*\bfx-story\b[^>]*)>(.*?)</p>', b, re.S)
        if not m:
            if not exam and num in ("3.6", "3.7", "3.8", "3.9") and "fx-rolle" not in b and 'class="loto"' in b: X("начала фраз и лото текстом: нужна история из картинок — p.fx-story (28.12, REGELN, раздел 10)")
            continue
        K = re.findall(r'<span class="fx-sc"([^>]*)>(.*?)</span>\s*(?=<span class="fx-sc"|$)', m[2] + "\n", re.S)
        if len(K) != 3: X(f"сцен {len(K)}, нужно 3")
        for i, (at, x) in enumerate(K, 1):
            q = txt(re.sub(r'<span class="hint">.*?(?:</span>|$)', "", x, flags=re.S)); st = html.unescape((re.search(r'data-s="([^"]*)"', at) or [0, ""])[1]); g = re.findall(r"\{([^}]*)\}", st)
            if not q.endswith("?"): X(f"сцена {i}: начинается не с вопроса: «{q}»")
            if CY.search(q + st): X(f"сцена {i}: вопрос и рассказ — на изучаемом языке")
            if not 1 <= len(g) <= 3: X(f"сцена {i}: пропусков {len(g)}, нужно 2 (можно 1–3)")
            if not re.search(r"\*[^*]+\*", st): X(f"сцена {i}: нет шаблона *…* — готового сочетания, которое ученик уносит с собой")
            for z in g:
                o = z.split("|")
                if len(o) != 3: X(f"сцена {i}: вариантов {len(o)}, нужно 3")
                if any(re.match(r"\s*[\w]", y) for y in o): X(f"сцена {i}: у каждого варианта в начале эмодзи (без цифр) — он встаёт в картинку: {{{z}}}")
            w = len(re.sub(r"\{[^}]*\}", "x", st).split())
            if w > (13 if starter else 20): W(f"сцена {i}: рассказ длинный ({w} слов)")


def rolle(t, starter, exam, out):
    """Ролевая карточка: разговор по шагам (p.fx-rolle) — REGELN, раздел 9"""
    CY = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґ]"); v = lambda s, k: html.unescape((re.search(k + r'="([^"]*)"', s) or [0, ""])[1]).strip()
    for num, b, pos in exercises(t):
        X = lambda s: out.append(("✗", num, s)); W = lambda s: out.append(("⚠", num, s))
        m = re.search(r'<p\b([^>]*\bfx-rolle\b[^>]*)>(.*?)</p>', b, re.S)
        if not m:
            if not exam and re.search(r"Ролев|Рольов", txt(b)[:90]): X("ролевая карточка не по шагам: вопрос словами и один шаг на экране — p.fx-rolle (REGELN, раздел 9)")
            continue
        K = re.findall(r'<span class="fx-rs"([^>]*)>(.*?)(?=<span class="fx-rs"|$)', m[2], re.S); kinds = [v(k, "data-k") for k, _ in K]
        if CY.search(v(m[1], "data-t") + v(m[1], "data-do") + v(m[1], "data-end")): X("data-t, data-do, data-end — на изучаемом языке (REGELN, раздел 9)")
        if not v(m[1], "data-t") or not v(m[1], "data-do"): X("нет data-t (название) или data-do (что сделать)")
        if {v(k, "data-r") for k, _ in K if v(k, "data-r")} != {"1", "2", "3"}: W("пунктов (data-r) не три")
        if "end" not in kinds: X("нет итога (data-k=end)")
        if kinds.count("ask") < 3: X("вопросов ученику меньше трёх")
        for i, (k, x) in enumerate(K, 1):
            s, q, at = txt(re.sub(r'<span class="au.*?</span>(?:</span>)*', "", x, flags=re.S)), v(k, "data-k"), f"шаг {i}: "; o = [z.strip() for z in v(k, "data-o").split("|") if z.strip()]
            if q not in ("show", "ask", "hear", "quiz", "pick", "write", "end"): X(at + f"вид «{q}» неизвестен"); continue
            if q in ("ask", "pick") and not s:      # 28.12: разговор ведёт собеседник — ученик отвечает на его реплику
                pv = [(kk, xx) for kk, xx in K[:i - 1] if v(kk, "data-k") == "hear"]
                if not pv: X(at + "до ответа ученика никто не говорил: первым говорит собеседник (REGELN, раздел 9)")
                if q == "ask" and (not v(k, "data-h") or not v(k, "data-m")): X(at + "нет data-h или data-m для 💡")
                if q == "pick" and len(o) < 2: X(at + "нет вариантов ответа")
                h_ = [z.strip(" .…?!,").lower() for z in v(k, "data-h").split(";")]
                if q == "ask" and any(z == v(k, "data-m").strip(" .?!").lower() for z in h_): W(at + "начало фразы — это уже весь образец")
                continue
            if q == "ask" and num == "3.2": X(at + f"вопрос на экране («{s}») вместо реплики: что сказать, ученик понимает из слов собеседника (28.12, REGELN, раздел 9)")
            if q in ("quiz", "write") and "hear" in kinds[i:]: X(at + "вопросы о содержании — после всего разговора (28.12, REGELN, раздел 9)")
            if q in ("quiz", "write") and not v(k, "data-src"): X(at + "нет data-src — какую реплику включает 🔊")
            if not s: X(at + "нет текста"); continue
            if CY.search(s + v(k, "data-do") + v(k, "data-o")): X(at + f"«{s}» — всё внутри карточки на изучаемом языке (REGELN, раздел 9)")
            if q == "ask":      # 25.12: вопрос на изучаемом языке не должен быть готовой фразой ученика
                M = {w for w in words(norm(v(k, "data-m"))) if len(w) > 3}; both = M & set(words(norm(s + " " + v(k, "data-do"))))
                if M and len(both) >= max(3, .6 * len(M)): X(at + f"«{s}» — вопрос подсказывает образец ({', '.join(sorted(both))}): спроси о ситуации, а не той же фразой")
            if q in ("show", "ask") and len(s.split()) > 12: W(at + f"{len(s.split())} слов, до 11")
            if q in ("ask", "quiz", "pick") and (not s.endswith("?") or len(words(s)) < 2 or re.search(r"[+→·]", s)): X(at + f"«{s}» — нужен вопрос словами, целым предложением, без «+» и «→»")
            if q == "ask" and (not v(k, "data-m") or not v(k, "data-do")): X(at + "нет data-m (образец) или data-do (что сделать)")
            if q == "ask" and norm(v(k, "data-m")) and norm(v(k, "data-m")) in norm(v(k, "data-h")): X(at + "подсказка — уже готовый ответ")
            if q == "hear" and CY.search(s): X(at + "реплика собеседника — на изучаемом языке")
            if q == "hear" and len(words(s)) > (6 if starter else 18): W(at + f"реплика из {len(words(s))} слов")
            if q == "hear" and i < len(K) and kinds[i] not in (("quiz", "pick", "write") + (("ask",) if num == "3.7" else ())): W(at + "после ответа нет проверки (quiz, write или pick)")
            if q == "quiz" and (len(o) < 3 or not v(k, "data-y").isdigit() or int(v(k, "data-y")) >= len(o)): X(at + "нужно 3 варианта (data-o) и номер верного (data-y)")
            if q == "pick" and len(o) != 2: W(at + "у выбора — 2 варианта")
            if q == "write" and not v(k, "data-a"): X(at + "нет верных ответов (data-a)")
        if any(k == "pick" for k in kinds) and {v(k, "data-on") for k, _ in K if v(k, "data-on")} != {"0", "1"}: X("после выбора нужны обе ветки: data-on=\"0\" и data-on=\"1\"")


CMD = re.compile(r"(?<!\w)(?:нажми|натисни|выбери|вибери|обери|впиши|запиши|скажи (?:по-немецки|німецькою|по-английски|англійською)|klick\w*|drück\w*|click|press|tap)(?!\w)", re.I)
CYR = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґ]")
RULEQ = re.compile(r"\b(?:Die Regel|The rule|Welche[srnm]? (?:kleine )?(?:Wort|Verb|Artikel|Form|Fall|Kasus|Endung|Zeitform|Präposition)|Which (?:little )?(?:word|verb|tense|form|preposition|article|ending))\b", re.I)


def labels(t, out):
    """надписи внутри пунктов — на изучаемом языке, без команд (REGELN, раздел 6): подписи hl-c, вопросы hl-t, сцены, текст перед кнопками и у записи"""
    for num, b, pos in exercises(t):
        for m in re.finditer(r'data-scene="([^"]*)"', b):
            if CYR.search(m.group(1)): out.append(("✗", num, f"сцена на языке ученика: «{html.unescape(m.group(1))}» — напиши на изучаемом"))
        for k, (at, x) in enumerate([z for z in items(b) if 'class="n"' in z[1]], 1):
            q = txt(re.sub(r'<span class="fx-src">.*?</span>|„[^“]*“|“[^”]*”', " ", x, flags=re.S))      # 25.12: правило, вопрос о форме и выводы правила — на языке ученика
            if num == "2.0" and "fx-src" in x and not CYR.search(re.sub(r"\[[^\[\]]*\]", " ", q)): out.append(("✗", num, f"п. {k}: вопрос о правиле — на языке ученика (REGELN, раздел 2, 2.0): «{q[:60].strip()}»")); continue
            if num in ("1.0", "2.0"): continue                                               # 1.0: что нужно сказать — на языке ученика
            if num[:1] == "2" and RULEQ.search(q) and not CYR.search(q): out.append(("✗", num, f"п. {k}: правило и вопрос о форме — на языке ученика: «{RULEQ.search(q).group(0)} …»"))
            if re.search(r"fx-(?:rolle|takes|aim|pre|own|ear)", at) or 'class="fx-tr"' in x or not re.search(r'data-au=|\[[^\[\]]*/[^\[\]]*\]', x): continue
            s = re.sub(r"<i>.*?</i>", " ", x, flags=re.S); s = txt(re.sub(r"«[^»]*»", " ", s)); s = re.sub(r"\[[^\[\]]*/[^\[\]]*\]", " ", s)
            if "data-au=" in x or num in ("1.8", "3.1", "3.3"):      # 30.12: варианты ответа в пунктах с записью — на изучаемом языке, на всех уровнях
                for o in options(q):
                    if any(CYR.search(z) for z in o): out.append(("✗", num, f"п. {k}: варианты на языке ученика: «{' / '.join(o)[:70]}» — напиши на изучаемом (REGELN, раздел 6)"))
            c = CMD.search(s)
            if c: out.append(("✗", num, f"п. {k}: команда «{c.group(0)}» лишняя — это видно по кнопкам и пропуску"))
            elif CYR.search(s): out.append(("✗", num, f"п. {k}: надпись на языке ученика: «{' '.join(re.findall(r'[А-Яа-яЁёІіЇїЄєҐґ’-]+', s))[:60]}» — напиши на изучаемом"))


def cards(t, starter, out):
    """1.9 «Слово про меня»: круги «фразы с пропуском → вопрос» — REGELN, раздел 8"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from fx_layer import steps_check
    for num, b, pos in exercises(t):
        for n, s, z in steps_check(b, starter, num): out.append((s, num, f"п. {n}: {z}"))


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): sys.exit(__doc__)
    level, files, exam, i = "A2", [], False, 0
    while i < len(a):
        if a[i] == "--level": level = a[i + 1]; i += 2; continue
        if a[i] == "--exam": exam = True; i += 1; continue
        if a[i] == "--blind": return blind([z for z in a if z.endswith(".html")])
        files.append(a[i]); i += 1
    starter = level.lower().startswith("st"); lim = 9 if starter or level.upper().startswith("A1") else 13 if level.upper() in ("A2", "B1") else 16
    want = NS if starter else N; bad = warn = 0; source = ""
    for f in files:
        t = clean(open(f, encoding="utf-8").read()); out = []
        lang = "en" if len(re.findall(r"\b(?:the|is|are|you)\b", txt(t))) > len(re.findall(r"\b(?:der|die|das|ist|und)\b", txt(t))) else "de"
        rule = t.find('<div class="rule')
        mind(t, lambda n, s: out.append(("✗", n, s))); rolle(t, starter, exam, out); story(t, starter, exam, out); cards(t, starter, out); labels(t, out)
        if re.search(r"part3[^/]*$", f):      # Часть 3: только новые виды — остальное смотрит прогон урока
            print(f"{f}: " + ("чисто" if not out else "")); [print(f"  {s} {n}: {m}") for s, n, m in out]; bad += len(out); continue
        for num, b, pos in exercises(t):
            def X(s, num=num): out.append(("✗", num, s))
            def W(s, num=num): out.append(("⚠", num, s))
            P = [(at, x) for at, x in items(b) if 'class="n"' in x]
            if num in ("1.3", "1.2", "П", "1.9", "1.1", "1.4", "1.5"): source += " " + txt(b)
            if num in want and P and not exam and len(P) != want[num]: W(f"пунктов {len(P)}, по правилам {want[num]}")
            if num == "1.0" and "fx-aim" in b and not exam: X("фразы с самооценкой: с 28.12 это тест — целые предложения в трёх вариантах (REGELN, раздел 5)")
            if num == "1.0" and "fx-aim" not in b:                                       # 28.12: тест по новой теме
                import difflib
                for k, (at, x) in enumerate(P, 1):
                    o = (options(txt(x)) or [[]])[0]; w = [[y.lower() for y in words(z)] for z in o]
                    if len(o) != 3: X(f"п. {k}: вариантов {len(o)}, нужно 3"); continue
                    if not CYR.search(re.sub(r"\[[^\[\]]*\]", " ", txt(x))): X(f"п. {k}: не сказано на языке ученика, что нужно сказать")
                    if CYR.search(" ".join(o)): X(f"п. {k}: в вариантах — язык ученика")
                    if len({tuple(z) for z in w}) < 3: X(f"п. {k}: варианты отличаются только знаком или большой буквой — сайт засчитает оба")
                    if min(map(len, w)) < (2 if starter else 3) or any(not re.search(r"[.?!]$", z) for z in o): X(f"п. {k}: варианты — целые предложения, с точкой, «?» или «!»")
                    if len({z[-1] for z in o}) > 1: X(f"п. {k}: разные знаки в конце выдают ответ")
                    if max(map(len, o)) - min(map(len, o)) > 9: W(f"п. {k}: варианты разной длины: {[len(z) for z in o]} знаков")
                    sure, maybe = fakes(o, lang)
                    if sure: X(f"п. {k}: выдуманная форма — {', '.join(sure)}: ответ виден сразу")
                    elif maybe: W(f"п. {k}: есть ли такое слово: {', '.join(maybe)}?")
                    if min(difflib.SequenceMatcher(None, w[i], w[j]).ratio() for i, j in ((0, 1), (0, 2), (1, 2))) < .4: W(f"п. {k}: варианты слишком разные — лишний отбросят, не думая: отличие в одном-двух местах")
            chat = "fx-msg" in b or "fx-mail" in b
            asm = bool(re.search(r"(?: / [^<]*){2,}<br[^>]*><span class=\"gap l", b)); pair = 'class="match"' in b      # вид — по разметке: у курсов номера разные
            tale = (num in ({"1.5", "2.1"} if exam else STORY) and num != "1.6" or num == "1.6" and "fx-mail" not in b and "fx-odd" not in b and not exam or asm or 'class="slot"' in b) and not pair
            if tale and P and "data-scene=" not in b and not chat: X("нет истории: добавь data-scene (кто, где, что случилось) и свяжи пункты")
            if chat and P and "data-scene=" not in b: X("чат или письмо без сцены: в круге видна одна реплика — добавь data-scene (кто, где, что случилось)")
            if re.search(r"Слово в нов", b) and P and not chat: X("отдельные фразы, а не разговор: нужны реплики p.fx-msg одного-двух героев (REGELN, раздел 2)")
            m = re.search(r'data-scene="([^"]*)"', b)
            if m and len(html.unescape(m.group(1))) > 52: W(f"сцена длинная ({len(html.unescape(m.group(1)))} знаков, до 45)")
            if num in ("2.0", "2.1", "2.12") and P:                                       # варианты ответа (REGELN, раздел 1а)
                Q = [(k, txt(re.sub(r'<span class="fx-src">.*?</span>', " ", x, flags=re.S)), at) for k, (at, x) in enumerate(P, 1)]
                O = [(k, s, o) for k, s, at in Q for o in options(s)[:1]]; two = [k for k, s, o in O if len(o) == 2]
                same = len({frozenset(z.lower() for z in o) for k, s, o in O}) == 1
                letter = num == "2.1" and same and len(two) == len(O) > 3                 # «Письмо с одной парой»: одни и те же две формы во всём тексте
                if len(O) > 2 and not letter and len(two) > (0 if num == "2.0" else 1 if starter else 2): X(f"два варианта в {len(two)} из {len(O)} пунктов — угадать слишком легко: дай 3–4 настоящих варианта (REGELN, раздел 1а)")
                if num == "2.1" and same and len(O) > 2 and not letter: W("во всех пунктах один набор — хорошо, если каждая форма верна хотя бы раз; сверь с ключом")
                if letter: W("«Письмо с одной парой»: каждая форма верна не меньше двух раз и подряд — не больше двух; сверь с ключом")
                if num == "2.1" and len(O) > 2 and not letter and sum("▲" in s or "fx-msg" in at for k, s, at in Q) < len(P) / 2: W("меньше половины пунктов — реплика и ответ («■ … ▲ …»): решать должен контекст")
                for k, s, o in O:
                    sure, maybe = fakes(o, lang)
                    if sure: X(f"п. {k}: выдуманная форма среди вариантов — {', '.join(sure)}: ответ виден сразу; пусть ученик впишет её в 2.3 или 2.8")
                    elif maybe: W(f"п. {k}: есть ли такое слово: {', '.join(maybe)}? Выдуманных форм среди вариантов быть не должно")
                    if num != "2.0":
                        st = strange(s, o, lang)
                        if st: X(f"п. {k}: чужое лицо рядом с подлежащим — {', '.join(st)}: ответ виден без знания смысла. Варианты — целые пары (wir sind / ich bin / ihr seid) или подлежащее подальше")
                        odd = robot(o)[2]
                        if odd: W(f"п. {k}: «{odd}» не похож на остальные варианты — не отбросят ли его (или не выберут ли) сразу?")
            for k, (at, x) in enumerate(P, 1):
                s = txt(x); q = re.search(r"\[([^\[\]]*/[^\[\]]*)\]", s)
                if q and num in ("2.0", "2.1", "1.6"):
                    o = [z.strip() for z in q.group(1).split("/")]
                    L = [len(z) for z in o]
                    if num == "2.1" and max(L) > 2.6 * max(1, min(L)) and max(L) - min(L) > 6: W(f"п. {k}: варианты разной длины — {o}")
                    if len(set(z.lower() for z in o)) < len(o): X(f"п. {k}: варианты повторяются")
                    src = re.search(r'class="fx-src">(.*?)</span>', x, re.S)
                    if num == "2.0" and src:
                        line = norm(txt(src.group(1)))
                        for z in o:
                            if norm(z) not in line: X(f"п. {k}: варианта «{z}» нет в строке из Текста — маркер его не покажет")
                        if source:
                            pat = [re.escape(w) for w in line.split()]; S = norm(source).split(); L2 = line.split(); ok = False
                            for j in range(len(S) - len(L2) + 1):
                                if all(S[j + d] in (L2[d], "___") for d in range(len(L2))): ok = True; break
                            if not ok: X(f"п. {k}: этой строки нет в Тексте 1.3 / Части 1 дословно")
                if asm:
                    body = re.split(r"<br", x)[0]; parts = [z.strip() for z in txt(body).split(" / ") if z.strip()]
                    if len(parts) < 3: continue
                    if any(re.search(r"[.!,]$", z) for z in parts): X(f"п. {k}: знак препинания у части выдаёт место")
                    if len(parts) > (9 if level[:1] in "BC" else 7): W(f"п. {k}: частей {len(parts)} — много")
                    continue
                if (tale or num == "2.0") and not chat:
                    s = txt(re.sub(r'<span class="fx-src">.*?</span>', " ", x, flags=re.S))      # цитата из Текста в длину пункта не входит
                    for rep in re.split(r"[■▲●]", s):
                        n = len(words(re.sub(r"\[[^\]]*\]", "x", rep)))
                        if n > lim + 3: W(f"п. {k}: длинный ({n} слов, до {lim})")
                if num == "2.4" and not exam and "class=\"slot\"" not in x: W(f"п. {k}: нет мест ①②③")
            for at, x in P:                                                              # «Скажи иначе» (правка №20)
                r = re.search(r'data-re="([^"]*)"', at)
                for v in (r.group(1).split("|") if r else []):
                    cue, _, sent = html.unescape(v).partition(":")
                    if len(words(sent)) < 3: X(f"data-re «{cue.strip()}»: нет готового предложения после двоеточия")
                    elif words(cue) and words(cue)[0].lower() not in [w.lower() for w in words(sent)]: X(f"data-re: слова «{cue.strip()}» нет в образце «{sent.strip()}»")
                    if not asm: X("data-re стоит не у «Собери предложение» — кнопка не появится")
            if num == "2.5" and P and not exam and not starter and "data-re=" not in b: W("нет «Скажи иначе»: у двух последних пунктов — data-re (REGELN, раздел 5)")
            if num == "2.0" and not exam:
                if "fx-src" not in b: X("нет строк из Текста: 2.0 — «Найди в тексте» (REGELN, раздел 2)")
                if rule >= 0 and pos > rule: X("2.0 стоит после 📌, а должно быть до: сначала находка, потом таблица")
            if pair:
                E = [txt(x) for x in re.findall(r'<div><span class="n">[a-l]\.</span>(.*?)</div>', b, re.S)]
                G = len(re.findall(r'<div><span class="n">\d+\.</span>', b))
                if E:
                    qn = [e for e in E if e.endswith("?")]
                    if len(qn) == 1: X(f"конец с «?» один — ответ виден по знаку: «{qn[0]}»")
                    sh = [shape(e, lang) for e in E]
                    one = [e for e, z in zip(E, sh) if sh.count(z) == 1]
                    if one and len(set(sh)) > 1: W("другая форма, чем у остальных концов, — не видно ли ответ без смысла: " + "; ".join(f"«{e}»" for e in one[:4]))
                    ln = sorted(len(e) for e in E); med = ln[len(ln) // 2]
                    if ln[-1] > 2.3 * med and ln[-1] - med > 14: W(f"один конец намного длиннее остальных: «{max(E, key=len)}»")
                    if num == "2.6" and not exam and G != want["2.6"]: W(f"начал {G}, по правилам {want['2.6']}")
                    if num == "2.6" and not exam and G == len(E): W("нет лишнего конца-близнеца (тот же смысл, неверная форма)")
        if not exam and rule >= 0 and '"num">2.0<' not in t: out.append(("⚠", "📌", "нет 2.0 «Найди в тексте»"))
        if not exam and datetime.date.today() >= datetime.date(2026, 12, 26) and re.search(r"part1", f) and '"num">1.0<' not in t: out.append(("⚠", "1.0", "нет теста по новой теме (REGELN, раздел 5)"))
        print(f"{f}: " + ("чисто" if not out else ""))
        for s, n, m in out: print(f"  {s} {n}: {m}"); bad += s == "✗"; warn += s == "⚠"
    print(f"Итого: ✗ {bad} · ⚠ {warn}"); sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
