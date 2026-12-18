"""17.12. Доводка ключей уроков (check.json) перед выкладкой — lesson_check.build вызывает fix(o) до шифрования:

1. strip_label — метки грани перед ответом («weil: …», «Präsens + час: …», «Imperativ du: …», «jeder: …», «+R: …», «Dativ Mein …»).
   Их оставлял split_item после «+R», и даже верный ответ не совпадал с ключом (de95_U13 2.5.4: верно собранное предложение — «неверно»).
   Метки на кириллице («Образец:», «ЗА:», «Тезис:») — это образцы ответов, их не трогаем.
2. expand — сокращённые варианты «… ziehe ich mich gleich um.», «Du musst heute die Treppe nicht putzen, …»: «…» — то же, что в ответе.
   Вариант достраивается из ответа (та же перестановка слов — кусок ответа с тем же набором слов; иначе выравнивание по словам).

Другие верные порядки частей («Weil …, ruft …», «Den Techniker ruft …») в ключ не дописываются: их признаёт проверка порядка сайта
(sdcheck.js, topo — по разбору Sprich-Kern).
"""
import re

GRAM = r"(?:Imperativ|Präsens|Präteritum|Perfekt|Plusquamperfekt|Futur|Konjunktiv(?: II| I)?|Passiv|Dativ|Akkusativ|Genitiv|Nominativ|Plural|Singular|Komparativ|Superlativ|Infinitiv|Partizip(?: II| I)?)"
CYR = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґ]")


def strip_label(s):
    t = s.strip()
    m = re.match(r"^([^:«»\"]{1,40}):\s+(?=\S)", t)
    if m:
        lab = m.group(1).strip()
        if (lab.startswith(("+", "⬆", "↺", "-")) or (lab[:1].islower() or re.fullmatch(GRAM + r"(?:\s.*)?", lab)) and not CYR.search(lab)) \
                and not re.fullmatch(r"[A-Z]", lab) and len(lab.split()) <= 6:
            t = t[m.end():].strip()
    t = re.sub(r"^" + GRAM + r"\s+(?=[A-ZÄÖÜ])", "", t)            # «Dativ Mein Kollege …» — метка без двоеточия
    # 18.12 (скриншот преподавателя, en28_U13 2.5 п.5–6: верно собранное «Our puppy barks a lot, so I have to stay home.» — «неверно»):
    # пометки без двоеточия перед ответом — «-s Our puppy…» (грань), «+R Siehst du…», «⬆ Ich habe…», «↺ G03 Muss ich…», «⬆ B1 · Relativsatz (…) — Und was…»
    for _ in range(3):
        t0 = t
        m = re.match(r"^(?:\+R|⬆|↺)(?:\s+(?:[GES]\d{2}|[ABC][12](?:-[ABC][12])?))?\s*·\s*[^—:.?!]{1,90}?(?:\s+—\s+|:\s+)(?=\S)", t)
        if m: t = t[m.end():]
        t = re.sub(r"^(?:\+R|⬆|↺)(?:\s+[GES]\d{2})?\s+(?![ABC][12]\b|[GES]\d{2}\b)(?=[A-ZÄÖÜ„“\"'¿¡])", "", t)
        t = re.sub(r"^-[a-zäöüß]{1,4}\s+(?=[A-ZÄÖÜ])", "", t)
        t = re.sub(r"^[-•]\s+(?=[A-ZÄÖÜ])", "", t)
        if t == t0: break
    return t.strip()


# ---------- «…» в варианте ----------
def _tok(s):
    return re.findall(r"…|\.\.\.|[\w'’ÄÖÜäöüß-]+|[^\w\s]", s)


def _join(ts):
    s = ""
    for t in ts:
        if s and not re.fullmatch(r"[.,!?;:)»“]", t) and not s.endswith(("(", "„", "«")): s += " "
        s += t
    return s


