# Sprich-Stimme, Г2: проверка записей сайта (mp3) по нашим транскрипциям готовым распознавателем звуков.
#   python3 tools/voice/g2_check.py de            → пилот: рискованные слова с записью (кроме «только ударение») + 200 «надёжных» (калибровка)
#   python3 tools/voice/g2_check.py en --model DIR → модель из папки (иначе качается с Hugging Face)
#   python3 tools/voice/g2_check.py de --files a.mp3:ipa ...  (позже, для Г3: свои файлы)
# Распознаватель: facebook/wav2vec2-xlsr-53-espeak-cv-ft (Apache 2.0) → фонемы espeak IPA без ударения.
# Сравнение: обе стороны → canon_cmp (tools/ipa_g2p.py) без ударения → «грубый» вид (loose(): без долготы, дифтонги и аффрикаты — по буквам,
#   известные расхождения обозначений espeak и Викисловаря сведены) → расстояние Левенштейна по звукам / длина нашей транскрипции = PER.
#   У омографов — с каждым вариантом, засчитывается ближайший.
# Результат: tools/voice/g2_report_<язык>.json — по записи: слово, файл, группа (риск/калибровка), наша IPA, услышано, PER.
import argparse, json, os, random, re, subprocess, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); W = os.path.join(ROOT, "words")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "tools"))
from lex import cyrb53, vkey
import ipa_g2p

MODEL = "facebook/wav2vec2-xlsr-53-espeak-cv-ft"
LEVELS = ("A1", "A2", "B1", "B2")

def ipa_db(tl):
    d, p = {}, os.path.join(W, "data", "ipa", tl)
    for f in sorted(os.listdir(p)):
        if f.endswith(".json"): d.update(json.load(open(os.path.join(p, f))))
    return d

def rec_files(tl, w, idx):
    """все mp3 слова: темы (f, m) и словарь (lex)."""
    k = vkey(w); out = []
    if k in idx:
        for v in ("f", "m"):
            p = os.path.join(W, "audio", tl, v, idx[k] + ".mp3")
            if os.path.exists(p): out.append(p)
    p = os.path.join(W, "audio", tl, "lex", cyrb53(k) + ".mp3")
    if os.path.exists(p): out.append(p)
    return out

def sample(tl, n_cal=200, seed=21):
    risk = json.load(open(os.path.join(HERE, f"ipa_risk_{tl}.json")))
    idx = json.load(open(os.path.join(W, "audio", tl, "index.json")))
    rnames = {e["w"] for e in risk}
    items = []
    for e in risk:
        if not e.get("rec") or set(e["r"]) <= {"ударение"}: continue
        for f in rec_files(tl, e["w"], idx): items.append({"w": e["w"], "lv": e["lv"], "grp": "риск", "r": [x for x in e["r"] if x != "ударение"], "ipa": e["ipa"], "f": f})
    db = ipa_db(tl); read = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))["L"]
    pool, seen = [], set()
    for e in read:
        w, lv = e[0], e[1]
        if lv not in LEVELS or w in seen or w in rnames or " " in w or not re.fullmatch(r"[A-Za-zÄÖÜäöüß'\-]+", w): continue
        v = db.get(w)
        if not isinstance(v, str) or v.startswith("~"): continue        # только словарная транскрипция, не омограф
        fs = rec_files(tl, w, idx)
        if fs: seen.add(w); pool.append({"w": w, "lv": lv, "grp": "калибровка", "r": [], "ipa": [v], "f": random.Random(w).choice(fs)})
    random.Random(seed).shuffle(pool)
    return items + pool[:n_cal]

# ---------- сравнение ----------
# известные различия обозначений espeak (распознаватель) и нашей базы (Викисловарь/CMUdict) — сводятся к одному виду
LOOSE = {
    "de": [("ɾ", "ʁ"), ("r", "ʁ"), ("ɜ", "ɛ"), ("ɑ", "a"), ("ʌ", "a"), ("ʏ", "y"), ("ᵻ", "ɪ"), ("ɵ", "ø"), ("ɒ", "ɔ"), ("χ", "x"), ("ɣ", "ʁ"), ("β", "v"), ("ɨ", "ɪ"), ("ɐ", "a")],
    "en": [("ɾ", "t"), ("r", "ɹ"), ("ᵻ", "ɪ"), ("ɐ", "ə"), ("ɜ", "ɚ"), ("ɝ", "ɚ"), ("ɒ", "ɑ"), ("ɔ", "ɑ"), ("a", "æ"), ("ɨ", "ɪ"), ("ʉ", "u"), ("ɫ", "l"), ("ʔ", "")],
}

