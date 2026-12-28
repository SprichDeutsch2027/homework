#!/usr/bin/env python3
"""Ответы упражнений урока для онлайн-проверки на сайте (3.12) — check.json рядом с частями урока.

  python3 tools/lesson_check.py keys1.md keys2.md --out lessons/<адрес>/check.json [--part1 part1.html --part2 part2.html] [--plan plan.md] [--slug <адрес>]

Что делает: разбирает «Ключи 1» и «Ключи 2» по упражнениям (▶ **N … — ключ**): ответы пунктов, варианты «(также: …)», пояснения
(« — …», «Ловушка: …», «⬆ …»), строку «Грани:» и пометки грамматики спирали «[G17 · …]» → темы раздела «Грамматика» сайта.
Упражнения с образцами («образцы», «опорные фразы», «ключа нет», «Вопросы преподавателя») — «открытые»: ученик пишет, потом сравнивает с образцом.
Если даны part1/part2 — сверяет число пунктов с числом пунктов на странице и печатает расхождения.
Ответы в файле не лежат открытым текстом: JSON шифруется XOR (поток xorshift от адреса урока) + base64 (как ответы в тестах ДЗ) — от подглядывания,
не от взлома. Сайт (site.js): грамматика заданий — всем; ответы, пояснения и образцы — вошедшему ученику после сданной домашки урока. Ключи целиком (образцы, комментарии преподавателю) на сайт не идут.
Вызывается из tools/lesson_publish.py (keys1.md / keys2.md рядом с --part1 или в текущей папке).
05.12: «Тренировка правил» (упражнения 5.x, keys3.md/keys4.md) — как грамматика 2.x; «Словарь коллажа» из keys1.md → поле col
(слово, немецкий/английский пример, перевод примера): на сайте клик по клетке коллажа показывает пример (перевод — после домашки)."""
import argparse, base64, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# G-коды каталога промта (German 2.9 / 10 Stufen) → id темы раздела «Грамматика» сайта (как в навыке homework-test-builder)
GMAP = {"G01": "praesens", "G02": "trennbar", "G03": "modal", "G04": "imperativ", "G05": "perfekt", "G06": "war_hatte", "G07": "reflexiv",
        "G08": "verb_praep", "G09": "futur", "G10": "konj2", "G11": "passiv", "G12": "zu_inf", "G13": "plusquam", "G14": "artikel",
        "G15": "akkusativ", "G16": "dativ", "G17": "plural", "G18": "genitiv", "G19": "n_dekl", "G20": "pronomen", "G21": "possessiv",
        "G23": "fragen", "G24": "adj_ein", "G25": "komparativ", "G27": "dativ", "G28": "wechselpraep", "G29": "zeit", "G31": "konnektoren",
        "G32": "weil", "G33": "wenn_als", "G34": "zu_inf", "G35": "relativ", "G36": "zweiteilig"}
