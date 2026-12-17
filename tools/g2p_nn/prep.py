# Sprich-Stimme, Г1: данные для обученной модели чтения (буквы → звуки).
#   python3 tools/g2p_nn/prep.py [/home/claude/ipa] [/home/claude/g2p]      (после tools/ipa_ex.py и tools/ipa_build.py; ~1 мин)
# Пишет <язык>_train.tsv, <язык>_dev.tsv (1 % случайных слов), <язык>_test.tsv (те же 2000 скрытых слов, что в tools/ipa_test.py),
#   <язык>_forms.tsv (те же 2000 скрытых форм). Строка: слово \t звуки через пробел (canon, ударение на гласной) [\t другие чтения через |].
# Из обучения убраны скрытые слова, все их формы и близкие слова (то же правило exclude, что в ipa_test.py: word+4 буквы, word−3 буквы).
# DE — de.wiktionary (основное чтение, ~0,8 млн слов и форм); EN — CMUdict (единый американский стандарт) + слова en.wiktionary с пометкой «амер.», которых нет в CMUdict.
# PSEUDO=en2,en3 — псевдоразметка (дистилляция, как в arXiv 1904.03446): слова en.wiktionary без американской транскрипции (в основном формы)
#   читают учителя — веса tools/g2p_nn/ckpt/<имя>_model.pt; берём только слова, где все учителя прочли одинаково; дописываем в <язык>_train.tsv
#   (dev и скрытые — только настоящие транскрипции; скрытые слова и их соседей не берём). PSEUDO_N=150000 — сколько слов дать учителям.
# EN_WIKT=0 — EN только CMUdict, без слов en.wiktionary (у них другой стиль записи: на эталоне из Викисловаря модель 52 % против 72 % на CMUdict, замер 07.12).
import json, os, random, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from ipa_g2p import canon
W = os.path.join(HERE, "..", "..", "words")
WD = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ipa"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/g2p"
WORD = {"de": re.compile(r"[A-Za-zÄÖÜäöüßéèêàâçëïôûñ'-]{2,32}"), "en": re.compile(r"[A-Za-z'-]{1,32}")}

def test_sets(rng):
    """точно повторяет выбор слов в tools/ipa_test.py (random.seed(7), тот же порядок вызовов)."""
    R = {}
    for tl in ("de", "en"):
        out = json.load(open(os.path.join(WD, f"{tl}_lex.json")))["out"]
        d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
        forms_of = collections.defaultdict(set)
        for f, i in d["F"].items():
            if isinstance(i, int) and i < len(d["L"]): forms_of[d["L"][i][0]].add(f)
        cand = [e[0] for e in d["L"] if e[0] in out and isinstance(out[e[0]], (str, list)) and
                not (out[e[0]] if isinstance(out[e[0]], str) else out[e[0]][0]).startswith("~") and re.fullmatch(r"[A-Za-zÄÖÜäöüß'-]+", e[0])]
        S = rng.sample(cand, 2000)
        F = [f for f in d["F"] if f in out and isinstance(out[f], str) and not out[f].startswith("~") and re.fullmatch(r"[A-Za-zÄÖÜäöüß'-]+", f)]
        F = rng.sample(F, 2000)
        R[tl] = (out, S, F, forms_of)
    return R

def pseudo(tl, rows, excluded, rng):
    """слова без транскрипции → чтение учителей (ансамбль весов из ckpt/); только где все учителя согласны."""
    import torch; sys.path.insert(0, HERE); from model import G2PModel, pad_batch
    torch.set_num_threads(os.cpu_count() or 2)
    T = []
    for n in [n for n in os.environ["PSEUDO"].split(",") if n.startswith(tl)]:     # учителя своего языка (en2, en3 …)
        S = torch.load(os.path.join(os.environ.get("PSEUDO_DIR") or os.path.join(HERE, "ckpt"), f"{n}_model.pt"), map_location="cpu", weights_only=False)
        m = G2PModel(**S["cfg"]); m.load_state_dict(S["model"]); m.eval(); T.append((m, S["vin"], S["vout"]))
    vin = T[0][1]; low = {w.lower() for w in rows}; cand = set()
    src = os.path.join(WD, f"{tl}_wikt.jsonl")
    for l in open(src):
        o = json.loads(l); w = o["w"]
        if tl == "en" and any(x.lower() in ("general-american", "us") for _, t in o["i"] for x in t): continue
        if tl == "de" and o["i"]: continue                 # DE: только слова без транскрипции
        if w.lower() in low or not WORD[tl].fullmatch(w) or (tl == "en" and w.isupper() and len(w) > 1): continue
        if any(c not in vin.s2i for c in w.lower()) or excluded(w): continue
        cand.add(w)
    cand = sorted(cand); rng.seed(13); rng.shuffle(cand); cand = cand[:int(os.environ.get("PSEUDO_N", "150000"))]
    cand.sort(key=len)                                   # пакеты из слов одной длины — быстрее
    R, t0 = [], __import__("time").time()
    for k in range(0, len(cand), 500):
        ch = cand[k:k + 500]; outs = []
        for m, vi, vo in T:
            outs.append([tuple(vo.dec_ph(y)) for y in m.greedy(pad_batch([vi.enc_word(w) for w in ch]))])
        for i, w in enumerate(ch):
            if all(o[i] == outs[0][i] for o in outs) and outs[0][i]: R.append((w, list(outs[0][i]), None))
        if k % 20000 == 0: print(f"  псевдоразметка {tl}: {k + len(ch)}/{len(cand)}, согласны {len(R)}, {(__import__('time').time() - t0) / 60:.1f} мин", flush=True)
    print(f"  псевдоразметка {tl}: учителей {len(T)}, слов {len(cand)}, согласны {len(R)} ({100 * len(R) / max(1, len(cand)):.1f} %)", flush=True)
    return R

