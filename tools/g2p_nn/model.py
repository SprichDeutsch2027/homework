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
    def __init__(self, n_in, n_out, d=256, heads=4, enc=3, dec=3, ff=1024, drop=0.1, maxlen=64):
        super().__init__()
        self.cfg = dict(n_in=n_in, n_out=n_out, d=d, heads=heads, enc=enc, dec=dec, ff=ff, drop=drop, maxlen=maxlen)
        self.src_emb = nn.Embedding(n_in, d, padding_idx=PAD); self.tgt_emb = nn.Embedding(n_out, d, padding_idx=PAD)
        self.pos_s = nn.Embedding(maxlen, d); self.pos_t = nn.Embedding(maxlen, d)
        self.tr = nn.Transformer(d, heads, enc, dec, ff, drop, batch_first=True, norm_first=True)
        self.out = nn.Linear(d, n_out); self.scale = math.sqrt(d)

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

def pad_batch(seqs, val=PAD):
    L = max(len(s) for s in seqs); return torch.tensor([s + [val] * (L - len(s)) for s in seqs], dtype=torch.long)
