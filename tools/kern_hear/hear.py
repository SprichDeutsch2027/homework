#!/usr/bin/env python3
"""Sprich-Kern · Слух — распознавание речи ученика на Mac преподавателя (15.12.2026, по просьбе преподавателя).

Только этот компьютер: слушает 127.0.0.1:9010. Звук сюда шлёт страница видеоурока преподавателя (hear.js в Sprich Meet):
фразы ученика (по паузам), 16 кГц моно, 16 бит. Распознаёт Whisper large-v3-turbo на Apple Silicon (mlx-whisper; без интернета,
бесплатно, звук никуда не уходит). Пишет дневник: data/ГГГГ-ММ-ДД/<ученик>.jsonl (текст, слова с уверенностью и временем,
паузы, «äh», что было на экране — упражнение, пункт, ключ) и клипы фраз (clips/…m4a) — для спорных моментов и будущего обучения «слуха».

  GET  /health                 → {v, engine, model, ready, today}
  POST /hear?…                 → распознать фразу (тело — PCM s16le 16 кГц; заголовок X-Kern — base64(JSON) контекста)
  POST /verdict                → {id, v, …} — как Sprich-Kern на странице оценил фразу (верно / не по ключу / свободная речь)
  GET  /kern                   → страница «Спорные моменты»: прослушать и вписать, что ученик сказал на самом деле
  GET  /stimme                 → v11: страница «Начитка» — голос преподавателя для своего голосового движка (Sprich-Stimme)
  GET  /stimme/state?l=de      → следующие фразы, сколько начитано; POST /stimme/rec?l=&id= (PCM s16le, X-SR) / /stimme/skip?l=&id=
  GET  /clip/<id>              → звук фразы;   GET /items?d=ГГГГ-ММ-ДД  → фразы дня;   POST /fix {id, actual|ok}
  GET  /facet?said=&key=       → v14: грань ошибки (предварительная, для вечернего разбора и подсказок)
  GET  /model                  → model/hear_model.json — что Sprich-Kern выучил (поправки «слуха», профили учеников)

Письмо с вечерним отчётом: файл reports/<день>/mail.json (пишет вечерний разбор) — этот сервер отправляет его через Code.gs (type kernmail, v25).

v7 (15.12, «слух учится сам, без ручных поправок»):
  • подсказка Whisper — слова урока (начальные формы из ctx.words, их шлёт hear.js), не ключ: лучше слышит слова темы и не «причёсывает» ошибки ученика;
  • ночной переслух (night_loop): когда Mac свободен ≥ 20 мин, фразы дня распознаются заново — моделью покрупнее (night_model), с подсказкой,
    с перебором температур; соседние обрывки одной фразы склеиваются; фраза на русском / украинском распознаётся как есть.
    Результат — data/<день>/<ученик>.night; kernlib.decide выбирает верный текст (урок / ночь / 📖 браузер) → train.py, digest.py, finetune.py;
  • дообучение (ft_loop): ночью (22–07; с v13 — 22–9), когда Mac свободен ≥ 60 мин и накопилось достаточно фраз, — tools/finetune.py (LoRA, MLX);
    новая модель принимается, только если на отложенных фразах ошибается реже (model/asr_active.json), урок начался — обучение останавливается;
  • клипы с надёжной меткой хранятся 180 дней (keep_train_days) — на них учится модель.

v8 (16.12, «чёрный ящик» урока — план «Sprich-Kern на уроках», этап 0; box.js в Sprich Meet у преподавателя):
  POST /journal {stu, room, sess, ev:[…]}  → data/<день>/<ученик>.jrnl — что было на экране, ответы в пунктах (что, верно ли, кто, сколько раз неверно),
                                             помощь (💡, таблички, 💭), что сказано (📖, браузер преподавателя), 👍/👎 упражнению, начало и конец урока;
  POST /tape (PCM, X-Kern)                 → audio/<день>/<id>.m4a + data/<день>/<ученик>.tch — речь преподавателя кусками по паузам (kind speech)
                                             и «Итог урока» после звонка (kind debrief); звук — tape_keep_days (60) дней;
  ночная расшифровка (tape_loop)           → data/<день>/<ученик>.tchx {id, text, lang, words} — когда Mac свободен (как ночной переслух),
                                             язык определяется сам (преподаватель говорит по-русски, по-украински и по-немецки вперемешку).

v23 (24.12, преподаватель: «если старые записи не нужны, их можно удалять как можно быстрее»): sweep() — звук удаляется через 3 дня (rec_days), когда он уже
  расшифрован и разобран; остаются тексты (всегда), поправки преподавателя (всегда) и фразы с надёжной меткой для дообучения распознавания (train_days, 60 дней).
  Исправлено: уборка падала на файле .DS_Store и не доходила до клипов.

v22 (24.12, решение преподавателя: Sprich-Kern — только время урока, польза упражнений, игры тренажёра и ошибки учеников):
  • cloud_loop: раз в ночь забирает из Code.gs (v26, type kernget, тот же ключ, что у писем) итоги домашних по пунктам и журналы игр тренажёра учеников →
    cloud/results.jsonl, cloud/acc/<файл>__gl.json и __hwr.json; дальше tools/link.py (урок → домашка → запомнил ли; какие игры работают). Только чтение, наружу ничего не уходит.
    Code.gs ещё v25 — молча ждёт. Выключить: kern.json "cloud": false.
  • ночное переобучение «грани ошибки» выключено (kern.json "facet": true — вернуть): на новых уроках точность не росла (53 %).

v21 (19.12, просьба преподавателя «не распознавать куски без голоса»): 18.12 — 1907 фраз, из них 122 начинались с «Wortschatz» (Whisper продолжал подсказку
  «Wortschatz: слово, слово…» на неразборчивом звуке; 59 из них зациклились). Подсказка теперь без заголовка (kernlib.prompt_of), а заголовок в начале фразы
  (старые записи / переслух) срезается — dehead(). Перед дневным проходом — Silero VAD (model/silero_vad.onnx, onnxruntime на ЦП — «слух» ставит его сам один раз, как библиотеки произношения):
  меньше vad_min_s (0,15 с) речи — фраза не распознаётся ("skip": "novoice", клип остаётся). Замер 18.12: VAD отсеял бы ~4 % явного мусора при 0,3 % потерь
  чистых фраз — почти весь «мусор» на самом деле речь (неуверенная речь учеников), её не трогаем. Нет файла модели или ошибка — VAD молча выключен.

v20 (18.12, решение преподавателя: «на уроке подтормаживает — Mac 8 ГБ не справляется; модель должна развиваться, как прежде»):
  на уроке «слух» только ЗАПИСЫВАЕТ (kern.json "live_asr": false — по умолчанию): /hear сохраняет фразу ученика (clips/<день>/<id>.wav)
  и что было на экране (data/<день>/<ученик>.pend) и сразу отвечает — Whisper днём не загружается вовсе (≈ 2,4 ГБ памяти и видеокарта свободны).
  Ночью (22–9, как переслух) сначала «дневной проход» (pend_pass): те же фразы той же моделью, что раньше на уроке (turbo, подсказка — текст страницы),
  с теми же фильтрами → обычная запись в <ученик>.jsonl (с прежним временем t) + оценка по ключу (verdicts.jsonl, src night) + «сказал сам» после 💭 (.hint, src night);
  потом — ночной переслух крупной моделью, как раньше. Всё, что дальше (digest, train, episodes, finetune, pron), читает те же файлы — не меняется.
  На уроке больше нет «✓ сказано» и вписывания ответов голосом (📖 у ученика — по кнопке, как было). Вернуть распознавание на уроке — "live_asr": true.
  Сжатие звука в m4a (клипы ученика и речь преподавателя) — тоже ночью (pack_wavs), днём файлы пишутся как есть (wav).
  /health: mode rec|live, today.min — минуты речи ученика за сегодня по файлам дня (не сбрасывается при перезапуске), today.pend — ждут ночи.

v19 (18.12, решение преподавателя): модель подсказок (Qwen, /hint) выключена — на уроке 18.12 она давала ~3 подсказки в минуту и держала видеокарту:
  распознавание ждало её по 3–6,5 с, очередь фраз доходила до 25 с; ученица сама сказала подсказанное ИИ слово 10 раз из 52.
  CFG "hints_ai": False → /hint сразу {"ok": false, "err": "off"}, модель не грузится. Включить обратно — "hints_ai": true в kern.json.
  На сайте (hear.js v8) 🧠 снова выключен по умолчанию — включается в ⚙ для ученика.

v18 (18.12, контроль связи 17.12: фразы 2–6 с распознаются всё дольше — медиана 3,2 → 3,55 → 4,1 с за 15–17.12, и почти не зависят от длины):
  в строке «фраза …» после «мс» — откуда время: [очередь N мс · модель N мс (загрузка перед фразой, 0 — уже была) · ждал MLX N мс · подсказка N зн · base|ft].
  То же в записи фразы: "tm": {q, load, lock, pr}. Только замер — распознавание не меняется. Строку по-прежнему читает «фраза <ученик> <длина> с → <мс> мс».

v17 (17.12, замер 17:32: Mac перегрет, kernel_task 58 %): зацикленные фразы стоили дорого — Whisper генерировал по 165–219 слов, фраза ≈ 9,9 с против 3,9
  (17 фраз за полдня ≈ 3 мин работы видеокарты впустую; unloop() убирал текст, но не работу). Теперь предел генерации по длине фразы:
  sample_len = min(224, 10 токенов/с × длина + 30) (kern.json tok_per_s, tok_extra) — обычная речь ≈ 4–6 токенов/с влезает с запасом, зацикливание обрывается сразу.
  Для файлов (расшифровка речи преподавателя) — как было: длина неизвестна, окно Whisper 30 с.

v16 (17.12, просьба преподавателя): зацикливание Whisper — «auf Krimi auf Krimi auf Krimi…», «schleim, schleim, schleim…» (у Марии 30 фраз из 440):
  unloop() оставляет один раз кусок из 1–6 слов, повторённый подряд 3+ раза; после этого фраза из одних слов подсказки при слабом голосе — пропуск, как раньше.
  На уроке (worker), в ночном переслухе (night_one) и в расшифровке речи преподавателя (tape_one). В записи фразы — "loop": сколько слов убрано.

v15 (17.12, замер на уроке: «слух» держал 5,5 ГБ из 8, Mac уходил в своп 4 ГБ, распознавание ×1,9 от длины фразы): запас памяти MLX
  ограничен (kern.json mlx_cache_mb, 512 МБ) — раньше после каждой фразы временные буферы копились без предела; модель (~1,6 ГБ) остаётся в памяти как была.

v14 (17.12, этап 5 плана «Sprich-Kern на уроках»): GET /facet?said=…&key=…[&ex=2.5&lvl=B1] → {facet, p, top} — грань ошибки
  (tools/facet_train.py, лёгкий классификатор model/facet_model.json; модели нет — ok:false); ночью раз в сутки, когда Mac свободен, переобучается сам
  (принимается, только если на отложенных ≥ 70 % и не хуже прежней; журнал model/facet_log.jsonl).

v13 (17.12, просьба преподавателя «днём Mac не грузить»): вся тяжёлая работа — только ночью, с night_from до night_to (22–9, kern.json):
  ночной переслух и расшифровка речи преподавателя больше не начинаются в паузах между уроками днём; дообучение и произношение — 22–9 (было 22–07);
  в night_to всё, что ещё идёт, останавливается (доделывается следующей ночью). Днём — только то, что нужно на уроке (🧠 и подсказки).
"""
import base64, datetime, http.server, io, json, os, queue, re, shutil, socketserver, subprocess, sys, threading, time, traceback, urllib.parse, urllib.request, uuid, wave

V = 23
BASE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(BASE, "tools"), BASE):
    if os.path.isfile(os.path.join(_p, "kernlib.py")) and _p not in sys.path: sys.path.insert(0, _p)
try: import kernlib as KL
except Exception: KL = None
try: import facet_train as KF            # v14: грань ошибки (stdlib, без MLX)
except Exception: KF = None
DATA, CLIPS, REP, MODEL, AUDIO = (os.path.join(BASE, d) for d in ("data", "clips", "reports", "model", "audio"))
for d in (DATA, CLIPS, REP, MODEL, AUDIO): os.makedirs(d, exist_ok=True)
CFG = {"port": 9010, "model": "mlx-community/whisper-large-v3-turbo", "llm": "mlx-community/Qwen2.5-1.5B-Instruct-4bit", "llm_idle_min": 20, "origins": ["https://sprichdeutsch2027.github.io"], "keep_days": 60, "queue_max": 8,
       "night_model": "mlx-community/whisper-large-v3-mlx", "night_idle_min": 20, "ft_idle_min": 60, "ft": True, "keep_train_days": 180, "prompt": True,
       "night_from": 22, "night_to": 9, "live_asr": False, "facet": False, "cloud": True}
