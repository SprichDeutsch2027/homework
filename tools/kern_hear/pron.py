#!/usr/bin/env python3
"""Sprich-Kern · произношение по звукам (план «Sprich-Kern на уроках», этап 6).

Шаг 1 (16.12.2026): слова ученика → звуки (фонемы) моделью wav2vec2 (facebook/wav2vec2-xlsr-53-espeak-cv-ft, ≈1,2 ГБ) → сравнение с эталоном.
Шаг 1в (16.12.2026): оценка по вероятностям звуков (GOP) — замена, которую модель сама допускала (P(ожидаемый)/P(услышанный) ≥ порога,
порог подобран по голосу преподавателя: 80 % его «ошибок модели» прощаются), не считается ошибкой ученика — так видно, где ученик правда говорит u вместо ü.
Шаг 1б (16.12.2026, решение преподавателя): ЭТАЛОН — то, как слово произносит ПРЕПОДАВАТЕЛЬ, и улучшенный голосовой движок Sprich-Stimme;
запись слова из словаря сайта — только запас, когда нет ни того, ни другого.
  • голос преподавателя: его речь с уроков («чёрный ящик»: audio/<день>/<id>.m4a + расшифровка data/<день>/<ученик>.tchx) — слова немецкого /
    английского словаря, расслышанные уверенно, → звуки → pron/teacher.json (варианты произношения каждого слова, копятся навсегда: записи
    стираются через 60 дней, а звуки остаются). Тот же распознаватель на голосе преподавателя — ещё и КАЛИБРОВКА: если модель и у преподавателя
    слышит ü как u, это ошибка модели, а не ученика (pron/teacher_cal.json — как часто модель «ошибается» в каждом звуке на голосе преподавателя).
  • движок Sprich-Stimme: его транскрипции слов (words/data/ipa/<язык>/pXX.json на сайте; обновляются, когда движок улучшается) и, когда
    у движка появится свой голос, — его записи (kern.json "stimme_audio": "words/audio/{l}/stimme/{h}.mp3" — путь от адреса сайта).
  Ученик прав, если звучит как ЛЮБОЙ из эталонов (вариантов преподавателя или движка): берётся ближайший.
Звуки сводятся к одному набору (canon): у словаря, преподавателя, движка и ученика — одинаковые обозначения; распознаватель ограничен звуками
языка урока (без этого многоязычная модель иногда «слышит» китайские слоги).

  venv/bin/python tools/pron.py <папка kern> [--days 3] [--max 1200] [--tmax 1500]
Запускает сам hear.py ночью, когда Mac свободен (урок начался — останавливает). Нужны torch и transformers (hear.py ставит их сам один раз).
Пишет: data/<день>/<ученик>.pron (по слову: какой эталон ближе — t преподаватель / e движок / s запись сайта), pron/teacher*.json,
model/pron_model.json (сводка за 30 дней), model/ref_diff.json и reports/<день>/pron.md (коротко — для вечернего разбора).
"""
import collections, datetime, difflib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request, wave

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
K = os.path.abspath(ARGS[0] if ARGS else os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA, CLIPS, AUDIO, MODEL, REP = (os.path.join(K, d) for d in ("data", "clips", "audio", "model", "reports"))
CACHE = os.path.join(K, "pron"); os.makedirs(os.path.join(CACHE, "ref"), exist_ok=True)
CFG = {"pron_model": "facebook/wav2vec2-xlsr-53-espeak-cv-ft", "site": "https://sprichdeutsch2027.github.io/homework/", "audio": "https://raw.githubusercontent.com/SprichDeutsch2027/homework/audio/", "stimme_audio": ""}
try: CFG.update(json.load(open(os.path.join(K, "kern.json"))))
except Exception: pass
def opt(name, d):
    for a in sys.argv:
        if a.startswith(f"--{name}="): return type(d)(a.split("=", 1)[1])
    if f"--{name}" in sys.argv:
        i = sys.argv.index(f"--{name}")
        if i + 1 < len(sys.argv): return type(d)(sys.argv[i + 1])
    return d
DAYS, MAXW, TMAX = opt("days", 3), opt("max", 1200), opt("tmax", 1500)
def log(*a): print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "pron:", *a, flush=True)
def jl(p):
    out = []
    try:
        for ln in open(p, encoding="utf-8"):
            try: out.append(json.loads(ln))
            except Exception: pass
    except OSError: pass
    return out
