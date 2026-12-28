#!/usr/bin/env python3
"""tools/welt/platz.txt → welt/platz.json: {s: [[пакет, модель, масштаб, мебель, место, голос, имя, [просьба], [ответ], [начало пропуска, длина, [верный, 2 неверных]], правило [Wohin, Wo]]], k: общие реплики}"""
import json, re
F = dict(tisch=("den", "dem", "Tisch"), sofa=("das", "dem", "Sofa"), bett=("das", "dem", "Bett"), regal=("das", "dem", "Regal"), schrank=("den", "dem", "Schrank"), kommode=("die", "der", "Kommode"), herd=("den", "dem", "Herd"), kuehl=("den", "dem", "Kühlschrank"), tuer=("die", "der", "Tür"), betten=("die", "den", "Betten"), stuehle=("die", "den", "Stühle"), wand=("die", "der", "Wand"))
P = dict(auf="auf", unter="unter", neben="neben", vor="vor", hinter="hinter", ueber="über", zwischen="zwischen", an="an"); P["in"] = "in"
NM = {"f": ["Mara", "Lisa", "Emma", "Oma Inge"], "m": ["Ben", "Tarik", "Jonas", "Opa Willi"]}
S = []
for i, l in enumerate(x for x in open("tools/welt/platz.txt") if x.strip() and x[0] != "#"):
    m, fu, pl, a, au, ar, b, bu, br = [x.strip() for x in l.split("|")]
    pk, r = m.split("/"); mo, sc = r.split("*"); A, D, N = F[fu]; pr = P[pl]; g = "fm"[i % 2]
    ns = "Stühlen" if N == "Stühle" else N
    ok = "im" if pr == "in" else D; bad = {"im": ["ins", "in den"], "dem": ["den" if A == "den" else "das", "der" if A == "den" else "den"], "der": ["die", "den"], "den": ["die", "der"]}[ok]
    ph = f"im {ns}" if pr == "in" else f"{pr} {D} {ns}"; assert ph in b, (ph, b); wo = {"in": "ins " + N if A == "das" else f"in {A} {N}"}.get(pr, f"{pr} {A} {N}"); assert wo in a, (wo, a)
    j = b.index(ph) + (0 if pr == "in" else len(pr) + 1); assert b[j:j + len(ok)] == ok
    S.append([pk, mo, float(sc), fu, pl, g, NM[g][i // 2 % 4], [a, au, ar], [b, bu, br], [j, len(ok), [ok, *bad]], [wo, ph]])
K = {"f?": ["Super! Und wo ist das jetzt?", "Супер! І де це тепер?", "Супер! И где это теперь?"], "m?": ["Danke! Wo finde ich das jetzt?", "Дякую! Де це тепер шукати?", "Спасибо! Где это теперь искать?"],
     "f-": ["Nein, nicht dort. Hör noch mal gut zu!", "Ні, не туди. Послухай ще раз уважно!", "Нет, не туда. Послушай ещё раз внимательно!"], "m-": ["Hm, das ist nicht der richtige Platz.", "Гм, це не те місце.", "Хм, это не то место."],
     "f+": ["Perfekt, danke dir!", "Ідеально, дякую тобі!", "Отлично, спасибо тебе!"], "m+": ["Wunderbar, so passt es!", "Чудово, так добре!", "Замечательно, вот так хорошо!"]}
json.dump({"s": S, "k": K}, open("welt/platz.json", "w"), ensure_ascii=False, separators=(",", ":")); print(len(S), "ситуаций")
