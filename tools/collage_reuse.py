#!/usr/bin/env python3
"""Готовый коллаж для урока на тему, которая уже была (12.12, экономия): коллаж и ситуационная картинка не генерируются заново.

  python3 tools/collage_reuse.py --theme "Farben & Dinge um mich herum" --tl de --level A1 [--out .]

Ищет выложенный урок с той же темой (без «урок N», регистр и пробелы не важны) и тем же уровнем (если не нашёлся — любой уровень, с пометкой),
самый свежий. Кладёт в --out:
  collage.<webp|jpg|png>      — коллаж (как на странице урока; слова в нём подписаны);
  text_picture.<…>            — ситуационная картинка (картинка к тексту / 3.4), если есть;
  collage_words.md            — «Словарь коллажа» этого коллажа: № | слово | пример | перевод (порядок миниатюр), — это и есть 1.1 нового урока.
Печатает источник и слова. Код выхода 1 — готового коллажа нет (тогда коллаж генерируется как обычно)."""
import argparse, base64, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import lesson_check as LC
from archive_build import topic

norm = lambda s: re.sub(r"\s+", " ", str(s or "").lower().replace("ё", "е")).strip()


def lv(m):
    x = re.search(r"Starter|[ABC][12]", f"{m.get('level', '')} {m.get('stufe', '')} {m.get('slug', '')}", re.I)
    return (x.group(0).capitalize() if x and x.group(0).lower() == "starter" else x.group(0).upper()) if x else ""


def img(html, pat):
    m = re.search(pat, html, re.S)
    return (m.group(1), m.group(2)) if m else None


def main():
    a = argparse.ArgumentParser(); a.add_argument("--theme", required=True); a.add_argument("--tl", default="de"); a.add_argument("--level", default="")
    a.add_argument("--repo", default=ROOT); a.add_argument("--out", default=".")
    x = a.parse_args(); want = norm(topic(x.theme)); found = []
    for mp in glob.glob(os.path.join(x.repo, "lessons", "*", "meta.json")):
        d = os.path.dirname(mp); slug = os.path.basename(d)
        try: M = json.load(open(mp, encoding="utf-8"))
        except Exception: continue
        if M.get("review") or norm(topic(M.get("title"))) != want: continue
        tl = "en" if re.match(r"(en|be)\d", slug) else "de"
        if tl != x.tl: continue
        p1 = os.path.join(d, "part1.html")
        if not os.path.exists(p1): continue
        h1 = open(p1, encoding="utf-8").read()
        col = img(h1, r'<img class="collage" src="data:image/(\w+);base64,([^"]+)"')
        if not col: continue
        pic = img(h1, r'<div class="pic">\s*<img src="data:image/(\w+);base64,([^"]+)"')
        p3 = os.path.join(d, "part3.html")
        if not pic and os.path.exists(p3): pic = img(open(p3, encoding="utf-8").read(), r'<div class="pic">\s*<img src="data:image/(\w+);base64,([^"]+)"')
        words = []
        try:
            C = LC.decode(json.load(open(os.path.join(d, "check.json"), encoding="utf-8")), slug); words = C.get("col") or []
        except Exception: pass
        if not words: words = [[w.get("w"), w.get("ex", ""), w.get("tr", "")] for w in M.get("words", []) if w.get("k") == "c"]
        words = [[w.get("w", ""), w.get("x", ""), w.get("xt", "")] if isinstance(w, dict) else list(w) for w in words]
        found.append((lv(M) == x.level or not x.level, M.get("date", ""), slug, M, col, pic, words))
    if not found: print(f"Готового коллажа на тему «{x.theme}» ({x.tl}) нет — коллаж генерируется как обычно."); sys.exit(1)
    found.sort(key=lambda f: (f[0], f[1]), reverse=True)
    same, date, slug, M, col, pic, words = found[0]
    os.makedirs(x.out, exist_ok=True)
    ext = lambda t: "jpg" if t == "jpeg" else t
    open(os.path.join(x.out, f"collage.{ext(col[0])}"), "wb").write(base64.b64decode(col[1]))
    if pic: open(os.path.join(x.out, f"text_picture.{ext(pic[0])}"), "wb").write(base64.b64decode(pic[1]))
    with open(os.path.join(x.out, "collage_words.md"), "w", encoding="utf-8") as f:
        f.write(f"# Словарь коллажа (готовый коллаж урока {slug}, {M.get('title', '')})\n\n| № | слово | пример | перевод |\n|---|---|---|---|\n")
        for i, w in enumerate(words, 1):
            w = list(w) + ["", "", ""]
            f.write(f"| {i} | {w[0]} | {w[1]} | {w[2]} |\n")
    print(f"Готовый коллаж: {slug} ({M.get('title', '')}, {lv(M) or '?'}{'' if same else ' — другой уровень, проверь слова'})")
    print(f"  collage.{ext(col[0])}" + (f", text_picture.{ext(pic[0])}" if pic else " (ситуационной картинки нет — её генерировать)") + f", collage_words.md — {len(words)} слов:")
    print("  " + " · ".join(str(w[0]) for w in words))


if __name__ == "__main__":
    main()