try: CFG.update(json.load(open(os.path.join(BASE, "kern.json"))))
except Exception: pass
SIG = {}
try: SIG = json.load(open(os.path.join(os.path.dirname(BASE), "config.json")))      # Sprich Signal: адрес Code.gs, токен, ключ
except Exception: pass
TZ = datetime.timezone(datetime.timedelta(hours=2))
def now(): return datetime.datetime.now(datetime.timezone.utc).astimezone()
def today(): return now().strftime("%Y-%m-%d")
def log(*a):
    print(now().strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)

ACT = {"at": time.time()}                     # последняя активность урока (/hear, /warm, /hint, /rdlog) — ночные дела ждут тишины
def busy_now(sec=120): return time.time() - ACT["at"] < sec
def night_hours():
    """v13: тяжёлая работа (переслух, расшифровка, дообучение, произношение) — только в эти часы (22–9)."""
    h = now().hour; a, b = int(CFG.get("night_from", 22)), int(CFG.get("night_to", 9))
    return (h >= a or h < b) if a > b else (a <= h < b)
def touch():
    ACT["at"] = time.time()
    if FT_PID(): ft_stop("урок")

# ---------------- распознаватель ----------------
AM = {"mt": None, "path": "", "info": {}}
def active_model():
    """Дообученная модель (model/asr_active.json, её пишет finetune.py), если есть и цела; иначе исходная."""
    p = os.path.join(MODEL, "asr_active.json")
    try: mt = os.path.getmtime(p)
    except OSError: AM.update(mt=None, path="", info={}); return CFG["model"]
    if mt != AM["mt"]:
        AM["mt"] = mt
        try:
            a = json.load(open(p, encoding="utf-8")); ok = a.get("path") and os.path.isfile(os.path.join(a["path"], "config.json"))
            AM.update(path=a["path"] if ok else "", info=a if ok else {})
            if ok: log("распознаю дообученной моделью:", a["path"])
        except Exception: AM.update(path="", info={})
    return AM["path"] or CFG["model"]
ENGINE = {"name": "", "ready": False, "err": ""}
def mlx_cache_limit():
    """v15: MLX держит освободившиеся буферы «про запас» без предела — за урок это несколько ГБ на Mac с 8 ГБ. Ограничиваем запас."""
    try:
        import mlx.core as mx; mb = int(CFG.get("mlx_cache_mb", 512))
        (getattr(mx, "set_cache_limit", None) or mx.metal.set_cache_limit)(mb * 1024 * 1024)
        log(f"запас памяти MLX ограничен: {mb} МБ")
    except Exception as e: log("⚠ запас памяти MLX не ограничен:", str(e)[:150])
def load_engine():
    try:
        import mlx_whisper  # Apple Silicon
        ENGINE.update(name="mlx", mod=mlx_whisper)
        mlx_cache_limit()
    except Exception as e1:
        try:
            from faster_whisper import WhisperModel   # запасной (Intel / Linux, для проверки)
            ENGINE.update(name="faster", mod=WhisperModel(CFG.get("fw_model", "small"), device="cpu", compute_type="int8"))
        except Exception as e2:
            ENGINE.update(err=f"нет распознавателя: {e1}; {e2}"); log("⚠", ENGINE["err"]); return
    ENGINE["ready"] = True; log("слух готов:", ENGINE["name"], CFG["model"] if ENGINE["name"] == "mlx" else CFG.get("fw_model", "small"), "(модель грузится при первой фразе / /warm)")

# v3 (15.12): «слух» не держит модель в памяти весь день — грузит при первой фразе урока (или /warm, когда видеоурок включает слушание)
# и выгружает после простоя (whisper_idle_min, 20 мин): на Mac с 8 ГБ памяти в остальное время он почти ничего не занимает.
WH = {"loaded": False, "at": 0.0, "path": ""}
def warm():
    if WH["loaded"] or not ENGINE["ready"]: return
    import numpy as np
    with MLX:
        if WH["loaded"]: return
        t0 = time.time(); transcribe(np.zeros(16000, dtype=np.float32), "de"); WH["loaded"] = True; WH["at"] = time.time(); WH["path"] = active_model()
    log(f"модель распознавания загружена за {time.time() - t0:.1f} с")
def whisper_janitor():
    while True:
        time.sleep(60)
        if WH["loaded"] and ENGINE["name"] == "mlx" and time.time() - WH["at"] > 60 * float(CFG.get("whisper_idle_min", 20)) and JOBS.empty():
            with MLX: unload_whisper()
            log("модель распознавания выгружена (простой) — память свободна")
def unload_whisper():
    try:
        from mlx_whisper.transcribe import ModelHolder; ModelHolder.model = None; ModelHolder.model_path = None
        import gc, mlx.core as mx; gc.collect(); (getattr(mx, "clear_cache", None) or mx.metal.clear_cache)()
    except Exception: traceback.print_exc()
    WH["loaded"] = False

HALLU = re.compile(r"untertitel|amara\.org|vielen dank (fürs|für's) zuschauen|thank(s| you) for watching|subscribe|copyright|www\.|\.com\b|♪", re.I)
FILL = re.compile(r"^(äh+m*|ähm+|öhm|ehm+|hm+|mhm|uh+m*|um+|er+m*|erm|aha)$", re.I)
def transcribe(a, lang, prompt=None, path=None, night=False, info=None):
    """→ (текст, слова [[w, нач, кон, увер.]], no_speech). info (dict) получает язык (при lang=None) и модель."""
    if ENGINE["name"] == "mlx":
        p = path or active_model()
        kw = dict(path_or_hf_repo=p, language=lang, word_timestamps=True, condition_on_previous_text=False, no_speech_threshold=0.6, verbose=None,
                  initial_prompt=prompt or None, temperature=(0.0, 0.2, 0.4, 0.6) if night else 0.0)
        if not isinstance(a, str) and hasattr(a, "__len__"):        # v17: предел генерации по длине фразы — зацикливание не тратит секунды
            dur = min(30.0, len(a) / 16000); kw["sample_len"] = int(min(224, float(CFG.get("tok_per_s", 10)) * dur + float(CFG.get("tok_extra", 30))))
        try: r = ENGINE["mod"].transcribe(a, **kw)
        except Exception as e:
            if p == CFG["model"] or path: raise
            log("⚠ дообученная модель не загрузилась — возвращаюсь к исходной:", str(e)[:150])          # не ломаем урок: исходная модель надёжна
            try: os.replace(os.path.join(MODEL, "asr_active.json"), os.path.join(MODEL, "asr_active.bad.json"))
            except Exception: pass
            AM.update(mt=None, path=""); kw["path_or_hf_repo"] = CFG["model"]; r = ENGINE["mod"].transcribe(a, **kw)
        segs = r.get("segments", [])
        W = [[w["word"].strip(), round(w["start"], 2), round(w["end"], 2), round(float(w.get("probability", 1)), 3)] for s in segs for w in s.get("words", [])]
        ns = max([s.get("no_speech_prob", 0) for s in segs] or [0])
        if info is not None: info.update(lang=r.get("language") or lang, model=kw["path_or_hf_repo"])
        return (r.get("text") or "").strip(), W, ns
    m = ENGINE["mod"]; segs, inf = m.transcribe(a, language=lang, word_timestamps=True, beam_size=5, temperature=0.0, condition_on_previous_text=False, vad_filter=False,
                                                initial_prompt=prompt or None)
    segs = list(segs)
    if info is not None: info.update(lang=getattr(inf, "language", lang), model="faster")
    W = [[w.word.strip(), round(w.start, 2), round(w.end, 2), round(float(w.probability), 3)] for s in segs for w in (s.words or [])]
    return " ".join(s.text.strip() for s in segs).strip(), W, max([s.no_speech_prob for s in segs] or [0])
def prompt_for(ctx, live=False):
    if not CFG.get("prompt") or not KL: return None
    rt = str((ctx or {}).get("rtext") or "").strip()
    if live and rt and len(rt.split()) >= 4: return rt[:700]          # v8.1 (16.12): 📖 по ожидаемому тексту — текст страницы урока (пропуски «…», ключей нет)
    return KL.prompt_of((ctx or {}).get("words") or [], (ctx or {}).get("l") or "de")
_NW = lambda w: re.sub(r"[^\wäöüß']", "", str(w).lower())
_HEAD = {"wortschatz", "vocabulary"}
def dehead(text, W):
    """v21: «Wortschatz, …» в начале — эхо старой подсказки Whisper, а не речь ученика: срезаем."""
    k = 0
    while k < len(W) and _NW(W[k][0]) in _HEAD: k += 1
    if not k: return text, W
    W = W[k:]; return " ".join(str(w[0]).strip() for w in W).strip(), W
VAD = {"s": None, "err": "", "skip": 0, "ok": None, "chk": 0.0, "inst": 0.0}
def vad_deps():
    """v21: onnxruntime в venv «слуха» — ставится сам один раз (как библиотеки произношения), попытка не чаще раза в сутки."""
    if VAD["ok"]: return True
    if VAD["ok"] is False and time.time() - VAD["chk"] < 3600: return False
    VAD["chk"] = time.time(); VAD["ok"] = subprocess.run([sys.executable, "-c", "import onnxruntime"], capture_output=True).returncode == 0
    if VAD["ok"] or time.time() - VAD["inst"] < 24 * 3600: return VAD["ok"]
    VAD["inst"] = time.time(); uv = os.path.join(BASE, "bin", "uv")
    cmd = [uv, "pip", "install", "--python", sys.executable, "-q", "onnxruntime"] if os.path.isfile(uv) else [sys.executable, "-m", "pip", "install", "-q", "onnxruntime"]
    log("VAD: ставлю onnxruntime (один раз)…"); err = ""
    try: r = subprocess.run(cmd, capture_output=True, timeout=1800, env=dict(os.environ, UV_CACHE_DIR=os.path.join(BASE, ".uvcache"))); err = r.stderr.decode(errors="ignore")[-200:] if r.returncode else ""
    except Exception as e: err = str(e)[:200]
    VAD["chk"] = time.time(); VAD["ok"] = subprocess.run([sys.executable, "-c", "import onnxruntime"], capture_output=True).returncode == 0
    log("VAD: onnxruntime " + ("готов" if VAD["ok"] else "не встал: " + err[-160:])); return VAD["ok"]
def vad_speech(a):
    """v21: секунды речи по Silero VAD (model/silero_vad.onnx, onnxruntime на ЦП). Нет файла, библиотеки или ошибка — None (тогда ничего не отсеиваем)."""
    p = os.path.join(BASE, "model", "silero_vad.onnx")
    if VAD["err"] or not os.path.exists(p) or not vad_deps(): return None
    try:
        import numpy as np, onnxruntime as ort
        if VAD["s"] is None:
            so = ort.SessionOptions(); so.intra_op_num_threads = 1; so.inter_op_num_threads = 1
            VAD["s"] = ort.InferenceSession(p, so, providers=["CPUExecutionProvider"]); log("VAD загружен")
        s = VAD["s"]; st = np.zeros((2, 1, 128), np.float32); ctx = np.zeros((1, 64), np.float32); sr = np.array(16000, dtype=np.int64); n = 0
        a = np.ascontiguousarray(a, dtype=np.float32)
        for i in range(0, len(a) - 511, 512):
            x = np.concatenate([ctx, a[None, i:i + 512]], 1); o, st = s.run(None, {"input": x, "state": st, "sr": sr}); ctx = x[:, -64:]
            if float(o[0][0]) > 0.5: n += 1
        return n * 512 / 16000
    except Exception as e:
        VAD["err"] = str(e)[:150]; log("⚠ VAD выключен: " + VAD["err"]); return None
