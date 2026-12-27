# Sprich-Stimme, Г3 — проба на слух: озвучить один набор (g3_set.json) разными открытыми моделями синтеза, на процессоре.
#   python3 tools/voice/g3_synth.py pocket  de OUT     → Pocket TTS (нынешний голос сайта: voices.json)
#   python3 tools/voice/g3_synth.py qwen_cv de OUT     → Qwen3-TTS 0.6B CustomVoice, готовые голоса (Apache 2.0)
#   python3 tools/voice/g3_synth.py qwen_cl de OUT     → Qwen3-TTS 0.6B Base, клон голоса по образцу (ref/)
#   python3 tools/voice/g3_synth.py cb      de OUT     → Chatterbox Multilingual (MIT), клон голоса по образцу (ref/)
#   python3 tools/voice/g3_synth.py pocket  de OUT --refs REFDIR   → ещё и образцы голоса сайта для клона (ref_<язык>_<f|m>.wav + .txt)
# Каждая модель — в своём окружении (разные версии transformers): pocket-tts / qwen-tts / chatterbox-tts, torch CPU.
# Образцы для клона (REFDIR): de m — Thorsten-Voice (TV-24kHz-Neutral, CC-BY 4.0), en f — LJSpeech (public domain),
#   de f и en m — нынешний голос сайта (Pocket TTS alba / michael), чтобы новый движок звучал знакомо.
#   python3 tools/voice/g3_synth.py qwen_cl de OUT --list LIST.json   → свой набор: [[id, текст, f|m], …] вместо g3_set.json (замер скорости, Г3+)
# Хвост (лишний звук после паузы, Г2): у клона Qwen3 и готовых голосов — новая попытка (до TRIES, по умолчанию 3), иначе обрезка с затуханием 30 мс.
#   Только для отдельных слов (≤ 2 слов): во фразе звук после паузы — это следующее предложение (23.12: «Gern geschehen. Gute Reise!» обрезалось до «Gern geschehen»).
# Вопрос «да / нет» (needs_rise): дубль без подъёма голоса в конце (< 2 полутонов, final_rise) получает штраф 0,10 — выбирается дубль с подъёмом.
# Лучший из дублей (TAKES=N, 23.12): каждую запись озвучить до N раз и оставить ту, что распознаватель звуков (Г2) слышит ближе всего
#   к нашей транскрипции (слова — words/data/ipa, фразы — espeak-ng); идеальный дубль — сразу дальше. В meta — per каждого дубля.
# Выход: OUT/<модель>/<id>.wav (24 кГц моно) + OUT/<модель>/meta_<язык>.json (id, текст, голос, секунды синтеза, длина звука).
import json, os, sys, time
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
SET = json.load(open(os.path.join(HERE, "g3_set.json")))
VOICES = json.load(open(os.path.join(HERE, "voices.json")))
THREADS = int(os.environ.get("THREADS", "2"))
REF_TEXT = {"de": "Guten Tag! Heute erkläre ich Ihnen, wie Sie mit dem Bus vom Bahnhof bis zur Universität fahren.",
            "en": "Good afternoon! Today I will explain how you can take the bus from the station to the university."}
QWEN_LANG = {"de": "German", "en": "English"}
DOT = set(os.environ.get("DOT", "cb").split(","))   # каким моделям давать отдельное слово с точкой в конце
QWEN_SPK = {"f": "serena", "m": "ryan"}          # готовые голоса CustomVoice (родной язык у них — английский/китайский)

def local(repo):
    """папка модели в кэше Hugging Face (без запросов к сайту: при частых запросах он отвечает 429), иначе — имя на сайте."""
    try:
        from huggingface_hub import snapshot_download
        return snapshot_download(repo, local_files_only=True)
    except Exception:
        return repo

def qcap(t):
    """предел длины для Qwen3-TTS (12,5 шага в секунду): ≈ 8 букв в секунду + 2 с. По умолчанию 2048 шагов — при «зацикливании»
    модель говорит до 160 с и съедает всю память (так падала проба 23.12)."""
    return int(12.5 * (len(t) / 8 + 2))

def items(tl):
    s = SET[tl]; out = []
    for i, w in enumerate(s["words"], 1): out.append((f"{tl}_w{i:02d}", w, "f" if i % 2 else "m"))
    for i, (lv, t) in enumerate(s["phrases"], 1): out.append((f"{tl}_p{i}", t, "f" if i % 2 else "m"))
    for i, (v, t) in enumerate(s["dialog"], 1): out.append((f"{tl}_d{i}", t, v))
    return out