# по словам — если кода нет (английские уроки, строка «Грани:»); порядок важен: сначала частное
KW = {"de": [(r"futur|werden \+|слово времени", "futur"), (r"perfekt|haben und sein|haben і sein|haben и sein", "perfekt"), (r"präteritum|praeteritum", "praeteritum"),
             (r"plusquam|nachdem", "plusquam"), (r"konjunktiv ii|würde|hätte|wäre", "konj2"), (r"passiv", "passiv"), (r"\bzu\b.*инфинит|um … zu|um \.\.\. zu|zu \+ inf", "zu_inf"),
             (r"relativ|относительн|відносн", "relativ"), (r"\bweil\b|\bdass\b|\bob\b|придаточн|підрядн", "weil"), (r"\bwenn\b|\bals\b", "wenn_als"),
             (r"trennbar|отделяем|відокремлюв", "trennbar"), (r"modal|können|müssen|dürfen|модальн", "modal"), (r"imperativ|повелит|наказов", "imperativ"),
             (r"reflexiv|\bsich\b|возвратн|зворотн", "reflexiv"), (r"dativ", "dativ"), (r"akkusativ", "akkusativ"), (r"genitiv", "genitiv"),
             (r"n-deklination|n-dekl", "n_dekl"), (r"komparativ|superlativ|сравнит|порівн", "komparativ"), (r"wechselpräp|wohin|wo\?", "wechselpraep"),
             (r"possessiv|притяжат|присвійн", "possessiv"), (r"plural|множеств|множин", "plural"), (r"verneinung|negation|nicht|kein|отрицан|заперечен", "negation"),
             (r"präsens|praesens|спряжен|дієвідмін", "praesens"), (r"artikel|артикл", "artikel"), (r"am \+|um \+|\bum\b.*\bam\b|время|час", "zeit")],
      "en": [(r"\bcan\b|can't", "can"), (r"there is|there are", "thereis"), (r"present perfect continuous", "ppc"), (r"present perfect", "presperf"),
             (r"past continuous", "pastcont"), (r"irregular|went|saw", "pastirr"), (r"past simple|\bdid\b|-ed", "past"), (r"going to|\bwill\b", "future"),
             (r"continuous|-ing|am / is / are \+", "continuous"), (r"present simple|\bdoes\b|-s у глагол", "presentsimple"), (r"\bdo\b|\bdoes\b", "do"),
             (r"to be|\bam\b|\bis\b|\bare\b", "tobe"), (r"compar|-er|most", "compare"), (r"some|any|much|many", "quant"), (r"always|never|usually|often", "freq"),
             (r"in / on / under|next to|место|місце", "place"), (r"at / on / in|время|час", "time"), (r"артикл|\ba / an\b|\bthe\b", "articles"),
             (r"множеств|множин|plural", "plurals"), (r"'s|possess|притяжат|присвійн", "possess"), (r"pronoun|местоимен|займенник|\bme\b|\bhim\b", "pronouns"),
             (r"must|have to|should", "obligation"), (r"passive|пассив|пасив", "passive"), (r"who / which|relative", "relative")]}
OPEN = re.compile(r"образ|опорн|ключа нет|ключа немає|зразк|вопросы преподавателя|питання викладача|ключа немає", re.I)
CYR = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґ]")


def gram_all(tl):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "words", "data", "gram", tl + ".json")
    try: return {t["id"]: t for t in json.load(open(p, encoding="utf-8"))}
    except Exception: return {}


def gram_ids(tl):
    return set(gram_all(tl))


def kw_gram(text, tl, ok):
    out = []
    for rx, gid in KW.get(tl, []):
        if gid in ok and gid not in out and re.search(rx, text, re.I): out.append(gid)
    return out


def _noart(x):
    return re.sub(r"^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|a|an|the)\s+", "", x.strip().lower()).strip()


DICTW = {"sich", "to", "sein", "haben", "werden", "your", "one's", "someone", "somebody", "sb", "jemanden", "jemandem", "etwas", "etw"}


def _dictform(v, a):
    """22.12: v — словарная форма ответа a («stay the night» ← «stayed the night», «weit weg wohnen» ← «wohnt weit weg», «backen» ← «gebacken»,
    «sich umziehen» ← «zieht … um», «Lust haben auf» ← «Lust»): такой вариант в пропуске «в нужной форме» — ошибка, в ключ не идёт"""
    W = lambda x: re.sub(r"[.,!?;:]|…|\.\.\.", " ", x.lower()).split()
    vw, aw = W(v), W(a)
    if not vw or vw == aw: return False
    if (re.search(r"[.?!]$", v.strip()) or re.search(r"[.?!]$", a.strip())) and min(len(vw), len(aw)) >= 5: return False   # целые предложения — равноправны
    if aw[0] in ("der", "die", "das", "the", "a", "an") and vw[0] != aw[0]: return False       # без артикля («ökologischer Fußabdruck») — как _noart
    g = lambda x: x[2:] if x.startswith("ge") and len(x) > 5 else x
    def pre(x, y):
        for x_, y_ in ((x, y), (g(x), g(y))):
            n = max(3, min(len(x_), len(y_)) - 3)
            if len(x_) >= 3 and len(y_) >= 3 and x_[:n] == y_[:n]: return True
        return False
    def same(w, Z):                               # другая форма слова из Z, в том числе с приставкой из Z (umziehen ← zieht … um)
        return any(pre(w, z) or any(w.startswith(p) and len(p) >= 2 and pre(w[len(p):], z) for p in Z if p != z) for z in Z)
    vo, ao = [w for w in vw if w not in aw], [w for w in aw if w not in vw]
    if vo and all(w in DICTW or same(w, ao) for w in vo): return True
    # «sich gut verstehen» ← «verstehen», «Lust haben auf» ← «Lust»: словарная пометка (sich, to, haben, sein) + всё из ответа
    if any(w in DICTW - {"your", "one's"} and w not in aw for w in vw) and all(w in vw or same(w, vw) or any(x.startswith(w) for x in vw) for w in aw): return True
    return False


