#!/usr/bin/env python3
"""Sprich-Stimme · фразы для начитки голоса преподавателя (16.12.2026).

Берёт предложения сайта (примеры слов тем: words/data/topics и words/data_en/topics — поля ex / me; разборы предложений words/data/sx),
оставляет короткие (4–12 слов, только буквы и обычные знаки) и выстраивает их ЖАДНО ПО ЗВУКАМ: следующей идёт фраза, которая добавляет
больше всего ещё не начитанных пар звуков (дифонов, по транскрипциям Sprich-Stimme words/data/ipa). Так первые минуты начитки покрывают
почти все звуки и их стыки — для дообучения голоса это важнее, чем количество.

  python3 tools/kern_hear/stimme_lines.py        → tools/kern_hear/stimme_lines_de.txt, stimme_lines_en.txt («id<TAB>фраза» по строке)
"""
import glob, json, os, re, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pron import canon                                                 # тот же набор звуков, что в оценке произношения

def clean(s):
    s = re.sub(r"<[^>]+>", "", s); s = re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", s)
    s = re.sub(r"[„“”«»\"]", "", s).strip()
    return re.sub(r"\s+", " ", s)

def sentences(l):
    S = []
    for f in sorted(glob.glob(os.path.join(R, "words", "data" if l == "de" else "data_en", "topics", "T*.json"))):
        for w in json.load(open(f, encoding="utf-8")).get("words", []):
            for k in ("ex", "me"):
                v = (w.get(k) or {}).get("de")                                # у английских тем текст тоже в поле "de"
                if v: S.append(clean(v))
    for f in sorted(glob.glob(os.path.join(R, "words", "data", "sx", l, "*.json"))):
        for v in json.load(open(f, encoding="utf-8")).values():
            if isinstance(v, dict) and v.get("s"): S.append(clean(v["s"]))
    out, seen = [], set()
    for s in S:
        n = len(s.split()); k = s.lower()
        if not (4 <= n <= 12) or k in seen or re.search(r"[0-9@#/\\_*=+<>{}\[\]]", s): continue
        seen.add(k); out.append(s)
    return out

def ipa_dict(l):
    D = {}
    for f in glob.glob(os.path.join(R, "words", "data", "ipa", l, "p*.json")):
        for k, v in json.load(open(f, encoding="utf-8")).items():
            D.setdefault(k.lower(), v[0] if isinstance(v, list) else v)
    return D

def phones(s, D):
    P, miss = ["#"], 0
    for w in re.findall(r"[A-Za-zÄÖÜäöüß']+", s):
        v = D.get(w.lower()) or D.get(w.lower().strip("'"))
        if not v: miss += 1; P.append("#"); continue
        P += canon(v)
    return P + ["#"], miss

def build(l, limit):
    D = ipa_dict(l); C0, C1 = [], []
    for s in sentences(l):
        p, miss = phones(s, D)
        if miss <= 1: (C0 if miss == 0 else C1).append((s, set(zip(p, p[1:])), len(p)))
    have, out = set(), []
    for C in (C0, C1):                                                   # сначала фразы, где транскрипция есть у всех слов
        while C and len(out) < limit:
            i = max(range(len(C)), key=lambda i: (len(C[i][1] - have) / (C[i][2] ** .5), -C[i][2]))     # новых пар на «длину» фразы
            s, di, _ = C.pop(i); have |= di; out.append(s)
    return out, len(have)

if __name__ == "__main__":
    for l, lim in (("de", 1500), ("en", 1000)):
        L, n = build(l, lim)
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"stimme_lines_{l}.txt")
        open(p, "w", encoding="utf-8").write("".join(f"{l}{i + 1:04d}\t{s}\n" for i, s in enumerate(L)))
        print(l, len(L), "фраз, пар звуков", n, "→", os.path.relpath(p, R))
