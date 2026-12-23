#!/usr/bin/env python3
"""Разбор файлов tools/ex/<язык>_5*.txt: «слово ; слово | Satz mit [формой]. Satz [2]. | uk | ru» → [(слово, предложение, начало формы, длина, uk, ru)…]
Скобки — в любом порядке: форма достаётся самому похожему слову. Одинаковое число предложений в трёх колонках — строка делится на предложения. Возвратное местоимение и приставку в отдельных скобках не считаем.
python3 tools/ex_multi.py — проверка всех файлов."""
import difflib, glob, os, re, sys
SPL = re.compile(r"(?<=[.!?])(?<!z\.)(?:(?<=[“»])|)\s+(?=[„“\"«A-ZÄÖÜА-ЯІЇЄҐЁ0-9\[])|(?<=[.!?][“»\"])\s+(?=[„A-ZÄÖÜА-ЯІЇЄҐЁ\[])")
SMALL = re.compile(r"^(sich|mich|dich|uns|euch|mir|dir|an|ab|in|auf|aus|ein|mit|zu)$", re.I)
nk = lambda s: re.sub(r"[^a-zäöüß ]", "", re.sub(r"^(der|die|das|den|ein|eine|einen|to|the)\s+", "", s.lower())).strip()
def score(k, f):
    a, b = nk(k), nk(f); a2 = re.sub(r"^(sich|etwas)\s+", "", a); m = difflib.SequenceMatcher(None, a2.replace(" ", ""), b.replace(" ", ""), autojunk=False); r = m.ratio(); pre = os.path.commonprefix([a2, b])
    return r + .25 * (a2 == b) + .1 * (len(pre) > 3) - .02 * abs(len(a2.split()) - len(b.split()))
def parse(line):
    p = [x.strip() for x in line.split(" | ")]
    if len(p) != 4: raise ValueError("нужно 4 поля")
    keys = [x.strip() for x in p[0].split(" ; ")]; S = [[y for y in SPL.split(x) if y and y.strip()] for x in p[1:]]
    if len({len(x) for x in S}) != 1: S = [[x] for x in p[1:]]
    B = []
    for j, s in enumerate(S[0]):
        o = 0; t = re.sub(r"[\[\]]", "", s)
        for m in re.finditer(r"\[([^\]]+)\]", s):
            if not SMALL.match(m[1]): B.append((j, t, m.start() - o, len(m[1]), m[1]))
            o += 2
    out, used = {}, set()
    for sc, k, z in sorted(((score(k, b[4]), k, z) for k in keys for z, b in enumerate(B)), reverse=True):
        if k in out or z in used: continue
        out[k] = (z, sc); used.add(z)
    miss = [k for k in keys if k not in out]; free = [B[z][4] for z in range(len(B)) if z not in used]
    return [(k, B[z][1], B[z][2], B[z][3], S[1][B[z][0]], S[2][B[z][0]], sc) for k, (z, sc) in out.items()], miss, free
if __name__ == "__main__":
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); n = 0
    for f in sorted(glob.glob("tools/ex/*_5*.txt")):
        for i, l in enumerate(open(f, encoding="utf8"), 1):
            if l[0] == "#" or not l.strip(): continue
            try: R, miss, free = parse(l)
            except Exception as e: print("ОШИБКА", f, i, e); continue
            n += len(R); p = l.split(" | ")
            if re.search("[ыэъё]", p[2], re.I) or re.search("[іїєґ]", p[3], re.I): print("ЯЗЫК", f, i, p[2][:50], p[3][:50])
            if miss or free: print("НЕ СОШЛОСЬ", f, i, "нет формы:", miss, "лишние:", free)
            for r in R:
                if r[6] < .62: print("ПРОВЕРЬ", os.path.basename(f), i, r[0], "→", r[1][r[2]:r[2] + r[3]], round(r[6], 2))
                if len(r[1].split()) > 14: print("ДЛИННО", os.path.basename(f), i, len(r[1].split()), r[1][:60]) if "-v" in sys.argv else 0
    print("слов с предложением:", n)
