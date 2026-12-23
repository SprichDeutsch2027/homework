#!/usr/bin/env python3
"""🎄 «Мій запас слів» (23.12.2026, решение преподавателя): банк слов проверки → words/data/wortschatz/{de,en}.json.
Источник — de.txt и en.txt рядом (по 40 слов на уровень, 10 несуществующих). Страница — wortschatz.html + wortschatz.js.
Сборка: python3 tools/wortschatz/build.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "..", "..", "words", "data", "wortschatz")
# близкие по смыслу пары соседних уровней: не ставить друг другу в неверные варианты
SYN = {"de": "letztendlich schlussendlich|überwältigend unvorstellbar|aufpassen betreuen|warnen erschrecken|Vermieter Eigentümer|Nachricht Angabe|klauen stehlen|schrecklich komisch",
       "en": "joyous delightful|plentiful ample|adequate ample|reserved modest|reserved calm|vary switch|cope overcome|recover cope|approval endorse|sham junk|dire severe|beautiful delightful"}
for tl in ("de", "en"):
    B = {k: [] for k in ("A1", "A2", "B1", "B2", "C1", "C2", "ICE")}
    for l in open(os.path.join(H, tl + ".txt"), encoding="utf-8"):
        if not l.strip() or l[0] == "#": continue
        lv, c, w, uk, ru, s = [x.strip() for x in l.rstrip("\n").split("|")]
        if lv != "ICE": assert uk and ru and len(re.findall(r"\[[^\[\]]+\]", s)) == 1, l
        B[lv].append([c, w, uk, ru, s])
    assert all(len(v) == (10 if k == "ICE" else 40) for k, v in B.items()), {k: len(v) for k, v in B.items()}
    ws = {re.sub(r"^(der|die|das|sich) ", "", x[1]) for v in B.values() for x in v}
    B["SYN"] = [q.split() for q in SYN[tl].split("|")]; assert all(w in ws for q in B["SYN"] for w in q), [w for q in B["SYN"] for w in q if w not in ws]
    json.dump(B, open(os.path.join(O, tl + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(tl, {k: len(v) for k, v in B.items()})