def unloop(W, k_min=3, n_max=6):
    """v16: Whisper иногда зацикливается — кусок из 1–6 слов повторён подряд k_min+ раз. Оставляем его один раз. → (слова, сколько убрано)."""
    if not W or len(W) < k_min: return W, 0
    out, i, cut = [], 0, 0
    while i < len(W):
        best = (0, 0)                                        # (n, повторов)
        for n in range(1, n_max + 1):
            if i + n * k_min > len(W): break
            g = [_NW(w[0]) for w in W[i:i + n]]
            if not any(g): continue
            k = 1
            while i + (k + 1) * n <= len(W) and [_NW(w[0]) for w in W[i + k * n:i + (k + 1) * n]] == g: k += 1
            if k >= k_min and k * n > best[0] * best[1]: best = (n, k)
        if best[0]:
            n, k = best; g = [_NW(w[0]) for w in W[i:i + n]]; out += W[i:i + n]; cut += n * (k - 1); i += n * k
            j = 0                                            # недоговорённый повтор в конце («Begründung, Begründung, Begr») — тоже убираем
            while i + j < len(W) and j < n and _NW(W[i + j][0]) and g[j].startswith(_NW(W[i + j][0])) and (j < n - 1 or g[j] != _NW(W[i + j][0])): j += 1
            if i + j == len(W) or (j and j < n and not g[j].startswith(_NW(W[i + j][0]) or "\0")): cut += j; i += j
        else: out.append(W[i]); i += 1
    return out, cut
def unloop_text(text, W):
    W2, cut = unloop(W)
    if not cut: return text, W, 0
    return " ".join(str(w[0]).strip() for w in W2).strip(), W2, cut
def only_prompt(W, prompt):
    """Whisper в тишине иногда «читает» подсказку — фраза только из слов подсказки при слабом голосе считается пустой."""
    if not prompt or not W: return False
    P = {re.sub(r"[^\wäöüß]", "", x.lower()) for x in prompt.replace(",", " ").split()}
    return all(re.sub(r"[^\wäöüß]", "", w[0].lower()) in P for w in W)

def features(W, dur):
    pauses, fillers, low, reps = [], [], [], []
    for i, (w, s, e, p) in enumerate(W):
        k = re.sub(r"[^\wäöüß']", "", w.lower())
        if FILL.match(k): fillers.append(i)
        elif p < 0.45: low.append(i)
        if i and s - W[i - 1][2] >= 0.8: pauses.append([i, round(s - W[i - 1][2], 2)])        # пауза перед словом i
        if i and k and k == re.sub(r"[^\wäöüß']", "", W[i - 1][0].lower()): reps.append(i)
    nw = len([1 for i, w in enumerate(W) if i not in fillers])
    return {"pauses": pauses, "fillers": fillers, "low": low, "reps": reps, "wps": round(nw / dur, 2) if dur > 0 else 0}

# ---------------- 💭 наводящие слова: маленькая языковая модель на этом Mac (mlx-lm), грузится при первом запросе, выгружается после простоя ----------------
MLX = threading.Lock()          # распознавание и модель — по очереди (одна видеокарта)
LLM = {"m": None, "tok": None, "at": 0.0, "err": "", "busy": False}
HSYS = ("You are Sprich-Kern, a helper in a {L} lesson for adult learners (native language Ukrainian or Russian), level {lvl}. "
        "The learner is answering a speaking task aloud. Guess where the learner's thought is going and give 6 words that help them continue. "
        "Each item is ONE word or a two-word chunk: a noun with article, a verb, an adjective. Only very common words of level {lvl}. "
        "At least 4 items must come from the lesson words if they fit the topic. No phrases with prepositions, no sentences. "
        "Never repeat words the learner already said. If the teacher just asked or said something, help the learner answer the teacher. "
        "Site guesses are words the lesson page thinks fit; Helped before are words that earlier learners really used after such hints — prefer them when they fit. "
        "Answer ONLY with a JSON array of strings.\n"
        "Example — learner said: \"Mein Wohnzimmer ist groß und\" → [\"hell\", \"das Sofa\", \"gemütlich\", \"das Fenster\", \"der Teppich\", \"schön\"]")
def llm_hint(d):
    if not CFG.get("llm") or not CFG.get("hints_ai", False): return {"ok": False, "err": "off"}      # v19: подсказки ИИ выключены (решение преподавателя 18.12)
    if LLM["busy"]: return {"ok": False, "err": "busy"}
    LLM["busy"] = True
    try:
        with MLX:
            if LLM["m"] is None:
                from mlx_lm import load
                t0 = time.time(); LLM["m"], LLM["tok"] = load(CFG["llm"]); log(f"модель подсказок загружена за {time.time() - t0:.1f} с: {CFG['llm']}")
            from mlx_lm import generate
            L = {"de": "German", "en": "English"}.get(d.get("l"), "German")
            user = (f"Task: {str(d.get('task', ''))[:300]}\nQuestion: {str(d.get('item', ''))[:300]}\n"
                    f"Lesson words: {', '.join(map(str, (d.get('words') or [])[:40]))}\n"
                    + (f"Teacher said: \"{str(d.get('tch', ''))[-300:]}\"\n" if d.get("tch") else "")
                    + (f"Site guesses: {', '.join(map(str, (d.get('site') or [])[:6]))}\n" if d.get("site") else "")
                    + (f"Helped before: {', '.join(map(str, (d.get('good') or [])[:10]))}\n" if d.get("good") else "")
                    + f"Learner said so far: \"{str(d.get('said', ''))[-500:]}\"\nSuggestions (JSON array):")
            msgs = [{"role": "system", "content": HSYS.format(L=L, lvl=str(d.get("lvl") or "A2")[:3])}, {"role": "user", "content": user}]
            prompt = LLM["tok"].apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
            t0 = time.time(); out = generate(LLM["m"], LLM["tok"], prompt=prompt, max_tokens=70, verbose=False); ms = int((time.time() - t0) * 1000)
            LLM["at"] = time.time()
        m = re.search(r"\[.*?\]", out, re.S); W = []
        if m:
            try: W = [str(x).strip() for x in json.loads(m.group(0)) if isinstance(x, (str, int))]
            except Exception: W = []
        if not W: W = [x.strip(" \"'-•*") for x in re.split(r"[\n,]", out) if 1 < len(x.strip()) < 40][:6]
        said = str(d.get("said", "")).lower()
        W = [w for w in W if 0 < len(w) <= 40 and w.lower() not in said and len(w.split()) <= 3 and not re.match(r"(?i)(mit|with|in|auf|und|and)\s", w)][:6]
        return {"ok": bool(W), "words": W, "ms": ms}
    except Exception as e:
        LLM["err"] = str(e)[:200]; return {"ok": False, "err": LLM["err"]}
    finally:
        LLM["busy"] = False
def llm_janitor():
    while True:
        time.sleep(60)
        if LLM["m"] is not None and time.time() - LLM["at"] > 60 * float(CFG.get("llm_idle_min", 20)) and not LLM["busy"]:
            with MLX:
                LLM["m"] = LLM["tok"] = None
                try:
                    import gc, mlx.core as mx; gc.collect(); (getattr(mx, "clear_cache", None) or mx.metal.clear_cache)()
                except Exception: pass
            log("модель подсказок выгружена (простой)")

# ---------------- дневник ----------------
LOCK = threading.Lock()
def slug(s): return re.sub(r"[^\w.-]+", "_", str(s or "ученик"), flags=re.U).strip("_")[:40] or "uchenik"
def jl_write(day, stu, rec):
    if disk_check()["level"] == "stop": return
    d = os.path.join(DATA, day); os.makedirs(d, exist_ok=True)
    with LOCK, open(os.path.join(d, slug(stu) + ".jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
# ---------------- место на диске (страховка, 16.12) ----------------
# свободно < disk_audio_gb (20 ГБ) — звук больше не сохраняется (текст, разбор и обучение идут дальше); < disk_min_gb (3 ГБ) — не пишется и дневник.
# При переходе в тревогу — письмо преподавателю (reports/<день>-disk/mail.json → mailer). Проверка раз в 10 минут и перед каждым сохранением звука.
DISK = {"free": None, "level": "ok", "at": 0.0}
def disk_check(force=False):
    if not force and time.time() - DISK["at"] < 600: return DISK
    try: free = shutil.disk_usage(BASE).free / 1e9
    except Exception: return DISK
    lvl = "ok" if free >= float(CFG.get("disk_audio_gb", 20)) else ("noaudio" if free >= float(CFG.get("disk_min_gb", 3)) else "stop")
    if lvl != "ok" and lvl != DISK["level"]:
        try:
            d = os.path.join(REP, today() + "-disk"); os.makedirs(d, exist_ok=True); mp = os.path.join(d, "mail.json")
            if not os.path.isfile(mp):
                du = {}
                for n in ("clips", "data", "model", "hf", "reports", "audio"):
                    pth = os.path.join(BASE, n); tot = 0
                    for r_, _, fs in os.walk(pth):
                        for f_ in fs:
                            try: tot += os.path.getsize(os.path.join(r_, f_))
                            except OSError: pass
                    du[n] = round(tot / 1e9, 2)
                txt = (f"На Mac свободно {free:.1f} ГБ. " + ("«Слух» перестал сохранять звук (текст и разбор продолжаются)." if lvl == "noaudio" else "«Слух» перестал сохранять и звук, и дневник.")
                       + "\nСколько занимает папка kern, ГБ: " + ", ".join(f"{k} {v}" for k, v in du.items())
                       + "\nЧто сделать: освободить место на Mac (Корзина, Загрузки, старые видео) или уменьшить keep_days / keep_train_days в kern.json. Звук снова сохраняется сам, когда свободно больше " + str(CFG.get("disk_audio_gb", 20)) + " ГБ.")
                json.dump({"subject": f"⚠️ Sprich-Kern: на Mac мало места — {free:.0f} ГБ", "text": txt, "files": [], "sent": False}, open(mp, "w", encoding="utf-8"), ensure_ascii=False)
            log("⚠ место на диске:", round(free, 1), "ГБ —", lvl)
        except Exception: traceback.print_exc()
    elif lvl == "ok" and DISK["level"] != "ok": log("место на диске снова в норме:", round(free, 1), "ГБ")
    DISK.update(free=round(free, 1), level=lvl, at=time.time()); return DISK
def live_asr(): return bool(CFG.get("live_asr", False))           # v20: распознавать ли на уроке (по умолчанию нет — только запись, распознавание ночью)
def clip_save(cid, pcm, pack=None):
    if disk_check()["level"] != "ok": return False
    day = cid[:10]; d = os.path.join(CLIPS, day); os.makedirs(d, exist_ok=True); wav = os.path.join(d, cid + ".wav")
    with wave.open(wav, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(pcm)
    if pack is None: pack = live_asr()                              # v20: фраза с урока — без сжатия, его сделает ночь (pack_wavs)
    if pack and shutil.which("afconvert"):                          # macOS: AAC 24 кбит/с — в ~10 раз меньше
        m4a = wav[:-4] + ".m4a"
        try:
            subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "24000", wav, m4a], check=True, capture_output=True, timeout=30); os.remove(wav)
        except Exception: pass
    return True
def pack_wavs(root, stop=None):
    """v20: ночью — сжать в m4a (AAC 24 кбит/с) звук, записанный днём как wav (клипы ученика, речь преподавателя). stop() → True — прерваться (урок, утро)."""
    if not shutil.which("afconvert") or not os.path.isdir(root): return 0
    n = 0
    for day in sorted(os.listdir(root)):
        dd = os.path.join(root, day)
        if not os.path.isdir(dd): continue
        for fn in sorted(os.listdir(dd)):
            if not fn.endswith(".wav") or fn.count(".") > 1: continue          # .night.wav / .tmp.wav — временные файлы переслуха
            p = os.path.join(dd, fn)
            try:
                if time.time() - os.path.getmtime(p) < 300: continue
            except OSError: continue
            if stop and stop(): return n
            tmp = p[:-4] + ".pack.m4a"
            try: subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "24000", p, tmp], check=True, capture_output=True, timeout=60); os.replace(tmp, p[:-4] + ".m4a"); os.remove(p); n += 1
            except Exception:
                try: os.remove(tmp)
                except OSError: pass
    return n
def clip_path(cid):
    d = os.path.join(CLIPS, cid[:10])
    for ext in (".m4a", ".wav"):
        p = os.path.join(d, cid + ext)
        if os.path.isfile(p): return p
    return None
# ---------------- v8: «чёрный ящик» урока — речь преподавателя и журнал ----------------
BOX = {"day": today(), "ev": 0, "sec": 0.0, "tapes": 0, "busy": False, "pending": 0, "done": 0, "err": ""}
def box_day():
    if BOX["day"] != today(): BOX.update(day=today(), ev=0, sec=0.0, tapes=0)
