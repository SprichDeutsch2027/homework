# Sprich-Stimme, Г4 (27.12, решение преподавателя: «чтобы голос был как можно живее, пусть и на открытой модели … именно мой доработанный»): дообучение Qwen3-TTS Base (Apache 2.0).
# Учится надстройка LoRA (внимание в talker), основа не меняется: надстройка маленькая, хранится у нас; учиться можно на процессоре GitHub Actions.
#   python3 tools/voice/g3_ft.py data OUT.json FEATS… --items ITEMS…   → пары дублей: лучший (ближе к людям) и худший из тех, что Whisper услышал точно; без записей из проверочных наборов
#   python3 tools/voice/g3_ft.py train DATA.json REFDIR OUT.safetensors  MODE=sft|dpo EPOCHS LR RANK ACC MAX_MIN (мин) — окружение
#   в синтезе: LORA=файл[,файл] LORA_SCALE=1.0 → g3_synth.py (merge)
# Как устроено: начало (образец + текст) собирает сам m.generate — мы только перехватываем вход talker.generate, поэтому обучение видит ровно то же, что и синтез.
#   Дальше к каждому кадру (16 кодов) прибавляется следующий кусочек текста — как в Qwen3TTSTalkerForConditionalGeneration.forward. Потери: код 0 (+ конец записи) и 0,3 × коды 1–15.
import json, math, os, random, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
E = lambda k, d: type(d)(os.environ.get(k) or d)

def data(a):
    from g3_hsel import dist, NORMS
    from g3_whisper_check import norm, wer
    from g3_guard import TARGET
    k = a.index("--items"); N = json.load(open(NORMS)); F, I, G = {}, {}, {}
    for f in a[1:k]: F.update(json.load(open(f)))
    for f in a[k + 1:]: I.update({x["id"]: x for x in json.load(open(f))})
    for i, r in F.items():
        if "__" in i and i in I: G.setdefault(i.split("__")[0], []).append((i, r))
    out = []; st = [0, 0]
    for rec, T in sorted(G.items()):
        g = rec[-1]; ok, no = [], []
        for i, r in T:
            tl = r["tl"]; st[0] += 1
            if wer(norm(r["text"]), norm(r.get("heard", ""))) > 0: no.append(i); continue
            if abs(12 * math.log2(r["f"]["f0"] / TARGET[f"{tl}_{g}"])) > 3.5: continue
            ok.append((dist(r["f"], r["text"], N[tl]), i)); st[1] += 1
        ok.sort()
        if not ok or ok[0][0] > 1.2: continue
        # 28.12: больше пар на предложение (первая проба — одна пара — переучивалась после ≈ 250 шагов): второй дубль против второго с конца; верный против неверно услышанного (если верных больше половины — значит ошибка настоящая, а не запись)
        more = [[I[ok[1][1]]["src"], I[ok[-2][1]]["src"]]] if len(ok) > 3 and ok[-2][0] - ok[1][0] > 0.25 else []
        if no and len(ok) >= len(no): more.append([I[ok[0][1]]["src"], I[no[0]]["src"]])
        out.append({"more": more, "id": rec, "tl": tl, "g": g, "text": T[0][1]["text"], "said": I[ok[0][1]].get("said"), "good": I[ok[0][1]]["src"], "bad": I[ok[-1][1]]["src"] if len(ok) > 1 and ok[-1][0] - ok[0][0] > 0.25 else None, "d": [round(x[0], 3) for x in ok]})
    json.dump(out, open(a[0], "w"), ensure_ascii=False, indent=0)
    print("пар всего", sum(bool(x["bad"]) + len(x["more"]) for x in out), "| дублей", st[0], "годных", st[1], "| записей", len(out), "с парой", sum(1 for x in out if x["bad"]), "| расстояние лучших", round(float(np.median([x["d"][0] for x in out])), 2), "худших", round(float(np.median([x["d"][-1] for x in out if x["bad"]])), 2))

class Lora:
    """надстройка на nn.Linear: y = W x + B A x · scale"""
    def __new__(cls, base, r, scale):
        import torch
        class L(torch.nn.Module):
            def __init__(s):
                super().__init__(); s.base = base; s.scale = scale; s.on = True
                s.A = torch.nn.Parameter(torch.randn(r, base.in_features) / math.sqrt(base.in_features)); s.B = torch.nn.Parameter(torch.zeros(base.out_features, r))
            def forward(s, x): return s.base(x) + (x @ s.A.T @ s.B.T) * s.scale if s.on else s.base(x)
        return L()

