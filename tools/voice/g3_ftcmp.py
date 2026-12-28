# Sprich-Stimme, Г4 (28.12): стало ли лучше после дообучения — одни и те же проверочные предложения без обучения (base) и с надстройками. Среда Claude, ≈ 1,5 с на запись; HF Whisper small, ECAPA, DNSMOS.
#   pip install faster-whisper soundfile scipy praat-parselmouth speechmos onnxruntime speechbrain torch
#   python3 tools/voice/g3_ftcmp.py collect OUT de f СПИСОК.json base=DIR[,DIR…] sft=DIR …   DIR — распакованные артефакты (в них qwen_cl/meta_<язык>.json и qwen_cl_all/); сопоставление — по тексту
#   python3 tools/voice/g3_human.py feats OUT/items.json OUT/feats.json
#   python3 tools/voice/g3_ftcmp.py prosody OUT        расстояние до человека: средний дубль (сама модель) и выбранный (после отбора); слова, высота, концы фраз
#   python3 tools/voice/g3_ftcmp.py sound OUT de f     чистота (sig, bak, ovrl, p808) и тот ли голос (ECAPA)
# Без обучения: DE ж — hs6_de 52147766029 + calm_de 52126478001; EN м — hs6_en + calm_en (те же); DE м — hs6_de + hum_de 52116995253 (образец v5 = v6).
import glob, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

def collect(out, tl, g, lst, *sets):
    T = {x[1]: x[0] for x in json.load(open(lst)) if x[2] == g}; I = []
    for s in sets:
        lab, _, dirs = s.partition("="); od = os.path.join(out, "wav", lab); os.makedirs(od, exist_ok=True); seen = set()
        for d in [q for p in dirs.split(",") for q in sorted(glob.glob(p))]:
            for k, v in json.load(open(f"{d}/qwen_cl/meta_{tl}.json")).items():
                if not isinstance(v, dict) or v.get("text") not in T or v.get("voice", g) != g or v["text"] in seen: continue
                seen.add(v["text"])
                for n, p in enumerate(sorted(glob.glob(f"{d}/qwen_cl_all/{k}__*.wav"))):
                    i = f"{T[v['text']]}__{n}"; q = f"{od}/{i}.wav"
                    if not os.path.exists(q): os.symlink(os.path.abspath(p), q)
                    I.append({"id": f"{lab}/{i}", "tl": tl, "text": v["text"], "src": q, "who": f"{lab}_{g}", "pair": T[v["text"]], "kind": lab})
        print(lab, len(seen), "из", len(T))
    json.dump(I, open(os.path.join(out, "items.json"), "w"), ensure_ascii=False)

def prosody(out):
    from g3_hsel import dist, NORMS, SEL
    from g3_whisper_check import norm, wer
    from scipy.stats import wilcoxon
    F, N, G = json.load(open(os.path.join(out, "feats.json"))), json.load(open(NORMS)), {}
    for i, r in F.items():
        l, k = i.split("__")[0].split("/"); G.setdefault(l, {}).setdefault(k, []).append((dist(r["f"], r["text"], N[r["tl"]]), dist(r["f"], r["text"], N[r["tl"]], SEL), wer(norm(r["text"]), norm(r["heard"])), r["f"], r["text"]))
    labs = sorted(G, key=lambda x: (x != "base", x)); ks = [k for k in G["base"] if all(k in G[l] for l in labs)]; md = lambda v: round(float(np.nanmedian(v)), 3); A, B = {}, {}
    for l in labs:
        A[l] = np.array([np.mean([t[0] for t in G[l][k]]) for k in ks]); al = [t for k in ks for t in G[l][k]]
        B[l] = np.array([min([t for t in G[l][k] if t[2] <= min(u[2] for u in G[l][k])], key=lambda t: t[1])[0] for k in ks]); g = lambda q, e: md([t[3][q] for t in al if t[4][-1] == e and q in t[3]])
        print(f"{l:8s} предложений {len(ks)} | средний дубль {md(A[l])} | выбранный {md(B[l])} | слова верно {np.mean([t[2] == 0 for t in al]):.3f} | высота {md([t[3]['f0'] for t in al])} | темп {md([t[3]['rate'] for t in al])} | конец . {g('end', '.')} ? {g('end', '?')} ! {g('end', '!')} | движение {md([t[3]['move'] for t in al])} | размах {md([t[3]['rng'] for t in al])}"
              + ("" if l == "base" else f" | средний ближе у {int((A[l] < A['base']).sum())}, p {wilcoxon(A[l], A['base']).pvalue:.4f}; выбранный у {int((B[l] < B['base']).sum())}, p {wilcoxon(B[l], B['base']).pvalue:.4f}"))

def sound(out, tl, g):
    import torch, g3_spk; from g3_mos import score
    torch.set_num_threads(2); M = g3_spk.load_model(); ref = g3_spk.emb(M, f"{HERE}/g3_ref/v6/ref_{tl}_{g}.wav")[0]; base = None
    for l in sorted(os.listdir(os.path.join(out, "wav")), key=lambda x: (x != "base", x)):
        P = sorted(glob.glob(f"{out}/wav/{l}/*__0.wav")); m = [x for x in map(score, P) if x]; E = np.array([g3_spk.emb(M, p)[0] for p in P])
        if base is None: base = E.mean(0) / np.linalg.norm(E.mean(0))
        print(l, len(P), "чистота", np.round(np.median(np.array([[float(y) for y in (x.values() if isinstance(x, dict) else x)] for x in m]), 0), 2), "| голос: к образцу", round(float(np.median(E @ ref)), 3), "к голосу без обучения", round(float(np.median(E @ base)), 3), flush=True)

if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
