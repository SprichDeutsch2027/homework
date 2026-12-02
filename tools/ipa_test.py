# Sprich-Stimme, Г0: замеры базы транскрипций и правил чтения.
#   python3 tools/ipa_test.py [/home/claude/ipa]       (после ipa_ex.py и ipa_build.py; ~2 мин)
# 1. Покрытие: у скольких слов словаря сайта (по уровням) есть транскрипция и откуда.
# 2. Правила на скрытых словах: берём слова с транскрипцией Викисловаря, прячем само слово и все его формы, считаем правилами, сравниваем.
#    Сравнение «по звукам»: без побочного ударения, равноценные варианты одинаковы (n̩ = ən, ɐ̯ = ʁ, долгота безударных) — ipa_g2p.canon_cmp.
#    Слово верно — все звуки и главное ударение совпали; PER — доля ошибок по звукам (расстояние правки / длина).
# 3. Контрольные случаи (омографы по переводу сайта, заимствования, составные слова).
# 4. Английский: совпадение Викисловаря (амер.) и CMUdict — проверка, что оба источника приведены к одному виду.
import json, os, random, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ipa_g2p import canon, canon_cmp, display, G2P, DeRules, is_vowel
W = os.path.join(HERE, "..", "words")
WD = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ipa"
LV = ["A1", "A2", "B1", "B2", "C1", "C2"]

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

def held_out(tl, lex, base, words, forms_of, rules_only=False):
    st = collections.Counter(); bad = []; per_e = per_n = 0
    for w in words:
        lw = w.lower(); hide = {lw} | {f.lower() for f in forms_of.get(w, ())}
        ex = lambda k, lw=lw, hide=hide: k.lower() in hide or (k.lower().startswith(lw) and len(k) <= len(lw) + 4) or \
                                         (lw.startswith(k.lower()) and len(lw) - len(k) <= 3 and len(k) >= len(lw) - 3)
        g = G2P(tl, base, exclude=ex)
        if rules_only:
            if tl != "de": continue
            ipa, how = display(tl, DeRules().word(w)), "rules"
        else:
            ipa, how = g.word(w)
        st["всего"] += 1
        if not ipa: st["не посчитано"] += 1; continue
        gold = canon_cmp(tl, lex[w] if isinstance(lex[w], str) else lex[w][0])
        alts = [canon_cmp(tl, x) for x in (lex[w] if isinstance(lex[w], list) else [lex[w]])]
        got = canon_cmp(tl, ipa)
        st["посчитано"] += 1; st[how] += 1
        ok = got in alts
        e = min(ed(got, a) for a in alts); per_e += e; per_n += len(gold)
        if ok: st["верно"] += 1; st["верно " + how] += 1
        if stress_pos(got) == stress_pos(gold) or (stress_pos(gold) is None): st["ударение"] += 1
        if not ok: bad.append((w, "".join(gold), ipa, how))
    return st, (per_e / per_n if per_n else 0), bad

def pct(a, b): return "%.1f %%" % (100 * a / b) if b else "—"