def targets(talker): return [(f"{n}.{p}", m, p) for n, m in talker.model.named_modules() for p in ("q_proj", "k_proj", "v_proj", "o_proj") if hasattr(m, p)]

def merge(m, spec):
    """прибавить надстройку к весам модели (синтез): W += B A · scale · LORA_SCALE"""
    from safetensors import safe_open
    import torch
    for f in spec.split(","):
        n = 0
        with safe_open(f, "pt") as s:
            sc = float(s.metadata()["scale"]) * E("LORA_SCALE", 1.0); T = {k: s.get_tensor(k) for k in s.keys()}
        with torch.no_grad():
            for name, mod, p in targets(m.model.talker):
                if name + ".A" in T: w = getattr(mod, p).weight; w += (T[name + ".B"].float() @ T[name + ".A"].float() * sc).to(w); n += 1
        assert n and n * 2 == len(T), f"{f}: надстройка не подошла к модели ({n} из {len(T) // 2})"
        print(f"LORA {os.path.basename(f)}: {n} слоёв, сила {sc:.3f}", flush=True)

def train(a):
    import torch, torch.nn.functional as TF
    from safetensors.torch import save_file
    from qwen_tts import Qwen3TTSModel
    from g3_synth import local, QWEN_LANG, hint
    from build import tts_text
    torch.set_num_threads(E("THREADS", 4)); torch.manual_seed(1); random.seed(1); t0 = time.time()
    D = json.load(open(a[0])); mode, ep, lr, r, acc, mx = E("MODE", "sft"), E("EPOCHS", 3.0), E("LR", 1e-4), E("RANK", 16), E("ACC", 4), E("MAX_MIN", 270.0)
    if mode == "dpo": D = [y for x in D for y in ([x] if x["bad"] else []) + [{**x, "good": a_, "bad": b_} for a_, b_ in x.get("more", [])]]
    if E("LIMIT", 0): D = D[:E("LIMIT", 0)]
    m = Qwen3TTSModel.from_pretrained(local(os.environ.get("QWEN_BASE", "Qwen/Qwen3-TTS-12Hz-0.6B-Base")), device_map="cpu", dtype=torch.float32); T = m.model.talker; cfg = m.model.config.talker_config
    pr = {}; cap = {}; gen = T.generate
    def stop(**k): cap.update(k); raise StopIteration
    codes = lambda p: torch.from_numpy(np.load(p[:-4] + ".npy").astype("int64"))      # только исходные коды синтеза: перекодированная запись — «шум» (потери кода 0: 5,9 против 0,8)
    X = []
    for x in D:
        key = x.get("ref") or (x["tl"], x["g"])      # 28.12: записи людей (g3_people.py) — образец у каждой свой: другая фраза того же чтеца
        if key not in pr: pr[key] = m.create_voice_clone_prompt(ref_audio=x["ref"], ref_text=x["ref_text"]) if x.get("ref") else m.create_voice_clone_prompt(ref_audio=os.path.join(a[1], "ref_%s_%s.wav" % key), ref_text=open(os.path.join(a[1], "ref_%s_%s.txt" % key)).read().strip())
        if x.get("ref") and not os.path.exists(x["good"][:-4] + ".npy"): np.save(x["good"][:-4] + ".npy", m.create_voice_clone_prompt(ref_audio=x["good"], ref_text=x["text"])[0].ref_code.cpu().numpy())      # настоящая запись: коды даёт кодировщик модели
        T.generate = stop
        try: m.generate_voice_clone(text=x.get("said") or hint(x["tl"], tts_text(x["text"])), language=QWEN_LANG[x["tl"]], voice_clone_prompt=pr[key], max_new_tokens=9)
        except (StopIteration, RuntimeError):
            if "inputs_embeds" not in cap: raise
        X.append({"id": x["id"], "pre": cap["inputs_embeds"].detach().clone(), "tr": cap["trailing_text_hidden"].detach().clone(), "pad": cap["tts_pad_embed"].detach().clone(), "good": codes(x["good"]), "bad": codes(x["bad"]) if mode == "dpo" else None}); cap.clear()
    T.generate = gen; print("подготовлено", len(X), "записей за", round(time.time() - t0), "с; кадров", sum(len(x["good"]) for x in X), "начало", X[0]["pre"].shape[1], flush=True)
    for p in m.model.parameters(): p.requires_grad_(False)
    sc = 1.0; P, mods = [], []
    for name, mod, p in targets(T): l = Lora(getattr(mod, p), r, sc); setattr(mod, p, l); mods.append((name, l)); P += [l.A, l.B]
    m.model.eval(); emb = T.get_input_embeddings(); ce = T.code_predictor.get_input_embeddings(); q = cfg.num_code_groups
    def run(x, c, sub):
        with torch.no_grad():
            e = emb(c[:, 0]) + sum(ce[i - 1](c[:, i]) for i in range(1, q)); n = len(c); tr = x["tr"][0][:n]; e = e + torch.cat([tr, x["pad"][0].expand(n - len(tr), -1)])
            z = torch.cat([x["pre"], e[None]], 1)
        pos = torch.arange(z.shape[1]).view(1, 1, -1).expand(3, 1, -1)
        h = T.model(input_ids=None, inputs_embeds=z, position_ids=pos, use_cache=False).last_hidden_state[0, x["pre"].shape[1] - 1:]
        y = torch.cat([c[:, 0], torch.tensor([cfg.codec_eos_token_id])]); lp = -TF.cross_entropy(T.codec_head(h).float(), y, reduction="none"); s = None
        if sub:
            lg, _ = T.forward_sub_talker_finetune(c, h[:-1]); s = TF.cross_entropy(lg.reshape(-1, lg.shape[-1]).float(), c[:, 1:].reshape(-1))      # свои потери: loss_function в пакете сдвигает метки ещё на 1
        return lp, s
    def on(v):
        for _, l in mods: l.on = v
    idx = list(range(len(X))); random.shuffle(idx); ids = sorted({x["id"] for x in X}); random.shuffle(ids); vs = set(ids[:max(1, len(ids) // 10)]); va, trn = [i for i in idx if X[i]["id"] in vs], [i for i in idx if X[i]["id"] not in vs]      # проверка — другие предложения
    if mode == "dpo":
        on(False)
        with torch.no_grad():
            for x in X: x["rg"], x["rb"] = float(run(x, x["good"], 0)[0].sum()), float(run(x, x["bad"], 0)[0].sum())
        on(True)
    def loss(x):
        lp, s = run(x, x["good"], 1); sft = -lp.mean() + 0.3 * s
        if mode == "sft": return sft, sft
        d = (lp.sum() - run(x, x["bad"], 0)[0].sum()) - (x["rg"] - x["rb"]); return -TF.logsigmoid(E("BETA", 0.1) * d) + E("SFTW", 0.2) * sft, d
    def val():
        with torch.no_grad(): v = [loss(X[i]) for i in va]
        return round(float(np.mean([float(z[0]) for z in v])), 4), round(float(np.mean([float(z[1] > 0) for z in v])), 2)
    def save(tag=""):
        save_file({k: v for n, l in mods for k, v in ((n + ".A", l.A.detach().half().contiguous()), (n + ".B", l.B.detach().half().contiguous()))}, a[2],
                  metadata={"scale": str(sc), "base": "Qwen/Qwen3-TTS-12Hz-0.6B-Base (Apache 2.0)", "note": "Sprich-Stimme: LoRA, веса изменены нами", "mode": mode, "log": json.dumps(log)})
    opt = torch.optim.AdamW(P, lr=lr, weight_decay=0.01); total = int(len(trn) * ep); log = [{"step": 0, "val": val()}]; print(mode, "параметров", sum(p.numel() for p in P), "шагов", total, "проверка", log[0]["val"], flush=True)
    order = [i for _ in range(math.ceil(ep)) for i in random.sample(trn, len(trn))][:total]; run_, best = [], None
    for j, i in enumerate(order, 1):
        l, _ = loss(X[i]); (l / acc).backward(); run_.append(float(l))
        if j % acc == 0 or j == total:
            for g in opt.param_groups: g["lr"] = lr * min(1, j / max(1, .05 * total)) * max(.1, .5 * (1 + math.cos(math.pi * j / total)))
            torch.nn.utils.clip_grad_norm_(P, 1.0); opt.step(); opt.zero_grad()
        late = time.time() - t0 > mx * 60
        if j % max(1, len(trn) // 2) == 0 or j == total or late:
            log.append({"step": j, "train": round(float(np.mean(run_)), 4), "val": val(), "min": round((time.time() - t0) / 60, 1)}); run_ = []; print(log[-1], flush=True)
            if best is None or log[-1]["val"][0] < best: best = log[-1]["val"][0]; save()
        if late: break
    json.dump(log, open(a[2] + ".log.json", "w"))

if __name__ == "__main__": {"data": data, "train": train}[sys.argv[1]](sys.argv[2:])
