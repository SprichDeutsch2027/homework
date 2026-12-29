#!/usr/bin/env python3
"""Проверка ВСЕХ записей тренажёра и выбор лучшей версии (24.12.2026, 14:18, преподаватель: «перепроверь озвучку всех слов в тренажёре с помощью ИИ — возьми лучшую версию»).
   python3 tools/voice/best.py map                 → tools/voice/best_map_<язык>.json: [[папка/файл, текст]…] — словарь (lex), темы (f, m), слова пути и предложения (ex)
   python3 tools/voice/best.py listen de 0 10 OUT  → часть 0 из 10: OUT/listen_de_0.json — оценка каждой записи (Ear.judge)
«Уши» независимы: 1) Whisper small (не то → large-v3-turbo) — какое слово слышно; 2) распознаватель звуков wav2vec2-espeak: gop — насколько ожидаемые звуки хуже того, что он слышит
(на звук; 0 — идеально), нет «подсказки по смыслу», как у Whisper; 3) измерения: темп, лишний звук в конце, обрыв в начале и в конце, громкость.
   python3 tools/voice/best.py redo pocket de 0 8 OUT [N] → варианты для очереди best_queue_<язык>.json [[файл, текст, f|m]…]: OUT/<вид>/<имя>~<голос><дубль>.mp3 + redo_<вид>_<язык>_<i>.json; qwen — новый голос v5 (клон описанного голоса)
     N — не больше N записей за процесс (у qwen растёт память); готовые пропускаются, код возврата 3 — «ещё не всё».
Цена записи — cost(): не то слово у большого Whisper — дороже всего, потом у small, потом нечёткие звуки (gop), лишний звук, темп. Меньше — лучше.
GitHub Actions: .github/workflows/voice-best.yml, запуск — правка tools/voice/best_run.txt в ветке feat/…; на сайт ничего не пишет."""
import difflib, glob, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", ".."); sys.path.insert(0, HERE)
from lex import cyrb53, vkey
from exs import norm, tail
from qc import cologne
from build import tts_text
ART = re.compile(r"^(der|die|das|to|the|an?)\s+", re.I); PHON = "facebook/wav2vec2-xlsr-53-espeak-cv-ft"

def mkmap():
    for tl in ("de", "en"):
        C = {}; A = f"{R}/words/audio/{tl}/"
        def add(s, o=None):
            if s and s.strip(): C.setdefault(cyrb53(vkey(s)), s.strip())
        for lv in ("0", "A1", "A2", "B1", "B2", "C1"):
            for r in json.load(open(f"{R}/words/data/sprint/{tl}_{lv}.json"))["w"]:
                for s in (r[0], re.sub(r"\s*\((?!s\)).*?\)", "", r[0]), re.sub(r"\s*\(.*?\)", "", r[0]), r[4]): add(s)
        for f in glob.glob(f"{R}/words/data/exs/{tl}/*.json"):
            for v in json.load(open(f)).values(): [add(e[0]) for e in v]
        for e in json.load(open(f"{R}/words/data/read/{tl}.json"))["L"]: add(e[0])
        for c in subprocess.run("git log --all --format=%H -- tools/voice/exs_list_*", shell=True, capture_output=True, text=True, cwd=R).stdout.split():      # праздничные и старые предложения — из прежних списков
            for f in subprocess.run(["git", "ls-tree", "--name-only", c, "tools/voice/"], capture_output=True, text=True, cwd=R).stdout.split():
                if f"exs_list_{tl}" in f:
                    for x in json.loads(subprocess.run(["git", "show", f"{c}:{f}"], capture_output=True, text=True, cwd=R).stdout): C.setdefault(x[0], x[1])
        T = json.load(open(f"{HERE}/texts_{tl}.json")); IX = json.load(open(A + "index.json")); out = []
        for d in ("lex", "ex"): out += [[f"{d}/{f}", C[f[:-4]]] for f in sorted(os.listdir(A + d)) if f[:-4] in C]
        for k, i in IX.items(): out += [[f"{d}/{i}.mp3", T[k]] for d in ("f", "m") if os.path.exists(f"{A}{d}/{i}.mp3")]
        out.sort(key=lambda x: cyrb53(x[0])); json.dump(out, open(f"{HERE}/best_map_{tl}.json", "w"), ensure_ascii=False, separators=(",", ":")); print(tl, len(out), "записей")

