#!/usr/bin/env python3
"""🎄 Праздничный режим «Розморозки» (24.12.2026): tools/ex/xmas_<de|en>.txt → words/data/exs/xmas_<de|en>.json
   {"w": [[слово, uk, ru]…], "e": {лемма: [[предложение, начало формы, длина, uk, ru]…]}}. Предложение попадает ко всем словам, которые в нём есть (формы — словарь tr2).
   И списки на озвучку: tools/voice/exs_list_<de|en>x.json (предложения) и …xw.json (слова) — то, чего ещё нет в words/audio/<язык>/ex. Запуск: python3 tools/xmas_build.py"""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H, "..")); sys.path.insert(0, "tools/voice"); sys.dont_write_bytecode = True
from lex import cyrb53, vkey
TOK = re.compile(r"[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+)*"); ART = re.compile(r"^(der|die|das|to|the|an?)\s+", re.I)
for tl in ("de", "en"):
    F, L = {}, {}; [F.update(json.load(open(f))) for f in glob.glob(f"words/data/tr2/{tl}/f*.json")]; [L.update(json.load(open(f))) for f in glob.glob(f"words/data/tr2/{tl}/l*.json")]
    def lem(w, start):
        v = F.get(w.lower().replace("’", "'")); v = [] if v is None else [x for x in v if x >= 0] if isinstance(v, list) else [v]; v = [L[str(x)] for x in v if str(x) in L]
        return {e[0].lower() for e in v if tl == "en" or start or e[0][:1].isupper() == w[:1].isupper()}
    W, E, S, head = [], collections.defaultdict(list), [], ""
    for l in open(f"tools/ex/xmas_{tl}.txt", encoding="utf8"):
        l = l.strip()
        if not l or l[0] == "#": continue
        p = [x.strip() for x in l.lstrip("!").strip().split(" | ")]
        if l[0] == "!":
            head = "" if p[0] == "-" else ART.sub("", p[0]).lower()
            if head: W.append(p)
            continue
        a, z = p[0].index("["), p[0].index("]"); s = p[0].replace("[", "").replace("]", ""); S.append(s); own = [s, a, z - a - 1, p[1], p[2]]
        if head: E[head].insert(sum(1 for x in E[head] if len(x) > 5), own + [1])
        M = list(TOK.finditer(s)); n = collections.Counter(m.group().lower() for m in M)
        for j, m in enumerate(M):
            if n[m.group().lower()] > 1: continue
            for k in lem(m.group(), j == 0 or bool(re.search(r"[.!?:„“\"«–]\s*$", s[:m.start()]))):
                if k != head and not any(x[0] == s for x in E[k]): E[k].append([s, m.start(), len(m.group()), p[1], p[2]])
    json.dump({"w": W, "e": {k: [x[:5] for x in v[:6]] for k, v in sorted(E.items())}}, open(f"words/data/exs/xmas_{tl}.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    if not os.path.isdir(f"words/audio/{tl}/ex"): raise SystemExit("нет записей рядом: сначала python3 tools/audio/push.py --pull")      # 25.12: mp3 — в ветке audio
    have, seen, A, B = set(json.load(open(f"words/audio/{tl}/index.json"))), set(), [], []
    for s, out in [(s, A) for s in S] + [(w[0], B) for w in W]:
        k = vkey(s); h = cyrb53(k)
        if k in seen or k in have or os.path.exists(f"words/audio/{tl}/ex/{h}.mp3"): continue
        seen.add(k); out.append([h, s, "f" if out is B or len(out) % 2 else "m"])
    json.dump(A, open(f"tools/voice/exs_list_{tl}x.json", "w"), ensure_ascii=False, separators=(",", ":")); json.dump(B, open(f"tools/voice/exs_list_{tl}xw.json", "w"), ensure_ascii=False, separators=(",", ":"))
    P = {ART.sub("", r[0]).lower() for lv in ("0", "A1", "A2") for r in json.load(open(f"words/data/sprint/{tl}_{lv}.json"))["w"]}
    print(tl, "слов", len(W), "предложений", len(S), "лемм", len(E), "слов пути 0–A2 с праздничным примером", len(P & set(E)), "из", len(P), "· озвучить предложений", len(A), "слов", len(B), "· уже в пути:", [w[0] for w in W if ART.sub("", w[0]).lower() in P])
