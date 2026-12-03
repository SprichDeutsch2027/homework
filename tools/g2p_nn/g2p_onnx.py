# Sprich-Stimme, Г1: модель чтения через onnxruntime (без PyTorch) — для сборки tools/ipa_build.py и замеров.
#   from g2p_onnx import NnG2P;  g = NnG2P("de");  g.words(["Sitzplatzreservierung"]) → [["z", "ˈɪ", ...]]  (звуки canon, ударение на гласной)
#   python3 tools/g2p_nn/g2p_onnx.py de Wort1 Wort2 …   → печатает IPA для показа
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "..", "words", "data", "g2p")
PAD, BOS, EOS, UNK, CAP = 0, 1, 2, 3, 4

class NnG2P:
    def __init__(self, tl, d=D):
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = os.cpu_count() or 2
        self.enc = ort.InferenceSession(os.path.join(d, f"{tl}_enc.onnx"), o, providers=["CPUExecutionProvider"])
        self.dec = ort.InferenceSession(os.path.join(d, f"{tl}_dec.onnx"), o, providers=["CPUExecutionProvider"])
        V = json.load(open(os.path.join(d, f"{tl}_vocab.json"))); self.vin = {s: i for i, s in enumerate(V["in"])}; self.vout = V["out"]

    def _enc(self, w):
        return ([CAP] if w[:1].isupper() else []) + [self.vin.get(c, UNK) for c in w.lower()]

    def words(self, ws, bs=256, maxlen=48):
        R = []
        for k in range(0, len(ws), bs):
            S = [self._enc(w) for w in ws[k:k + bs]]; L = max(len(s) for s in S)
            src = np.array([s + [PAD] * (L - len(s)) for s in S], dtype=np.int64)
            mem = self.enc.run(None, {"src": src})[0]
            ys = np.full((len(S), 1), BOS, dtype=np.int64); done = np.zeros(len(S), bool)
            for _ in range(maxlen):
                lp = self.dec.run(None, {"mem": mem, "src": src, "ys": ys})[0]
                nx = lp.argmax(-1); nx[done] = PAD
                ys = np.concatenate([ys, nx[:, None]], 1); done |= nx == EOS
                if done.all(): break
            for row in ys[:, 1:]:
                out = []
                for i in row:
                    if i == EOS: break
                    if i > CAP: out.append(self.vout[i])
                R.append(out)
        return R

if __name__ == "__main__":
    sys.path.insert(0, os.path.join(HERE, ".."))
    from ipa_g2p import display
    tl = sys.argv[1]; g = NnG2P(tl)
    for w, p in zip(sys.argv[2:], g.words(sys.argv[2:])): print(w, display(tl, p))
