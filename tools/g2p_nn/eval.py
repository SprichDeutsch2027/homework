# Sprich-Stimme, Г1: замер модели чтения на тех же скрытых словах, что tools/ipa_test.py (сравнение «по звукам» — ipa_g2p.canon_cmp).
#   python3 tools/g2p_nn/eval.py de [/home/claude/g2p] [/home/claude/ipa]     → печатает и дописывает tools/g2p_nn/report_<язык>.txt
# Считает: модель одна; разложение Г0 (если слово раскладывается на известные части) + модель для остальных; модель на скрытых формах и на dev.
import os, sys, json, re, time, collections, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
from model import G2PModel, pad_batch, Ensemble
from ipa_g2p import canon_cmp as _canon_cmp, display, G2P, is_vowel
def canon_cmp(tl, s):
    """сравнение для замера: как ipa_g2p.canon_cmp, и у EN слоговые согласные = ə + согласная (abstraction -ʃən = -ʃn̩), как у DE.
    Только здесь: в ipa_build.py то же правило поменяло бы выбор варианта CMUdict у 9 словарных слов (wrestling)."""
    c = _canon_cmp(tl, s)
    if tl != "en": return c
    r = []
    for t in c:
        if t in ("n\u0329", "l\u0329", "m\u0329"): r += ["ə", t[0]]
        else: r.append(t)
    return r
tl = sys.argv[1]; WD = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/g2p"; ID = sys.argv[3] if len(sys.argv) > 3 else "/home/claude/ipa"
W = os.path.join(HERE, "..", "..", "words")
torch.set_num_threads(os.cpu_count() or 2)

def load_model(path=None):
    path = path or os.environ.get("CKPT") or os.path.join(WD, f"{tl}_ckpt.pt")
    if "," in path:     # CKPT=a.pt,b.pt — ансамбль (среднее вероятностей; словари у весов должны совпадать)
        L = [load_model(x) for x in path.split(",")]
        assert all(x[2].i2s == L[0][2].i2s and x[1].i2s == L[0][1].i2s for x in L), "разные словари у весов ансамбля"
        S = dict(L[0][3]); S["step"] = "+".join(str(x[3]["step"]) for x in L)
        return Ensemble([x[0] for x in L]), L[0][1], L[0][2], S
    if not os.path.exists(path): path = os.path.join(WD, f"{tl}_model.pt")
    S = torch.load(path, map_location="cpu", weights_only=False)
    m = G2PModel(**S["cfg"]); m.load_state_dict(S["model"]); m.eval(); return m, S["vin"], S["vout"], S

BEAM = int(os.environ.get("BEAM", "1"))
def predict(m, vin, vout, words, bs=500):
    R = []
    for k in range(0, len(words), bs):
        src = pad_batch([vin.enc_word(w) for w in words[k:k + bs]])
        R += [vout.dec_ph(y) for y in (m.beam(src, BEAM) if BEAM > 1 and not isinstance(m, Ensemble) else m.greedy(src))]
    return R

def ed(a, b):
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] != b[j - 1]))
    return d[len(b)]

def stress_pos(c):
    vs = [t for t in c if is_vowel(t)]
    return next((i for i, t in enumerate(vs) if t.startswith("ˈ")), None)

def rows(name):
    R = []
    for l in open(os.path.join(WD, f"{tl}_{name}.tsv")):
        p = l.rstrip("\n").split("\t")
        R.append((p[0], [p[1].split()] + ([a.split() for a in p[2].split("|")] if len(p) > 2 and p[2] else [])))
    return R

def score(items, preds):
    st = collections.Counter(); pe = pn = 0; bad = []
    for (w, golds), p in zip(items, preds):
        alts = [canon_cmp(tl, display(tl, g)) for g in golds]; got = canon_cmp(tl, display(tl, p)) if p else []
        ok = got in alts; st["n"] += 1; st["ok"] += ok
        st["stress"] += stress_pos(got) == stress_pos(alts[0]) or stress_pos(alts[0]) is None
        pe += min(ed(got, a) for a in alts); pn += len(alts[0])
        if not ok: bad.append(f"{w} {display(tl, golds[0])} → {display(tl, p)}")
    return st, pe / max(pn, 1), bad

