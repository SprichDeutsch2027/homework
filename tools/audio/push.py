#!/usr/bin/env python3
"""Записи words/audio ↔ ветка audio (tools/audio/README.md).
  push.py [--push]   новые и изменённые mp3 рабочей папки → коммит в ветку audio, версия v.txt +1; --push — отправить
  push.py --pull     записи ветки audio → words/audio (для скриптов tools/voice)
  push.py --drop     убрать mp3 de/ и en/ из main: только если каждая запись уже есть в ветке audio на GitHub и host.json заполнен"""
import json, os, subprocess, sys, tempfile, time
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); os.chdir(R); DIRS = [f"words/audio/{l}/{d}" for l in ("de", "en") for d in ("f", "m", "lex", "ex")]
def git(*a, inp=None, env=None): return subprocess.run(["git", *a], input=inp, env={**os.environ, **(env or {})}, capture_output=True, text=True, check=True).stdout
def remote():
    try: git("fetch", "-q", "--depth=1", "origin", "audio"); return git("rev-parse", "FETCH_HEAD").strip()
    except subprocess.CalledProcessError: return ""
def tree(c): return {l.split("\t")[1]: l.split()[2] for l in git("ls-tree", "-r", c, "words/audio").splitlines()} if c else {}
def main():
    c = remote(); T = tree(c)
    if "--pull" in sys.argv:
        idx = tempfile.mktemp(); E = {"GIT_INDEX_FILE": idx}; git("read-tree", c, env=E); subprocess.run(["git", "checkout-index", "-f", "--stdin"], input="\n".join(k for k in T if k.endswith(".mp3")), text=True, env={**os.environ, **E}, check=True); return print("записей в words/audio:", len(T) - 1)
    F = sorted(f"{d}/{f}" for d in DIRS if os.path.isdir(d) for f in os.listdir(d) if f.endswith(".mp3"))
    if "--drop" in sys.argv:
        L = [l.split("\t") for l in git("ls-files", "-s", *DIRS).splitlines()]; miss = [p for m, p in L if p.endswith(".mp3") and p not in T]; host = json.load(open("words/audio/host.json")).get("u")
        if miss or not host: sys.exit(f"нельзя: нет в ветке audio — {len(miss)}, host.json — {host or 'пусто'}")
        git("rm", "-r", "-q", "--cached", *DIRS); open(".gitignore", "a").write("\n# озвучка — в ветке audio (tools/audio)\n" + "".join(f"/{d}/\n" for d in DIRS)); return print("убрано из main:", len(L), "— проверь и сделай коммит")
    H = git("hash-object", "-w", "--stdin-paths", inp="\n".join(F)).split(); ch = [(f, h) for f, h in zip(F, H) if T.get(f) != h]
    if not ch: return print("нового нет:", len(T))
    v = 1 + int(git("show", f"{c}:words/audio/v.txt").strip()) if c else 1; vh = git("hash-object", "-w", "--stdin", inp=f"{v}\n").strip(); idx = tempfile.mktemp(); E = {"GIT_INDEX_FILE": idx, "GIT_AUTHOR_NAME": "Claude", "GIT_AUTHOR_EMAIL": "noreply@anthropic.com", "GIT_COMMITTER_NAME": "Claude", "GIT_COMMITTER_EMAIL": "noreply@anthropic.com"}
    if c: git("read-tree", c, env=E)
    git("update-index", "--add", "--index-info", env=E, inp="".join(f"100644 {h}\t{f}\n" for f, h in ch + [("words/audio/v.txt", vh)])); t = git("write-tree", env=E).strip()
    n = git("commit-tree", t, *(["-p", c] if c else []), "-m", f"Озвучка v{v}: {len(ch)} записей", env=E).strip(); print("версия", v, "· записей", len(ch), "·", n[:9])
    if "--push" in sys.argv: git("push", "-q", "origin", f"{n}:refs/heads/audio"); h = json.load(open("words/audio/host.json")); h["v"] = v; json.dump(h, open("words/audio/host.json", "w")); print("отправлено в ветку audio; words/audio/host.json: v =", v, "— выложить в main, когда воркер покажет эту версию, 5–10 мин (иначе у учеников до недели играют старые записи из памяти браузера)")
main()
