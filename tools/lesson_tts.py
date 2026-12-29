#!/usr/bin/env python3
"""Озвучка коротких аудиоупражнений урока и домашнего теста (21.12.2026, просьба преподавателя: «🎧» в Частях 1–2 и в ДЗ).

Голоса — те же, что в тренажёре сайта: tools/voice/voices.json (сейчас Pocket TTS от Kyutai: немецкий german_24l —
alba (f) и juergen (m); английский — eve (f) и michael (m)). Обработка — как в tools/dtz/tts_dtz.py: тишина по краям
обрезается, громкость выравнивается, mp3 96 кбит/с (22.12: при 48 на «с», «ш», «ц» был слышен шум сжатия); тон и темп НЕ меняются (сдвиг тона звучит как робот).
Каждый кусок слушает Whisper (faster-whisper), непохожий дубль пишется заново (до 4 попыток), потом проверяется вся
запись: узнаваемость, темп, паузы, живость интонации; не прошедшая — пишется заново (до 3 раз), остаётся лучшая.

НОВЫЙ ГОЛОС (v5, принят преподавателем 24.12.2026) — с 25.12, 15:30 единственный (преподаватель: «чтоб не тратить кредиты на озвучку низкого качества»):
  этот скрипт сам НИЧЕГО НЕ ОЗВУЧИВАЕТ. За секунду он кладёт в audio/<id>.mp3 «заготовку» — тишину с текстом внутри; дальше всё как обычно (au_layer.py, build_test.py, публикация).
  После push в main GitHub (.github/workflows/lesson-voice.yml, без Claude и без кредитов) озвучивает её голосом v5, проверяет и ставит на место. Урок с 20 записями — ≈ 40 минут.
  Пока записи нет, страница читает текст голосом браузера (site.js). НЕ НУЖНО: ставить pocket-tts, torch, faster-whisper; запускать в фоне; ждать; проверять записи.
  --pocket — прежний способ (Pocket TTS здесь, в сессии), только по прямой просьбе преподавателя.

СВОЙ ДВИЖОК (будущее, Sprich-Stimme): в voices.json у языка и пола поменять ["pocket", голос, модель] на
["stimme", голос, модель] и положить tools/stimme_engine.py с функцией synth(text, voice, model, lang) -> (wave float32, sample_rate).
Движок и голос входят в хеш записи, поэтому после замены `lesson_tts.py … --out audio` сам переозвучит всё заново.

Вход — audio.json урока:
  {"lang": "de", "items": [{"id": "p1-1", "lines": [{"sp": "f", "t": "Wo ist die Umkleide?"}, {"sp": "m", "t": "Gleich links."}]}]}
  id — латиница, цифры, «-», «_» (по id плеер страницы находит запись: <span class="au" data-au="p1-1"></span>).
  sp — f или m (голос); "slow": true у пункта — пауза 0,6 с между предложениями (диктант).
  "you": true у реплики — караоке (23.12): сначала пауза на ответ ученика (длина реплики × 1,5 + 1 с), потом эта реплика звучит образцом.
      Время пауз — в <id>.cue.json, по нему au_layer.py показывает «🎤 Твоя реплика» с дорожкой.
  "long": true у пункта — связная запись 30–120 секунд (2.13): до 230 слов, без замечания о длине.

  python3 homework_site/tools/lesson_tts.py audio.json --lint        проверка текстов (без модели, секунды)
  python3 homework_site/tools/lesson_tts.py audio.json --out audio   → audio/<id>.mp3 (+ .hash, .qa.json); готовые не пересоздаются
  python3 homework_site/tools/lesson_tts.py audio.json --qa          проверка готовых записей
Только для --pocket: pip install --break-system-packages pocket-tts soundfile faster-whisper scipy (≈5 мин, один раз в сессии), ffmpeg.
Озвучка недоступна → выход с кодом 2; страница тогда читает текст голосом браузера (au_layer.py берёт текст из audio.json).
Лицензии: Pocket TTS — веса CC BY 4.0 (подпись есть на сайте)."""
import argparse, base64, difflib, hashlib, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "lesson-tts-2"
BITRATE = "128k"   # 29.12: было 96k (решение преподавателя: качество звука не экономить; сходство с исходником PESQ 4,53 → 4,63 из 4,64). 22.12: было 48k — запас голоса над шумом сжатия на 4–11 кГц ≈7 дБ, при 96k ≈19 дБ
TRIES, GOOD = 4, 0.86
ABBR = {"de": [(r"\bz\.\s?B\.", "zum Beispiel"), (r"\bca\.", "circa"), (r"\bNr\.", "Nummer"), (r"\bStr\.", "Straße"), (r"\bbzw\.", "beziehungsweise"),
               (r"€", " Euro"), (r"%", " Prozent"), (r"\bTel\.", "Telefon")],
        "en": [(r"\bMr\.", "Mister"), (r"\bMrs\.", "Missus"), (r"\bDr\.", "Doctor"), (r"\$\s?(\d+)", r"\1 dollars"), (r"%", " percent"), (r"&", " and ")]}