def norm(a):
    a = np.asarray(a, np.float32).squeeze()
    m = float(np.abs(a).max() or 1); return a / m * 0.89 if m > 0.89 else a

WQ = {"de": r"^(?:(?:aus|um|mit|in|von|für|bei|nach|auf|an|zu|seit|bis|über|ab|unter|vor|gegen|durch) )?(wer|wen|wem|wessen|was|wo|wohin|woher|wann|warum|wieso|weshalb|wie|welch\w*|womit|wofür|wozu|wovon|wovor|wobei|wonach|wodurch|wogegen|woran|worauf|woraus|worin|worüber|worum|worunter)\b",
      "en": r"^(?:(?:at|in|on|from|for|to|with|by|about|since) )?(who|whom|whose|what|where|when|why|how|which)\b"}
V1 = {"de": r"^\w+ (ich|du|er|sie|es|wir|ihr|man)\b", "en": r"^\w+ (i|you|he|she|it|we|they)\b"}      # «Weißt du, wo …?» — вопрос «да / нет»
LEAD = {"de": r"^(und|aber|also|ah|oh|na|ach|ja|okay|sag mal|oder) ", "en": r"^(and|but|so|oh|well|okay|or) "}

ALT = {"de": r"\boder\b", "en": r"\bor\b"}
EMB = {"de": r"^(weißt du|wissen sie|weißt du noch|kannst du mir sagen|können sie mir sagen|könnten sie mir sagen|hast du eine ahnung|haben sie eine ahnung)\b[^?]*,\s*(wer|wen|wem|was|wo|wohin|woher|wann|warum|wie|welch\w*|ob|womit|wofür|worauf|worüber)\b",
       "en": r"^(do you know|could you tell me|can you tell me|would you tell me|have you any idea|do you have any idea|any idea)\b[^?]*\b(who|whom|whose|what|where|when|why|how|which|whether|if)\b"}

def needs_rise(tl, text):
    """вопрос «да / нет» — в конце голос должен подниматься. Вопрос с вопросительным словом — нет, даже если слово не первое:
    «Entschuldigung, wie spät ist es?», «Lea fragt: „Wie heißt du?“», «Aus welchem Land …?» (23.12 вечером; раньше они считались «да / нет»)."""
    import re
    q = re.split(r"(?<=[.!?])[„“\"‚‘']*\s+", text.strip())[-1].strip("„“”\"‚‘»« ")
    if not q.endswith("?") or re.search(r", (oder|nicht|ja|right)\?$", q.lower()): return False
    head = re.split(r":\s*", q.lower())[0] if ":" in q else ""
    q = re.split(r":\s*", q)[-1].strip("„“”\"‚‘»« ").lower().replace("’", "'")
    if os.environ.get("RISE_OLD") != "1":
        # 24.12 (запуск 09:20): вопрос-выбор («Groß oder klein?», «Is it B or P?») — по правилам языка голос в конце ПАДАЕТ (подъём — на первом варианте);
        # косвенный вопрос («Wissen Sie, wann der Zug abfährt?», «Could you tell me which …?») — допустимы оба хода. Штраф за «нет подъёма» им не нужен.
        # Тексты тем: DE 4 + 14 из 117 вопросов «да / нет», EN 10 + 0 из 144. RISE_OLD=1 — прежнее правило (для сравнения).
        if re.search(ALT[tl], q): return False
        if re.match(EMB[tl], q): return False
        if head and re.match(WQ[tl], head.strip("„“”\"‚‘»« ")): return False      # «Was ist das: Glück oder …?»
    parts = [x.strip() for x in re.split(r"[,–—…]\s*", q) if x.strip()]
    for i, c in enumerate(parts):
        while re.match(LEAD[tl], c): c = re.sub(LEAD[tl], "", c, count=1)
        if re.match(WQ[tl], c): return False      # вопросительное слово в начале (после обращения, «Entschuldigung», «und»)
        if re.match(V1[tl], c) or len(c.split()) > 3: return True       # глагол на первом месте или длинная часть — дальше не смотрим
    return True

