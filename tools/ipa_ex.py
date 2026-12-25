# Sprich-Stimme, шаг Г0: транскрипции (IPA) из Викисловаря → рабочая папка (по умолчанию /home/claude/ipa).
#   Дампы kaikki.org (CC BY-SA) в /home/claude/dl — скачать:
#     curl -sL -o dewikt.jsonl.gz     https://kaikki.org/dewiktionary/raw-wiktextract-data.jsonl.gz          (de.wiktionary, ~310 МБ)
#     curl -sL -o de_enwikt.jsonl.gz  https://kaikki.org/dictionary/German/kaikki.org-dictionary-German.jsonl.gz   (немецкие статьи en.wiktionary, ~100 МБ)
#     curl -sL -o en_kaikki.jsonl.gz  https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl.gz (en.wiktionary, ~530 МБ)
#   python3 tools/ipa_ex.py [/home/claude/dl] [/home/claude/ipa]       (~3 мин)
# Пишет: de_wikt.jsonl (de.wiktionary), de_en.jsonl (en.wiktionary, запасной источник), en_wikt.jsonl — по строке на статью:
#   {"w": слово, "p": часть речи, "i": [[ipa, [метки]], …], "ru": [переводы], "g": первое толкование, "fo": [форма какого слова], "au": число записей голоса}
# Дальше: python3 tools/ipa_build.py
import gzip, json, os, sys, collections
DL = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/dl"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/ipa"
os.makedirs(OUT, exist_ok=True)

def sounds(o):
    r = []
    for s in o.get("sounds") or []:
        ipa = s.get("ipa")
        if not ipa: continue
        tags = [t for t in (s.get("tags") or []) + (s.get("raw_tags") or []) if t]
        if s.get("note"): tags.append(s["note"])
        r.append([ipa.strip(), tags])
    return r

def run(src, dst, lang, ru_code="ru"):
    out = open(os.path.join(OUT, dst), "w"); st = collections.Counter(); tags = collections.Counter()
    for line in gzip.open(os.path.join(DL, src), "rt"):
        if f'"{lang}"' not in line: continue
        try: o = json.loads(line)
        except Exception: continue
        if o.get("lang_code") != lang or not o.get("word"): continue
        st["статей"] += 1
        I = sounds(o)
        for _, t in I: tags.update(t)
        tr = [t.get("word") for t in (o.get("translations") or []) + [x for s in o.get("senses") or [] for x in s.get("translations") or []]
              if (t.get("lang_code") or t.get("code")) == ru_code and t.get("word")]
        fo = [f.get("word") for s in o.get("senses") or [] for f in s.get("form_of") or [] if f.get("word")]
        au = sum(1 for s in o.get("sounds") or [] if s.get("audio"))
        if not I and not fo: continue
        st["с IPA" if I else "форма без IPA"] += 1
        g = next(((s.get("glosses") or [""])[0] for s in o.get("senses") or [] if s.get("glosses")), "")
        out.write(json.dumps({"w": o["word"], "p": o.get("pos"), "i": I, "ru": tr[:6], "g": g[:80], "fo": fo[:3], "au": au},
                             ensure_ascii=False) + "\n")
    print(dst, dict(st)); print("  метки:", tags.most_common(25))

for a in (("dewikt.jsonl.gz", "de_wikt.jsonl", "de"), ("de_enwikt.jsonl.gz", "de_en.jsonl", "de"), ("en_kaikki.jsonl.gz", "en_wikt.jsonl", "en")):
    if os.path.exists(os.path.join(DL, a[0])): run(*a)        # 25.12: можно скачать только один язык
