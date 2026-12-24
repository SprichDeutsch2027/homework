# Sprich-Stimme: страница «было / стало» на одной теме сайта — для «да» преподавателя на переход к новому голосу (решение 3).
#   python3 tools/voice/g3_ab_page.py de 1 BEFORE_DIR AFTER_DIR PAGE   → PAGE/index.html + audio1.json, audio2.json
# BEFORE_DIR/AFTER_DIR — папки с <id>.wav и meta_<язык>.json (g3_bench.py site / g3_synth.py + g3_dictor.py); список — g3_lists/<язык>_T<NNN>.json (g3_topic.py).
# Диалог целиком — реплики подряд, пауза TURN (с 24.12 — 0,45 с, как в живом разговоре). Отметки — база страницы: marks/<id> = {bad}, marks/decision = {v, note}.
import json, os, random, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "..", "words"); sys.path.insert(0, HERE)
from g3_page import mp3, concat
TURN = float(os.environ.get("TURN", "0.45"))

def main():
    tl, n, bd, ad, page = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
    os.environ["TURN"] = str(TURN)
    import g3_page; g3_page.TURN = TURN
    L = json.load(open(os.path.join(HERE, "g3_lists", f"{tl}_T{n:03d}.json")))
    t = json.load(open(os.path.join(W, "data" if tl == "de" else "data_en", "topics", f"T{n:03d}.json")))
    os.makedirs(os.path.join(page, "a"), exist_ok=True); rnd = random.Random(n * 977)
    fid = lambda: "%08x" % rnd.getrandbits(32)
    byid = {x[0]: x for x in L}; rows, dialogs = [], []
    def pair(ids):
        b = [os.path.join(bd, i + ".wav") for i in ids]; a = [os.path.join(ad, i + ".wav") for i in ids]
        if not all(map(os.path.exists, a + b)): return None
        fb, fa = fid(), fid()
        for src, f in ((b, fb), (a, fa)):
            dst = os.path.join(page, "a", f + ".mp3"); (concat(src, dst, src is a) if len(src) > 1 else mp3(src[0], dst, src is a))
        return fb, fa
    tx = json.load(open(os.path.join(W, "data", "tx", tl, f"T{n:03d}.json")))["texts"]
    xs = [x for x in L if "x" in x[0].split("_t")[1][len(str(n)):len(str(n)) + 1]]; k = 0
    for txt in tx:
        lines = []
        for ln in txt.get("lines", []):
            if k < len(xs) and xs[k][1] == " ".join(ln["s"].split()): lines.append(xs[k]); k += 1
        if not lines: continue
        p = pair([x[0] for x in lines])
        ls = []
        for x in lines:
            q = pair([x[0]])
            if q: ls.append({"id": x[0], "t": x[1], "v": x[2], "b": q[0], "a": q[1]})
        if p: dialogs.append({"name": txt.get("t") or txt.get("id"), "b": p[0], "a": p[1], "lines": ls})
    for x in L:
        kind = x[0].split("_t")[1][len(str(n))]
        if kind == "x": continue
        q = pair([x[0]])
        if q: rows.append({"id": x[0], "k": kind, "t": x[1], "b": q[0], "a": q[1]})
    data = {"topic": t["name"], "level": t.get("level", ""), "dialogs": dialogs, "rows": rows}
    # звук — двумя файлами (артефакту удобнее, чем сотни mp3): диалоги и слова с примерами
    import base64, shutil
    d1 = [f for d in dialogs for f in [d["b"], d["a"]] + [y for l in d["lines"] for y in (l["b"], l["a"])]]; d2 = [f for r in rows for f in (r["b"], r["a"])]
    for nm, fs in (("audio1.json", d1), ("audio2.json", d2)):
        json.dump({f: base64.b64encode(open(os.path.join(page, "a", f + ".mp3"), "rb").read()).decode() for f in fs}, open(os.path.join(page, nm), "w"), indent=0)
    shutil.rmtree(os.path.join(page, "a"))
    tpl = open(os.path.join(HERE, "g3_ab_page.html")).read()
    if tl == "en":      # 24.12: страница темы на английском — те же слова, но про английскую озвучку
        tpl = (tpl.replace("курса немецкого", "курса английского").replace("немецкую озвучку", "английскую озвучку")
                  .replace("<title>Новый голос: было и стало</title>", "<title>Новый голос: было и стало (английский)</title>")
                  .replace("<h1>Новый голос: было и стало</h1>", "<h1>Новый голос: было и стало — английский</h1>"))
    open(os.path.join(page, "index.html"), "w").write(tpl.replace("/*DATA*/{}", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")))
    print("диалогов", len(dialogs), "строк", len(rows), "записей", len(d1) + len(d2))

if __name__ == "__main__":
    main()
