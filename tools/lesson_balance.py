#!/usr/bin/env python3
"""⚖ Баланс частей для следующего урока (решение преподавателя 28.12.2026): минуты, верно / неверно, устная речь — по журналу Sprich-Kern (папка только читается).
  python3 tools/lesson_balance.py <папка kern> <последний урок ученика> [<прошлый урок>] [--have "1.9=2,1.5=5"]
     --have — сколько пунктов было в последнем уроке, если их уже сокращали (строка «Пункты сейчас» раздела ученика).
Упражнения целиком не убираются: сокращается ЧИСЛО ПУНКТОВ в тех, что съедают время, и только на ПОЛОВИНУ расчётного — баланс выравнивается постепенно; за один раз упражнение теряет не больше трети пунктов.
Цель — 20 · 20 · 20 минут из 60. Коллаж, пары, текст, 📌 и 1.0 не трогаем; в упражнении остаётся не меньше половины пунктов (П — не меньше 3).
Время — между событиями урока (разрыв больше 4 мин не считается). Ошибка — неверный ответ ученика, который он оставил хотя бы на 3 с; недописанное слово не ошибка.
Выбор вариантов сайт в ответы пишет не везде: там видны промахи (oops). Речь ученика — оценка сверху. Уроки короче 30 минут в расчёт не идут."""
import argparse, collections, glob, json, math, os, re, sys
GAP, GOAL = 240, {1: 20, 2: 20, 3: 20}
NAME = {1: "лексика", 2: "грамматика", 3: "говорение"}
KEEP = {"1.0", "1.1", "1.2", "1.3", "📌"}
FULL = {"П": 4, "1.9": 3, "1.11": 3, "1.5": 6, "1.6": 4, "1.7": 3, "1.12": 2, "1.10": 6, "2.0": 3, "2.1": 6, "2.3": 6, "2.4": 6, "2.5": 6, "2.6": 6, "2.8": 4, "2.12": 3, "2.13": 4}
FULL_ST = {**FULL, "1.5": 4, "1.10": 4, "2.1": 4, "2.4": 4, "2.5": 4, "2.6": 4, "2.13": 3}


def jl(p):
    for l in open(p, encoding="utf-8"):
        try: yield json.loads(l)
        except ValueError: pass


def norm(s): return " ".join(str(s or "").lower().replace("’", "'").split())
def typing(a, k):
    A, K = norm(a).split("‖"), norm(k).split("‖")
    return len(A) != len(K) or all(y.strip().startswith(x.strip()) for x, y in zip(A, K)) or any(not x.strip() for x in A) or len(norm(a)) < .6 * len(norm(k))


def read(kern, sl):
    E, S, X = [], {}, collections.OrderedDict()
    for f in glob.glob(os.path.join(kern, "data", "*", "*")):
        e = f.rsplit(".", 1)[-1]
        if e == "jrnl":
            for r in jl(f):
                if str(r.get("page") or "").split("/")[0] == sl: E.append(r)
        elif e in ("pend", "jsonl"):
            for r in jl(f):
                c = r.get("ctx") or {}
                if str(c.get("page") or "").split("/")[0] == sl and not r.get("rec"): S[r.get("id")] = (c.get("t0") or 0, str(c.get("ex") or ""), float(r.get("dur") or 0))
    E.sort(key=lambda r: r["t"])
    def P(n, pg): m = re.search(r"part([123])", pg or ""); return int(m[1]) if m else int(n[0]) if n[:1] in "123" and n[1:2] == "." else 1
    def x(n, pg): return X.setdefault(n, {"p": P(n, pg), "name": "", "s": 0.0, "it": {}, "oops": 0, "say": 0.0, "k": 0, "n": 0, "oral": False})
    cur, last = None, None
    for r in E:
        pg, n = r["page"], str(r.get("ex") or "") if r.get("ev") != "outline" else ""
        if r["ev"] == "outline":
            for q in r["ex"]:
                y = x(str(q["num"]), pg); y["name"] = q.get("name") or y["name"]; y["n"] = max(y["n"], q.get("n") or 0); y["oral"] |= bool(q.get("oral"))
        if last is not None and cur:
            d = (r["t"] - last) / 1000
            if d <= GAP: X[cur]["s"] += d
        last = r["t"]
        if r["ev"] == "view" and n: x(n, pg); cur = n
        elif r["ev"] == "oops" and n: x(n, pg)["oops"] += 1
        elif r["ev"] == "ans" and n: x(n, pg)["it"].setdefault(r.get("i"), []).append(r)
    for t, n, d in S.values():
        if n in X: X[n]["say"] += d; X[n]["k"] += d >= 1.5
    for y in X.values():
        y["ok"] = y["bad"] = 0; y["wr"] = []
        for L in y["it"].values():
            L.sort(key=lambda r: r["t"]); w = None
            for i, r in enumerate(L):
                hold = (L[i + 1]["t"] - r["t"]) / 1000 if i + 1 < len(L) else 99
                if r["st"] == "bad" and r.get("by") != "t" and hold >= 3 and not typing(r.get("a"), r.get("key")): w = w or r
            if w: y["bad"] += 1; y["wr"].append(f"{w['a']} → {w['key']}")
            elif any(r["st"] == "ok" for r in L): y["ok"] += 1
    return X, len({r["t"] for r in E})


def table(X):
    T = {p: {"min": 0, "say": 0, "ok": 0, "bad": 0, "open": 0, "all": 0} for p in (1, 2, 3)}
    for n, y in X.items():
        t = T.get(y["p"])
        if not t: continue
        t["min"] += y["s"] / 60; t["say"] += y["say"] / 60; t["ok"] += y["ok"]; t["bad"] += y["bad"]; t["all"] += 1; t["open"] += y["s"] >= 30
    return T


