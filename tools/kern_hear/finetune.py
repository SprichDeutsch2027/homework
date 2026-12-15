#!/usr/bin/env python3
"""Sprich-Kern · дообучение «слуха» под голоса учеников — LoRA для Whisper на Mac (MLX), v1, 15.12.2026.

Запускает сам hear.py ночью (22:00–07:00), когда Mac свободен не меньше часа; урок начался — hear.py останавливает обучение.
  venv/bin/python tools/finetune.py <папка kern> [--check] [--force] [--steps N]
Данные — без ручной работы: ночной переслух (data/<день>/<ученик>.night, kernlib.decide: урок + ночная модель + 📖 браузер) и поправки
преподавателя, если они есть. Обучение — всегда от исходной модели (kern.json "model") на всех накопленных фразах.
Проверка — отложенные фразы (каждая 10-я и половина поправок преподавателя): новая модель принимается, только если ошибок в словах (WER)
меньше хотя бы на 5 % по сравнению с текущей и не больше на поправках преподавателя. Иначе остаётся прежняя — хуже не станет.
Принятая — model/whisper_ft/<дата>/ (config.json + weights.safetensors), model/asr_active.json → hear.py распознаёт ею.
Журнал — model/ft_log.jsonl; замок model/ft.lock (pid) — hear.py по нему видит и останавливает обучение.
"""
import datetime, gc, hashlib, json, os, random, shutil, signal, subprocess, sys, tempfile, time, wave

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kernlib as KL

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
K = os.path.abspath(ARGS[0] if ARGS else os.path.join(HERE, ".."))
MODEL = os.path.join(K, "model"); os.makedirs(MODEL, exist_ok=True)
LOG, LOCK, ACTIVE = os.path.join(MODEL, "ft_log.jsonl"), os.path.join(MODEL, "ft.lock"), os.path.join(MODEL, "asr_active.json")
CFG = {"model": "mlx-community/whisper-large-v3-turbo", "ft_min_train": 400, "ft_min_new": 150, "ft_every_days": 7, "ft_micro_steps": 2400, "ft_accum": 8,
       "ft_lr": 2e-4, "ft_rank": 8, "ft_enc_layers": 4, "ft_eval_max": 160, "ft_gain": 0.05, "ft_min_eval": 30, "ft_log_every": 100}
try: CFG.update(json.load(open(os.path.join(K, "kern.json"))))
except Exception: pass
def opt(name, d):
    for a in sys.argv:
        if a.startswith(f"--{name}="): return type(d)(a.split("=", 1)[1])
    return d