ANY = {"de": r"\b(irgendwelche\w*|irgendein\w*|jemand)\b", "en": r"\b(any|anyone|anybody|anything)\b"}
def alt_say(tl, say):
    """27.12: вопрос-выбор («Groß oder klein?», «Is it a fruit or a vegetable?») — в синтез с точкой вместо «?», EN ещё и с запятой перед or:
    иначе v5 в конце поднимает голос, как в «да / нет» (падение у выбранного дубля DE 9 → 14 из 15, EN 6 → 14 из 15; g3_aq_271226.json). ALTDOT=0 — выключить."""
    import re
    if os.environ.get("ALTDOT", "1") == "0" or not say.rstrip().endswith("?"): return say
    parts = re.split(r"(?<=[.!?])(\s+)", say.rstrip()); q = parts[-1]; ql = q.lower().strip("„“”\"‚‘»« ")
    if not re.search(ALT[tl], ql) or re.match(r"^(oder|or)\b", ql) or re.search(r",\s*(oder|or)\s*\?$", ql) or re.match(EMB[tl], ql) or re.search(ANY[tl], ql): return say
    if tl == "en" and len(re.findall(r" or ", q)) == 1: q = re.sub(r"(?<![,;:—–]) or ", ", or ", q)
    parts[-1] = q.rstrip()[:-1] + "."; return "".join(parts)

def final_rise(a, sr):
    """подъём высоты в конце, полутоны: медиана последних 12 звонких кадров (0,12 с) против медианы записи без последних 0,25 с (Praat).
    Прежняя мера (p90 последних 25 кадров) «слышала» подъём ≥ 2 пт у 31 из 109 утверждений, эта — у 10 (тема 1, 23.12)."""
    import parselmouth
    from scipy.signal import resample_poly
    x = resample_poly(np.asarray(a, np.float64), 16000, sr) if sr != 16000 else np.asarray(a, np.float64)
    f0 = parselmouth.Sound(x, sampling_frequency=16000).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array["frequency"]
    v = np.where(f0 > 0)[0]
    if len(v) < 30: return 0.0
    return float(12 * np.log2(np.median(f0[v[-12:]]) / np.median(f0[v[:-25]])))

