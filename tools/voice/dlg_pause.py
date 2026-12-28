# Sprich-Stimme (28.12, критерий 7): один диалог с паузами «как сейчас на сайте» и «живыми» — для прослушивания. Роли: чётные реплики — м, нечётные — ж.
#   python3 tools/voice/dlg_pause.py СПИСОК.json ПАПКА_М ПАПКА_Ж OUTDIR
import json, re, subprocess, sys, os
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from g3_guard import level
def gap(a, b):      # правило из начитки преподавателя: обычно ≈ 0,65 с; переспрос — чуть быстрее; раздумье — дольше; ответ на вопрос-выбор — быстрее
    if re.match(r"(hm+|na ja|tja|ähm|well|um)\b", b.lower()): return .9
    w = re.findall(r"\w+", b.split("?")[0].lower()) if "?" in b[:25] else []
    if w and len(w) <= 4 and set(w) <= set(re.findall(r"\w+", a.lower())): return .5      # 28.12: было .2 — у чтеца так лишь раз из четырёх
    return .4 if a.endswith("?") and " oder " in a else .65
def trim(x, sr):
    n = sr // 100; db = 20 * np.log10(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-6); on = np.flatnonzero(db > db.max() - 38); return x[max(0, on[0] - 2) * n:(on[-1] + 4) * n]
if __name__ == "__main__":
    L, dm, df, out = json.load(open(sys.argv[1])), *sys.argv[2:5]; L = [x for x in L if "_ld" in x[0]]; A = []
    for i, x in enumerate(L):
        g = "mf"[i % 2]; a, sr = sf.read(os.path.join((dm, df)[i % 2], x[0][:-1] + g + ".wav"), dtype="float32"); A.append(trim(level(a, sr), sr))
    P = [gap(a[1], b[1]) for a, b in zip(L, L[1:])]; print(P)
    for name, q in (("сейчас", [.45] * len(P)), ("живые", P)):
        z = np.concatenate([y for i, a in enumerate(A) for y in ([a] + ([np.zeros(int(q[i] * sr), "float32")] if i < len(P) else []))]); w = os.path.join(out, name + ".wav"); sf.write(w, z, sr); print(name, round(len(z) / sr, 1), "с")
