"""Свой «интеллект» простых замен для «Чтива»: модель BERT читает корпус реальных текстов и ищет для трудных слов (B1+) простые замены.
Метод LSBert (Qiang et al. 2020): модели дают предложение и то же предложение, где трудное слово закрыто [MASK], —
она видит исходное слово и предлагает слова, которые подходят по смыслу и по контексту. Затем:
  • оставляем только слова проще (A1–B1 и ниже уровнем, чем исходное), той же части речи, не то же слово;
  • складываем голоса по многим предложениям (одно случайное предложение не решает);
  • проверяем смысл: «отпечаток» (вектор) исходного слова и замены в тех же предложениях должны быть близки.
Результат — tools/reader/auto_<язык>.tsv (кандидаты с оценками); проверенные строки берёт easy.py.
  python3 tools/reader/lsbert.py de    (нужны torch, transformers; модели deepset/gbert-base, google-bert/bert-base-uncased;
  python3 tools/reader/lsbert.py en     корпуса UD в /tmp/ud: UD_German-HDT, UD_German-GSD, UD_English-EWT, UD_English-GUM)"""
import collections, glob, json, math, os, random, re, sys, time
import torch
from transformers import AutoTokenizer, AutoModelForMaskedLM

TL = sys.argv[1]
K = int(os.environ.get("K", "5"))                 # предложений на слово
HERE = os.path.dirname(os.path.abspath(__file__)); RD = os.path.join(HERE, "..", "..", "words", "data", "read")
MODEL = {"de": "deepset/gbert-base", "en": "google-bert/bert-base-uncased"}[TL]
CORP = {"de": sorted(glob.glob("/tmp/ud/UD_German-HDT/*.conllu")) + glob.glob("/tmp/ud/UD_German-GSD/*train*.conllu"),
        "en": glob.glob("/tmp/ud/UD_English-EWT/*train*.conllu") + glob.glob("/tmp/ud/UD_English-GUM/*train*.conllu")}[TL]
LV = ["A1", "A2", "B1", "B2", "C1", "C2"]
P2M = {"NOUN": "N", "VERB": "V", "ADJ": "A", "ADV": "R"}
torch.set_num_threads(int(os.environ.get("THREADS", "2")))

d = json.load(open(f"{RD}/{TL}.json")); L = d["L"]
morph = json.load(open(f"{RD}/morph_{TL}.json"))["f"]
# лемма+часть речи → уровень
lv = {}
if TL == "de":
    pos_of = collections.defaultdict(set)
    for f, rs in morph.items():
        for r in rs: pos_of[r[0]].add(r[1])
    for i, e in enumerate(L):
        for p in pos_of.get(i, set()) or {"R"}: lv.setdefault((e[0].lower(), p), e[1])
    def analyse(w):                                # форма → [(лемма, M-часть речи)]
        return [(L[r[0]][0], r[1]) for r in morph.get(w.lower(), [])] or ([(L[d["F"][w.lower()]][0], "R")] if w.lower() in d["F"] else [])
else:
    for e in L:
        for p in "NVAR": lv.setdefault((e[0].lower(), p), e[1])
    def analyse(w):
        out = [(r[0], r[1]) for r in morph.get(w.lower(), [])]
        return out or ([(w.lower(), "R")] if w.lower() in d["F"] else [])

def sents():
    for fn in CORP:
        cur = []
        for line in open(fn, encoding="utf8"):
            if not line.strip():
                if 7 <= len(cur) <= 35: yield cur
                cur = []; continue
            if line[0] == "#": continue
            c = line.split("\t")
            if "-" in c[0] or "." in c[0]: continue
            cur.append((c[1], c[2], c[3]))

# 1. предложения для трудных слов
t0 = time.time(); ctx = collections.defaultdict(list)
for s in sents():
    for k, (w, lem, up) in enumerate(s):
        if up not in P2M or not w.isalpha() or len(w) < 4: continue
        if TL == "de" and up == "NOUN" and not w[0].isupper(): continue
        l = lv.get((lem.lower(), P2M[up]))
        if not l or LV.index(l) < 2: continue
        key = (lem, up)
        if len(ctx[key]) < K: ctx[key].append(([x[0] for x in s], k))
