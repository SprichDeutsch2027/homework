# Sprich-Stimme, Г1: обученная модель чтения (буквы → звуки) — маленький трансформер «кодировщик–декодировщик».
#   Вход: буквы слова в нижнем регистре + знак «с большой буквы» (немецкие существительные); выход: звуки canon (ударение на гласной).
#   Общий код для обучения (train.py), замеров (eval.py) и выгрузки в ONNX (export.py).
import math, torch, torch.nn as nn

PAD, BOS, EOS, UNK, CAP = 0, 1, 2, 3, 4
SPECIAL = ["<pad>", "<s>", "</s>", "<unk>", "<cap>"]

class Vocab:
    def __init__(self, items):
        self.i2s = SPECIAL + sorted(set(items) - set(SPECIAL)); self.s2i = {s: i for i, s in enumerate(self.i2s)}
    def __len__(self): return len(self.i2s)
    def enc_word(self, w):
        ids = [CAP] if w[:1].isupper() else []
        return ids + [self.s2i.get(c, UNK) for c in w.lower()]
    def enc_ph(self, toks): return [BOS] + [self.s2i.get(t, UNK) for t in toks] + [EOS]
    def dec_ph(self, ids):
        r = []
        for i in ids:
            if i == EOS: break
            if i > CAP: r.append(self.i2s[i])
        return r

class G2PModel(nn.Module):
    def __init__(self, n_in, n_out, d=256, heads=4, enc=3, dec=3, ff=1024, drop=0.1, maxlen=64, emb_scale=True):
        # emb_scale=True — первые веса 02.12: буквы × √d при позициях ~1, позиция почти не слышна (EN недоучивался: на обучающих словах 68 %).
        # Новые модели — emb_scale=False: буквы и позиции одного масштаба (std 0,02), без множителя.
        super().__init__()
        self.cfg = dict(n_in=n_in, n_out=n_out, d=d, heads=heads, enc=enc, dec=dec, ff=ff, drop=drop, maxlen=maxlen, emb_scale=emb_scale)
        self.src_emb = nn.Embedding(n_in, d, padding_idx=PAD); self.tgt_emb = nn.Embedding(n_out, d, padding_idx=PAD)
        self.pos_s = nn.Embedding(maxlen, d); self.pos_t = nn.Embedding(maxlen, d)
        self.tr = nn.Transformer(d, heads, enc, dec, ff, drop, batch_first=True, norm_first=True)
        self.out = nn.Linear(d, n_out); self.scale = math.sqrt(d) if emb_scale else 1.0
        if not emb_scale:
            for e in (self.src_emb, self.tgt_emb, self.pos_s, self.pos_t):
                nn.init.normal_(e.weight, std=0.02)
                if e.padding_idx is not None: e.weight.data[e.padding_idx].zero_()

    def encode(self, src):
        pos = torch.arange(src.size(1), device=src.device).unsqueeze(0)
        x = self.src_emb(src) * self.scale + self.pos_s(pos)
        return self.tr.encoder(x, src_key_padding_mask=(src == PAD))

    def decode(self, mem, src_pad, tgt):
        L = tgt.size(1); pos = torch.arange(L, device=tgt.device).unsqueeze(0)
        y = self.tgt_emb(tgt) * self.scale + self.pos_t(pos)
        mask = torch.triu(torch.full((L, L), float("-inf"), device=tgt.device), 1)
        h = self.tr.decoder(y, mem, tgt_mask=mask, memory_key_padding_mask=src_pad)
        return self.out(h)

    def forward(self, src, tgt_in):
        mem = self.encode(src)
        return self.decode(mem, src == PAD, tgt_in)

    @torch.no_grad()
    def greedy(self, src, maxlen=48):
        mem = self.encode(src); pad = src == PAD
        ys = torch.full((src.size(0), 1), BOS, dtype=torch.long)
        done = torch.zeros(src.size(0), dtype=torch.bool)
        for _ in range(maxlen):
            nxt = self.decode(mem, pad, ys)[:, -1].argmax(-1)
            nxt = torch.where(done, torch.full_like(nxt, PAD), nxt)
            ys = torch.cat([ys, nxt.unsqueeze(1)], 1); done |= nxt == EOS
            if done.all(): break
        return ys[:, 1:].tolist()

    @torch.no_grad()
    def beam(self, src, k=4, maxlen=48, alpha=1.0):
        """поиск лучом: для каждого слова пакета k лучших продолжений; итог — лучший по logp / длина^alpha. Возвращает как greedy."""
        mem0 = self.encode(src); pad0 = src == PAD; R = []
        for b in range(src.size(0)):
            mem = mem0[b:b + 1].expand(k, -1, -1); pad = pad0[b:b + 1].expand(k, -1)
            ys = torch.full((1, 1), BOS, dtype=torch.long); sc = torch.zeros(1); fin = []
            for t in range(maxlen):
                n = ys.size(0)
                lp = torch.log_softmax(self.decode(mem[:n], pad[:n], ys)[:, -1], -1)
                cand = (sc[:, None] + lp).reshape(-1)
                top = cand.topk(min(k, cand.numel()))
                ny, ns = [], []
                for v, i in zip(top.values.tolist(), top.indices.tolist()):
                    r, c = divmod(i, lp.size(1))
                    if c == EOS: fin.append((v / (t + 1) ** alpha, ys[r, 1:].tolist()))
                    elif c > CAP or c == UNK: ny.append(torch.cat([ys[r], torch.tensor([c])])); ns.append(v)
                if len(fin) >= k or not ny: break
                ys = torch.stack(ny); sc = torch.tensor(ns)
            if not fin: fin = [(0, ys[0, 1:].tolist())]
            R.append(max(fin)[1] + [EOS])
        return R

def pad_batch(seqs, val=PAD):
    L = max(len(s) for s in seqs); return torch.tensor([s + [val] * (L - len(s)) for s in seqs], dtype=torch.long)

class Ensemble:
    """несколько моделей с одинаковыми словарями букв и звуков: на каждом шаге — среднее вероятностей (жадно).
    Учитель для псевдоразметки (pseudo.py) и замер ансамбля (eval.py, CKPT=a.pt,b.pt)."""
    def __init__(self, models): self.ms = models
    def parameters(self): return (p for m in self.ms for p in m.parameters())
    @torch.no_grad()
    def greedy(self, src, maxlen=48, with_conf=False):
        mems = [m.encode(src) for m in self.ms]; pad = src == PAD
        ys = torch.full((src.size(0), 1), BOS, dtype=torch.long)
        done = torch.zeros(src.size(0), dtype=torch.bool); conf = torch.zeros(src.size(0))
        for _ in range(maxlen):
            lp = torch.stack([torch.log_softmax(m.decode(mem, pad, ys)[:, -1], -1) for m, mem in zip(self.ms, mems)]).exp().mean(0).log()
            v, nxt = lp.max(-1)
            conf = torch.where(done, conf, torch.minimum(conf, v) if _ else v)
            nxt = torch.where(done, torch.full_like(nxt, PAD), nxt)
            ys = torch.cat([ys, nxt.unsqueeze(1)], 1); done |= nxt == EOS
            if done.all(): break
        return (ys[:, 1:].tolist(), conf.exp().tolist()) if with_conf else ys[:, 1:].tolist()
