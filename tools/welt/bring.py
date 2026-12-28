#!/usr/bin/env python3
"""tools/welt/bring.txt → welt/bring.json: {w: {слово: [картинка, uk, ru, голос, просьба[де,uk,ru], спасибо[де,uk,ru]]}, l: {линия: [слова]}, k: общие реплики}. python3 tools/welt/bring.py"""
import json, glob
R = [l.rstrip("\n").split("|") for l in open("tools/welt/bring.txt") if l.strip() and l[0] != "#"]
P, L = {}, {}
for f in sorted(glob.glob("welt/t/[0-9]*.json")):
    q = json.load(open(f))
    for w in q["w"]:
        if w[10]: P.setdefault(w[0], [w[10], w[1], w[2]]); q["lv"] != "C1" and L.setdefault(q["l"], []).append(w[0])
P["der Fußball"][1:] = ["футбольний м'яч", "футбольный мяч"]
GR = "Ticket Eintrittskarte Bordkarte Fahrplan|Speisekarte Getränkekarte|Handy Ladekabel Akku|Brief Umschlag Zettel Einladung Glückwunschkarte Briefmarke Einkaufsliste|Tee Kaffee Tasse Glühwein|Brot Brötchen Brotdose|Schuh Stiefel Sandalen|Rechnung Kassenbon|Antrag Vertrag Kopie Zeugnis Ausweis Gesundheitskarte|Buch Krimi Album Foto|Glas Wasser Flasche Saft Milch|Obst Apfel Birne Banane|Gemüse Gurke Tomate|Jacke Mantel|Napf Futter Leine|Kleid Rock|Lampe Taschenlampe Kerze|Medikament Tablette Verbandskasten Sonnencreme|Geschenk Paket|Tasche Rucksack Korb|Laptop USB-Stick|Salz Zucker|Torte Kerze Ei".split("|")
NM = {"f": ["Mara", "Frau Kern", "Lisa", "Emma"], "m": ["Ben", "Herr Falk", "Tarik", "Jonas"]}
D = {}
for i, (w, a, au, ar, b, bu, br) in enumerate(R):
    if w not in P: print("нет картинки:", w); continue
    g = "fm"[i % 2]; D[w] = [*P[w], g, NM[g][i // 2 % 4] if not ("Sie " in a or "Ihnen" in a) else {"f": "Frau Kern", "m": "Herr Falk"}[g], [a, au, ar], [b, bu, br]]
K = {"f?": ["Und? Hast du etwas gefunden?", "Ну що? Знайшлося?", "Ну что? Нашлось?"], "m?": ["Na, was hast du da?", "Ну, що там у тебе?", "Ну, что там у тебя?"],
     "f-": ["Nein, das meine ich nicht.", "Ні, я не про це.", "Нет, я не об этом."], "m-": ["Hm, nicht ganz. Schau noch mal!", "Гм, не зовсім. Подивись ще раз!", "Хм, не совсем. Посмотри ещё раз!"],
     "ihn": ["Hier, ich habe ihn!", "Ось, прошу!", "Вот, пожалуйста!"], "sie": ["Hier, ich habe sie!", "Ось, прошу!", "Вот, пожалуйста!"], "es": ["Hier, ich habe es!", "Ось, прошу!", "Вот, пожалуйста!"]}
json.dump({"w": D, "l": {k: sorted({x for x in v if x in D}) for k, v in L.items()}, "k": K, "g": [x.split() for x in GR]}, open("welt/bring.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(D), "просьб;", {k: len({x for x in v if x in D}) for k, v in L.items()})
