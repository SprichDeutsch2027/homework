# Sprich-Kern, шаг 7: словарь выбора перевода по корпусам — какие русские леммы чаще всего стоят напротив леммы tr2 (DE / EN).
# Пары предложений: Tatoeba (прямые связи de-ru, en-ru), OPUS TED2020, QED, OpenSubtitles (первые LIM строк); без эталонов tools/sx и без живой проверки (/tmp/kt/tato_hold.txt).
# Леммы: DE / EN — формы словаря tr2 (words/data/tr2/<tl>/f*.json → номер леммы), RU — pymorphy3. Мера — Dice по предложениям; отметка «есть в толковании tr2».
# Выход: words/data/kerntr/<tl>/xNN.json (номер леммы % 64): {"номер": [[русская лемма, Dice × 1000, в толковании 0/1, совместно], …]} — до 5 лучших.
#   python3 tools/kerntr/kt_lex.py de [LIM=2000000]      (≈ 10–15 мин на язык)
import json, os, re, sys, glob, collections, time
import pymorphy3
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
tl = sys.argv[1]; LIM = int(os.environ.get("LIM", "2000000"))
TR = os.path.join(R, "words/data/tr2", tl)
forms, lem = {}, {}
for f in glob.glob(TR + "/f*.json"):
    for k, v in json.load(open(f)).items(): forms[k] = [x for x in (v if isinstance(v, list) else [v]) if x >= 0]
for f in glob.glob(TR + "/l*.json"):
    for k, v in json.load(open(f)).items(): lem[int(k)] = v
print("tr2", len(forms), "форм", len(lem), "лемм", file=sys.stderr)
STOP_SRC = set("""der die das den dem des ein eine einen einem einer eines und oder aber in im ins an am auf aus bei mit nach von vom zu zum zur für über unter vor hinter neben zwischen durch gegen ohne um bis seit
ich du er sie es wir ihr mich dich ihn uns euch mir dir ihm ihnen sich mein dein sein unser euer kein nicht ja nein so wie als dass ob wenn weil the a an and or but of to in on at by for with from
i you he she it we they me him her us them my your his its our their this that these those is are was were be been am do does did have has had not no yes so as if than then there here""".split())
STOP_RU = set("быть это тот этот такой весь свой мой твой наш ваш его ее их он она оно они я ты мы вы себя который что как так же бы ли не ни и а но или да нет вот тоже уже ещё еще".split())
FUNC = {"PREP", "CONJ", "PRCL", "NPRO", "INTJ"}
morph = pymorphy3.MorphAnalyzer()
rc = {}
def rlem(w):
    x = rc.get(w)
    if x is None:
        p = morph.parse(w)[0]; nf = p.normal_form.replace("ё", "е")
        x = None if (p.tag.POS in FUNC or p.tag.POS is None or nf in STOP_RU) else (nf if p.tag.POS != "INFN" else nf)
        rc[w] = x if x else ""
    return x or None
WT = re.compile(r"[A-Za-zÄÖÜäöüß]+(?:['’-][A-Za-zÄÖÜäöüß]+)*")
RT = re.compile(r"[А-Яа-яЁё]+(?:-[А-Яа-яЁё]+)*")
def slem(s):
    out = set()
    for w in WT.findall(s):
        k = w.lower().replace("’", "'")
        if k in STOP_SRC: continue
        for i in forms.get(k, ()):
            if lem[i][0].lower() not in STOP_SRC: out.add(i)
    return out
hold = set()
for line in open("/tmp/kt/tato_hold.txt"):
    a = line.rstrip("\n").split("\t")
    if len(a) == 2: hold.add(a[1])
for f in glob.glob(os.path.join(R, "tools/sx/sx_*.json")):
    for x in json.load(open(f)):
        if x.get("s"): hold.add(x["s"])
        for v in x.get("var") or []: hold.add(v.get("s", ""))
def pairs():
    L3 = {"de": "deu", "en": "eng"}[tl]
    ids = {}
    with open("/tmp/tato/rus_sentences.tsv") as f:
        for line in f:
            a = line.rstrip("\n").split("\t")
            if len(a) == 3: ids[a[0]] = ("ru", a[2])
    with open(f"/tmp/tato/{L3}_sentences.tsv") as f:
        for line in f:
            a = line.rstrip("\n").split("\t")
            if len(a) == 3: ids[a[0]] = ("s", a[2])
    n = 0
    with open("/tmp/tato/links.csv") as f:
        for line in f:
            a, b = line.rstrip("\n").split("\t")[:2]
            x, y = ids.get(a), ids.get(b)
            if x and y and x[0] == "s" and y[0] == "ru" and x[1] not in hold:
                n += 1; yield x[1], y[1], 3
    print("tatoeba", n, file=sys.stderr)
    for c, lim in (("TED2020", 10**9), ("QED", 10**9), ("OpenSubtitles", LIM)):
        d = f"/tmp/opus/x/{c}_{tl}-ru"
        fs = glob.glob(d + f"/*.{tl}-ru.{tl}")
        if not fs: continue
        with open(fs[0]) as A, open(fs[0][:-2] + "ru") as B:
            for i, (s, r) in enumerate(zip(A, B)):
                if i >= lim: break
                s, r = s.strip(), r.strip()
                if not s or not r or len(s) > 160: continue
                yield s, r, 1
        print(c, "ok", file=sys.stderr)
cs, cr = collections.Counter(), collections.Counter()
cp = collections.defaultdict(collections.Counter)
t0 = time.time(); n = 0
for s, r, w in pairs():
    S = slem(s)
    if not S: continue
    Rl = set(x for x in (rlem(t.lower()) for t in RT.findall(r)) if x)
    if not Rl: continue
    n += 1
    for i in S:
        cs[i] += w; d = cp[i]
        for x in Rl: d[x] += w
    for x in Rl: cr[x] += w
    if n % 500000 == 0: print(n, round(time.time() - t0), "с", len(cp), file=sys.stderr)
print("пар", n, round(time.time() - t0), "с", file=sys.stderr)
def gl(g):
    g = re.sub(r"\([^)]*\)|«[^»]*»|\[[^\]]*\]", " ", g or "")
    out = set()
    for c in re.split(r"[;,/]", g):
        ws = c.strip().split()
        for w in ws:
            if re.fullmatch(r"[А-Яа-яЁё-]+", w):
                l = rlem(w.lower())
                if l: out.add(l)
    return out
out = collections.defaultdict(dict)
for i, d in cp.items():
    G = gl(lem[i][1])
    sc = []
    for x, c in d.items():
        if c < 2: continue
        dice = 2 * c / (cs[i] + cr[x])
        sc.append((dice * (2 if x in G else 1), x, dice, 1 if x in G else 0, c))
    sc.sort(reverse=True)
    # на сайт — только то, что использует kerntr.js: есть в толковании, или частое (совместно ≥ 10, Dice ≥ 0,04); до 4 вариантов
    sc = [t for t in sc if t[3] or (t[4] >= 10 and t[2] >= .04)][:4]
    if sc: out[i % 64][str(i)] = [[x, round(dice * 1000), g, c] for _, x, dice, g, c in sc]
D = os.path.join(R, "words/data/kerntr", tl); os.makedirs(D, exist_ok=True)
tot = 0
for b in range(64):
    json.dump(out.get(b, {}), open(os.path.join(D, "x%02x.json" % b), "w"), ensure_ascii=False, separators=(",", ":")); tot += len(out.get(b, {}))
print("лемм", tot, file=sys.stderr)
