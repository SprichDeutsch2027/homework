# Озвучка тренажёра: записи нейросетевых голосов для всех фраз из texts_<язык>.json (см. collect.py).
#   python3 tools/voice/build.py de f      → words/audio/de/f/<id>.mp3 + words/audio/de/index.json
#   python3 tools/voice/build.py all       → оба языка, оба голоса
# Уже готовые файлы не перезаписываются (дозапись новых тем). Голоса — в VOICES (выбраны сравнением, см. HANDOFF.md):
# модель, голос и язык модели. Нужны: pip install pocket-tts supertonic soundfile; ffmpeg.
# Лицензии: Pocket TTS (Kyutai) — веса CC BY 4.0, голоса VCTK — CC BY 4.0; Supertonic 3 (Supertone) — OpenRAIL-M.
import hashlib, json, os, re, subprocess, sys, tempfile, time
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "..", "words")
VOICES = json.load(open(os.path.join(HERE, "voices.json")))   # {"de": {"f": ["supertonic", "F2", "de"], "m": ["pocket", "juergen", "german"]}, ...}
vid = lambda k: hashlib.sha1(k.encode()).hexdigest()[:12]
_models = {}

def engine(kind, voice, lang):
    if (kind, voice, lang) in _models: return _models[(kind, voice, lang)]
    if kind == "pocket":
        import torch; torch.set_num_threads(int(os.environ.get("THREADS", "2")))
        from pocket_tts import TTSModel
        m = _models.get(("pocket-model", lang)) or TTSModel.load_model(language=lang); _models[("pocket-model", lang)] = m
        st = m.get_state_for_audio_prompt(voice)
        f = lambda t: (m.generate_audio(st, t, max_tokens=400).float().numpy().squeeze(), m.sample_rate)
    else:
        from supertonic import TTS
        m = _models.get("supertonic") or TTS(auto_download=True); _models["supertonic"] = m
        st = m.get_voice_style(voice_name=voice)
        f = lambda t: (np.asarray(m.synthesize(t, voice_style=st, lang=lang)[0], np.float32).squeeze(), m.sample_rate)
    _models[(kind, voice, lang)] = f; return f

def tts_text(t):
    """текст для синтеза: без кавычек (на ‚…‘ модель обрывалась), многоточие и тире — запятая, турецкая ı — i"""
    t = re.sub(r"\s*(…|\.\.\.)\s*", ", ", t)
    if "‘" in t: t = re.sub(r'(?<=[\w.!?])’(?=[\s,.!?;:“”"»]|$)', "", t)      # 24.12: закрывающая ’ к открывающей ‘ («say ‘thank you’!») оставалась в тексте для синтеза
    t = re.sub(r"[„“”\"«»‚‘›‹]", "", t).replace("ı", "i")
    t = re.sub(r"\s+[–—]\s+", ", ", t)
    return re.sub(r"\s+", " ", re.sub(r",\s*([,.!?])", r"\1", t)).strip(" ,")

FILTER = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
          "loudnorm=I=-18:TP=-2:LRA=11,apad=pad_dur=0.1")

# 24.12: для нового голоса — та же обрезка тишины, но громкость выравнивает g3_guard.level() ДО ffmpeg (loudnorm на коротких записях оставлял часть слов на 4–7 дБ тише)
FILTER_LV = FILTER.replace("loudnorm=I=-18:TP=-2:LRA=11,", "")

def run(tl, sx):
    T = json.load(open(os.path.join(HERE, f"texts_{tl}.json")))
    kind, voice, lang = VOICES[tl][sx]; f = engine(kind, voice, lang)
    out = os.path.join(W, "audio", tl, sx); os.makedirs(out, exist_ok=True)
    t0, n = time.time(), 0
    for k, text in T.items():
        p = os.path.join(out, vid(k) + ".mp3")
        if os.path.exists(p): continue
        a, sr = f(tts_text(text))
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            sf.write(tmp.name, a, sr)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-af", FILTER, "-ac", "1", "-ar", "24000",
                            "-c:a", "libmp3lame", "-b:a", "128k", p], check=True)
        n += 1
        if n % 50 == 0: print(tl, sx, n, "/", len(T), round(time.time() - t0), "с", flush=True)
    idx = {k: vid(k) for k in T if all(os.path.exists(os.path.join(W, "audio", tl, s, vid(k) + ".mp3")) for s in ("f", "m") if os.path.isdir(os.path.join(W, "audio", tl, s)))}
    json.dump(idx, open(os.path.join(W, "audio", tl, "index.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print(tl, sx, "готово:", n, "новых, в словаре", len(idx), flush=True)

if __name__ == "__main__":
    a = sys.argv[1:]
    jobs = [(tl, sx) for tl in ("de", "en") for sx in ("f", "m")] if a[0] == "all" else [(a[0], a[1])]
    for tl, sx in jobs: run(tl, sx)