def jload(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def jsave(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); tmp = p + ".tmp"; json.dump(o, open(tmp, "w", encoding="utf-8"), ensure_ascii=False); os.replace(tmp, p)

M32 = 0xFFFFFFFF
def imul(a, b): return ((a & M32) * (b & M32)) & M32
def u16(s): b = s.encode("utf-16-le"); return [b[i] | b[i + 1] << 8 for i in range(0, len(b), 2)]
def cyrb53(s):                           # копия voH() из words/voice.js — имя файла записи словаря
    h1, h2 = 0xdeadbeef, 0x41c6ce57
    for c in u16(s): h1 = imul(h1 ^ c, 2654435761); h2 = imul(h2 ^ c, 1597334677)
    h1 = imul(h1 ^ (h1 >> 16), 2246822507) ^ imul(h2 ^ (h2 >> 13), 3266489909)
    h2 = imul(h2 ^ (h2 >> 16), 2246822507) ^ imul(h1 ^ (h1 >> 13), 3266489909)
    n = 4294967296 * (2097151 & h2) + (h1 & M32); d = "0123456789abcdefghijklmnopqrstuvwxyz"; out = ""
    while True:
        n, r = divmod(n, 36); out = d[r] + out
        if not n: return out
def trH(s):                              # копия M.trH из morph.js — корзина транскрипций words/data/ipa/<язык>/pXX.json
    h = 0x811c9dc5
    for c in u16(s): h = imul(h ^ c, 0x01000193)
    return h

# ---- один набор звуков для всех источников ----
ATOMS = {"de": "p b t d k g f v s z ʃ ʒ ç x h m n ŋ l R j a aː e eː ɛ i iː ɪ o oː ɔ u uː ʊ y yː ø øː œ ə ɐ aɪ aʊ ɔʏ".split(),
         "en": "p b t d k g f v s z ʃ ʒ h m n ŋ l R j w θ ð i iː ɪ eː ɛ æ a aː ɑ ʌ ɔ ɒ oː ʊ u uː ə ɚ aɪ aʊ ɔʏ".split()}
ALLA = sorted({a for v in ATOMS.values() for a in v}, key=len, reverse=True)
TOKMAP = {"ai": "aɪ", "au": "aʊ", "ɔø": "ɔʏ", "ɔy": "ɔʏ", "øi": "ɔʏ", "y:": "yː"}
SUBS = [("ɡ", "g"), ("ɹ", "R"), ("ʁ", "R"), ("ʀ", "R"), ("ɾ", "R"), ("r", "R"), ("ɕ", "ç"), ("ʏ", "y"), ("ɝ", "ɚ"), ("ɜː", "ɚ"), ("ɜ", "ə"),
        ("ɑː", "aː"), ("ɛː", "eː"), ("eɪ", "eː"), ("oʊ", "oː"), ("əʊ", "oː"), ("ɔɪ", "ɔʏ"), ("n̩", "ən"), ("l̩", "əl"), ("m̩", "əm"), (":", "ː")]
MERGE = {("a", "ɪ"): "aɪ", ("a", "ʊ"): "aʊ", ("ɔ", "y"): "ɔʏ", ("ɔ", "ɪ"): "ɔʏ", ("ɔ", "ø"): "ɔʏ", ("e", "ɪ"): "eː", ("o", "ʊ"): "oː", ("ə", "ʊ"): "oː"}
def canon(x):
    """строка IPA или список звуков модели → список звуков одного набора (ATOMS)"""
    if isinstance(x, (list, tuple)): x = "".join(TOKMAP.get(t, t) for t in x)
    s = str(x)
    for a, b in SUBS: s = s.replace(a, b)
    s = re.sub(r"[ˈˌ.‿~ʔ\-\s()̀-ͯ]", "", s)
    out, i = [], 0
    while i < len(s):
        for a in ALLA:
            if s.startswith(a, i): out.append(a); i += len(a); break
        else: i += 1
    return out

def decode(path):
    """любой звук → float32 16 кГц моно (macOS: afconvert; иначе ffmpeg)"""
    import numpy as np
    tmp = tempfile.mktemp(suffix=".wav")
    try:
        if shutil.which("afconvert"): subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", path, tmp], check=True, capture_output=True, timeout=120)
        else: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ar", "16000", "-ac", "1", tmp], check=True, capture_output=True, timeout=120)
        with wave.open(tmp) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    except Exception: return None
    finally:
        if os.path.exists(tmp): os.remove(tmp)

class Phon:
    def __init__(self):
        import torch
        from transformers import AutoFeatureExtractor, AutoTokenizer, Wav2Vec2ForCTC
        self.torch = torch; m = CFG["pron_model"]
        self.fe = AutoFeatureExtractor.from_pretrained(m); self.tok = AutoTokenizer.from_pretrained(m, do_phonemize=False)
        self.m = Wav2Vec2ForCTC.from_pretrained(m).eval(); self.mask = {}
        try: torch.set_num_threads(max(1, (os.cpu_count() or 2) - 1))
        except Exception: pass
    def lmask(self, l):
        """маска: только звуки языка урока (и служебные знаки) — без китайских слогов и т. п."""
        if l not in self.mask:
            A = set(ATOMS.get(l, ATOMS["de"])); n = self.m.config.vocab_size; m = self.torch.full((n,), float("-inf"))
            for k, i in self.tok.get_vocab().items():
                if i >= n: continue
                if k.startswith("<") or k == "|": m[i] = 0; continue
                if any(c.isdigit() or c == "." for c in k): continue
                c = canon([k])
                if c and all(a in A for a in c): m[i] = 0
            self.mask[l] = m
        return self.mask[l]
    def __call__(self, a, l="de"):
        if a is None or len(a) < 16000 * 0.12: return []
        iv = self.fe(a, sampling_rate=16000, return_tensors="pt").input_values
        with self.torch.no_grad(): lg = self.m(iv).logits[0]
        ids = (lg + self.lmask(l)).argmax(-1)
        return canon([p for p in self.tok.decode(ids).split() if p])
    def amap(self, l):
        """матрица «токен модели → звук набора» (только токены из одного звука): вероятность звука = сумма вероятностей его токенов"""
        if ("A", l) not in self.mask:
            at = ATOMS.get(l, ATOMS["de"]); n = self.m.config.vocab_size; M = self.torch.zeros((len(at), n))
            for k, i in self.tok.get_vocab().items():
                if i >= n or k.startswith("<") or k == "|" or any(c.isdigit() or c == "." for c in k): continue
                c = canon([k])
                if len(c) == 1 and c[0] in at: M[at.index(c[0]), i] = 1
            self.mask[("A", l)] = (at, M)
        return self.mask[("A", l)]
    def run(self, a, l="de"):
        """звуки + для каждого звука средние вероятности звуков набора на его кадрах (для оценки по вероятностям, GOP)"""
        if a is None or len(a) < 16000 * 0.12: return [], []
        iv = self.fe(a, sampling_rate=16000, return_tensors="pt").input_values
        with self.torch.no_grad(): pr = (self.m(iv).logits[0] + self.lmask(l)).softmax(-1)
        at, M = self.amap(l); pa = pr @ M.T; ids = pr.argmax(-1).tolist(); vocab = self.tok.convert_ids_to_tokens(list(range(pr.shape[-1])))
        segs, prev = [], None
        for t, i in enumerate(ids):
            tk = vocab[i] if i < len(vocab) else "<pad>"
            if tk.startswith("<") or tk == "|": prev = None; continue
            if i == prev: segs[-1][2] = t + 1
            else: segs.append([tk, t, t + 1])
            prev = i
        G, PO = [], []
        for tk, t1, t2 in segs:
            v = pa[t1:t2].mean(0).tolist(); d = {at[j]: round(x, 3) for j, x in enumerate(v) if x >= .01}
            for c in canon([tk]):
                if G and (G[-1], c) in MERGE:                                   # два токена подряд = дифтонг (как в canon по строке)
                    m = MERGE[(G[-1], c)]; q = PO[-1]; G[-1] = m; PO[-1] = {k: max(q.get(k, 0), d.get(k, 0)) for k in set(q) | set(d)}
                else: G.append(c); PO.append(d)
        return G, PO

def norm(w): return re.sub(r"[^\wäöüß'-]", "", str(w).lower()).strip("'-")

# ---- эталоны ----
SITEP = os.path.join(CACHE, "ref_ph.json"); SITE = jload(SITEP, {})          # запись слова из словаря сайта → звуки (запас)
# 25.12: записи слов — в ветке audio на GitHub (CFG["audio"]; Cloudflare отвечает питону 403). Пустые ответы прежней версии сбрасываем один раз: в них попали и сбои сети
if SITE.get("_v") != 2: SITE = {"_v": 2, **{k: v for k, v in SITE.items() if v and k != "_v"}}
STP = os.path.join(CACHE, "stimme_ph.json"); STA = jload(STP, {})            # запись голоса движка → звуки (когда появится)
TP = os.path.join(CACHE, "teacher.json"); TEA = jload(TP, {})                # "l|слово" → {"v": {"звуки через пробел": n}, "last": день}
TCP = os.path.join(CACHE, "teacher_cal.json"); TCAL = jload(TCP, {})         # "l|звук" → {"n", "err", "as": {…}}: как модель слышит голос преподавателя
TDP = os.path.join(CACHE, "teacher_done.txt")
IPA = {}

def fetch(url, p, max_age=None):
    if os.path.exists(p) and (max_age is None or time.time() - os.path.getmtime(p) < max_age): return p
    fetch.net = False                     # True — не ответили (сеть, лимит): «записи нет» так не запоминаем; 404 — записи правда нет
    try:
        with urllib.request.urlopen(url, timeout=20) as r: b = r.read()
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(b); return p
    except Exception as e: fetch.net = getattr(e, "code", 0) != 404; return p if os.path.exists(p) else None

def ipa_ref(l, w):
    """транскрипции движка Sprich-Stimme (все чтения омографа) → [[звуки], …]; корзина обновляется раз в 3 дня"""
    out = []
    for cand in dict.fromkeys([w, w.lower(), w[:1].upper() + w[1:].lower()]):
        b = f"p{trH(cand) % 256:02x}"; key = f"{l}/{b}"
        if key not in IPA:
            p = fetch(CFG["site"] + f"words/data/ipa/{l}/{b}.json", os.path.join(CACHE, "ipa", l, b + ".json"), max_age=3 * 86400)
            IPA[key] = jload(p, {}) if p else {}
        v = IPA[key].get(cand)
        for s in (v if isinstance(v, list) else [v] if v else []):
            c = canon(s)
            if c and c not in out: out.append(c)
    return out

def audio_ref(P, store, l, w, rel):
    k = f"{l}|{w}"
    if k in store: return store[k]
    h = cyrb53(w); p = fetch((CFG["audio"] if store is SITE else CFG["site"]) + rel.format(l=l, h=h), os.path.join(CACHE, "ref" if store is SITE else "stimme", l, h + ".mp3"))
    if not p and fetch.net: return None
    store[k] = (P(decode(p), l) or None) if p else None
    return store[k]
def site_ref(P, l, w): return audio_ref(P, SITE, l, w, "words/audio/{l}/lex/{h}.mp3")
def stimme_ref(P, l, w): return audio_ref(P, STA, l, w, CFG["stimme_audio"]) if CFG.get("stimme_audio") else None

def teacher_refs(l, w):
    v = (TEA.get(f"{l}|{w}") or {}).get("v") or {}
    return [x.split() for x, _ in sorted(v.items(), key=lambda kv: -kv[1])[:4]]

def gop_thr(l, ph):
    """порог «модель просто не уверена»: P(ожидаемый звук) / P(услышанный) — подобран по голосу преподавателя (80 % его «ошибок модели» прощаются)"""
    c = TCAL.get(f"{l}|{ph}") or {}; r = sorted(c.get("r") or [])
    if len(r) >= 10: return min(.6, max(.03, r[int(len(r) * .2)]))
    return float(CFG.get("gop_k", .1))
def ratio(po, r, g):
    """P(ожидаемый) / P(услышанный); у разных звуков долгий и краткий считаются вместе (y + yː против u + uː)"""
    po = po or {}; br, bg = r.rstrip("ː"), g.rstrip("ː")
    if br == bg: pr, pg = po.get(r, 0), po.get(g, 0)
    else: pr, pg = po.get(br, 0) + po.get(br + "ː", 0), po.get(bg, 0) + po.get(bg + "ː", 0)
    return round(pr / max(pg, 1e-3), 3)
def ed_ops(ref, got, post=None, l="de", sr=None):
    """разница эталон → услышанное. С post (вероятности звуков): замена звука, который модель тоже допускала
    (P(ожидаемый)/P(услышанный) ≥ порога), — не ошибка ученика, а неуверенность модели. sr — сюда пишутся такие пары (для калибровки)"""
    ops, ed = [], 0
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ref, b=got, autojunk=False).get_opcodes():
        if t == "equal": continue
        if t == "replace" and post is not None and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                rp, gp = ref[i1 + k], got[j1 + k]; q = ratio(post[j1 + k] if j1 + k < len(post) else None, rp, gp)
                if sr is not None: sr.append([rp, gp, q])
                if q >= gop_thr(l, rp): continue
                ops.append([t, rp, gp]); ed += 1
            continue
        if t == "replace" and post is not None:
            # разной длины (лишний звук на стыке слов и т. п.): каждому ожидаемому звуку — услышанный, где модель его больше всего допускала
            ur, used, last = [], set(), j1 - 1
            for k in range(i1, i2):
                rp = ref[k]; cand = [(ratio(post[j] if j < len(post) else None, rp, got[j]), j) for j in range(last + 1, j2)]
                q, j = max(cand) if cand else (0.0, None)
                if j is not None and sr is not None: sr.append([rp, got[j], q])
                if j is not None and q >= gop_thr(l, rp): used.add(j); last = j
                else: ur.append(rp)
            ug = [got[j] for j in range(j1, j2) if j not in used]
            if ur or ug: ops.append(["replace" if ur and ug else "delete" if ur else "insert", " ".join(ur), " ".join(ug)]); ed += max(len(ur), len(ug))
            continue
        ops.append([t, " ".join(ref[i1:i2]), " ".join(got[j1:j2])]); ed += max(i2 - i1, j2 - j1)
    return ops, ed

