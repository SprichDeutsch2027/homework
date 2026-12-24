#!/usr/bin/env python3
"""Уборка записей (hear.py sweep): python3 tools/test/hear_sweep_test.py — на выдуманной папке."""
import datetime, importlib.util, json, os, shutil, sys, tempfile
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "kern_hear")); K = tempfile.mkdtemp(); os.makedirs(K + "/tools"); shutil.copy(R + "/hear.py", K); shutil.copy(R + "/kernlib.py", K + "/tools"); sys.argv = ["hear.py"]
s = importlib.util.spec_from_file_location("hear", K + "/hear.py"); h = importlib.util.module_from_spec(s); s.loader.exec_module(h); bad = 0
def ck(c, m, x=""):
    global bad; bad += 0 if c else 1; print("✓" if c else "✗", m, "" if c else x)
def day(n): return (h.now() - datetime.timedelta(days=n)).strftime("%Y-%m-%d")
def put(d, f, L=None):
    p = os.path.join(K, d, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write("".join(json.dumps(x) + "\n" for x in L) if L is not None else "zzz")
for n in (0, 2, 5, 40, 70):
    D = day(n)
    for i in ("raw", "tr", "fx", "new"): put("clips/" + D, f"{D}_{i}.m4a")
    for i in ("t1", "t2"): put("audio/" + D, f"{D}_{i}.m4a")
    put("data/" + D, "a.night", [{"id": f"{D}_{i}"} for i in ("raw", "tr", "fx")]); put("data/" + D, "a.tchx", [{"id": f"{D}_t1"}]); put("data/" + D, "a.jsonl", [{"id": f"{D}_raw", "text": "x"}])
put("clips", ".DS_Store"); put("audio", ".DS_Store"); put("", "fixes.jsonl", [{"id": day(n) + "_fx", "ok": 1} for n in (0, 2, 5, 40, 70)])
h.KL.samples = lambda K, days=None, **k: [{"clip": d + "_tr"} for d in days]
n, size = h.sweep(); left = lambda r, n: sorted(f.split("_")[1][:-4] for f in os.listdir(f"{K}/{r}/{day(n)}")) if os.path.isdir(f"{K}/{r}/{day(n)}") else []
ck(all(left("clips", x) == ["fx", "new", "raw", "tr"] and left("audio", x) == ["t1", "t2"] for x in (0, 2)), "последние 3 дня не тронуты"); ck(left("clips", 5) == ["fx", "new", "tr"], "разобранное удалено; поправка, учебная фраза и неразобранное остались", left("clips", 5)); ck(left("audio", 5) == ["t2"], "нерасшифрованная речь преподавателя ждёт", left("audio", 5))
ck(left("clips", 70) == ["fx"] and left("audio", 70) == [], "после 60 дней — только поправки", (left("clips", 70), left("audio", 70))); ck(all(os.path.isfile(f"{K}/data/{day(x)}/a.{e}") for x in (5, 70) for e in ("night", "tchx", "jsonl")), "тексты целы"); ck(h.sweep() == (0, 0), "второй раз удалять нечего")
def boom(*a, **k): raise RuntimeError("x")
put("clips/" + day(5), day(5) + "_raw.m4a"); h.KL.samples = boom; h.sweep(); ck("raw" in left("clips", 5), "не знаем, что нужно, — не удаляем")
print("ИТОГ:", "всё прошло" if not bad else f"ошибок {bad}"); sys.exit(bad > 0)
