#!/usr/bin/env python3
"""📚 «Читай далі» (23.12.2026, решение преподавателя: пассивный запас): текст после урока с озвучкой, на словах темы, которые в урок не вошли.
Страница одна на все уроки — lesen.html?l=<slug>; у урока — lessons/<slug>/read.json и read_1.mp3 … (по абзацам).

  python3 homework_site/tools/read_build.py read.json --lint [--words keys1.md | --meta lessons/<slug>/meta.json]   проверка текста (секунды)
  python3 homework_site/tools/read_build.py read.json --tts                                                        озвучка: папка read_audio (в фоне, ≈20 с на абзац)
  python3 homework_site/tools/lesson_publish.py --repo homework_site --id <id> --read read.json --push               выкладка (mp3 берутся из read_audio рядом)

read.json: tl, level, title (на изучаемом языке), sub (одна строка на L1), p — абзацы [{"sp": "f|m", "s": [[предложение, перевод], …]}],
words — [слово с артиклем, перевод, форма из текста], q — [вопрос, [верный, неверный, неверный]], comp — [часть, часть, сложное слово, перевод, [2 неверных]],
act — 8 [сочетание урока, перевод]. Правила содержания — tools/uebungen/REGELN.md, раздел 5."""
import argparse, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
LEN = {"Starter": (40, 80), "A1": (100, 170), "A2": (180, 280), "B1": (270, 390), "B2": (330, 470), "C1": (380, 560)}
NEW = {"Starter": (3, 5), "A1": (6, 9), "A2": (8, 12), "B1": (8, 13), "B2": (9, 14), "C1": (9, 15)}
SENT = {"Starter": 7, "A1": 10, "A2": 15, "B1": 20, "B2": 25, "C1": 30}
CYR = re.compile("[А-Яа-яЁёІіЇїЄєҐґ]")


def lint(d, lesson=()):
    E, W = [], []; lv = d.get("level", "A2"); S = [s for p in d["p"] for s in p["s"]]; t = " ".join(s[0] for s in S); n = len(re.findall(r"[^\W\d_]+", t))
    a, b = LEN.get(lv, LEN["A2"])
    if not a <= n <= b: W.append(f"длина текста {n} слов, норма {lv} — {a}–{b}")
    for s in S:
        if len(s) != 2 or not s[1].strip(): E.append(f"нет перевода: {s[0][:50]}")
        if CYR.search(s[0]): E.append(f"кириллица в тексте: {s[0][:50]}")
        for x in re.split(r"(?<=[.!?])[“\"]?\s+", s[0]):
            if len(x.split()) > SENT.get(lv, 15) + 3: W.append(f"длинное предложение ({len(x.split())} слов): {x[:60]}…")
    a, b = NEW.get(lv, NEW["A2"]); ws = d["words"]
    if not a <= len(ws) <= b: W.append(f"новых слов {len(ws)}, норма {lv} — {a}–{b}")
    if len(ws) > .075 * n: W.append(f"новых слов {100 * len(ws) / n:.0f} % текста — больше 7 % уже трудно понять без словаря")
    for w in ws:
        if len(w) != 3 or w[2] not in t: E.append(f"формы «{w[-1]}» нет в тексте"); continue
        if sum(w[2] in s[0] for s in S) and any(sum(x[2] in s[0] for x in ws if len(x) == 3) > 2 for s in S if w[2] in s[0]): W.append(f"в предложении с «{w[2]}» больше двух новых слов")
    core = lambda w: re.sub(r"^(der|die|das|sich|the|a|to) ", "", re.sub(r"\([^)]*\)", "", w)).strip().lower()
    L = {core(w) for w in lesson}
    for w in ws:
        if core(w[0]) in L: E.append(f"«{w[0]}» уже было в уроке — новые слова берутся из остатка темы")
    if L:
        sys.path.insert(0, os.path.join(H, "lexicon")); import word_count as wc
        T = [x.lower() for x in re.findall(r"[A-Za-zÄÖÜäöüß]+", t)]; back = [w for w in lesson if wc.key(w) and wc.hits(wc.key(w), T)]
        if len(back) < 5: W.append(f"слов урока в тексте {len(back)}, нужно не меньше 5: {', '.join(back)}")
        else: print(f"слова урока в тексте: {len(back)} — {', '.join(back)}")
    for q in d["q"]:
        if len(q[1]) != 3 or len(set(q[1])) != 3: E.append(f"вопрос «{q[0]}»: нужно 3 разных ответа")
        elif len(q[1][0].split()) > 1.7 * max(len(x.split()) for x in q[1][1:]): W.append(f"вопрос «{q[0]}»: верный ответ заметно длиннее")
    if len(d["q"]) != 3: E.append("нужно 3 вопроса")
    for c in d.get("comp", []):
        if len(c) != 5 or len(c[4]) != 2: E.append(f"сложное слово {c[:3]}: нужно 2 неверных перевода")
    if d.get("comp") and len(d["comp"]) != 4: W.append("сложных слов обычно 4")
    if len(d["act"]) != 8 and lv != "Starter": W.append(f"в «Закрой и вспомни» {len(d['act'])} сочетаний, норма 8")
    print(f"текст {n} слов, новых {len(ws)} ({100 * len(ws) / n:.1f} %)"); return E, W


def audio(d): return {"lang": d["tl"], "items": [{"id": f"read_{i}", "long": True, "lines": [{"sp": p.get("sp", "f"), "t": " ".join(s[0] for s in p["s"])}]} for i, p in enumerate(d["p"], 1)]}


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
    if x.tts:
        o = os.path.dirname(os.path.abspath(x.file)); j = os.path.join(o, "read_audio.json"); json.dump(audio(d), open(j, "w", encoding="utf-8"), ensure_ascii=False)
        sys.exit(subprocess.run([sys.executable, os.path.join(H, "lesson_tts.py"), j, "--out", os.path.join(o, "read_audio")]).returncode)