def log(*a): print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "ft:", *a, flush=True)
def jdump(o, p):
    t = p + ".tmp"; json.dump(o, open(t, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(t, p)
def ft_log(o):
    o = {"t": datetime.datetime.now().isoformat(timespec="seconds"), **o}
    with open(LOG, "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
def last_run():
    L = [o for o in KL.jl(LOG) if o.get("ev") == "trained"]
    return L[-1] if L else None

def split(S):
    tr, ev = [], []
    for s in S:
        h = int(hashlib.md5(s["id"].encode()).hexdigest(), 16)
        (ev if (h % 10 == 0 or (s["how"] == "teacher" and h % 2 == 0)) else tr).append(s)
    return tr, ev

def clip_path(cid):
    d = os.path.join(K, "clips", cid[:10])
    for ext in (".wav", ".m4a"):
        p = os.path.join(d, cid + ext)
        if os.path.isfile(p): return p
    return None
def load_pcm(cid):
    import numpy as np
    p = clip_path(cid)
    if not p: return None
    tmp = None
    try:
        if p.endswith(".m4a"):
            fd, tmp = tempfile.mkstemp(suffix=".wav"); os.close(fd)
            subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", p, tmp], check=True, capture_output=True, timeout=60); p = tmp
        with wave.open(p) as w:
            if w.getframerate() != 16000 or w.getsampwidth() != 2: return None
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    except Exception as e:
        log("клип не прочитан:", cid, e); return None
    finally:
        if tmp and os.path.exists(tmp): os.remove(tmp)

def base_path():
    m = CFG["model"]
    if os.path.isdir(m): return m
    from huggingface_hub import snapshot_download
    return snapshot_download(m, local_files_only=True)
def active_path():
    try:
        a = json.load(open(ACTIVE))
        if a.get("path") and os.path.isfile(os.path.join(a["path"], "config.json")): return a["path"]
    except Exception: pass
    return None

def status():
    S = KL.samples(K, min_conf=0.75); tr, ev = split(S); lr = last_run()
    new = len([s for s in tr if not lr or s["day"] > lr.get("last_day", "")])
    days = (datetime.date.today() - datetime.date.fromisoformat(lr["t"][:10])).days if lr else 999
    why = []
    if len(tr) < CFG["ft_min_train"]: why.append(f"мало фраз с надёжной меткой: {len(tr)} из {CFG['ft_min_train']}")
    if lr and new < CFG["ft_min_new"]: why.append(f"мало новых с прошлого раза: {new} из {CFG['ft_min_new']}")
    if lr and days < CFG["ft_every_days"]: why.append(f"прошлое обучение {days} дн. назад (раз в {CFG['ft_every_days']} дн.)")
    return {"train": len(tr), "eval": len(ev), "new": new, "teacher": len([s for s in S if s["how"] == "teacher"]),
            "hours": round(sum(s["dur"] for s in S) / 3600, 2), "ready": not why, "why": why, "active": active_path() or ""}, tr, ev

# ---------------- обучение ----------------
def train(tr, steps):
    import numpy as np, mlx.core as mx, mlx.nn as nn, mlx.optimizers as optim
    from mlx.utils import tree_map, tree_flatten
    from mlx_whisper.load_models import load_model
    from mlx_whisper.audio import log_mel_spectrogram, pad_or_trim, N_SAMPLES, N_FRAMES
    from mlx_whisper.tokenizer import get_tokenizer

    class LoRA(nn.Module):
        def __init__(self, lin, r, alpha):
            super().__init__()
            o, i = lin.weight.shape
            self.lin = lin; self.lin.freeze()
            self.a = mx.random.uniform(-1 / i ** .5, 1 / i ** .5, (i, r)); self.b = mx.zeros((r, o)); self.scale = alpha / r
        def __call__(self, x):
            y = self.lin(x)
            return y + (self.scale * ((x.astype(mx.float32) @ self.a) @ self.b)).astype(y.dtype)

    bp = base_path(); model = load_model(bp, dtype=mx.float16); model.freeze()
    r = int(CFG["ft_rank"]); E = model.encoder.blocks; ne = min(int(CFG["ft_enc_layers"]), len(E))
    for b in E[len(E) - ne:]:
        b.attn.query = LoRA(b.attn.query, r, 2 * r); b.attn.value = LoRA(b.attn.value, r, 2 * r)
    for b in model.decoder.blocks:
        b.attn.query = LoRA(b.attn.query, r, 2 * r); b.attn.value = LoRA(b.attn.value, r, 2 * r)
        b.cross_attn.query = LoRA(b.cross_attn.query, r, 2 * r); b.cross_attn.value = LoRA(b.cross_attn.value, r, 2 * r)
    ntr = sum(v.size for _, v in tree_flatten(model.trainable_parameters()))
    log(f"обучаемых параметров: {ntr / 1e6:.2f} млн (энкодер — последние {ne} слоёв, декодер — все {len(model.decoder.blocks)})")
    TOK = {}
    def tok(l):
        if l not in TOK: TOK[l] = get_tokenizer(multilingual=model.is_multilingual, num_languages=model.num_languages, language=l, task="transcribe")
        return TOK[l]
    n_mels = model.dims.n_mels
    def item(s):
        a = load_pcm(s["clip"])
        if a is None or len(a) < 16000 * 0.3: return None
        if random.random() < 0.5: a = a * random.uniform(0.6, 1.4)                    # громкость у учеников разная
        mel = pad_or_trim(log_mel_spectrogram(a, n_mels=n_mels, padding=N_SAMPLES), N_FRAMES, axis=-2).astype(mx.float16)
        T = tok(s["l"]); pre = list(T.sot_sequence_including_notimestamps)
        seq = pre + T.encode(" " + s["text"].strip()) + [T.eot]
        if len(seq) > model.dims.n_text_ctx: return None
        inp, tgt = seq[:-1], seq[1:]; msk = [0.0] * (len(pre) - 1) + [1.0] * (len(tgt) - len(pre) + 1)
        return mel[None], mx.array([inp]), mx.array([tgt]), mx.array([msk])
    def loss_fn(m, mel, inp, tgt, msk):
        lg = m(mel, inp).astype(mx.float32)
        ce = nn.losses.cross_entropy(lg, tgt, reduction="none")
        return (ce * msk).sum() / msk.sum()
    lg_fn = nn.value_and_grad(model, loss_fn)
    acc = int(CFG["ft_accum"]); updates = max(1, steps // acc)
    sched = optim.join_schedules([optim.linear_schedule(1e-6, CFG["ft_lr"], max(1, updates // 10)), optim.cosine_decay(CFG["ft_lr"], updates)], [max(1, updates // 10)])
    opt_ = optim.AdamW(learning_rate=sched, weight_decay=0.01)
    random.seed(7); order = []; t0 = time.time(); G = None; k = 0; L = []; skipped = 0
    for st in range(steps):
        if not order: order = tr[:]; random.shuffle(order)
        x = item(order.pop())
        if x is None: skipped += 1; continue
        loss, g = lg_fn(model, *x); k += 1; L.append(loss.item())
        G = g if G is None else tree_map(lambda p, q: p + q, G, g)
        if k == acc:
            G = tree_map(lambda p: p / acc, G); opt_.update(model, G); mx.eval(model.trainable_parameters(), opt_.state); G = None; k = 0
        if (st + 1) % int(CFG["ft_log_every"]) == 0 and L:
            log(f"шаг {st + 1}/{steps}: потеря {sum(L[-int(CFG['ft_log_every']):]) / len(L[-int(CFG['ft_log_every']):]):.3f}, {(time.time() - t0) / (st + 1):.2f} с/шаг")
    if G is not None and k:
        G = tree_map(lambda p: p / k, G); opt_.update(model, G); mx.eval(model.trainable_parameters())
    # слить LoRA с весами и сохранить полную модель
    W = mx.load(os.path.join(bp, "weights.safetensors") if os.path.isfile(os.path.join(bp, "weights.safetensors")) else os.path.join(bp, "weights.npz"))
    nf = 0
    for name, mod in model.named_modules():
        if isinstance(mod, LoRA):
            key = name + ".weight"; w0 = W[key] if key in W else mod.lin.weight
            W[key] = (w0.astype(mx.float32) + (mod.scale * (mod.a @ mod.b)).T).astype(w0.dtype); nf += 1
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    out = os.path.join(MODEL, "whisper_ft", stamp + ".tmp"); os.makedirs(out, exist_ok=True)
    mx.save_safetensors(os.path.join(out, "weights.safetensors"), W)
    shutil.copy(os.path.join(bp, "config.json"), os.path.join(out, "config.json"))
    fin = out[:-4]; os.replace(out, fin)
    info = {"loss_first": round(sum(L[:50]) / max(1, len(L[:50])), 3), "loss_last": round(sum(L[-50:]) / max(1, len(L[-50:])), 3), "steps": steps, "skipped": skipped,
            "sec": int(time.time() - t0), "fused": nf, "path": fin}
    del model, W, G, opt_; gc.collect(); (getattr(mx, "clear_cache", None) or mx.metal.clear_cache)()
    return info

# ---------------- проверка ----------------
def evaluate(path, ev):
    import mlx.core as mx, mlx_whisper
    from mlx_whisper.transcribe import ModelHolder
    e = n = ge = gn = 0
    for s in ev:
        a = load_pcm(s["clip"])
        if a is None: continue
        r = mlx_whisper.transcribe(a, path_or_hf_repo=path, language=s["l"], temperature=0.0, condition_on_previous_text=False, verbose=None,
                                   initial_prompt=KL.prompt_of(s.get("words"), s["l"]))
        x, m = KL.wer(r.get("text", ""), s["text"]); e += x; n += m
        if s["how"] == "teacher": ge += x; gn += m
    ModelHolder.model = None; ModelHolder.model_path = None; gc.collect(); (getattr(mx, "clear_cache", None) or mx.metal.clear_cache)()
    return {"wer": round(e / n, 4) if n else None, "words": n, "gold_wer": round(ge / gn, 4) if gn else None, "gold_words": gn}

def stop(*_):
    log("остановлено (урок начался или Mac занят) — прежняя модель остаётся"); ft_log({"ev": "stopped"})
    try: os.remove(LOCK)
    except Exception: pass
    os._exit(3)

def main():
    st, tr, ev = status()
    if "--check" in sys.argv: print(json.dumps(st, ensure_ascii=False)); return 0
    if not st["ready"] and "--force" not in sys.argv: log("не сейчас:", "; ".join(st["why"])); return 0
    if not ev or len(ev) < (1 if "--force" in sys.argv else CFG["ft_min_eval"]): log("мало фраз для проверки:", len(ev)); return 0
    open(LOCK, "w").write(str(os.getpid())); signal.signal(signal.SIGTERM, stop)
    try:
        steps = opt("steps", int(CFG["ft_micro_steps"]))
        steps = min(steps, max(64, 3 * len(tr)))
        log(f"обучение: {len(tr)} фраз ({st['hours']} ч), проверка {len(ev)}, шагов {steps}")
        info = train(tr, steps)
        random.seed(11); evs = ev if len(ev) <= CFG["ft_eval_max"] else random.sample(ev, CFG["ft_eval_max"])
        cur = active_path() or base_path()
        rc = evaluate(cur, evs); rn = evaluate(info["path"], evs)
        log(f"проверка: сейчас WER {rc['wer']}, новая {rn['wer']} (поправки преподавателя: {rc['gold_wer']} → {rn['gold_wer']})")
        ok = rc["wer"] is not None and rn["wer"] is not None and rn["wer"] <= rc["wer"] * (1 - CFG["ft_gain"]) and \
             (rc["gold_wer"] is None or rc["gold_words"] < 20 or rn["gold_wer"] <= rc["gold_wer"] + 0.01)
        rec = {"ev": "trained", "ok": ok, "train": len(tr), "eval": len(evs), "hours": st["hours"], "last_day": max(s["day"] for s in tr), "cur": cur, "wer_cur": rc, "wer_new": rn, **info}
        if ok:
            prev = active_path()
            jdump({"path": info["path"], "since": datetime.datetime.now().isoformat(timespec="seconds"), "wer": rn["wer"], "wer_before": rc["wer"],
                   "gold_wer": rn["gold_wer"], "train": len(tr), "hours": st["hours"], "prev": prev or ""}, ACTIVE)
            log("✅ новая модель принята:", info["path"])
        else:
            log("новая модель не лучше — остаётся прежняя"); shutil.rmtree(info["path"], ignore_errors=True); rec["path"] = ""
        keep = {p for p in (active_path(), (json.load(open(ACTIVE)).get("prev") if os.path.isfile(ACTIVE) else "")) if p}
        root = os.path.join(MODEL, "whisper_ft")
        for d in os.listdir(root) if os.path.isdir(root) else []:
            p = os.path.join(root, d)
            if p not in keep: shutil.rmtree(p, ignore_errors=True)
        ft_log(rec); return 0
    except Exception as e:
        import traceback; traceback.print_exc(); ft_log({"ev": "error", "err": str(e)[:300]}); return 1
    finally:
        try: os.remove(LOCK)
        except Exception: pass

if __name__ == "__main__":
    sys.exit(main())