def tape_save(tid, pcm):
    if disk_check()["level"] != "ok": return False
    d = os.path.join(AUDIO, tid[:10]); os.makedirs(d, exist_ok=True); wav = os.path.join(d, tid + ".wav")
    with wave.open(wav, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(pcm)
    if live_asr() and shutil.which("afconvert"):                        # v20: с урока — wav как есть, сожмёт ночь (pack_wavs в tape_loop)
        try: subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "24000", wav, wav[:-4] + ".m4a"], check=True, capture_output=True, timeout=60); os.remove(wav)
        except Exception: pass
    return True
def tape_pcm(tid):
    d = os.path.join(AUDIO, tid[:10])
    for ext in (".m4a", ".wav"):
        p = os.path.join(d, tid + ext)
        if not os.path.isfile(p): continue
        tmp = None
        try:
            if ext == ".m4a":
                tmp = p[:-4] + ".tmp.wav"; subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", p, tmp], check=True, capture_output=True, timeout=120); p = tmp
            with wave.open(p) as w: return w.readframes(w.getnframes()) if w.getframerate() == 16000 and w.getsampwidth() == 2 else None
        except Exception: return None
        finally:
            if tmp and os.path.exists(tmp): os.remove(tmp)
    return None
def tape_todo(max_days=7):
    days = sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)], reverse=True)[:max_days]
    out = []
    for day in days:
        dd = os.path.join(DATA, day)
        for fn in sorted(os.listdir(dd)):
            if not fn.endswith(".tch"): continue
            done = {o.get("id") for o in side_jl(os.path.join(dd, fn + "x"))}
            out += [(day, fn[:-4], r) for r in side_jl(os.path.join(dd, fn)) if r.get("id") and r["id"] not in done]
    out.sort(key=lambda x: (x[2].get("kind") != "debrief", x[0]), reverse=False)       # «Итог урока» — первым
    return out
def side_jl(p):
    out = []
    try:
        for ln in open(p, encoding="utf-8"):
            try: out.append(json.loads(ln))
            except Exception: pass
    except OSError: pass
    return out
def tape_one(day, stu_f, r, path):
    import numpy as np
    b = tape_pcm(r["id"]); o = {"id": r["id"], "t": now().isoformat(timespec="seconds"), "kind": r.get("kind", "speech")}
    if b is None: o["skip"] = "noaudio"
    else:
        a = np.frombuffer(b, dtype=np.int16).astype(np.float32) / 32768.0; inf = {}
        with MLX: text, W, ns = transcribe(a, None, path=path, night=True, info=inf)          # язык — сам: ру / укр / нем вперемешку
        text, W, _lp = unloop_text(text, W)
        if HALLU.search(text or "") or ns > 0.85: text, W = "", []
        o.update(text=text, lang=inf.get("lang", ""), w=W, ns=round(ns, 3), dur=round(len(a) / 16000, 2), m=os.path.basename(str(inf.get("model", ""))))
    with LOCK, open(os.path.join(DATA, day, stu_f + ".tchx"), "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
def tape_loop():
    while True:
        time.sleep(90)
        if not night_hours() or BOX["busy"] or NIGHT["busy"] or not ENGINE["ready"] or FT_PID() or busy_now(60 * float(CFG.get("night_idle_min", 20))): continue
        try:
            todo = tape_todo(); BOX["pending"] = len(todo)
            if not todo:
                if not busy_now(90): pack_wavs(AUDIO, lambda: busy_now(90) or not night_hours())     # v20: сжать речь преподавателя дня
                continue
            BOX["busy"] = True; path = active_model() if ENGINE["name"] == "mlx" else None; n = 0; t0 = time.time()
            log(f"расшифровка речи преподавателя: {len(todo)} кусков")
            for day, stu_f, r in todo:
                if busy_now(90): log("расшифровка речи преподавателя: урок — пауза"); break
                if not night_hours(): log("расшифровка речи преподавателя: утро — продолжу ночью"); break
                try: tape_one(day, stu_f, r, path); n += 1
                except Exception as e:
                    BOX["err"] = str(e)[:200]; traceback.print_exc()
                    with LOCK, open(os.path.join(DATA, day, stu_f + ".tchx"), "a", encoding="utf-8") as f: f.write(json.dumps({"id": r["id"], "skip": "err"}) + "\n")
                BOX["pending"] -= 1
            BOX["done"] += n; log(f"расшифровка речи преподавателя: готово {n} за {int(time.time() - t0)} с")
        except Exception as e: BOX["err"] = str(e)[:200]; traceback.print_exc()
        finally:
            BOX["busy"] = False
            if not busy_now(90) and ENGINE["name"] == "mlx":
                with MLX: unload_whisper()
STATS = {"day": today(), "sec": 0.0, "n": 0}

# ---------------- очередь распознавания (одна фраза за раз — Mac не перегружается во время звонка) ----------------
JOBS = queue.Queue()
def worker():
    import numpy as np
    while True:
        job = JOBS.get()
        try:
            if time.time() - job["at"] > 25: job["res"] = {"ok": False, "err": "late"}; continue          # слишком старая фраза — пропускаем, урок ушёл дальше
            pcm, ctx = job["pcm"], job["ctx"]; dur = len(pcm) / 32000
            tq = time.time(); q_ms = int((tq - job["at"]) * 1000)                                  # v18: сколько фраза ждала в очереди
            a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
            warm(); load_ms = int((time.time() - tq) * 1000)                                       # v18: загрузка модели перед фразой (≈0 — уже в памяти)
            pr = prompt_for(ctx, live=True)
            tl = time.time()
            with MLX: t0 = time.time(); text, W, ns = transcribe(a, ctx.get("l") or "de", prompt=pr); ms = int((time.time() - t0) * 1000); WH["at"] = time.time()
            TM = {"q": q_ms, "load": load_ms, "lock": int((t0 - tl) * 1000), "pr": len(pr or "")}
            text, W, loop = unloop_text(text, W)
            if loop: log(f"зацикливание: убрано {loop} слов")
            if not W or ns > 0.6 and all(w[3] < 0.5 for w in W) or HALLU.search(text) or (ns > 0.3 and only_prompt(W, pr)):
                log(f"пропуск ({dur:.1f} с, тишина {ns:.2f}): {text[:60]!r}"); job["res"] = {"ok": True, "id": "", "text": "", "skip": 1, "ms": ms}; continue
            cid = now().strftime("%Y-%m-%d_%H%M%S_") + uuid.uuid4().hex[:6]
            F = features(W, dur)
            rec = {"id": cid, "t": now().isoformat(timespec="seconds"), "stu": ctx.get("stu") or "", "room": ctx.get("room") or "", "l": ctx.get("l") or "de",
                   "ctx": {k: ctx.get(k) for k in ("page", "les", "ex", "kind", "items", "key", "task", "mode", "t0", "t1", "words") if ctx.get(k) not in (None, "", [])},
                   "text": text, "words": W, "dur": round(dur, 2), "ms": ms, "f": F, "eng": ENGINE["name"], "mdl": "ft" if AM["path"] else "base", "pr": 1 if pr else 0}
            if loop: rec["loop"] = loop
            rec["tm"] = TM
            jl_write(cid[:10], rec["stu"], rec); clip_save(cid, pcm)
            if STATS["day"] != today(): STATS.update(day=today(), sec=0.0, n=0)
            STATS["sec"] += dur; STATS["n"] += 1
            job["res"] = {"ok": True, "id": cid, "text": text, "words": W, "f": F, "ms": ms, "dur": round(dur, 2)}
            log(f"фраза {rec['stu'] or '?'} {dur:.1f} с → {ms} мс [очередь {TM['q']} мс · модель {TM['load']} мс · ждал MLX {TM['lock']} мс · подсказка {TM['pr']} зн · {rec['mdl']}]: {text[:80]}")
        except Exception as e:
            job["res"] = {"ok": False, "err": str(e)[:200]}; traceback.print_exc()
        finally:
            job["ev"].set()

# ---------------- v20: на уроке — только запись; распознавание — ночью (pend_pass перед ночным переслухом) ----------------
PEND_CTX = ("page", "les", "ex", "kind", "items", "key", "task", "mode", "t0", "t1", "words", "rtext", "l", "lvl")
def pend_save(pcm, ctx):
    """Фраза ученика с урока: звук (wav, без сжатия) + что было на экране → data/<день>/<ученик>.pend. Ничего не распознаёт."""
    if disk_check()["level"] != "ok": return {"ok": False, "err": "disk"}
    cid = now().strftime("%Y-%m-%d_%H%M%S_") + uuid.uuid4().hex[:6]; stu = str(ctx.get("stu") or "")[:40]
    if not clip_save(cid, pcm, pack=False): return {"ok": False, "err": "disk"}
    rec = {"id": cid, "t": now().isoformat(timespec="seconds"), "stu": stu, "room": str(ctx.get("room") or "")[:40], "l": str(ctx.get("l") or "de")[:5],
           "dur": round(len(pcm) / 32000, 2), "ctx": {k: ctx.get(k) for k in PEND_CTX if ctx.get(k) not in (None, "", [])}}
    d = os.path.join(DATA, cid[:10]); os.makedirs(d, exist_ok=True)
    with LOCK, open(os.path.join(d, slug(stu) + ".pend"), "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    TODAY["at"] = 0
    return {"ok": True, "id": cid, "rec": 1, "dur": rec["dur"]}
TODAY = {"at": 0.0, "v": {"min": 0.0, "n": 0, "pend": 0}}
def today_stats():
    """Речь ученика за сегодня — по файлам дня (не сбрасывается при перезапуске «слуха»): минуты, фраз, сколько ждут ночи."""
    if time.time() - TODAY["at"] < 30: return TODAY["v"]
    sec, n, pend = 0.0, 0, 0; d = os.path.join(DATA, today())
    try:
        for fn in os.listdir(d):
            if fn.endswith(".pend"):
                done = {o.get("id") for o in side_jl(os.path.join(d, fn + "x"))}
                for r in side_jl(os.path.join(d, fn)): sec += float(r.get("dur") or 0); n += 1; pend += r.get("id") not in done
            elif fn.endswith(".jsonl"):
                for r in side_jl(os.path.join(d, fn)):
                    if not r.get("rec"): sec += float(r.get("dur") or 0); n += 1        # rec — та же фраза, уже посчитана в .pend
    except OSError: pass
    TODAY.update(at=time.time(), v={"min": round(sec / 60, 1), "n": n, "pend": pend}); return TODAY["v"]
def pend_todo(max_days=7):
    days = sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)])[-max_days:] if os.path.isdir(DATA) else []
    out = []
    for day in days:                                         # по времени: digest отмечает прочитанное по времени фразы
        dd = os.path.join(DATA, day)
        for fn in sorted(os.listdir(dd)):
            if not fn.endswith(".pend"): continue
            done = {o.get("id") for o in side_jl(os.path.join(dd, fn + "x"))}
            out += [(day, fn[:-5], r) for r in side_jl(os.path.join(dd, fn)) if r.get("id") and r["id"] not in done]
    out.sort(key=lambda x: x[2].get("t", "")); return out
def pend_mark(day, stu_f, o):
    with LOCK, open(os.path.join(DATA, day, stu_f + ".pendx"), "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
HM = {"mt": None, "m": {}}
def hear_model():
    p = os.path.join(MODEL, "hear_model.json")
    try: mt = os.path.getmtime(p)
    except OSError: return {}
    if mt != HM["mt"]:
        try: HM.update(mt=mt, m=json.load(open(p, encoding="utf-8")))
        except Exception: HM.update(mt=mt, m={})
    return HM["m"] or {}
def fix_text(text, l, stu):
    """поправки «слуха» (как hear.js fixText): «слышит X — на самом деле Y» — сначала этого ученика, потом общие."""
    M = hear_model(); A = list(((M.get("stu") or {}).get(stu) or {}).get("asr") or []) + list((M.get("asr") or {}).get(l) or [])
    t = " " + text + " "
    for p_ in A:
        if not p_ or len(p_) < 2 or not p_[0] or p_[0] == p_[1]: continue
        t = re.sub(r"(^|[\s.,!?;:«»\"„“])" + re.escape(str(p_[0])) + r"(?=$|[\s.,!?;:«»\"„“])", lambda m_: m_.group(1) + str(p_[1]), t, flags=re.I | re.U)
    return t.strip()
_RD_NUM = {"de": ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf"],
           "en": ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]}