def variants(words):
    """все принятые чтения слова: основные варианты Викисловаря (DE без региональных; EN — американские и без пометок) и варианты CMUdict.
    Нужны для честного замера: часть «ошибок» — второе законное чтение (Registrierung -gis-/-gɪs-, Curling ˈkøːɐ-/ˈkʊʁ-, luggage -ɪdʒ/-ədʒ)."""
    sys.path.insert(0, os.path.join(HERE, "..")); a = sys.argv; sys.argv = ["x", ID]
    import ipa_build; sys.argv = a
    want = set(words); V = collections.defaultdict(list)
    for l in open(os.path.join(ID, f"{tl}_wikt.jsonl")):
        o = json.loads(l)
        if o["w"] not in want or not o["i"]: continue
        ok = ipa_build.pick_de(o["i"])[1] if tl == "de" else ipa_build.pick_en(o["i"])[1]
        V[o["w"]] += ok
    if tl == "en":
        ipa_build.load_cmu()
        for w in want:
            V[w] += ipa_build.CMU_V.get(w.lower(), [])
    return {w: [canon_cmp(tl, x.strip("[]/ ")) for x in v if x] for w, v in V.items()}

REDUCED = {"en": {"ɪ": "ə", "ɛ": "ə"}, "de": {}}
def voice_eq(c):
    """«для голоса»: у EN безударные ɪ, ɛ = ə (на слух почти не различаются; CMUdict пишет их непоследовательно: AH0 / IH0 / EH0).
    У DE безударные гласные различаются на слух — не сливаем."""
    R = REDUCED[tl]
    return tuple(R.get(t, t) if not t.startswith(("ˈ", "ˌ")) else t for t in c)

def voice_alts(c):
    """эталон с двумя главными ударениями (CMUdict: henceforth, upstate) — засчитать любое одно из них главным."""
    idx = [i for i, t in enumerate(c) if t.startswith("ˈ")]
    if len(idx) < 2: return [voice_eq(c)]
    return [voice_eq([t.lstrip("ˈ") if (i in idx and i != k) else t for i, t in enumerate(c)]) for k in idx]

def pct(a, b): return "%.1f %%" % (100 * a / b) if b else "—"

