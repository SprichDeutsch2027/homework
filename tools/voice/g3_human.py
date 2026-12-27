# Sprich-Stimme (27.12, просьба преподавателя): чем движок отличается от живых носителей — те же фразы, прочитанные людьми и v5.
#   python3 tools/voice/g3_human.py feats ITEMS.json OUT.json   ITEMS — [{id, tl, text, src: файл, who: кто}] → признаки каждой записи (готовые пропускаются)
#   python3 tools/voice/g3_human.py cmp FEATS.json OUT.json     пары «человек — движок» с одним текстом (поле pair): медиана разницы, доля пар, согласие чтецов, p (Уилкоксон)
# Признаки — только просодия (темп, паузы, мелодика, слова): шум комнаты и микрофон в сравнение не входят. Слова и время — Whisper small (WHISPER_MODEL).
import json, os, re, subprocess, sys
import numpy as np
FW = {"de": set("der die das den dem des ein eine einen einem einer ich du er sie es wir ihr mir mich dir dich ihm ihn uns und oder aber in im an am auf aus bei mit nach von vom zu zum zur für um ist bin bist sind war hat habe haben hast wird werde werden kann nicht so dass wenn als wie da".split()),
      "en": set("the a an i you he she it we they me him her us them my your his its our and or but in on at to of for from with by is am are was were be been has have had do does did can could will would that this as if than so there i'm it's i'd i'll he's she's that's".split())}
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def syl(t, tl): return max(1, sum(max(1, len(re.findall(r"[aeiouyäöü]+", re.sub(r"e$", "", w) if tl == "en" and len(w) > 3 else w))) for w in re.findall(r"[a-zäöüß']+", t.lower())))
def feats(x, tl, text, words):
    import parselmouth
    sr = 16000; n = 160; fr = x[:len(x) // n * n].reshape(-1, n); db = 10 * np.log10((fr ** 2).mean(1) + 1e-10); db = np.convolve(db, np.ones(3) / 3, "same"); hi = np.percentile(db, 95)
    P = parselmouth.Sound(x.astype(float), sr).to_pitch_ac(time_step=.01, pitch_floor=65, pitch_ceiling=450); f = P.selected_array["frequency"]; t = P.xs(); m = f > 0
    # речь — от первого до последнего голосового куска ≥ 0,05 с (щелчки и шум по краям записи не считаются)
    e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])).reshape(-1, 2); lv = np.interp(t, np.arange(len(db)) / 100, db); m2 = np.zeros_like(m)
    for u, v in e:
        if v - u >= 5 and lv[u:v].max() > hi - 22: m2[u:v] = True
    m = m2
    if m.sum() < 15: return None
    on = db > max(hi - 30, np.percentile(db, 5) + 6); a, b = max(0, int(t[m][0] * 100) - 12), min(len(on), int(t[m][-1] * 100) + 15); T = (b - a) / 100
    gaps, c = [], 0
    for v in on[a:b]:
        if v: gaps += [c] if c >= 15 else []; c = 0          # пауза ≥ 0,15 с (короче — смычки p, t, k)
        else: c += 1
    pause = sum(gaps) / 100; s = syl(text, tl)
    st = 12 * np.log2(f[m] / np.median(f[m])); keep = np.abs(st) < 12; st, tt = st[keep], t[m][keep]; body = tt < tt[-1] - .25      # без последних 0,25 с: скрип голоса в конце
    q = st[body] if body.sum() > 10 else st
    o = {"dur": T, "rate": s / T, "artic": s / max(.2, T - pause), "pauses": len(gaps), "pause_s": pause, "f0": float(np.median(f[m])), "rng": float(np.percentile(q, 90) - np.percentile(q, 10)), "sd": float(q.std()),
         "end": float(np.median(st[tt > tt[-1] - .12]) - np.median(st)), "start": float(np.median(st[tt < tt[0] + .15])), "slope": float(np.polyfit(tt[body] - tt[0], q, 1)[0]) if body.sum() > 10 and tt[-1] - tt[0] > .6 else 0.0,
         "move": float(np.abs(np.diff(st))[np.diff(tt) < .015].sum() / max(.2, m.sum() / 100)), "voiced": float(m.sum() / max(1, on[a:b].sum())), "dyn": float(np.percentile(db[a:b][on[a:b]], 90) - np.percentile(db[a:b][on[a:b]], 20))}
    W = [w for w in words if w[2] - w[1] > .02 and re.sub(r"\W", "", w[0])]
    if len(W) >= 3:
        cl = [re.sub(r"[^\wäöüß']", "", w[0].lower().replace("’", "'")) for w in W]; d = np.array([(w[2] - w[1]) / syl(z, tl) for w, z in zip(W, cl)]); fw = np.array([z in FW[tl] for z in cl]); last = np.zeros(len(W), bool); last[-1] = True
        o["word_cv"] = float(d.std() / d.mean())                                       # неровность темпа: у живых слова то быстрее, то медленнее
        if (fw & ~last).any() and (~fw & ~last).any(): o["reduce"] = float(np.log2(d[fw & ~last].mean() / d[~fw & ~last].mean()))      # < 0: служебные слова короче (редукция)
        o["final_len"] = float(np.log2(d[-1] / d[:-1].mean()))                          # растяжка последнего слова
        pk, en = [], []
        for w in W:
            q = st[(tt >= w[1]) & (tt <= w[2])]; pk.append(np.max(q) if len(q) else np.nan); e = db[int(w[1] * 100):max(int(w[1] * 100) + 1, int(w[2] * 100))]; en.append(e.max() if len(e) else np.nan)
        z = lambda v: np.nan_to_num((np.array(v, float) - np.nanmean(v)) / (np.nanstd(v) or 1)); p = np.sort(z(pk) + z(en) + z(d))[::-1]
        o["focus"] = float(p[0] - p[1])                                                 # на сколько самое заметное слово отрывается от второго
        if (fw).any() and (~fw).any(): o["fw_db"] = float(np.nanmean(np.array(en)[fw]) - np.nanmean(np.array(en)[~fw]))
    return {k: round(float(v), 3) for k, v in o.items()}
