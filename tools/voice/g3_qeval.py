# Sprich-Stimme, Г3+: оценка мелодики вопросов (24.12, запуск 09:20) — к пробе g3_qset.py.
#   python3 tools/voice/g3_qeval.py OUT.json метка=папка_с_wav_и_meta … → для каждой записи: подъём в конце (полутоны, final_rise), «?» у Whisper, WER;
#   сводка по метке: «да / нет» — доля с подъёмом ≥ 2 пт; вопрос-выбор — доля с падением в конце (< 0 пт), ср. дублей, с синтеза на запись.
import json, os, sys, glob
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g3_synth as gs
from g3_whisper_check import norm, wer

def main():
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    out = sys.argv[1]; wm = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8", cpu_threads=2); R = {}
    for arg in sys.argv[2:]:
        lab, d = arg.split("=", 1); mf = glob.glob(os.path.join(d, "**", "meta_*.json"), recursive=True)
        meta = {}; [meta.update(json.load(open(f))) for f in mf]
        tl = "de" if any("meta_de" in f for f in mf) else "en"; rows = []
        for k, v in sorted(meta.items()):
            if k.startswith("_") or "text" not in v or "error" in v: continue
            p = glob.glob(os.path.join(d, "**", k + ".wav"), recursive=True)[0]; a, sr = sf.read(p, dtype="float32")
            x = resample_poly(a, 16000, sr).astype(np.float32)
            h = " ".join(s.text for s in wm.transcribe(x, language=tl, beam_size=5, without_timestamps=True)[0]).strip()
            rows.append({"id": k, "text": v["text"], "rise": round(gs.final_rise(a, sr), 1), "q": h.endswith("?"), "heard": h,
                         "wer": round(wer(norm(v["text"]), norm(h)), 3), "takes": len(v.get("takes", [])), "synth_s": v.get("synth_s"), "rises": v.get("rises")})
        n = len(rows); s = lambda f: sum(1 for r in rows if f(r))
        R[lab] = {"n": n, "rise_ge2": s(lambda r: r["rise"] >= 2), "fall_lt0": s(lambda r: r["rise"] < 0), "whisper_q": s(lambda r: r["q"]),
                  "wer": round(float(np.mean([r["wer"] for r in rows])), 3), "no_err": s(lambda r: r["wer"] == 0),
                  "takes": round(float(np.mean([r["takes"] for r in rows])), 2), "synth_s": round(float(np.mean([r["synth_s"] for r in rows])), 1),
                  "rise_med": round(float(np.median([r["rise"] for r in rows])), 1), "rows": rows}
        print(f"{lab}: n {n} | подъём ≥ 2 пт {R[lab]['rise_ge2']} | падение {R[lab]['fall_lt0']} | медиана {R[lab]['rise_med']} пт | «?» {R[lab]['whisper_q']} | "
              f"WER {R[lab]['wer']} (без ошибок {R[lab]['no_err']}) | дублей {R[lab]['takes']} | с/запись {R[lab]['synth_s']}", flush=True)
    json.dump(R, open(out, "w"), ensure_ascii=False, indent=0)

if __name__ == "__main__":
    main()