def split_item(t):
    """строка ключа → ответ, варианты, пояснение, тема спирали"""
    t = t.replace("°", "").strip(); g = ""
    m = re.match(r"\[([GES]\d\d)\s*·\s*([^\]]*)\]\s*", t)          # 16.12: и метки спирали Starter [S01 · …] (раньше ключ становился «[S01 · er»)
    if m: g = m.group(1) + "|" + m.group(2); t = t[m.end():]
    # «+R am/um Am Sonntag …»: метка повторения перед ответом. 16.12: снимаем только «+R» и метку из строчных слов через «/»;
    # прежнее правило резало ответ до первого слова с заглавной («+R Kommst du nach dem Training …» → «Training …»), и верный ответ не засчитывался
    t = re.sub(r"^\+R\s+(?:[a-zäöüß']+(?:\s*/\s*[a-zäöüß']+)+\s+)?", "", t)
    alt = []
    for m in re.finditer(r"\((?:также|також|ещё|ще|или|або)\s*:?\s*([^)]*)\)", t, re.I):
        alt += [a.strip(" .") for a in re.split(r"\s+/\s+|;\s*", m.group(1)) if a.strip() and "…" not in a and "..." not in a and not CYR.search(a)]
    cut = len(t)
    for rx in (r"\s+⬆", r"\s+\(", r"\s+(?:Ловушка|Пастка)\b", r"\s+—\s+", r"\s+\+R\b"):
        m = re.search(rx, t, re.I)
        if m and m.start() < cut: cut = m.start()
    main, rest = t[:cut].strip(), t[cut:].strip(" —")
    note = ""
    if rest:
        note = re.sub(r"\((?:также|також)[^)]*\)", "", rest).strip(" .—")
        note = re.sub(r"^\((.*)\)$", r"\1", note).strip()
        note = re.sub(r"^\+R\s*", "↺ ", note)
        if not CYR.search(note): note = ""
    vs = [v.strip() for v in re.split(r"\s+/\s+", main) if v.strip()]
    a = vs[0] if vs else main
    # 16.12: «What is / What's the email about?», «Könnten Sie / Könntest du … reservieren?» — первый вариант лишь начало фразы: ответ — полный вариант (раньше ключ был «What is»)
    # 17.12: только если длинный вариант — целая фраза (кончается на . ? !). Иначе «форма / словарная форма» из ключа («kümmert / sich kümmern um»,
    # «zuständig / zuständig sein für») давала ответом словарную форму из 3 слов, и в пропуске засчитывалось слово рамки как есть (de87_U10, de91_U13 1.5)
    if len(vs) > 1 and len(a.split()) < 3 and not re.search(r"[.?!]$", a):
        lv = max(vs, key=lambda v: len(v.split()))
        if len(lv.split()) >= 3 and re.search(r"[.?!]$", lv): a = lv
    # «Vorfreude / die Vorfreude» — оба (разница только в артикле); «abgestimmt / abstimmen», «freundliche / freundlich», «eggs / egg» — только первое:
    # 17.12: раньше вариантом шла и словарная форма, если она — начало ответа («freundlich» в «eine sehr ___ Ärztin», «egg» вместо «eggs»)
    alt = [v for v in vs if v != a and _noart(v) == _noart(a)] + alt
    # целые предложения через « / » — равноправные варианты. 22.12 (сбои 21.12, en29_U14 1.3: «stayed the night / stay the night» — засчитывалось «stay the night»):
    # словарная форма выражения (stay the night, einen Termin vereinbaren, in Rente sein, sich kümmern um) — не ответ, если пропуск «в нужной форме»
    if len(vs) > 1 and len(a.split()) >= 3: alt = [v for v in vs if v != a and not _dictform(v, a)] + alt
    if len(a.split()) >= 3: alt = [x for x in alt if len(x.split()) >= .6 * len(a.split())]   # «also», «darum» — обрывки, не ответ
    return {k: v for k, v in (("a", a), ("alt", list(dict.fromkeys(x for x in alt if x and x != a))), ("n", note[:220]), ("g", g)) if v}


