#!/usr/bin/env python3
"""Предложения и сочетания уроков → тренажёр (27.12.2026, преподаватель: «убедись, что к словам подтягиваются выражения и предложения … из сгенерированных уроков тоже»).
   python3 tools/lsn_ex.py [адрес урока …]      → lessons/<адрес>/ws.json; без адреса — все уроки. Зовёт lesson_publish.py при каждой выкладке.
   python3 tools/lsn_ex.py --need out.txt       → предложения и сочетания, которым не хватает перевода (слова, у которых меньше трёх примеров)
ws.json: {"w": {ключ слова: [[предложение, начало формы, длина, uk, ru], … ≤4]}, "c": {ключ слова: [[сочетание, uk, ru], … ≤3]}}
Источники: переводы урока (упражнения на перевод, «Читай далі», словарь коллажа), текст и упражнения с пропусками (ответы вставлены из check.json), сочетания из 1.2 и подчёркнутые в тексте (data-k).
Перевод на второй язык и недостающие — tools/ex/lsn_tr.txt: «предложение | uk | ru». Без перевода предложение в файл не попадает: машинный перевод сайта для него слишком слаб (27.12)."""
import collections, glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lesson_check import decode
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CY = re.compile(r"[а-яіїєґё]", re.I); TOK = re.compile(r"[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+)*"); ART = re.compile(r"^(der|die|das|to|the|an?|sich)\s+", re.I)
SM = set("sich mich dich uns euch mir dir jemanden jemandem jemand etwas man der die das den dem des ein eine einen einem einer to the a an be someone something somebody your my his her sb sth oneself".split())
FUN = {"de": set("in im am an auf zu zum zur mit von vom bei beim für um über unter vor nach aus durch gegen ohne ans ins".split()), "en": set("in on at to for of with from by about into up out off over".split())}
PRE = re.compile(r"^(ab|an|auf|aus|bei|ein|fest|her|hin|los|mit|nach|statt|teil|um|vor|weg|weiter|zu|zurück|zusammen|vorbei|kennen|frei|fern|heraus|herunter|hinunter|durch)(?=[a-zäöüß]{4,}$)")
GAP = r'<span class="gap(?! l)[^"]*"[^>]*>(?:(?!<span).)*?</span>'
F, L = {}, {}
for tl in ("de", "en"):
    F[tl], L[tl] = {}, {}
    for f in glob.glob(f"words/data/tr2/{tl}/f*.json"): F[tl].update(json.load(open(f)))
    for f in glob.glob(f"words/data/tr2/{tl}/l*.json"): L[tl].update(json.load(open(f)))


def clean(w):      # то же, что SdBrain.clean
    s = re.sub(r"^\(sich\)\s*", "sich ", str(w or ""), flags=re.I); s = re.sub(r"\s*/[^/]*[ˈˌəɪʊɔæɑɛʌθðŋʃʒɡːɚɝɜɒ][^/]*/.*$", "", s); s = re.sub(r"\s/[^/]+/(?=\s|$).*$", "", s); s = re.sub(r"\s*(?:→|\s[—–]\s).*$", "", s).replace("°", "")
    s = re.sub(r"\s*\([^)]*\)?", " ", s); s = re.sub(r"\s*\+\s*(?:D|A|G|Dat|Akk|Gen|Dativ|Akkusativ|Genitiv)\b\.?", " ", s, flags=re.I); return re.sub(r"\s*…$", "", re.sub(r"\s+", " ", s)).strip() or str(w).strip()


key = lambda w: clean(w).lower()
bare = lambda w: ART.sub("", key(w)).strip()


def lems(w, tl):
    v = F[tl].get(w.lower().replace("’", "'")); v = [] if v is None else [x for x in v if x >= 0] if isinstance(v, list) else [v]
    return {L[tl][str(x)][0].lower() for x in v if str(x) in L[tl]} | {w.lower()}


LC = {}
def find(k, s, tl):      # где в предложении стоит слово или сочетание (в любой форме): (начало, длина) или None
    M = list(TOK.finditer(s)); Ls = LC.get((tl, s)) or LC.setdefault((tl, s), [lems(m.group(), tl) for m in M]); parts = [p for p in re.split(r"[\s/]+", re.sub(r"[.!?,…]", "", k.lower())) if p]
    if len(parts) == 1:
        hit = [i for i, l in enumerate(Ls) if k.lower() in l]
        if len(hit) == 1: return M[hit[0]].start(), len(M[hit[0]].group())
        m = None if hit or tl != "de" else PRE.match(k.lower())
        if m:
            b = k.lower()[m.end():]
            for i in [i for i, l in enumerate(Ls) if b in l]:
                for j in [j for j, x in enumerate(M) if x.group().lower() == m[1] and j > i]:
                    if j == len(M) - 1 or re.match(r"\s*[,.!?;:]|\s+(und|oder|aber|denn)\b", s[M[j].end():]): return M[i].start(), len(M[i].group())
        return None
    core = [p for p in parts if p not in SM and p not in FUN[tl]]; at = []
    if not core or len(parts) > 7: return None
    for p in core:
        h = [i for i, l in enumerate(Ls) if (p in l or (lems(p, tl) - {p}) & l) and i not in at]
        if not h: return None
        at.append(h[0])
    fn = [p for p in parts if p in FUN[tl]]
    if fn and not any(m.group().lower() in fn for m in M): return None
    a, z = min(at), max(at); return (M[a].start(), M[z].end() - M[a].start()) if z - a <= len(parts) + 4 else None


