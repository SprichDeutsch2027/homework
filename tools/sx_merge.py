# Готовый пакет разборов → tools/sx/sx_<язык>.json → words/data/sx (tools/sx_build.py). Сначала проверка tools/sx/validate.py.
#   python3 tools/sx_merge.py tools/sx/out/<имя>.json [--push]
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..")
f = sys.argv[1]; name = os.path.basename(f)
r = subprocess.run([sys.executable, os.path.join(HERE, "sx", "validate.py"), f], capture_output=True, text=True)
if not r.stdout.startswith("OK"): sys.exit("проверка не прошла:\n" + r.stdout[-2000:])
inp = json.load(open(os.path.join(HERE, "sx", "in", name), encoding="utf-8")); tl = inp["tl"]
src = os.path.join(HERE, "sx", f"sx_{tl}.json"); A = json.load(open(src, encoding="utf-8"))
key = lambda s: " ".join("".join(c if c.isalnum() or c == "'" else " " for c in s.lower().replace("’", "'")).split())
have = {key(o["s"]): i for i, o in enumerate(A)}; n = 0
for o in json.load(open(f, encoding="utf-8")):
    o.pop("id", None); k = key(o["s"])
    if k in have: A[have[k]] = o
    else: have[k] = len(A); A.append(o)
    n += 1
json.dump(A, open(src, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
subprocess.run([sys.executable, os.path.join(HERE, "sx_build.py")], check=True)
for p in (f, os.path.join(HERE, "sx", "in", name)):
    try: os.remove(p)
    except OSError: pass
print(f"Разборы: +{n} ({tl}), всего {len(A)}")
if "--push" in sys.argv:
    g = lambda *a: subprocess.run(["git", "-C", R, *a], capture_output=True, text=True)
    g("add", "tools/sx", "words/data/sx"); c = g("commit", "-q", "-m", f"Разборы предложений: {name}")
    if c.returncode == 0:
        g("pull", "--rebase", "-q"); p = g("push", "origin", "HEAD"); print("Выложено" if p.returncode == 0 else "push не удался: " + p.stderr[-300:])
