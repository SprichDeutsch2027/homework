#!/usr/bin/env python3
"""Sprich-Kern, шаг 6: сбор параллельных пар для памяти переводов.

Источники (скачивает tools/tm/tm_sources.sh): Tatoeba (CC BY 2.0 FR) — прямые и через английский переводы;
OPUS (OpenSubtitles v2018, TED2020, QED) — пары de-ru, de-uk, de-en, en-ru, en-uk, ru-uk.

Пишет /tmp/tm/pairs.tsv: src_lang, tgt_lang, ключ, исходное, перевод, вес — по строке на пару; потом tm_build.py.
Ключ — norm(): нижний регистр, ß → ss, без знаков препинания и кавычек.
"""
import os, re, sys, unicodedata

OPUS = os.environ.get("OPUS", "/tmp/opus/x")
TATO = os.environ.get("TATO", "/tmp/tato")
OUT = os.environ.get("TMDIR", "/tmp/tm")
os.makedirs(OUT, exist_ok=True)

CYR = re.compile(r"[а-яёіїєґА-ЯЁІЇЄҐ]")
UK_ONLY = re.compile(r"[іїєґІЇЄҐ]")
RU_ONLY = re.compile(r"[ыэъёЫЭЪЁ]")
LATIN = re.compile(r"[A-Za-zÄÖÜäöüß]")

def norm(s):
    s = unicodedata.normalize("NFC", s).lower().replace("ß", "ss").replace("ё", "е")
    s = re.sub(r"[’‘`´]", "'", s)
    s = re.sub(r"(?<=\w)'(?=\w)", "", s)            # don't → dont, it's → its
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())

def clean(s):
    s = re.sub(r"<[^>]{1,20}>|\{[^}]{0,20}\}", "", s)
    s = s.replace(" ", " ").strip()
    s = re.sub(r"^[-–—•]+\s*", "", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([,.!?;:…])", r"\1", s)
    return s.strip()

END = re.compile(r"[.!?…]['\"»“”]?$")
def sentence_ok(s, lang):
    if not s or len(s) > 160 or not END.search(s): return False
    if re.search(r"[#♪♫\[\]|<>_*=@/\\]|https?:|www\.", s): return False
    if s.count("-") > 2 or s.count('"') % 2: return False
    c0 = s.lstrip("\"„«'¿¡(")[:1]
    if not c0 or not (c0.isupper() or c0.isdigit()): return False
    if lang in ("de", "en"):
        if CYR.search(s) or not LATIN.search(s): return False
        if lang == "en" and re.search(r"[äöüß]", s.lower()): return False
    else:
        if LATIN.search(s) or not CYR.search(s): return False
        if lang == "ru" and UK_ONLY.search(s): return False
        if lang == "uk" and RU_ONLY.search(s): return False
    return True

def pair_ok(a, b):
    la, lb = len(a), len(b)
    if not (0.45 <= lb / max(la, 1) <= 2.3): return False
    if (a[-1] == "?") != (b[-1] == "?"): return False
    da, db = re.findall(r"\d+", a), re.findall(r"\d+", b)
    return sorted(da) == sorted(db)

def ntok(s): return len(s.split())

out = open(os.path.join(OUT, "pairs.tsv"), "w", encoding="utf8")
stat = {}
def emit(sl, tl, s, t, w, src):
    s, t = clean(s), clean(t)
    if not (sentence_ok(s, sl) and sentence_ok(t, tl) and pair_ok(s, t)): return
    k = norm(s)
    if not k or ntok(k) > 20: return
    out.write(f"{sl}\t{tl}\t{k}\t{s}\t{t}\t{w}\n")
    stat[src] = stat.get(src, 0) + 1

# ---- OPUS (moses: две параллельные строки) ----
W = {"OpenSubtitles": 1, "TED2020": 1, "QED": 1}
for d in sorted(os.listdir(OPUS)):
    corp, pair = d.split("_")
    a, b = pair.split("-")
    fa = os.path.join(OPUS, d, f"{corp}.{pair}.{a}"); fb = os.path.join(OPUS, d, f"{corp}.{pair}.{b}")
    if not (os.path.exists(fa) and os.path.exists(fb)): continue
    print(d, file=sys.stderr, flush=True)
    # направления: de→ru, de→uk, de→en, en→ru, en→uk, ru→uk; для пары de-en — и en→de не нужен
    for x, y in zip(open(fa, encoding="utf8", errors="replace"), open(fb, encoding="utf8", errors="replace")):
        emit(a, b, x, y, W[corp], d)

# ---- Tatoeba ----
print("tatoeba", file=sys.stderr, flush=True)
LANG = {"deu": "de", "eng": "en", "rus": "ru", "ukr": "uk"}
txt, lng = {}, {}
for code, l in LANG.items():
    for line in open(os.path.join(TATO, f"{code}_sentences.tsv"), encoding="utf8"):
        p = line.rstrip("\n").split("\t")
        if len(p) == 3: i = int(p[0]); txt[i] = p[2]; lng[i] = l
links = {}
for line in open(os.path.join(TATO, "links.csv"), encoding="utf8"):
    p = line.split("\t")
    if len(p) < 2: continue
    i, j = int(p[0]), int(p[1])
    if i in lng and j in lng: links.setdefault(i, set()).add(j)
DIRS = {("de", "ru"), ("de", "uk"), ("de", "en"), ("en", "ru"), ("en", "uk"), ("ru", "uk")}
for i, js in links.items():
    a = lng[i]
    direct = set(js)
    for j in direct:
        if (a, lng[j]) in DIRS: emit(a, lng[j], txt[i], txt[j], 6, "tatoeba")
    if a == "de":    # через английский: de → en → ru / uk (если прямого нет)
        have = {lng[j] for j in direct}
        for e in direct:
            if lng[e] != "en": continue
            for j in links.get(e, ()):
                if lng[j] in ("ru", "uk") and lng[j] not in have and j not in direct:
                    emit("de", lng[j], txt[i], txt[j], 2, "tatoeba_via_en")
out.close()
for k, v in sorted(stat.items()): print(f"{k:28} {v:>10,}", file=sys.stderr)
