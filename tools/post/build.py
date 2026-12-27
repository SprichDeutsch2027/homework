"""tools/post/letters.txt → words/data/post/<язык>.json; проверка: 3 письма на уровень, 3 адресата, 6 строк, одно [слово] и одно ___ в строке."""
import json, re, collections
D = collections.defaultdict(list); L = None
for n, x in enumerate(open("tools/post/letters.txt", encoding="utf8"), 1):
    x = x.strip()
    if not x or x.startswith("# "): continue
    if x.startswith("## "):
        h, c, d = [y.strip() for y in x[3:].split("|")]; tl, lv = h.split(); L = {"id": f"{tl}{lv}{sum(1 for q in D[tl] if q['lv'] == lv)}", "lv": lv, "c": c, "d": [y.strip() for y in d.split(",")], "s": []}; D[tl].append(L)
    elif x.startswith("> "): L["to"] = [y.strip() for y in x[2:].split(" ; ")]; assert len(L["to"]) == 3, n
    else:
        a, b = x.split(" || "); t, u, r = [y.strip() for y in a.split(" | ")]; t2, u2, r2 = [y.strip() for y in b.split(" | ")]; assert len(re.findall(r"\[.+?\]", t)) == 1 and t2.count("___") == 1, (n, x); L["s"].append([t, u, r, t2, u2, r2])
for tl, A in D.items():
    for q in A:
        assert len(q["s"]) == 6, q["id"]; W = [re.search(r"\[(.+?)\]", s[0])[1] for s in q["s"]]; assert len({w.lower() for w in W + q["d"]}) == 8, (q["id"], W)
    assert all(v == 3 for v in collections.Counter(q["lv"] for q in A).values())
    json.dump(A, open(f"words/data/post/{tl}.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); print(tl, len(A), "писем")
