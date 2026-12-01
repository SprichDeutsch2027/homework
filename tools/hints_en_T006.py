# Английская тема 6: подсказки и жесты — из немецкой темы 6 по таблице EN_DE (tools/build_en.py), с поправками.
#   python3 tools/hints_en_T006.py → words/data_en/hint/T006.json, дописывает words/data_en/gesture.json
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ns = {"__file__": os.path.join(R, "tools", "build_en.py")}
exec(open(os.path.join(R, "tools", "build_en.py")).read().split("def key(w)")[0], ns)
EN_DE = ns["EN_DE"][6]
W = lambda *p: os.path.join(R, "words", *p)
hde = json.load(open(W("data", "hint", "T006.json"))); gde = json.load(open(W("data", "gesture.json")))
t = json.load(open(W("data_en", "topics", "T006.json")))
hint, miss = {}, []
for w in t["words"]:
    dk = EN_DE.get(w["k"], (None, None))[1]
    if dk in hde: hint[w["k"]] = hde[dk]
    else: miss.append(w["k"])
FIX = {"aunt": ("Лиза — сестра мамы, а Бен и Лилли — её племянники.", "Ліза — мамина сестра, а Бен і Ліллі — її племінники."),
       "man": ("Взрослый мужчина: вот Том в очках.", "Дорослий чоловік: ось Том в окулярах."),
       "woman": ("Взрослая женщина: вот Яна с рыжими волосами.", "Доросла жінка: ось Яна з рудим волоссям."),
       "job": ("Яна у доски: так называют то, кем ты работаешь.", "Яна біля дошки: так називають те, ким ти працюєш.")}
for k, (ru, uk) in FIX.items(): hint[k] = {"ru": ru, "uk": uk}
json.dump(hint, open(W("data_en", "hint", "T006.json"), "w"), ensure_ascii=False, indent=0)
json.dump([1, 2, 3, 4, 5, 6], open(W("data_en", "hint", "index.json"), "w"))
g = json.load(open(W("data_en", "gesture.json")))
for w in t["words"]:
    dk = EN_DE.get(w["k"], (None, None))[1]
    if dk in gde["map"]: g["map"][w["k"]] = gde["map"][dk]
g["map"]["aunt"] = "nephew"
g["who"].update(gde["who"])
json.dump(g, open(W("data_en", "gesture.json"), "w"), ensure_ascii=False)
print("нет подсказки:", miss, "жестов:", sum(1 for w in t["words"] if w["k"] in g["map"]), "/", len(t["words"]))
