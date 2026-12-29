#!/usr/bin/env python3
"""👂 «Вухо» (mind.js, 24.12.2026): пары похожих звуков разными голосами — words/audio/pairs/<язык>/<номер>_<0|1>_<голос>.mp3 и index.json.
Голоса — f, m, f2, m2 из voices.json (по обзорам 2025 года помогает среднее число голосов). Каждую запись слушает Whisper: берём ту, где он услышал своё слово, а не соседа.
Пара годится, если вышло не меньше трёх голосов. Новые пары — только в конец P: номер пары — её место. Запуск: python3 tools/voice/pairs.py [de] [en]   — новые пары дописать в P и запустить снова (готовые не переозвучиваются)."""
import json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); OUT = os.path.join(R, "words", "audio", "pairs")
VO = json.load(open(os.path.join(R, "tools", "voice", "voices.json"), encoding="utf-8"))
P = {"de": ["schon|schön", "Kuchen|Küche", "drucken|drücken", "Mutter|Mütter", "konnte|könnte", "zahlen|zählen", "Staat|Stadt", "Ofen|offen", "bieten|beten", "Tür|Tier", "Kirche|Kirsche", "Haus|aus", "Hund|und", "leise|Läuse", "wir|vier", "Rasen|Rassen"],
     "en": ["ship|sheep", "live|leave", "bad|bed", "cat|cut", "think|sink", "three|tree", "very|berry", "west|vest", "full|fool", "back|bag", "hat|hot", "walk|work"]}
VS = ["f", "m", "f2", "m2"]


def main():
    langs = [x for x in sys.argv[1:] if x in P] or list(P)
    from pocket_tts import TTSModel
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2); nz = lambda s: re.sub(r"[^\wäöüß]", "", s.lower())
    ix = json.load(open(os.path.join(OUT, "index.json"), encoding="utf-8")) if os.path.exists(os.path.join(OUT, "index.json")) else {}
    for l in langs:
        os.makedirs(os.path.join(OUT, l), exist_ok=True); old = {k: (x if isinstance(x, str) else x[0]) for k, x in ((ix.get(l) or {}).get("p", {})).items()}; model = VO[l]["f"][2]; m = TTSModel.load_model(language=model); st = {}
        D = {}; bad = []
        for pr in P[l]:
            n = old[pr] = f"p{P[l].index(pr) + 1}"; W = pr.split("|"); good_v = []
            for v in VS:
                ok = True
                for j, w in enumerate(W):
                    f = os.path.join(OUT, l, f"{n}_{j}_{v}.mp3")
                    if os.path.exists(f): continue
                    if v not in st: st[v] = m.get_state_for_audio_prompt(VO[l][v][1])
                    good = None
                    for k in range(5):
                        a = np.asarray(m.generate_audio(st[v], w + ("." if k % 2 == 0 else "!")).float().numpy().squeeze(), np.float32); ii = np.where(np.abs(a) > .012)[0]
                        if not len(ii): continue
                        a = a[max(ii[0] - 700, 0):ii[-1] + 2200]
                        if len(a) / m.sample_rate > 1.7: continue
                        h = " ".join(x.text for x in wm.transcribe(resample_poly(np.concatenate([np.zeros(4000, np.float32), a, np.zeros(8000, np.float32)]), 16000, m.sample_rate).astype(np.float32), language=l, beam_size=5, condition_on_previous_text=False, initial_prompt=f"{W[0]}, {W[1]}, {W[1]}, {W[0]}.")[0])
                        if nz(h) == nz(w): good = a; break
                    if good is None: ok = False; bad.append((pr, w, v, h)); break
                    good = good / max(1e-6, np.abs(good).max()) * .82; t = tempfile.mktemp(".wav"); sf.write(t, good, m.sample_rate)
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t, "-af", "loudnorm=I=-17:TP=-1.5", "-ar", "24000", "-ac", "1", "-b:a", "128k", f], check=True); os.remove(t)
                if ok: good_v.append(v)
                elif len(VS) - VS.index(v) - 1 + len(good_v) < 3: break      # трёх голосов уже не набрать
            if len(good_v) >= 3: D[pr] = n if len(good_v) == 4 else [n, good_v]
            else: [os.remove(os.path.join(OUT, l, f)) for f in os.listdir(os.path.join(OUT, l)) if f.startswith(n + "_")]
            print(l, pr, " ".join(good_v) if len(good_v) >= 3 else "НЕТ", flush=True)
            ix[l] = {"v": VS, "p": D}; json.dump(ix, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"), ensure_ascii=False)
        ix[l] = {"v": VS, "p": D}
        for b in bad: print("не вышло:", *b)
    json.dump(ix, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__": main()