LETTERS = {"de": "äöüÄÖÜßéèàçñ", "en": "éè"}


def voices():
    return json.load(open(os.path.join(HERE, "voice", "voices.json"), encoding="utf-8"))


def tts_text(t, lang):
    for a, b in ABBR.get(lang, []): t = re.sub(a, b, t)
    t = re.sub(r"\s*(…|\.\.\.)\s*", ", ", t)
    t = re.sub(r"[„“”\"«»‚‘›‹]", "", t).replace("ı", "i")
    t = re.sub(r"\s+[–—]\s+", ", ", t)
    return re.sub(r"\s+", " ", re.sub(r",\s*([,.!?])", r"\1", t)).strip(" ,")


def sentences(t):
    return [s for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]


def lint(it, lang):
    E, W = [], []
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", it.get("id", "")): E.append(f"id «{it.get('id')}» — только латиница, цифры, - и _")
    if not it.get("lines"): E.append("нет lines")
    total = 0
    for ln in it.get("lines", []):
        t = ln.get("t", ""); q = f"«{t[:50]}…»" if len(t) > 50 else f"«{t}»"; total += len(t.split())
        if not t.strip(): E.append("пустая реплика"); continue
        if ln.get("sp", "f") not in ("f", "m", "f2", "m2"): E.append(f"голос {ln.get('sp')} — только f, m, f2 или m2: {q}")
        if re.search(r"\b\d{1,2}[:.]\d{2}\b", t): E.append(f"время цифрами — напиши словами: {q}")
        if lang == "de" and re.search(r"\b\d{1,2}\.\s+(?=[A-ZÄÖÜa-zäöü])", t): E.append(f"порядковое число цифрой — напиши словом: {q}")
        if re.search(r"www\.|https?:|@", t): E.append(f"адрес сайта или почты — скажи словами: {q}")
        if re.search(r"[()\[\]/§+=#*_<>]", t): E.append(f"скобки, косая черта или символ — перепиши словами: {q}")
        if re.search(r"\d", t): W.append(f"цифры — модель обычно читает верно, но проверь на слух (лучше словами): {q}")
        if re.search(r"[^\x00-\x7F" + LETTERS.get(lang, "") + r"„“”‚‘’–—…€%$]", t): W.append(f"буквы не из алфавита языка (имя?) — проверь на слух: {q}")
        for s in sentences(t):
            if len(s.split()) > 20: W.append(f"предложение длиннее 20 слов — для короткого аудирования лучше разделить: «{s[:50]}…»")
    if it.get("long"):
        if not 45 <= total <= 230: W.append(f"{total} слов — для длинной записи норма 60–110 (A1–A2) или 130–220 (B1 и выше)")
    elif total > 60 and not any(ln.get("you") for ln in it.get("lines", [])): W.append(f"{total} слов — для короткого упражнения длинно (норма: до 40 слов, 5–20 секунд)")
    return E, W


def item_hash(it, vo, lang):
    return hashlib.md5(json.dumps([VERSION, lang, it.get("lines"), it.get("slow", False), vo[lang]], ensure_ascii=False).encode()).hexdigest()[:12]


def text_tag(it, lang, mark="sdv"):
    """25.12: текст и голоса записи — внутри самого mp3 (поле «комментарий»). По нему GitHub Actions (lesson-voice.yml, tools/voice/lesson_v5.py) после публикации
    переозвучивает запись новым голосом преподавателя, где бы она ни лежала: часть урока, домашний тест, «Читай далі», «Розмова». Готовая помечена «sdv5»."""
    t = json.dumps({"l": lang, "i": {k: it[k] for k in ("id", "lines", "slow", "long") if it.get(k)}}, ensure_ascii=False, separators=(",", ":"))
    return ["-metadata", f"comment={mark}:" + base64.b64encode(t.encode()).decode()]


SILENT = "//NExAAAAANIAAAAAExBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExFMAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKYAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKwAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NExKwAAANIAAAAAFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NExKwAAANIAAAAAFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV"      # 0,25 с тишины


