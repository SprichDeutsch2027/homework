#!/usr/bin/env python3
"""Сколько раз ученик встречает слова урока и сколько слов прошлого урока вернулось (23.12.2026).
Ориентир — Menschen: тем же счётом слово встречается 4–5 раз в своём уроке; из слов урока A1 в следующем возвращается 54 %, A2 — 31 %.
  python3 word_count.py lessons/<slug> [--prev lessons/<slug>] [--all]     (без --prev прошлый урок ищется сам: тема −1, урок −1, тот же уровень)
Считает по страницам part1–3 (без 1.1 и без ключей: слово, которое стоит только в ключе перевода, не видно; сильные формы — «schloss … an» — тоже). Только подсказка."""
import argparse, glob, html, json, os, re, sys

SKIP = {"1.1"}
STOP = set("der die das den dem des ein eine einen einem einer sich jemanden jemandem etwas auf an in im am zu zum zur mit für von bei nach aus um über the a an to of be sb sth".split())


def parts(d):
    out = []
    for f in sorted(glob.glob(os.path.join(d, "part[123].html"))):
        t = open(f, encoding="utf-8").read()
        t = re.sub(r"<!--(ia|fx|au|sd|sc)[\w-]*-->.*?<!--/\1[\w-]*-->", "", t, flags=re.S)
        t = re.sub(r"<(script|style|svg)\b.*?</\1>|<!--.*?-->", "", t, flags=re.S)
        for m in re.finditer(r'<span class="num">([^<]+)</span>(.*?)(?=<span class="num">|$)', t, re.S):
            if m[1].strip() in SKIP: continue
            # скрытые тексты карточек (data-h, data-re) ученик видит, когда нажмёт
            hid = " ".join(re.findall(r'data-(?:h|re|t)="([^"]*)"', m[2]))
            out.append((m[1].strip(), [w.lower() for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", html.unescape(re.sub(r"<[^>]+>", " ", m[2])) + " " + html.unescape(hid))]))
    return out


def key(w):
    w = re.sub(r"\([^)]*\)|/.*", "", w); ws = [x for x in re.findall(r"[A-Za-zÄÖÜäöüß]+", w) if x.lower() not in STOP]
    if not ws: return None
    k = max(ws, key=len).lower()
    return k[:-2] if len(k) > 6 and k.endswith("en") else k[:-1] if len(k) > 5 and k[-1] in "en" else k


def forms(k):       # Umlaut множественного и сравнительной: Vertrag → Verträg
    i = max((k.rfind(v) for v in "aou"), default=-1)
    return (k, k[:i] + {"a": "ä", "o": "ö", "u": "ü"}[k[i]] + k[i + 1:]) if i >= 0 else (k,)


def hits(k, ws):
    f = forms(k); n = 0
    s = re.match(r"(ab|an|auf|aus|bei|ein|fest|her|hin|los|mit|nach|teil|um|vor|weg|zu|zurück|zusammen)(\w{4,})$", k)
    if s:       # отделяемая приставка: «Ich melde mich … an»
        for i, w in enumerate(ws):
            if w == s[1] and any(v.startswith(s[2][:5]) for v in ws[max(0, i - 9):i]): n += 1
    for w in ws:
        g = re.sub(r"^(\w*?)ge", r"\1", w) if "ge" in w[:5] else w
        if any(w.startswith(x) or (len(x) > 4 and x in w) or g.startswith(x) for x in f) and (len(k) > 3 or w == k): n += 1
    return n


def load(d):
    m = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    return m, [w["w"] for w in m.get("words") or [] if w.get("k", "c") == "c"], [w["w"] for w in m.get("words") or [] if w.get("k") not in (None, "c")]


def prev_of(d, m):
    x = re.match(r"([a-z]+)(\d+)_U(\d+)$", str(m.get("id", "")))
    if not x: return None
    a = [p for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(d)), f"{x[1]}{int(x[2]) - 1}_U{int(x[3]) - 1}_*")) if os.path.exists(os.path.join(p, "meta.json"))]
    a = [p for p in a if json.load(open(os.path.join(p, "meta.json"), encoding="utf-8")).get("lang") == m.get("lang")]
    return sorted(a)[-1] if a else None


def report(d, prev=None, full=False):
    m, c, c2 = load(d); P = parts(d); ws = [w for _, l in P for w in l]; out = []
    if not c or not P: return out
    n = [(w, hits(key(w), ws)) for w in c if key(w)]; low = [f"{w} ×{k}" for w, k in n if k < 4]; have = sorted({p[0].split(".")[0] for p in P})
    done = os.path.exists(os.path.join(d, "part3.html"))
    med = sorted(k for _, k in n)[len(n) // 2]
    out.append(f"слова коллажа: обычно {med} встреч на слово (учебник — 4)" + (f"; реже 4 раз: {', '.join(low)}" + ("" if done else " → поставь их носителями в следующих частях") if low else ""))
    l2 = [f"{w} ×{hits(key(w), ws)}" for w in c2 if key(w) and hits(key(w), ws) < 2]
    if l2: out.append("второй ярус реже 2 раз: " + ", ".join(l2))
    prev = prev or prev_of(d, m)
    if prev:
        _, pc, _ = load(prev); r = [w for w in pc if key(w) and hits(key(w), ws)]; no = [w for w in pc if w not in r]
        out.append(f"вернулось из прошлого урока ({os.path.basename(prev)}): {len(r)} из {len(pc)}" + (f"; ещё не вернулись: {', '.join(no)}" if len(r) < 6 else ""))
    if full: out += [f"  {w}: {k}" for w, k in n]
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("--prev"); a.add_argument("--all", action="store_true"); x = a.parse_args()
    print("\n".join(report(x.dir, x.prev, x.all)) or "нет слов урока в meta.json")