print(f"{TL}: трудных лемм в корпусе {len(ctx)}, {time.time()-t0:.0f} с", flush=True)

from transformers import BertTokenizerFast
tok = BertTokenizerFast.from_pretrained(MODEL, do_lower_case=(TL == "en")); from transformers import BertForMaskedLM
model = BertForMaskedLM.from_pretrained(MODEL).eval()
if os.environ.get("Q", "1") == "1": model = torch.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)   # int8: ~2× быстрее на процессоре
def detok(ws): return re.sub(r" ([.,;:!?)»“])", r"\1", " ".join(ws)).replace("( ", "(").replace("„ ", "„")

@torch.no_grad()
def predict_many(items, n=40):                  # все предложения слова одним пакетом
    pairs = [(detok(ws), detok(ws[:k] + [tok.mask_token] + ws[k + 1:])) for ws, k in items]
    enc = tok([a for a, _ in pairs], [b for _, b in pairs], return_tensors="pt", truncation=True, max_length=96, padding=True)
    lo = model(**enc).logits; out = []
    for r in range(len(pairs)):
        mi = (enc["input_ids"][r] == tok.mask_token_id).nonzero()
        if not len(mi): out.append([]); continue
        pr = torch.softmax(lo[r, mi[0, 0]], -1); top = torch.topk(pr, n)
        out.append([(tok.convert_ids_to_tokens(int(i)), float(p)) for p, i in zip(top.values, top.indices)])
    return out

# 2. подстановки; результат дописывается по ходу (можно прерывать и запускать снова)
PART = os.path.join(HERE, f"auto_{TL}.part.tsv")
done = set()
if os.path.exists(PART):
    for line in open(PART): done.add(tuple(line.split("\t")[:2]))
MAXN = int(os.environ.get("MAXN", "9000")); STOP = time.time() + float(os.environ.get("SECONDS_LEFT", "1e9"))
keys = sorted(ctx, key=lambda k: (-len(ctx[k]), k))[:MAXN]
todo = [k for k in keys if k not in done]
print(f"{TL}: осталось {len(todo)} из {len(keys)}", flush=True)
t0 = time.time(); fo = open(PART, "a")
for n, (lem, up) in enumerate(todo):
    if time.time() > STOP: break
    hl = lv[(lem.lower(), P2M[up])]; votes = collections.Counter(); seen = collections.Counter(); surf = {}
    for (ws, k), preds in zip(ctx[(lem, up)], predict_many(ctx[(lem, up)])):
        orig = ws[k].lower()
        for c, p in preds:
            if c.startswith("##") or not c.isalpha() or c.lower() == orig or len(c) < 2: continue
            for cl, cp in analyse(c):
                if cp != P2M[up] or cl.lower() == lem.lower(): continue
                l = lv.get((cl.lower(), cp))
                if not l or LV.index(l) >= LV.index(hl) or LV.index(l) > 2: continue
                votes[cl] += p; seen[cl] += 1; surf.setdefault(cl, c)
                break
    rows = [[lem, up, hl, c, lv[(c.lower(), P2M[up])], round(v, 4), seen[c], len(ctx[(lem, up)]), surf[c]] for c, v in votes.most_common(8)]
    if not rows: rows = [[lem, up, hl, "", "", 0, 0, len(ctx[(lem, up)]), ""]]
    for r in rows: fo.write("\t".join(map(str, r)) + "\n")
    fo.flush()
    if n % 300 == 0: print(f"  {n}/{len(todo)} {time.time()-t0:.0f} с", flush=True)
fo.close()
left = len([k for k in keys if k not in done]) - (n + 1 if todo else 0)
if left <= 0:                                    # всё готово — итоговый файл
    with open(os.path.join(HERE, f"auto_{TL}.tsv"), "w") as f:
        f.write("lemma\tpos\tlv\tcand\tclv\tvotes\tseen\tctx\tform\n")
        for line in open(PART):
            if line.split("\t")[3]: f.write(line)
    print(f"{TL}: готово")
else: print(f"{TL}: осталось ~{left}")
