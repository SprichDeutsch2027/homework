# Sprich-Stimme, Г3+: попарное сравнение двух голосов на одних и тех же записях + подъём голоса в вопросах.
#   python3 tools/voice/g3_pair.py OUT A B      → OUT/<A|B>/meta_de.json + g3_report.json (сначала g3_check.py OUT); печатает таблицу md и расхождения
# Высота и размах — по фразам (≥ 0,6 с) утверждений и вопросов вместе, медиана; темп — по тексту: слоги / секунды речи (не по пикам громкости).
# Язык — по meta_<язык>.json первого голоса (de или en).
# Whisper small — независимая проверка (дубли выбирает другой распознаватель): слово узнано точно, WER фраз, «?» в конце вопроса.
import json, os, re, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g3_prosody as gp, g3_synth as gs

def syl(t, tl="de"):
    return len(re.findall(r"ie|ei|ai|au|eu|äu|[aeiouäöüy]", t.lower())) if tl == "de" else len(re.findall(r"[aeiouy]+", t.lower()))

def main():
    from faster_whisper import WhisperModel
    from g3_whisper_check import norm, wer
    out, names = sys.argv[1], sys.argv[2:]
    tl = "de" if os.path.exists(os.path.join(out, names[0], "meta_de.json")) else "en"   # 24.12: и для EN (женский EN: LJSpeech против LibriTTS-R)
    rep = {(r["model"], r["id"]): r for r in json.load(open(os.path.join(out, "g3_report.json")))}
    wm = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8", cpu_threads=2); res = {}
    for m in names:
        meta = json.load(open(os.path.join(out, m, f"meta_{tl}.json"))); R = {}
        for k, v in meta.items():
            if k.startswith("_") or "text" not in v or "error" in v: continue
            p = os.path.join(out, m, k + ".wav"); a, sr = sf.read(p); x = gp.load16(p)
            h = " ".join(s.text for s in wm.transcribe(x.astype(np.float32), language=tl, beam_size=5, without_timestamps=True)[0]).strip()
            t = v["text"]; word = "_bw" in k or "_w" in k
            kind = "слово" if word else ("да/нет" if gs.needs_rise(tl, t) else "w-вопрос" if t.rstrip("“”\"").endswith("?") else "утверждение")
            r = {"kind": kind, "text": t, "per": rep[(m, k)]["per"], "bad": rep[(m, k)]["bad"], "tail": rep[(m, k)]["has_tail"], "heard": h, "takes": v.get("takes"), "rises": v.get("rises"),
                 "ok": norm(h) == norm(t), "wer": wer(norm(t), norm(h)), "q": h.endswith("?")}
            if not word:
                g = gp.analyse(x); r["rise"] = round(gs.final_rise(a, sr), 1)
                if g: r.update({"f0": [p_["f0"] for p_ in g["phrases"]], "rng": [p_["rng"] for p_ in g["phrases"]], "speech": g["speech"], "syl": syl(t)})
            R[k] = r
        res[m] = R
    json.dump(res, open(os.path.join(out, "g3_pair.json"), "w"), ensure_ascii=False, indent=0)
    print("| голос | слова: ошибок / PER | слова: Whisper точно | фразы: PER / Whisper WER | высота, Гц | размах, пт | темп, слог/с | хвосты | дублей |\n|---|---|---|---|---|---|---|---|---|")
    for m in names:
        W = [r for r in res[m].values() if r["kind"] == "слово"]; P = [r for r in res[m].values() if r["kind"] != "слово"]
        f = [x for r in P for x in r.get("f0", [])]; g = [x for r in P for x in r.get("rng", [])]; S = [r for r in P if "speech" in r]
        w = f"{sum(r['bad'] for r in W)}/{len(W)} / {np.mean([r['per'] for r in W]):.3f} | {sum(r['ok'] for r in W)}/{len(W)}" if W else "— | —"
        print(f"| {m} | {w} | {np.mean([r['per'] for r in P]):.3f} / {np.mean([r['wer'] for r in P]):.3f} | {np.median(f):.0f} | {np.median(g):.1f} | "
              f"{sum(r['syl'] for r in S) / sum(r['speech'] for r in S):.2f} | {sum(r['tail'] for r in res[m].values())} | {np.mean([len(r['takes'] or [1]) for r in res[m].values()]):.2f} |")
    print("\n| голос | вид | записей | подъём, пт: медиана (мин … макс) | ≥ 2 пт | Whisper поставил «?» | подъём ≥ 2 пт с первого дубля |\n|---|---|---|---|---|---|---|")
    for m in names:
        for kd in ("да/нет", "w-вопрос", "утверждение"):
            Q = [r for r in res[m].values() if r["kind"] == kd]
            if not Q: continue
            x = [r["rise"] for r in Q]; f1 = [r["rises"][0] >= 2 for r in Q if r.get("rises")]
            print(f"| {m} | {kd} | {len(Q)} | {np.median(x):.1f} ({min(x)} … {max(x)}) | {sum(v >= 2 for v in x)}/{len(x)} | {sum(r['q'] for r in Q)}/{len(Q)} | {f'{sum(f1)}/{len(f1)}' if f1 else '—'} |")
    print()
    for k in res[names[0]]:
        a = [res[m].get(k) for m in names]
        if all(a) and any(r["bad"] or not r["ok"] or (r["kind"] == "да/нет" and (r["rise"] < 2 or not r["q"])) for r in a):
            print(k, a[0]["kind"], repr(a[0]["text"]), *[f"| {m}: per {r['per']}{' ОШ' if r['bad'] else ''} подъём {r.get('rise')} «{r['heard']}»" for m, r in zip(names, a)])

if __name__ == "__main__":
    main()
