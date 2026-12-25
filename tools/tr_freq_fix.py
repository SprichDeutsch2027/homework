# Поправки частых немецких слов в словаре нажатий words/data/tr2/de — из tools/tr_freq_fix_de.txt (проверено вручную 25.12.2026).
#   python3 tools/tr_freq_fix.py            → правит файлы на месте; повторный запуск ничего не меняет
#   from tr_freq_fix import apply           → то же для tr_build.py: apply(LL, F), LL {номер: [лемма, ru, uk, …]}, F {форма: номер | [сущ., другое]}
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "words", "data", "tr2", "de")
def fnv(s):            # = trH в site.js
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2): h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h
def load():
    X, C, G = {}, [], {}; load.cut, load.rm, load.new = [], [], []
    for l in open(os.path.join(H, "tr_freq_fix_de.txt"), encoding="utf8"):
        l = l.strip()
        if not l or l[0] == "#": continue
        if l[0] == "!": load.cut += l[1:].split(); continue
        if l[0] == "-" and l[1] == " ": load.rm += l[1:].split(); continue
        if l[0] == "+": a, b = l[1:].split(" < "); load.new.append(([x.strip() for x in a.split(" = ")], b.split())); continue
        if " > " in l: a, b = l.split(" > "); G[a.strip()] = b.strip(); continue
        p = [x.strip() for x in l.split(" = ")]
        if len(p) == 3: X[p[0]] = p[1:]
        elif len(p) == 1 and p[0].endswith("="): C.append(p[0][:-1].strip())
        else: raise SystemExit("строка не разобрана: " + l)
    return X, C, G
def apply(LL, F):
    X, C, G = load(); ch, fm, miss = [], [], []
    by = {}
    for i, a in LL.items(): by.setdefault(a[0], []).append(i)
    def put(i, v):
        if LL[i][1:3] != list(v): ch.append((LL[i][0], LL[i][1], LL[i][2], *v)); LL[i][1:3] = list(v)
    for w, v in X.items():
        if w not in by: miss.append(w); continue
        for i in by[w]: put(i, v)
    for w in C:                                   # перевод — от существительного с тем же написанием
        v = F.get(w); n = v[0] if isinstance(v, list) and v[0] >= 0 and LL[v[0]][0] != w else (by.get(w[:1].upper() + w[1:]) or [None])[0]
        if n is None or w not in by: miss.append(w); continue
        for i in by[w]: put(i, LL[n][1:3])
    for f, w in G.items():
        i = next((i for i in by.get(w, [])), None); v = F.get(f)
        if i is None or v is None: miss.append(f + " > " + w); continue
        n = [v[0], i] + v[2:] if isinstance(v, list) else i
        if n != v: fm.append((f, LL[v[1] if isinstance(v, list) else v][0], w)); F[f] = n
    for f in load.cut:
        v = F.get(f)
        if isinstance(v, list) and len(v) > 2: F[f] = v[:2] if v[0] >= 0 else v[1]; fm.append((f, "", "без 3-го"))
    for f in load.rm:
        if f in F: del F[f]; fm.append((f, "", "убрана"))
    for e, fs in load.new:                        # новое слово: номер — следующий свободный
        i = next((i for i, a in LL.items() if a[:3] == e), None)
        if i is None: i = max(LL) + 1; LL[i] = [*e, 60]; ch.append((e[0], "", "", *e[1:]))
        for f in fs:
            v = F.get(f); up = e[0][:1].isupper()
            n = ([i, v[1]] if up else [v[0], i] if v[0] >= 0 else i) if isinstance(v, list) else ([i, v] if up and v is not None and LL[v][0][:1].islower() else i)
            if n != v: F[f] = n; fm.append((f, "", e[0]))
    return ch, fm, miss
if __name__ == "__main__":
    LL, F, WL, WF = {}, {}, {}, {}
    for f in glob.glob(D + "/l[0-9]*.json"):
        for k, a in json.load(open(f, encoding="utf8")).items(): LL[int(k)] = a; WL.setdefault(f, []).append(k)
    for f in glob.glob(D + "/f*.json"):
        for k, v in json.load(open(f, encoding="utf8")).items(): F[k] = v; WF.setdefault(f, []).append(k)
    known = set(F); ch, fm, miss = apply(LL, F); w = lambda o, f: json.dump(o, open(f, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    if ch:
        B = {}
        for i in sorted(LL): B.setdefault(i >> 9, {})[str(i)] = LL[i]
        for n, m in B.items(): w(m, f"{D}/l{n}.json")
    if fm:
        for f, ks in WF.items():
            m = {k: F[k] for k in ks if k in F}; n = int(os.path.basename(f)[1:4], 16)
            m.update({k: v for k, v in F.items() if k not in known and fnv(k) % 1024 == n}); w(m, f)
    print("переводов исправлено:", len(ch), "| форм:", fm, "| не найдены:", miss)
    if len(sys.argv) > 1: json.dump(ch, open(sys.argv[1], "w"), ensure_ascii=False)
