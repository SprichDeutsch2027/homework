# Sprich-Stimme, Г4 (28.12): проверка надстройки на свежих предложениях в настройках боевой озвучки — выбранная запись (qwen_cl) и средний дубль против base; ошибки в словах — списком.
#   python3 tools/voice/g3_ftval.py f|m HFEAT_DIR…   HFEAT_DIR — распакованные артефакты voice-human.yml (метка «base» обязательна)
import glob, json, os, sys
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g3_hsel import dist, NORMS
from g3_whisper_check import norm, wer
N, G = json.load(open(NORMS)), {}
for d in sys.argv[2:]:
    for f in glob.glob(f"{d}/*/feats.json"):
        for i, r in json.load(open(f)).items():
            if r["who"][-1] != sys.argv[1]: continue
            l, k = i.split("/"); k, _, t = k.partition("__")
            G.setdefault(l, {}).setdefault(k, {})[t or "best"] = (dist(r["f"], r["text"], N[r["tl"]]), wer(norm(r["text"]), norm(r["heard"])), r["text"], r["heard"])
L = sorted(G, key=lambda l: (l != "base", l)); K = sorted(k for k in G["base"] if all("best" in G[l].get(k, {}) for l in L)); A, B = {}, {}
for l in L:
    T = {k: [v for t, v in G[l][k].items() if t != "best"] for k in K}
    A[l] = np.array([np.mean([v[0] for v in T[k]]) for k in K]); B[l] = np.array([G[l][k]["best"][0] for k in K]); W = [v[1] == 0 for k in K for v in T[k]]
    p = lambda X: f"p {wilcoxon(X[l], X['base']).pvalue:.4f}, ближе у {int((X[l] < X['base']).sum())}" if l != "base" else ""
    print(f"{l}: n {len(K)} | средний {np.median(A[l]):.3f} {p(A)} | выбранный {np.median(B[l]):.3f} {p(B)} | слова: дубли {sum(W)}/{len(W)}, выбранный {sum(G[l][k]['best'][1] == 0 for k in K)}/{len(K)}")
    for k in K:
        b = G[l][k]["best"]
        if b[1]: print("    ", b[2], "→", b[3])
