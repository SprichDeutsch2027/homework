# Озвучка слов словаря Чтива (уровни A1–B2) нейросетевым женским голосом — для «Моих слов» (корзинка сайта) и Чтива.
#   python3 tools/voice/lex.py de 0 1            → все немецкие слова A1–B2 одним процессом
#   python3 tools/voice/lex.py de 3 16 A1,A2,B1  → часть 3 из 16 (так работает GitHub Actions: .github/workflows/voice-lex.yml)
#   python3 tools/voice/lex.py de list           → сколько слов осталось
#   REDO=tools/voice/g2_tails.json python3 tools/voice/lex.py de 0 16   → перезаписать слова из списка (только по решению преподавателя)
# Файл: words/audio/<язык>/lex/<cyrb53(ключ)>.mp3, ключ — как voKey() в words/voice.js (нижний регистр, без кавычек).
# Индекса нет: voice.js пробует файл и, если его нет, говорит голосом браузера. Слова, уже записанные в темах (index.json), пропускаем.
# Проверка: Whisper (faster-whisper base) слушает запись; не похоже на слово — до 3 попыток, берётся самая похожая.
# «Хвост» (Г2, 21.12): немецкая модель Pocket TTS иногда добавляет после слова, через паузу, короткий лишний звук («ма», «да»; было у 20 % слов).
#   tail() его находит; запись с хвостом — новая попытка; если хвост во всех трёх — он обрезается (затухание 30 мс).
# Нужны: pip install pocket-tts soundfile faster-whisper; ffmpeg.
import difflib, json, os, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "..", "words")
sys.path.insert(0, HERE)
LEVELS = ["A1", "A2", "B1", "B2"]
M32 = 0xFFFFFFFF

def imul(a, b): return ((a & M32) * (b & M32)) & M32

def cyrb53(s):          # точная копия voH() из words/voice.js (UTF-16, как charCodeAt)
    h1, h2 = 0xdeadbeef, 0x41c6ce57
    b = s.encode("utf-16-le")
    for c in (b[i] | b[i + 1] << 8 for i in range(0, len(b), 2)):
        h1 = imul(h1 ^ c, 2654435761); h2 = imul(h2 ^ c, 1597334677)
    h1 = imul(h1 ^ (h1 >> 16), 2246822507) ^ imul(h2 ^ (h2 >> 13), 3266489909)
    h2 = imul(h2 ^ (h2 >> 16), 2246822507) ^ imul(h1 ^ (h1 >> 13), 3266489909)
    n = 4294967296 * (2097151 & h2) + (h1 & M32)
    d = "0123456789abcdefghijklmnopqrstuvwxyz"; out = ""
    while True:
        n, r = divmod(n, 36); out = d[r] + out
        if not n: return out

