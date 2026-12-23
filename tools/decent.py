#!/usr/bin/env python3
"""Приличные примеры (23.12.2026): в предложениях Tatoeba попадались мат, секс, убийства и политика — в том числе в пути слов A2 английского.
   python3 tools/decent.py        → чистит на месте words/data/wk (примеры карточек) и words/data/sprint (слова и примеры пути); повторный запуск ничего не меняет
   from decent import rude, touchy  — для сборщиков (ex_build.py, sprint_build.py, wk_build.py).
rude — мат и грубая лексика (само слово тоже убираем из пути); touchy — примеры на темы, которым не место в тренажёре: убийства, секс, наркотики, терроризм, политика и религия с оценкой."""
import glob, json, os, re, sys
RUDE = re.compile(r"\b(\w*shit\w*|\w*fuck\w*|fuckin|bitch\w*|\w*asshole\w*|ass|asses|dumb-?ass|sluts?|whores?|cunts?|piss(ed|ing)?|milf|libtard|goddamn|crap|\w*scheiß\w*|scheiss\w*|arsch\w*|verarsch\w*|fick(en|t|te|st)?|gefickt|huren?|hurensohn|fotzen?|wichs\w*)\b|\bбля(ть|дь|дс|ді|ди)|\b(за|від|ви|вы|до|от|на|по|про|під|роз|раз|у)?(їба|єба|йоба|еба)(н|т|л|ш)\w*|\b(на|о|по|до)?ху(й|є|ї|я|е|ё)\w*|пизд|піздє|курво|насрати|\bср(ати|ать|ан[иыоау])|гівно|\bцицьк|\bсиськ|\bтитьк|\bманда\b|\bписька", re.I)
TOUCHY = re.compile(r"\b(sex|sexual\w*|sexy|sexless|porn\w*|rap(e|ed|ist|ists)|kill(s|ed|er|ers|ing)?|murder\w*|suicid\w*|naked|nude|drugs|cocaine|heroin|gun|guns|drunk|condoms?|penis|breasts?|gay|lesbian|bisexual|trans|terroris\w*|terrorize|corpse|stab(bed|s)?|hanged|slaughter\w*|erotic\w*|intercourse|prostitut\w*|algeri\w*|islam\w*|isis|israel\w*|russia\w*|ruscism|soviet|putin|trump|biden|obama|hitler|nazis?|muslims?|jews?|jewish|bomb(s|ed|er|ers|ing)?|"
    r"sexuell\w*|pornos?|pornogra\w*|vergewaltig\w*|getötet|töten|tötete|umgebracht|umbringen|mord|morde|mörder\w*|ermord\w*|selbstmord\w*|nackt\w*|drogen|kokain|leichen?|kondome?|busen|schwul\w*|lesbisch\w*|terroris\w*|erschoss\w*|erschossen|besoffen|russland\w*|russe\w*|juden?|muslime?\w*|israel\w*|bomben?|gewehr\w*)\b", re.I)
DE_OK = re.compile(r"\b(Ass|Shitstorm|Bullshit-Jobs?|Klugscheißer)\b")      # в немецком это обычные слова
rude = lambda s: bool(RUDE.search(DE_OK.sub("", s or "")))
touchy = lambda *a: any(rude(s) or TOUCHY.search(s or "") for s in a)
def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); n = m = 0
    for f in sorted(glob.glob("words/data/wk/*/*.json")):
        d = json.load(open(f, encoding="utf8")); ch = 0
        if not isinstance(d, dict): continue
        for k, v in d.items():
            if isinstance(v, dict) and v.get("e"):
                e = [x for x in v["e"] if not touchy(*x[:3])]
                if len(e) != len(v["e"]): ch += len(v["e"]) - len(e); v["e"] = e; (e or v.pop("e"))
        if ch: n += ch; m += 1; json.dump(d, open(f, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print("wk: убрано примеров", n, "в файлах", m)
    I = json.load(open("words/data/sprint/index.json"))
    for f in sorted(glob.glob("words/data/sprint/*_*.json")):
        tl = os.path.basename(f)[:2]; d = json.load(open(f, encoding="utf8")); out = []; ch = [0, 0, 0]
        if not isinstance(d, dict) or "w" not in d: continue
        for r in d["w"]:
            if any(map(rude, r[:3])): ch[0] += 1; continue
            if r[4] and touchy(r[4], r[5], r[6]):
                ch[1] += 1; r[4] = r[5] = r[6] = ""; l = re.sub(r"^(der|die|das|to|the|an?)\s+", "", r[0], flags=re.I).strip().lower(); h = 0x811c9dc5
                for c in l: h = ((h ^ ord(c)) * 0x01000193) & 0xffffffff
                p = f"words/data/exs/{tl}/x{h % 128:02x}.json"; e = json.load(open(p, encoding="utf8")).get(l) if os.path.exists(p) else None
                e = [x for x in e or [] if not touchy(x[0], x[3], x[4])]
                if e: r[4], r[5], r[6] = e[0][0], e[0][3], e[0][4]; ch[2] += 1
            out.append(r)
        lv = os.path.basename(f)[3:-5]; I[tl]["p" if lv[0] == "P" else "a"][lv.lstrip("P")] = len(out)
        if any(ch): print(os.path.basename(f), "убрано слов", ch[0], "· примеров", ch[1], "· заменено", ch[2]); d["w"] = out; json.dump(d, open(f, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(I, open("words/data/sprint/index.json", "w", encoding="utf8"))
if __name__ == "__main__": main()
