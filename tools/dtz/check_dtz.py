#!/usr/bin/env python3
"""Проверка JSON частей урока и домашнего теста DTZ.

  python3 check_dtz.py part2.json             состав, число заданий, нумерация, типы ответов, beleg в тексте, объёмы, буквы, перефраз
  python3 check_dtz.py hw.json
  python3 check_dtz.py words part1.json part2.json hw.json     путь слов коллажа: в скольких упражнениях встречается каждое слово
  --wortliste b1_wortliste.json (к любой команде): тексты Lesen/Hören сверяются со словарём Goethe B1 — доля слов списка
      в каждом тексте и слова вне списка в цитатах-ответах (beleg): от них зависит ответ, поэтому они должны быть в списке B1
      или в коллаже урока; у words — метка ✓/≈/✗ для каждого слова коллажа
ОШИБКА — исправить обязательно (текст или задание, не ключ задним числом); ВНИМАНИЕ — исправить или записать в план уступкой."""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dtz  # noqa: E402

ERR, WARN = [], []
WL = None          # словарь Goethe B1 (dtz.Wortliste), если передан --wortliste
COLL = set()       # слова коллажа урока (основы) — им можно не быть в списке B1
err = lambda m: ERR.append(m)
warn = lambda m: WARN.append(m)
# объём текстов (слов) по ступени: (S1, S2–S3) — на единицу текста
VOL = {("hoeren", 1): ((30, 55), (40, 75)), ("hoeren", 2): ((30, 55), (40, 75)), ("hoeren", 3): ((50, 90), (70, 125)), ("hoeren", 4): ((40, 65), (50, 85)),
       ("lesen", 3): ((60, 100), (80, 140)), ("lesen", 4): ((110, 160), (150, 230)), ("lesen", 5): ((70, 110), (90, 150)), ("lesen", 2): ((20, 45), (25, 50))}
STOP = set("der die das den dem des ein eine einen einem einer und oder aber nicht ist sind war hat haben sie ich wir ihr er es sich mit von für auf aus bei nach zum zur im in an am um zu".split())


def nwords(t): return len(re.findall(r"[A-Za-zÄÖÜäöüß0-9]+", str(t)))
def norm(t): return re.sub(r"\s+", " ", re.sub(r"[„“”\"'‚‘«»…]", "", str(t))).strip().lower()
def content(t): return {w for w in re.findall(r"[a-zäöüß]{4,}", str(t).lower()) if w not in STOP}


def vol(kind, teil, stufe, text, label):
    r = VOL.get((kind, teil))
    if not r: return
    lo, hi = r[0] if stufe == 1 else r[1]
    n = nwords(text)
    if n < lo * 0.85 or n > hi * 1.15: warn(f"{label}: {n} слов (ориентир ступени {lo}–{hi})")


