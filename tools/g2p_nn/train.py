# Sprich-Stimme, Г1: обучение модели чтения.
#   python3 tools/g2p_nn/train.py de [минут] [/home/claude/g2p]   — продолжает с последней контрольной точки (<язык>_ckpt.pt), если она есть.
#   Переменные: D=256 ENC=3 DEC=3 FF=1024 BS=4000 (звуков в пакете) LR=1e-3 WARM=3000 SCALE=0 (1 — старый множитель √d у букв).
#   Скорость на CPU (d=256, 3+3 слоя, 5,6 млн параметров): 2 ядра — ~1,3 с на пакет (~400 слов): EN 130 тыс. слов — ~7 мин на эпоху, DE 0,8 млн — ~45 мин.
#   Пишет <язык>_ckpt.pt (с оптимизатором) и <язык>_model.pt (только веса; с него тоже можно продолжить). Работает и на видеокарте, если она есть.
import os, sys, time, random, math, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from model import G2PModel, Vocab, pad_batch, PAD

tl = sys.argv[1]; MIN = float(sys.argv[2]) if len(sys.argv) > 2 else 60; WD = sys.argv[3] if len(sys.argv) > 3 else "/home/claude/g2p"
E = lambda k, d: type(d)(os.environ.get(k, d))
dev = "cuda" if torch.cuda.is_available() else "cpu"
torch.set_num_threads(int(os.environ.get("THREADS", 0)) or os.cpu_count() or 2)

def load(name):
    R = []
    for l in open(os.path.join(WD, f"{tl}_{name}.tsv")):
        p = l.rstrip("\n").split("\t"); R.append((p[0], p[1].split()))
    return R

train, dv = load("train"), load("dev")[:2000]
ck = os.path.join(WD, f"{tl}_ckpt.pt")
if not os.path.exists(ck) and os.path.exists(os.path.join(WD, f"{tl}_model.pt")): ck0 = os.path.join(WD, f"{tl}_model.pt")
else: ck0 = ck
if os.path.exists(ck0):
    S = torch.load(ck0, map_location="cpu", weights_only=False); vin, vout = S["vin"], S["vout"]
    m = G2PModel(**S["cfg"])
    m.load_state_dict(S["model"]); step, best = S["step"], S["best"]; print("продолжаю с шага", step, "лучшее", best)
else:
    vin = Vocab([c for w, _ in train for c in w.lower()]); vout = Vocab([t for _, p in train for t in p])
    m = G2PModel(len(vin), len(vout), d=E("D", 256), enc=E("ENC", 3), dec=E("DEC", 3), ff=E("FF", 1024), emb_scale=E("SCALE", 0) == 1); step, best, S = 0, 0.0, None
m.to(dev)
opt = torch.optim.AdamW(m.parameters(), lr=E("LR", 1e-3), betas=(0.9, 0.98), weight_decay=0.01)
if S and "opt" in S: opt.load_state_dict(S["opt"])
print(tl, "параметров %.2f млн" % (sum(p.numel() for p in m.parameters()) / 1e6), "букв", len(vin), "звуков", len(vout), "слов", len(train), dev, flush=True)
WARM, LR, BS = E("WARM", 3000), E("LR", 1e-3), E("BS", 4000)
SCHED = os.environ.get("SCHED", "isqrt")            # isqrt — как 02.12; cos — по времени: после разгона плавно вниз до LR/50 к концу отведённых минут
def lr_at(s):
    if SCHED == "cos" and s >= WARM:
        fr = min(1.0, (time.time() - t0) / (MIN * 60)); return LR * (0.02 + 0.98 * 0.5 * (1 + math.cos(math.pi * fr)))
    return LR * min((s + 1) / WARM, math.sqrt(WARM / (s + 1)))

