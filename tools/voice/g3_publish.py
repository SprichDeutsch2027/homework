# Sprich-Stimme, Г6 (24.12): выкладка готовых частей боевой озвучки в main — с проверкой против нынешних записей.
#   python3 tools/voice/g3_publish.py fetch RUN DIR [de|en]            → скачать артефакты prod-<язык>-<часть> запуска RUN в DIR/prod-… (готовые пропускаются)
#   python3 tools/voice/g3_publish.py fetch_best RUN DIR              → оценки нынешних записей сайта (ветка «Лучшая озвучка»: артефакты best-<язык>-<i>, те же «уши» best.py)
#   python3 tools/voice/g3_publish.py report DIR PLAN_DIR [--best DIR] [--keep best_final.json] → сколько готово / нет / не расслышано, кого не ставим; пишет DIR/take.json, DIR/missing_<язык>.json (для --ids)
#        --keep (25.12): записи, уже заменённые «Лучшей озвучкой» (main tools/voice/best_final.json, поле set: [источник, цена новой, цена старой]), меняем только если новая не хуже их цены (+0,05);
#        в lex/ и ex/ (отдельные слова и примеры — голос между записями не обязан совпадать) «сломавшиеся» (нынешнюю узнали точно, новую нет) тоже не ставим.
#        PLAN_DIR — папка с part_<язык>_NNN.json (артефакт prod-plan того же запуска)
#   python3 tools/voice/g3_publish.py apply DIR SITE                  → скопировать записи из take.json в SITE/words/audio (SITE — рабочая копия main); старый файл заменяется
#   python3 tools/voice/g3_publish.py rate SITE f,m                   → папки с новым голосом играют без замедления (words/voice.js, say.js; ?v= поднять вручную там, где они подключены)
# Правило: новая запись ставится всегда, кроме случая, когда её не расслышали и со второй попытки (g3_judge.is_bad), а нынешняя по тем же «ушам» лучше. Голос на сайте должен быть один.
import glob, json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); REPO = "SprichDeutsch2027/homework"

def arts(run):
    out, p = [], 1
    while True:
        j = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/actions/runs/{run}/artifacts?per_page=100&page={p}"], capture_output=True, text=True, check=True).stdout)["artifacts"]
        out += j; p += 1
        if len(j) < 100: return out

def fetch(run, d, pat):
    os.makedirs(d, exist_ok=True); n = 0
    for a in arts(run):
        t = os.path.join(d, a["name"])
        if not re.match(pat, a["name"]) or os.path.isdir(t): continue
        with open(t + ".zip", "wb") as f: subprocess.run(["gh", "api", f"repos/{REPO}/actions/artifacts/{a['id']}/zip"], stdout=f, check=True)
        shutil.unpack_archive(t + ".zip", t, "zip"); os.remove(t + ".zip"); n += 1
    print("скачано", n, "частей; всего", len([x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x))]))

def _n(s): s = s.lower().replace("ß", "ss"); return " ".join(re.sub(r"[^\w\s]", " ", s).split())
def exact(t, o): return any(h and _n(h) == _n(t) for h in (o.get("w1"), o.get("w2")))

