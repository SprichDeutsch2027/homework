# Sprich-Stimme (29.12, отзыв преподавателя: «при согласных лёгкое шипение, чуть нечёткое произношение»): где портятся согласные и чем их чистить. Работает в Actions (voice-clean.yml).
#   python3 g3_clean.py codec IN OUT        записи людей (g3_ref/v2) через кодек Qwen3 туда и обратно — сколько теряет сама основа голоса
#   python3 g3_clean.py clear IN OUT        ClearerVoice (Apache 2.0): MossFormer2_SE_48K (шум), MossFormer2_SR_48K (верха), оба подряд
#   python3 g3_clean.py resemble IN OUT     resemble-enhance (MIT): denoise; enhance мягкий (lambd 0,1) и сильный (0,9)
# IN — папка с wav; OUT/<вариант>/<имя>.wav. Обработка по одной записи; сбой одной не роняет остальные.
import glob, os, sys, time, traceback
import numpy as np, soundfile as sf
mode, IN, OUT = sys.argv[1:4]; F = sorted(glob.glob(os.path.join(IN, "**", "*.wav"), recursive=True))
def put(var, f, x, sr):
    d = os.path.join(OUT, var); os.makedirs(d, exist_ok=True); sf.write(os.path.join(d, os.path.basename(f)), np.asarray(x, np.float32).reshape(-1), int(sr), subtype="PCM_24")
def each(name, fn):
    t = time.time(); bad = 0
    for f in F:
        try: fn(f)
        except Exception: bad += 1; traceback.print_exc()
    print(name, len(F), "записей, сбоев", bad, round(time.time() - t), "с", flush=True)
if mode == "codec":
    from qwen_tts import Qwen3TTSTokenizer
    T = Qwen3TTSTokenizer.from_pretrained("Qwen/Qwen3-TTS-Tokenizer-12Hz", device_map="cpu")
    def go(f):
        w, sr = T.decode(T.encode(f)); put("codec", f, w[0], sr)
        a, s = sf.read(f, dtype="float32"); put("human", f, a if a.ndim == 1 else a.mean(1), s)
    each("codec", go)
elif mode == "clear":
    from clearvoice import ClearVoice
    import librosa, tempfile
    SE = ClearVoice(task="speech_enhancement", model_names=["MossFormer2_SE_48K"]); SR = ClearVoice(task="speech_super_resolution", model_names=["MossFormer2_SR_48K"])
    def up(f): a, _ = librosa.load(f, sr=48000, mono=True); p = os.path.join(tempfile.mkdtemp(), os.path.basename(f)); sf.write(p, a, 48000); return p
    def go(f):
        p = up(f); a = np.asarray(SE(input_path=p, online_write=False)).reshape(-1); put("se", f, a, 48000)
        put("sr", f, np.asarray(SR(input_path=p, online_write=False)).reshape(-1), 48000)
        q = os.path.join(os.path.dirname(p), "q.wav"); sf.write(q, a, 48000); put("se_sr", f, np.asarray(SR(input_path=q, online_write=False)).reshape(-1), 48000)
    each("clear", go)
elif mode == "resemble":
    import torch
    from resemble_enhance.enhancer.inference import denoise, enhance
    def go(f):
        a, sr = sf.read(f, dtype="float32"); x = torch.tensor(a if a.ndim == 1 else a.mean(1))
        w, s = denoise(x, sr, "cpu"); put("re_dn", f, w.cpu().numpy(), s)
        for n, l in (("re_soft", .1), ("re_full", .9)): w, s = enhance(x, sr, "cpu", nfe=32, solver="midpoint", lambd=l, tau=.5); put(n, f, w.cpu().numpy(), s)
    each("resemble", go)
