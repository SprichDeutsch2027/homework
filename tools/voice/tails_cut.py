#!/usr/bin/env python3
"""Обрезка лишнего звука в конце записей (Pocket TTS «договаривал» «ма», «да»; находка — tools/voice/g2_check.py ветки voice-check). 23.12.2026.
   python3 tools/voice/tails_cut.py СПИСОК.json…   — по месту обрезки cut; без перекодирования (кадры mp3, 24 мс), поэтому качество то же.
Берём запись, только если звук на месте обрезки действительно тихий (пауза), иначе не трогаем. Отчёт — tools/voice/tails_cut.json."""
import json, os, subprocess, sys
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); os.chdir(R)
def pcm(p): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
def env(a, h=160): return np.array([np.sqrt(np.mean(a[i:i + h] ** 2) + 1e-12) for i in range(0, max(1, len(a) - h), h)])
rep = {"cut": [], "skip": []}
for f in sys.argv[1:]:
    d = json.load(open(f)); L = d if isinstance(d, list) else sum([v for v in d.values() if isinstance(v, list)], [])
    for e in L:
        if e.get("klass") not in (None, "хвост", "тихий") or not e.get("cut") or not os.path.exists(e["f"]): continue
        if " " in e.get("w", "") and e.get("klass") is None: rep["skip"].append([e["w"], "несколько слов"]); continue
        a = pcm(e["f"]); v = env(a); pk = v.max(); c = int(e["cut"] * 100)
        # пауза вокруг места обрезки: ищем самое тихое окно 60 мс в пределах cut −60…+200 мс
        W = [(v[k:k + 6].mean(), k) for k in range(max(0, c - 6), min(len(v) - 6, c + 20))]
        if not W: rep["skip"].append([e.get("w", e["f"]), "короткая"]); continue
        q, k = min(W)
        if q > pk * .04 or k < 12: rep["skip"].append([e.get("w", e["f"]), "нет паузы"]); continue
        t = (k + 3) * .01; tmp = e["f"] + ".tmp.mp3"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", e["f"], "-t", f"{t:.3f}", "-c", "copy", tmp], check=True); b = pcm(tmp)
        if not len(b) or abs(len(b) / 16000 - t) > .09: os.remove(tmp); rep["skip"].append([e.get("w", e["f"]), "длина"]); continue
        os.replace(tmp, e["f"]); rep["cut"].append([e.get("w", ""), e["f"], round(len(a) / 16000, 2), round(len(b) / 16000, 2)])
json.dump(rep, open("tools/voice/tails_cut.json", "w"), ensure_ascii=False, separators=(",", ":")); print("обрезано", len(rep["cut"]), "пропущено", len(rep["skip"]), rep["skip"][:12])
