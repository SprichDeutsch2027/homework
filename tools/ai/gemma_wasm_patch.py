"""Граф Gemma 3 1B (onnx-community/gemma-3-1b-it-ONNX, model_q4.onnx) для браузеров без WebGPU.
WASM-сборка ONNX Runtime не умеет узел com.microsoft::GatherBlockQuantized (4-битные эмбеддинги). Заменяем его обычными
операциями ONNX над теми же весами: Gather строк → распаковка полубайтов (BitwiseAnd, BitShift) → (q − zero_point) × scale.
Веса не меняются и по-прежнему берутся с huggingface.co (model_q4.onnx_data); меняется только граф (~350 КБ):
  python3 tools/ai/gemma_wasm_patch.py <model_q4.onnx> words/lib/ai/gemma3-1b-q4-wasm.onnx [--check]
--check сравнивает логиты исходной и новой модели (нужны onnxruntime и model_q4.onnx_data рядом с исходным графом)."""
import sys, os, numpy as np, onnx
from onnx import helper, TensorProto, numpy_helper

src, dst = sys.argv[1], sys.argv[2]
m = onnx.load(src, load_external_data=False)
g = m.graph
node = next(n for n in g.node if n.op_type == "GatherBlockQuantized")
Q, ids, S, ZP = node.input; out = node.output[0]
attrs = {a.name: helper.get_attribute_value(a) for a in node.attribute}
assert attrs["bits"] == 4 and attrs["block_size"] == 32 and attrs["gather_axis"] == 0 and attrs["quantize_axis"] == 1
dims = {i.name: list(i.dims) for i in g.initializer}
V, half = dims[Q]; H = half * 2; NB = H // 32
P = "/model/embed_tokens/wasm/"
c = lambda name, arr: numpy_helper.from_array(np.array(arr), P + name)
g.initializer.extend([c("m15", np.uint8(15)), c("s4", np.uint8(4)), c("ax", np.array([-1], np.int64)),
                      c("shpv", np.array([0, 0, NB, 32], np.int64)), c("shpz", np.array([0, 0, NB], np.int64)), c("shpo", np.array([0, 0, H], np.int64))])
N = lambda op, ins, outs, **kw: helper.make_node(op, ins, [P + o for o in outs] if outs != [out] else outs, name=P + op + "_" + (outs[0] if outs != [out] else "out"), **kw)
p = lambda x: P + x
new = [
    N("Gather", [Q, ids], ["gq"], axis=0),
    N("BitwiseAnd", [p("gq"), p("m15")], ["lo"]), N("BitShift", [p("gq"), p("s4")], ["hi"], direction="RIGHT"),
    N("Unsqueeze", [p("lo"), p("ax")], ["lo1"]), N("Unsqueeze", [p("hi"), p("ax")], ["hi1"]),
    N("Concat", [p("lo1"), p("hi1")], ["lh"], axis=-1), N("Reshape", [p("lh"), p("shpv")], ["v"]), N("Cast", [p("v")], ["vf"], to=TensorProto.FLOAT),
    N("Gather", [ZP, ids], ["gz"], axis=0),
    N("BitwiseAnd", [p("gz"), p("m15")], ["zlo"]), N("BitShift", [p("gz"), p("s4")], ["zhi"], direction="RIGHT"),
    N("Unsqueeze", [p("zlo"), p("ax")], ["zlo1"]), N("Unsqueeze", [p("zhi"), p("ax")], ["zhi1"]),
    N("Concat", [p("zlo1"), p("zhi1")], ["zlh"], axis=-1), N("Reshape", [p("zlh"), p("shpz")], ["z"]), N("Cast", [p("z")], ["zf"], to=TensorProto.FLOAT),
    N("Unsqueeze", [p("zf"), p("ax")], ["zf1"]),
    N("Gather", [S, ids], ["gs"], axis=0), N("Unsqueeze", [p("gs"), p("ax")], ["gs1"]),
    N("Sub", [p("vf"), p("zf1")], ["d"]), N("Mul", [p("d"), p("gs1")], ["dq"]),
]
new.append(helper.make_node("Reshape", [p("dq"), p("shpo")], [out], name=P + "Reshape_out"))
k = list(g.node).index(node); g.node.remove(node)
for j, n in enumerate(new): g.node.insert(k + j, n)
# веса — тот же внешний файл, что у исходной модели
for i in g.initializer:
    for e in i.external_data:
        if e.key == "location": e.value = "model_q4.onnx_data"
os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
onnx.save(m, dst)
print("сохранено", dst, os.path.getsize(dst), "байт")

if "--check" in sys.argv:
    import onnxruntime as ort, shutil, tempfile
    d = os.path.dirname(os.path.abspath(src)); tmp = os.path.join(d, "_patched_check.onnx"); shutil.copy(dst, tmp)
    feeds = {}
    s0 = ort.InferenceSession(src, providers=["CPUExecutionProvider"]); s1 = ort.InferenceSession(tmp, providers=["CPUExecutionProvider"])
    for inp in s0.get_inputs():
        shp = [1 if isinstance(x, str) or x is None else x for x in inp.shape]
        if inp.name == "input_ids": feeds[inp.name] = np.array([[2, 105, 2364, 107, 9259, 236764, 1386]], np.int64)
        elif inp.name == "attention_mask": feeds[inp.name] = np.ones((1, 7), np.int64)
        elif inp.name == "position_ids": feeds[inp.name] = np.arange(7, dtype=np.int64)[None]
        elif "past" in inp.name:
            shp = [1 if isinstance(x, str) and "batch" in x else 0 if isinstance(x, str) else x for x in inp.shape]
            feeds[inp.name] = np.zeros(shp, np.float32)
    a = s0.run(["logits"], feeds)[0]; b = s1.run(["logits"], feeds)[0]
    print("макс. разница логитов", float(np.abs(a - b).max()), "argmax совпадает:", bool((a.argmax(-1) == b.argmax(-1)).all()))
    os.remove(tmp)