class Ear:
    def __init__(self, tl, th=4, big=True):
        import numpy as np, torch
        from faster_whisper import WhisperModel
        from transformers import AutoFeatureExtractor, AutoTokenizer, Wav2Vec2ForCTC
        torch.set_num_threads(th); self.tl, self.np, self.torch, self.th = tl, np, torch, th
        self.ws = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=th); self.wb = None; self.big = big
        self.fe = AutoFeatureExtractor.from_pretrained(PHON); self.tok = AutoTokenizer.from_pretrained(PHON, phonemizer_lang="de" if tl == "de" else "en-us"); self.pm = Wav2Vec2ForCTC.from_pretrained(PHON).eval()
        if tl == "en":
            from jellyfish import metaphone
            self.phon = lambda s: metaphone(re.sub("[^a-z ]", "", s.lower())).replace(" ", "")
        else: self.phon = cologne
    def load(self, p, sr=16000):
        return self.np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, self.np.float32)
    def hear(self, m, a):
        z = self.np.zeros; x = self.np.concatenate([z(6400, "f"), a, z(8000, "f")])
        return " ".join(s.text for s in m.transcribe(x, language=self.tl, beam_size=5, condition_on_previous_text=False, without_timestamps=True)[0]).strip()
    def same(self, h, w):      # похожесть 0…1; омофоны (Rad / Rat) — не ошибка
        a, b = norm(h, self.tl), norm(w, self.tl); s = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(); pa, pb = self.phon(h), self.phon(w)
        return 1.0 if pa and pa == pb and s >= .5 else s
    def gop(self, a, text):
        np, torch = self.np, self.torch; z = np.zeros(3200, "f"); x = self.fe(np.concatenate([z, a, z]), sampling_rate=16000, return_tensors="pt").input_values
        with torch.no_grad(): lp = torch.log_softmax(self.pm(x).logits[0], -1)
        ids = [i for i in self.tok(tts_text(text)).input_ids if i > 3]; g = lp.max(-1).values.sum().item()
        if not ids or len(ids) >= len(lp): return 9.0, 0
        l = torch.nn.functional.ctc_loss(lp[:, None], torch.tensor([ids]), torch.tensor([len(lp)]), torch.tensor([len(ids)]), blank=self.pm.config.pad_token_id, reduction="sum").item(); return round((l + g) / len(ids), 2), len(ids)
    def judge(self, a, text):
        """a — 16 кГц. → {w1, w2: что слышно, s1, s2: похожесть, gop, rate: слогов/с, dur, tail: лишний звук, on/off: громкость первых/последних 15 мс речи к пику (обрыв), pk}"""
        np = self.np; o = {"pk": round(float(np.abs(a).max()) if len(a) else 0, 3)}
        if o["pk"] < .03: return {**o, "mute": 1}
        idx = np.where(np.abs(a) > .012 * max(.3, o["pk"]) / .5)[0]; b = a[idx[0]:idx[-1] + 1]; o["dur"] = round(len(b) / 16000, 2); syl = max(1, len(re.findall(r"[aeiouyäöü]+", re.sub(r"\d", "ei", text.lower())))); o["rate"] = round(syl / max(.05, o["dur"]), 1)
        rms = lambda y: float(np.sqrt(np.mean(y ** 2) + 1e-12)); o["on"] = round(rms(b[:240]) / o["pk"], 2); o["off"] = round(rms(b[-240:]) / o["pk"], 2)
        t = tail(a, 16000, .16 if len(text.split()) < 4 else .3); o["tail"] = round(t, 2) if t else 0
        o["w1"] = self.hear(self.ws, a); o["s1"] = round(self.same(o["w1"], text), 3); o["gop"], o["n"] = self.gop(a, text)
        if t and self.gop(a[:int(t * 16000)], text)[0] > o["gop"] + .05: o["tail"] = 0      # «кусок после паузы» — часть слова (поздний t в «Kleinstadt»), а не лишний звук
        if self.big and (o["s1"] < .97 or o["gop"] > 2.5):
            if not self.wb:
                from faster_whisper import WhisperModel
                self.wb = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=self.th)
            o["w2"] = self.hear(self.wb, a); o["s2"] = round(self.same(o["w2"], text), 3)
        return o

def listen(tl, i, n, out):
    L = json.load(open(f"{HERE}/best_map_{tl}.json"))[i::n]; lim = int(os.environ.get("LIMIT", "0")); L = L[:lim] if lim else L; os.makedirs(out, exist_ok=True); E = Ear(tl, int(os.environ.get("THREADS", "4"))); O = {}; t0 = time.time(); print(tl, i, "записей", len(L), flush=True)
    for z, (f, w) in enumerate(L):
        try: O[f] = {"t": w, **E.judge(E.load(f"{R}/words/audio/{tl}/{f}"), w)}
        except Exception as e: O[f] = {"t": w, "err": str(e)[:200]}
        if z % 100 == 99 or z == len(L) - 1: json.dump(O, open(f"{out}/listen_{tl}_{i}.json", "w"), ensure_ascii=False); print(tl, i, z + 1, round(time.time() - t0), "с; к большому Whisper", sum("s2" in x for x in O.values()), flush=True)

