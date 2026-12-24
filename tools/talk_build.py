#!/usr/bin/env python3
"""💬 «Розмова» (24.12.2026, решение преподавателя: собеседник с намёками): 5 минут разговора голосом с героем урока. Страница одна — talk.html?l=<slug>, у урока — lessons/<slug>/talk.json и talk_*.mp3.

  python3 homework_site/tools/talk_build.py talk.json --lint [--meta lessons/<slug>/meta.json | --words keys1.md]   проверка (секунды)
  python3 homework_site/tools/talk_build.py talk.json --tts                                                          озвучка: папка talk_audio (в фоне, ≈12 записей, 4–6 минут)
  python3 homework_site/tools/lesson_publish.py --repo homework_site --id <id> --talk talk.json --push               выкладка (mp3 берутся из talk_audio рядом)

talk.json: tl, lang (L1), level, title (на изучаемом языке, до 4 слов), who {n имя, e эмодзи, sp f|m|f2|m2}, scene (L1, 1–2 предложения: где мы и чего хочет герой), about (то же по-английски, одна строка — для свободного разговора),
turns — 5 реплик героя: q вопрос, tr перевод, h [первое слово, начало, "слово · слово"], r реакция героя (подходит к ЛЮБОМУ ответу), a образец ответа (виден только после разговора),
more — просьба сказать больше («Erzähl mehr!»), end — прощальная фраза, words — 6 слов или сочетаний урока, которые ученик может сказать.
Правила содержания — tools/uebungen/REGELN.md, раздел 7."""
import argparse, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
QL = {"Starter": 8, "A1": 11, "A2": 14, "B1": 18, "B2": 22, "C1": 26}
CYR = re.compile("[А-Яа-яЁёІіЇїЄєҐґ]")
nz = lambda s: re.findall(r"[^\W_]+", s.lower())


def lint(d, lesson=()):
    E, W = [], []; lv = d.get("level", "A2"); T = d.get("turns") or []; lim = QL.get(lv, 14); de = d.get("tl") == "de"
    for k in ("tl", "lang", "level", "title", "scene", "about", "more", "end"):
        if not str(d.get(k, "")).strip(): E.append(f"нет поля «{k}»")
    w = d.get("who") or {}
    if not (w.get("n") and w.get("e") and w.get("sp") in ("f", "m", "f2", "m2")): E.append("who: нужны n (имя), e (эмодзи), sp (f, m, f2 или m2)")
    if len(T) != 5: E.append(f"реплик {len(T)}, нужно 5")
    if not CYR.search(d.get("scene", "")): E.append("scene — на родном языке ученика")
    for i, t in enumerate(T, 1):
        for k in ("q", "tr", "h", "r", "a"):
            if not t.get(k): E.append(f"{i}: нет «{k}»")
        if any(not t.get(k) for k in ("q", "tr", "h", "r", "a")): continue
        for k in ("q", "r", "a"):
            if CYR.search(t[k]): E.append(f"{i}: кириллица в «{k}»")
        if "?" not in t["q"]: E.append(f"{i}: реплика героя без вопроса")
        n = len(nz(t["q"])); W += [f"{i}: реплика {n} слов, норма {lv} — до {lim}"] if n > lim else []
        last = re.split(r"(?<=[.!])\s+", t["q"].strip())[-1]
        if re.match(r"(?i)(ist|sind|hast|bist|haben|kannst|magst|willst|gehst|kommst|do|does|are|is|have|can|did|will|would)\b", last) and " oder " not in last and " or " not in last: W.append(f"{i}: на «{last}» хватит «да / нет» — спроси wie, was, warum, wo")
        if len(t["h"]) != 3: E.append(f"{i}: подсказок {len(t['h'])}, нужно 3"); continue
        a = nz(t["a"]); h = nz(t["h"][1])
        if len(nz(t["h"][0])) != 1: W.append(f"{i}: первая подсказка — одно слово")
        if h[:1] != nz(t["h"][0])[:1]: W.append(f"{i}: «начало» должно начинаться с первой подсказки")
        if len(h) > max(3, .5 * len(a)) or set(a) <= set(nz(" ".join(t["h"]))): E.append(f"{i}: подсказки вместе дают готовый ответ — оставь ученику глагол, окончание или порядок слов")
        if "?" in t["r"]: W.append(f"{i}: реакция с вопросом — следующий вопрос задаёт следующая реплика")
        if re.search(r"(?i)\b(ja, genau|richtig|falsch|stimmt|yes, exactly|right|wrong|correct)\b", t["r"]): W.append(f"{i}: реакция «{t['r']}» не подойдёт к любому ответу и звучит как оценка")
    ws = d.get("words") or []
    if len(ws) != 6: W.append(f"слов {len(ws)}, нужно 6")
    core = lambda x: re.sub(r"^(der|die|das|sich|the|a|an|to) ", "", re.sub(r"\([^)]*\)", "", x)).strip().lower()
    if lesson:
        L = " | ".join(core(x) for x in lesson); no = [x for x in ws if not any(core(p) and (core(p) in core(x) or core(x) in L) for p in lesson)]
        if len(no) > 2: W.append("не из слов урока: " + ", ".join(no))
    if len({t.get("r") for t in T}) < len(T): W.append("реакции героя повторяются")
    return E, W


def audio(d):
    sp = d["who"]["sp"]; R = [(f"q{i}", t["q"]) for i, t in enumerate(d["turns"], 1)] + [(f"r{i}", t["r"]) for i, t in enumerate(d["turns"], 1)] + [("more", d["more"]), ("end", d["end"])]
    return {"lang": d["tl"], "items": [{"id": "talk_" + i, "lines": [{"sp": sp, "t": t}]} for i, t in R]}


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("--lint", action="store_true"); a.add_argument("--tts", action="store_true"); a.add_argument("--meta"); a.add_argument("--words"); x = a.parse_args()
    d = json.load(open(x.file, encoding="utf-8")); L = []
    if x.meta: L = [w["w"] for w in json.load(open(x.meta, encoding="utf-8")).get("words") or []]
    elif x.words:
        sys.path.insert(0, H); from lesson_publish import keys_words; L = [w["w"] for w in keys_words(x.words)]
    E, W = lint(d, L)
    for m in E: print("  ✗", m)
    for m in W: print("  ⚠", m)
    if E: sys.exit(1)
    if not W: print("Розмова: всё по правилам")
    if x.tts:
        o = os.path.dirname(os.path.abspath(x.file)); j = os.path.join(o, "talk_audio.json"); json.dump(audio(d), open(j, "w", encoding="utf-8"), ensure_ascii=False)
        sys.exit(subprocess.run([sys.executable, os.path.join(H, "lesson_tts.py"), j, "--out", os.path.join(o, "talk_audio")]).returncode)