def loose(tl, seq):
    """список звуков canon_cmp → «грубый» список: без ударения, долготы, слоговости, неслоговости; дифтонги и аффрикаты — по буквам."""
    s = "".join(t.lstrip("ˈˌ") for t in seq)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if c not in "ːˑ\u0329\u032f\u0306\u0303\u0361\u035c")
    s = unicodedata.normalize("NFC", s)
    for a, b in LOOSE[tl]: s = s.replace(a, b)
    if tl == "en":
        s = s.replace("ɚ", "əɹ")        # ɚ = əɹ (и ɝ)
        s = s.replace("ɛɹ", "eɹ").replace("ɪɹ", "iɹ").replace("ʊɹ", "uɹ")
    if tl == "de":
        s = s.replace("ɛʁ", "eʁ")          # -er: ɐ = a (распознаватель слышит «а»), см. LOOSE
    return [c for c in s if c.strip()]

def lev(a, b):
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] != b[j - 1]))
    return d[len(b)]

def score(tl, ipas, heard):
    h = loose(tl, ipa_g2p.canon_cmp(tl, heard))
    best = None
    for v in ipas:
        r = loose(tl, ipa_g2p.canon_cmp(tl, v.lstrip("~")))
        e = lev(r, h); per = e / max(1, len(r))
        if best is None or per < best[0]: best = (round(per, 3), e, v, "".join(r))
    return best, "".join(h)

# ---------- распознаватель ----------
class Rec:
    def __init__(self, path=None, threads=None):
        import torch
        from transformers import Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor
        if threads: torch.set_num_threads(threads)
        src = path or MODEL
        self.fe = Wav2Vec2FeatureExtractor.from_pretrained(src)
        self.m = Wav2Vec2ForCTC.from_pretrained(src).eval()
        voc = json.load(open(os.path.join(path, "vocab.json"))) if path else None
        if voc is None:
            from huggingface_hub import hf_hub_download
            voc = json.load(open(hf_hub_download(MODEL, "vocab.json")))
        self.inv = {i: t for t, i in voc.items()}; self.torch = torch

    def __call__(self, f):
        a = load16(f); return self.phones(a), round(len(a) / 16000, 2), a

    def phones(self, a):
        x = self.fe(a, sampling_rate=16000, return_tensors="pt").input_values
        with self.torch.no_grad(): ids = self.m(x).logits[0].argmax(-1).tolist()
        out, prev = [], None
        for i in ids:
            if i != prev and i > 3: out.append(self.inv[i])
            prev = i
        return " ".join(out)

def load16(f):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

def tail(a, gap=0.2, rel_db=-30):
    """«хвост»: звук после паузы ≥ gap с в конце записи (лишний слог/шум синтеза). → (начало хвоста, с; длина хвоста, с) или None."""
    import numpy as np
    hop = 320                                   # 20 мс
    e = np.array([np.sqrt((a[i:i + hop] ** 2).mean() + 1e-12) for i in range(0, len(a) - hop + 1, hop)])
    if not len(e): return None
    on = 20 * np.log10(e / e.max()) > rel_db
    seg, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            seg.append((i, j)); i = j
        else: i += 1
    if len(seg) < 2: return None
    (s0, e0), (s1, e1) = seg[-2], seg[-1]
    if (s1 - e0) * hop / 16000 >= gap and (e1 - s1) * hop / 16000 >= 0.04:
        return round(e0 * hop / 16000 + 0.02, 2), round((e1 - s1) * hop / 16000, 2)
    return None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("tl"); ap.add_argument("--model"); ap.add_argument("--cal", type=int, default=200)
    ap.add_argument("--threads", type=int); ap.add_argument("--limit", type=int); ap.add_argument("--out")
    a = ap.parse_args(); tl = a.tl
    items = sample(tl, a.cal)
    if a.limit: items = items[:a.limit // 2] + [x for x in items if x["grp"] == "калибровка"][:a.limit // 2]
    print(tl, "записей:", len(items), "(риск", sum(x["grp"] == "риск" for x in items), ")", flush=True)
    rec = Rec(a.model, a.threads); rows = []
    for i, it in enumerate(items):
        heard, dur, wav = rec(it["f"])
        (per, e, v, ref), h = score(tl, it["ipa"], heard)
        row = {**it, "f": os.path.relpath(it["f"], ROOT), "dur": dur, "heard": heard, "ref_l": ref, "heard_l": h, "best": v, "err": e, "per": per}
        t = tail(wav)
        if t:      # слово без хвоста — отдельно: ошибка в самом слове или только лишний звук в конце
            hh = rec.phones(wav[:int(t[0] * 16000)]); (p2, e2, v2, _), h2 = score(tl, it["ipa"], hh)
            row.update({"tail": t, "heard_head": h2, "per_head": p2, "tail_ph": max(0, len(h) - len(h2))})   # tail_ph — сколько лишних звуков услышано в хвосте
        rows.append(row)
        if i % 50 == 0: print(i, it["w"], per, ref, "|", h, flush=True)
    out = a.out or os.path.join(HERE, f"g2_report_{tl}.json")
    json.dump(rows, open(out, "w"), ensure_ascii=False, indent=0)
    print("готово:", out)

if __name__ == "__main__":
    main()
