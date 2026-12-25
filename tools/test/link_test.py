#!/usr/bin/env python3
"""Связь урок → домашка и сравнение игр (tools/kern_hear/link.py): python3 tools/test/link_test.py — настоящий урок и тест сайта, ученики и ответы выдуманы."""
import json, os, sys, tempfile, random
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); sys.path.insert(0, os.path.join(R, "tools", "kern_hear")); import link as L
bad = 0
def ck(c, m, x=""):
    global bad; bad += 0 if c else 1; print("✓" if c else "✗", m, "" if c else x)
K = tempfile.mkdtemp(); les = "de47_U7_B1_2026-12-23"; T = L.test_page(R, les + ".html"); X = L.lesson_text(R, les)
for d in ("reports/2026-12-23", "cloud/acc"): os.makedirs(os.path.join(K, d))
v1 = [k for k, v in T["sec"].items() if v[0] == "v1"][0]; g1 = [k for k, v in T["sec"].items() if v[0] == "g1"][0]; tags = T["sec"][v1][1]
rep = lambda ok: "\n".join([f"=== {T['head']} ===", f"[{v1}] {sum(ok)}/{len(tags)}"] + [f"{i+1}. {'✓' if o else '✗'} «x»" for i, o in enumerate(ok)] + [f"[{g1}] 1/2", "1. ✓ «a»", "2. ✗ «b» → c", "[3.1 Письмо] 4 слов", "<<<", "1. ✓ моё письмо", ">>>", "", "Код: 1", "ID: de47_U7"])
half = [i % 2 == 0 for i in range(len(tags))]
json.dump([{"les": les, "stu": "anna", "ex": [{"ex": e, "min": 3, "status": "done" if e.startswith("1.") else "not_reached"} for e in X]}], open(K + "/reports/2026-12-23/lessons.json", "w"))
with open(K + "/cloud/results.jsonl", "w") as f:
    for r in ({"at": 2, "name": "Anna", "acc": "Anna", "rep": rep([True] * len(tags))}, {"at": 1, "name": "Anna", "acc": "Anna", "rep": rep(half)}, {"at": 1, "name": "Boris", "acc": "", "rep": rep([False] * len(tags))}): f.write(json.dumps(r, ensure_ascii=False) + "\n")
o = L.link(K, R); ck(len(o["lessons"]) == 1 and o["lessons"][0]["words"] == len(tags) and o["lessons"][0]["ok"] == sum(half), "первая попытка своего ученика, письмо не считается", o["lessons"])
ck(all(x["ex"].startswith("1.") for x in o["ex"]), "засчитаны только пройденные упражнения", o["ex"][:3]); n0 = sum(not any(L.has(X[e], t) for e in X if e.startswith("1.")) for t in tags); ck(o["base"]["n"] == n0, "остальные слова — в базе", (o["base"], n0))
ck(o["gram"][0]["part2"].endswith("половины") and o["gram"][0]["n"] == 2, "грамматика отдельно, Часть 2 не пройдена", o["gram"])
# 25.12: «не проверено» — по ключу; нетронутый раздел не считается; слова 1.2 (их нет в уроке) — не база
v2 = [k for k, v in T["sec"].items() if v[0] == "v2"][0]; ky = T["sec"][v1][2]; ck(all(ky), "ключ «впиши слово» читается", ky)
pr = L.parse_report([f"[{v1}] не проверено"] + [f"{i+1}. — «{k[0].upper() if i % 2 else 'xx'}»" for i, k in enumerate(ky)] + [f"[{v2}] 0/6"] + [f"{i+1}. — без ответа" for i in range(6)], T); ck([x[2] for x in pr] == [i % 2 == 1 for i in range(len(ky))], "не нажал «Проверить» — сверено с ключом, пустой раздел пропущен", pr)
ck(L.parse_report([f"[{v1}] не проверено"] + [f"{i+1}. — «»" for i in range(8)], T) == [], "пустое «не проверено» не считается")
r2 = rep(half).replace("[3.1", f"[{v2}] 6/6\n" + "\n".join(f"{i+1}. ✓ «x»" for i in range(6)) + "\n[3.1"); s0 = open(K + "/cloud/results.jsonl").read(); open(K + "/cloud/results.jsonl", "w").write(json.dumps({"at": 1, "name": "Anna", "acc": "Anna", "rep": r2}, ensure_ascii=False) + "\n")
z = L.link(K, R); no = sum(not any(L.has(X[e], t) for e in X) for t in T["sec"][v2][1]); ck(z["out"]["n"] >= no > 0 and z["did"]["n"] + z["base"]["n"] + z["out"]["n"] == len(tags) + 6, "слова не из урока — отдельно от базы", (z["did"], z["base"], z["out"], no)); open(K + "/cloud/results.jsonl", "w").write(s0)
# облако: тот же тест того же ученика второй раз не считается; без таблицы — берётся облако
json.dump({"nick": "Anna", "data": {"de47_U7": [{"at": 1, "r": rep(half).split("\n")}]}}, open(K + "/cloud/acc/a__hwr.json", "w")); ck(L.link(K, R)["tests"] == 2, "таблица и облако не задваиваются", L.link(K, R)["tests"])
os.remove(K + "/cloud/results.jsonl"); ck(L.link(K, R)["lessons"][0]["ok"] == sum(half), "только облако — тоже связано")
# игры: «drip» помнят 80 %, «snow» 40 % — порядок должен получиться таким же
random.seed(5); D = 1440
for s in range(5):
    A = [[0, "de", "th", "#go", "", 1, 0, 5, ""]]
    for w in range(120):
        g, p = (("drip", .8), ("snow", .4))[w % 2]; A += [[10 + w, "de", "th", "ice", f"w{w}", 1, 50, 0, ""], [11 + w, "de", "th", g, f"w{w}", 1, 60, 0, ""], [11 + w + 2 * D, "de", "gr", "hear", f"w{w}", int(random.random() < p), 30, 0, "i2"]]
    A += [[400, "de", "th", "#quit", "snow", 0, 3000, 0, ""], [401, "de", "gz", "say", "w1", 1, 20, 0, "r"], [402, "de", "th", "ava", "", 1, 600, 0, "c"]]
    json.dump({"nick": f"s{s}", "data": {"v": 1, "L": A}}, open(K + f"/cloud/acc/{s}__gl.json", "w"))
G = L.games(K); g = {x["game"]: x for x in G["games"]}; ck(abs(g["th:drip"]["later_ok"] - 80) < 8 and abs(g["th:snow"]["later_ok"] - 40) < 8 and not g["th:drip"]["few"], "лучшая игра видна", (g["th:drip"], g["th:snow"]))
ck("th:ice" not in {x["game"] for x in G["games"] if x["later_n"]}, "знакомство со словом — не проверка памяти"); ck(g["th:snow"]["quit"] == 5 and g["th:ava"]["self"] == 5, "выходы и выбор самих учеников"); ck(g["gz:say"]["n"] == 0, "повторная попытка не считается первой")
t = L.md(L.link(K, R), G); ck("None" not in t and "| th:drip |" in t, "отчёт читается", t[:900]); ck(L.games(tempfile.mkdtemp())["events"] == 0 and L.md(L.link(tempfile.mkdtemp(), R), L.games(tempfile.mkdtemp())), "нет данных — без ошибки")
print("ИТОГ:", "всё прошло" if not bad else f"ошибок {bad}"); sys.exit(bad > 0)
