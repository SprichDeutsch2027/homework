"""Привязать рисунки мелками к словам темы: words/data/topics/T###.json ← words/img/T###/a_<slug>.webp
(тот же slug, что у tools/art/export.py: без der/die/das, ä→ae, ß→ss, пробелы → «-»; «sich …» остаётся в имени файла).
    python3 tools/attach_img.py 3        → печатает, у каких слов рисунка нет"""
import json, os, re, sys
def slug(w):
    w = re.sub(r"^(der|die|das)\s+", "", w.strip())
    w = w.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", w).strip("-")
tid = int(sys.argv[1]); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "words")
p = os.path.join(R, "data", "topics", f"T{tid:03d}.json"); t = json.load(open(p)); n = 0
for w in t["words"]:
    f = f"img/T{tid:03d}/a_{slug(w['w'])}.webp"
    if os.path.exists(os.path.join(R, f)): w["img"] = f; n += 1
    else: print("нет рисунка:", w["w"], "→", f)
json.dump(t, open(p, "w"), ensure_ascii=False, separators=(",", ":")); print(f"тема {tid}: рисунков {n} из {len(t['words'])}")
