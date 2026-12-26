"""tools/tafel/<язык>.txt → words/data/tafel/<язык>.json. Проверка: 12 полей, ключ есть в ответе, по 4 мужских и 4 женских реплики на уровень."""
import json, re, collections
nz = lambda s: " ".join(re.sub(r"[^\w' ]", " ", s.lower()).split())
for l in ("de", "en"):
    R = []; n = collections.Counter()
    for i, x in enumerate(open(f"tools/tafel/{l}.txt", encoding="utf8")):
        if not x.strip() or x[0] == "#": continue
        f = x.rstrip("\n").split("|"); assert len(f) == 12, (l, i + 1, len(f)); lv, g, ic, q, qu, qr, a, au, ar, w1, w2, k = f
        if nz(k) not in nz(a): print("ключа нет в ответе:", l, i + 1, k)
        n[lv, g] += 1; R.append({"id": f"{l}{lv}{sum(1 for r in R if r['lv'] == int(lv))}", "lv": int(lv), "g": g, "i": ic, "q": q, "a": a, "w": [w1, w2], "k": k, "uk": [qu, au], "ru": [qr, ar]})
    assert set(n.values()) == {4}, n
    json.dump(R, open(f"words/data/tafel/{l}.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); print(l, len(R))
