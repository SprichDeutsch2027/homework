# Sprich-Stimme (29.12, «мне нужен идеал»): проба другой основы — VoxCPM2 (openbmb/VoxCPM2, 2B, Apache 2.0, карточка сверена 29.12; немецкий есть; 48 кГц; манера речи — указанием в скобках). Actions, процессор.
#   python3 g3_vox.py say LIST.json OUT REFDIR STYLE TAKES     реплики голосом сайта (образец REFDIR/ref_<язык>_<f|m>.wav, наш голос по описанию, не человек); STYLE: none | line (своя ремарка у реплики — 5-е поле списка) | mood (la — радость, lb — сочувствие) | prompt (образец + его текст: точнее голос, без указаний) | pmood (образец + текст + указание чувства, круг 3)
#   python3 g3_vox.py design OUT КЛЮЧ [ДУБЛИ]                 новые голоса по описанию — длинная реплика; КЛЮЧ: f m fl (DE), ef em efl (EN), gk go (DE девочка, бабушка), egk ego (EN); лучшие станут образцами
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
    for n in range(int(os.environ.get("TAKE0", "0")), takes):     # TAKE0 — с какого дубля начать (другие семена: семя зависит от номера дубля)
        for k, text, g, *_ in L:
            tl = k[:2]; pre = MOOD.get(k[3:5], "") if style in ("mood", "pmood") else ""
            if style == "line": pre = f"({_[1]})" if len(_) > 1 else ""      # 30.12: своя ремарка у каждой реплики (5-е поле списка), только образец без текста
            try: r = f"{refs}/ref_{tl}_{g}.wav"; gen(f"{out}/{k}__{n}.wav", pre + text, reference_wav_path=r, **(dict(prompt_wav_path=r, prompt_text=open(r[:-3] + "txt").read().strip()) if style in ("prompt", "pmood") else {}))
            except Exception as e: print("сбой", k, repr(e)[:300], flush=True)
            meta[k] = {"text": text, "voice": g, "style": pre}; json.dump(meta, open(f"{out}/meta_{tl}.json", "w"), ensure_ascii=False, indent=0)
