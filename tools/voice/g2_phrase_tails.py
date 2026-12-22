# Sprich-Stimme, Г2: «хвосты» (лишний звук после конца текста) в записях тем — words/audio/<язык>/<f|m>/<id>.mp3.
#   python3 tools/voice/g2_phrase_tails.py de [--threads 2]   → tools/voice/g2_phrase_tails_<язык>.json
# Почему не как у слов словаря: во фразе естественные паузы (между предложениями, после «Rosa sagt:»), поэтому «звук после паузы» —
# ещё не ошибка. Шаг 1 (дёшево): tail() из g2_check.py — последний кусок звука после паузы ≥ 0,2 с. Шаг 2 (только кандидаты): распознаватель
# звуков слушает запись целиком и без последнего куска; эталон — espeak-ng по тексту (распознаватель обучен на звуках espeak, сравнение честное).
#   Если последний кусок — настоящее последнее слово, с ним совпадение с эталоном лучше (ошибок меньше) → «норма».
#   Если с ним ошибок не меньше — лишнее: klass() → «хвост» (с куском ошибок больше, услышаны звуки), «отрыв согласного» (один t/k/p ≤ 80 мс),
#   «тихий» (щелчок/выдох, звуков не слышно), «сомнительно» (ошибок столько же или кусок > 0,3 с — может быть частью текста).
#   python3 tools/voice/g2_phrase_tails.py de --summary   → итог по готовому отчёту
# Короткие тексты из одного слова — та же мера (эталон espeak), что и для словаря.
import argparse, json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); W = os.path.join(ROOT, "words")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "tools"))
from g2_check import Rec, load16, tail, loose, lev
from build import tts_text

ESPEAK = {"de": "de", "en": "en-us"}
Z = np.zeros(4800, np.float32)      # 0,3 с тишины

def ref_ipa(tl, text):
    out = subprocess.run(["espeak-ng", "-v", ESPEAK[tl], "-q", "--ipa", tts_text(text)], capture_output=True, text=True).stdout
    return " ".join(out.split())

def seq(tl, s):
    """строка IPA (espeak или распознаватель) → «грубый» список звуков (как в g2_check: без ударения и долготы)."""
    return loose(tl, [c for c in s if c not in " ˈˌ-_"])

PLOSIVE = {"t", "k", "p", "ts", "tʃ"}

def klass(c):
    """итоговый класс кандидата: хвост (лишний звук — исправлять) / отрыв согласного / тихий / сомнительно / норма."""
    if c["verdict"] == "норма": return "норма"
    ph = c["heard_tail"].split()
    if not ph: return "тихий"                                     # щелчок или выдох: звуков не слышно
    if c["err_full"] <= c["err_head"] or c["tail_len"] > 0.3: return "сомнительно"   # с куском не хуже — может быть частью текста
    if len(ph) == 1 and ph[0] in PLOSIVE and c["tail_len"] <= 0.08: return "отрыв согласного"   # поздно отпущенный конечный t/k/p
    return "хвост"

def summary(tl):
    from collections import Counter
    d = json.load(open(os.path.join(HERE, f"g2_phrase_tails_{tl}.json")))
    C = Counter((("слово" if c["words"] == 1 else "фраза"), c["v"], klass(c)) for c in d["cands"])
    return d["total"], C

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("tl"); ap.add_argument("--threads", type=int); ap.add_argument("--model")
    ap.add_argument("--limit", type=int); ap.add_argument("--summary", action="store_true"); a = ap.parse_args(); tl = a.tl
    if a.summary:
        tot, C = summary(tl); print(tl, "записей", tot)
        for k in sorted(C): print(" ", *k, C[k])
        return
    T = json.load(open(os.path.join(HERE, f"texts_{tl}.json")))
    idx = json.load(open(os.path.join(W, "audio", tl, "index.json")))
    t0, cands, total = time.time(), [], 0
    for k, vid in idx.items():
        for v in ("f", "m"):
            f = os.path.join(W, "audio", tl, v, vid + ".mp3")
            if not os.path.exists(f): continue
            total += 1; wav = load16(f); t = tail(wav)
            if t: cands.append({"k": k, "text": T.get(k, k), "v": v, "f": os.path.relpath(f, ROOT), "dur": round(len(wav) / 16000, 2), "cut": t[0], "tail_len": t[1],
                                "words": len(k.split())})
    print(tl, "записей", total, "с куском после паузы", len(cands), round(time.time() - t0), "с", flush=True)
    if a.limit: cands = cands[:a.limit]
    rec = Rec(a.model, a.threads)
    for i, c in enumerate(cands):
        wav = load16(os.path.join(ROOT, c["f"]))
        ref = ref_ipa(tl, c["text"]); r = seq(tl, ref)
        cut = int(c["cut"] * 16000)
        full = rec.phones(wav)
        head = rec.phones(np.concatenate([wav[:cut], Z]))           # без последнего куска; тишина в конце — иначе распознаватель «додумывает» обрыв
        tl_ph = rec.phones(np.concatenate([Z, wav[cut:], Z]))       # что звучит в последнем куске отдельно
        hf, hh = seq(tl, full.replace(" ", "")), seq(tl, head.replace(" ", ""))
        ef, eh = lev(r, hf), lev(r, hh)
        c.update({"ref": ref, "heard": full, "heard_head": head, "heard_tail": tl_ph, "err_full": ef, "err_head": eh, "per_head": round(eh / max(1, len(r)), 3),
                  "verdict": "норма" if ef < eh else ("хвост" if tl_ph.strip() else "тихий хвост")})
        if i % 100 == 0: print(i, "/", len(cands), c["k"][:40], c["verdict"], ef, eh, round(time.time() - t0), "с", flush=True)
    out = os.path.join(HERE, f"g2_phrase_tails_{tl}.json")
    for c in cands: c["klass"] = klass(c)
    json.dump({"total": total, "cands": cands}, open(out, "w"), ensure_ascii=False, indent=0)
    from collections import Counter
    print(tl, "итог:", Counter(c["klass"] for c in cands), "из", total, "готово:", out, round(time.time() - t0), "с")

if __name__ == "__main__":
    main()
