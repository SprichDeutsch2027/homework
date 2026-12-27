# Sprich-Stimme, Г3+: новый голос по описанию (Qwen3-TTS VoiceDesign, Apache 2.0) — синтетический, не копия человека; потом он — образец для клона (g3_synth.py qwen_cl).
# Повод (24.12, отзыв преподавателя о теме 1 DE): «медленнее», «как на старой кассете», «не похоже на живую речь».
#   python3 tools/voice/g3_design.py <имя голоса из g3_design.json> REFDIR [проб=3]
# Пробы — REFDIR/try_<n>.wav; образец — та, где Whisper услышал текст точнее всего, при равенстве — где шире мелодика. Второй голос в папку кладётся тот же (нужны оба файла).
import json, os, shutil, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

def main():
    import torch; torch.set_num_threads(int(os.environ.get("THREADS", "4")))
    from qwen_tts import Qwen3TTSModel
    D = json.load(open(os.path.join(HERE, "g3_design.json"))); name, od = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    v = D["voices"][name]; tl = v.get("tl", "de"); t = v.get("text") or D["ref_text" if tl == "de" else "ref_text_en"][v["voice"]]; os.makedirs(od, exist_ok=True)
    m = Qwen3TTSModel.from_pretrained(D["model"], device_map="cpu", dtype=torch.float32); W = []
    for i in range(n):
        torch.manual_seed(100 + i); w, sr = m.generate_voice_design(text=t, instruct=v["instruct"], language={"de": "German", "en": "English"}[tl], max_new_tokens=260)
        a = np.asarray(w[0], np.float32); W.append((a, sr)); sf.write(os.path.join(od, f"try_{i}.wav"), a, sr); print(name, i, round(len(a) / sr, 1), "с", flush=True)
    del m
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    from g3_whisper_check import norm, wer
    import g3_prosody as gp
    wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); rep = []
    for i, (a, sr) in enumerate(W):
        x = resample_poly(a, 16000, sr).astype(np.float32); h = " ".join(s.text for s in wm.transcribe(x, language=tl, beam_size=5)[0])
        g = gp.analyse(x.astype(np.float64)); rg = float(np.median([p["rng"] for p in g["phrases"]])) if g and g["phrases"] else 0.0
        f0 = float(np.median([p["f0"] for p in g["phrases"]])) if g and g["phrases"] else 0.0
        rep.append({"i": i, "wer": round(wer(norm(t), norm(h)), 3), "rng": round(rg, 1), "f0": round(f0), "s": round(len(a) / sr, 1), "heard": h})
    # 24.12 (запуск 12:20): при равном WER — ближе к дикторам Menschen (размах ≈ 10,5 пт, высота ж ≈ 205, м ≈ 122 Гц), а не «чем шире мелодика»: прежнее правило выбирало
    #   самые возбуждённые, высокие пробы (мужские клоны 140–200 Гц).
    tgt = v.get("f0") or {"f": 205.0, "m": 122.0}[v["voice"]]      # f0 в описании — роли с другой высотой (ребёнок, бабушка; 27.12)
    b = min(rep, key=lambda r: (r["wer"], abs(r["rng"] - v.get("rng", 10.5)) + abs(12 * np.log2(max(r.get("f0", tgt), 1) / tgt)))); print(json.dumps(rep, ensure_ascii=False), "→", b["i"], flush=True)
    for g_ in ("f", "m"):
        shutil.copy(os.path.join(od, f"try_{b['i']}.wav"), os.path.join(od, f"ref_{tl}_{g_}.wav")); open(os.path.join(od, f"ref_{tl}_{g_}.txt"), "w").write(t)
    json.dump(rep, open(os.path.join(od, "design.json"), "w"), ensure_ascii=False, indent=0)

if __name__ == "__main__":
    main()
