#!/usr/bin/env python3
"""Лучшая из записей — на место старой (24.12.2026, решение преподавателя 18:40 «Выложить эти записи на сайт сразу»).
   python3 tools/voice/best_apply.py choose FIX_DIR LISTEN_DIR OUT.json [POCKET_DIR…]  → что ставим: {путь: [файл, источник, цена новой, цена старой]}; OUT_left.json — плохо у всех (на добор)
   python3 tools/voice/best_apply.py put OUT.json                                    → копирует в words/audio, пополняет ex.json и v5.json (say.js играет их без замедления); потом tools/audio/push.py --push (ветка audio)
FIX_DIR — артефакты fix-<язык>-<часть> (голос v5, judge_*.json); LISTEN_DIR — listen_*.json нынешних записей (+ regop_<язык>.json рядом); POCKET_DIR — итоги best.py redo.
Правило: новая ставится, если её слово расслышали и она не хуже старой (− 0,05); при равной цене — новый голос. Pocket — только если v5 плоха."""
import glob, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", ".."); sys.path.insert(0, HERE)
def choose(fx, ls, out, *pk):
    from best_pick import load, price
    T, L, st = {}, {}, {}
    for tl in ("de", "en"):
        OLD = load(tl, ls); g = f"{ls}/regop_{tl}.json"
        if os.path.exists(g):
            for f, v in json.load(open(g)).items():
                if f in OLD: OLD[f]["gop"] = v
        PLAN = {x[4][3:]: x for p in glob.glob(f"{HERE}/fix_parts/part_{tl}_*.json") for x in json.load(open(p))}; NEW, SRC = {}, {}
        for d in glob.glob(f"{fx}/fix-{tl}-*"):
            for p in glob.glob(f"{d}/judge_*.json"):
                if p.endswith("_bad.json"): continue
                for o in json.load(open(p)).values():
                    f = o["f"][3:]; q = f"{d}/{o['f']}"
                    if os.path.exists(q) and os.path.getsize(q) > 1500: NEW[f] = o; SRC[f] = q
        PO, PS = {}, {}
        for d in pk:
            for p in glob.glob(f"{d}/**/redo_*_{tl}_*.json", recursive=True):
                kind = os.path.basename(p).split("_")[1]
                for f, x in json.load(open(p)).items():
                    for c in x["c"]:
                        k = f"{f}|{c[2]}"; PO[k] = {"t": x["t"], **c[3]}; PS[k] = f"{os.path.dirname(p)}/{kind}/{c[2]}"
        po = price({k: v for k, v in OLD.items() if k in PLAN}, tl); pn = price(NEW, tl); pp = price(PO, tl); B = {}
        for k, v in pp.items():
            f = k.split("|")[0]
            if f in PLAN and os.path.exists(PS[k]) and (f not in B or v[0] < B[f][0][0]): B[f] = (v, PS[k])
        n = dict(план=len(PLAN), готово=len(NEW), v5=0, pocket=0, старая=0, никакая=0)
        for f in PLAN:
            c = []      # (не расслышали, цена с надбавкой, цена, источник, файл)
            if f in pn: c.append((not pn[f][1], pn[f][0] - .05, pn[f][0], "v5", SRC[f]))
            if f in B: c.append((not B[f][0][1], B[f][0][0] + .3, B[f][0][0], "pocket", B[f][1]))
            if f in po: c.append((not po[f][1], po[f][0], po[f][0], "старая", None))
            if not c: n["никакая"] += 1; L[f"{tl}/{f}"] = PLAN[f]; continue
            b = min(c); old = po.get(f, (None,))[0]
            if b[0] and b[2] > 2.5: L[f"{tl}/{f}"] = PLAN[f]
            elif b[2] > 1: L[f"{tl}/{f}"] = PLAN[f]
            if b[4] and not (b[0] and b[2] > 2.5): T[f"{tl}/{f}"] = [b[4], b[3], b[2], old]; n[b[3]] += 1
            else: n["старая" if f in po else "никакая"] += 1
        print(tl, n)
    json.dump(T, open(out, "w"), ensure_ascii=False); json.dump(L, open(out[:-5] + "_left.json", "w"), ensure_ascii=False); print("ставим", len(T), "; ещё плохо", len(L), [x[1] for x in L.values()][:80])
def put(out):
    T = json.load(open(out)); A = f"{R}/words/audio"
    for f, x in T.items(): os.makedirs(os.path.dirname(f"{A}/{f}"), exist_ok=True); shutil.copy(x[0], f"{A}/{f}")
    for tl in ("de", "en"):
        e = f"{A}/{tl}/ex.json"; json.dump(sorted(set(json.load(open(e))) | {f[6:-4] for f in T if f.startswith(f"{tl}/ex/")}), open(e, "w"), separators=(",", ":"))      # 25.12: mp3 в main больше нет — список только пополняем
        p = f"{A}/{tl}/v5.json"; S = set(json.load(open(p))) if os.path.exists(p) else set()
        for f, x in T.items():
            if f[:2] == tl: (S.add if x[1] == "v5" else S.discard)(f[3:-4])
        json.dump(sorted(S), open(p, "w"), separators=(",", ":")); print(tl, "новым голосом", len(S))
if __name__ == "__main__": {"choose": choose, "put": put}[sys.argv[1]](*sys.argv[2:])
