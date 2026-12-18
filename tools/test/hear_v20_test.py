"""Проверка hear.py v20 без MLX: запись на уроке → ночной дневной проход → обычные .jsonl, оценки, 💭 hit, переслух видит фразы."""
import base64, json, os, sys, threading, time, urllib.request, wave, subprocess

K = sys.argv[1]
sys.path.insert(0, K)
import numpy as np
import hear as H

# --- распознаватель-заглушка: текст по длине звука
CALLS = []
def fake_transcribe(a, lang, prompt=None, path=None, night=False, info=None):
    CALLS.append((len(a), lang, prompt, path, night))
    d = len(a) / 16000
    if d < 0.7:
        return "", [], 0.9                                   # «тишина»
    W = [["Ich", 0.1, 0.3, 0.95], ["wohne", 0.35, 0.6, 0.9], ["in", 0.62, 0.7, 0.95], ["Berlin", 0.72, 1.0, 0.92]]
    if info is not None: info.update(lang=lang or "de", model=path or "turbo")
    return "Ich wohne in Berlin", W, 0.05
H.transcribe = fake_transcribe
H.ENGINE.update(name="mlx", ready=True)
H.unload_whisper = lambda: None
assert not H.live_asr(), "по умолчанию — только запись"

# --- HTTP: сервер на свободном порту
H.CFG["origins"] = ["https://sprichdeutsch2027.github.io"]
srv = H.TS(("127.0.0.1", 0), H.H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
API = f"http://127.0.0.1:{port}"
def post(path, body, ctx=None):
    hd = {"Origin": "https://sprichdeutsch2027.github.io", "Content-Type": "application/octet-stream"}
    if ctx is not None: hd["X-Kern"] = base64.b64encode(json.dumps(ctx).encode()).decode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(API + path, data=body, headers=hd), timeout=10).read())
def get(path):
    return json.loads(urllib.request.urlopen(urllib.request.Request(API + path, headers={"Origin": "https://sprichdeutsch2027.github.io"}), timeout=10).read())

h = get("/health"); assert h["mode"] == "rec" and h["ready"] and h["v"] == 20, h
assert post("/warm", b"{}")["mode"] == "rec"

now_ms = int(time.time() * 1000)
pcm_long = (np.sin(np.arange(16000 * 2) / 8) * 8000).astype(np.int16).tobytes()     # 2 с
pcm_short = (np.sin(np.arange(int(16000 * 0.5)) / 8) * 8000).astype(np.int16).tobytes()   # 0,5 с — «тишина» у заглушки
ctx = {"stu": "Test Stu", "room": "r1", "l": "de", "ex": "3.2", "page": "de1/part3.html", "key": ["Ich wohne in Berlin"], "items": ["1"], "words": ["wohnen"], "rtext": "", "t0": now_ms - 2000, "t1": now_ms}
t0 = time.time(); r1 = post("/hear", pcm_long, ctx); dt = time.time() - t0
assert r1["ok"] and r1["rec"] == 1 and r1["id"], r1
assert dt < 1.0, f"запись должна отвечать сразу: {dt:.2f} с"
r2 = post("/hear", pcm_short, dict(ctx, t0=now_ms + 1000, t1=now_ms + 1500))
assert not CALLS, "днём Whisper не вызывается"
day = r1["id"][:10]
assert os.path.isfile(os.path.join(K, "clips", day, r1["id"] + ".wav")), "клип — wav без сжатия"
pend = [json.loads(l) for l in open(os.path.join(K, "data", day, "Test_Stu.pend"))]
assert len(pend) == 2 and pend[0]["ctx"]["key"] == ["Ich wohne in Berlin"]
h = get("/health"); assert h["today"]["pend"] == 2 and h["today"]["n"] == 2, h["today"]
# подсказка 💭 показана до фразы
with open(os.path.join(K, "data", day, "Test_Stu.hint"), "w") as f:
    f.write(json.dumps({"t": "x", "at": now_ms - 30000, "stu": "Test Stu", "ev": "show", "w": "wohnen", "s": "k", "task": "3.2"}) + "\n")
    f.write(json.dumps({"t": "x", "at": now_ms - 30000, "stu": "Test Stu", "ev": "show", "w": "der Bahnhof", "s": "k", "task": "3.2"}) + "\n")

# --- ночь: дневной проход
H.night_hours = lambda: True
H.ACT["at"] = 0
assert len(H.pend_todo()) == 2
n = H.pend_pass(); assert n == 2, n
assert len(CALLS) == 2 and all(c[4] is False for c in CALLS) and CALLS[0][3] == H.CFG["model"], CALLS
assert not H.pend_todo(), "всё обработано"
J = [json.loads(l) for l in open(os.path.join(K, "data", day, "Test_Stu.jsonl"))]
assert len(J) == 1 and J[0]["id"] == r1["id"] and J[0]["text"] == "Ich wohne in Berlin" and J[0]["t"] == pend[0]["t"] and J[0]["rec"] == 1 and J[0]["eng"] == "mlx", J
assert J[0]["ctx"]["t0"] == ctx["t0"] and "rtext" not in J[0]["ctx"]
assert not os.path.exists(os.path.join(K, "clips", day, r2["id"] + ".wav")), "пустая фраза не хранится"
V = [json.loads(l) for l in open(os.path.join(K, "verdicts.jsonl"))]
assert V[-1]["v"] == "ok" and V[-1]["src"] == "night" and V[-1]["id"] == r1["id"], V
HI = [json.loads(l) for l in open(os.path.join(K, "data", day, "Test_Stu.hint"))]
hits = [o for o in HI if o["ev"] == "hit"]
assert len(hits) == 1 and hits[0]["w"] == "wohnen" and hits[0]["src"] == "night", HI
h = get("/health"); assert h["today"]["pend"] == 0 and h["today"]["n"] == 2, h["today"]

# --- ночной переслух видит фразу как раньше
import kernlib as KL
T = H.night_todo(); assert len(T) == 1 and T[0][2][0]["id"] == r1["id"], T

# --- оценка: неверный ответ, свободная речь
assert H.night_verdict("Ich wohnen in Hamburg", {"key": ["Ich wohne in Berlin"], "l": "de"})["v"] == "bad"
assert H.night_verdict("Heute ist schönes Wetter", {"key": [], "l": "de"})["v"] == "free"
assert H.night_verdict("ähm", {"key": ["x"], "l": "de"})["v"] == "none"
assert H.night_verdict("das ist der Bahnhof hier", {"key": ["Bahnhof"], "l": "de"})["v"] == "ok"

# --- сжатие ночью (afconvert в контейнере нет — функция просто ничего не делает)
assert H.pack_wavs(H.CLIPS) == 0

# --- живой режим по-прежнему доступен
H.CFG["live_asr"] = True
assert get("/health")["mode"] == "live"
H.CFG["live_asr"] = False
print("OK: hear.py v20 — запись на уроке, дневной проход ночью, оценки, 💭, переслух")
