#!/usr/bin/env python3
"""Третий судья (Whisper medium, в отборе не участвовал): старая и новая запись каждой замены. python3 tools/voice/best_jury.py I N OLD_DIR NEW_DIR LIST.json OUT.json — LIST: [[путь, текст]…]; OUT: {путь: [старая, новая]}"""
import json, os, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
i, n = int(sys.argv[1]), int(sys.argv[2]); old, new, lst, out = sys.argv[3:7]; m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4); R = {}
def h(p, tl):
    if not os.path.exists(p): return None
    a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); a = np.concatenate([np.zeros(6400, "f"), a, np.zeros(8000, "f")]); return " ".join(s.text for s in m.transcribe(a, language=tl, beam_size=5, condition_on_previous_text=False, without_timestamps=True)[0]).strip()
L = json.load(open(lst))[i::n]
for z, (k, t) in enumerate(L):
    R[k] = [h(f"{old}/{k}", k[:2]), h(f"{new}/{k}", k[:2])]
    if z % 50 == 49 or z == len(L) - 1: json.dump(R, open(out, "w"), ensure_ascii=False); print(z + 1, "/", len(L), flush=True)
