# Sprich-Stimme (29.12, «мне нужен идеал»): проба другой основы — VoxCPM2 (openbmb/VoxCPM2, 2B, Apache 2.0, карточка сверена 29.12; немецкий есть; 48 кГц; манера речи — указанием в скобках). Actions, процессор.
#   python3 g3_vox.py say LIST.json OUT REFDIR STYLE TAKES     реплики голосом сайта (образец REFDIR/ref_<язык>_<f|m>.wav, наш голос по описанию, не человек); STYLE: none | mood (la — радость, lb — сочувствие) | prompt (образец + его текст: точнее голос, без указаний) | pmood (образец + текст + указание чувства, круг 3)
#   python3 g3_vox.py design OUT f|m                          новые голоса по описанию — длинная реплика; лучшие станут образцами
import json, os, sys, time
import soundfile as sf, torch
torch.set_num_threads(int(os.environ.get("THREADS", "4")))
from voxcpm import VoxCPM
M = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu"); SR = M.tts_model.sample_rate
STEPS = int(os.environ.get("STEPS", "10")); print("частота", SR, flush=True)
def gen(path, text, **k):
    if os.path.exists(path): return
    t = time.time(); torch.manual_seed(sum(map(ord, os.path.basename(path))))
    w = M.generate(text=text, cfg_value=float(os.environ.get("CFG", "2.0")), inference_timesteps=STEPS, max_len=int(6.25 * (len(text) / 7 + 6)) + 20, **k)
    os.makedirs(os.path.dirname(path), exist_ok=True); sf.write(path, w, SR, subtype="PCM_24"); print(os.path.basename(path), round(len(w) / SR, 2), "с звука за", round(time.time() - t), "с", flush=True)
MOOD = {"la": "(happy, excited, warm, talking to a close friend)", "lb": "(calm, soft, compassionate, slower, talking to a sad friend)"}
if sys.argv[1] == "say":
    L, out, refs, style, takes = json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]); meta = {}
    for n in range(takes):
        for k, text, g, *_ in L:
            tl = k[:2]; pre = MOOD.get(k[3:5], "") if style in ("mood", "pmood") else ""
            try: r = f"{refs}/ref_{tl}_{g}.wav"; gen(f"{out}/{k}__{n}.wav", pre + text, reference_wav_path=r, **(dict(prompt_wav_path=r, prompt_text=open(r[:-3] + "txt").read().strip()) if style in ("prompt", "pmood") else {}))
            except Exception as e: print("сбой", k, repr(e)[:300], flush=True)
            meta[k] = {"text": text, "voice": g, "style": pre}; json.dump(meta, open(f"{out}/meta_{tl}.json", "w"), ensure_ascii=False, indent=0)
else:
    out, g = sys.argv[2:4]; os.makedirs(out, exist_ok=True)
    D = {"f": ["A German woman in her early thirties, native Hochdeutsch speaker, warm natural conversational voice, crisp clear consonants, relaxed", "A friendly German woman around forty, native speaker, medium-low calm voice, natural everyday conversation, clear articulation", "A young German woman, native speaker, lively and natural, clean studio recording, precise pronunciation"],
         "m": ["A German man in his late thirties, native Hochdeutsch speaker, warm natural conversational voice, crisp clear consonants, relaxed", "A friendly German man around thirty, native speaker, medium pitch, natural everyday conversation, clear articulation", "A German man around fifty, native speaker, calm deep voice, clean studio recording, precise pronunciation"]}[g]
    T = "Hallo, schön, dich zu sehen! Setz dich doch. Möchtest du einen Kaffee? Ich habe gerade frischen gemacht, und Kuchen ist auch noch da."
    json.dump({"text": T, "voices": D}, open(f"{out}/design.json", "w"), ensure_ascii=False, indent=1)
    for n in range(2):
        for i, d in enumerate(D): gen(f"{out}/{g}{i}_{n}.wav", f"({d}){T}")