def main():
    if sys.argv[1] == "again":      # пересчёт без Whisper: слова — прежние признаки (word_cv, reduce, final_len, focus, fw_db) остаются
        R = json.load(open(sys.argv[3]))
        for i in json.load(open(sys.argv[2])):
            if i["id"] in R:
                o = feats(load(i["src"]), i["tl"], i["text"], [])
                if o: R[i["id"]]["f"] = {**{k: v for k, v in R[i["id"]]["f"].items() if k in ("word_cv", "reduce", "final_len", "focus", "fw_db")}, **o}
                else: del R[i["id"]]
        json.dump(R, open(sys.argv[3], "w"), ensure_ascii=False); return
    if sys.argv[1] == "feats":
        from faster_whisper import WhisperModel
        I, out = json.load(open(sys.argv[2])), sys.argv[3]; R = json.load(open(out)) if os.path.exists(out) else {}; M = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "4")))
        for j, i in enumerate(I):
            if i["id"] in R: continue
            try:
                x = load(i["src"]); g, _ = M.transcribe(x, language=i["tl"], beam_size=1, word_timestamps=True, condition_on_previous_text=False, initial_prompt=None); w = [[q.word.strip(), q.start, q.end] for s in g for q in s.words]
                o = feats(x, i["tl"], i["text"], w)
            except Exception as e: print(i["id"], str(e)[:100]); continue
            if o: R[i["id"]] = {**{k: i[k] for k in ("tl", "text", "who", "pair") if k in i}, "kind": i.get("kind"), "heard": " ".join(q[0] for q in w), "words": w, "f": o}
            if j % 20 == 0: json.dump(R, open(out, "w"), ensure_ascii=False); print(j, len(I), flush=True)
        json.dump(R, open(out, "w"), ensure_ascii=False); return
    from scipy.stats import wilcoxon
    R = json.load(open(sys.argv[2])); H = [r for r in R.values() if r["kind"] == "human"]; E = {}
    for r in R.values():
        if r["kind"] == "v5": E.setdefault((r["tl"], r["pair"]), []).append(r)
    out = {}
    for tl in ("de", "en"):
        ks = ["rate", "artic", "pauses", "pause_s", "rng", "sd", "move", "start", "end", "slope", "voiced", "dyn", "word_cv", "reduce", "final_len", "focus", "fw_db"]; out[tl] = {}
        for k in ks:
            P = [(h["who"], h["f"][k], np.mean([e["f"][k] for e in E[(tl, h["pair"])] if k in e["f"]] or [np.nan])) for h in H if h["tl"] == tl and k in h["f"] and (tl, h["pair"]) in E]; P = [p for p in P if p[2] == p[2]]
            if len(P) < 10: continue
            d = np.array([p[2] - p[1] for p in P]); who = {w: round(float(np.median([p[2] - p[1] for p in P if p[0] == w])), 2) for w in sorted({p[0] for p in P})}
            sd = np.std([p[1] for p in P]); out[tl][k] = {"n": len(P), "human": round(float(np.median([p[1] for p in P])), 2), "v5": round(float(np.median([p[2] for p in P])), 2), "effect": round(float(d.mean() / (sd or 1)), 2), "p": float(wilcoxon(d).pvalue) if (d != 0).any() else 1, "who": who}
            o = out[tl][k]; same = all(np.sign(v) == np.sign(o["effect"]) for v in who.values()); print(tl, f"{k:10s} люди {o['human']:7.2f}  v5 {o['v5']:7.2f}  эффект {o['effect']:+.2f} p {o['p']:.1e} {'все чтецы согласны' if same else 'чтецы расходятся'} {who if len(who) < 8 else ''}")
    json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=0)
if __name__ == "__main__": main()