def split_run(prim, got):
    """звуки всего пробега → по словам (номера звуков): выравнивание с эталонами слов подряд"""
    R, owner = [], []
    for wi, ref in enumerate(prim): R += ref; owner += [wi] * len(ref)
    per = [[] for _ in prim]
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(a=R, b=got, autojunk=False).get_opcodes():
        if t == "insert": wi = owner[i1 - 1] if i1 else 0
        else: wi = owner[i1] if i1 < len(owner) else owner[-1]
        if t in ("replace", "equal") and i2 - i1 > 1 and owner[i2 - 1] != owner[i1] and (j2 - j1) == (i2 - i1):
            for k in range(i2 - i1): per[owner[i1 + k]].append(j1 + k)     # равные куски через границу — звук к своему слову
        else: per[wi] += list(range(j1, j2))
    return per                                                                   # номера звуков пробега по словам

def runs_of(words, l, pmin, P=None, need_ref=True):
    """слова подряд, у которых есть эталон, — «пробеги»: звуки распознаются на всём пробеге (точнее, чем резать по словам)"""
    runs, cur = [], []
    for w in words or []:
        try: word, s_, e_, p_ = w[0], float(w[1]), float(w[2]), float(w[3])
        except Exception: continue
        k = norm(word); ok = None
        if len(k) >= 2 and p_ >= pmin:
            ipa = ipa_ref(l, word.strip(".,!?;:«»\"'()")) or ipa_ref(l, k)
            ok = (ipa, teacher_refs(l, k)) if (ipa or not need_ref) else None
            if need_ref and ok and not ok[0] and not ok[1]: ok = None
        if ok is not None: cur.append((k, s_, e_, ok[0], ok[1]))
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    return runs