def main():
    random.seed(7)
    rep = []
    P = lambda *a: (print(*a), rep.append(" ".join(str(x) for x in a)))
    for tl in ("de", "en"):
        X = json.load(open(os.path.join(WD, f"{tl}_lex.json"))); out, base = X["out"], X["base"]
        d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
        P(f"\n=== {tl.upper()} ===")
        # 1. покрытие
        c = collections.Counter(); tot = collections.Counter()
        for e in d["L"]:
            w = e[0].split(" (")[0]; v = out.get(w); tot[e[1]] += 1
            if v is None: continue
            s = v if isinstance(v, str) else v[0]
            c[e[1], "rules" if s.startswith("~") else "wikt"] += 1
        for lv in LV:
            P(f"  покрытие {lv}: {pct(c[lv,'wikt'] + c[lv,'rules'], tot[lv])} (словарь {pct(c[lv,'wikt'], tot[lv])}, правила {c[lv,'rules']}) из {tot[lv]}")
        ab = sum(tot[l] for l in LV[:4]); aw = sum(c[l, k] for l in LV[:4] for k in ("wikt", "rules"))
        P(f"  покрытие A1–B2: {pct(aw, ab)}; всё: {pct(sum(c.values()), sum(tot.values()))}; формы: {pct(sum(1 for f in d['F'] if f in out), len(d['F']))}")
        # 2. скрытые слова
        forms_of = collections.defaultdict(set)
        for f, i in d["F"].items():
            if isinstance(i, int) and i < len(d["L"]): forms_of[d["L"][i][0]].add(f)
        cand = [e[0] for e in d["L"] if e[0] in out and isinstance(out[e[0]], (str, list)) and
                not (out[e[0]] if isinstance(out[e[0]], str) else out[e[0]][0]).startswith("~") and re.fullmatch(r"[A-Za-zÄÖÜäöüß'-]+", e[0])]
        S = random.sample(cand, 2000)
        st, per, bad = held_out(tl, out, base, S, forms_of)
        P(f"  скрытые слова словаря (2000): посчитано {pct(st['посчитано'], st['всего'])}; верно {pct(st['верно'], st['посчитано'])} из посчитанных;"
          f" ударение {pct(st['ударение'], st['посчитано'])}; PER {per*100:.1f} %")
        for how in ("comp", "rules", "spell", "lex"):
            if st[how]: P(f"     способ {how}: {st[how]} слов, верно {pct(st['верно ' + how], st[how])}")
        S2 = [w for w in S if len(w) >= 9]
        st2, per2, _ = held_out(tl, out, base, S2, forms_of)
        P(f"  длинные (≥ 9 букв, почти все составные; {len(S2)}): посчитано {pct(st2['посчитано'], st2['всего'])}; верно {pct(st2['верно'], st2['посчитано'])}; PER {per2*100:.1f} %")
        if tl == "de":
            st3, per3, bad3 = held_out(tl, out, base, S, forms_of, rules_only=True)
            P(f"  только правила чтения букв (без разложения): верно {pct(st3['верно'], st3['посчитано'])}; ударение {pct(st3['ударение'], st3['посчитано'])}; PER {per3*100:.1f} %")
        # формы: прячем только саму форму
        F = [f for f in d["F"] if f in out and isinstance(out[f], str) and not out[f].startswith("~") and re.fullmatch(r"[A-Za-zÄÖÜäöüß'-]+", f)
             and f.lower() not in {e[0].lower() for e in d["L"][:0]}]
        F = random.sample(F, 2000); stf = collections.Counter(); badf = []
        for f in F:
            g = G2P(tl, base, exclude=lambda k, lf=f.lower(): k.lower() == lf)
            ipa, how = g.word(f); stf["всего"] += 1
            if not ipa: continue
            stf["посчитано"] += 1
            if canon_cmp(tl, ipa) == canon_cmp(tl, out[f]): stf["верно"] += 1
            else: badf.append((f, out[f], ipa, how))
        P(f"  скрытые формы (2000): посчитано {pct(stf['посчитано'], stf['всего'])}; верно {pct(stf['верно'], stf['посчитано'])}")
        P("  примеры ошибок:", "; ".join(f"{w} {g} → {p} ({h})" for w, g, p, h in bad[:12]))
        P("  ошибки в формах:", "; ".join(f"{w} {g} → {p}" for w, g, p, h in badf[:8]))
    # 3. контрольные случаи: первое чтение — для значения из словаря сайта
    CTRL = {"de": {"modern": "moˈdɛʁn", "August": "aʊ̯ˈɡʊst", "Hochzeit": "ˈhɔxˌtsaɪ̯t", "wiederholen": "ˌviːdɐˈhoːlən", "übersetzen": "ˌyːbɐˈzɛtsn̩",
                   "Restaurant": "ʁɛstoˈʁɑ̃ː", "Bahnhof": "ˈbaːnˌhoːf", "Kaffee": "ˈkafe", "Orange": "oˈʁɑ̃ːʒə", "rasten": "ˈʁastn̩",
                   "Familie": "faˈmiːli̯ə", "Information": "ɪnfɔʁmaˈt͡si̯oːn", "Sitzplatzreservierung": "ˈzɪtsplatsʁezɛʁviːʁʊŋ"},
            "en": {"record": "ˈɹɛkɚd", "live": "lɪv", "read": "ɹid", "close": "kloʊz", "object": "əbˈdʒɛkt", "wind": "wɪnd", "use": "juz",
                   "house": "haʊs", "tear": "tɪɹ", "water": "ˈwɔtɚ"}}
    ok = n = 0
    for tl, M in CTRL.items():
        out = json.load(open(os.path.join(WD, f"{tl}_lex.json")))["out"]
        for w, exp in M.items():
            v = out.get(w); s = (v if isinstance(v, str) else v[0]) if v else ""
            good = canon_cmp(tl, s.lstrip("~")) == canon_cmp(tl, exp); n += 1; ok += good
            if not good: P("  контроль НЕ совпал:", tl, w, s, "ожидали", exp)
    P(f"\nконтрольные случаи: {ok}/{n}")
    # 4. Викисловарь (амер.) против CMUdict
    sys.path.insert(0, HERE); import ipa_build
    C = ipa_build.load_cmu(); A = ipa_build.load_wikt("en"); same = tot = 0; diff = []
    d = json.load(open(os.path.join(W, "data", "read", "en.json")))
    for e in d["L"]:
        w = e[0]
        if w not in A or w.lower() not in C: continue
        m = next((x["m"] for x in A[w] if x["m"]), None)
        if not m: continue
        V = [C[w.lower()]] + ipa_build.CMU_V.get(w.lower(), [])
        M = [y for x in A[w] for y in (x["ok"] or [x["m"]]) if y]
        tot += 1
        if any(canon_cmp("en", m) == canon_cmp("en", v) for v in V for m in M): same += 1
        elif len(diff) < 10: diff.append(f"{w} {m} / {C[w.lower()]}")
    P(f"EN: Викисловарь (амер.) = CMUdict у {pct(same, tot)} из {tot} слов словаря; расхождения: " + "; ".join(diff))
    open(os.path.join(HERE, "ipa_report.txt"), "w").write("\n".join(rep) + "\n")

if __name__ == "__main__":
    main()