def rd_n(w):
    w = str(w or "").lower(); w = re.sub(r"[’'`´]", "", w).replace("ß", "ss")
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9äöüàâçéèêëîïôûùüÿñ-]+", "", w))
def rd_words(s, l="de"):
    out = []
    for w in re.split(r"[\s—–]+", str(s or "")):
        w = rd_n(w)
        if not w: continue
        if re.fullmatch(r"\d{1,2}", w) and int(w) <= 12: w = (_RD_NUM.get(l) or _RD_NUM["de"])[int(w)]
        out.append(w)
    return out
def _lev(a, b):
    if abs(len(a) - len(b)) > 2: return 9
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        p_, d[0] = d[0], i
        for j in range(1, len(b) + 1): t_ = d[j]; d[j] = min(d[j] + 1, d[j - 1] + 1, p_ + (a[i - 1] != b[j - 1])); p_ = t_
    return d[len(b)]
def rd_eq(a, b): return bool(a) and bool(b) and (a == b or (min(len(a), len(b)) >= 4 and _lev(a, b) <= 1) or (min(len(a), len(b)) >= 7 and _lev(a, b) <= 2))
def hv_sim(H, K):
    j = m = 0
    for k in K:
        i = next((x for x, h in enumerate(H[j:]) if rd_eq(k, h)), -1)
        if i >= 0: m += 1; j += i + 1
    return m / max(len(K), len(H)) if K else 0.0
HV_FILL = re.compile(r"^(äh+m*|ähm+|öhm|ehm+|hm+|mhm|uh+m*|um+|er+m*|erm)$")
def night_verdict(text, ctx):
    """Оценка фразы по ключу пункта — как на уроке (play.js sdHearRes/hvWhole), но ночью: ok | bad (похоже на попытку ответа) | free | none.
    Пропуски и выборы урок вписывал по выравниванию — здесь приближённо: короткий ключ (1–3 слова) прозвучал целиком по порядку — ok."""
    l = ctx.get("l") or "de"; H = [w for w in rd_words(text, l) if not HV_FILL.match(w)]
    if not H: return {"v": "none"}
    near, keyed = 0.0, False
    for k in ctx.get("key") or []:
        kw = rd_words(re.sub(r"\s*\([^)]*\)\s*", " ", str(k)), l)
        if not kw: continue
        keyed = True; sm = hv_sim(H, kw); near = max(near, sm)
        if sm >= .999 or (len(kw) >= 5 and sm >= .86): return {"v": "ok", "near": round(sm, 2), "key": str(k)[:200]}
        if len(kw) <= 3:
            j = 0; hit = 0
            for x in kw:
                i = next((y for y, h in enumerate(H[j:]) if rd_eq(x, h)), -1)
                if i < 0: break
                hit += 1; j += i + 1
            if hit == len(kw): return {"v": "ok", "fill": 1, "near": round(sm, 2), "key": str(k)[:200]}
    return {"v": "bad" if keyed and near >= .34 else "free", "near": round(near, 2)}
def _stem(w): w = rd_n(w); return w[:5] if len(w) > 5 else w
def night_hits(day, stu_f, rec):
    """💭 «сказал сам»: подсказанное слово (show) прозвучало в фразе ученика в течение 2 минут — hit, как hnHitCheck на уроке (src night)."""
    p = os.path.join(DATA, day, stu_f + ".hint")
    if not os.path.isfile(p): return 0
    c = rec.get("ctx") or {}; t0 = c.get("t0") or 0; t1 = c.get("t1") or t0
    if not t0: return 0
    S = {_stem(w) for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", rec.get("text") or "")}
    L = side_jl(p); hit = {(o.get("w"), o.get("task")) for o in L if o.get("ev") == "hit"}; n = 0
    for o in L:
        if o.get("ev") != "show" or (o.get("w"), o.get("task")) in hit or not (t0 - 120000 <= int(o.get("at") or 0) <= t1): continue
        K = [_stem(x) for x in re.findall(r"[A-Za-zÄÖÜäöüß]+", o.get("w") or "") if len(x) > 2]
        if K and all(k in S for k in K):
            h = {"t": now().isoformat(timespec="seconds"), "at": int(t1), "stu": o.get("stu", ""), "ev": "hit", "w": o.get("w"), "s": o.get("s", "k"), "task": o.get("task", ""), "src": "night"}
            with LOCK, open(p, "a", encoding="utf-8") as f: f.write(json.dumps(h, ensure_ascii=False) + "\n")
            hit.add((o.get("w"), o.get("task"))); n += 1
    return n
def pend_one(day, stu_f, p):
    """Фраза с урока — той же моделью и с теми же фильтрами, что раньше на уроке (worker) → обычная запись .jsonl."""
    import numpy as np
    b = clip_pcm(p["id"])
    if b is None: pend_mark(day, stu_f, {"id": p["id"], "skip": "noclip"}); return "noclip"
    ctx = dict(p.get("ctx") or {}); ctx.setdefault("l", p.get("l") or "de"); dur = len(b) / 32000
    a = np.frombuffer(b, dtype=np.int16).astype(np.float32) / 32768.0
    sp = vad_speech(a)                                       # v21: нет голоса — не распознаём (клип остаётся)
    if sp is not None and sp < float(CFG.get("vad_min_s", 0.15)):
        VAD["skip"] += 1; pend_mark(day, stu_f, {"id": p["id"], "skip": "novoice", "sp": round(sp, 2)}); return "novoice"
    pr = prompt_for(ctx, live=True)
    with MLX: t0 = time.time(); text, W, ns = transcribe(a, ctx.get("l") or "de", prompt=pr, path=active_model()); ms = int((time.time() - t0) * 1000)
    text, W, loop = unloop_text(text, W); text, W = dehead(text, W)
    if not W or ns > 0.6 and all(w[3] < 0.5 for w in W) or HALLU.search(text) or (ns > 0.3 and only_prompt(W, pr)):
        pend_mark(day, stu_f, {"id": p["id"], "skip": "empty", "ns": round(ns, 3)})
        cp = clip_path(p["id"])                              # как на уроке раньше: пустая фраза не хранится
        if cp:
            try: os.remove(cp)
            except OSError: pass
        return "skip"
    rec = {"id": p["id"], "t": p.get("t") or now().isoformat(timespec="seconds"), "stu": p.get("stu") or "", "room": p.get("room") or "", "l": ctx.get("l") or "de",
           "ctx": {k: ctx.get(k) for k in ("page", "les", "ex", "kind", "items", "key", "task", "mode", "t0", "t1", "words") if ctx.get(k) not in (None, "", [])},
           "text": text, "words": W, "dur": round(dur, 2), "ms": ms, "f": features(W, dur), "eng": ENGINE["name"], "mdl": "ft" if AM["path"] else "base", "pr": 1 if pr else 0, "rec": 1}
    if loop: rec["loop"] = loop
    jl_write(day, rec["stu"], rec)
    try:
        v = night_verdict(fix_text(text, rec["l"], rec["stu"]), ctx)
        side_write("verdicts.jsonl", dict({"id": p["id"], "ex": ctx.get("ex", ""), "said": text[:300], "src": "night"}, **v))
    except Exception: traceback.print_exc()
    try: night_hits(day, stu_f, rec)
    except Exception: traceback.print_exc()
    pend_mark(day, stu_f, {"id": p["id"], "ok": 1, "ms": ms})
    return "ok"
def pend_pass():
    """Ночью перед переслухом: все фразы с уроков, которые ещё не распознаны. Урок или утро — пауза (доделается потом)."""
    todo = pend_todo()
    if not todo: return 0
    NIGHT["pending"] = len(todo); log(f"дневной проход: {len(todo)} фраз с уроков (модель урока)"); n = 0; t0 = time.time(); R = collections_counter()
    for day, stu_f, p in todo:
        if busy_now(90): log("дневной проход: урок — пауза"); break
        if not night_hours(): log("дневной проход: утро — продолжу ночью"); break
        try: R[pend_one(day, stu_f, p)] += 1; n += 1
        except Exception as e: NIGHT["err"] = str(e)[:200]; traceback.print_exc(); pend_mark(day, stu_f, {"id": p["id"], "skip": "err"})
        NIGHT["pending"] -= 1
    TODAY["at"] = 0; VAD["s"] = None                         # v21: VAD — только на время прохода
    log(f"дневной проход: готово {n} за {int(time.time() - t0)} с ({dict(R)})"); return n
def collections_counter():
    import collections; return collections.Counter()

# ---------------- поправки преподавателя и оценки страницы ----------------
def side_write(name, obj):
    with LOCK, open(os.path.join(BASE, name), "a", encoding="utf-8") as f: f.write(json.dumps(obj, ensure_ascii=False) + "\n")
def side_read(name):
    out = {}
    try:
        for line in open(os.path.join(BASE, name), encoding="utf-8"):
            try: o = json.loads(line); out[o["id"]] = {**out.get(o["id"], {}), **o}
            except Exception: pass
    except FileNotFoundError: pass
    return out
def day_items(day):
    d = os.path.join(DATA, day); R = []
    if not os.path.isdir(d): return R
    V_ = side_read("verdicts.jsonl"); FX = side_read("fixes.jsonl")
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".jsonl"): continue
        for line in open(os.path.join(d, fn), encoding="utf-8"):
            try: r = json.loads(line)
            except Exception: continue
            r["verdict"] = V_.get(r["id"]); r["fix"] = FX.get(r["id"]); r["clip"] = bool(clip_path(r["id"])); R.append(r)
    R.sort(key=lambda r: r["t"]); return R

# ---------------- письмо с вечерним отчётом (через Code.gs v25) ----------------
def mailer():
    while True:
        try:
            for day in sorted(os.listdir(REP))[-14:]:
                p = os.path.join(REP, day, "mail.json")
                if not os.path.isfile(p): continue
                m = json.load(open(p, encoding="utf-8"))
                if m.get("sent") or m.get("tries", 0) >= 60 or time.time() < m.get("next", 0): continue      # не ушло — повтор: 6 раз через 2 мин, дальше раз в час, до 60 раз
                if not SIG.get("endpoint") or not SIG.get("publishKey"): continue
                body = json.dumps({"token": SIG.get("token", ""), "type": "kernmail", "key": SIG["publishKey"], "day": day,
                                   "subject": m.get("subject", ""), "text": m.get("text", ""), "files": m.get("files", [])[:20]}).encode()
                ok, err = False, ""
                try:
                    with urllib.request.urlopen(urllib.request.Request(SIG["endpoint"], data=body, headers={"Content-Type": "text/plain;charset=utf-8"}), timeout=90) as r:
                        res = json.loads(r.read().decode() or "{}"); ok = bool(res.get("ok")); err = res.get("err", "")
                except Exception as e: err = str(e)[:120]
                m["tries"] = m.get("tries", 0) + 1; m["next"] = time.time() + (120 if m["tries"] < 6 else 3600)
                if ok: m["sent"] = now().isoformat(timespec="seconds"); log("письмо с отчётом за", day, "отправлено")
                else: m["err"] = err; log("⚠ письмо за", day, "не ушло:", err)
                json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        except Exception: traceback.print_exc()
        time.sleep(120)

def kern_get(since, acc=0):
    body = json.dumps({"token": SIG.get("token", ""), "type": "kernget", "key": SIG["publishKey"], "since": since, "acc": acc}).encode()
    with urllib.request.urlopen(urllib.request.Request(SIG["endpoint"], data=body, headers={"Content-Type": "text/plain;charset=utf-8"}), timeout=330) as r: return json.loads(r.read().decode() or "{}")