def draft(it, lang):
    """заготовка mp3: метка ID3 (TXXX «comment» = sdv0:<текст>) + тишина"""
    v = text_tag(it, lang, "sdv0")[1].split("=", 1)[1].encode(); f = b"\0comment\0" + v; f = b"TXXX" + len(f).to_bytes(4, "big") + b"\0\0" + f; n = len(f)
    return b"ID3\x03\0\0" + bytes([n >> 21 & 127, n >> 14 & 127, n >> 7 & 127, n & 127]) + f + base64.b64decode(SILENT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+"); ap.add_argument("--out", default="audio"); ap.add_argument("--only", default="")
    ap.add_argument("--lint", action="store_true"); ap.add_argument("--qa", action="store_true"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--pocket", action="store_true", help="озвучить здесь прежним голосом (Pocket TTS)")
    a = ap.parse_args()
    VO = voices(); only = {x.strip() for x in a.only.split(",") if x.strip()}
    todo, allit, nerr = [], [], 0
    for f in a.files:
        doc = json.load(open(f, encoding="utf-8")); lang = doc.get("lang", "de")
        if lang not in VO: sys.exit(f"{f}: язык «{lang}» — голосов нет в tools/voice/voices.json")
        for it in doc.get("items", []):
            if only and it.get("id") not in only: continue
            allit.append((it, lang))
            er, wa = lint(it, lang); nerr += len(er)
            for m in er: print(f"ОШИБКА {it.get('id')}: {m}")
            for m in wa: print(f"ВНИМАНИЕ {it.get('id')}: {m}")
            if er: continue
            h = item_hash(it, VO, lang); hp = os.path.join(a.out, it["id"] + ".hash")
            if os.path.exists(os.path.join(a.out, it["id"] + ".mp3")) and os.path.exists(hp) and open(hp).read().strip() == h: continue
            todo.append((it, lang, h))
    print(f"Проверка текстов: {len(allit)} записей, ошибок {nerr}")
    if a.lint: sys.exit(1 if nerr else 0)
    if nerr and not a.force: sys.exit("СТОП: исправь тексты (ОШИБКИ выше) и запусти снова")
    if not a.pocket:      # 25.12: только заготовки — озвучит GitHub
        os.makedirs(a.out, exist_ok=True); n = 0
        for it, lang in allit:
            if re.match(r"(read|talk)_", it["id"]): continue      # «Читай далі», «Розмова»: текст лежит рядом (read.json, talk.json), заготовка не нужна
            p = os.path.join(a.out, it["id"]); b = draft(it, lang)
            if os.path.exists(p + ".mp3") and b"sdv5:" in open(p + ".mp3", "rb").read(60000): continue
            for x in (".cue.json", ".qa.json"):
                if os.path.exists(p + x): os.remove(p + x)
            open(p + ".mp3", "wb").write(b); n += 1
        print(f"Готово: {len(allit)} записей озвучит GitHub новым голосом после публикации (сам, ≈2 минуты на запись). Здесь ждать, ставить пакеты и проверять нечего — продолжай урок."); return
    if a.qa: todo = []
    elif not todo: print("Все записи уже готовы."); return
    try:
        import numpy as np, soundfile as sf, torch
        torch.set_num_threads(int(os.environ.get("THREADS", "2")))
    except Exception as e:
        print(f"Озвучка недоступна ({type(e).__name__}: {str(e)[:160]}). Страница прочтёт тексты голосом браузера."); sys.exit(2)
    engines, states = {}, {}

    def engine(lang, sp):
        kind, voice, model = VO[lang][sp]
        key = (kind, voice, model)
        if key in states: return states[key]
        if kind == "pocket":
            from pocket_tts import TTSModel
            m = engines.get(("pocket", model)) or TTSModel.load_model(language=model); engines[("pocket", model)] = m
            st = m.get_state_for_audio_prompt(voice)
            fn = lambda t: (m.generate_audio(st, t, max_tokens=400).float().numpy().squeeze(), m.sample_rate)
        elif kind == "stimme":   # свой движок преподавателя (Sprich-Stimme), когда будет готов
            sys.path.insert(0, HERE); import stimme_engine
            fn = lambda t: stimme_engine.synth(t, voice, model, lang)
        else:
            raise SystemExit(f"движок «{kind}» неизвестен (pocket / stimme)")
        states[key] = fn; return fn

    try:
        engine(todo[0][1], "f") if todo else None
    except SystemExit: raise
    except Exception as e:
        print(f"Озвучка недоступна ({type(e).__name__}: {str(e)[:160]}). Страница прочтёт тексты голосом браузера."); sys.exit(2)
    try:
        from faster_whisper import WhisperModel
        from scipy.signal import resample_poly
        wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
    except Exception as e:
        wm = None; print(f"Проверка Whisper недоступна ({type(e).__name__}) — по одной попытке на кусок")
    norm = lambda x: re.sub(r"\s+", " ", re.sub(r"[^\wäöüß' ]", " ", x.lower())).strip()

    def hear(w, sr, lang):
        a16 = resample_poly(w, 16000, sr).astype(np.float32) if sr != 16000 else w
        segs = list(wm.transcribe(a16, language=lang, beam_size=5, condition_on_previous_text=False)[0])
        return " ".join(x.text for x in segs), (float(np.mean([x.avg_logprob for x in segs])) if segs else None)

    def trim(w, sr, thr=0.012):
        idx = np.where(np.abs(w) > thr)[0]
        if not len(idx): return w
        return w[max(idx[0] - int(0.03 * sr), 0):min(idx[-1] + int(0.08 * sr), len(w))]

    cache = {}; stats = {"retake": 0, "low": []}

    def say(text, sp, lang, gap):
        key = (text, sp, lang, gap)
        if key in cache: return cache[key]
        fn = engine(lang, sp); pieces = []; sr = None
        for c in sentences(tts_text(text, lang)) or [tts_text(text, lang)]:
            best, bs = None, -1.0
            for k in range(TRIES if wm else 1):
                w, sr = fn(c); w = trim(np.asarray(w, np.float32), sr)
                s = difflib.SequenceMatcher(None, norm(hear(w, sr, lang)[0]), norm(c), autojunk=False).ratio() if wm else 1.0
                if s > bs: best, bs = w, s
                if s >= GOOD: break
                stats["retake"] += 1
            if bs < GOOD: stats["low"].append((round(bs, 2), c[:70]))
            if pieces: pieces.append(np.zeros(int(gap * sr), np.float32))
            pieces.append(best)
        cache[key] = (np.concatenate(pieces), sr); return cache[key]

    def pitch_st(w, sr):
        fr, hop = int(0.04 * sr), int(0.01 * sr); lo, hi = int(sr / 400), int(sr / 70); f0 = []
        for i in range(0, len(w) - fr, hop):
            x = w[i:i + fr]
            if np.sqrt(np.mean(x * x)) < 0.02: continue
            x = x - x.mean(); ac = np.correlate(x, x, "full")[fr - 1:]
            if ac[0] <= 0: continue
            k = lo + int(np.argmax(ac[lo:hi]))
            if ac[k] / ac[0] > 0.45: f0.append(sr / k)
        if len(f0) < 20: return None
        st = 12 * np.log2(np.array(f0) / np.median(f0)); st = st[np.abs(st) < 12]
        return float(np.std(st)) if len(st) > 10 else None

    def qa(it, lang, w, sr, lw):
        text = " ".join(tts_text(ln.get("t", ""), lang) for ln in it["lines"])
        r = {"id": it["id"], "sek": round(len(w) / sr, 1)}
        if wm is not None:
            heard, lp = hear(w, sr, lang)
            r["whisper"] = round(difflib.SequenceMatcher(None, norm(heard), norm(text), autojunk=False).ratio(), 2)
            r["logprob"] = round(lp, 2) if lp is not None else None
        r["wpm"] = round(len(text.split()) / max(len(w) / sr, 1) * 60)
        voiced = np.abs(w) > 0.012; run = mx = 0
        for v in voiced[::int(sr * 0.01)]: run = 0 if v else run + 1; mx = max(mx, run)
        r["pause"] = round(mx * 0.01, 1)
        ps = [p for p in (pitch_st(x, sr) for x in lw) if p is not None]
        r["ton"] = round(float(np.median(ps)), 1) if ps else None
        bad = []
        if r.get("whisper") is not None and r["whisper"] < 0.85: bad.append(f"Whisper {r['whisper']}")
        lo = 70 if it.get("slow") else 95
        if any(ln.get("you") for ln in it["lines"]): lo = 25      # караоке: паузы на реплики ученика
        if not lo <= r["wpm"] <= 215 and len(text.split()) > 3: bad.append(f"темп {r['wpm']} слов/мин")   # плеер страницы для A1–A2 играет ×0,9 (тон сохраняется), 🐢 — ×0,75
        if r.get("logprob") is not None and r["logprob"] < -0.7: bad.append(f"Whisper неуверен ({r['logprob']})")
        if r["pause"] > (2.2 if it.get("slow") else 1.6) and not any(ln.get("you") for ln in it["lines"]): bad.append(f"пауза {r['pause']} с")
        if r["ton"] is not None and r["ton"] < 1.5: bad.append(f"ровный тон {r['ton']}")
        r["ok"] = not bad; r["why"] = ", ".join(bad); return r

    os.makedirs(a.out, exist_ok=True); report = []
    if a.qa:
        for it, lang in allit:
            mp = os.path.join(a.out, it["id"] + ".mp3")
            if not os.path.exists(mp): print(f"{it['id']}: записи нет"); continue
            with tempfile.TemporaryDirectory() as d:
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp, "-ac", "1", "-ar", "24000", f"{d}/x.wav"], check=True)
                w, sr = sf.read(f"{d}/x.wav", dtype="float32")
            report.append(qa(it, lang, w, sr, [w]))
    for i, (it, lang, h) in enumerate(todo, 1):
        best = None; gap = 0.6 if it.get("slow") or it.get("long") else 0.35
        for attempt in range(3):
            if attempt:
                for ln in it["lines"]: cache.pop((ln.get("t", ""), ln.get("sp", "f"), lang, gap), None)
            seg, prev, lw, sr, cue = [], None, [], 24000, []
            for ln in it["lines"]:
                sp = ln.get("sp", "f"); x, sr = say(ln.get("t", ""), sp, lang, gap)
                if prev is not None: seg.append(np.zeros(int((0.7 if sp != prev else 0.45) * sr), np.float32))
                if ln.get("you"):
                    t0 = sum(len(z) for z in seg) / sr; gp = round(len(x) / sr * 1.5 + 1.0, 2)
                    cue.append([round(t0 + 0.15, 2), round(t0 + 0.15 + gp, 2)]); seg.append(np.zeros(int(gp * sr), np.float32))
                seg.append(x); lw.append(x); prev = sp
            w = np.concatenate(seg); r = qa(it, lang, w, sr, lw); r["попытка"] = attempt + 1
            if best is None or (r["ok"], r.get("whisper") or 0) > (best[1]["ok"], best[1].get("whisper") or 0): best = (w, r, sr, cue)
            if r["ok"]: break
            print(f"  {it['id']}: не прошла проверку ({r['why']}) — пишу заново", flush=True)
        w, r, sr, cue = best; report.append(r)
        cp = os.path.join(a.out, it["id"] + ".cue.json")
        if cue: json.dump(cue, open(cp, "w"))
        elif os.path.exists(cp): os.remove(cp)
        json.dump(r, open(os.path.join(a.out, it["id"] + ".qa.json"), "w"), ensure_ascii=False)
        with tempfile.TemporaryDirectory() as d:
            sf.write(f"{d}/a.wav", w, sr)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/a.wav", "-af", "adelay=150,loudnorm=I=-18:TP=-2:LRA=11,apad=pad_dur=0.3",
                            "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", BITRATE, *text_tag(it, lang), os.path.join(a.out, it["id"] + ".mp3")], check=True)
        open(os.path.join(a.out, it["id"] + ".hash"), "w").write(h)
        print(f"[{i}/{len(todo)}] {it['id']}: {len(w) / sr:.1f} с", flush=True)
    if todo: print("Готово:", len(todo), "записей в", a.out, f"· перезаписано дублей кусков: {stats['retake']}")
    for sc, c in stats["low"]: print(f"  ВНИМАНИЕ: Whisper узнал кусок на {sc} — послушай или упрости текст: «{c}»")
    if report:
        print("\nПроверка записей (норма: Whisper ≥ 0,85 · уверенность ≥ −0,7 · темп 95–215 слов/мин (плеер A1–A2 — ×0,9) · пауза ≤ 1,6 с · тон ≥ 1,5 полутона):")
        print("id | сек | Whisper | уверенность | темп | пауза | тон | итог")
        for r in report:
            print(f"{r['id']} | {r['sek']} | {r.get('whisper', '—')} | {r.get('logprob', '—')} | {r['wpm']} | {r['pause']} | {r.get('ton') if r.get('ton') is not None else '—'} | "
                  + ("OK" if r["ok"] else "ПРОВЕРЬ: " + r["why"]))
        nb = sum(1 for r in report if not r["ok"])
        print(f"Итог: {len(report) - nb} из {len(report)} записей в норме" + (" — тексты «ПРОВЕРЬ» упрости и перезапусти" if nb else ""))


if __name__ == "__main__":
    main()