def parse_keys(texts):
    ex, cur, sec_open = {}, None, False
    for text in texts:
        for line in text.splitlines():
            s = line.strip()
            m = re.match(r"▶\s*\*\*\s*(\d+(?:\.\d+)?)\s+(.*?)\*\*(.*)$", s)
            if m:
                num, title, tail = m.group(1), re.sub(r"\s+—\s+(ключ|ключі)\s*$", "", m.group(2)).strip(), m.group(3)
                cur = ex[num] = {"title": title, "open": bool(OPEN.search(tail)) or sec_open or num.startswith("0."), "items": [], "fac": "", "text": [], "match": None, "see": "Словар" in tail or "Словник" in tail, "q": False}
                continue
            if re.match(r"▶\s*\*\*\s*П\b", s): cur = None; continue            # 28.12: «П» без номера — его предложения раньше приписывались к 1.0
            if s.startswith("**"):                                   # раздел ключей: разминка, «слова в речи», говорение — ответы свободные (образцы)
                sec_open = bool(re.search(r"Разминк|Розминк|в речи|в мовленні|Говорени|Говоріння|Speaking", s)); cur = None; continue
            if not cur: continue
            if not s: continue
            if re.match(r"(Грани|Грані)\s*:", s): cur["fac"] = re.sub(r"^(Грани|Грані)\s*:\s*", "", s); continue
            if OPEN.search(s) and not cur["items"] and not re.match(r"\d+[.)]", s): cur["open"] = True
            if re.match(r"(Вопросы преподавателя|Питання викладача)", s): cur["q"] = True; continue
            mm = re.fullmatch(r"((?:\d+\s*[a-hа-з])(?:\s*,\s*\d+\s*[a-hа-з])+)\.?", s)
            if mm: cur["match"] = {int(x): y for x, y in re.findall(r"(\d+)\s*([a-hа-з])", s)}; continue
            mi = re.match(r"(\d+)[.)]\s+(.+)", s)
            if mi: cur["items"].append((int(mi.group(1)), mi.group(2))); continue
            if s.startswith("(") or re.match(r"(Пояснения|Пояснення|Слова второго|Слово второго|Слова другого|Слово другого)", s): continue
            cur["text"].append(s)
    return ex


def collage(texts):
    """«Словарь коллажа» (markdown-таблица в «Ключах 1») → [{w, x, xt}] в порядке миниатюр; колонки — по заголовку таблицы."""
    for text in texts:
        on, out, ix = False, [], None
        for line in text.splitlines():
            s = line.strip()
            if re.search(r"Словар\w* колл?аж|Словник колаж|Collage (dictionary|glossary)", s, re.I) and not s.startswith("|"): on = True; out = []; ix = None; continue
            if not on: continue
            if not s.startswith("|"):
                if out or ix: break
                continue
            c = [x.strip().replace("°", "").replace("**", "") for x in s.strip().strip("|").split("|")]
            if all(set(x) <= set("-: ") for x in c): continue
            if ix is None:                                   # строка заголовка: где слово, пример и перевод примера
                low = [x.lower() for x in c]
                ex = next((k for k, x in enumerate(low) if re.match(r"(пример|приклад|example)\b", x) and not re.search(r"перев|transl", x)), 2)
                xt = next((k for k, x in enumerate(low) if re.search(r"перевод пример|переклад приклад|example transl|translation of", x)), ex + 1)
                ix = (0, ex, xt); continue
            g = lambda k: c[k] if k < len(c) else ""
            out.append({k: v for k, v in (("w", g(ix[0])), ("x", g(ix[1])), ("xt", g(ix[2]))) if v})
        if out: return out[:20]
    return []