txt = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()
def sents(t): return [x.strip(" —–-■▲") for x in re.split(r"(?<=[.!?…])[\"“”»]?\s+(?=[„\"«A-ZÄÖÜ—■▲])", t) if x.strip()]
def good(z): return not CY.search(z) and bool(re.search(r"[.!?]$", z)) and 4 <= len(z.split()) <= 14 and len(z) <= 105 and not re.search(r"[\[\]_…/→=]|\(|— |[①-⑳]|[\U0001F000-\U0001FAFF☀-➿]", z) and z.count("„") == len(re.findall("[“”]", z))


def exs(d):
    X = {}
    for p in sorted(glob.glob(d + "part?.html")):
        s = re.sub(r"<(style|svg|script)\b.*?</\1>", "", open(p, encoding="utf-8").read(), flags=re.S); P = [(m.start(), m[1]) for m in re.finditer(r'<div class="ex(?: [^"]*)?"[^>]*><h2>(?:(?!</h2>).)*?class="num">([\dПA-Z.]+)</span>', s, re.S)] + [(len(s), "")]
        for i, (a, n) in enumerate(P[:-1]): X[n] = s[a:P[i + 1][0]]
    return X


def lesson(slug):
    """→ meta, язык, пары [(предложение, перевод)], предложения без перевода, сочетания"""
    d = f"lessons/{slug}/"; m = json.load(open(d + "meta.json")); tl = "en" if re.match(r"(en|be)\d|en_", slug) else "de"; pair, mono, col = [], [], []; X = exs(d)
    try: c = decode(json.load(open(d + "check.json")), slug)["ex"]
    except Exception: c = {}
    for n, e in c.items():
        h, A = X.get(n, ""), [a.get("a", "") if isinstance(a.get("a", ""), str) else "" for a in e.get("a") or []]
        if e.get("m") == "match" and n == "1.2":
            l = {i: txt(re.sub(r'<span class="emo">.*?</span>', "", x, flags=re.S)) for i, x in re.findall(r'<div><span class="n">(\d+)\.</span>(.*?)</div>', h, re.S)}; r = {i: txt(x) for i, x in re.findall(r'<div><span class="n">([a-z])\.</span>(.*?)</div>', h, re.S)}
            for i, a in enumerate(A):
                z = f"{l.get(str(i + 1), '')} {r.get(a, '')}".strip()
                if a in r and str(i + 1) in l and not CY.search(z) and "…" not in z and 2 <= len(z.split()) <= 8 and not re.search(r"[.!?]$", z): col.append(z)
            continue
        if e.get("m") != "items" or not h: continue
        its = [txt(re.sub(r'<span class="n">.*?</span>|<span class="gap.*', "", x, flags=re.S)) for x in re.findall(r'<p[^>]*>\s*(<span class="n">.*?)</p>', h, re.S)]
        if len(its) == len(A):
            for q, a in zip(its, A):
                if CY.search(q) and good(a) and not TOK.search(re.sub(r"\([^)]*\)", "", q)): pair.append((a, re.sub(r"\s*\([^)]*\)", "", q)))
        mono += [z for a in A for z in sents(a)]
        body = re.sub(r'<p class="task">.*?</p>', "", re.split(r'<div class="side"', h)[0], flags=re.S); G = re.findall(GAP, body, re.S)
        if G and len(G) == len(A) and not any(CY.search(a) or len(a) > 45 or "/" in a for a in A):
            it = iter(A); body = re.sub(GAP, lambda _: next(it), body, flags=re.S); body = re.sub(r'<span class="(?:n|who|sn|hl-[cvqx]|au-[a-z]|hint|h)"[^>]*>.*?</span>', " ", body, flags=re.S)
            for p in re.findall(r"<p\b[^>]*>(.*?)</p>", body, re.S):
                t = re.sub(r"\((?:[^()]*[а-яіїєґё][^()]*|\d+)\)", "", txt(p)); mono += sents(re.sub(r"\s+([.,!?])", r"\1", re.sub(r"\s+", " ", t)).strip(" —–-■▲"))
    for h in X.values(): col += [z for z in (html.unescape(a).strip() for a in re.findall(r'data-k="([^"]+)"', h)) if 2 <= len(z.split()) <= 7 and not CY.search(z)]
    if os.path.exists(d + "read.json"): pair += [(s[0], s[1]) for p in json.load(open(d + "read.json"))["p"] for s in p["s"]]
    pair += [(w["ex"], w["ext"]) for w in m.get("words") or [] if w.get("ex") and w.get("ext")]
    return m, tl, [p for p in dict.fromkeys(pair) if not CY.search(p[0])], [z for z in dict.fromkeys(mono) if good(z)], list(dict.fromkeys(col))


