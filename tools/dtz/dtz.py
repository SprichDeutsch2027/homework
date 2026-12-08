#!/usr/bin/env python3
"""Курс DTZ B1: строка плана урока, темы, слова, имена, баланс букв ответов, ключи и оценка.

  python3 dtz.py plan --prompt prompt_dtz_b1_v1.0.txt --vocab deutsch_vocab_themen_200_v4.3.txt --lesson 3 [--out topics.txt]
      строка KURSPLAN, ступень и её режимы, части экзамена (урок / дом), темы A и B с пулами по ступени, имена для урока
  python3 dtz.py balance part2.json [hw.json …]
      расставляет варианты a/b/c так, чтобы буквы ответов были распределены (верный вариант пиши первым, loesung "a");
      Lesen Teil 1 и пункты с "fix": true не трогает; файл переписывается, loesung пересчитывается
  python3 dtz.py keys part2.json          ключи текстом (markdown) — основа фаз «Ключи 1/2/Д»
  python3 dtz.py score part2.json "Lektion 3 · Antworten: 2.1: 11r 12b … | 2.2: 10r 11a …"   баллы по строке Antwortbogen ученика
  python3 dtz.py wortliste --pdf Goethe-Zertifikat_B1_Wortliste.pdf --out b1_wortliste.json
      словарь Goethe-Zertifikat B1 (≈2400 единиц A1–B1) из PDF → JSON; потом plan … --wortliste b1_wortliste.json
      помечает каждое слово пулов: ✓ есть в списке · ≈ выводится из слов списка (сложное слово, приставка) · ✗ нет
  python3 dtz.py coverage --prompt … --vocab … --wortliste b1_wortliste.json   покрытие списка B1 темами курса
Нумерация заданий — как в Modellsatz DTZ (Goethe-Institut/telc): Hören 1–20 (Aufgabe 1: 1–4, 2: 5–9, 3: 10–17, 4: 18–20),
Lesen снова с 1: 1–25 (Aufgabe 1: 1–5, 2: 6–10, 3: 11–16, 4: 17–19, 5: 20–25). В коде «Teil N» = «Aufgabe N» экзамена."""
import argparse, hashlib, json, random, re, sys

HSTART = {1: 1, 2: 5, 3: 10, 4: 18}
LSTART = {1: 1, 2: 6, 3: 11, 4: 17, 5: 20}
HCOUNT = {1: 4, 2: 5, 3: 8, 4: 3}
LCOUNT = {1: 5, 2: 5, 3: 6, 4: 3, 5: 6}
STUFE = {1: {"name": "S1 · Старт", "plays": 2, "rate": 0.9, "words": "50–70", "timer": 0},
         2: {"name": "S2 · Рабочая", "plays": 2, "rate": 1.0, "words": "70–90", "timer": 0},
         3: {"name": "S3 · Экзаменационная", "plays": 1, "rate": 1.0, "words": "90–120", "timer": 30}}
SERIE = {"Olena": "f", "Sami": "m", "Frau Becker": "f2", "Herr Nowak": "m2", "Frau Demir": "f2", "Tobias": "m2"}
NAMES_F = ["Anna Wagner", "Fatma Yıldız", "Marta Nowicka", "Sabine Koch", "Amira Saleh", "Julia Schneider", "Irina Popescu",
           "Claudia Weber", "Ewa Kowalska", "Petra Lange", "Nadia Benali", "Katrin Vogel", "Leila Ahmadi", "Monika Braun",
           "Svetlana Ivanova", "Heike Schulz", "Mariam Haidari", "Doris Hoffmann", "Ana Silva", "Birgit Krüger"]
NAMES_M = ["Thomas Richter", "Ahmad Karimi", "Piotr Zieliński", "Markus Bauer", "Yusuf Arslan", "Stefan Wolf", "Mehmet Aydın",
           "Andreas Klein", "Bogdan Popa", "Frank Neumann", "Karim Mansour", "Michael Schröder", "Dawit Tesfaye", "Uwe Hartmann",
           "Luca Romano", "Jens Fischer", "Omar Nasser", "Peter Schmitt", "Arben Krasniqi", "Ralf Zimmermann"]


def seed_of(*a):
    return int(hashlib.md5("|".join(map(str, a)).encode()).hexdigest()[:8], 16)


