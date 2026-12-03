# Sprich-Stimme, Г1: выгрузка модели чтения в ONNX (для браузера — onnxruntime-web, и для сборки без PyTorch — tools/g2p_nn/g2p_onnx.py).
#   python3 tools/g2p_nn/export.py de [веса .pt] [папка]   → words/data/g2p/<язык>_enc.onnx, <язык>_dec.onnx, <язык>_vocab.json
# Две части: кодировщик (буквы → память) и шаг декодировщика (память + звуки до сих пор → вероятности следующего звука).
# Веса сжимаются до int8 (динамическое квантование onnxruntime), если ONNX_INT8=1 (по умолчанию) — модель ~4× меньше; точность проверяется замером.
import os, sys, json, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from model import G2PModel, PAD
tl = sys.argv[1]
src_pt = sys.argv[2] if len(sys.argv) > 2 else os.path.join("/home/claude/g2p", f"{tl}_model.pt")
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "..", "words", "data", "g2p")
os.makedirs(OUT, exist_ok=True)
S = torch.load(src_pt, map_location="cpu", weights_only=False)
m = G2PModel(**S["cfg"]); m.load_state_dict(S["model"]); m.eval()
torch.backends.mha.set_fastpath_enabled(False)      # «быстрый путь» трансформера в ONNX не выгружается

import torch.nn.functional as F

class Plain(torch.nn.Module):
    """те же веса, что у nn.Transformer (norm_first, relu), но простыми операциями — без «запечённых» размеров в ONNX."""
    def __init__(s, m):
        super().__init__(); s.m = m; s.h = m.cfg["heads"]
    def att(s, x, kv, a, mask=None, causal=False):
        B, L, D = x.shape; H = s.h
        W, b = a.in_proj_weight, a.in_proj_bias
        q = F.linear(x, W[:D], b[:D]); k = F.linear(kv, W[D:2 * D], b[D:2 * D]); v = F.linear(kv, W[2 * D:], b[2 * D:])
        q = q.reshape(B, -1, H, D // H).transpose(1, 2); k = k.reshape(B, -1, H, D // H).transpose(1, 2); v = v.reshape(B, -1, H, D // H).transpose(1, 2)
        sc = q @ k.transpose(-1, -2) / ((D // H) ** 0.5)
        if mask is not None: sc = sc.masked_fill(mask[:, None, None, :], -1e9)
        if causal:
            T = sc.shape[-1]; c = torch.triu(torch.ones(T, T, dtype=torch.bool), 1); sc = sc.masked_fill(c, -1e9)
        o = (sc.softmax(-1) @ v).transpose(1, 2).reshape(B, -1, D)
        return a.out_proj(o)
    def ff(s, l, x): return l.linear2(F.relu(l.linear1(x)))
    def encode(s, src):
        m = s.m; pad = src == PAD
        pos = torch.arange(src.shape[1]).unsqueeze(0)
        x = m.src_emb(src) * m.scale + m.pos_s(pos)
        for l in m.tr.encoder.layers:
            x = x + s.att(l.norm1(x), l.norm1(x), l.self_attn, pad)
            x = x + s.ff(l, l.norm2(x))
        return m.tr.encoder.norm(x)
    def step(s, mem, src, ys):
        m = s.m; pad = src == PAD
        pos = torch.arange(ys.shape[1]).unsqueeze(0)
        y = m.tgt_emb(ys) * m.scale + m.pos_t(pos)
        for l in m.tr.decoder.layers:
            h = l.norm1(y); y = y + s.att(h, h, l.self_attn, causal=True)
            y = y + s.att(l.norm2(y), mem, l.multihead_attn, pad)
            y = y + s.ff(l, l.norm3(y))
        y = m.tr.decoder.norm(y)
        return torch.log_softmax(m.out(y[:, -1]), -1)

class Enc(torch.nn.Module):
    def __init__(s, p): super().__init__(); s.p = p
    def forward(s, src): return s.p.encode(src)

class Dec(torch.nn.Module):
    def __init__(s, p): super().__init__(); s.p = p
    def forward(s, mem, src, ys): return s.p.step(mem, src, ys)

P = Plain(m)
src = torch.tensor([[5, 6, 7, 8, 9], [6, 7, 8, 0, 0]]); ys = torch.tensor([[1, 9, 10], [1, 11, 12]])   # пакет 2 и длины ≠ 1, иначе размеры «запекаются»
with torch.no_grad():
    mem = m.encode(src)
    ref = torch.log_softmax(m.decode(mem, src == PAD, ys)[:, -1], -1)
    assert (P.step(P.encode(src), src, ys) - ref).abs().max() < 1e-4, "простая копия расходится с nn.Transformer"
    fe, fd = os.path.join(OUT, f"{tl}_enc.onnx"), os.path.join(OUT, f"{tl}_dec.onnx")
    torch.onnx.export(Enc(P), (src,), fe, input_names=["src"], output_names=["mem"], dynamo=False, opset_version=17,
                      dynamic_axes={"src": {0: "b", 1: "n"}, "mem": {0: "b", 1: "n"}})
    torch.onnx.export(Dec(P), (mem, src, ys), fd, input_names=["mem", "src", "ys"], output_names=["logp"], dynamo=False, opset_version=17,
                      dynamic_axes={"mem": {0: "b", 1: "n"}, "src": {0: "b", 1: "n"}, "ys": {0: "b", 1: "t"}, "logp": {0: "b"}})
if os.environ.get("ONNX_INT8", "1") == "1":
    from onnxruntime.quantization import quantize_dynamic, QuantType
    for f in (fe, fd):
        quantize_dynamic(f, f + ".q", weight_type=QuantType.QInt8); os.replace(f + ".q", f)
json.dump({"in": S["vin"].i2s, "out": S["vout"].i2s, "step": S["step"], "acc_dev": S.get("acc"), "cfg": S["cfg"]},
          open(os.path.join(OUT, f"{tl}_vocab.json"), "w"), ensure_ascii=False)
print(tl, "ONNX:", ", ".join("%s %.1f МБ" % (os.path.basename(f), os.path.getsize(f) / 1e6) for f in (fe, fd)))