def cloud_pull(get=kern_get):         # v22: новые итоги домашних и журналы игр → cloud/; возвращает (строк, файлов) или None, если сервер ещё не умеет
    C = os.path.join(BASE, "cloud"); os.makedirs(os.path.join(C, "acc"), exist_ok=True); sp = os.path.join(C, "state.json")
    try: st = json.load(open(sp, encoding="utf-8"))
    except Exception: st = {}
    rp, seen = os.path.join(C, "results.jsonl"), set()
    if os.path.isfile(rp):
        for ln in open(rp, encoding="utf-8"):
            try: o = json.loads(ln); seen.add(o.get("sid") or str(o.get("at")))
            except Exception: pass
    rows = files = 0; since, a, t0 = int(st.get("rows", 0)), 0, 0; asince = int(st.get("acc", 0))
    for _ in range(40):               # строки — порциями по 300
        d = get(since, 10 ** 6)
        if not d.get("ok"): return None
        t0 = t0 or int(d.get("now", 0)); L = d.get("rows") or []
        with open(rp, "a", encoding="utf-8") as f:
            for r in L:
                k = r.get("sid") or str(r.get("at"))
                if k not in seen: seen.add(k); rows += 1; f.write(json.dumps(r, ensure_ascii=False) + "\n")
        if L: since = max(since, max(int(r.get("at", 0)) for r in L))
        if not d.get("more") or not L: break
    for _ in range(40):               # файлы учеников — сколько успел сервер, потом дальше с того же места
        d = get(max(asince, 1), a) if asince else get(0, a)
        if not d.get("ok"): return None
        for x in d.get("acc") or []:
            if x.get("k") in ("gl", "hwr") and re.fullmatch(r"acc_[\w-]+", str(x.get("f", ""))):
                p = os.path.join(C, "acc", f"{x['f']}__{x['k']}.json"); files += 1
                json.dump({"nick": x.get("nick", ""), "at": now().isoformat(timespec="seconds"), "data": x.get("data")}, open(p + ".tmp", "w", encoding="utf-8"), ensure_ascii=False); os.replace(p + ".tmp", p)
        a = int(d.get("next") or 0)
        if not a: break
    json.dump({"rows": since, "acc": t0 - 600000 if t0 else asince, "at": now().isoformat(timespec="seconds")}, open(sp, "w", encoding="utf-8")); return rows, files
def cloud_loop():
    last = 0; time.sleep(90)
    while True:
        try:
            if CFG.get("cloud", True) and SIG.get("endpoint") and SIG.get("publishKey") and night_hours() and time.time() - last > 20 * 3600:
                r = cloud_pull(); last = time.time() if r else time.time() - 17 * 3600      # сервер не готов — через 3 часа
                if r: log(f"домашки и игры: новых отчётов {r[0]}, файлов учеников {r[1]}")
        except Exception as e: last = time.time() - 19 * 3600; log("⚠ домашки и игры: не забрал:", str(e)[:120])
        time.sleep(600)

def sweep(today=None):               # v23: удаляет звук, который уже отработал; возвращает (файлов, байт). Тексты и разборы не трогает никогда
    """Речь преподавателя — через rec_days дней после урока, если кусок расшифрован. Фразы ученика — через rec_days дней, если ночь их уже переслушала;
    остаются поправки преподавателя (всегда) и фразы с надёжной меткой — на них учится распознавание (train_days). Необработанное ждёт до keep_days."""
    T = today or now(); d = lambda k, v: (T - datetime.timedelta(days=int(CFG.get(k, v)))).strftime("%Y-%m-%d")
    lim, limt, limk = d("rec_days", 3), d("train_days", 60), d("keep_days", 60); FX = side_read("fixes.jsonl"); n = size = 0
    def ids(day, ext):
        S = set(); dd = os.path.join(DATA, day)
        for fn in os.listdir(dd) if os.path.isdir(dd) else []:
            if fn.endswith(ext):
                for r in jl_read(os.path.join(dd, fn)): S.update([r.get("id")] + list(r.get("ids") or []))
        return S
    for root, ext in ((AUDIO, ".tchx"), (CLIPS, ".night")):
        for day in sorted(os.listdir(root)):
            dd = os.path.join(root, day)
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", day) or not os.path.isdir(dd) or day >= lim: continue      # .DS_Store и прочее — мимо (раньше уборка на нём падала)
            done, keep = ids(day, ext), set()
            if root == CLIPS and day >= limt:
                if not KL: continue
                try: keep = {s["clip"] for s in KL.samples(BASE, days={day})}
                except Exception: traceback.print_exc(); continue                                   # не знаем, что нужно, — не удаляем
            for fn in os.listdir(dd):
                i, p = fn.split(".")[0], os.path.join(dd, fn)
                if fn.startswith(".") or (root == CLIPS and (i in FX or i in keep)) or (i not in done and day >= limk): continue
                try: s = os.path.getsize(p); os.remove(p); n += 1; size += s
                except OSError: pass
            if not [f for f in os.listdir(dd) if f != ".DS_Store"]: shutil.rmtree(dd, ignore_errors=True)
    return n, size
def jl_read(p):
    for ln in open(p, encoding="utf-8", errors="ignore"):
        try: o = json.loads(ln)
        except ValueError: continue
        if isinstance(o, dict): yield o
def janitor():
    while True:
        try:
            if not (BOX["busy"] or NIGHT["busy"] or FT_PID()):
                n, s = sweep()
                if n: log(f"уборка: удалено {n} старых записей, {s / 1e6:.0f} МБ")
        except Exception: traceback.print_exc()
        time.sleep(6 * 3600)

# ---------------- v7: ночной переслух — «слух» учится сам, без ручных поправок ----------------
NIGHT = {"busy": False, "pending": 0, "done": 0, "err": "", "model": "", "last": "", "dl": 0.0, "dlp": None}
def hf_local(repo):
    if os.path.isdir(repo): return repo
    try:
        from huggingface_hub import snapshot_download
        p = snapshot_download(repo, local_files_only=True)
        return p if os.path.isfile(os.path.join(p, "config.json")) else None
    except Exception: return None
def night_model():
    """Модель ночного прохода (крупнее и медленнее дневной). Нет на диске — один раз скачивается в фоне (≈ 3 ГБ); пока — дневная."""
    m = CFG.get("night_model") or ""
    if not m or m == CFG["model"]: return CFG["model"]
    p = hf_local(m)
    if p: return p
    dp = NIGHT["dlp"]
    if (dp is None or dp.poll() is not None) and time.time() - NIGHT["dl"] > 12 * 3600:
        NIGHT["dl"] = time.time(); env = dict(os.environ, HF_HUB_OFFLINE="0")
        try:
            NIGHT["dlp"] = subprocess.Popen([sys.executable, "-c", f"from huggingface_hub import snapshot_download as s; s({m!r})"], env=env,
                                            stdout=open(os.path.join(BASE, "logs", "night_download.log"), "a"), stderr=subprocess.STDOUT)
            log("скачиваю модель для ночного переслуха:", m)
        except Exception as e: log("⚠ не скачать", m, e)
    return CFG["model"]
def clip_pcm(cid):
    p = clip_path(cid)
    if not p: return None
    tmp = None
    try:
        if p.endswith(".m4a"):
            tmp = p[:-4] + ".night.wav"
            subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", p, tmp], check=True, capture_output=True, timeout=60); p = tmp
        with wave.open(p) as w: return w.readframes(w.getnframes()) if w.getframerate() == 16000 and w.getsampwidth() == 2 else None
    except Exception: return None
    finally:
        if tmp and os.path.exists(tmp): os.remove(tmp)
def rd_text(day, stu, recs):
    c0, c1 = (recs[0].get("ctx") or {}).get("t0"), (recs[-1].get("ctx") or {}).get("t1")
    if not c0 or not c1: return ""
    p = os.path.join(DATA, day, slug(stu) + ".rdlog")
    if not os.path.isfile(p) or not KL: return ""
    return " ".join(o.get("text", "") for o in sorted(KL.jl(p), key=lambda o: o.get("at", 0)) if c0 - 1500 <= o.get("at", 0) <= c1 + 5000)[:600]
def night_todo(max_days=7):
    days = sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)], reverse=True)[:max_days] if os.path.isdir(DATA) else []
    out = []
    for day in days:                                         # сначала сегодня — к вечернему разбору
        dd = os.path.join(DATA, day)
        for fn in sorted(os.listdir(dd)):
            if not fn.endswith(".jsonl"): continue
            done = set()
            for o in KL.jl(os.path.join(dd, fn[:-6] + ".night")): done.update(o.get("ids") or [o.get("id")])
            R = [r for r in KL.jl(os.path.join(dd, fn)) if r.get("id") and r["id"] not in done and r.get("eng", "mlx") == "mlx"]
            if R: out += [(day, fn[:-6], g) for g in KL.groups(R)]
    return out
def night_one(day, stu_f, G, path):
    import numpy as np
    gid = G[0]["id"]; PCM = []
    for i, r in enumerate(G):
        b = clip_pcm(r["id"])
        if b is None:
            jl_night(day, stu_f, {"id": gid, "ids": [x["id"] for x in G], "skip": "noclip"}); return
        if i:                                                # пауза между обрывками — как была, но не длиннее 0,6 с
            gap = max(0.15, min(0.6, KL.start_end(r)[0] - KL.start_end(G[i - 1])[1])); PCM.append(b"\x00\x00" * int(16000 * gap))
        PCM.append(b)
    pcm = b"".join(PCM); a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    l = G[0].get("l") or "de"; ctx = dict(G[0].get("ctx") or {}, l=l); pr = prompt_for(ctx); inf = {}
    with MLX: text, W, ns = transcribe(a, l, prompt=pr, path=path, night=True, info=inf)
    text, W, loop = unloop_text(text, W); text, W = dehead(text, W)
    if pr and only_prompt(W, pr): text, W = "", []
    off = 0.0; DW = []
    for i, r in enumerate(G):                                # слова урока по всей склейке (время — от начала склейки)
        if i: off += max(0.15, min(0.6, KL.start_end(r)[0] - KL.start_end(G[i - 1])[1])) + G[i - 1].get("dur", 0)
        DW += [[w[0], round(w[1] + off, 2), round(w[2] + off, 2), w[3]] for w in r.get("words") or []]
    o = {"id": gid, "ids": [x["id"] for x in G], "t": now().isoformat(timespec="seconds"), "stu": G[0].get("stu", ""), "l": l, "ex": ctx.get("ex", ""), "les": ctx.get("les", ""),
         "dur": round(len(a) / 16000, 2), "day": " ".join(x.get("text", "") for x in G), "dw": DW, "night": text, "nw": W, "ns": round(ns, 3),
         "m": os.path.basename(str(inf.get("model", ""))) or "", "pw": len(ctx.get("words") or []), "pw_list": (ctx.get("words") or [])[:40], "rd": rd_text(day, G[0].get("stu", ""), G)}
    pn = KL.mean_p(W)
    if len(a) >= 16000 * 0.6 and (pn < 0.5 or not W):        # может, это по-русски / по-украински? — распознать без языка
        i2 = {}
        with MLX: t2, W2, _ = transcribe(a, None, path=path, night=True, info=i2)
        if i2.get("lang") in KL.SLAV and i2.get("lang") != l and KL.mean_p(W2) > pn: o.update(lang=i2["lang"], l1=t2, pl1=KL.mean_p(W2))
    if len(G) > 1: clip_save(gid + "_g", pcm, pack=True); o["clip"] = gid + "_g"
    jl_night(day, stu_f, o)