TR = {}; NEED, NCOL, ZERO = 2, 1, []
def load_tr():
    for l in open("tools/ex/lsn_tr.txt", encoding="utf-8") if os.path.exists("tools/ex/lsn_tr.txt") else []:
        p = [x.strip() for x in l.split(" | ")]
        if l[0] != "#" and len(p) == 3: TR[p[0]] = (p[1], p[2])


def build(slug, bank=None, need=None):
    m, tl, pair, mono, col = lesson(slug); lg = m.get("lang") or "uk"; W = {}
    for w in (m.get("words") or []) + (m.get("words2") or []): W.setdefault(key(w["w"]), w)
    if not W: return None
    P = {s: ((t, "") if lg == "uk" else ("", t)) for s, t in pair}
    for s, (u, r) in TR.items():
        if s in P: P[s] = (P[s][0] or u, P[s][1] or r)
    out, oc = {}, {}
    for k, w in W.items():
        b = bare(k); own = w.get("ex"); C = []
        for s in list(P) + [z for z in mono if z not in P]:
            if s == own: continue
            if TR.get(s) == ("-", "-"): continue
            f = find(b, s, tl)
            if f: C.append([s, f[0], f[1], *(P.get(s) or TR.get(s) or ("", ""))])
        C.sort(key=lambda e: (not (e[3] or e[4]), not (e[3] and e[4]), abs(len(e[0].split()) - 8))); out[k] = [e for e in C if e[3] or e[4]][:4]
        kc = [z for z in col if find(b, z, tl) and z.lower() != b and TR.get(z) != ("-", "-")]; kc.sort(key=lambda z: z not in TR); oc[k] = [[z, *TR[z]] for z in kc if z in TR][:3]
        if need is not None:
            n = len({e[0] for e in (bank or {}).get(b, [])} | {e[0] for e in C if e[3] or e[4]} | ({own} if own else set()))
            for e in [e for e in C if not e[3] and not e[4]][:max(0, NEED - n)]: need.setdefault(e[0], (tl, slug))
            if W[k].get("ex") is None and n == 0 and not any(e[3] or e[4] for e in C): ZERO.append((slug, k, w.get("uk") or w.get("tr"), w.get("ru") or ""))
            for z in kc[:NCOL]:
                if z not in TR: need.setdefault(z, (tl, slug))
    out = {k: v for k, v in out.items() if v}; oc = {k: v for k, v in oc.items() if v}
    json.dump({"v": 1, "w": out, "c": oc}, open(f"lessons/{slug}/ws.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); return len(W), out, oc


def main():
    load_tr(); A = sys.argv[1:]; need = None; bank = {}
    if A[:1] == ["--need"]:
        need = {}
        for f in glob.glob("words/data/exs/*/x*.json"): bank.update(json.load(open(f)))
        dst = A[1]; A = A[2:]
    T = collections.Counter()
    for s in A or sorted(os.listdir("lessons")):
        if not os.path.isfile(f"lessons/{s}/meta.json"): continue
        r = build(s, bank, need)
        if r: T.update(уроков=1, слов=r[0], слов_с_предложениями=len(r[1]), предложений=sum(map(len, r[1].values())), с_переводом=sum(bool(e[3] or e[4]) for v in r[1].values() for e in v), слов_с_сочетаниями=len(r[2]))
    print("ws.json:", dict(T))
    if need is not None:
        with open(dst, "w", encoding="utf-8") as f:
            for z, (tl, s) in sorted(need.items(), key=lambda x: (x[1][0], x[1][1], x[0])): f.write(f"{tl}\t{z}\n")
        print("ждут перевода (tools/ex/lsn_tr.txt, строка «предложение | uk | ru»):", len(need)); print("слова совсем без предложений:", len(ZERO))
        if ZERO: open(dst + ".zero", "w", encoding="utf-8").write("\n".join("\t".join(map(str, z)) for z in dict.fromkeys(ZERO)) + "\n")
        if len(A) == 1: print("\n".join("  " + z for z in need))


if __name__ == "__main__": main()