def page_items(html):
    """номер упражнения → число пунктов на странице (для сверки)"""
    out = {}
    for m in re.finditer(r'<span class="num">([\d.]+)</span>(.*?)(?=<span class="num">|<div class="foot|$)', html, re.S):
        body = m.group(2)
        n = len(set(re.findall(r'<span class="n">(\d+)\.</span>', body))) or len(set(re.findall(r'<span class="sn">\((\d+)\)</span>', body))) or body.count('class="cb"')
        out[m.group(1)] = n
    return out


def build(keys, tl="de", plan="", pages=()):
    ok = gram_ids(tl); K = parse_keys(keys)
    codes = re.findall(r"(?:ключев\w*|Грамматика урока|Граматика уроку|key_grammar)[^G\n]{0,12}(G\d\d)", plan) or re.findall(r"^\s*(G\d\d)\b", plan, re.M)
    kg = list(dict.fromkeys(GMAP[g] for g in codes if GMAP.get(g) in ok))[:2]
    res, warn = {}, []
    pi = {}
    for h in pages: pi.update(page_items(h))
    for num, e in K.items():
        if e["see"] or num == "1.1": continue   # 22.12: не startswith — иначе 1.10 и 1.11 выпадали из ключа
        o = {"t": e["title"]}
        if e["match"]: o["m"] = "match"; o["a"] = [{"a": e["match"][k]} for k in sorted(e["match"])]
        elif e["q"]: o["m"] = "open"; o["a"] = []                                  # вопросы преподавателю — образца нет, ученик просто пишет
        elif e["open"]: o["m"] = "open"; o["a"] = [{"a": t.replace("°", "")} for _, t in e["items"]] or ([{"a": re.sub(r"^(Ключа нет|Ключа немає)\.\s*(Образцы|Зразки)\s*:\s*", "", " ".join(e["text"])).replace("°", "")}] if e["text"] else [])
        elif e["items"]: o["m"] = "items"; o["a"] = [split_item(t) for _, t in e["items"]]
        elif e["text"]: o["m"] = "text"; o["a"] = [{"a": " ".join(e["text"])}]
        else: continue
        if e["fac"]: o["fac"] = e["fac"]
        gr = []
        for it in o["a"]:
            g = it.pop("g", "")
            if g:
                code, label = g.split("|", 1); gid = GMAP.get(code) if code in GMAP and GMAP[code] in ok else (kw_gram(label, tl, ok) or [None])[0]
                if gid: it["g"] = gid; gr.append(gid)
                it["gl"] = label
        if (num.startswith("2.") or num.startswith("5.")) and not gr: gr = kg or kw_gram(e["fac"] + " " + e["title"], tl, ok)[:1]
        elif num.startswith("3.") and kg: gr = kg[:1]
        if gr: o["gram"] = list(dict.fromkeys(gr))
        res[num] = o
        if num in pi and o["m"] in ("items", "match") and pi[num] and len(o["a"]) != pi[num]:
            warn.append(f"{num}: в ключе {len(o['a'])} пунктов, на странице {pi[num]}")
    import key_variants                            # 17.12: метки «weil:», «+R:» перед ответом снимаются, варианты с «…» достраиваются
    key_variants.fix({"ex": res})
    for r in bank_warn(res, pages): warn.append(r)
    for r in bank_miss(res, pages, tl): warn.append(r)
    G, used = gram_all(tl), []                     # темы Грамматики сайта, что встречаются в уроке: название, уровень, грани (для панели сбоку)
    for o in res.values():
        for g in o.get("gram", []) + [i.get("g") for i in o["a"] if i.get("g")]:
            if g not in used: used.append(g)
    meta = {g: {"t": G[g].get("t", ""), "ru": G[g].get("ru", ""), "uk": G[g].get("uk", ""), "lv": G[g].get("lv", ""),
                "f": [f[:3] for f in (G[g].get("facets") or [])][:6]} for g in used if g in G}
    col = collage(keys)
    out = dict({"v": 1, "tl": tl, "kg": kg, "ex": res, "G": meta}, **({"col": col} if col else {}))
    # 16.12: сопоставления (div.match) — пары «номер → буква»: без них в видеоуроке пары не делятся на страницы, у двоих разные страницы, дальше не листается
    try:
        import match_keys
        for r in match_keys.fix_obj(out, pages): warn.append(r)
        for r in match_keys.bricks_check(out, pages): warn.append(r)
    except Exception as e: warn.append(f"проверка пар: {e}")
    return out, warn