# ---------- план ----------
def kursplan(prompt_path):
    s = open(prompt_path, encoding="utf-8").read()
    m = re.search(r"<KURSPLAN>(.*?)</KURSPLAN>", s, re.S)
    if not m:
        sys.exit("В промте нет блока <KURSPLAN>")
    rows = {}
    for line in m.group(1).splitlines():
        p = [x.strip() for x in line.strip().split("|")]
        if len(p) >= 7 and p[0].isdigit():
            rows[int(p[0])] = p
    return rows


def parse_row(p):
    u, st, title, feld, topics, gram, rest = p[0], p[1], p[2], p[3], p[4], p[5], " | ".join(p[6:])
    r = {"lesson": int(u), "stufe": int(st[1]), "title": title, "feld": feld, "gram": gram, "raw": " | ".join(p)}
    r["topics"] = re.findall(r"\d+(?:\.\d+)?", topics) if re.search(r"\d", topics) and "урок" not in topics else []
    if "MODELLTEST A" in rest: r["kind"] = "modelltest_a"
    elif "MODELLTEST B" in rest: r["kind"] = "modelltest_b"
    elif "RESERVE" in rest: r["kind"] = "reserve"
    else:
        r["kind"] = "lesson"
        kl = re.search(r"Кл:\s*S2\+S(\d),\s*L(\d),\s*H(\d)", rest)
        dm = re.search(r"Дом:\s*H(\d)\+H(\d),\s*L(\d)", rest)
        r["class"] = {"sprechen": [2, int(kl.group(1))], "lesen": int(kl.group(2)), "hoeren": int(kl.group(3))}
        r["home"] = {"hoeren": [int(dm.group(1)), int(dm.group(2))], "lesen": int(dm.group(3)), "brief": True}
    return r


def topic_blocks(vocab_path, ids):
    s = open(vocab_path, encoding="utf-8").read()
    out = {}
    for i in ids:
        m = re.search(r'<TOPIC id="' + re.escape(i) + r'".*?</TOPIC>', s, re.S)
        if m: out[i] = m.group(0)
    return out


def pools(block):
    res = {}
    for lv, attrs, body in re.findall(r'<POOL level="([^"]+)"([^>]*)>(.*?)</POOL>', block, re.S):
        words = [w.strip() for w in body.split(",") if w.strip()]
        th = re.search(r'thema="([^"]*)"', attrs)
        res[lv] = {"words": words, "thema": [w.strip() for w in th.group(1).split(",") if w.strip()] if th else []}
    core = re.search(r"<CORE_POOL[^>]*>(.*?)</CORE_POOL>", block, re.S)
    res["core"] = [w.strip() for w in core.group(1).split(",")] if core else []
    return res


