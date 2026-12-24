#!/usr/bin/env python3
"""🏺 «Ще раз, але інше речення» (24.12.2026): к каждому пункту 2.1 и 2.2 домашнего теста — новое предложение на то же правило. Ошибся в пункте → на «Золотих швах» (naht.html) через 1, 3 и 7 дней приходит новое предложение, а не заученное старое.
again.json: {"g1": [[["Ich ___ gestern lange gearbeitet.", "habe"]], …], "g2": [ … ]} — по порядку пунктов; у пункта 1–2 пары [предложение с ___, ответ].

  python3 homework_site/tools/again_build.py again.json --hw hw.html     проверка: число пунктов, пропуск, повтор старого предложения
  python3 homework_site/tools/lesson_publish.py --repo homework_site --id <id> --again again.json --push"""
import argparse, json, re, sys
CYR = re.compile("[А-Яа-яЁёІіЇїЄєҐґ]"); W_ = lambda s: re.findall(r"[^\W_]+", re.sub(r"<[^>]+>|_+", " ", s).lower())


def lint(d, page=""):
    E, W = [], []; txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)).lower()
    for g in ("g1", "g2"):
        L = d.get(g)
        if not isinstance(L, list) or not L: E.append(f"нет «{g}»"); continue
        n = len(set(re.findall(rf'id="{g}-p?(\d+)"', page)) or set(re.findall(rf'data-g="{g}"[^>]*data-i="(\d+)"', page)))
        if n and n != len(L): E.append(f"{g}: пунктов в тесте {n}, здесь {len(L)}")
        for i, P in enumerate(L, 1):
            if not P: W.append(f"{g}.{i}: нет нового предложения"); continue
            for p in P:
                if len(p) != 2 or not str(p[1]).strip(): E.append(f"{g}.{i}: нужна пара [предложение, ответ]"); continue
                s, a = p
                if s.count("___") != 1: E.append(f"{g}.{i}: пропуск ___ должен быть один: {s}")
                if CYR.search(s + a): E.append(f"{g}.{i}: кириллица в предложении")
                if len(W_(s)) < 3: W.append(f"{g}.{i}: мало контекста: {s}")
                t = " ".join(W_(s)); u = " ".join(W_(txt)) if txt else ""
                if u and len(t.split()) > 3 and t in u: E.append(f"{g}.{i}: это предложение уже есть в тесте: {s}")
                if re.search(r"(^|\s)" + re.escape(a.lower()) + r"(\s|[.,!?]|$)", s.lower()): W.append(f"{g}.{i}: ответ «{a}» уже стоит в предложении")
    return E, W


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("--hw"); x = a.parse_args()
    E, W = lint(json.load(open(x.file, encoding="utf-8")), open(x.hw, encoding="utf-8").read() if x.hw else "")
    for m in E: print("  ✗", m)
    for m in W: print("  ⚠", m)
    print("again.json:", "исправь ✗" if E else "всё на месте"); sys.exit(1 if E else 0)