def check_exam(ex, stufe, where):
    kind, teil = ex["type"], ex.get("teil")
    if (kind, teil) not in dtz.INSTR_KEYS: err(f"{where}: нет такого Teil {kind} {teil}"); return
    its = dtz.items(ex)
    need = (dtz.HCOUNT if kind == "hoeren" else dtz.LCOUNT)[teil]
    if len(its) != need: err(f"{where}: заданий {len(its)}, на экзамене {need}")
    full = ""
    if kind == "hoeren":
        texte = ex.get("texte", [])
        want = {1: 4, 2: 5, 3: 4, 4: 3}[teil]
        if len(texte) != want: err(f"{where}: текстов {len(texte)}, нужно {want}")
        for tx in texte:
            if not tx.get("id"): err(f"{where}: у текста нет id")
            sps = [ln.get("sp") for ln in tx.get("lines", [])]
            if not sps: err(f"{where} {tx.get('id')}: нет реплик lines")
            if any(sp not in ("f", "m", "f2", "m2", "n") for sp in sps): err(f"{where} {tx.get('id')}: голос sp только f, m, f2, m2")
            if teil == 3 and not ({sp[:1] for sp in sps if sp} >= {"f", "m"}): err(f"{where} {tx.get('id')}: в разговоре говорят женщина (f) и мужчина (m) — голосов всего два")
            for ln in tx.get("lines", []):
                if teil == 3 and nwords(ln.get("t", "")) > 30: warn(f"{where} {tx.get('id')}: реплика длиннее 30 слов — раздели")
                tm = re.search(r"\d{1,2}:\d{2}", ln.get("t", ""))
                if tm: warn(f"{where} {tx.get('id')}: время цифрами «{tm.group(0)}» — напиши словами")
            t = " ".join(ln.get("t", "") for ln in tx.get("lines", []))
            vol(kind, teil, stufe, t, f"{where} {tx.get('id')}"); tx["_full"] = t
        if teil == 4:   # Modellsatz: пример + 3 высказывания, 6 предложений: 1 — пример, 3 — ответы, 2 — лишние
            if len(ex.get("saetze", [])) != 6: err(f"{where}: нужно 6 предложений a–f")
            ls = [tx.get("loesung") for tx in texte]
            if len(set(ls)) != len(ls): err(f"{where}: у двух людей один и тот же ответ")
            bs = ex.get("beispiel") or {}
            if not bs.get("lines"): warn(f"{where}: нет примера (beispiel с lines и loesung) — в экзамене он есть")
            elif bs.get("loesung") in ls: err(f"{where}: буква примера — ответ задания")
    else:
        if teil == 1:
            if not ex.get("wegweiser", {}).get("zeilen"): err(f"{where}: нет таблички wegweiser.zeilen")
            full = " ".join(" ".join(z) for z in ex.get("wegweiser", {}).get("zeilen", []))
            other = sum(1 for nr, k, o, op in its if op and o.get("loesung") in "abc" and re.match(r"ander", str(op["abc".index(o["loesung"])]), re.I))
            if other > 1: warn(f"{where}: ответ «anderes Stockwerk/andere Abteilung» {other} раза (ориентир — 1)")
        elif teil == 2:
            if len(ex.get("anzeigen", [])) != 8: err(f"{where}: объявлений {len(ex.get('anzeigen', []))}, нужно 8")
            xs = sum(1 for nr, k, o, op in its if o.get("loesung") == "x")
            if xs != 1: err(f"{where}: ответ X должен быть ровно у одной ситуации (сейчас {xs})")
            ls = [o.get("loesung") for nr, k, o, op in its if o.get("loesung") != "x"]
            if len(set(ls)) != len(ls): err(f"{where}: одно объявление — ответ двух ситуаций")
            if (ex.get("beispiel") or {}).get("loesung") in ls: err(f"{where}: объявление примера 0 — ответ задания")
            for ad in ex.get("anzeigen", []): vol(kind, teil, stufe, ad.get("text", ""), f"{where} объявление «{ad.get('titel', '')}»")
            full = " ".join(ad.get("titel", "") + " " + ad.get("text", "") for ad in ex.get("anzeigen", []))
        elif teil == 3:
            if len(ex.get("texte", [])) != 3: err(f"{where}: текстов {len(ex.get('texte', []))}, нужно 3")
            for tx in ex.get("texte", []):
                vol(kind, teil, stufe, tx.get("text", ""), f"{where} «{tx.get('titel', '')}»")
                if [a.get("art") for a in tx.get("aufgaben", [])] != ["rf", "abc"]: err(f"{where} «{tx.get('titel', '')}»: задания — сначала rf, потом abc")
            full = " ".join(tx.get("text", "") for tx in ex.get("texte", []))
        elif teil == 4:
            vol(kind, teil, stufe, ex.get("text", ""), where); full = ex.get("text", "")
        elif teil == 5:
            b = ex.get("brief", ""); gaps = re.findall(r"\[(\d{2})\]", b)
            if [g for g in gaps if g != "0"] != [str(i) for i in range(20, 26)]: err(f"{where}: пропуски в письме — [0] (пример) и [20] … [25] (сейчас {gaps})")
            if "0" in gaps and not ex.get("beispiel"): err(f"{where}: у пропуска [0] нужен beispiel (optionen, loesung)")
            vol(kind, teil, stufe, re.sub(r"\[\d+\]", "x", b), where); full = b
    if WL:   # тексты в лексике B1: доля слов списка и слова вне списка в ответах
        texts = [tx.get("_full", "") for tx in ex.get("texte", [])] if kind == "hoeren" else [full]
        toks = [t for x in texts for t in re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", x)]
        if toks:
            out = sorted({t for t in toks if WL.status(t)[0] == "✗" and not t[0].isupper() or (t[0].isupper() and WL.status(t)[0] == "✗")})
            share = 1 - sum(1 for t in toks if WL.status(t)[0] == "✗") / len(toks)
            if share < 0.9: warn(f"{where}: слов из списка B1 (✓/≈) {round(100 * share)} % — ориентир от 90 %; вне списка: {', '.join(out[:12])}")
    letters = []
    for nr, k, o, op in its:
        l = o.get("loesung")
        ok = {"abc": "abc", "rf": "rf", "ah": "abcdefghx", "af": "abcdef"}[k]
        if not l or l not in ok: err(f"{where} {nr}: loesung «{l}» — нужно одно из {ok}"); continue
        if k == "abc":
            letters.append(l)
            if len(op or []) != 3: err(f"{where} {nr}: нужно 3 варианта")
            else:
                lens = [nwords(x) for x in op]
                if lens["abc".index(l)] > max(lens[i] for i in range(3) if "abc"[i] != l) + 4: warn(f"{where} {nr}: верный вариант заметно длиннее других")
        if not o.get("warum"): warn(f"{where} {nr}: нет warum (почему неверны другие варианты)")
        be = o.get("beleg")
        src = full
        if kind == "hoeren":
            tx = next((t for t in ex.get("texte", []) if o is t or o in t.get("aufgaben", [])), None)
            src = (tx or {}).get("_full", "")
        if not be: err(f"{where} {nr}: нет beleg (цитаты из текста)")
        elif norm(be) not in norm(src): warn(f"{where} {nr}: beleg не найден в тексте дословно: «{be[:60]}»")
        elif WL:
            outside = [t for t in re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", be) if WL.status(t)[0] == "✗" and not any(t.lower().startswith(c) for c in COLL)]
            if outside: warn(f"{where} {nr}: ответ держится на словах вне списка B1 и вне коллажа: {', '.join(outside)} — замени или добавь в коллаж/глоссарий")
        elif k in ("abc", "rf"):
            q = (o.get("stamm", "") or o.get("aussage", "") or o.get("situation", "")) + " " + (op["abc".index(l)] if k == "abc" and op else "")
            same = content(q) & content(be)
            if len(same) >= 3: warn(f"{where} {nr}: задание повторяет слова текста ({', '.join(sorted(same))}) — нужен перефраз")
    for i in range(len(letters) - 2):
        if letters[i] == letters[i + 1] == letters[i + 2]: warn(f"{where}: три ответа «{letters[i]}» подряд — dtz.py balance")
    if kind == "hoeren":
        for tx in ex.get("texte", []): tx.pop("_full", None)


def check_doc(path):
    d = json.load(open(path, encoding="utf-8")); stufe = int(d.get("stufe", 0) or 0)
    if stufe not in (1, 2, 3): err("stufe должна быть 1, 2 или 3")
    if d.get("l1") not in ("ru", "uk"): err("l1 — ru или uk")
    ids = []
    if "exercises" in d:
        nums = [e.get("num") for e in d["exercises"]]
        for ex in d["exercises"]:
            t, where = ex.get("type"), ex.get("num", "?")
            if t == "collage":
                n = len(ex.get("words", []))
                if n != 15: err(f"{where}: в коллаже {n} слов, нужно 15")
                if not ex.get("image") and len(ex.get("lines", [])) != 15: warn(f"{where}: нет картинки и нет 15 строк lines")
            elif t == "match":
                if len(ex.get("pairs", [])) != 8: err(f"{where}: пар {len(ex.get('pairs', []))}, нужно 8")
                rights = [p[1] for p in ex.get("pairs", [])] + list(ex.get("extra", []))
                if len(set(rights)) != len(rights): err(f"{where}: одинаковые правые части")
            elif t == "para":
                if len(ex.get("items", [])) != 6: err(f"{where}: предложений {len(ex.get('items', []))}, нужно 6")
                for i, it in enumerate(ex.get("items", []), 1):
                    if len(it.get("optionen", [])) != 3 or it.get("loesung") not in ("a", "b", "c"): err(f"{where} {i}: 3 варианта и loesung a/b/c")
                    if not it.get("warum"): warn(f"{where} {i}: нет warum")
            elif t == "bild":
                if len(ex.get("fragen", [])) != 4: err(f"{where}: вопросов 2B {len(ex.get('fragen', []))}, нужно 4")
                if not ex.get("muster"): warn(f"{where}: нет образца muster (для ключей)")
                if len(ex.get("plan", [])) < 4: err(f"{where}: нужен план ответа (plan, 4–6 шагов)")
                if len(ex.get("redemittel", [])) < 4: err(f"{where}: к описанию картинки нужны Redemittel по шагам (Situation, Personen, Vermutung, Meine Erfahrung, Reaktion)")
            elif t == "sprechen1":
                if len(ex.get("fragen", [])) < 3: err(f"{where}: нужно 3–4 вопроса Nachfragen")
                if len(ex.get("plan", [])) < 3: err(f"{where}: нужен план ответа (plan)")
                if not ex.get("redemittel"): err(f"{where}: нужны Redemittel")
            elif t == "sprechen3":
                if len(ex.get("punkte", [])) != 5: err(f"{where}: пунктов {len(ex.get('punkte', []))}, нужно 5")
                if len(ex.get("plan", [])) < 3: err(f"{where}: нужен план ответа (plan)")
                if not ex.get("redemittel"): err(f"{where}: нужны Redemittel")
                if not re.match(r"Sie möchten|Ihr", ex.get("situation", "")): warn(f"{where}: ситуация обычно начинается «Sie möchten …»")
            elif t == "gram":
                if len(ex.get("items", [])) != 6: err(f"{where}: пунктов {len(ex.get('items', []))}, нужно 6")
                if len({x.get("marke") for x in ex.get("items", [])}) < 3: warn(f"{where}: меньше 3 разных пометок")
            elif t == "schreiben":
                if len(ex.get("aufgabe", {}).get("punkte", [])) != 4: err(f"{where}: в Aufgabe нужно 4 пункта")
                if len(ex.get("plan", [])) < 4: err(f"{where}: нужен план письма (plan)")
                if len(ex.get("redemittel", [])) < 5: err(f"{where}: нужны Redemittel письма: Anrede, Einleitung, по группе на каждый пункт, Schluss, Gruß")
            elif t in ("hoeren", "lesen"):
                check_exam(ex, stufe, f"{where} {t} Teil {ex.get('teil')}")
                ids += [tx.get("id") for tx in ex.get("texte", [])] if t == "hoeren" else []
            elif t != "repeat":
                err(f"{where}: неизвестный тип {t}")
        if d.get("part") == 1 and [n for n in nums if n != "П"][:3] != ["1.1", "1.2", "1.3"]: warn("Часть 1: порядок 1.1, 1.2, 1.3, 1.4, 1.5")
    else:
        w = d.get("words", [])
        if len(w) != 12: warn(f"слов в карточках {len(w)} (ориентир 12)")
        for x in w:
            if not all(x.get(k) for k in ("w", "tr", "ex", "ex_tr")): err(f"карточка {x.get('w')}: нужны w, tr, ex, ex_tr")
        trs = [x.get("tr") for x in w]
        if len(set(trs)) != len(trs): err("у двух карточек одинаковый перевод")
        for ex in d.get("hoeren", []):
            check_exam(dict(ex, type="hoeren"), stufe, f"дом Hören Teil {ex.get('teil')}"); ids += [tx.get("id") for tx in ex.get("texte", [])]
        for ex in d.get("lesen", []): check_exam(dict(ex, type="lesen"), stufe, f"дом Lesen Teil {ex.get('teil')}")
        au = (d.get("schreiben") or {}).get("aufgaben", [])
        if len(au) != 2: err("schreiben: нужны Aufgabe A и Aufgabe B")
        for x in au:
            if len(x.get("punkte", [])) != 4: err(f"{x.get('titel')}: нужно 4 пункта")
            if len(x.get("redemittel", [])) < 5: err(f"{x.get('titel')}: нужны Redemittel письма (SCHREIBEN_REDEMITTEL)")
            if len(x.get("plan", [])) < 4: err(f"{x.get('titel')}: нужен план письма (plan)")
        if not d.get("sprechen"): warn("нет раздела sprechen (запись ответа)")
        elif not d["sprechen"].get("plan") or not d["sprechen"].get("redemittel"): err("sprechen: нужны план ответа и Redemittel")
        if not d.get("next"): warn("нет next.U — номер следующего урока для профиля")
    if len(set(ids)) != len(ids): err(f"id текстов Hören повторяются: {ids}")


def stem(w):
    w = re.sub(r"^(der|die|das|sich)\s+", "", w.strip(), flags=re.I).split()
    main = max(w, key=len) if w else ""
    return main.lower()[:max(4, len(main) - 3)]


def check_words(paths):
    docs = [json.load(open(p, encoding="utf-8")) for p in paths]
    coll = next((e for d in docs for e in d.get("exercises", []) if e.get("type") == "collage"), None)
    if not coll: sys.exit("коллаж не найден (нужен part1.json)")
    places = {}
    for d in docs:
        blocks = [(e.get("num") or e.get("type"), json.dumps(e, ensure_ascii=False).lower()) for e in d.get("exercises", []) if e.get("type") != "collage"]
        if "words" in d and "exercises" not in d:
            blocks += [("дом:" + k, json.dumps(d.get(k), ensure_ascii=False).lower()) for k in ("words", "hoeren", "lesen", "schreiben", "sprechen")]
        for x in coll.get("words", []):
            s = stem(x["w"])
            for name, b in blocks:
                if s and s in b: places.setdefault(x["w"], set()).add(name)
    for x in coll.get("words", []):
        if WL: print(f"  {x['w']}: {' '.join(WL.status(x['w']))}")
        p = places.get(x["w"], set())
        (err if len(p) < 2 else (lambda m: None))(f"слово «{x['w']}»: мест {len(p)} ({', '.join(sorted(p)) or '—'}) — нужно минимум 2")
    print("Путь слов:", ", ".join(f"{w} {len(p)}" for w, p in places.items()))


def main():
    global WL
    a = sys.argv[1:]
    if "--wortliste" in a:
        i = a.index("--wortliste"); WL = dtz.Wortliste(a[i + 1]); del a[i:i + 2]
        WL.names = {x for n in dtz.NAMES_F + dtz.NAMES_M for x in n.split()} | {x for n in dtz.SERIE for x in n.split()} | {
            "Olena", "Kovalenko", "Danylo", "Sami", "Haddad", "Brigitte", "Becker", "Jürgen", "Nowak", "Leyla", "Demir", "Tobias", "Krämer",
            "Lindenau", "Altstadt", "Main", "Frau", "Herr"}
        for p in a:
            if p.endswith(".json") and p != "words":
                d = json.load(open(p, encoding="utf-8"))
                txt = json.dumps(d, ensure_ascii=False)
                WL.names |= set(re.findall(r'"(?:name|who|autor)":\s*"([^",]+)', txt))
                WL.names |= {x for n in re.findall(r'"(?:name|who|autor)":\s*"([^",]+)', txt) for x in n.split()}
                for e in d.get("exercises", []):
                    if e.get("type") == "collage":
                        COLL.update(dtz.ART.sub("", w["w"].lower()).split()[-1][:5] for w in e.get("words", []))
    if not a: sys.exit(__doc__)
    dtz.INSTR_KEYS = {("hoeren", i) for i in (1, 2, 3, 4)} | {("lesen", i) for i in (1, 2, 3, 4, 5)}
    if a[0] == "words": check_words(a[1:])
    else:
        for p in a: check_doc(p)
    for m in ERR: print("ОШИБКА:", m)
    for m in WARN: print("ВНИМАНИЕ:", m)
    print(f"Итог: ошибок {len(ERR)}, замечаний {len(WARN)}")
    sys.exit(1 if ERR else 0)


if __name__ == "__main__":
    main()
