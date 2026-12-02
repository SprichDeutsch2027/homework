# Морфология, шаг 1 сборки: из дампа Викисловаря (kaikki.org, скачивает tools/tr_sources.py в /home/claude/dl) — в рабочую папку /home/claude/mo.
# Порядок: mo_ex_de.py, mo_ex_en.py → mo_prep_de.py, mo_prep_en.py → node tools/mo_build.js /home/claude/mo → node tools/mo_test.js
import gzip, json, collections
out = open("de_forms.jsonl", "w"); st = collections.Counter()
for line in gzip.open("/home/claude/dl/dewikt.jsonl.gz", "rt"):
    o = json.loads(line)
    if o.get("lang_code") != "de" or o.get("pos") not in ("noun", "verb", "adj"): continue
    F = [{k: f[k] for k in ("form", "tags", "pronouns", "article", "source") if k in f} for f in o.get("forms", [])]
    if not F: continue
    st[o["pos"]] += 1
    if any(f.get("source", "").startswith("Flexion:") for f in F): st[o["pos"] + "_flex"] += 1
    out.write(json.dumps({"w": o["word"], "p": o["pos"], "t": o.get("tags", []), "F": F}, ensure_ascii=False) + "\n")
print(st)