def vkey(s):            # как voKey() в voice.js
    s = re.sub(r"<[^>]+>", "", str(s)); s = re.sub(r"[„“”\"«»]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()

def todo(tl, levels):
    redo = os.environ.get("REDO")     # REDO=tools/voice/g2_tails.json — перезаписать слова из списка (хвосты), даже если файл есть
    if redo:
        seen, items = set(), []
        for e in json.load(open(redo))[tl]:
            k = vkey(e["w"])
            if k not in seen: seen.add(k); items.append((k, e["w"]))
        return items
    d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
    have = json.load(open(os.path.join(W, "audio", tl, "index.json")))
    out = os.path.join(W, "audio", tl, "lex"); seen, items = set(), []
    for e in d["L"]:
        lem, lv = e[0], e[1]
        if lv not in levels or not (e[2] or e[3]): continue
        k = vkey(lem)
        if not k or k in seen or k in have or len(k) > 40 or len(k.split()) > 3 or re.search(r"[0-9]", k): continue
        seen.add(k)
        if os.path.exists(os.path.join(out, cyrb53(k) + ".mp3")): continue
        items.append((k, lem))
    return items

def tail(a, sr=16000, gap=0.2, rel_db=-30):
    """«хвост»: звук после паузы ≥ gap с в конце записи (лишний слог/шум синтеза). → (начало хвоста, с; длина хвоста, с) или None."""
    import numpy as np
    a = np.asarray(a, np.float32); hop = int(sr * 0.02)          # 20 мс
    e = np.array([np.sqrt((a[i:i + hop] ** 2).mean() + 1e-12) for i in range(0, len(a) - hop + 1, hop)])
    if not len(e): return None
    on = 20 * np.log10(e / e.max()) > rel_db
    seg, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            seg.append((i, j)); i = j
        else: i += 1
    if len(seg) < 2: return None
    (s0, e0), (s1, e1) = seg[-2], seg[-1]
    if (s1 - e0) * hop / sr >= gap and (e1 - s1) * hop / sr >= 0.04:
        return round(e0 * hop / sr + 0.02, 2), round((e1 - s1) * hop / sr, 2)
    return None

def cut_tail(audio, sr, t, fade=0.03):
    """обрезать запись по началу хвоста t[0] с затуханием fade с."""
    import numpy as np
    a = np.array(audio[:int(t[0] * sr)], np.float32); n = min(len(a), int(fade * sr))
    if n: a[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
    return a

def norm(s): return re.sub(r"[^a-zäöüß]", "", s.lower().replace("ß", "ss"))

def main():
    tl, a = sys.argv[1], sys.argv[2:]
    levels = (a[2] if len(a) > 2 else ",".join(LEVELS)).split(",")
    items = todo(tl, levels)
    if a and a[0] == "list": print(tl, len(items), "слов без записи"); return
    shard, n = int(a[0]), int(a[1]); items = items[shard::n]
    print(tl, "часть", shard, "из", n, ":", len(items), "слов", flush=True)
    if not items: return
    from build import engine, tts_text, FILTER, VOICES
    import soundfile as sf
    kind, voice, lang = VOICES[tl]["f"]; f = engine(kind, voice, lang); sr0 = f("ja" if tl == "de" else "yes")[1]
    try:
        from faster_whisper import WhisperModel
        th = int(os.environ.get("THREADS", "2"))
        wm = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=th)
        ws = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=th)   # base путает отдельные слова — переспрашиваем small
    except Exception as ex: print("без Whisper:", ex); wm = ws = None
    def heard(m, audio):
        import numpy as np, scipy.signal as ss
        a16 = ss.resample_poly(np.asarray(audio, np.float32), 16000, sr0) if sr0 != 16000 else audio
        segs, _ = m.transcribe(a16, language=tl, beam_size=1 if m is wm else 5, without_timestamps=True, vad_filter=False)
        return " ".join(x.text for x in segs)
    out = os.path.join(W, "audio", tl, "lex"); os.makedirs(out, exist_ok=True)
    import numpy as np, scipy.signal as ss
    t0, bad, tails, cut = time.time(), [], 0, 0
    for i, (k, lem) in enumerate(items):
        best = None
        for _ in range(3):
            audio, sr = f(tts_text(lem))
            dur = len(audio) / sr
            if dur < .25 or dur > 4 + len(lem) * .15: continue
            tl_ = tail(ss.resample_poly(np.asarray(audio, np.float32), 16000, sr) if sr != 16000 else audio)
            if tl_: tails += 1
            sim = 1.0
            if wm:
                sim = difflib.SequenceMatcher(None, norm(heard(wm, audio)), norm(lem)).ratio()
                if sim < .75: sim = max(sim, difflib.SequenceMatcher(None, norm(heard(ws, audio)), norm(lem)).ratio())
            q = (sim >= .75, tl_ is None, sim)                      # сначала узнаваемое слово, затем — без хвоста
            if not best or q > best[0]: best = (q, audio, sr, tl_)
            if sim >= .75 and tl_ is None: break
        if not best: bad.append(lem); continue
        if best[3]: best = (best[0], cut_tail(best[1], best[2], best[3]), best[2], None); cut += 1
        best = (best[0][2],) + best[1:]
        if best[0] < .5: bad.append(f"{lem} ({best[0]:.2f})")
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            sf.write(tmp.name, best[1], best[2])
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-af", FILTER, "-ac", "1", "-ar", "24000",
                            "-c:a", "libmp3lame", "-b:a", "128k", os.path.join(out, cyrb53(k) + ".mp3")], check=True)
        if (i + 1) % 50 == 0: print(tl, shard, i + 1, "/", len(items), round(time.time() - t0), "с", flush=True)
    print(tl, shard, "готово за", round(time.time() - t0), "с; сомнительные (Whisper не узнал):", len(bad), bad[:40],
          "; попыток с хвостом:", tails, ", обрезано:", cut, flush=True)

if __name__ == "__main__":
    main()
