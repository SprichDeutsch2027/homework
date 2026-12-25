"""Общая цена записи для выбора лучшей версии: как best.cost(), но омофоны («buy» → «Bye», «Maße» → «Masse», «queue» → «Q») — не ошибка: сравниваем звуки услышанного и нужного текста (espeak-ng)."""
import difflib, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build import tts_text
_C = {}
def phones(tl, texts):      # пачкой: текст → звуки без ударения и долготы
    from phonemizer import phonemize
    T = [t for t in dict.fromkeys(texts) if (tl, t) not in _C]
    if T:
        P = phonemize([re.sub(r"[^\w' äöüßÄÖÜ]", " ", tts_text(re.sub(r"\s*%", " Prozent" if tl == "de" else " percent", re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", t)))) or "-" for t in T], language="de" if tl == "de" else "en-us", backend="espeak", strip=True, language_switch="remove-flags", njobs=1, preserve_empty_lines=True)
        for t, p in zip(T, P):
            p = re.sub(r"[\sˈˌːˑ̩̃]", "", p)
            if tl == "de": p = re.sub(r"(?<=[aeiouyɑɛɪɔʊʏøœə])[ɾrʁ](?![aeiouyɑɛɪɔʊʏøœə])", "", p.replace("ɐ", "ə").replace("ɜ", "ə"))      # r после гласной не произносится: Jahr = Ja
            else: p = p.replace("ɾ", "t").replace("ɐ", "ə")
            _C[tl, t] = p
    return [_C[tl, t] for t in texts]
def price(D, tl):      # {файл: оценка Ear.judge + "t"} → {файл: (цена, верно ли слово)}
    phones(tl, [y for o in D.values() for y in (o["t"], o.get("w1", ""), o.get("w2", "")) if y]); R = {}
    for f, o in D.items():
        if o.get("mute") or o.get("err"): R[f] = (99, False); continue
        p = phones(tl, [o["t"]])[0]
        def S(w, s): return s if s >= .97 or not w else max(s, 1.0 if (q := difflib.SequenceMatcher(None, phones(tl, [w])[0], p, autojunk=False).ratio()) >= .97 else min(q, .96))
        s1 = S(o["w1"], o["s1"]); s2 = S(o.get("w2", ""), o["s2"]) if "s2" in o else 1.0; g = max(0, min(o["gop"], 6)); r = o["rate"]
        c = (.5 + 4 * (1 - s2) if s2 < .97 else 0) + (.25 + 1.5 * (1 - s1) if s1 < .97 else 0) + .35 * g + (.8 if o["tail"] else 0) + .25 * max(0, r - 7.5, 1.6 - r)
        if len(o["t"].split()) > 3: c = (c - .35 * g) + .5 * g      # во фразе средняя по звукам маленькая даже при пропавшем слове
        R[f] = (round(c, 3), s1 >= .97 or s2 >= .97)
    return R
def load(tl, d):
    D = {}
    for p in glob.glob(f"{d}/**/listen_{tl}_*.json", recursive=True): D.update(json.load(open(p)))
    return D
