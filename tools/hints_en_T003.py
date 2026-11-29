# Английская тема 3: подсказки и жесты — из немецкой темы 3 по таблице EN_DE (tools/build_en.py), с поправками.
#   python3 tools/hints_en_T003.py → words/data_en/hint/T003.json, дописывает words/data_en/gesture.json
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ns = {"__file__": os.path.join(R, "tools", "build_en.py")}
exec(open(os.path.join(R, "tools", "build_en.py")).read().split("def key(w)")[0], ns)
EN_DE = ns["EN_DE"][3]
W = lambda *p: os.path.join(R, "words", *p)
hde = json.load(open(W("data", "hint", "T003.json"))); gde = json.load(open(W("data", "gesture.json")))
t = json.load(open(W("data_en", "topics", "T003.json")))
hint, miss = {}, []
for w in t["words"]:
    dk = EN_DE.get(w["k"], (None, None))[1]
    if dk in hde: hint[w["k"]] = hde[dk]
    else: miss.append(w["k"])
FIX = {"letter": ("В английском алфавите их 26, из них складываются слова.", "В англійській абетці їх 26, з них складаються слова."),
       "a as in alpha": ("По телефону к букве добавляют слово, чтобы не перепутать.", "По телефону до літери додають слово, щоб не сплутати."),
       "small letter": ("Не высокая буква — как все буквы в слове «koch».", "Не висока літера — як усі літери в слові «koch»."),
       "capital letter": ("Высокая буква — с неё начинается имя.", "Висока літера — з неї починається ім’я."),
       "double": ("В имени две одинаковые буквы подряд, как в «Anna».", "В імені дві однакові літери поспіль, як в «Anna»."),
       "spelling": ("Meier или Mayer? Звучит одинаково, а буквы разные.", "Meier чи Mayer? Звучить однаково, а літери різні.")}
for k, (ru, uk) in FIX.items(): hint[k] = {"ru": ru, "uk": uk}
json.dump(hint, open(W("data_en", "hint", "T003.json"), "w"), ensure_ascii=False, indent=0)
json.dump([1, 2, 3], open(W("data_en", "hint", "index.json"), "w"))
g = json.load(open(W("data_en", "gesture.json")))
for w in t["words"]:
    dk = EN_DE.get(w["k"], (None, None))[1]
    if dk in gde["map"]: g["map"][w["k"]] = gde["map"][dk]
g["who"].update(gde["who"])
json.dump(g, open(W("data_en", "gesture.json"), "w"), ensure_ascii=False)
print("нет подсказки:", miss, "жестов:", sum(1 for w in t["words"] if w["k"] in g["map"]), "/", len(t["words"]))