def bank_warn(res, pages):
    """17.12: ответ пропуска — выражение из рамки как есть («sich kümmern um»), а часть его слов уже стоит в предложении
    («Meine Nachbarin ___ sich im Hotel um die Gäste») — значит, в ключе словарная форма вместо нужной («kümmert»)."""
    import html as H
    out, body = [], "".join(pages)
    for num, o in res.items():
        m = re.search(r'<span class="num">' + re.escape(num) + r'</span>(.*?)(?=<span class="num">|$)', body, re.S)
        if not m or o.get("m") != "items": continue
        b = re.search(r'class="box bank"><p>(.*?)</p>', m.group(1), re.S)
        if not b: continue
        bank = {H.unescape(re.sub("<[^>]+>", "", x)).strip() for x in b.group(1).split(" · ")}
        its = dict((int(n), H.unescape(re.sub("<[^>]+>", " ", t))) for n, t in re.findall(r'<span class="n">(\d+)\.</span>(.*?)</p>', m.group(1), re.S))
        for i, it in enumerate(o["a"]):
            a = it.get("a", ""); w = _noart(a).split()
            if a in bank and len(w) >= 2 and any(x in its.get(i + 1, "").lower().split() for x in w):
                out.append(f"{num}.{i + 1}: в ключе словарная форма «{a}», а часть её уже стоит в предложении — нужна форма для пропуска")
    return out


_LEM = {}
def _lemma_db(tl):
    """словарь «Чтива» (words/data/read/<язык>.json): форма → лемма; F[форма] — номер строки L (L[i][0] — лемма)"""
    if tl not in _LEM:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "words", "data", "read", f"{tl}.json")
        try: d = json.load(open(f, encoding="utf-8")); _LEM[tl] = (d["F"], d["L"])
        except Exception: _LEM[tl] = ({}, [])
    return _LEM[tl]


def _fold(w):
    return w.lower().replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "ss").replace("’", "'")


def _lems(w, tl):
    F, L = _lemma_db(tl); out = {_fold(w)}
    for v in (w, w.lower(), w[:1].upper() + w[1:]):
        i = F.get(v)
        if isinstance(i, int) and 0 <= i < len(L): out.add(_fold(L[i][0]))
    return out


def _lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1): c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (x != y)))
        p = c
    return p[-1]


def _same(a, b, tl):
    """одно слово рамки → форма в ответе: та же лемма или общая основа (≥ 4 букв; у коротких — целиком);
    причастие с ge- (gebissen ← beißen, angestellt ← anstellen) — без ge- и с разницей до 2 букв"""
    A, B = _lems(a, tl), _lems(b, tl)
    if A & B: return True
    if tl == "de":
        A2 = set()
        for x in A:
            if x.startswith("ge") and len(x) > 5: A2.add(x[2:])
            k = x.find("ge", 2)
            if 2 <= k <= 5 and len(x) - k > 4: A2.add(x[:k] + x[k + 2:])
        A |= A2
    if any(len(x) >= 6 and len(y) >= 6 and _lev(x, y) <= 2 for x in A for y in B): return True
    if any(len(x) >= 4 and len(y) > len(x) + 1 and y.endswith(x) for x in A for y in B): return True      # отделяемая приставка в предложении: «Wir ___ zusammen» → leben (zusammenleben)
    for x in A:
        for y in B:
            n = min(len(x), len(y), 4)
            if len(x) >= 3 and len(y) >= 3 and x[:n] == y[:n] and (n >= 4 or x == y): return True
    return False


