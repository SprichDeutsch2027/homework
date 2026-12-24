# Sprich-Stimme, Г6 (24.12): независимая проверка готовых mp3 боевой озвучки — «уши» best.py (Whisper small → large-v3-turbo, распознаватель звуков, темп, лишний звук).
#   python3 tools/voice/g3_judge.py check SITEDIR PART.json OUT.json   → OUT.json {id: {t, f, c: цена (меньше — лучше), …}}; рядом OUT_bad.json — записи, где ни small, ни turbo не услышали текст, или лишний звук
#   python3 tools/voice/g3_judge.py keep OLD_SITE NEW_SITE OLD.json NEW.json   → вторая попытка: у каждой записи остаётся лучшая из двух (файл и оценка — в NEW_SITE / NEW.json)
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

def is_bad(o): return not o.get("err") and bool(o.get("mute") or o.get("tail") or (o["s1"] < .97 and o.get("s2", 1) < .97))

def check(site, lst, out):
    import best
    L = [x for x in json.load(open(lst)) if os.path.exists(os.path.join(site, x[4]))]
    if not L: json.dump({}, open(out, "w")); json.dump([], open(out[:-5] + "_bad.json", "w")); return
    E = best.Ear(L[0][0][:2], int(os.environ.get("THREADS", "4"))); O = {}
    for x in L:
        try: o = E.judge(E.load(os.path.join(site, x[4])), x[1])
        except Exception as e: o = {"err": str(e)[:200]}
        O[x[0]] = {"t": x[1], "f": x[4], "c": best.cost(o), **o}
    json.dump(O, open(out, "w"), ensure_ascii=False); bad = [x for x in L if is_bad(O[x[0]])]
    json.dump(bad, open(out[:-5] + "_bad.json", "w"), ensure_ascii=False)
    print("проверено", len(O), "; не расслышано или лишний звук", len(bad), "; средняя цена", round(sum(o["c"] for o in O.values()) / len(O), 3), "; ошибок проверки", sum("err" in o for o in O.values()), flush=True)

def keep(old, new, oj, nj):
    A, B = json.load(open(oj)), json.load(open(nj)); n = 0
    for i, o in B.items():
        if i in A and o["c"] < A[i]["c"]: shutil.copy(os.path.join(new, o["f"]), os.path.join(old, o["f"])); A[i] = o; n += 1
    json.dump(A, open(oj, "w"), ensure_ascii=False); print("вторая попытка лучше у", n, "из", len(B), "; осталось плохих", sum(is_bad(o) for o in A.values()))

if __name__ == "__main__":
    a = sys.argv[1:]; check(*a[1:]) if a[0] == "check" else keep(*a[1:])
