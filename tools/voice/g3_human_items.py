# Sprich-Stimme (27.12, вечер): записи проб Actions — все дубли (qwen_cl_all) и выбранный (qwen_cl) — списком для g3_human.py feats («расстояние до человека» у каждого дубля).
#   python3 tools/voice/g3_human_items.py OUT de v5=52116995253:g3-hum_de_* calm=52126478001:g3-calm_de_* [--part 0/2]
#     → OUT/items.json [{id: метка/запись[__дубль], tl, text, src, who: метка_пол, pair: номер аудио Tatoeba, kind: метка, take}]
# id записи — <язык>_<буква><номер аудио Tatoeba><пол> (de_h698691m, en_c1073648m). Нужен gh (в Actions — GH_TOKEN, permissions: actions: read).
import glob, json, os, re, subprocess, sys, tempfile
REPO = "SprichDeutsch2027/homework"

def main():
    a = sys.argv[1:]; out, tl = a[0], a[1]; part = a[a.index("--part") + 1] if "--part" in a else "0/1"; k_, n_ = map(int, part.split("/"))
    os.makedirs(out, exist_ok=True); I = []
    for s in [x for x in a[2:] if "=" in x]:
        label, _, src = s.partition("="); run, _, pat = src.partition(":"); tmp = tempfile.mkdtemp(dir=out)
        subprocess.run(["gh", "run", "download", run, "-R", REPO, "-p", pat, "-D", tmp], check=True)
        for mp in sorted(glob.glob(os.path.join(tmp, "*", "qwen_cl", f"meta_{tl}.json"))):
            d = os.path.dirname(mp)
            for k, v in json.load(open(mp)).items():
                if k.startswith("_") or not isinstance(v, dict) or "text" not in v: continue
                m = re.match(r"^[a-z]+_[a-z]+?(\d+)([mf])$", k); g = v.get("g") or (m.group(2) if m else k[-1])
                base = {"tl": tl, "text": v["text"], "said": v.get("said"), "who": f"{label}_{g}", "pair": m.group(1) if m else k, "kind": label}
                if os.path.exists(os.path.join(d, k + ".wav")): I.append({**base, "id": f"{label}/{k}", "src": os.path.join(d, k + ".wav"), "take": "best"})
                for t in sorted(glob.glob(os.path.join(os.path.dirname(d), "qwen_cl_all", k + "__*.wav"))):
                    I.append({**base, "id": f"{label}/{k}__{t.rsplit('__', 1)[1][:-4]}", "src": t, "take": t.rsplit("__", 1)[1][:-4]})
    I = [x for j, x in enumerate(sorted(I, key=lambda x: x["id"])) if j % n_ == k_]
    json.dump(I, open(os.path.join(out, "items.json"), "w"), ensure_ascii=False, indent=0); print(len(I), "записей", flush=True)

if __name__ == "__main__":
    main()