ART_W = {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer", "eines", "the", "a", "an", "to", "sich", "etw.", "jdn.", "jdm.", "sb", "sth"}


def bank_miss(res, pages, tl="de"):
    """18.12 (скриншот преподавателя, de10_U7 1.5 п.5): ответ пропуска не из рамки — «Im Park ___ die Sonne» → scheint, а в рамке вместо scheinen стоит
    die Sonne. Ученик не может ответить; в видеоуроке слово рамки уходит не туда, и дальше не хватает нужных слов. Ответ должен быть формой слова рамки."""
    import html as H
    out, body = [], "".join(pages)
    for num, o in res.items():
        m = re.search(r'<span class="num">' + re.escape(num) + r'</span>(.*?)(?=<span class="num">|$)', body, re.S)
        if not m or o.get("m") != "items": continue
        b = re.search(r'class="box bank"><p>(.*?)</p>', m.group(1), re.S)
        if not b: continue
        bank = [H.unescape(re.sub("<[^>]+>", "", x)).strip() for x in b.group(1).split(" · ") if x.strip()]
        bw = [[w for w in re.findall(r"[\wÄÖÜäöüß'’-]+", x) if w.lower() not in ART_W] for x in bank]
        for i, it in enumerate(o["a"]):
            a = it.get("a", "")
            if not a or re.search(r"[.?!]$", a) and len(a.split()) > 4: continue          # целое предложение — не слово из рамки
            vs = [a] + list(it.get("alt", []))
            ok = any(any(_same(w, x, tl) for w in re.findall(r"[\wÄÖÜäöüß'’-]+", v) if w.lower() not in ART_W for ws in bw for x in ws) for v in vs)
            if not ok: out.append(f"⚠⚠ РАМКА {num}.{i + 1}: ответ «{a}» не из рамки ({' · '.join(bank)}) — в рамке нет нужного слова")
    return out


def keystream(slug, n):
    """поток байтов для XOR: FNV-1a от «sprich|<адрес>» → xorshift32 (тот же в site.js, lxKs)"""
    x = 2166136261
    for c in ("sprich|" + slug).encode("utf-8"): x = ((x ^ c) * 16777619) & 0xFFFFFFFF
    out = bytearray()
    for _ in range(n):
        x ^= (x << 13) & 0xFFFFFFFF; x ^= x >> 17; x ^= (x << 5) & 0xFFFFFFFF; out.append(x & 255)
    return out


def encode(obj, slug):
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8"); k = keystream(slug, len(raw))
    return {"v": 2, "d": base64.b64encode(bytes(b ^ k[i] for i, b in enumerate(raw))).decode()}


def decode(raw, slug):
    b = base64.b64decode(raw["d"]); k = keystream(slug, len(b))
    return json.loads(bytes(x ^ k[i] for i, x in enumerate(b)).decode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("keys", nargs="+"); ap.add_argument("--out", required=True); ap.add_argument("--slug")
    ap.add_argument("--part1"); ap.add_argument("--part2"); ap.add_argument("--part3"); ap.add_argument("--part4"); ap.add_argument("--plan"); ap.add_argument("--tl")
    ap.add_argument("--plain", action="store_true", help="записать без шифра (проверка)")
    ap.add_argument("--grammar", default="", help="ключевая грамматика урока, если нет plan.md: «G09» (из meta.json архива: key_grammar)")
    a = ap.parse_args()
    slug = a.slug or os.path.basename(os.path.dirname(os.path.abspath(a.out)))
    tl = a.tl or ("en" if re.match(r"(en|be)\d", slug) else "de")
    pages = [open(p, encoding="utf-8").read() for p in (a.part1, a.part2, a.part3, a.part4) if p and os.path.exists(p)]
    plan = (open(a.plan, encoding="utf-8").read() if a.plan and os.path.exists(a.plan) else "") + ("\nkey_grammar " + a.grammar if a.grammar else "")
    obj, warn = build([open(k, encoding="utf-8").read() for k in a.keys if os.path.exists(k)], tl, plan, pages)
    json.dump(obj if a.plain else encode(obj, slug), open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=None if not a.plain else 1)
    print(f"check.json: {len(obj['ex'])} упражнений ({', '.join(f'{k}:{v['m']}' for k, v in obj['ex'].items())}); ключевая грамматика: {', '.join(obj['kg']) or '—'}")
    for w in warn: print("  ⚠", w)


if __name__ == "__main__":
    main()
