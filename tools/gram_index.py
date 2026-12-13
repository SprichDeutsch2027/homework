#!/usr/bin/env python3
"""Лёгкий указатель тем «Грамматики» (words/data/gram/{de,en}.json и *_vs.json) для 📦 Архива (13.12: раздел «Грамматика» влит в Архив).
archive/gram.json: {"de": [{id, lv, t, ru, uk, d: число заданий тренировки, vs: 1 — сравнение тем}], "en": [...]}.
Запуск: python3 tools/gram_index.py [репо] — после tools/gram_build.py (его же вызывает tools/archive_build.py)."""
import json, os, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for tl in ("de", "en"):
    L = []
    for f, vs in ((f"{tl}.json", 0), (f"{tl}_vs.json", 1)):
        p = os.path.join(R, "words", "data", "gram", f)
        if not os.path.exists(p): continue
        for t in json.load(open(p, encoding="utf-8")):
            L.append({"id": t["id"], "lv": t.get("lv", ""), "t": t.get("t", ""), "ru": t.get("ru", ""), "uk": t.get("uk", ""), "d": len(t.get("drill") or []), "vs": vs})
    out[tl] = L
json.dump(out, open(os.path.join(R, "archive", "gram.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("archive/gram.json:", {k: len(v) for k, v in out.items()})