else:
    out, g = sys.argv[2:4]; os.makedirs(out, exist_ok=True)
    TDE = "Hallo, schön, dich zu sehen! Setz dich doch. Möchtest du einen Kaffee? Ich habe gerade frischen gemacht, und Kuchen ist auch noch da."
    TEN = "Hey, it's so good to see you! Come on in and sit down. Do you want some coffee? I just made a fresh pot, and there's still some cake left, too."
    KDE = "Also, das ist mein Plakat für die Schule. Ich habe unsere ganze Familie gemalt. Hier ist meine Mama, und das ist mein Bruder Ben. Die Katze wollte ich auch noch malen."
    KEN = "So, this is my poster for school. I drew our whole family. Here's my mom, and that's my brother Ben. I still wanted to draw the cat, too."
    ODE = "Ach ja, das ist lange her. Damals haben wir noch in Hamburg gewohnt, dein Opa und ich. Setz dich ruhig zu mir, dann zeige ich dir die alten Bilder."
    OEN = "Oh yes, that was a long time ago. Back then we were still living in Hamburg, your grandpa and I. Come and sit with me, and I'll show you the old pictures."
    D = {"f": (TDE, ["A German woman in her early thirties, native Hochdeutsch speaker, warm natural conversational voice, crisp clear consonants, relaxed", "A friendly German woman around forty, native speaker, medium-low calm voice, natural everyday conversation, clear articulation", "A young German woman, native speaker, lively and natural, clean studio recording, precise pronunciation"]),
         "m": (TDE, ["A German man in his late thirties, native Hochdeutsch speaker, warm natural conversational voice, crisp clear consonants, relaxed", "A friendly German man around thirty, native speaker, medium pitch, natural everyday conversation, clear articulation", "A German man around fifty, native speaker, calm deep voice, clean studio recording, precise pronunciation"]),
         # 30.12: английские голоса (американский английский, как на сайте) и роли героев (девочка, бабушка) — И3, И5
         "ef": (TEN, ["An American woman in her early thirties, native General American speaker, warm natural conversational voice, crisp clear consonants, relaxed", "A friendly American woman around forty, native speaker, medium-low calm voice, natural everyday conversation, clear articulation", "A young American woman, native speaker, lively and natural, clean studio recording, precise pronunciation"]),
         "em": (TEN, ["An American man in his late thirties, native General American speaker, warm natural conversational voice, crisp clear consonants, relaxed", "A friendly American man around thirty, native speaker, medium-low pitch, natural everyday conversation, clear articulation", "An American man around fifty, native speaker, calm deep voice, clean studio recording, precise pronunciation"]),
         # 30.12 (круг 7): ж ниже и чище — круг 5 дал EN ж 273–355 Гц с сильным шелестом (у людей ≈ 200 Гц); vxb ж DE — 242 Гц
         "efl": (TEN, ["An American woman around thirty-five, native General American speaker, low-pitched mellow alto voice, smooth and clear, no breathiness, relaxed natural conversation, clean studio recording", "A calm American woman in her forties, native speaker, low warm voice, steady and clear, not breathy, natural everyday conversation, close microphone in a quiet studio", "An American woman around thirty, native speaker, medium-low relaxed voice, crisp consonants, clean and smooth tone, no hiss, natural conversation"]),
         "fl": (TDE, ["A German woman around thirty-five, native Hochdeutsch speaker, low-pitched mellow alto voice, smooth and clear, no breathiness, relaxed natural conversation, clean studio recording", "A calm German woman in her forties, native speaker, low warm voice, steady and clear, not breathy, natural everyday conversation, close microphone in a quiet studio", "A German woman around thirty, native speaker, medium-low relaxed voice, crisp consonants, clean and smooth tone, no hiss, natural conversation"]),
         "gk": (KDE, ["A ten-year-old German girl, native speaker, natural medium-pitched child's voice, not squeaky, relaxed everyday speech, clear articulation", "An eleven-year-old German schoolgirl, native Hochdeutsch speaker, soft and slightly low child's voice, calm and natural, clean studio recording", "A nine-year-old German girl, native speaker, bright but gentle natural voice, chatting at home with her grandmother, not exaggerated"]),
         "go": (ODE, ["A German woman of about seventy, native Hochdeutsch speaker, warm, clear, slightly low mature voice, kind and calm, natural conversation, steady pitch", "A German grandmother around seventy-five, native speaker, soft and gentle elderly voice, unhurried, clear articulation, clean studio recording", "A German woman in her late sixties, native speaker, friendly medium-low voice with a little natural roughness, relaxed everyday speech"]),
         "egk": (KEN, ["A ten-year-old American girl, native speaker, natural medium-pitched child's voice, not squeaky, relaxed everyday speech, clear articulation", "An eleven-year-old American schoolgirl, soft and slightly low child's voice, calm and natural, clean studio recording", "A nine-year-old American girl, bright but gentle natural voice, chatting at home with her grandmother, not exaggerated"]),
         "ego": (OEN, ["An American woman of about seventy, native speaker, warm, clear, slightly low mature voice, kind and calm, natural conversation, steady pitch", "An American grandmother around seventy-five, soft and gentle elderly voice, unhurried, clear articulation, clean studio recording", "An American woman in her late sixties, friendly medium-low voice with a little natural roughness, relaxed everyday speech"])}
    T, V = D[g]; takes = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    json.dump({"text": T, "voices": V}, open(f"{out}/design_{g}.json", "w"), ensure_ascii=False, indent=1)
    for n in range(takes):
        for i, d in enumerate(V): gen(f"{out}/{g}{i}_{n}.wav", f"({d}){T}")
