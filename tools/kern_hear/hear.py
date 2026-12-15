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
  GET  /clip/<id>              → звук фразы;   GET /items?d=ГГГГ-ММ-ДД  → фразы дня;   POST /fix {id, actual|ok}
  GET  /model                  → model/hear_model.json — что Sprich-Kern выучил (поправки «слуха», профили учеников)

Письмо с вечерним отчётом: файл reports/<день>/mail.json (пишет вечерний разбор) — этот сервер отправляет его через Code.gs (type kernmail, v25).
"""
import base64, datetime, http.server, io, json, os, queue, re, shutil, socketserver, subprocess, sys, threading, time, traceback, urllib.parse, urllib.request, uuid, wave

V = 6
BASE = os.path.dirname(os.path.abspath(__file__))
DATA, CLIPS, REP, MODEL = (os.path.join(BASE, d) for d in ("data", "clips", "reports", "model"))
for d in (DATA, CLIPS, REP, MODEL): os.makedirs(d, exist_ok=True)
CFG = {"port": 9010, "model": "mlx-community/whisper-large-v3-turbo", "llm": "mlx-community/Qwen2.5-1.5B-Instruct-4bit", "llm_idle_min": 20, "origins": ["https://sprichdeutsch2027.github.io"], "keep_days": 60, "queue_max": 8}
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

# ---------------- распознаватель ----------------
ENGINE = {"name": "", "ready": False, "err": ""}
def load_engine():
    try:
        import mlx_whisper  # Apple Silicon
        ENGINE.update(name="mlx", mod=mlx_whisper)
    except Exception as e1:
        try:
            from faster_whisper import WhisperModel   # запасной (Intel / Linux, для проверки)
            ENGINE.update(name="faster", mod=WhisperModel(CFG.get("fw_model", "small"), device="cpu", compute_type="int8"))
        except Exception as e2:
            ENGINE.update(err=f"нет распознавателя: {e1}; {e2}"); log("⚠", ENGINE["err"]); return
    ENGINE["ready"] = True; log("слух готов:", ENGINE["name"], CFG["model"] if ENGINE["name"] == "mlx" else CFG.get("fw_model", "small"), "(модель грузится при первой фразе / /warm)")

# v3 (15.12): «слух» не держит модель в памяти весь день — грузит при первой фразе урока (или /warm, когда видеоурок включает слушание)
# и выгружает после простоя (whisper_idle_min, 20 мин): на Mac с 8 ГБ памяти в остальное время он почти ничего не занимает.
WH = {"loaded": False, "at": 0.0}
def warm():
    if WH["loaded"] or not ENGINE["ready"]: return
    import numpy as np
    with MLX:
        if WH["loaded"]: return
        t0 = time.time(); transcribe(np.zeros(16000, dtype=np.float32), "de"); WH["loaded"] = True; WH["at"] = time.time()
    log(f"модель распознавания загружена за {time.time() - t0:.1f} с")
def whisper_janitor():
    while True:
        time.sleep(60)
        if WH["loaded"] and ENGINE["name"] == "mlx" and time.time() - WH["at"] > 60 * float(CFG.get("whisper_idle_min", 20)) and JOBS.empty():
            with MLX:
                try:
                    from mlx_whisper.transcribe import ModelHolder; ModelHolder.model = None; ModelHolder.model_path = None
                    import gc, mlx.core as mx; gc.collect(); (getattr(mx, "clear_cache", None) or mx.metal.clear_cache)()
                except Exception: traceback.print_exc()
                WH["loaded"] = False
            log("модель распознавания выгружена (простой) — память свободна")

HALLU = re.compile(r"untertitel|amara\.org|vielen dank (fürs|für's) zuschauen|thank(s| you) for watching|subscribe|copyright|www\.|\.com\b|♪", re.I)
FILL = re.compile(r"^(äh+m*|ähm+|öhm|ehm+|hm+|mhm|uh+m*|um+|er+m*|erm|aha)$", re.I)
def transcribe(a, lang):
    if ENGINE["name"] == "mlx":
        r = ENGINE["mod"].transcribe(a, path_or_hf_repo=CFG["model"], language=lang, word_timestamps=True, temperature=0.0,
                                     condition_on_previous_text=False, no_speech_threshold=0.6, verbose=None)
        segs = r.get("segments", [])
        W = [[w["word"].strip(), round(w["start"], 2), round(w["end"], 2), round(float(w.get("probability", 1)), 3)] for s in segs for w in s.get("words", [])]
        ns = max([s.get("no_speech_prob", 0) for s in segs] or [0])
        return (r.get("text") or "").strip(), W, ns
    m = ENGINE["mod"]; segs, info = m.transcribe(a, language=lang, word_timestamps=True, beam_size=5, temperature=0.0, condition_on_previous_text=False, vad_filter=False)
    segs = list(segs)
    W = [[w.word.strip(), round(w.start, 2), round(w.end, 2), round(float(w.probability), 3)] for s in segs for w in (s.words or [])]
    return " ".join(s.text.strip() for s in segs).strip(), W, max([s.no_speech_prob for s in segs] or [0])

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
    if not CFG.get("llm"): return {"ok": False, "err": "off"}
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
    d = os.path.join(DATA, day); os.makedirs(d, exist_ok=True)
    with LOCK, open(os.path.join(d, slug(stu) + ".jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
def clip_save(cid, pcm):
    day = cid[:10]; d = os.path.join(CLIPS, day); os.makedirs(d, exist_ok=True); wav = os.path.join(d, cid + ".wav")
    with wave.open(wav, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(pcm)
    if shutil.which("afconvert"):                                   # macOS: AAC 24 кбит/с — в ~10 раз меньше
        m4a = wav[:-4] + ".m4a"
        try:
            subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "24000", wav, m4a], check=True, capture_output=True, timeout=30); os.remove(wav)
        except Exception: pass
def clip_path(cid):
    d = os.path.join(CLIPS, cid[:10])
    for ext in (".m4a", ".wav"):
        p = os.path.join(d, cid + ext)
        if os.path.isfile(p): return p
    return None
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
            a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
            warm()
            with MLX: t0 = time.time(); text, W, ns = transcribe(a, ctx.get("l") or "de"); ms = int((time.time() - t0) * 1000); WH["at"] = time.time()
            if not W or ns > 0.6 and all(w[3] < 0.5 for w in W) or HALLU.search(text):
                log(f"пропуск ({dur:.1f} с, тишина {ns:.2f}): {text[:60]!r}"); job["res"] = {"ok": True, "id": "", "text": "", "skip": 1, "ms": ms}; continue
            cid = now().strftime("%Y-%m-%d_%H%M%S_") + uuid.uuid4().hex[:6]
            F = features(W, dur)
            rec = {"id": cid, "t": now().isoformat(timespec="seconds"), "stu": ctx.get("stu") or "", "room": ctx.get("room") or "", "l": ctx.get("l") or "de",
                   "ctx": {k: ctx.get(k) for k in ("page", "les", "ex", "kind", "items", "key", "task", "mode", "t0", "t1") if ctx.get(k) not in (None, "", [])},
                   "text": text, "words": W, "dur": round(dur, 2), "ms": ms, "f": F, "eng": ENGINE["name"]}
            jl_write(cid[:10], rec["stu"], rec); clip_save(cid, pcm)
            if STATS["day"] != today(): STATS.update(day=today(), sec=0.0, n=0)
            STATS["sec"] += dur; STATS["n"] += 1
            job["res"] = {"ok": True, "id": cid, "text": text, "words": W, "f": F, "ms": ms, "dur": round(dur, 2)}
            log(f"фраза {rec['stu'] or '?'} {dur:.1f} с → {ms} мс: {text[:80]}")
        except Exception as e:
            job["res"] = {"ok": False, "err": str(e)[:200]}; traceback.print_exc()
        finally:
            job["ev"].set()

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

def janitor():                       # клипы старше keep_days удаляются (кроме тех, где преподаватель вписал поправку — они для обучения)
    while True:
        try:
            FX = side_read("fixes.jsonl"); lim = (now() - datetime.timedelta(days=int(CFG["keep_days"]))).strftime("%Y-%m-%d")
            for day in os.listdir(CLIPS):
                if day >= lim: continue
                dd = os.path.join(CLIPS, day)
                for fn in os.listdir(dd):
                    if fn.split(".")[0] not in FX: os.remove(os.path.join(dd, fn))
                if not os.listdir(dd): os.rmdir(dd)
        except Exception: traceback.print_exc()
        time.sleep(6 * 3600)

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
            return self.send(200, {"v": V, "engine": ENGINE["name"], "model": CFG["model"], "ready": ENGINE["ready"], "err": ENGINE["err"], "queue": JOBS.qsize(), "llm": CFG.get("llm") if LLM["m"] is not None else "", "loaded": WH["loaded"],
                                   "today": {"min": round(STATS["sec"] / 60, 1), "n": STATS["n"]}})
        if u.path == "/kern": return self.send(200, open(os.path.join(BASE, "review.html"), encoding="utf-8").read(), "text/html; charset=utf-8")
        if u.path == "/days": return self.send(200, sorted([d for d in os.listdir(DATA) if re.match(r"\d{4}-\d\d-\d\d$", d)], reverse=True)[:60])
        if u.path == "/items": return self.send(200, day_items((q.get("d") or [today()])[0][:10]))
        if u.path.startswith("/clip/"):
            p = clip_path(re.sub(r"[^\w-]", "", u.path[6:]))
            if not p: return self.send(404, {"ok": False})
            return self.send(200, open(p, "rb").read(), "audio/mp4" if p.endswith(".m4a") else "audio/wav")
        if u.path == "/model":
            p = os.path.join(MODEL, "hear_model.json")
            return self.send(200, open(p, encoding="utf-8").read() if os.path.isfile(p) else "{}")
        self.send(404, {"ok": False})
    def do_POST(self):
        if not self.ok_origin(): return self.send(403, {"ok": False, "err": "origin"})
        u = urllib.parse.urlparse(self.path)
        try:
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
            if u.path == "/warm": threading.Thread(target=warm, daemon=True).start(); return self.send(200, {"ok": True, "loaded": WH["loaded"]})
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
    threading.Thread(target=janitor, daemon=True).start()
    threading.Thread(target=llm_janitor, daemon=True).start()
    threading.Thread(target=whisper_janitor, daemon=True).start()
    def self_reload():            # v4: обновили hear.py (Claude кладёт новый файл в папку) — выходим, launchd запускает новую версию сам
        me = os.path.abspath(__file__); t0 = os.path.getmtime(me)
        while True:
            time.sleep(30)
            try:
                if os.path.getmtime(me) != t0 and JOBS.empty() and not LLM["busy"]:
                    compile(open(me, encoding="utf-8").read(), me, "exec")      # битый файл — не перезапускаемся
                    log("hear.py обновлён — перезапуск"); os._exit(0)
            except SyntaxError as e: log("⚠ новый hear.py с ошибкой, остаюсь на старом:", e); t0 = os.path.getmtime(me)
            except Exception: pass
    threading.Thread(target=self_reload, daemon=True).start()
    TS(("127.0.0.1", int(CFG["port"])), H).serve_forever()