# ---- голос преподавателя: варианты слов и калибровка распознавателя ----
def teacher_pass(P):
    done = set(open(TDP, encoding="utf-8").read().split()) if os.path.exists(TDP) else set()
    days = sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)]) if os.path.isdir(DATA) else []
    n_w = n_t = 0; new_done = []
    for day in days:
        dd = os.path.join(DATA, day)
        for fn in sorted(os.listdir(dd)):
            if not fn.endswith(".tchx"): continue
            for r in jl(os.path.join(dd, fn)):
                tid = r.get("id")
                if not tid or tid in done or r.get("skip"): continue
                if n_w >= TMAX: break
                done.add(tid); new_done.append(tid)
                l = (r.get("lang") or "")[:2]
                if l not in ("de", "en") or not r.get("w"): continue                  # русская / украинская речь — не эталон
                path = next((os.path.join(AUDIO, tid[:10], tid + e) for e in (".m4a", ".wav") if os.path.isfile(os.path.join(AUDIO, tid[:10], tid + e))), None)
                a = decode(path) if path else None
                if a is None: continue
                n_t += 1
                for run in runs_of(r["w"], l, .8):
                    prim = [x[3][0] if x[3] else x[4][0] for x in run]
                    seg = a[max(0, int((run[0][1] - .08) * 16000)): int((run[-1][2] + .08) * 16000)]
                    if len(seg) < 16000 * .3: continue
                    got, post = P.run(seg, l); n_w += len(run)
                    if not got: continue
                    for (k, _, _, ipa, _), ix in zip(run, split_run(prim, got)):
                        g = [got[i] for i in ix]; po = [post[i] for i in ix]
                        if not ipa or not g: continue
                        best = min(ipa, key=lambda ref: ed_ops(ref, g)[1]); ops, ed = ed_ops(best, g)
                        if ed > .5 * max(len(best), 1): continue                       # слишком далеко — скорее ослышка, не вариант
                        sr = []; ed_ops(best, g, po, l, sr)                            # как модель «сомневается» на голосе преподавателя
                        for rp, gp, q in sr:
                            c = TCAL.setdefault(f"{l}|{rp}", {"n": 0, "err": 0, "as": {}}); c["r"] = (c.get("r") or [])[-299:] + [q]
                        e = TEA.setdefault(f"{l}|{k}", {"v": {}, "last": day}); key = " ".join(g)
                        e["v"][key] = e["v"].get(key, 0) + 1; e["last"] = max(e.get("last", day), day)
                        if len(e["v"]) > 6: e["v"] = dict(sorted(e["v"].items(), key=lambda kv: -kv[1])[:6])
                        bad = collections.Counter()
                        for t, x, y in ops:
                            for ph in x.split():
                                c = TCAL.setdefault(f"{l}|{ph}", {"n": 0, "err": 0, "as": {}}); c["ops"] = c.get("ops", 0) + 1; c["sub"] = c.get("sub", 0) + (t == "replace" and len(x.split()) == len(y.split()))
                            for ph in x.split(): bad[ph] += 1; c = TCAL.setdefault(f"{l}|{ph}", {"n": 0, "err": 0, "as": {}}); c["as"][y or "∅"] = c["as"].get(y or "∅", 0) + 1
                        for ph in best:
                            c = TCAL.setdefault(f"{l}|{ph}", {"n": 0, "err": 0, "as": {}}); c["n"] += 1
                        for ph in bad: TCAL[f"{l}|{ph}"]["err"] += 1
    if new_done: open(TDP, "a", encoding="utf-8").write("\n".join(new_done) + "\n")
    jsave(TP, TEA); jsave(TCP, TCAL)
    log(f"голос преподавателя: кусков речи {n_t}, слов {n_w}; слов-эталонов всего {len(TEA)}")