def expand(alt, main):
    """«… ziehe ich mich gleich um.» + «Wenn ich nach Hause komme, ziehe ich mich sofort um.» → «Wenn ich nach Hause komme, ziehe ich mich gleich um.»"""
    A = ["…" if x == "..." else x for x in _tok(alt)]
    M = _tok(main)
    if "…" not in A or len(M) < 3: return None
    # перестановка тех же слов («… legen die Kinder sich …», «… wo das Frühstücksbuffet im Erdgeschoss ist?»): кусок ответа с тем же набором слов
    S, low = [x.lower() for x in A if x != "…"], [x.lower() for x in M]
    shape = "".join("w" if x == "…" else "t" for x in A); shape = re.sub("t+", "t", shape)
    if shape in ("wt", "tw", "wtw"):
        for i in range(len(M) + 1):
            for j in range(i, len(M) + 1):
                if (shape == "wt" and j != len(M)) or (shape == "tw" and i != 0): continue
                if sorted(low[i:j]) == sorted(S):
                    T = [x for x in A if x != "…"]
                    r = _ok(_join(M[:i] + T + M[j:]), main, alt)
                    if r: return r
    # опорное слово: «… weil der Handwerker …» — ответ режется прямо перед тем же словом («, weil»); «Du musst …, …» — после него
    if shape == "wt" and S:
        k = next((j for j in range(len(M)) if low[j] == S[0]), -1)
        if k > 0: return _ok(_join(M[:k] + [x for x in A if x != "…"]), main, alt)
    if shape == "tw" and S:
        k = max((j for j in range(len(M)) if low[j] == S[-1]), default=-1)
        if 0 <= k < len(M) - 1: return _ok(_join([x for x in A if x != "…"] + M[k + 1:]), main, alt)
    n, m = len(A), len(M)
    INF = float("inf")
    # D[i][j]: стоимость A[:i] против M[:j]; «…» берёт любой кусок M (в том числе пустой) бесплатно
    D = [[INF] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] == INF: continue
            c = D[i][j]
            if i < n and A[i] == "…":
                for k in range(j, m + 1):
                    if c < D[i + 1][k]: D[i + 1][k] = c; P[i + 1][k] = (i, j, "w")
                continue
            if i < n and j < m:
                x, y = A[i].lower(), M[j].lower()
                FN = {"i", "you", "he", "she", "we", "they", "it", "ich", "du", "er", "sie", "es", "wir", "ihr", "man", "the", "a", "an", "der", "die", "das", "ein", "eine"}
                cc = c + (0 if x == y else 2 if (x in FN or y in FN) else 1 if x[:1] == y[:1] else 1.4)   # похожее слово дешевле, местоимение / артикль — дороже
                if cc < D[i + 1][j + 1]: D[i + 1][j + 1] = cc; P[i + 1][j + 1] = (i, j, "s")
            if i < n and c + 1.5 < D[i + 1][j]: D[i + 1][j] = c + 1.5; P[i + 1][j] = (i, j, "i")
            if j < m and c + 1.5 < D[i][j + 1]: D[i][j + 1] = c + 1.5; P[i][j + 1] = (i, j, "d")
    if D[n][m] == INF: return None
    out, i, j = [], n, m
    while (i, j) != (0, 0):
        pi, pj, op = P[i][j]
        if op == "w": out[:0] = M[pj:j]
        elif op in "si": out[:0] = [A[pi]]
        i, j = pi, pj
    return _ok(_join(out), main, alt)


def _ok(r, main, alt):
    """достроенный вариант годится, если в нём нет «…», есть все слова варианта и заканчивается он как ответ (. ? !)"""
    if not r or "…" in r or r[0].isupper() != main.strip()[0].isupper(): return None
    if main.strip()[-1:] in ".?!" and r[-1:] != main.strip()[-1:]: return None
    w = re.findall(r"[\w'’ÄÖÜäöüß-]+", r.lower())
    if any(w[i] == w[j] and w[i] not in re.findall(r"[\w'’ÄÖÜäöüß-]+", (main + " " + alt).lower())[1:] for i in range(len(w)) for j in range(i + 1, min(i + 3, len(w)))): return None
    from collections import Counter
    cm, ca, cr = Counter(re.findall(r"[\w'’ÄÖÜäöüß-]+", main.lower())), Counter(re.findall(r"[\w'’ÄÖÜäöüß-]+", alt.lower())), Counter(w)
    if any(cr[x] > max(cm[x], ca[x]) for x in cr): return None                    # слово повторилось («weil er weil»)
    return r


# ---------- весь check.json ----------
def fix(o):
    log = []
    for num, e in o.get("ex", {}).items():
        for i, it in enumerate(e.get("a", [])):
            a0 = it.get("a", "")
            if not isinstance(a0, str): continue
            a = strip_label(a0)
            if a != a0: it["a"] = a; log.append(f"{num}.{i + 1}: метка снята «{a0[:len(a0) - len(a)].strip()}»")
            alt = []
            for v in it.get("alt", []):
                v2 = strip_label(v)
                if "…" in v2 or "..." in v2:
                    x = expand(v2, a)
                    if x: log.append(f"{num}.{i + 1}: «{v2}» → «{x}»"); v2 = x
                if v2 and v2 != a and v2 not in alt: alt.append(v2)
            if alt: it["alt"] = alt
            else: it.pop("alt", None)
    return log