def main():
    m, vin, vout, S = load_model(); rep = []
    P = lambda *a: (print(*a, flush=True), rep.append(" ".join(str(x) for x in a)))
    P(f"\n=== {tl.upper()} · модель: шаг {S['step']}{', луч ' + str(BEAM) if BEAM > 1 else ''}, параметров {sum(p.numel() for p in m.parameters()) / 1e6:.2f} млн, {time.strftime('%d.%m %H:%M')} ===")
    test = rows("test"); t0 = time.time(); pr = predict(m, vin, vout, [w for w, _ in test]); dt = time.time() - t0
    st, per, bad = score(test, pr)
    P(f"  скрытые слова словаря (2000), модель одна: верно {pct(st['ok'], st['n'])}; ударение {pct(st['stress'], st['n'])}; PER {per * 100:.1f} %;"
      f" {dt / len(test) * 1000:.1f} мс на слово (пакетом)")
    # разложение Г0 + модель: то же правило «спрятать слово и формы», что в ipa_test.py
    out = json.load(open(os.path.join(ID, f"{tl}_lex.json"))); base = out["base"]
    d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
    forms_of = collections.defaultdict(set)
    for f, i in d["F"].items():
        if isinstance(i, int) and i < len(d["L"]): forms_of[d["L"][i][0]].add(f)
    comb = []; how_n = collections.Counter(); how_ok = collections.Counter(); mod_ok_on = collections.Counter()
    for (w, golds), p in zip(test, pr):
        lw = w.lower(); hide = {lw} | {f.lower() for f in forms_of.get(w, ())}
        ex = lambda k, lw=lw, hide=hide: k.lower() in hide or (k.lower().startswith(lw) and len(k) <= len(lw) + 4) or \
                                         (lw.startswith(k.lower()) and len(lw) - len(k) <= 3 and len(k) >= len(lw) - 3)
        g = G2P(tl, base, exclude=ex)
        ipa, how = g.word(w)
        alts = [canon_cmp(tl, display(tl, x)) for x in golds]
        mok = canon_cmp(tl, display(tl, p)) in alts
        if ipa and how in ("lex", "spell", "comp"):
            how = "comp"
            cok = canon_cmp(tl, ipa) in alts; how_n["comp"] += 1; how_ok["comp"] += cok; mod_ok_on["comp"] += mok
            comb.append((w, golds, ipa))
        else:
            how_n["model"] += 1; how_ok["model"] += mok; comb.append((w, golds, display(tl, p)))
    ok = sum(canon_cmp(tl, ipa) in [canon_cmp(tl, display(tl, x)) for x in golds] for w, golds, ipa in comb)
    P(f"  разложение Г0 + модель: верно {pct(ok, len(comb))}; разложение {how_n['comp']} слов — верно {pct(how_ok['comp'], how_n['comp'])}"
      f" (модель на них же {pct(mod_ok_on['comp'], how_n['comp'])}); модель на остальных {how_n['model']} — {pct(how_ok['model'], how_n['model'])}")
    V = variants([w for w, _ in test]); okv = 0
    for (w, golds), p in zip(test, pr):
        got = canon_cmp(tl, display(tl, p)) if p else []
        okv += got in [canon_cmp(tl, display(tl, g)) for g in golds] + V.get(w, [])
    P(f"  то же, засчитывая любое принятое чтение (все варианты Викисловаря/CMUdict): верно {pct(okv, len(test))}")
    okg = 0
    for (w, golds), p in zip(test, pr):
        got = voice_eq(canon_cmp(tl, display(tl, p)) if p else [])
        okg += got in {tuple(x) for a in [canon_cmp(tl, display(tl, g)) for g in golds] + V.get(w, []) for x in voice_alts(a)}
    P(f"  для голоса (+ {'безударные ə/ɪ/ɛ не различаются, ' if tl == 'en' else ''}двойное главное ударение эталона — любое из двух): верно {pct(okg, len(test))}")
    if tl == "en":      # эталон из CMUdict или из Викисловаря (амер.) — у них разный стиль записи
        sys.path.insert(0, os.path.join(HERE, "..")); a = sys.argv; sys.argv = ["x", ID]; import ipa_build; sys.argv = a
        cmu = ipa_build.load_cmu(); by = collections.Counter()
        for (w, golds), p in zip(test, pr):
            k = "CMUdict" if (w in cmu or w.lower() in cmu) else "Викисловарь"
            by[k] += 1; by[k + "+"] += (canon_cmp(tl, display(tl, p)) if p else []) in [canon_cmp(tl, display(tl, g)) for g in golds]
        P("  по источнику эталона: " + "; ".join(f"{k} ({by[k]}) — {pct(by[k + '+'], by[k])}" for k in ("CMUdict", "Викисловарь")))
    long = [(it, p) for it, p in zip(test, pr) if len(it[0]) >= 9]
    st2, per2, _ = score([a for a, _ in long], [b for _, b in long])
    P(f"  длинные ≥ 9 букв ({st2['n']}): верно {pct(st2['ok'], st2['n'])}; PER {per2 * 100:.1f} %")
    fo = rows("forms"); stf, perf, badf = score(fo, predict(m, vin, vout, [w for w, _ in fo]))
    P(f"  скрытые формы (2000): верно {pct(stf['ok'], stf['n'])}; PER {perf * 100:.1f} %")
    dv = rows("dev")[:4000]; std, perd, _ = score(dv, predict(m, vin, vout, [w for w, _ in dv]))
    P(f"  dev (случайные слова Викисловаря/CMUdict, {std['n']}): верно {pct(std['ok'], std['n'])}; PER {perd * 100:.1f} %")
    P("  ошибки:", "; ".join(bad[:25]))
    open(os.path.join(HERE, f"report_{os.environ.get('TAG') or tl}.txt"), "a").write("\n".join(rep) + "\n")

if __name__ == "__main__":
    main()