def cost(o):
    if o.get("mute") or o.get("err"): return 99
    s1, s2 = o["s1"], o.get("s2", 1.0); r = o["rate"]
    return round((.5 + 4 * (1 - s2) if s2 < .97 else 0) + (.25 + 1.5 * (1 - s1) if s1 < .97 else 0) + .35 * max(0, min(o["gop"], 6)) + (.8 if o["tail"] else 0) + .25 * max(0, r - 7.5, 1.8 - r), 3)

def redo(kind, tl, i, n, out, cap=0):
    import numpy as np, scipy.signal as ss, soundfile as sf
    from build import FILTER
    L = json.load(open(f"{HERE}/best_queue_{tl}.json"))[i::n]; od = f"{out}/{kind}"; os.makedirs(od, exist_ok=True); jp = f"{out}/redo_{kind}_{tl}_{i}.json"; O = json.load(open(jp)) if os.path.exists(jp) else {}
    todo = [x for x in L if x[0] not in O]; print(kind, tl, i, "записей", len(L), "осталось", len(todo), flush=True)
    if not todo: return 0
    th = int(os.environ.get("THREADS", "4")); E = Ear(tl, th); t0 = time.time()
    if kind == "pocket":
        from build import engine; VO = {"de": {"f": ["alba", "estelle"], "m": ["juergen", "charles"]}, "en": {"f": ["eve", "mary"], "m": ["michael", "george"]}}[tl]
        def gen(t, sx, w):
            for v in VO[sx]:
                f = engine("pocket", v, "german_24l" if tl == "de" else "english")
                for k in range(6 if w else 4): yield v, *f(t + ("" if t[-1:] in ".!?" or k % 3 == 2 else "."))
    else:
        import torch; torch.set_num_threads(th)
        from qwen_tts import Qwen3TTSModel
        m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-Base", device_map="cpu", dtype=torch.float32); RF = f"{HERE}/g3_ref/v5/ref_{tl}_"; LG = {"de": "German", "en": "English"}[tl]
        PR = {v: m.create_voice_clone_prompt(ref_audio=f"{RF}{v}.wav", ref_text=open(f"{RF}{v}.txt").read().strip()) for v in {x[2] for x in todo[:cap or None]}}
        def gen(t, sx, w):
            t = t if t[-1:] in ".!?" else t + "."; k = 5 if w else 3
            ws, sr = m.generate_voice_clone(text=[t] * k, language=[LG] * k, voice_clone_prompt=PR[sx] * k, max_new_tokens=int(12.5 * (len(t) / 8 + 2)))
            for a in ws: yield "v5", a, sr
    for z, (f, text, sx) in enumerate(todo[:cap or None]):
        w = len(text.split()) < 4; C = []; say = tts_text(re.sub(r"\s*/\s*", ", ", re.sub(r"\s*\([^)]*\.\)", "", text)))
        try:
            for v, a, sr in gen(say, sx, w):
                a = np.asarray(a, np.float32).squeeze(); idx = np.where(np.abs(a) > .012)[0]
                if len(idx) < sr * .15: continue
                a = a[max(0, idx[0] - int(.04 * sr)):idx[-1] + int(.1 * sr)]; c = tail(a, sr, .16) if w else None
                if c: a = a[:int(c * sr)].copy(); q = int(.03 * sr); a[-q:] *= np.linspace(1, 0, q)
                x = ss.resample_poly(a, 16000, sr).astype(np.float32); E.big = False; o = E.judge(x, say); C.append([cost(o), v, a, sr, o])
                if kind == "pocket" and w and sum(y[0] < .12 for y in C) >= 3: break
        except Exception as e: print("ОШИБКА", f, text, e, flush=True)
        C.sort(key=lambda y: y[0]); K = []
        for y in C[:3]:      # трёх лучших слушает и большой Whisper — уже готовый mp3
            nm = f"{od}/{f.replace('/', '_')[:-4]}~{y[1]}{len(K)}.mp3"; sf.write("/tmp/_c.wav", y[2], y[3]); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_c.wav", "-af", FILTER, "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "128k", nm], check=True)
            E.big = True; a = E.load(nm); o = E.judge(a, say)
            if "s2" not in o:
                if not E.wb:
                    from faster_whisper import WhisperModel; E.wb = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=th)
                o["w2"] = E.hear(E.wb, a); o["s2"] = round(E.same(o["w2"], say), 3)
            K.append([cost(o), y[1], os.path.basename(nm), o])
        O[f] = {"t": text, "c": sorted(K, key=lambda y: y[0]), "n": len(C)}; json.dump(O, open(jp, "w"), ensure_ascii=False)
        if z % 5 == 4: print(kind, tl, i, z + 1, round(time.time() - t0), "с", flush=True)
    return 3 if cap and len(todo) > cap else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "map": mkmap()
    if a[0] == "redo": sys.exit(redo(a[1], a[2], int(a[3]), int(a[4]), a[5], int(a[6]) if len(a) > 6 else 0))
    if a[0] == "listen": listen(a[1], int(a[2]), int(a[3]), a[4])
