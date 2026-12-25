# Sprich-Stimme, живость речи (25.12, решение преподавателя «чтоб звучал как живой человек»): проба «образец с настроением».
# Клон Qwen3-TTS повторяет манеру образца. Образец v5 — спокойный разговор; для эмоциональных реплик (радость, удивление, досада)
# делаем образец ТОГО ЖЕ голоса с настроением: клон v5 говорит выразительный текст, лучший дубль (размах мелодики, верные слова,
# тот же голос по ECAPA) становится образцом. Голос по-прежнему не копия человека (v5 — голоса по описанию, Apache 2.0).
#   python3 tools/voice/g3_expr.py synth REF.wav REF.txt LIST.json OUT N   → OUT/<id>__<k>.wav, N дублей пачкой; LIST — [[id, текст], …]
#   окружение: QTEMP (температура, по умолчанию модели 0,9), THREADS
import json, os, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

def qcap(t): return int(12.5 * (len(t) / 8 + 2))

def synth(ref, reftxt, lst, out, n):
    import torch; torch.set_num_threads(int(os.environ.get("THREADS", "2")))
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained(os.environ.get("QWEN_BASE", "Qwen/Qwen3-TTS-12Hz-0.6B-Base"), device_map="cpu", dtype=torch.float32)
    pr = m.create_voice_clone_prompt(ref_audio=ref, ref_text=open(reftxt).read().strip())
    kw = {"temperature": float(os.environ["QTEMP"])} if os.environ.get("QTEMP") else {}
    lang = {"de": "German", "en": "English"}[os.environ.get("TL", "en")]
    os.makedirs(out, exist_ok=True)
    todo = [(i, t, k) for i, t in json.load(open(lst)) for k in range(n) if not os.path.exists(os.path.join(out, f"{i}__{k}.wav"))]
    # в среде Claude (7 ГБ) память Qwen3 растёт с каждой записью → по PER_PROC дублей на процесс (по умолчанию 2), вызывать в цикле, пока не напишет «готово»
    for i, t, k in todo[:int(os.environ.get("PER_PROC", "2"))]:
        w, sr = m.generate_voice_clone(text=t, language=lang, voice_clone_prompt=pr, max_new_tokens=qcap(t), **kw)
        sf.write(os.path.join(out, f"{i}__{k}.wav"), np.asarray(w[0], np.float32), sr); print(i, k, flush=True)
    if len(todo) <= int(os.environ.get("PER_PROC", "2")): print("готово")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "synth": synth(a[1], a[2], a[3], a[4], int(a[5]))
