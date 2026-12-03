#!/usr/bin/env python3
"""Шаг 6: из /tmp/tm/sel_<de|en>.tsv (tm_select.py) → данные памяти переводов для tm.js.

OUT=/tmp/tm/out python3 tools/tm/tm_index.py
<OUT>/<de|en>/
  meta.json — {nb, ns, n, ru, uk, vol: [имена томов], vs: [глобальное начало каждого тома], nn: корзин имён}
  idx.bin   — Uint32 (little-endian) × (nb + ns + 1): глобальное начало каждой корзины (сначала P, потом S); корзина i = [idx[i], idx[i+1])
  v0.bin, v1.bin … — тома ≤ VOL МБ: корзины подряд, каждая сжата gzip (JSON). Корзина не переходит через границу тома.
     P-корзина: {якорь «n<начало»: [[ключ, исходное, ru, uk, вес], …]}; S-корзина: {якорь «n>конец»: [ключ, …]}
  n00.json … — имена и места, которые встречаются в записях (+ герои курса): {Tom: ["Том", "Том", "m"]}, корзина trH(имя) % nn.
Браузер берёт корзину запросом Range (GitHub Pages и Cloudflare отдают 206) и распаковывает DecompressionStream.
Отбор: перевод с оценкой по словарю 0 из ≥ 3 знаменательных слов — выбрасываем; редкий (вес < 2) перевод с оценкой < 1/3 — тоже.
"""
import json, os, sys, gzip, struct, collections, re
sys.path.insert(0, os.path.dirname(__file__))
from tm_common import WTOK
TM = os.environ.get("TMDIR", "/tmp/tm")
R = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.environ.get("OUT", os.path.join(TM, "out"))
PER = int(os.environ.get("PER", "600"))          # записей в P-корзине (в среднем)
VOL = int(os.environ.get("VOL", "48")) * 1000000
NAMES = json.load(open(os.path.join(TM, "names.json")))
HEROES = {h["key"].capitalize() for h in json.load(open(os.path.join(R, "words/data/heroes.json")))["heroes"]}
def trH(s):
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2): h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h
def A(n): return n if n <= 2 else n // 2
FILTER = os.environ.get("FILTER", "strict")
def ok_tr(t, sc, w):
    if not t: return ""
    h, n = map(int, sc.split("/"))
    if FILTER == "loose": return "" if (n >= 3 and h == 0 and w < 2) else t
    if n >= 3 and h == 0: return ""
    if w < 2 and n >= 2 and h * 3 < n: return ""
    return t
# «украинский» перевод из субтитров иногда на самом деле русский: «Что там изменилось?», «Она не замужем»
RU_W = re.compile(r"(?<![а-яіїєґ'])(что|чтобы|как|она|оно|они|это|этот|эта|меня|тебя|его|её|ее|мы|вы|был|была|были|было|где|когда|почему|хорошо|сейчас|здесь|тоже|только|очень|нет|да|если|или|уже|еще|ещё|всё|все|сегодня|завтра|надо|можно|нужно|спасибо|пожалуйста|привет)(?![а-яіїєґ'])", re.I)
def uk_ok(t): return bool(t) and not RU_W.search(t)
for sl in sys.argv[1:] or ("de", "en"):
    best = {}; n = collections.Counter()
    for line in open(os.path.join(TM, f"sel_{sl}.tsv"), encoding="utf8"):
        g, src, ru, uk, w, lv, sru, suk, fl = line.rstrip("\n").split("\t")
        w = float(w); n["всего"] += 1
        ru2, uk2 = ok_tr(ru, sru, w), ok_tr(uk, suk, w)
        if uk2 and not uk_ok(uk2): uk2 = ""; n["uk по-русски"] += 1
        if ru and not ru2: n["ru выброшен"] += 1
        if uk and not uk2: n["uk выброшен"] += 1
        if (not ru2 and not uk2) or not g: continue
        h1, t1 = map(int, sru.split("/")); h2, t2 = map(int, suk.split("/"))
        pr = (bool(ru2) + bool(uk2), min(w, 50) + 5 * ((h1 / t1 if t1 else .5) + (h2 / t2 if t2 else .5)))
        if g not in best or pr > best[g][0]: best[g] = (pr, [g, src, ru2, uk2, int(round(min(w, 999)))])
    E = [v[1] for v in best.values()]; del best
    nb = max(16, len(E) // PER); ns = max(16, nb // 2)
    P = collections.defaultdict(dict); S = collections.defaultdict(dict); used = set()
    for e in E:
        k = e[0].split(" "); m = len(k); a = A(m)
        ap = f"{m}<{' '.join(k[:a])}"; P[trH(ap) % nb].setdefault(ap, []).append(e)
        if m >= 3:
            as_ = f"{m}>{' '.join(k[a:])}"; S[trH(as_) % ns].setdefault(as_, []).append(e[0])
        if "_n" in k: used.update(w for w in WTOK.findall(e[1]) if w in NAMES[sl])
    D = os.path.join(OUT, sl); os.makedirs(D, exist_ok=True)
    for f in os.listdir(D): os.remove(os.path.join(D, f))
    vols, vs, idx = [], [], []; cur = None; pos = 0; vstart = 0; raw = 0
    def put(blob):
        global cur, pos, vstart
        if cur is None or pos - vstart + len(blob) > VOL:
            if cur: cur.close()
            vs.append(pos); vstart = pos
            name = f"v{len(vols)}.bin"; vols.append(name); cur = open(os.path.join(D, name), "wb")
        idx.append(pos); cur.write(blob); pos += len(blob)
    for i in range(nb + ns):
        obj = P.get(i, {}) if i < nb else S.get(i - nb, {})
        js = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf8"); raw += len(js)
        put(gzip.compress(js, 9, mtime=0))
    idx.append(pos); cur.close()
    open(os.path.join(D, "idx.bin"), "wb").write(struct.pack(f"<{len(idx)}I", *idx))
    nn = 64; NS = collections.defaultdict(dict)
    for w in used | (HEROES & set(NAMES[sl])): NS[trH(w) % nn][w] = NAMES[sl][w]
    for i in range(nn): json.dump(NS.get(i, {}), open(os.path.join(D, f"n{i:02x}.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    M = {"nb": nb, "ns": ns, "n": len(E), "ru": sum(1 for e in E if e[2]), "uk": sum(1 for e in E if e[3]), "vol": vols, "vs": vs, "nn": nn}
    json.dump(M, open(os.path.join(D, "meta.json"), "w"))
    n.update({"записей": len(E), "ru": M["ru"], "uk": M["uk"], "имён": len(used), "МБ сжато": round(pos / 1e6, 1), "МБ json": round(raw / 1e6, 1), "томов": len(vols)})
    print(sl, dict(n), file=sys.stderr, flush=True)
