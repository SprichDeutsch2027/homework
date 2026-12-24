# Sprich-Stimme, Г3: страница для прослушивания преподавателю — слепое сравнение озвучек пробы.
#   python3 tools/voice/g3_page.py OUT PAGE   → PAGE/index.html + PAGE/a/<id>.mp3, tools/voice/g3_listen.json (id файла → модель)
# Берёт OUT/<модель>/*.wav (g3_synth.py) и OUT/g3_report.json (g3_check.py). Реплики диалога склеиваются в один файл на модель (пауза 0,45 с).
# mp3 — как на сайте (build.py): обрезка тишины, громкость loudnorm −18, 48 кбит/с, 24 кГц моно.
# Имена моделей на странице скрыты: у файла случайный id, порядок вариантов в каждой строке свой. Отметки — база страницы, коллекция marks:
#   marks/<строка> = {best: id, bad: [id…], t}. Перевести в модели — g3_listen.json.
import json, os, random, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import FILTER, FILTER_LV
SET = json.load(open(os.path.join(HERE, "g3_set.json")))
MODELS = os.environ.get("MODELS", "pocket,qwen_cv,qwen_cl,cb").split(",")   # круг 2 (23.12): MODELS=pocket,qwen_cl,v2
TURN = float(os.environ.get("TURN", "0.45"))   # пауза между репликами диалога, с (дикторы Menschen A2 ≈ 0,9)

def evened(src, td):
    """24.12: громкость нового голоса — как в боевой озвучке (g3_guard.level), а не loudnorm"""
    import soundfile as sf
    from g3_guard import level
    a, sr = sf.read(src, dtype="float32"); p = os.path.join(td, "lv_" + os.path.basename(src)); sf.write(p, level(a, sr), sr); return p

def mp3(src, dst, lv=False):
    if lv:
        with tempfile.TemporaryDirectory() as td: src = evened(src, td); return subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", FILTER_LV, "-ac", "1", "-ar", "24000", "-b:a", "48k", dst], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", FILTER, "-ac", "1", "-ar", "24000", "-b:a", "48k", dst], check=True)

def concat(wavs, dst, lv=False):
    with tempfile.TemporaryDirectory() as td:
        sil = os.path.join(td, "s.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(TURN), sil], check=True)
        parts = []
        for i, w in enumerate(wavs):
            p = os.path.join(td, f"{i}.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", evened(w, td) if lv else w, "-af", (FILTER_LV if lv else FILTER).replace(",apad=pad_dur=0.1", ""), "-ac", "1", "-ar", "24000", p], check=True)
            parts += [p, sil]
        lst = os.path.join(td, "l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts[:-1]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ac", "1", "-ar", "24000", "-b:a", "48k", dst], check=True)

def main():
    out, page = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(page, "a"), exist_ok=True)
    rep = {(r["model"], r["id"]): r for r in json.load(open(os.path.join(out, "g3_report.json")))}
    rnd = random.Random(int(os.environ.get("SEED", "2312"))); used = set(); listen = {}   # круг 2 — SEED=2324 (другие имена файлов: кэш браузера)
    def fid():
        while True:
            x = "%08x" % rnd.getrandbits(32)
            if x not in used: used.add(x); return x
    rows = []
    for tl in ("de", "en"):
        s = SET[tl]
        items = [(f"{tl}_d", "dialog", "Диалог", [f"{tl}_d{i}" for i in range(1, len(s["dialog"]) + 1)],
                  [("Ж: " if v == "f" else "М: ") + t for v, t in s["dialog"]])]
        items += [(f"{tl}_p{i}", "phrase", lv, [f"{tl}_p{i}"], [t]) for i, (lv, t) in enumerate(s["phrases"], 1)]
        items += [(f"{tl}_w{i:02d}", "word", "", [f"{tl}_w{i:02d}"], [w]) for i, w in enumerate(s["words"], 1)]
        for key, kind, lab, ids, text in items:
            vs = []
            for m in MODELS:
                wavs = [os.path.join(out, m, i + ".wav") for i in ids]
                if not all(os.path.exists(w) for w in wavs): continue
                f = fid(); dst = os.path.join(page, "a", f + ".mp3")
                (concat(wavs, dst) if len(wavs) > 1 else mp3(wavs[0], dst))
                rr = [rep.get((m, i)) for i in ids]
                warn = []
                if any(r and r.get("bad") for r in rr): warn.append("err")
                if any(r and r.get("has_tail") for r in rr): warn.append("tail")
                listen[f] = {"model": m, "row": key}
                vs.append({"f": f, "w": warn})
            rnd.shuffle(vs)
            rows.append({"k": key, "tl": tl, "kind": kind, "lab": lab, "text": text, "v": vs})
    json.dump(listen, open(os.path.join(HERE, "g3_listen.json"), "w"), ensure_ascii=False, indent=0)
    tpl = open(os.path.join(HERE, "g3_page.html")).read()
    data = json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c")
    open(os.path.join(page, "index.html"), "w").write(tpl.replace("/*DATA*/[]", data))
    print("строк", len(rows), "файлов", len(listen))

if __name__ == "__main__":
    main()