# ---- ученики ----
def main():
    P = None
    try:
        tx = any(fn.endswith(".tchx") for d in os.listdir(DATA) if os.path.isdir(os.path.join(DATA, d)) for fn in os.listdir(os.path.join(DATA, d))) if os.path.isdir(DATA) else False
        if tx: P = Phon(); teacher_pass(P)
    except Exception as e: log("голос преподавателя: ошибка", e)
    days = sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)])[-DAYS:] if os.path.isdir(DATA) else []
    todo = []
    for day in days:
        dd = os.path.join(DATA, day)
        for fn in sorted(os.listdir(dd)):
            if not fn.endswith(".jsonl"): continue
            stu_f = fn[:-6]; done = {o.get("id") for o in jl(os.path.join(dd, stu_f + ".pron"))}
            for r in jl(os.path.join(dd, fn)):
                if r.get("id") and r["id"] not in done and r.get("words") and (r.get("l") or (r.get("ctx") or {}).get("l") or "de") in ("de", "en"): todo.append((day, stu_f, r))
    if not todo: log("новых фраз учеников нет"); summarize(); return
    P = P or Phon(); n_w = 0; t0 = time.time(); src_n = collections.Counter(); log(f"фраз учеников {len(todo)}")
    for day, stu_f, r in todo:
        if n_w >= MAXW: break
        l = r.get("l") or (r.get("ctx") or {}).get("l") or "de"; out = []
        clip = next((os.path.join(CLIPS, r["id"][:10], r["id"] + e) for e in (".m4a", ".wav") if os.path.exists(os.path.join(CLIPS, r["id"][:10], r["id"] + e))), None)
        a = decode(clip) if clip else None
        if a is not None:
            runs = runs_of(r.get("words"), l, .6, need_ref=False)
            for run in runs:
                if n_w >= MAXW: break
                # эталоны слова: варианты преподавателя (t), движок Sprich-Stimme — транскрипции и его голос (e); запись сайта (s) — только если нет ни того, ни другого
                cands = []
                for (k, _, _, ipa, tea) in run:
                    c = [("t", x) for x in tea] + [("e", x) for x in ipa]
                    st = stimme_ref(P, l, k)
                    if st: c.append(("e", st))
                    if not c:
                        sr = site_ref(P, l, k)
                        if sr: c.append(("s", sr))
                    cands.append(c)
                keep = [i for i, c in enumerate(cands) if c]
                if not keep: continue
                # пробег мог разорваться словами без эталона — режем на куски подряд
                parts, cur = [], [keep[0]]
                for i in keep[1:]:
                    if i == cur[-1] + 1: cur.append(i)
                    else: parts.append(cur); cur = [i]
                parts.append(cur)
                for part in parts:
                    seg = a[max(0, int((run[part[0]][1] - .08) * 16000)): int((run[part[-1]][2] + .08) * 16000)]
                    if len(seg) < 16000 * .3: continue
                    got, post = P.run(seg, l); n_w += len(part)
                    if not got: continue
                    for i, ix in zip(part, split_run([cands[i][0][1] for i in part], got)):
                        g = [got[j] for j in ix]; po = [post[j] for j in ix]; best = None
                        for pri, (src, ref) in enumerate(cands[i]):
                            sr = []; ops, ed = ed_ops(ref, g, po, l, sr)
                            if best is None or ed < best[0]: best = (ed, src, ref, ops, sr)
                        ed, src, ref, ops, sr = best; src_n[src] += 1
                        out.append({"w": run[i][0], "src": src, "ref": ref, "got": g, "ops": ops, "sr": sr, "score": round(max(0.0, 1 - ed / max(len(ref), 1)), 2)})
        with open(os.path.join(DATA, day, stu_f + ".pron"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": r["id"], "stu": r.get("stu", ""), "l": l, "words": out, "skip": "" if a is not None else "noclip"}, ensure_ascii=False) + "\n")
    jsave(SITEP, SITE); jsave(STP, STA)
    log(f"слов учеников оценено {n_w} за {int(time.time() - t0)} с; эталон: преподаватель {src_n['t']}, движок {src_n['e']}, запись сайта {src_n['s']}"); summarize()

def summarize():
    """сводка за 30 дней: по ученику и по всем — какие звуки не получаются (с поправкой на то, как модель слышит голос преподавателя)"""
    lim = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    S = collections.defaultdict(lambda: collections.defaultdict(lambda: {"n": 0, "err": 0, "exp": 0.0, "as": collections.Counter(), "ex": collections.Counter()}))
    W = collections.defaultdict(lambda: [0, 0.0]); SRC = collections.Counter()
    def cal(l, ph):
        """сколько «ошибок модели» на этом звуке остаётся у преподавателя и после оценки по вероятностям"""
        c = TCAL.get(f"{l}|{ph}")
        if not c or c.get("n", 0) < 8: return 0.0
        raw = c["err"] / c["n"]; r = c.get("r") or []; t = gop_thr(l, ph)
        forgiven = (sum(1 for q in r if q >= t) / len(r)) * (c.get("sub", 0) / max(c.get("ops", 0), 1)) if r else 0.0
        return max(0.0, raw * (1 - forgiven))
    for day in sorted(os.listdir(DATA)) if os.path.isdir(DATA) else []:
        if day < lim or not os.path.isdir(os.path.join(DATA, day)): continue
        for fn in os.listdir(os.path.join(DATA, day)):
            if not fn.endswith(".pron"): continue
            for o in jl(os.path.join(DATA, day, fn)):
                stu = o.get("stu") or fn[:-5]; l = o.get("l") or "de"
                for x in o.get("words") or []:
                    W[stu][0] += 1; W[stu][1] += x.get("score", 0); src = x.get("src", "s"); SRC[src] += 1
                    bad = collections.Counter()
                    for t, a, b in x.get("ops") or []:
                        for ph in a.split():
                            bad[ph] += 1
                            for who in (stu, "*"): S[who][ph]["as"][b or "∅"] += 1; S[who][ph]["ex"][x["w"]] += 1
                    for ph in x.get("ref") or []:
                        # эталон — транскрипция движка: модель и у преподавателя иногда слышит звук иначе — это ожидаемая «ошибка» модели
                        e = cal(l, ph) if src == "e" else 0.0
                        for who in (stu, "*"): S[who][ph]["n"] += 1; S[who][ph]["exp"] += e
                    for ph, c in bad.items():
                        for who in (stu, "*"): S[who][ph]["err"] += min(c, 1)
    out = {"updated": datetime.datetime.now().isoformat(timespec="minutes"), "model": CFG["pron_model"],
           "ref": {"teacher": SRC["t"], "engine": SRC["e"], "site": SRC["s"], "teacher_words": len(TEA)}, "stu": {}}
    for who, D in S.items():
        L = []
        for ph, v in D.items():
            if v["n"] < 5: continue
            raw = v["err"] / v["n"]; adj = max(0.0, (v["err"] - v["exp"]) / v["n"]); L.append((ph, v, raw, adj))
        L.sort(key=lambda t: -t[3])
        out["stu"][who] = {"words": W[who][0] if who != "*" else sum(v[0] for v in W.values()), "avg": round(W[who][1] / W[who][0], 2) if who != "*" and W[who][0] else None,
                           "hard": [{"ph": ph, "n": v["n"], "err": round(adj, 2), "raw": round(raw, 2), "as": [k for k, _ in v["as"].most_common(3)], "ex": [k for k, _ in v["ex"].most_common(5)]} for ph, v, raw, adj in L[:12]]}
    # записи сайта, которые расходятся с произношением преподавателя (сигнал для Sprich-Stimme: что переозвучить)
    diff = []
    for key, e in TEA.items():
        v = sorted((e.get("v") or {}).items(), key=lambda kv: -kv[1])
        if not v or v[0][1] < 2: continue
        sr = SITE.get(key)
        if not sr: continue
        tv = v[0][0].split(); _, ed = ed_ops(tv, sr)
        if ed >= 2 and ed >= .34 * len(tv): diff.append({"w": key, "teacher": " ".join(tv), "n": v[0][1], "site": " ".join(sr), "ed": ed})
    diff.sort(key=lambda d: (-d["n"], -d["ed"]))
    os.makedirs(MODEL, exist_ok=True)
    json.dump(out, open(os.path.join(MODEL, "pron_model.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(diff[:300], open(os.path.join(MODEL, "ref_diff.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    d = os.path.join(REP, datetime.date.today().isoformat()); os.makedirs(d, exist_ok=True); R = out["ref"]
    L = [f"# Произношение по звукам · {datetime.date.today().isoformat()}", "",
         f"Эталон — как слово произносит преподаватель (на уроках) и голосовой движок Sprich-Stimme; запись сайта — только запас. "
         f"Слова за 30 дней сверены: с преподавателем {R['teacher']}, с движком {R['engine']}, с записью сайта {R['site']}; "
         f"слов, которые уже есть в голосе преподавателя, — {R['teacher_words']}. Оценка приблизительная; видны только повторяющиеся расхождения (звук ≥ 5 раз), "
         "с поправкой на то, как модель слышит голос самого преподавателя.", ""]
    for who, v in sorted(out["stu"].items(), key=lambda kv: kv[0] == "*"):
        hard = [h for h in v["hard"] if h["err"] >= .25][:6]
        if not hard: continue
        L.append(f"## {'все ученики' if who == '*' else who} · слов {v['words']}" + (f", в среднем {v['avg']}" if v.get("avg") is not None else ""))
        L += [f"- [{h['ph']}] — не так в {int(h['err'] * 100)}% из {h['n']} (звучит как: {', '.join(h['as'])}); слова: {', '.join(h['ex'])}" for h in hard]
        L.append("")
    if diff:
        L += ["## Записи сайта, которые звучат не так, как у преподавателя", "Сигнал для Sprich-Stimme: эти слова стоит переозвучить или проверить.", ""]
        L += [f"- {x['w'].split('|', 1)[1]} ({x['w'][:2]}): преподаватель [{x['teacher']}] ×{x['n']}, запись сайта [{x['site']}]" for x in diff[:15]]
        L.append("")
    open(os.path.join(d, "pron.md"), "w", encoding="utf-8").write("\n".join(L))
    log("сводка: model/pron_model.json, model/ref_diff.json, reports/…/pron.md")

if __name__ == "__main__": main()