def names_for(lesson, n=8):
    rnd = random.Random(seed_of("names", lesson))
    f, m = NAMES_F[:], NAMES_M[:]
    rnd.shuffle(f); rnd.shuffle(m)
    return f[:n // 2], m[:n - n // 2]


def cmd_plan(a):
    rows = kursplan(a.prompt)
    if a.lesson not in rows:
        sys.exit(f"Урока {a.lesson} нет в KURSPLAN (есть {min(rows)}–{max(rows)})")
    r = parse_row(rows[a.lesson]); st = STUFE[r["stufe"]]
    print(f"Урок {r['lesson']} · {r['title']} · {r['feld']} · {st['name']} · тип: {r['kind']}")
    print("Строка плана:", r["raw"])
    print(f"Режим ступени: прослушиваний дома {st['plays']}, скорость {st['rate']}, письмо {st['words']} слов" + (f", таймер письма {st['timer']} мин" if st["timer"] else ""))
    if r["kind"] == "lesson":
        c, h = r["class"], r["home"]
        print(f"На уроке: 1.4 Sprechen Teil 2 + 1.5 Sprechen Teil {c['sprechen'][1]} · 2.1 Lesen Teil {c['lesen']} "
              f"(Aufgabe {c['lesen']}, задания {LSTART[c['lesen']]}–{LSTART[c['lesen']] + LCOUNT[c['lesen']] - 1}) · 2.2 Hören Teil {c['hoeren']} "
              f"(задания {HSTART[c['hoeren']]}–{HSTART[c['hoeren']] + HCOUNT[c['hoeren']] - 1})")
        print(f"Дома: Hören Teil {h['hoeren'][0]} и Teil {h['hoeren'][1]} · Lesen Teil {h['lesen']} · Schreiben A/B · Sprechen-запись "
              f"({'Teil 1A' if c['sprechen'][1] == 1 else 'Teil 2B'})")
    print("Грамматика:", r["gram"])
    nf, nm = names_for(a.lesson)
    print("Имена (эпизодические, без повторов):", ", ".join(nf + nm))
    print("Персонажи SERIE и голоса:", ", ".join(f"{k} — {v}" for k, v in SERIE.items()))
    wl = Wortliste(a.wortliste) if a.wortliste else None
    if wl: print("Метки словаря Goethe B1: ✓ есть в списке · ≈ выводится из слов списка · ✗ нет в списке")
    if r["topics"] and a.vocab:
        bl = topic_blocks(a.vocab, r["topics"])
        lv = {1: ["A1", "A2"], 2: ["A2", "B1"], 3: ["B1", "B2-C1"]}[r["stufe"]]
        for k, i in enumerate(r["topics"]):
            if i not in bl:
                print(f"Тема {i}: НЕ НАЙДЕНА в файле лексики"); continue
            name = re.search(r'name="([^"]*)"', bl[i]).group(1)
            p = pools(bl[i])
            print(f"\nТема {'AB'[k] if k < 2 else k} · {i} · {name}")
            for L in ["A1", "A2", "B1", "B2-C1", "Schrift"]:
                if L in p:
                    mark = "  ← ступень" if L in lv else ""
                    lab = (lambda w: f"{w} {wl.status(w)[0]}") if wl else (lambda w: w)
                    th = f" | thema: {', '.join(lab(w) for w in p[L]['thema'])}" if p[L]["thema"] else ""
                    print(f"  {L}: {', '.join(lab(w) for w in p[L]['words'])}{th}{mark}")
            if p["core"]: print("  ядро:", ", ".join(p["core"][:25]), "…")
            sit = re.search(r"<SITUATIONS>(.*?)</SITUATIONS>", bl[i], re.S)
            if sit: print("  ситуации:", sit.group(1).strip()[:600])
        if a.out:
            open(a.out, "w", encoding="utf-8").write("\n\n".join(bl.values()))
            print("\nБлоки TOPIC →", a.out)
    elif r["kind"] != "lesson":
        print("Особый урок: темы и части — по LESSON_COMPOSITION (MODELLTEST / RESERVE) и профилю.")


# ---------- словарь Goethe B1 ----------
ART = re.compile(r"^(der|die|das|den|dem|sich|ein|eine)\s+", re.I)
PREF = ("zurück", "zusammen", "weiter", "durch", "über", "unter", "nach", "wieder", "heraus", "herein", "hinaus", "vorbei",
        "an", "ab", "auf", "aus", "ein", "mit", "vor", "zu", "weg", "um", "los", "fest", "her", "hin", "be", "ver", "er", "ent", "zer", "ge")


def build_wortliste(pdf_path):
    import pdfplumber
    lem, groups = {}, set()
    with pdfplumber.open(pdf_path) as pdf:
        start = None
        for pn, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            if start is None and "Alphabetischer Wortschatz" in text and pn > 10: start = pn
            if start is None:
                if pn >= 7:   # Wortgruppen (Länder, Zeit, Zahlen, Anweisungssprache …) — в списке, но не по алфавиту
                    groups |= {w for w in re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", text)}
                continue
            words = page.extract_words()
            for lo, hi in ((28, 127), (308, 408)):
                rows = {}
                for w in words:
                    if lo <= w["x0"] < hi and w["top"] > 60: rows.setdefault(round(w["top"] / 3), []).append(w)
                prev = ""
                for k in sorted(rows):
                    r = sorted(rows[k], key=lambda w: w["x0"]); out = [r[0]]
                    for w in r[1:]:
                        if w["x0"] - out[-1]["x1"] > 12: break
                        out.append(w)
                    ln = " ".join(w["text"] for w in out).strip()
                    if re.fullmatch(r"[A-ZÄÖÜ]", ln) or re.match(r"^\d+\s", ln) or "ZERTIFIKAT" in ln or "Alphabetischer" in ln: prev = ""; continue
                    new = not prev.endswith(",") or re.match(r"^(der|die|das)\s?[A-ZÄÖÜ]", ln)
                    prev = ln
                    if not new: continue
                    head = re.sub(r"\(.*?\)|→.*$", "", ln.split(",")[0])
                    head = re.sub(r"^(der|die|das)(?=[A-ZÄÖÜ])", r"\1 ", head).strip()
                    for v in head.split("/"):
                        v = re.sub(r"\d+$", "", v.strip(" .;:–-!?"))
                        v = ART.sub("", v).strip()
                        if len(v) >= 2 and not v[0].isdigit() and not v.startswith(("A:", "CH:", "D:")): lem[v.lower()] = v
    return {"lemmas": sorted(set(lem.values())), "groups": sorted(groups)}


IRREG = {"kann": "können", "kannst": "können", "könnt": "können", "konnte": "können", "konnten": "können", "muss": "müssen", "musst": "müssen",
         "musste": "müssen", "mussten": "müssen", "darf": "dürfen", "darfst": "dürfen", "durfte": "dürfen", "will": "wollen", "willst": "wollen",
         "wollte": "wollen", "soll": "sollen", "sollst": "sollen", "sollte": "sollen", "mag": "mögen", "möchte": "mögen", "möchten": "mögen", "möchtest": "mögen",
         "wird": "werden", "wirst": "werden", "wurde": "werden", "wurden": "werden", "worden": "werden", "hast": "haben", "hat": "haben", "hatte": "haben",
         "hatten": "haben", "habe": "haben", "bin": "sein", "bist": "sein", "ist": "sein", "sind": "sein", "seid": "sein", "war": "sein", "waren": "sein",
         "gewesen": "sein", "hilft": "helfen", "hilfst": "helfen", "gibt": "geben", "gibst": "geben", "nimmt": "nehmen", "nimmst": "nehmen", "isst": "essen",
         "liest": "lesen", "sieht": "sehen", "siehst": "sehen", "spricht": "sprechen", "sprichst": "sprechen", "trifft": "treffen", "fährt": "fahren",
         "fährst": "fahren", "läuft": "laufen", "schläft": "schlafen", "trägt": "tragen", "weiß": "wissen", "weißt": "wissen", "tut": "tun", "ging": "gehen",
         "gegangen": "gehen", "kam": "kommen", "gekommen": "kommen", "geschlossen": "schließen", "geschrieben": "schreiben", "gefunden": "finden",
         "genommen": "nehmen", "gegeben": "geben", "gesehen": "sehen", "gesprochen": "sprechen", "getroffen": "treffen", "gefahren": "fahren", "geblieben": "bleiben",
         "verstanden": "verstehen", "bekommen": "bekommen", "angerufen": "anrufen", "fand": "finden", "blieb": "bleiben", "rief": "rufen", "gelesen": "lesen"}
FUNC = set("""ich du er sie es wir ihr mich dich sich uns euch mir dir ihm ihn ihnen ihre ihrer ihrem ihren ihr sein seine seiner seinem seinen mein meine meiner
meinem meinen dein deine deiner deinem deinen unser unsere unserer unserem unseren euer eure alles alle allen aller allem dieser diese dieses diesem diesen
jeder jede jedes jedem jeden kein keine keiner keinem keinen welche welcher welches welchem welchen einem einer eines einen eine einen dass wenn weil denn
oder aber doch noch schon auch nicht nichts etwas viel viele vielen mehr sehr ganz dann dort hier jetzt immer wieder""".split())


class Wortliste:
    def __init__(s, path):
        d = json.load(open(path, encoding="utf-8"))
        s.lem = {w.lower() for w in d["lemmas"]}
        s.first = {w.split()[0] for w in s.lem}
        s.grp = {w.lower() for w in d.get("groups", [])}
        s.nouns = sorted((w for w in s.lem if len(w) >= 3 and " " not in w), key=len, reverse=True)

    def known(s, w):
        if w in s.lem or w in s.grp: return True
        return len(w) > 4 and any(w[:-k] + e in s.lem for k in (1, 2) for e in ("en", "n"))   # freut → freuen, arbeitet → arbeiten

    names = set()   # имена людей и мест урока — не слова (заполняет check_dtz.py)

    def status(s, word, _depth=0):
        """✓ в списке · ≈ выводится из слов списка · ✗ нет; второе значение — пояснение"""
        raw = word.strip().rstrip("?!.")
        if raw in s.names or re.search(r"(straße|weg|platz|gasse|allee)$", raw) and raw[:1].isupper(): return "✓", "имя"
        w = ART.sub("", raw).strip().lower()
        w = re.sub(r"^sich\s+", "", w)
        if s.known(w) or w in FUNC: return "✓", ""
        if w in IRREG and s.known(IRREG[w]): return "✓", f"форма {IRREG[w]}"
        un = lambda x: x.replace("ä", "a").replace("ö", "o").replace("ü", "u")
        if " " not in w:
            for suf in ("en", "n", "e", "er", "s", "se", "nen", "ern", "es", "ens", "em", "st", "t", "te", "ten"):   # мн. число и сравнительная степень: Getränke, Schmerzen, jünger
                b = w[:-len(suf)] if w.endswith(suf) else None
                if b and len(b) >= 3 and (s.known(b) or s.known(un(b))): return "✓", f"форма слова {b}"
            if w.endswith("ung") and any(s.known(w[:-3] + e) for e in ("en", "n", "ern", "eln")):
                return "≈", f"от глагола {w[:-3]}en"   # Bestellung ← bestellen (список такие не перечисляет)
            for suf in ("erin", "er"):   # Fahrer(in) ← fahren
                if w.endswith(suf) and len(w) > len(suf) + 2 and s.known(w[:-len(suf)] + "en"): return "≈", f"от глагола {w[:-len(suf)]}en"
            m = re.match(r"^(\w*?)ge(\w+?)(t|en)$", w)
            if m and (s.known(m.group(1) + m.group(2) + "en") or s.known(m.group(1) + m.group(2) + "n")): return "≈", "причастие"
        toks = [t for t in re.findall(r"[a-zäöüß]+", w) if len(t) >= 3 and t not in ("der", "die", "das", "sich", "ein", "eine", "einen")]
        if " " in w:
            main = [t for t in toks if s.known(t) or t in s.first]
            if len(main) == len(toks) and toks: return "✓", "оборот из слов списка"
            if main: return "≈", "в списке: " + ", ".join(main)
        cands = [w] if " " in w else [w] + [x for suf in ("en", "n", "e", "er", "s", "nen") if w.endswith(suf) for x in (w[:-len(suf)], un(w[:-len(suf)]))]
        for c in cands:   # сложное слово: Kalt|miete, Neben|kosten, Geburt-s-|ort; и во мн. числе: Kurs|räume, Kinder|betreuung
            for n in s.nouns:
                if c.endswith(n) and len(c) > len(n) + 2:
                    head = c[:-len(n)].rstrip("s-")
                    if (s.known(head) or any(s.known(head + e) for e in ("e", "en", "n")) or (len(head) <= 4 and len(n) >= 4)
                            or (not _depth and len(head) >= 3 and s.status(head, 1)[0] != "✗")):
                        return "≈", f"сложное: {c[:-len(n)]}|{n}"
        for p in PREF:   # приставочный глагол: abholen ← holen
            if w.startswith(p) and s.known(w[len(p):]) and len(w) - len(p) >= 4:
                return "≈", f"приставка {p}- + {w[len(p):]}"
        return "✗", ""


def cmd_wortliste(a):
    d = build_wortliste(a.pdf)
    json.dump(d, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Словарь B1: {len(d['lemmas'])} заголовков + {len(d['groups'])} слов из тематических групп → {a.out}")


def cmd_coverage(a):
    rows = kursplan(a.prompt); wl = Wortliste(a.wortliste)
    s = open(a.vocab, encoding="utf-8").read()
    used, tot = set(), {"✓": 0, "≈": 0, "✗": 0}
    print("Урок | темы | слов пулов A1–B1 | ✓ | ≈ | ✗ (не из списка B1)")
    for u in sorted(rows):
        r = parse_row(rows[u])
        if not r["topics"]: continue
        bl = topic_blocks(a.vocab, r["topics"]); c = {"✓": 0, "≈": 0, "✗": 0}; bad = []
        for b in bl.values():
            p = pools(b)
            for L in ("A1", "A2", "B1"):
                for w in p.get(L, {}).get("words", []) + p.get(L, {}).get("thema", []):
                    st, _ = wl.status(w); c[st] += 1; tot[st] += 1
                    if st == "✗": bad.append(w)
                    used.add(ART.sub("", w.lower()).strip())
        n = sum(c.values())
        print(f"{u} | {', '.join(r['topics'])} | {n} | {c['✓']} | {c['≈']} | {c['✗']}: {', '.join(bad[:8])}{' …' if len(bad) > 8 else ''}")
    n = sum(tot.values())
    print(f"\nВсего слов пулов уроков (A1–B1): {n} · в списке B1 {tot['✓']} ({round(100 * tot['✓'] / n)} %) · выводимые {tot['≈']} · вне списка {tot['✗']}")
    miss = sorted(w for w in wl.lem if w not in used and " " not in w and len(w) > 3)
    print(f"Слов списка B1, которых нет ни в одном пуле уроков курса: {len(miss)} из {len(wl.lem)} (это не ошибка: многие — служебные и общие слова, они придут через тексты)")


# ---------- задания ----------
def exercises(doc):
    """все упражнения документа: часть урока (exercises) или домашний тест (hoeren / lesen)"""
    if "exercises" in doc:
        return doc["exercises"]
    ex = [dict(x, type="hoeren") for x in doc.get("hoeren", [])] + [dict(x, type="lesen") for x in doc.get("lesen", [])]
    return ex


def items(ex):
    """задания упражнения с номерами: (номер, вид, объект задания, список вариантов или None)"""
    t, out = ex.get("type"), []
    if t == "para":
        for i, it in enumerate(ex["items"], 1): out.append((str(i), "abc", it, it.get("optionen")))
    elif t == "hoeren":
        n = HSTART.get(ex["teil"], 1)
        for tx in ex["texte"]:
            if ex["teil"] in (1, 2):
                out.append((str(n), "abc", tx, tx.get("optionen"))); n += 1
            elif ex["teil"] == 3:
                for au in tx["aufgaben"]:
                    out.append((str(n), "rf" if au.get("art") == "rf" else "abc", au, au.get("optionen"))); n += 1
            else:
                out.append((str(n), "af", tx, None)); n += 1
    elif t == "lesen":
        n, teil = LSTART.get(ex["teil"], 1), ex["teil"]
        if teil == 3:
            for tx in ex["texte"]:
                for au in tx["aufgaben"]:
                    out.append((str(n), "rf" if au.get("art") == "rf" else "abc", au, au.get("optionen"))); n += 1
        else:
            for au in ex["aufgaben"]:
                kind = {1: "abc", 2: "ah", 4: "rf", 5: "abc"}[teil]
                out.append((str(n), kind, au, au.get("optionen"))); n += 1
    return out


def match_order(ex, lesson=0):
    """порядок правой колонки сопоставления (1.2, 3.1): ни одна связка не на своей строке, без «лесенки» букв; ключ.
    "extra" — лишние концы (3.1: 8 пар + 2 лишних); без них порядок прежний"""
    n = len(ex["pairs"]); m = n + len(ex.get("extra", [])); rnd = random.Random(seed_of("match", lesson, ex.get("num"), n))
    L = "abcdefghijkl"
    for _ in range(5000):
        perm = list(range(m)); rnd.shuffle(perm)          # perm[строка правой колонки] = индекс конца (пары, затем лишние)
        if any(perm[i] == i for i in range(n)): continue
        pos = {p: i for i, p in enumerate(perm)}           # пара → строка (буква)
        key = [pos[i] for i in range(n)]
        if any(key[i + 1] == key[i] + 1 and key[i + 2] == key[i] + 2 for i in range(n - 2)): continue
        if any(key[i + 1] == key[i] - 1 and key[i + 2] == key[i] - 2 for i in range(n - 2)): continue
        return perm, " ".join(f"{i + 1}{L[key[i]]}" for i in range(n))
    raise SystemExit("не удалось перемешать 1.2")


def positions(n, rnd):
    for _ in range(20000):
        base = [i % 3 for i in range(n)]; rnd.shuffle(base)
        if any(base[i] == base[i + 1] == base[i + 2] for i in range(n - 2)): continue
        return base
    return [i % 3 for i in range(n)]


def cmd_balance(a):
    for path in a.files:
        doc = json.load(open(path, encoding="utf-8")); lesson = doc.get("lesson", 0)
        todo = []
        for ex in exercises(doc):
            if ex.get("type") == "lesen" and ex.get("teil") == 1: continue
            for nr, kind, obj, opts in items(ex):
                if kind == "abc" and opts and len(opts) == 3 and not obj.get("fix"):
                    todo.append(obj)
        if not todo:
            print(path, "— вариантов a/b/c нет"); continue
        rnd = random.Random(seed_of("bal", path.split("/")[-1], lesson))
        pos = positions(len(todo), rnd)
        for obj, p in zip(todo, pos):
            li = "abc".index(obj["loesung"])
            idx = [k for k in range(3) if k != li]; rnd.shuffle(idx); idx.insert(p, li)      # новый порядок: старые номера
            obj["optionen"] = [obj["optionen"][k] for k in idx]; obj["loesung"] = "abc"[p]
            new_of = {"abc"[old]: "abc"[new] for new, old in enumerate(idx)}
            if obj.get("warum"):   # «b — …» в объяснении указывает на вариант: буквы переписываются вместе с вариантами
                obj["warum"] = re.sub(r"(?<![\wА-Яа-яЁё])([abc])(?=\s*[—–-])|(?<=\()([abc])(?=\))", lambda m: new_of[m.group(1) or m.group(2)], obj["warum"])
        json.dump(doc, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        cnt = {c: sum(1 for o in todo if o["loesung"] == c) for c in "abc"}
        print(f"{path}: расставлено {len(todo)} заданий · a {cnt['a']}, b {cnt['b']}, c {cnt['c']}")


def ans_line(ex, lesson=0):
    if ex.get("type") == "match":
        return match_order(ex, lesson)[1]
    return " ".join(f"{nr}{obj.get('loesung', '?')}" for nr, kind, obj, opts in items(ex))


def opt_text(obj, opts, l):
    if opts and l in "abc" and "abc".index(l) < len(opts): return opts["abc".index(l)]
    return {"r": "richtig", "f": "falsch", "x": "X — keine Anzeige"}.get(l, l)


def cmd_keys(a):
    doc = json.load(open(a.file, encoding="utf-8")); lesson = doc.get("lesson", 0)
    print(f"**🔑 Ключи · {doc.get('title', '')} · {'Часть ' + str(doc['part']) if 'part' in doc else 'Домашний тест'}**\n")
    for ex in exercises(doc):
        t, num = ex.get("type"), ex.get("num", "")
        head = {"hoeren": f"Hören Teil {ex.get('teil')}", "lesen": f"Lesen Teil {ex.get('teil')}"}.get(t, t)
        if t == "repeat":
            print(f"▶ **{num} Повторение**\n{ex.get('loesung', '')}\n{ex.get('note', '')}\n")
        elif t == "collage":
            print(f"▶ **{num} Словарь коллажа**\n\n| слово | перевод | пример | перевод примера |\n|---|---|---|---|")
            for w in ex.get("words", []):
                print(f"| {w.get('w', '')}{(' · ' + w['info']) if w.get('info') else ''} | {w.get('tr', '')} | *{w.get('ex', '')}* | {w.get('ex_tr', '')} |")
            print()
        elif t == "match":
            print(f"▶ **{num} {ex.get('title') or 'Что с чем сочетается'}** — {ans_line(ex, lesson)}")
            for i, (l, r) in enumerate(ex["pairs"], 1): print(f"{i}. {l} {r}")
            if ex.get("extra"): print("Лишние концы: " + " · ".join(ex["extra"]))
            print()
        elif t in ("para", "hoeren", "lesen"):
            print(f"▶ **{num} {head if t != 'para' else 'Что значит то же самое?'}** — {ans_line(ex, lesson)}\n")
            print("| № | ответ | beleg | почему не … |\n|---|---|---|---|")
            for nr, kind, obj, opts in items(ex):
                l = obj.get("loesung", "?")
                lab = l if kind not in ("abc",) else f"{l} · {opt_text(obj, opts, l)}"
                if kind == "af" and ex.get("saetze") and l in "abcdef": lab = f"{l} · {ex['saetze']['abcdef'.index(l)]}"
                print(f"| {nr} | {lab} | *{obj.get('beleg', '')}* | {obj.get('warum', '')} |")
            if t == "hoeren":
                print("\nТранскрипты:")
                for tx in ex["texte"]:
                    print(f"— {tx.get('id', '')}{(' · ' + tx['name']) if tx.get('name') else ''}: " +
                          " ".join(f"[{ln.get('sp', '')}] {ln.get('t', '')}" for ln in tx.get("lines", [])))
            print()
        elif t == "gram":
            print(f"▶ **{num} Grammatik kompakt**")
            for i, it in enumerate(ex["items"], 1): print(f"{i}. {it.get('loesung', '')}")
            print()
        elif t in ("bild", "sprechen1", "sprechen3", "schreiben"):
            print(f"▶ **{num} {t} — образец**\n{ex.get('muster', '')}")
            for i, x in enumerate(ex.get("muster_b", []), 1): print(f"2B.{i} {x}")
            print()
    if "schreiben" in doc:
        for k, v in (doc["schreiben"].get("muster") or {}).items(): print(f"▶ **Schreiben · Aufgabe {k} — образец**\n{v}\n")
    if "sprechen" in doc and doc["sprechen"].get("muster"): print(f"▶ **Sprechen — образец**\n{doc['sprechen']['muster']}\n")


def cmd_score(a):
    """строка Antwortbogen: «2.1: 11r 12b … | 2.2: 1a 2c …» — номера Hören и Lesen пересекаются, поэтому сверка по разделам"""
    doc = json.load(open(a.file, encoding="utf-8"))
    by_sec = {}
    for seg in a.line.split("|"):
        m = re.search(r"([0-9A-Za-zП]+\.\d+|[HL]\d)\s*:\s*([^:]*)$", seg.strip())
        if m: by_sec[m.group(1)] = dict(re.findall(r"(\d+)\s*([a-hrfx])\b", m.group(2).lower()))
    tot = ok = 0; wrong = []; parts = {}
    for ex in exercises(doc):
        if ex.get("type") not in ("hoeren", "lesen"): continue
        sec = ex.get("num") or f'{"H" if ex["type"] == "hoeren" else "L"}{ex["teil"]}'
        got = by_sec.get(sec, {})
        if not got: print(f"ВНИМАНИЕ: в строке нет раздела {sec} ({ex['type']} Aufgabe {ex['teil']})")
        for nr, kind, obj, opts in items(ex):
            tot += 1; l = got.get(nr); key = ("Hören" if ex["type"] == "hoeren" else "Lesen", ex["teil"])
            parts.setdefault(key, [0, 0]); parts[key][1] += 1
            if l == obj.get("loesung"): ok += 1; parts[key][0] += 1
            else: wrong.append((key, nr, l or "—", obj.get("loesung"), obj.get("warum", "")))
    if not tot: sys.exit("В файле нет заданий Hören/Lesen")
    print(f"Верно {ok} из {tot} = {round(100 * ok / tot)} % · экзаменационный ориентир: {round(45 * ok / tot)} из 45 (Hören + Lesen: A2 от 20, B1 от 33)")
    for (sk, teil), (o, n) in parts.items(): print(f"  {sk} Aufgabe {teil}: {o} из {n}")
    for (sk, teil), nr, l, r, w in wrong:
        print(f"  ✗ {sk} Aufgabe {teil} · {nr}: ответ {l}, верно {r} — {w}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("plan"); p.add_argument("--prompt", required=True); p.add_argument("--vocab"); p.add_argument("--lesson", type=int, required=True); p.add_argument("--out"); p.add_argument("--wortliste")
    p = sp.add_parser("balance"); p.add_argument("files", nargs="+")
    p = sp.add_parser("keys"); p.add_argument("file")
    p = sp.add_parser("score"); p.add_argument("file"); p.add_argument("line")
    p = sp.add_parser("wortliste"); p.add_argument("--pdf", required=True); p.add_argument("--out", default="b1_wortliste.json")
    p = sp.add_parser("coverage"); p.add_argument("--prompt", required=True); p.add_argument("--vocab", required=True); p.add_argument("--wortliste", required=True)
    a = ap.parse_args()
    {"plan": cmd_plan, "balance": cmd_balance, "keys": cmd_keys, "score": cmd_score, "wortliste": cmd_wortliste, "coverage": cmd_coverage}[a.cmd](a)


if __name__ == "__main__":
    main()