enc = [(vin.enc_word(w), vout.enc_ph(p)) for w, p in train]
def batches(rng):
    idx = list(range(len(enc))); rng.shuffle(idx)
    for k in range(0, len(idx), 50 * 256):           # корзины по длине внутри кусков — меньше заполнителей
        ch = sorted(idx[k:k + 50 * 256], key=lambda i: len(enc[i][1])); b = []
        cur = []
        for i in ch:
            if cur and len(enc[i][1]) * (len(cur) + 1) > BS: b.append(cur); cur = []
            cur.append(i)
        if cur: b.append(cur)
        rng.shuffle(b)
        yield from b

def evaluate():
    m.eval(); ok = 0
    for k in range(0, len(dv), 500):
        ch = dv[k:k + 500]; src = pad_batch([vin.enc_word(w) for w, _ in ch]).to(dev)
        for (w, p), y in zip(ch, m.greedy(src)): ok += vout.dec_ph(y) == p
    m.train(); return ok / len(dv)

def save(acc):
    torch.save({"model": m.state_dict(), "opt": opt.state_dict(), "cfg": m.cfg, "vin": vin, "vout": vout, "step": step, "best": best, "acc": acc}, ck + ".tmp")
    os.replace(ck + ".tmp", ck)
    # лёгкая копия без состояния оптимизатора (для хранилища и продолжения на другой машине: оптимизатор начнёт заново)
    torch.save({"model": {k: v.cpu() for k, v in m.state_dict().items()}, "cfg": m.cfg, "vin": vin, "vout": vout, "step": step, "best": best, "acc": acc},
               os.path.join(WD, f"{tl}_model.pt"))

t0 = time.time(); rng = random.Random(step); m.train(); tl_sum = tl_n = 0; last_eval = time.time()
EVAL_EVERY = E("EVAL_MIN", 15.0) * 60
AVG, SNAP = E("AVG", 0), E("SNAP_MIN", 6.0) * 60   # AVG=N: в последней части обучения каждые SNAP_MIN минут снимок весов; в конце — среднее последних N
snaps, last_snap = [], time.time()
while time.time() - t0 < MIN * 60:
    for b in batches(rng):
        src = pad_batch([enc[i][0] for i in b]).to(dev); tgt = pad_batch([enc[i][1] for i in b]).to(dev)
        for g in opt.param_groups: g["lr"] = lr_at(step)
        logits = m(src, tgt[:, :-1])
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), tgt[:, 1:].reshape(-1), ignore_index=PAD, label_smoothing=0.1)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
        step += 1; tl_sum += loss.item(); tl_n += 1
        if AVG and time.time() - t0 > MIN * 60 - AVG * SNAP - 60 and time.time() - last_snap > SNAP:
            snaps = (snaps + [{k: v.detach().cpu().clone() for k, v in m.state_dict().items()}])[-AVG:]; last_snap = time.time()
        if step % 200 == 0:
            print(f"шаг {step} потеря {tl_sum / tl_n:.3f} lr {lr_at(step):.2e} {(time.time() - t0) / 60:.1f} мин", flush=True); tl_sum = tl_n = 0
        if time.time() - last_eval > EVAL_EVERY or time.time() - t0 > MIN * 60:
            acc = evaluate(); last_eval = time.time()
            if acc >= best: best = acc
            save(acc); print(f"  проверка: слово целиком {acc * 100:.2f} % (лучшее {best * 100:.2f} %)", flush=True)
            if time.time() - t0 > MIN * 60: break
    else:
        print("эпоха пройдена, шаг", step, flush=True); continue
    break
acc = evaluate()
if len(snaps) >= 2:
    own = {k: v.detach().cpu().clone() for k, v in m.state_dict().items()}
    snaps.append(own); avg = {k: (sum(s_[k].float() for s_ in snaps) / len(snaps)).to(own[k].dtype) for k in own}
    m.load_state_dict(avg); acc2 = evaluate(); print(f"среднее {len(snaps)} снимков: {acc2 * 100:.2f} % (последний {acc * 100:.2f} %)", flush=True)
    if acc2 >= acc: acc = acc2
    else: m.load_state_dict(own)
best = max(best, acc); save(acc); print(f"итог: {acc * 100:.2f} %", flush=True)