def jl_night(day, stu_f, o):
    with LOCK, open(os.path.join(DATA, day, stu_f + ".night"), "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
def night_loop():
    while True:
        time.sleep(60)
        if not night_hours() or NIGHT["busy"] or not KL or not ENGINE["ready"] or ENGINE["name"] != "mlx" or FT_PID() or busy_now(60 * float(CFG.get("night_idle_min", 20))): continue
        try:
            if pend_todo():                                  # v20: сначала фразы с уроков, которые днём только записаны
                NIGHT["busy"] = True; NIGHT["model"] = "урок"
                try: pend_pass()
                finally:
                    NIGHT["busy"] = False
                    with MLX: unload_whisper()               # перед ночной (крупной) моделью — освободить память
                if not night_hours() or busy_now(90) or pend_todo(): continue
            todo = night_todo(); NIGHT["pending"] = sum(len(g) for _, _, g in todo)
            if not todo:
                if not busy_now(90): pack_wavs(CLIPS, lambda: busy_now(90) or not night_hours())      # v20: сжать клипы дня
                continue
            path = night_model()
            if path == CFG["model"] and NIGHT["dlp"] is not None and NIGHT["dlp"].poll() is None: continue      # ночная модель ещё качается — подождём её
            NIGHT["busy"] = True; NIGHT["model"] = os.path.basename(path.rstrip("/")) if os.path.isdir(path) else path
            log(f"ночной переслух: {NIGHT['pending']} фраз, модель {NIGHT['model']}"); n = 0; t0 = time.time()
            for day, stu_f, G in todo:
                if busy_now(90): log("ночной переслух: урок — пауза"); break
                if not night_hours(): log("ночной переслух: утро — продолжу ночью"); break
                try: night_one(day, stu_f, G, path); n += len(G)
                except Exception as e: NIGHT["err"] = str(e)[:200]; traceback.print_exc(); jl_night(day, stu_f, {"id": G[0]["id"], "ids": [x["id"] for x in G], "skip": "err"})
                NIGHT["pending"] -= len(G)
            NIGHT["done"] += n; NIGHT["last"] = now().isoformat(timespec="seconds")
            log(f"ночной переслух: готово {n} фраз за {int(time.time() - t0)} с")
        except Exception as e: NIGHT["err"] = str(e)[:200]; traceback.print_exc()
        finally:
            NIGHT["busy"] = False
            if not busy_now(90):
                with MLX: unload_whisper()                   # ночная модель большая — память освобождается сразу

# ---------------- v7: дообучение Whisper (tools/finetune.py, отдельный процесс) ----------------
FTL = os.path.join(MODEL, "ft.lock"); FT = {"at": 0.0, "p": None}
def FT_PID():
    try: pid = int(open(FTL).read().strip() or 0)
    except Exception: return 0
    try: os.kill(pid, 0); return pid
    except Exception:
        try: os.remove(FTL)
        except Exception: pass
        return 0
def ft_stop(why):
    pid = FT_PID()
    if pid:
        try: os.kill(pid, 15); log("дообучение остановлено:", why)
        except Exception: pass
def ft_loop():
    script = next((p for p in (os.path.join(BASE, "tools", "finetune.py"), os.path.join(BASE, "finetune.py")) if os.path.isfile(p)), None)
    while True:
        time.sleep(300)
        try:
            if FT_PID() and not night_hours(): ft_stop("утро"); continue
            if not script or not CFG.get("ft") or ENGINE["name"] != "mlx" or FT_PID() or NIGHT["busy"] or NIGHT["pending"]: continue
            if not night_hours() or busy_now(60 * float(CFG.get("ft_idle_min", 60))) or time.time() - FT["at"] < 6 * 3600: continue
            FT["at"] = time.time()
            with MLX: unload_whisper()
            if LLM["m"] is not None:
                with MLX: LLM["m"] = LLM["tok"] = None
            FT["p"] = subprocess.Popen([sys.executable, script, BASE], cwd=BASE, stdout=open(os.path.join(BASE, "logs", "finetune.log"), "a"), stderr=subprocess.STDOUT)
            log("дообучение: запущено (решит само, хватает ли фраз) — журнал logs/finetune.log")
        except Exception: traceback.print_exc()

# ---------------- v14 (17.12): грань ошибки — переобучение раз в сутки ночью (секунды, stdlib, отдельный процесс) ----------------
def facet_loop():
    script = next((p for p in (os.path.join(BASE, "tools", "facet_train.py"), os.path.join(BASE, "facet_train.py")) if os.path.isfile(p)), None)
    last = 0.0
    while True:
        time.sleep(900)
        try:
            if not CFG.get("facet") or not script or not night_hours() or busy_now(60 * 30) or time.time() - last < 20 * 3600: continue
            last = time.time()
            r = subprocess.run([sys.executable, script, BASE], cwd=BASE, capture_output=True, text=True, timeout=600)
            out = (r.stdout or r.stderr or "").strip().splitlines(); log(out[-1] if out else "грань ошибки: —")
        except Exception: traceback.print_exc()

# ---------------- v10 (16.12): произношение по звукам (tools/pron.py, отдельный процесс; этап 6 плана, шаг 1) ----------------
# Ночью (22–9, night_hours), когда Mac свободен (как ночной переслух) и не идут переслух / расшифровка / дообучение: pron.py оценивает слова учеников по звукам.
# Нужны torch и transformers — ставятся сами один раз (bin/uv в venv), модель звуков качается сама (≈1,2 ГБ). Урок начался — процесс останавливается.
PR = {"p": None, "at": 0.0, "inst": 0.0, "ok": None, "err": ""}
def pron_deps():
    if PR["ok"]: return True
    r = subprocess.run([sys.executable, "-c", "import torch, transformers"], capture_output=True)
    PR["ok"] = r.returncode == 0
    if PR["ok"] or time.time() - PR["inst"] < 24 * 3600: return PR["ok"]
    PR["inst"] = time.time(); uv = os.path.join(BASE, "bin", "uv")
    cmd = [uv, "pip", "install", "--python", sys.executable, "-q", "torch", "transformers"] if os.path.isfile(uv) else [sys.executable, "-m", "pip", "install", "-q", "torch", "transformers"]
    log("произношение: ставлю torch и transformers (один раз)…")
    env = dict(os.environ, UV_CACHE_DIR=os.path.join(BASE, ".uvcache"))
    try: r = subprocess.run(cmd, capture_output=True, timeout=3600, env=env); PR["err"] = r.stderr.decode(errors="ignore")[-300:] if r.returncode else ""
    except Exception as e: PR["err"] = str(e)[:200]
    PR["ok"] = subprocess.run([sys.executable, "-c", "import torch, transformers"], capture_output=True).returncode == 0
    log("произношение: библиотеки", "готовы" if PR["ok"] else "не встали: " + PR["err"][-160:]); return PR["ok"]
def pron_loop():
    script = next((p for p in (os.path.join(BASE, "tools", "pron.py"), os.path.join(BASE, "pron.py")) if os.path.isfile(p)), None)
    while True:
        time.sleep(300)
        try:
            p = PR["p"]
            if p is not None and p.poll() is None:
                if busy_now(90): p.terminate(); log("произношение: урок — остановлено")
                elif not night_hours(): p.terminate(); log("произношение: утро — остановлено, продолжу ночью")
                continue
            if not script or not CFG.get("pron", True) or FT_PID() or NIGHT["busy"] or BOX["busy"] or NIGHT["pending"] or BOX["pending"]: continue
            if not night_hours() or busy_now(60 * float(CFG.get("night_idle_min", 20))) or time.time() - PR["at"] < 3 * 3600: continue
            if disk_check()["level"] != "ok" or not pron_deps(): continue
            PR["at"] = time.time()
            if ENGINE["name"] == "mlx":
                with MLX: unload_whisper()
            env = dict(os.environ, HF_HUB_OFFLINE="0")
            PR["p"] = subprocess.Popen([sys.executable, script, BASE], cwd=BASE, env=env, stdout=open(os.path.join(BASE, "logs", "pron.log"), "a"), stderr=subprocess.STDOUT)
            log("произношение: запущено — журнал logs/pron.log")
        except Exception: traceback.print_exc()

# ---------------- v11 (16.12): «Начитка» — голос преподавателя для Sprich-Stimme ----------------
# Фразы — stimme/lines_<язык>.txt («id<TAB>фраза», подобраны по звукам: tools/kern_hear/stimme_lines.py). Запись — без шумодава и автогромкости,
# с частотой микрофона (обычно 48 кГц), без потерь: stimme/<язык>/<id>.m4a (ALAC; без afconvert — .wav) + stimme/<язык>/meta.jsonl.
# Решение преподавателя 16.12: по 5 минут в день; голос дообучается из открытой модели (проба — ~30 мин речи, хороший — 1–2 ч).
STIMME = os.path.join(BASE, "stimme")
def st_lines(l):
    try: return [ln.rstrip("\n").split("\t", 1) for ln in open(os.path.join(STIMME, f"lines_{l}.txt"), encoding="utf-8") if "\t" in ln]
    except OSError: return []
def st_meta(l):
    out = {}
    try:
        for ln in open(os.path.join(STIMME, l, "meta.jsonl"), encoding="utf-8"):
            try: o = json.loads(ln); out[o["id"]] = o
            except Exception: pass
    except OSError: pass
    return out
def st_state(l):
    M = st_meta(l); L = st_lines(l); d = today()
    rec = [o for o in M.values() if not o.get("skip")]
    nxt = [{"id": i, "text": t} for i, t in L if i not in M][:12]
    return {"ok": True, "l": l, "next": nxt, "lines": len(L), "done": len(rec), "skip": sum(1 for o in M.values() if o.get("skip")),
            "sec": round(sum(o.get("sec", 0) for o in rec)), "today": round(sum(o.get("sec", 0) for o in rec if str(o.get("t", "")).startswith(d))),
            "days": len({str(o.get("t", ""))[:10] for o in rec}), "goal_try": 1800, "goal_good": 5400}
def st_save(l, sid, pcm, sr):
    import wave
    d = os.path.join(STIMME, l); os.makedirs(d, exist_ok=True); wav = os.path.join(d, sid + ".wav")
    with wave.open(wav, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm)
    if shutil.which("afconvert"):
        try: subprocess.run(["afconvert", "-f", "m4af", "-d", "alac", wav, wav[:-4] + ".m4a"], check=True, capture_output=True, timeout=60); os.remove(wav); return sid + ".m4a"
        except Exception: pass
    return sid + ".wav"

def stimme_loop():
    """v12 (16.12, просьба преподавателя): напоминание о начитке — письмом на тот же адрес, что и отчёты (через mailer), в 21:00,
    только если сегодня начитано меньше 5 минут. Mac спал в 21:00 — письмо уйдёт, когда проснётся (до полуночи). kern.json: stimme_remind (true/false), stimme_remind_at (час)."""
    time.sleep(20)
    while True:
        try:
            if CFG.get("stimme_remind", True) and now().hour >= int(CFG.get("stimme_remind_at", 21)) and st_lines("de"):
                d = os.path.join(REP, today() + "-stimme"); mp = os.path.join(d, "mail.json")
                S = {l: st_state(l) for l in ("de", "en")}; tsec = sum(x["today"] for x in S.values())
                if not os.path.exists(mp) and tsec < 300:
                    mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
                    L = [f"Сегодня начитано {mm(tsec)} из 5:00.", "", "Откройте на Mac (Safari или Chrome): http://127.0.0.1:9010/stimme",
                         "Пробел — начать и закончить фразу; запись сохраняется сама.", ""]
                    for l, nm in (("de", "Немецкий"), ("en", "Английский")):
                        x = S[l]; left = max(0, x["goal_try"] - x["sec"])
                        L.append(f"{nm}: всего {round(x['sec'] / 60)} мин, фраз {x['done']} из {x['lines']}" +
                                 (f"; до первой пробы голоса — ещё ≈ {int(-(-left // 60))} мин" if left else "; на первую пробу голоса уже хватает"))
                    os.makedirs(d, exist_ok=True)
                    json.dump({"subject": "🎙 5 минут начитки", "text": "\n".join(L), "files": [], "sent": False}, open(mp, "w", encoding="utf-8"), ensure_ascii=False)
                    log("начитка: напоминание — письмом")
        except Exception: traceback.print_exc()
        time.sleep(300)

# ---------------- HTTP ----------------
class H(http.server.BaseHTTPRequestHandler):
    server_version = "SprichKern/1"
    def log_message(self, *a): pass
    def cors(self):
        o = self.headers.get("Origin", "")
        if o in CFG["origins"] or o.startswith("http://127.0.0.1") or o.startswith("http://localhost"):
            self.send_header("Access-Control-Allow-Origin", o); self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Private-Network", "true")
    def ok_origin(self):
        o = self.headers.get("Origin", "")
        return not o or o in CFG["origins"] or o.startswith("http://127.0.0.1:%d" % CFG["port"]) or o.startswith("http://localhost:%d" % CFG["port"])
    def send(self, code, obj, ctype="application/json; charset=utf-8"):
        b = obj if isinstance(obj, bytes) else (obj.encode() if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False).encode())
        self.send_response(code); self.cors(); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Kern"); self.send_header("Access-Control-Max-Age", "600"); self.end_headers()
    def body(self, limit=4_000_000):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit: raise ValueError("big")
        return self.rfile.read(n)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        if u.path in ("/", "/health"):
            if STATS["day"] != today(): STATS.update(day=today(), sec=0.0, n=0)
            rec_mode = not live_asr(); ts = today_stats() if rec_mode else {"min": round(STATS["sec"] / 60, 1), "n": STATS["n"]}
            return self.send(200, {"v": V, "mode": "rec" if rec_mode else "live", "engine": ENGINE["name"], "model": CFG["model"], "ready": ENGINE["ready"] or rec_mode, "err": ENGINE["err"], "queue": JOBS.qsize(), "llm": CFG.get("llm") if LLM["m"] is not None else "", "loaded": WH["loaded"],
                                   "night": {k: NIGHT[k] for k in ("busy", "pending", "done", "err", "model", "last")}, "ft": {"run": bool(FT_PID()), "active": AM["info"].get("path", ""), "since": AM["info"].get("since", ""), "wer": AM["info"].get("wer")},
                                   "today": ts, "disk": {k: disk_check()[k] for k in ("free", "level")},
                                   "pron": {"run": bool(PR["p"] is not None and PR["p"].poll() is None), "deps": PR["ok"], "last": PR["at"] and datetime.datetime.fromtimestamp(PR["at"]).isoformat(timespec="minutes"), "err": PR["err"][-120:]},
                                   "box": (box_day() or {"ev": BOX["ev"], "min": round(BOX["sec"] / 60, 1), "tapes": BOX["tapes"], "pending": BOX["pending"], "done": BOX["done"], "busy": BOX["busy"], "err": BOX["err"]})})
        if u.path == "/kern": return self.send(200, open(os.path.join(BASE, "review.html"), encoding="utf-8").read(), "text/html; charset=utf-8")
        if u.path == "/stimme":
            p = os.path.join(BASE, "stimme.html")
            return self.send(200, open(p, encoding="utf-8").read() if os.path.isfile(p) else "<p>stimme.html нет</p>", "text/html; charset=utf-8")
        if u.path == "/stimme/state": return self.send(200, st_state("en" if (q.get("l") or ["de"])[0] == "en" else "de"))
        if u.path == "/days": return self.send(200, sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)], reverse=True)[:60])
        if u.path == "/items": return self.send(200, day_items((q.get("d") or [today()])[0][:10]))
        if u.path.startswith("/clip/"):
            p = clip_path(re.sub(r"[^\w-]", "", u.path[6:]))
            if not p: return self.send(404, {"ok": False})
            return self.send(200, open(p, "rb").read(), "audio/mp4" if p.endswith(".m4a") else "audio/wav")
        if u.path == "/facet":
            if KF is None: return self.send(200, {"ok": False, "err": "нет facet_train.py"})
            g = lambda n: (q.get(n) or [""])[0][:600]
            try: return self.send(200, KF.guess(BASE, g("said"), g("key"), g("ex"), g("lvl")))
            except Exception as e: return self.send(200, {"ok": False, "err": str(e)[:200]})
        if u.path == "/model":
            p = os.path.join(MODEL, "hear_model.json")
            return self.send(200, open(p, encoding="utf-8").read() if os.path.isfile(p) else "{}")
        self.send(404, {"ok": False})
    def do_POST(self):
        if not self.ok_origin(): return self.send(403, {"ok": False, "err": "origin"})
        u = urllib.parse.urlparse(self.path)
        try:
            if u.path in ("/hear", "/warm", "/hint", "/rdlog", "/journal"): touch()
            if u.path in ("/stimme/rec", "/stimme/skip"):            # v11: начитка голоса преподавателя
                q = urllib.parse.parse_qs(u.query); l = "en" if (q.get("l") or ["de"])[0] == "en" else "de"; sid = re.sub(r"[^\w-]", "", (q.get("id") or [""])[0])[:20]
                text = dict((i, t) for i, t in st_lines(l)).get(sid)
                if not text: return self.send(400, {"ok": False, "err": "id"})
                o = {"id": sid, "text": text, "t": now().isoformat(timespec="seconds")}
                if u.path == "/stimme/skip": o["skip"] = True
                else:
                    if disk_check()["level"] == "stop": return self.send(507, {"ok": False, "err": "disk"})
                    sr = int(self.headers.get("X-SR") or 48000)
                    if not 16000 <= sr <= 96000: return self.send(400, {"ok": False, "err": "sr"})
                    pcm = self.body(sr * 2 * 31)
                    if len(pcm) < sr * 2 * 0.5: return self.send(400, {"ok": False, "err": "len"})
                    o.update(file=st_save(l, sid, pcm, sr), sec=round(len(pcm) / (2 * sr), 2), sr=sr, peak=float(self.headers.get("X-Peak") or 0))
                os.makedirs(os.path.join(STIMME, l), exist_ok=True)
                with LOCK, open(os.path.join(STIMME, l, "meta.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
                return self.send(200, st_state(l))
            if u.path == "/tape":                                    # v8: речь преподавателя / «Итог урока» — сохранить, расшифровать ночью
                pcm = self.body(16000 * 2 * 200)
                ctx = {}
                try: ctx = json.loads(base64.b64decode(self.headers.get("X-Kern", "")).decode("utf-8") or "{}")
                except Exception: pass
                kind = "debrief" if ctx.get("kind") == "debrief" else "speech"
                if kind == "speech": touch()
                if len(pcm) < 16000 * 2 * 0.3 or len(pcm) > 16000 * 2 * 190: return self.send(400, {"ok": False, "err": "len"})
                tid = now().strftime("%Y-%m-%d_%H%M%S") + "_t" + uuid.uuid4().hex[:6]; stu = str(ctx.get("stu") or "")[:40]
                if not tape_save(tid, pcm): return self.send(507, {"ok": False, "err": "disk"})
                rec = {"id": tid, "t": now().isoformat(timespec="seconds"), "at": int(time.time() * 1000), "stu": stu, "kind": kind, "dur": round(len(pcm) / 32000, 2),
                       "ctx": {k: ctx[k] for k in ("room", "sess", "page", "ex", "les", "kind", "t0", "t1", "pages", "min", "item", "mode") if k in ctx}}
                dd = os.path.join(DATA, today()); os.makedirs(dd, exist_ok=True)
                with LOCK, open(os.path.join(dd, slug(stu) + ".tch"), "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                box_day(); BOX["sec"] += rec["dur"]; BOX["tapes"] += 1
                return self.send(200, {"ok": True, "id": tid})
            if u.path == "/journal":                                 # v8: журнал урока (box.js) — события пачкой
                if disk_check()["level"] == "stop": return self.send(507, {"ok": False, "err": "disk"})
                d = json.loads(self.body(2_000_000) or b"{}"); stu = str(d.get("stu") or "")[:40]; L = d.get("ev") or []
                if not isinstance(L, list): return self.send(400, {"ok": False})
                dd = os.path.join(DATA, today()); os.makedirs(dd, exist_ok=True); base = {"stu": stu, "room": str(d.get("room") or "")[:40], "sess": str(d.get("sess") or "")[:60]}
                with LOCK, open(os.path.join(dd, slug(stu) + ".jrnl"), "a", encoding="utf-8") as f:
                    for e in L[:600]:
                        if isinstance(e, dict): f.write(json.dumps(dict(base, **{k: v for k, v in e.items() if isinstance(k, str) and len(k) < 20}), ensure_ascii=False)[:3000] + "\n")
                box_day(); BOX["ev"] += min(len(L), 600)
                return self.send(200, {"ok": True, "n": min(len(L), 600)})
            if u.path == "/hear" and not live_asr():                # v20: на уроке — только запись (распознаёт ночь)
                pcm = self.body()
                if len(pcm) < 16000 * 2 * 0.3 or len(pcm) > 16000 * 2 * 30: return self.send(400, {"ok": False, "err": "len"})
                ctx = {}
                try: ctx = json.loads(base64.b64decode(self.headers.get("X-Kern", "")).decode("utf-8") or "{}")
                except Exception: pass
                return self.send(200, pend_save(pcm, ctx))
            if u.path == "/hear":
                if not ENGINE["ready"]: return self.send(503, {"ok": False, "err": ENGINE["err"] or "loading"})
                pcm = self.body()
                if len(pcm) < 16000 * 2 * 0.3 or len(pcm) > 16000 * 2 * 30: return self.send(400, {"ok": False, "err": "len"})
                ctx = {}
                try: ctx = json.loads(base64.b64decode(self.headers.get("X-Kern", "")).decode("utf-8") or "{}")
                except Exception: pass
                if JOBS.qsize() >= CFG["queue_max"]: return self.send(429, {"ok": False, "err": "busy"})
                job = {"pcm": pcm, "ctx": ctx, "at": time.time(), "ev": threading.Event(), "res": None}
                JOBS.put(job); job["ev"].wait(40)
                return self.send(200, job["res"] or {"ok": False, "err": "timeout"})
            d = json.loads(self.body(200_000) or b"{}")
            if u.path == "/hint": return self.send(200, llm_hint(d))
            if u.path == "/warm":
                if not live_asr(): return self.send(200, {"ok": True, "loaded": False, "mode": "rec"})      # v20: днём модель не грузим
                threading.Thread(target=warm, daemon=True).start(); return self.send(200, {"ok": True, "loaded": WH["loaded"]})
            if u.path == "/rdlog" and d.get("text"):                 # v5: что расслышал 📖 (браузер ученика) — для поправок 📖 (train.py)
                o = {"t": now().isoformat(timespec="seconds"), "at": int(d.get("at") or time.time() * 1000), "stu": str(d.get("stu") or "")[:40], "l": str(d.get("l") or "de")[:5],
                     "ex": str(d.get("ex") or "")[:20], "text": str(d["text"])[:400], "c": round(float(d.get("c") or 0), 3)}
                dd = os.path.join(DATA, today()); os.makedirs(dd, exist_ok=True)
                with LOCK, open(os.path.join(dd, slug(o["stu"]) + ".rdlog"), "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
                return self.send(200, {"ok": True})
            if u.path == "/hintlog" and d.get("w"):                  # v6: подсказки 💭 — показано / ученик потом сказал сам (train.py → выученное и итог)
                o = {"t": now().isoformat(timespec="seconds"), "at": int(d.get("at") or time.time() * 1000), "stu": str(d.get("stu") or "")[:40], "ev": "hit" if d.get("ev") == "hit" else "show",
                     "w": str(d["w"])[:40], "s": d.get("s") if d.get("s") in ("ai", "k", "both") else "k", "task": str(d.get("task") or "")[:120]}
                dd = os.path.join(DATA, today()); os.makedirs(dd, exist_ok=True)
                with LOCK, open(os.path.join(dd, slug(o["stu"]) + ".hint"), "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
                return self.send(200, {"ok": True})
            if u.path == "/verdict" and d.get("id"):
                side_write("verdicts.jsonl", {k: d[k] for k in ("id", "v", "ex", "item", "key", "fill", "near", "said") if k in d}); return self.send(200, {"ok": True})
            if u.path == "/fix" and d.get("id"):
                o = {"id": re.sub(r"[^\w-]", "", d["id"]), "at": now().isoformat(timespec="seconds")}
                if "actual" in d: o["actual"] = str(d["actual"])[:400]
                if "ok" in d: o["ok"] = bool(d["ok"])
                if "note" in d: o["note"] = str(d["note"])[:300]
                side_write("fixes.jsonl", o); return self.send(200, {"ok": True})
        except Exception as e:
            return self.send(400, {"ok": False, "err": str(e)[:120]})
        self.send(404, {"ok": False})

class TS(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True; allow_reuse_address = True

if __name__ == "__main__":
    log(f"Sprich-Kern · Слух v{V}: 127.0.0.1:{CFG['port']}, папка {BASE}")
    threading.Thread(target=load_engine, daemon=True).start()
    threading.Thread(target=worker, daemon=True).start()
    threading.Thread(target=mailer, daemon=True).start()
    threading.Thread(target=cloud_loop, daemon=True).start()
    threading.Thread(target=janitor, daemon=True).start()
    threading.Thread(target=llm_janitor, daemon=True).start()
    threading.Thread(target=whisper_janitor, daemon=True).start()
    threading.Thread(target=night_loop, daemon=True).start()
    threading.Thread(target=ft_loop, daemon=True).start()
    threading.Thread(target=facet_loop, daemon=True).start()
    threading.Thread(target=tape_loop, daemon=True).start()
    threading.Thread(target=pron_loop, daemon=True).start()
    threading.Thread(target=stimme_loop, daemon=True).start()
    def self_reload():            # v4: обновили hear.py (Claude кладёт новый файл в папку) — выходим, launchd запускает новую версию сам
        me = os.path.abspath(__file__); t0 = os.path.getmtime(me)
        while True:
            time.sleep(30)
            try:
                if os.path.getmtime(me) != t0 and JOBS.empty() and not LLM["busy"] and not NIGHT["busy"]:
                    compile(open(me, encoding="utf-8").read(), me, "exec")      # битый файл — не перезапускаемся
                    log("hear.py обновлён — перезапуск"); os._exit(0)
            except SyntaxError as e: log("⚠ новый hear.py с ошибкой, остаюсь на старом:", e); t0 = os.path.getmtime(me)
            except Exception: pass
    threading.Thread(target=self_reload, daemon=True).start()
    TS(("127.0.0.1", int(CFG["port"])), H).serve_forever()
