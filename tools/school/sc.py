"""Сборка тем раздела «Школа» (words/data/school/<tl>/<класс>/<предмет>/<тема>.json).
S(...) — шаг: фраза ребёнку на простом немецком/английском, перевод ru/uk, «Объясни проще» ru/uk и «Ещё проще» ru/uk, анимация, кто говорит (0 учитель, 1 ученик).
Q(...) — задание проверки: вопрос, варианты, номер верного, объяснение ru/uk, анимация.
topic(...) пишет файл и ставит "ready": true в map.json. Проверка: в ru нет і ї є ґ, в uk нет ы э ё ъ, ok в пределах вариантов."""
import json, os, re
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words", "data", "school")
def S(say, ru, uk, e1ru, e1uk, e2ru, e2uk, anim=None, who=0):
    return {"say": say, "tr": {"ru": ru, "uk": uk}, "easy": [{"ru": e1ru, "uk": e1uk}, {"ru": e2ru, "uk": e2uk}], "anim": anim, "who": who}
def Q(q, opts, ok, ru, uk, anim=None):
    d = {"q": q, "opts": [str(o) for o in opts], "ok": ok, "why": {"ru": ru, "uk": uk}}
    if anim: d["anim"] = anim
    return d
def _chk(d):
    bad = []
    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "ru" and isinstance(v, str) and re.search(r"[іїєґІЇЄҐ]", v): bad.append(path + ".ru: " + v)
                if k == "uk" and isinstance(v, str) and re.search(r"[ыэёъЫЭЁЪ]", v): bad.append(path + ".uk: " + v)
                walk(v, path + "." + k)
        elif isinstance(x, list):
            for i, v in enumerate(x): walk(v, f"{path}[{i}]")
    walk(d, d["id"])
    for w in d["words"]:
        if re.search(r"[іїєґ]", w[1]): bad.append("word ru " + w[1])
        if re.search(r"[ыэёъ]", w[2]): bad.append("word uk " + w[2])
    for q in d["quiz"]:
        assert 0 <= q["ok"] < len(q["opts"]), q["q"]
        assert len(set(q["opts"])) == len(q["opts"]), q["q"]
    assert not bad, "\n".join(bad)
def topic(tl, g, subj, tid, t, ru, uk, cast, steps, words, quiz):
    d = {"id": tid, "t": t, "ru": ru, "uk": uk, "subj": subj, "g": g, "cast": cast, "steps": steps, "words": [list(w) for w in words], "quiz": quiz}
    _chk(d)
    p = os.path.join(W, tl, str(g), subj); os.makedirs(p, exist_ok=True)
    json.dump(d, open(os.path.join(p, tid + ".json"), "w"), ensure_ascii=False, indent=1)
    mp = os.path.join(W, "map.json"); m = json.load(open(mp)); hit = False
    for G in m[tl]["grades"]:
        if G["g"] != g: continue
        for s in G["subjects"]:
            if s["id"] != subj: continue
            for x in s["topics"]:
                if x["id"] == tid: x["ready"] = True; hit = True
    assert hit, (tl, g, subj, tid)
    json.dump(m, open(mp, "w"), ensure_ascii=False, indent=1)
    print("ok", tl, g, subj, tid, len(steps), "шагов", len(quiz), "заданий")