class Verifier:
    """распознаватель звуков Г2 (g2_check.Rec) + эталон: слово — наша транскрипция (words/data/ipa), фраза — espeak-ng."""
    def __init__(self, tl):
        sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
        import g2_check, g2_phrase_tails
        self.g, self.p, self.tl = g2_check, g2_phrase_tails, tl
        self.rec = g2_check.Rec(None, THREADS); self.db = g2_check.ipa_db(tl)
        # 24.12: второй судья (JUDGE2=whisper): дубль выбирается и по Whisper small — слово узнано точно (иначе +0,25), фраза — +0,5 × WER.
        # Проба 23.12: при выборе по одному распознавателю звуков между двумя прогонами 8 из 79 слов «починились» и 7 «сломались» (по Whisper).
        # Оценивать такие дубли — другим распознавателем (Whisper large-v3-turbo), не тем, что выбирал.
        self.wh = None; self.last_ok = None
        # 24.12 (запуск 03:20): JUDGE2=phrases — судья только у фраз (> 2 слов): в теме 1 EN клон v4 говорил «I'm tired» вместо «I am tired» (A1!) и путал имена (Amir → Emir);
        #   распознаватель звуков штрафует пропуск одного звука слабо (PER +0,06), Whisper — за целое слово. У слов судья в EN вредил (24.12, turbo 71 против 75 из 80).
        #   JUDGE2=words — судья только у слов (≤ 2 слов; боевая озвучка DE «судья + точка», 24.12).
        self.j_words = os.environ.get("JUDGE2") in ("whisper", "words"); self.j_phr = os.environ.get("JUDGE2") in ("whisper", "phrases")
        if os.environ.get("JUDGE2") in ("whisper", "phrases", "words"):
            from faster_whisper import WhisperModel
            self.wh = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=THREADS)
    def judge2(self, text, x16):
        import re
        nm = lambda s: re.sub(r"[^\wäöüß' ]", " ", s.lower()).split()
        # 24.12 (запуск 06:20): JUDGE_NAMES=1 — подсказка имён героев (g3_names.json), которые есть в тексте: turbo и small слышат «Amir» в немецком как «am Mir» / «an mir»,
        #   и судья не отличает верный дубль от неверного. Подсказка — только в судье; оценка (g3_whisper_check.py) — без подсказки.
        hw = None
        if os.environ.get("JUDGE_NAMES") == "1":
            if not hasattr(self, "names"): self.names = json.load(open(os.path.join(HERE, "g3_names.json")))
            hw = " ".join(n for n in self.names if re.search(r"\b" + re.escape(n) + r"\b", text)) or None
        segs, _ = self.wh.transcribe(x16, language=self.tl, beam_size=5, without_timestamps=True, vad_filter=False, hotwords=hw)
        h, r = nm(" ".join(sg.text for sg in segs)), nm(text)
        if len(r) <= 2: self.last_ok = h == r; return 0.0 if self.last_ok else 0.25
        d = list(range(len(h) + 1))
        for i in range(1, len(r) + 1):
            q, d[0] = d[0], i
            for j in range(1, len(h) + 1): q, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, q + (r[i - 1] != h[j - 1]))
        w = d[len(h)] / max(1, len(r)); self.last_ok = w == 0; return 0.5 * w
    def per(self, text, a, sr):
        from scipy.signal import resample_poly
        x = resample_poly(np.asarray(a, np.float32), 16000, sr).astype(np.float32) if sr != 16000 else np.asarray(a, np.float32)
        heard = self.rec.phones(np.concatenate([x, np.zeros(4800, np.float32)]))
        if len(text.split()) <= 2:
            v = self.db.get(text) or self.db.get(text.lower())
            ipas = ([str(z) for z in v] if isinstance(v, list) else [str(v)]) if v else [self.p.ref_ipa(self.tl, text).replace(" ", "")]
            return self.g.score(self.tl, ipas, heard)[0][0] + (self.judge2(text, x) if self.wh and self.j_words else 0.0)
        r = self.p.seq(self.tl, self.p.ref_ipa(self.tl, text)); h = self.p.seq(self.tl, heard.replace(" ", ""))
        per = self.g.lev(r, h) / max(1, len(r))
        if needs_rise(self.tl, text):          # 23.12: вопрос «да / нет» без подъёма в конце — штраф (как 0,10 PER), дубль с подъёмом лучше
            self.last_rise = final_rise(a, sr)
            if self.last_rise < 2.0: per += 0.10
        if self.wh and self.j_phr: per += self.judge2(text, x)
        return per

BATCH = os.environ.get("BATCH") == "1"

def hint(tl, say):
    """24.12 (чат): подсказка написания для синтеза (g3_hint.json): «siezen» модель читает с коротким i («sitzen» — слышат 3 распознавателя из 3), «siehzen» — с долгим. Проверка — по настоящему тексту."""
    import re
    H = json.load(open(os.path.join(HERE, "g3_hint.json"))).get(tl, {})
    for w, h in H.items(): say = re.sub(r"(?<!\w)" + re.escape(w) + r"(?!\w)", h, say)
    return say

FULL = r"\b(I|[Yy]ou|[Hh]e|[Ss]he|[Ii]t|[Ww]e|[Tt]hey|[Hh]ere|[Tt]here|[Tt]hat|[Ww]hat|[Ww]ho|[Ww]here) (am|is|are|have|has|will|would)\b"
def full(say):
    """24.12 (чат): «I am tired» модель сливает в «I'm tired» во всех 8 дублях из 8 (для A1 это ошибка); с заглавным глаголом («I AM tired») — полностью в 4 из 4. Запасной ход: только если судья не услышал полной формы ни в одном дубле."""
    import re
    return re.sub(FULL, lambda m: m.group(1) + " " + m.group(2).upper(), say)

def guard(a, sr, tl, v):
    """24.12 (чат): VOICE=1 — штраф дублю, который по высоте звучит «другим человеком» (g3_guard.py): распознаватели этого не видят (тема 1 EN: мужчина 98 Гц → 241 Гц через реплику)."""
    if os.environ.get("VOICE") != "1": return 0.0
    from g3_guard import voice_pen
    return voice_pen(a, sr, tl, v)