def pct(a, b): return f"{round(100 * a / (a + b))} %" if a + b else "нет ответов"


def usual(sl): return re.match(r"(de|en|be)\d", sl) and not re.match(r"de9\d\d_", sl)
def floor(n, k): return max(3 if n == "П" else 2 if k > 2 else 1, math.ceil(k / 2))


def change(G, avg, have):
    """сколько пунктов оставить: лишние минуты части пополам, по одному пункту за круг, начиная с упражнений, где пункт самый долгий"""
    sl, X = G[0][0], G[0][1]; base = (FULL_ST if "_Starter_" in sl else FULL) if usual(sl) else {}; out, now = [], dict(have)
    for p in (1, 2):
        C = {}
        for n in dict.fromkeys([*X, *(base if len(X) else [])]):
            y = X.get(n); q = y["p"] if y else 2 if n[0] == "2" or n == "1.10" else 1
            k = have.get(n) or (y["n"] if y and y["n"] > 1 else 0) or base.get(n) or 0
            if n in KEEP or q != p or k < 2 or not (y or n in base): continue
            m = [r[1][n]["s"] / 60 for r in G if n in r[1] and r[1][n]["s"] >= 60]
            C[n] = [k, k, min(10, sum(m) / len(m) if m else 0) / k]
        over = avg[p] - GOAL[p]
        if over >= 3:
            want, got = over / 2, 0.0
            while got < want:
                L = [n for n in sorted(C, key=lambda n: -C[n][2]) if C[n][1] > max(floor(n, base.get(n) or C[n][0]), C[n][0] - max(1, round(C[n][0] / 3))) and C[n][2] >= .3]
                if not L: break
                for n in L:
                    if got >= want: break
                    C[n][1] -= 1; got += C[n][2]
            out.append((p, over, got, [(n, a, b) for n, (a, b, _) in C.items() if b < a]))
        elif over <= -4:
            up = [(n, a, a + 1) for n, (a, _, _) in C.items() if a < (base.get(n) or a)][:2]
            if up: out.append((p, over, 0, up))
    for _, _, _, L in out: now.update({n: b for n, _, b in L})
    return out, {n: k for n, k in now.items() if k != base.get(n)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("kern"); ap.add_argument("slug", nargs="+"); ap.add_argument("--have", default=""); a = ap.parse_args(); R = []
    have = {k.strip(): int(v) for k, v in (z.split("=") for z in a.have.replace("—", "=").split(",") if "=" in z)}
    for sl in a.slug[:2]:
        X, ev = read(a.kern, sl)
        if not ev: print(f"{sl}: журнала нет"); continue
        T = table(X); s = sum(t["min"] for t in T.values()) or 1; R.append((sl, X, T, s)); print(f"\n{sl} · {s:.0f} мин")
        for p in NAME:
            t = T[p]; print(f"  {NAME[p]}: {t['min']:.0f} мин ({100 * t['min'] / s:.0f} %) · открыто упражнений {t['open']}" + (f" из {t['all']}" if t["all"] else "") + f" · верно сразу {pct(t['ok'], t['bad'])} · речь ученика ~{min(t['say'], t['min']):.0f} мин")
    if not R: print("⚖ журнала нет"); return
    print("\nПоследний урок по упражнениям (мин · верно / с ошибкой · промахи · речь, мин):")
    for n, y in R[0][1].items():
        if y["s"] >= 30 or y["it"]: print(f"  {n} {y['name']}: {y['s'] / 60:.1f} · {y['ok']}/{y['bad']} · {y['oops']} · {min(y['say'], y['s']) / 60:.1f}" + (" · ошибки: " + "; ".join(y["wr"][:3]) if y["wr"] else ""))
    G = [r for r in R if r[3] >= 30 and all(r[2][p]["min"] or p == 3 for p in (1, 2))]
    if not G: print("\n⚖ Для вывода мало данных: урока длиннее 30 минут с обеими первыми частями в журнале нет. Пункты не сокращать."); return
    avg = {p: sum(r[2][p]["min"] * min(1, 60 / r[3]) for r in G) / len(G) for p in NAME}; lack = {p: GOAL[p] - avg[p] for p in (2, 3)}
    ok = sum(r[2][2]["ok"] for r in G); bad = sum(r[2][2]["bad"] for r in G); weak = ok + bad >= 5 and ok / (ok + bad) < .7
    if weak: lack[2] += 5
    need = max(lack, key=lack.get) if max(lack.values()) >= 3 else 0
    print(f"\n⚖ В среднем, мин (уроков в расчёте: {len(G)}): лексика {avg[1]:.0f} · грамматика {avg[2]:.0f} · говорение {avg[3]:.0f}; цель 20 · 20 · 20")
    print("Больше нужно: " + ({2: "грамматики", 3: "говорения"}[need] if need else "ничего, баланс ровный") + (f" (грамматика: верно сразу {pct(ok, bad)})" if ok + bad else "") + (f"; ещё не хватает {'говорения' if need == 2 else 'грамматики'}" if need and min(lack.values()) >= 5 else ""))
    out, now = change(G, avg, have)
    for p, over, got, L in out: print(f"Пункты · {NAME[p]}: " + ("; ".join(f"{n}: {x} → {y}" for n, x, y in L) or "сокращать нечего") + (f" (лишних ~{over:.0f} мин, сейчас убираем до половины: ~{got:.0f} мин)" if over > 0 else " (вернуть: части не хватает времени)"))
    if not out: print("Пункты: как в прошлом уроке")
    print("Пункты сейчас: " + (", ".join(f"{n}={k}" for n, k in now.items()) or "полный состав"))


if __name__ == "__main__": main()
