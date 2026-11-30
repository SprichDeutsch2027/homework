# Английская тема 4: подсказки и жесты — из немецкой темы 4 по таблице EN_DE (tools/build_en.py), с поправками.
#   python3 tools/hints_en_T004.py → words/data_en/hint/T004.json, дописывает words/data_en/gesture.json
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ns = {"__file__": os.path.join(R, "tools", "build_en.py")}
exec(open(os.path.join(R, "tools", "build_en.py")).read().split("def key(w)")[0], ns)
EN_DE = ns["EN_DE"][4]
W = lambda *p: os.path.join(R, "words", *p)
hde = json.load(open(W("data", "hint", "T004.json"))); gde = json.load(open(W("data", "gesture.json")))
t = json.load(open(W("data_en", "topics", "T004.json")))
hint, miss = {}, []
for w in t["words"]:
    dk = EN_DE.get(w["k"], (None, None))[1]
    if dk in hde: hint[w["k"]] = hde[dk]
    else: miss.append(w["k"])
FIX = {"euro": ("Монетка или бумажка, которой платят на рынке в Германии.", "Монетка чи папірець, якими платять на ринку в Німеччині."),
       "bill": ("Бумажные деньги, а не монетка (так говорят в Америке).", "Паперові гроші, а не монетка (так кажуть в Америці)."),
       "change": ("Дал бумажку побольше — продавщица возвращает разницу монетами.", "Дав папірець більший — продавчиня повертає різницю монетами.")}
for k, (ru, uk) in FIX.items(): hint[k] = {"ru": ru, "uk": uk}
json.dump(hint, open(W("data_en", "hint", "T004.json"), "w"), ensure_ascii=False, indent=0)
json.dump([1, 2, 3, 4], open(W("data_en", "hint", "index.json"), "w"))
g = json.load(open(W("data_en", "gesture.json")))
for w in t["words"]:
    dk = EN_DE.get(w["k"], (None, None))[1]
    if dk in gde["map"]: g["map"][w["k"]] = gde["map"][dk]
g["who"].update(gde["who"])
json.dump(g, open(W("data_en", "gesture.json"), "w"), ensure_ascii=False)
print("нет подсказки:", miss, "жестов:", sum(1 for w in t["words"] if w["k"] in g["map"]), "/", len(t["words"]))
