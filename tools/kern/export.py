#!/usr/bin/env python3
"""Sprich-Kern: веса разборщика (tools/kern/train.py) → файлы для браузера.

  python3 tools/kern/export.py /tmp/kern/de words/data/kern/de
Пишет model.bin и meta.json. model.bin: 4 байта — длина заголовка, заголовок JSON {name: [вид, форма, смещение]},
дальше данные (выровнены по 4 байтам): матрицы — int8 построчно + float32 масштаб строки («q8»), векторы — float32 («f32»).
parse.js читает так же. Потеря точности от 8 бит проверяется tools/kern/ud_eval.js.
"""
import sys, os, json, struct, shutil
import numpy as np, torch

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
sd = torch.load(f"{src}/model.pt", map_location="cpu")
meta = json.load(open(f"{src}/meta.json"))
L = len(meta["labels"])
head, blobs, off = {}, [], 0


def put(name, a, q):
    global off
    a = np.asarray(a, dtype=np.float32)
    if q:
        a2 = a.reshape(a.shape[0], -1)
        sc = np.abs(a2).max(1) / 127.0
        sc[sc == 0] = 1e-8
        qi = np.clip(np.round(a2 / sc[:, None]), -127, 127).astype(np.int8)
        b = sc.astype(np.float32).tobytes() + qi.tobytes()
        head[name] = ["q8", list(a2.shape), off]
    else:
        b = a.tobytes()
        head[name] = ["f32", list(a.shape), off]
    b += b"\0" * ((-len(b)) % 4)
    blobs.append(b); off += len(b)


for k, v in sd.items():
    v = v.numpy()
    if k == "Wlab": v = v.reshape(L * v.shape[1], v.shape[2])
    put(k, v, v.ndim == 2 and v.size >= 4096)
hj = json.dumps(head).encode()
hj += b" " * ((-len(hj)) % 4)
with open(f"{dst}/model.bin", "wb") as f:
    f.write(struct.pack("<I", len(hj))); f.write(hj)
    for b in blobs: f.write(b)
json.dump(meta, open(f"{dst}/meta.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(dst, os.path.getsize(f"{dst}/model.bin") // 1024, "КБ +", os.path.getsize(f"{dst}/meta.json") // 1024, "КБ словарь")