def take_batch(f, ver, tl, text, say, v, takes, extra, tries):
    """24.12 (запуск 09:20): все дубли записи одной пачкой (BATCH=1) — быстрее, чем по очереди, на 17–24 % на запись при большем числе дублей (проба 24.12, Actions 51536904816); turbo 81 против 80 из 90 слов.
    Слова: дубли с хвостом — повтор пачкой (до TRIES раз), оставшиеся хвосты обрезаются. Вопрос «да / нет» без подъёма — ещё EXTRA_Q дублей пачкой.
    Выбор — как раньше: наименьший PER (+ штраф за вопрос без подъёма, + судья Whisper)."""
    word = len(text.split()) <= 2
    nt = int(os.environ.get("TAKES_W", takes)) if word else takes
    asks = len(text.split()) > 2 and needs_rise(tl, text)
    def gen(n):
        ws, sr = f.batch(say, v, n); out = []; cs_ = getattr(f, "codes", None)
        for i_, w in enumerate(ws):
            a = norm(w); n_try, cut = 1, None
            if not word and cs_ and len(cs_) == len(ws): take_batch.codes.append((a, cs_[i_]))      # сам массив записи — ключ (сравнение через is)
            out.append([a, sr, n_try, cut])
        if tries > 1 and word:
            for rnd in range(2, tries + 1):
                bad = [o for o in out if tail16(o[0], o[1])]
                if not bad: break
                ws2, _ = f.batch(say, v, len(bad))
                for o, w in zip(bad, ws2): o[0] = norm(w); o[2] = rnd
            for o in out:
                tl_ = tail16(o[0], o[1])
                if tl_:
                    from lex import cut_tail
                    o[0] = cut_tail(o[0], o[1], tl_); o[3] = tl_[0]
        return out
    take_batch.codes = []; cands = gen(nt); pers, rises, best, allc, oks = [], [], None, [], []
    def score(cs):
        nonlocal best
        for a, sr, n_try, cut in cs:
            per = ver.per(text, a, sr) + guard(a, sr, tl, v); pers.append(round(per, 3)); allc.append((per, a, sr, n_try, cut))
            if asks: rises.append(round(ver.last_rise, 1))
            oks.append(bool(ver.last_ok))
            if best is None or per < best[0] - 1e-9: best = (per, a, sr, n_try, cut)
    score(cands)
    if tl == "en" and not word and ver.wh and ver.j_phr and not any(oks) and full(say) != say:
        say = full(say); best = None; score(gen(max(4, nt // 2)))
    if asks and extra and max(rises) < 2.0: score(gen(extra))
    # 24.12 (запуск 12:20): TIE=1 — у фраз при равном PER (≤ лучший + 0,01; так у ≈ 40 % фраз с дублями) брать дубль, чей размах мелодики ближе к дикторам (TIE_RNG, по умолчанию 10,5 пт),
    #   а не первый попавшийся: проверка, не выбирает ли отбор «ровные», безжизненные дубли.
    if os.environ.get("TIE") == "1" and not word:
        tied = [c for c in allc if c[0] <= best[0] + 0.01]
        if len(tied) > 1:
            tgt = float(os.environ.get("TIE_RNG", "10.5")); rs = [melody_range(c[1], c[2]) for c in tied]
            k = min(range(len(tied)), key=lambda i: abs(rs[i] - tgt) if rs[i] == rs[i] else 99)
            best = tied[k]; take_batch.last_rngs = [round(r, 1) for r in rs]
    # 27.12 (вечер): HUMAN=1 — у фраз из дублей, которые судья Whisper услышал точно и у которых PER не хуже лучшего + 0,10, брать тот, что ближе к живым чтецам
    #   (мягкий конец фразы, мелодика без перебора, ритм — g3_hsel.pick, нормы g3_human_norms.json). Нужен JUDGE2=phrases (Whisper судьи).
    if os.environ.get("HUMAN") == "1" and not word and ver.wh is not None:
        ok = [c for c, o in zip(allc, oks) if o and c[0] <= best[0] + 0.10]
        if len(ok) > 1:
            from g3_hsel import pick
            best = ok[pick([(c[1], c[2]) for c in ok], tl, text, ver.wh)]
    take_batch.last_all = allc
    return (*best, pers, rises)

def melody_range(a, sr):
    """Размах мелодики записи (полутоны, p90−p10 высоты по звонким кадрам), как rng в g3_prosody."""
    import parselmouth
    p = parselmouth.Sound(np.asarray(a, dtype="float64"), sampling_frequency=sr).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array["frequency"]
    p = p[p > 0]
    return float(np.percentile(12 * np.log2(p / 100.0), 90) - np.percentile(12 * np.log2(p / 100.0), 10)) if len(p) > 10 else float("nan")

def phrase_tail(a, sr, ver):
    """вдох или щелчок после паузы в конце ФРАЗЫ: отрезать, только если распознаватель без него слышит ровно те же звуки (23.12, тема 1: 2 из 98 фраз).
    По громкости нельзя — так терялось «Bitte!» в «Tee? Bitte!»."""
    t = tail16(a, sr)
    if not t: return a, None
    from scipy.signal import resample_poly
    x = resample_poly(np.asarray(a, np.float32), 16000, sr).astype(np.float32) if sr != 16000 else np.asarray(a, np.float32)
    z = np.zeros(4800, np.float32); ph = lambda y: ver.rec.phones(np.concatenate([y, z]))
    if ph(x) != ph(x[:int(t[0] * 16000)]): return a, None
    from lex import cut_tail
    return cut_tail(a, sr, t), t[0]

def tail16(a, sr):
    """хвост по tail() из lex.py (на 16 кГц)."""
    sys.path.insert(0, HERE)
    from lex import tail
    if sr != 16000:
        from scipy.signal import resample_poly
        a = resample_poly(np.asarray(a, np.float32), 16000, sr)
    return tail(a)

def engine(kind, tl, refs):
    import torch; torch.set_num_threads(THREADS)
    if kind == "pocket":
        from pocket_tts import TTSModel
        lang = VOICES[tl]["f"][2]; m = TTSModel.load_model(language=lang)
        st = {v: m.get_state_for_audio_prompt(VOICES[tl][v][1]) for v in ("f", "m")}
        return lambda t, v: (m.generate_audio(st[v], t, max_tokens=400).float().numpy(), m.sample_rate), m
    if kind == "qwen_cv":
        from qwen_tts import Qwen3TTSModel
        m = Qwen3TTSModel.from_pretrained(local("Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice"), device_map="cpu", dtype=torch.float32)
        def f(t, v):
            w, sr = m.generate_custom_voice(text=t, speaker=QWEN_SPK[v], language=QWEN_LANG[tl], max_new_tokens=qcap(t)); return w[0], sr
        return f, m
    if kind == "qwen_cl":
        from qwen_tts import Qwen3TTSModel
        m = Qwen3TTSModel.from_pretrained(local(os.environ.get("QWEN_BASE", "Qwen/Qwen3-TTS-12Hz-0.6B-Base")), device_map="cpu", dtype=torch.float32)   # 23.12: QWEN_BASE — проба 1.7B Base (Apache 2.0, карточка сверена)
        if os.environ.get("LORA"): __import__("g3_ft").merge(m, os.environ["LORA"])      # 27.12 (Г4): наша надстройка поверх Qwen3-TTS
        pr = {v: m.create_voice_clone_prompt(ref_audio=os.path.join(refs, f"ref_{tl}_{v}.wav"),
                                             ref_text=open(os.path.join(refs, f"ref_{tl}_{v}.txt")).read().strip()) for v in ("f", "m")}
        last = {}; gen0 = m.model.generate      # 27.12 (Г4): исходные коды звука каждого дубля — для дообучения (перекодирование готовой записи совпадает лишь на 42–55 %)
        def gen1(*a_, **k_): r_ = gen0(*a_, **k_); last["c"] = [c.cpu().numpy().astype("int16") for c in r_[0]]; return r_
        m.model.generate = gen1
        cur = {}      # 26.12 (вечер): CTX=1 — образец на одну запись (контекст диалога), см. ctx_prompt
        P = lambda v: cur.get(v) or pr[v]
        def f(t, v):
            w, sr = m.generate_voice_clone(text=t, language=QWEN_LANG[tl], voice_clone_prompt=P(v), max_new_tokens=qcap(t)); return w[0], sr
        def batch(t, v, n):      # 24.12 (запуск 09:20): n дублей одной пачкой — на 17–24 % быстрее на запись (Actions 51536904816)
            w, sr = m.generate_voice_clone(text=[t] * n, language=[QWEN_LANG[tl]] * n, voice_clone_prompt=P(v) * n, max_new_tokens=qcap(t)); f.codes = last.get("c"); return list(w), sr
        def ctx_prompt(v, ctx, cdir, ver=None):
            """26.12 (вечер, живость): реплика в диалоге отдельно от предыдущей звучит «сама по себе». CTX=1: предыдущая реплика собеседника озвучивается ТЕМ ЖЕ голосом
            (образец v5 → 2 дубля, лучший по распознавателю) и приклеивается к образцу: ref = образец + 0,35 с тишины + реплика, ref_text = текст образца + реплика.
            Модель продолжает «после вопроса» — ответ строится как ответ. Голос — тот же (образец остаётся в начале). Без контекста — cur пуст, обычный образец."""
            cur.clear()
            if not ctx: return None
            import hashlib
            os.makedirs(cdir, exist_ok=True)
            p = os.path.join(cdir, f"{v}_{hashlib.sha1(ctx.encode()).hexdigest()[:10]}.wav")
            from build import tts_text
            say = hint(tl, tts_text(ctx))
            if not os.path.exists(p):
                ws, sr = m.generate_voice_clone(text=[say] * 2, language=[QWEN_LANG[tl]] * 2, voice_clone_prompt=pr[v] * 2, max_new_tokens=qcap(say))
                cs = [norm(w) for w in ws]
                k = min(range(len(cs)), key=lambda i: ver.per(ctx, cs[i], sr)) if ver else 0
                ra, rsr = sf.read(os.path.join(refs, f"ref_{tl}_{v}.wav"), dtype="float32")
                if ra.ndim > 1: ra = ra.mean(1)
                if rsr != sr:
                    from scipy.signal import resample_poly
                    ra = resample_poly(ra, sr, rsr).astype(np.float32)
                sf.write(p, np.concatenate([norm(ra), np.zeros(int(0.35 * sr), np.float32), cs[k]]), sr)
            rt = open(os.path.join(refs, f"ref_{tl}_{v}.txt")).read().strip()
            cur[v] = m.create_voice_clone_prompt(ref_audio=p, ref_text=rt + " " + say)
            return p
        f.batch = batch; f.ctx_prompt = ctx_prompt
        return f, m
    if kind == "cb":
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        conds = {}
        for v in ("f", "m"):
            m.prepare_conditionals(os.path.join(refs, f"ref_{tl}_{v}.wav")); conds[v] = m.conds
        def f(t, v):
            m.conds = conds[v]; w = m.generate(t, language_id=tl); return w.squeeze().cpu().numpy(), m.sr
        return f, m
    raise SystemExit("модель: pocket | qwen_cv | qwen_cl | cb")

def main():
    kind, tl, out = sys.argv[1], sys.argv[2], sys.argv[3]
    refs = sys.argv[sys.argv.index("--refs") + 1] if "--refs" in sys.argv else os.path.join(out, "ref")
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    od = os.path.join(out, kind); os.makedirs(od, exist_ok=True)
    t0 = time.time(); f, _ = engine(kind, tl, refs); load = time.time() - t0
    if kind == "pocket" and "--refs" in sys.argv:          # образцы голоса сайта для клона (de f, en m)
        os.makedirs(refs, exist_ok=True)
        for v in ("f", "m"):
            p = os.path.join(refs, f"ref_{tl}_{v}.wav")
            if os.path.exists(p): continue
            a, sr = f(REF_TEXT[tl], v); sf.write(p, norm(a), sr); open(p[:-4] + ".txt", "w").write(REF_TEXT[tl])
    lst = json.load(open(sys.argv[sys.argv.index("--list") + 1])) if "--list" in sys.argv else None
    mp = os.path.join(od, f"meta_{tl}.json")
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    tries = int(os.environ.get("TRIES", "3")) if kind.startswith("qwen") else 1
    takes = int(os.environ.get("TAKES", "1")); extra = int(os.environ.get("EXTRA_Q", "0")); ver = Verifier(tl) if takes > 1 else None
    for it in (lst or items(tl)):
        iid, text, v = it[:3]
        if only and iid not in only: continue
        p = os.path.join(od, iid + ".wav")
        if os.path.exists(p) and iid in meta: continue
        t1 = time.time()
        from build import tts_text      # как на сайте: без кавычек (на ‚…‘ модели обрываются), многоточие и тире — запятая
        say = tts_text(text); say = say + "." if kind in DOT and len(text.split()) == 1 and not say[-1:] in ".!?" else say      # отдельное слово с точкой: без неё Chatterbox «договаривает» чужие слова (23.12: по числу слов, а не по id — у слов набора id «_bw…»)
        say = hint(tl, alt_say(tl, say))
        if os.environ.get("CTX") == "1" and hasattr(f, "ctx_prompt"):
            f.ctx_prompt(v, it[4] if len(it) > 4 else None, os.path.join(od, "_ctx"), ver)
        if BATCH and hasattr(f, "batch") and ver:
            try:
                per, a, sr, n_try, cut, pers, rises = take_batch(f, ver, tl, text, say, v, takes, extra, tries)
                if len(text.split()) > 2: a, cut = phrase_tail(a, sr, ver)
            except Exception as e:
                print("ОШИБКА", iid, e, flush=True); meta[iid] = {"text": text, "voice": v, "error": str(e)[:300]}; continue
        else:
          try:
              best, pers, rises = None, [], []
              asks = bool(ver) and len(text.split()) > 2 and needs_rise(tl, text)
              word = len(text.split()) <= 2
              nt = int(os.environ.get("TAKES_W", takes)) if word else takes      # 24.12: TAKES_W — дублей у слов (jdot: 5), у фраз — TAKES
              for take in range(nt + (extra if asks else 0)):
                  if take >= nt and max(rises) >= 2.0: break      # запасные дубли (EXTRA_Q, по умолчанию 0): проба 23.12 — 3 лишних дубля не спасли ни один из 4 упрямых вопросов
                  n_try, cut = 0, None
                  word = len(text.split()) <= 2
                  for n_try in range(1, tries + 1):
                      a, sr = f(say, v); a = norm(a)
                      tl_ = tail16(a, sr) if tries > 1 and word else None
                      if not tl_: break
                  if tl_:
                      from lex import cut_tail
                      a = cut_tail(a, sr, tl_); cut = tl_[0]
                  per = ver.per(text, a, sr) + guard(a, sr, tl, v) if ver else 0.0; pers.append(round(per, 3))
                  if ver and not word and needs_rise(tl, text): rises.append(round(ver.last_rise, 1))      # подъём в конце каждого дубля
                  if best is None or per < best[0] - 1e-9: best = (per, a, sr, n_try, cut)
                  if per <= (0.0 if word else 0.02): break      # при штрафе за вопрос без подъёма per ≥ 0,10 — дубли продолжаются
              per, a, sr, n_try, cut = best
              if ver and len(text.split()) > 2: a, cut = phrase_tail(a, sr, ver)
          except Exception as e:
              print("ОШИБКА", iid, e, flush=True); meta[iid] = {"text": text, "voice": v, "error": str(e)[:300]}; continue
        sf.write(p, a, sr)
        # 24.12 (чат, 14:50): ALLTAKES=1 — сохранить и все дубли (OUT/<модель>_all/<id>__<n>.wav): трудные слова потом выбирает «комиссия» нескольких независимых распознавателей (g3_jury.py)
        if os.environ.get("ALLTAKES") == "1" and getattr(take_batch, "last_all", None):
            os.makedirs(od + "_all", exist_ok=True)
            for n_, c_ in enumerate(take_batch.last_all):
                sf.write(os.path.join(od + "_all", f"{iid}__{n_}.wav"), c_[1], c_[2])
                for a_, k_ in take_batch.codes:
                    if a_ is c_[1]: np.save(os.path.join(od + "_all", f"{iid}__{n_}.npy"), k_)      # коды звука (кадры × 16) — g3_ft.py
            take_batch.last_all = None
        meta[iid] = {"text": text, "said": say, "voice": v, "synth_s": round(time.time() - t1, 1), "audio_s": round(len(a) / sr, 2), "tries": n_try}
        if cut is not None: meta[iid]["cut"] = cut
        if ver: meta[iid].update({"per": round(per, 3), "takes": pers})
        if ver and ver.wh: meta[iid]["judge_ok"] = ver.last_ok      # 24.12: последний проверенный дубль (не обязательно выбранный) — только для отладки
        if rises: meta[iid]["rises"] = rises
        if getattr(take_batch, "last_rngs", None): meta[iid]["tie_rngs"] = take_batch.last_rngs; take_batch.last_rngs = None
        print(iid, meta[iid], flush=True)
        json.dump(meta, open(mp, "w"), ensure_ascii=False, indent=0)
    meta["_load_s"] = round(load, 1); json.dump(meta, open(mp, "w"), ensure_ascii=False, indent=0)

if __name__ == "__main__":
    main()
