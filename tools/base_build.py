#!/usr/bin/env python3
"""Wortreise: темы «базового уровня» (7.12) — слово + перевод, без примеров и рисунков.

Переводы новых слов тем без полных текстов (words/src) лежат в tools/base/stufeNN.txt:
    @ 32
    die E-Mail | n | електронний лист | электронное письмо
Строка: слово как в теме | часть речи | украинский | русский.
Ежедневное задание «тема дня» дописывает к строкам темы примеры — тогда в строке 10 полей, как W в words/src:
    слово | часть речи | uk | ru | пример de (<u>слово</u>) | пример uk | пример ru | реплика «я» de | uk | ru
(реплика «я» может иметь {м|ж}). С примерами у слова включаются «Собери», пропуски и сцена.

    python3 tools/base_build.py            — дописать переводы в words/data/topics/T###.json, поставить ready
    python3 tools/base_build.py --check    — только проверить

Тема с полными текстами (words/src, темы 1–31) не трогается. Когда к теме пишутся примеры
(ежедневное задание «тема дня»), её слова переходят в words/src/*.txt (строки W), и build_words.py
собирает её как обычную; строки этой темы в tools/base можно оставить — они больше не используются.
build_words.py тоже читает tools/base (функция load), так что полная пересборка не теряет перевод.
"""
import glob, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BASE = os.path.join(ROOT, "tools", "base")
POS = {"n", "v", "adj", "adv", "phr", "prep", "konj", "pron", "num", "part"}


def norm(w):
    w = w.strip().lower().replace("(pl.)", "").strip()
    return re.sub(r"^(der|die|das|sich)\s+", "", w)


def load(errs=None):
    """{тема: {ключ: {w, pos, tr}}}"""
    errs = [] if errs is None else errs
    B = {}
    for f in sorted(glob.glob(os.path.join(BASE, "stufe*.txt"))):
        cur = None
        for no, ln in enumerate(open(f, encoding="utf-8"), 1):
            ln = ln.rstrip("\n")
            if not ln.strip() or ln.startswith("#"): continue
            where = f"{os.path.basename(f)}:{no}"
            m = re.match(r"@ (\d+)\s*$", ln)
            if m: cur = int(m.group(1)); B.setdefault(cur, {}); continue
            c = [x.strip() for x in ln.split(" | ")]
            if cur is None or len(c) not in (4, 10): errs.append(f"{where}: строка не по формату (4 или 10 полей): {ln[:70]}"); continue
            w, pos, uk, ru = c[:4]
            if pos not in POS: errs.append(f"{where}: часть речи '{pos}'")
            if not uk or not ru: errs.append(f"{where}: пустой перевод")
            if re.search(r"[ыэёъЫЭЁЪ]", uk): errs.append(f"{where}: русские буквы в uk: {uk}")
            if re.search(r"[іїєґІЇЄҐ]", ru): errs.append(f"{where}: украинские буквы в ru: {ru}")
            item = {"w": w, "pos": pos, "tr": {"uk": uk, "ru": ru}}
            if len(c) == 10:
                item["ex"] = {"de": c[4], "uk": c[5], "ru": c[6]}; item["me"] = {"de": c[7], "uk": c[8], "ru": c[9]}
                for k in ("ex", "me"):
                    de = item[k]["de"]
                    if "<u>" not in de or de.count("<u>") != de.count("</u>"): errs.append(f"{where}: {k} без <u>…</u>: {de[:60]}")
                    for l in ("uk", "ru"):
                        if not item[k][l] or "<u>" in item[k][l]: errs.append(f"{where}: {k}.{l} пустой или с <u>")
                if re.search(r"\{[^}]*\|", item["ex"]["uk"] + item["ex"]["ru"]): errs.append(f"{where}: {{м|ж}} только в реплике «я»")
                if item["ex"]["de"] == item["me"]["de"]: errs.append(f"{where}: пример и реплика одинаковые")
            B[cur][norm(w)] = item
    return B


def main():
    check = "--check" in sys.argv
    errs = []
    B = load(errs)
    tdir = os.path.join(ROOT, "words", "data", "topics")
    mp = os.path.join(ROOT, "words", "data", "meta.json")
    meta = json.load(open(mp, encoding="utf-8"))
    byid = {m["id"]: m for m in meta["topics"]}
    done, words = 0, 0
    for tid in sorted(B):
        p = os.path.join(tdir, f"T{tid:03d}.json")
        t = json.load(open(p, encoding="utf-8"))
        if t.get("scene") or t.get("host"):          # у темы полные тексты — не трогаем
            continue
        miss = []
        for w in t["words"]:
            if w["first"] != tid: continue
            b = B[tid].get(w["k"])
            if not b:
                if not w.get("dup"): miss.append(w["w"])
                continue
            if b["w"] != w["w"] and not w.get("dup"): errs.append(f"T{tid:03d}: '{b['w']}' записано иначе, чем в теме: '{w['w']}'")
            w["pos"], w["tr"] = b["pos"], b["tr"]
            for k in ("ex", "me"):
                if k in b: w[k] = b[k]
                else: w.pop(k, None)
            words += 0 if w.get("dup") else 1
        if miss: errs.append(f"T{tid:03d}: нет перевода: {', '.join(miss[:5])}{' …' if len(miss) > 5 else ''}"); continue
        full = all(w.get("ex") for w in t["words"] if w["first"] == tid)   # «тема дня» дописала примеры ко всем словам
        t["ready"] = True; byid[tid]["ready"] = True
        for d in (t, byid[tid]):
            if full: d.pop("base", None)
            else: d["base"] = 1
        done += 1
        if not check:
            json.dump(t, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    if not check:
        json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for e in errs: print("ОШИБКА:", e)
    ready = sum(1 for m in meta["topics"] if m.get("ready"))
    print(f"базовых тем: {done} · слов: {words} · всего готовых тем: {ready} · ошибок: {len(errs)}")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