def report(d, plan, best=None, keep=None):
    from g3_judge import is_bad
    from best import cost
    J, F, OLD = {}, {}, {}
    for f in glob.glob(f"{d}/prod-*/judge_*.json"):
        if not f.endswith("_bad.json"): J.update(json.load(open(f)))
    for f in glob.glob(f"{d}/prod-*/*/*/*.mp3"): F["/".join(f.split("/")[-3:])] = f
    for f in glob.glob(f"{best}/**/listen_*.json", recursive=True) if best else []:
        tl = os.path.basename(f).split("_")[1]
        for k, o in json.load(open(f)).items(): OLD[f"{tl}/{k}"] = o
    take = {}; KS = json.load(open(keep))["set"] if keep else {}
    for tl in ("de", "en"):
        P = [x for f in sorted(glob.glob(f"{plan}/part_{tl}_*.json")) for x in json.load(open(f))]
        if not P: continue
        miss, bad, held, cmp, broke, ex = [], [], [], [0, 0, 0], [], [0, 0, 0]; kept = [0, 0]
        for iid, text, v, lv, rel, kb in P:
            if rel not in F or os.path.getsize(F[rel]) < 1500: miss.append(iid); continue
            o = J.get(iid); b = OLD.get(rel)
            if o and b and not o.get("err"):
                c, k = o["c"], cost(b); cmp[0 if c < k - .05 else 2 if c > k + .05 else 1] += 1
                if not re.search(r"\d", o.get("w1", "") + b.get("w1", "")):      # точно услышано (без цифр: «10» / «zehn» — не ошибка голоса)
                    x, y = exact(text, o), exact(text, b); ex[0] += 1; ex[1] += x; ex[2] += y
                    if y and not x:
                        broke.append(iid)
                        if rel.split("/")[1] in ("lex", "ex"): kept[1] += 1; continue
            if o and is_bad(o):
                bad.append([text, o.get("w1"), o.get("w2"), o["c"], cost(b) if b else None])
                if b and cost(b) < o["c"]: held.append(iid); continue
            if rel in KS and o and not o.get("err") and o["c"] > KS[rel][1] + .05: kept[0] += 1; continue
            take[rel] = F[rel]
        json.dump(broke, open(f"{d}/broke_{tl}.json", "w"))   # сайт услышан точно, новая — нет: кандидаты на переозвучку комиссией (g3_jury.py, ALLTAKES=1)
        if ex[0]: print(f"{tl}: услышано точно (small/turbo, {ex[0]} записей без цифр): новая {ex[1]}, сайт {ex[2]}; «сломались» {len(broke)} → broke_{tl}.json")
        json.dump(miss, open(f"{d}/missing_{tl}.json", "w")); json.dump(bad, open(f"{d}/bad_{tl}.json", "w"), ensure_ascii=False, indent=0)
        print(f"{tl}: в плане {len(P)}, готово {len(P) - len(miss)}, нет {len(miss)}; не расслышано {len(bad)}, из них оставляем нынешнюю {len(held)}; без оценки {sum(1 for x in P if x[4] in F and x[0] not in J)}; против нынешних: лучше {cmp[0]}, так же {cmp[1]}, хуже {cmp[2]}"
              + (f"; оставляем нынешнюю: лучше «Лучшей озвучки» {kept[0]}, «сломавшиеся» в lex/ex {kept[1]}" if any(kept) else ""))
    json.dump(take, open(f"{d}/take.json", "w")); print("ставим", len(take), "записей,", round(sum(os.path.getsize(f) for f in take.values()) / 1e6), "МБ")

def apply(d, site):
    T = json.load(open(f"{d}/take.json")); a = b = 0
    for rel, f in T.items():
        dst = os.path.join(site, "words", "audio", rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
        a += os.path.getsize(dst) if os.path.exists(dst) else 0; b += os.path.getsize(f); shutil.copy(f, dst)
    print("заменено", len(T), "записей; было", round(a / 1e6), "МБ, стало", round(b / 1e6), "МБ")

def rate(site, dirs):
    rx = "/\\/(" + "|".join(dirs.split(",")) + ")\\/[^/]+$/"
    p = f"{site}/words/voice.js"; s = open(p).read(); o = "a.playbackRate = (rate || 1) * VO.rate"; n = "a.playbackRate = (rate || 1) * (VO.nv.test(url) ? 1 : VO.rate)"
    if o in s: s = s.replace(o, n).replace("VO.miss = new Set();", f"VO.nv = {rx};     // папки с новым голосом (v5, 24.12): играют на своей скорости — преподаватель принял их без замедления\nVO.miss = new Set();", 1)
    else: s = re.sub(r"VO\.nv = /.*?/;", lambda m: f"VO.nv = {rx};", s, count=1)
    assert n in s and "VO.nv = " in s; open(p, "w").write(s)
    p = f"{site}/say.js"; s = open(p).read(); o = "au.defaultPlaybackRate = au.playbackRate = (key(text).split(\" \").length > 3 ? .88 : .95) * rate;"; n = "const nv = NV.test(u); au.defaultPlaybackRate = au.playbackRate = (nv ? 1 : key(text).split(\" \").length > 3 ? .88 : .95) * rate;"
    if o in s: s = s.replace(o, n).replace("au.onloadedmetadata = len > 18", "au.onloadedmetadata = !nv && len > 18", 1).replace("  let BAD = [];", f"  const NV = {rx};      // папки с новым голосом (v5, 24.12) — без замедления\n  let BAD = [];", 1)
    else: s = re.sub(r"const NV = /.*?/;", lambda m: f"const NV = {rx};", s, count=1)
    assert n in s and "const NV = " in s and "!nv && len > 18" in s; open(p, "w").write(s); print("без замедления:", dirs)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "fetch": fetch(a[1], a[2], rf"prod-({a[3] if len(a) > 3 else 'de|en'})-\d+$")
    elif a[0] == "fetch_best": fetch(a[1], a[2], r"best-(de|en)-\d+$")
    elif a[0] == "report": report(a[1], a[2], a[a.index("--best") + 1] if "--best" in a else None, a[a.index("--keep") + 1] if "--keep" in a else None)
    elif a[0] == "apply": apply(a[1], a[2])
    elif a[0] == "rate": rate(a[1], a[2])
