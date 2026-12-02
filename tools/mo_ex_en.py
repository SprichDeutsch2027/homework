import gzip, json, collections
out = open("en_forms.jsonl", "w"); st = collections.Counter()
for line in gzip.open("/home/claude/dl/en_kaikki.jsonl.gz", "rt"):
    o = json.loads(line)
    if o.get("pos") not in ("noun", "verb", "adj", "adv"): continue
    F = [{"form": f["form"], "tags": f.get("tags", [])} for f in o.get("forms", []) if f.get("form") and "table-tags" not in f.get("tags", []) and "inflection-template" not in f.get("tags", [])]
    st[o["pos"]] += 1
    out.write(json.dumps({"w": o["word"], "p": o["pos"], "F": F}, ensure_ascii=False) + "\n")
print(st)
