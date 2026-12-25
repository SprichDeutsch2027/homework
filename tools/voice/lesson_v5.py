#!/usr/bin/env python3
"""🎧 Записи урока — голосом преподавателя (v5, Sprich-Stimme) на машинах GitHub (25.12.2026). Кредитов Claude не тратит: всё считает Actions (.github/workflows/lesson-voice.yml).
Вход — audio.json урока, как у tools/lesson_tts.py: {"lang", "items": [{"id", "lines": [{"sp": "f|m", "t"}], "slow", "long", "you"}]}.
   lesson_v5.py plan  audio.json DIR            → DIR/c00.json …: реплики [[id, текст, f|m]] кусками для g3_synth.py (одинаковые — один раз)
   lesson_v5.py build audio.json WAVDIR OUT     → OUT/<id>.mp3 (паузы и громкость — как в lesson_tts.py, 96 кбит/с, тон и темп не меняются), OUT/<id>.cue.json, OUT/qa.json
Проверка — Whisper large-v3-turbo (дубли выбирал small): запись, которую он не узнал (< 0,85), в qa.json «ok»: false — на странице остаётся прежняя.
Голоса f2 / m2 у v5 пока нет: такие записи не трогаем."""
import difflib, hashlib, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, HERE)
from lesson_tts import sentences, tts_text
def parts(t, lang):      # реплика целиком — живее; длинная — по предложениям до 160 букв
    o = []
    for s in sentences(t):
        if o and len(o[-1]) + len(s) < 160: o[-1] += " " + s
        else: o.append(s)
    return o or [t]
def units(it, lang): return [(ln, [(hashlib.md5(f"{lang}|{ln.get('sp', 'f')}|{p}".encode()).hexdigest()[:12], p) for p in (sentences(ln["t"]) if it.get("slow") else parts(ln["t"], lang))]) for ln in it["lines"]]
def mine(d): return [it for it in d["items"] if all(ln.get("sp", "f") in ("f", "m") for ln in it["lines"])]
def plan(src, out):
    d = json.load(open(src)); lang = d.get("lang", "de")[:2]; U = {}
    for it in mine(d):
        for ln, P in units(it, lang):
            for h, p in P: U.setdefault(h, [h, p, ln.get("sp", "f")])
    L = list(U.values()); os.makedirs(out, exist_ok=True); C = [[]]; n = 0
    for x in L:
        if C[-1] and (len(C[-1]) >= 12 or n + len(x[1]) > 500): C.append([]); n = 0
        C[-1].append(x); n += len(x[1])
    for i, c in enumerate(C): json.dump(c, open(f"{out}/c{i:02d}.json", "w"), ensure_ascii=False)
    print("записей", len(d["items"]), "реплик", len(L), "кусков", len(C))
def build(src, wd, out):
    import numpy as np, soundfile as sf
    from faster_whisper import WhisperModel
    d = json.load(open(src)); lang = d.get("lang", "de")[:2]; os.makedirs(out, exist_ok=True); wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4); Q = {}
    from num2words import num2words
    def norm(x):
        x = re.sub(r"\b(\d+)\.(?=\s+[A-ZÄÖÜ])", lambda m: num2words(int(m[1]), lang=lang, to="ordinal") + ("n" if lang == "de" else ""), x); x = re.sub(r"\d+", lambda m: num2words(int(m[0]), lang=lang), x)
        return re.sub(r"\s+", "", re.sub(r"[^\wäöüß]", "", x.lower())).replace("ß", "ss")
    def trim(w, sr):
        i = np.where(np.abs(w) > .012)[0]; return w[max(i[0] - int(.03 * sr), 0):i[-1] + int(.08 * sr)] if len(i) else w
    for it in mine(d):
        seg, cue, prev, sr, miss = [], [], None, 24000, []; gap = .6 if it.get("slow") or it.get("long") else .35
        for ln, P in units(it, lang):
            W = []
            for h, p in P:
                f = f"{wd}/{h}.wav"
                if not os.path.exists(f): miss.append(p); continue
                a, sr = sf.read(f, dtype="float32"); W += ([np.zeros(int(gap * sr), "f")] if W else []) + [trim(a, sr)]
            if miss: break
            x = np.concatenate(W); sp = ln.get("sp", "f")
            if prev is not None: seg.append(np.zeros(int((.7 if sp != prev else .45) * sr), "f"))
            if ln.get("you"): t0 = sum(map(len, seg)) / sr; gp = round(len(x) / sr * 1.5 + 1, 2); cue.append([round(t0 + .15, 2), round(t0 + .15 + gp, 2)]); seg.append(np.zeros(int(gp * sr), "f"))
            seg.append(x); prev = sp
        if miss: Q[it["id"]] = {"ok": False, "why": "нет реплики: " + miss[0]}; continue
        w = np.concatenate(seg); mp = f"{out}/{it['id']}.mp3"
        with tempfile.TemporaryDirectory() as t:
            sf.write(f"{t}/a.wav", w, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{t}/a.wav", "-af", "adelay=150,loudnorm=I=-18:TP=-2:LRA=11,apad=pad_dur=0.3", "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "96k", mp], check=True)
        if cue: json.dump(cue, open(f"{out}/{it['id']}.cue.json", "w"))
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        heard = " ".join(s.text.strip() for s in wm.transcribe(a, language=lang, beam_size=5, condition_on_previous_text=False)[0]); text = " ".join(tts_text(ln["t"], lang) for ln in it["lines"])
        s = round(difflib.SequenceMatcher(None, norm(heard), norm(text), autojunk=False).ratio(), 3); Q[it["id"]] = {"ok": s >= .85, "s": s, "sek": round(len(w) / sr, 1), "heard": heard, "text": text}; print(it["id"], s, heard, flush=True)
    json.dump(Q, open(f"{out}/qa.json", "w"), ensure_ascii=False, indent=0); print("годных", sum(x["ok"] for x in Q.values()), "из", len(Q))
if __name__ == "__main__": {"plan": plan, "build": build}[sys.argv[1]](*sys.argv[2:])