def main():
    os.makedirs(OUT, exist_ok=True)
    rng = random.Random(); random.seed(7); R = test_sets(random)
    for tl in ("de", "en"):
        out, S, F, forms_of = R[tl]
        base = json.load(open(os.path.join(WD, f"{tl}_lex.json")))["base"]
        if tl == "en":      # только CMUdict: в base есть и слова en.wiktionary без пометки «амер.» (бывает британское чтение)
            import ipa_build; cmu = ipa_build.load_cmu(); base = {w: v for w, v in base.items() if w in cmu and base[w] == cmu[w]}
        hide, pre_long, pre_short = set(), set(), set()
        for w in S:
            lw = w.lower(); hide.add(lw); hide |= {f.lower() for f in forms_of.get(w, ())}
            pre_long.add(lw)                                   # k начинается с w и длиннее не больше чем на 4
            for n in range(max(1, len(lw) - 3), len(lw) + 1): pre_short.add(lw[:n])   # w начинается с k, k короче не больше чем на 3
        hide |= {f.lower() for f in F}
        def excluded(k):
            lk = k.lower()
            if lk in hide or lk in pre_short: return True
            return any(lk[:n] in pre_long for n in range(max(1, len(lk) - 4), len(lk) + 1))
        rows = {}; st = collections.Counter()
        for w, ipa in base.items():
            if not WORD[tl].fullmatch(w) or "…" in ipa or "..." in ipa: st["не слово"] += 1; continue
            c = canon(tl, ipa)
            if not c or len(c) > 40: st["пусто"] += 1; continue
            if excluded(w): st["скрыто"] += 1; continue
            if tl == "en" and w.isupper() and len(w) > 1: st["сокращение"] += 1; continue
            rows[w] = c
        if tl == "en" and os.environ.get("EN_WIKT", "1") != "0":      # слова en.wiktionary (амер.), которых нет в CMUdict — уже не в base; добавить
            for l in open(os.path.join(WD, "en_wikt.jsonl")):
                o = json.loads(l); w = o["w"]
                if w in rows or w.lower() in rows or not o["i"] or not WORD[tl].fullmatch(w) or excluded(w): continue
                us = [i for i, t in o["i"] if any(x.lower() in ("general-american", "us") for x in t)]
                if not us: continue
                c = canon("en", us[0])
                if c and len(c) <= 40: rows[w] = c; st["wikt"] += 1
        keys = sorted(rows); rng.seed(11); rng.shuffle(keys)
        nd = max(2000, len(keys) // 100)
        ps = pseudo(tl, rows, excluded, rng) if any(n.startswith(tl) for n in os.environ.get("PSEUDO", "").split(",") if n) else []
        if ps: st["псевдо"] = len(ps)
        def wr(name, items):
            with open(os.path.join(OUT, f"{tl}_{name}.tsv"), "w") as f:
                for w, c, alts in items: f.write(w + "\t" + " ".join(c) + ("\t" + "|".join(" ".join(a) for a in alts) if alts else "") + "\n")
        wr("dev", [(w, rows[w], None) for w in keys[:nd]])
        wr("train", [(w, rows[w], None) for w in keys[nd:]] + ps)
        def gold(w):
            v = out[w]; V = v if isinstance(v, list) else [v]
            V = [canon(tl, x.lstrip("~")) for x in V]
            return V[0], V[1:]
        wr("test", [(w, *gold(w)) for w in S])
        wr("forms", [(w, *gold(w)) for w in F])
        print(tl, "обучение", len(keys) - nd, "проверка", nd, dict(st))

if __name__ == "__main__":
    main()
