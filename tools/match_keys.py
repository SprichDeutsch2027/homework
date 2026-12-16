#!/usr/bin/env python3
"""Ключи сопоставлений (div.match: «Половинки» 2.6, пары 1.2, 3.1 и т. п.) — пары «номер → буква» (16.12, просьба преподавателя).

Зачем: в видеоуроке и в круге play.js делит пары на страницы и листает их дальше после верного ответа ТОЛЬКО по ключу вида «1d, 2a, 3h…»
(mKey / mKeyOk). Ключ готовыми предложениями («Every morning I listen to my voice messages first.») или испорченный разбором («Dativ · 8.»)
→ пары не делятся, у ученика без круга нет «зеркала», страница у двоих разная, после верного ответа ничего не происходит.

  python3 tools/match_keys.py --audit                        все уроки: у каких сопоставлений ключ не даёт пар
  python3 tools/match_keys.py --fix lessons/<адрес>          починить check.json урока: пары выводятся сами (по предложениям ключа и половинкам на странице)
  python3 tools/match_keys.py --fix lessons/<адрес> --set 2.6=1d,2a,3h,4c,5b,6g,7j,8e    задать пары вручную (ключ прежний — в пояснение)

lesson_check.build() зовёт fix_obj() при каждой публикации: выводимые пары записываются сами, невыводимые — громкое ⚠⚠ ПАРЫ."""
import glob, html as H, json, os, re, sys

LET = re.compile(r"(?:^|[\s,;])(\d{1,2})\s*[-–—:.)]?\s*([a-z])(?![a-zа-яäöüß])")


def norm(s):
    s = H.unescape(re.sub(r"<[^>]+>", " ", s)).lower().replace("’", "'").replace("…", " ").replace("...", " ")
    return re.sub(r"\s+", " ", re.sub(r"[^\w' ]+", " ", s)).strip()


def page_matches(html):
    """номер упражнения → (левые [(номер, текст)], правые [(буква, текст)]) для каждого div.match на странице"""
    out = {}
    html = re.sub(r"<!--ia-layer-->.*?<!--/ia-layer-->", "", html, flags=re.S)
    for m in re.finditer(r'<span class="num">([\d.]+)</span>', html):
        num = m.group(1); nxt = re.search(r'<span class="num">', html[m.end():]); body = html[m.end(): m.end() + nxt.start()] if nxt else html[m.end():]
        mm = re.search(r'<div class="match">(.*)', body, re.S)
        if not mm: continue
        cells = re.findall(r'<div(?: class="(cb1?)")?>(.*?)</div>', mm.group(1), re.S)
        L, R = [], []
        for i in range(0, len(cells) - 2, 3):
            l, r = cells[i][1], cells[i + 2][1]
            ln = re.search(r'<span class="n">\s*(\d+)\.?\s*</span>', l); rn = re.search(r'<span class="n">\s*([a-z])\s*[.)]?\s*</span>', r)
            if ln: L.append((int(ln.group(1)), re.sub(r'<span class="n">.*?</span>', "", l)))
            if rn: R.append((rn.group(1), re.sub(r'<span class="n">.*?</span>', "", r)))
        if L and R: out[num] = (L, R)
    return out


def letters_of(e):
    """ключ check.json → список букв по левым пунктам (как play.js mKey) или None"""
    if not e or not isinstance(e.get("a"), list) or not e["a"]: return None
    A = [str(x.get("a", "")) for x in e["a"]]
    pr = list(LET.finditer(", ".join(A).lower()))
    if len(A) == 1 or len(pr) > len(A):
        out = {}
        for x in pr: out.setdefault(int(x.group(1)), x.group(2))
        if len([1 for v in out.values() if v]) >= 2: return [out.get(i + 1, "") for i in range(max(out))]
    one = [re.search(r"(?:^|[\s—–-])([a-zа-я])\)?\.?$", a.strip().lower()) or re.match(r"^([a-z])$", a.strip().lower()) for a in A]
    return [m.group(1) if m else "" for m in one]


def ok_letters(key, L, R):
    if not key: return False
    n = len(L); lets = {r[0] for r in R}
    return len(key) >= n and all(key[:n]) and len(set(key[:n])) == n and all(k in lets for k in key[:n])


def derive(e, L, R):
    """пары из готовых предложений ключа: левая половина + правая = предложение ключа (без «…», регистра и знаков)"""
    if not e or not isinstance(e.get("a"), list): return None
    sents = [norm(str(x.get("a", ""))) for x in e["a"]]
    if len(sents) == 1:                                    # всё одной строкой: «… · 2. … · 3. …»
        sents = [norm(x) for x in re.split(r"\s*·\s*\d+\.\s*|\s*\b\d+\.\s+", str(e["a"][0].get("a", ""))) if norm(x)]
    if len(sents) < len(L): return None
    out = []
    for i, (_, lt) in enumerate(L):
        s = sents[i]; l = norm(lt)
        if not s.startswith(l[: max(4, len(l) - 2)]): return None
        tail = s[len(l):].strip() if s.startswith(l) else s
        hit = [c for c, rt in R if norm(rt) and (tail == norm(rt) or tail.endswith(norm(rt)) and len(norm(rt)) >= .6 * len(tail) or s.endswith(norm(rt)) and len(norm(rt)) >= 4)]
        if len(hit) != 1: return None
        out.append(hit[0])
    return out if len(set(out)) == len(out) else None


def fix_obj(obj, pages, manual=None):
    """check.json (расшифрованный) + страницы урока → чинит ключи сопоставлений на месте; возвращает строки отчёта"""
    rep, PM = [], {}
    for h in pages: PM.update(page_matches(h))
    manual = manual or {}
    for num, (L, R) in sorted(PM.items()):
        e = obj.get("ex", {}).get(num)
        if num in manual:
            key = manual[num]
        else:
            if not e: rep.append(f"⚠⚠ ПАРЫ {num}: в ключах нет этого сопоставления — в видеоуроке пары не делятся на страницы и не листаются дальше"); continue
            if e.get("m") == "open" and not letters_of(e): continue
            key = letters_of(e)
            if ok_letters(key, L, R): continue
            key = derive(e, L, R)
            if not key:
                rep.append(f"⚠⚠ ПАРЫ {num}: ключ не даёт пар «номер — буква» ({json.dumps([x.get('a') for x in e['a']][:2], ensure_ascii=False)[:120]}) — "
                           f"в видеоуроке пары не делятся на страницы и не листаются дальше. Первой строкой ключа — «1d, 2a, 3h…» (и «Лишние: …»)."); continue
        if not ok_letters(key, L, R): rep.append(f"⚠⚠ ПАРЫ {num}: заданные пары не сходятся со страницей ({','.join(key)})"); continue
        old = [x.get("a") for x in (e or {}).get("a", []) if not re.fullmatch(r"\d{0,2}[a-z]", str(x.get("a", "")))]
        full = [str(a) for a in old if a and len(str(a).split()) >= 3]
        a = [{"a": k} for k in key[:len(L)]]      # как lesson_check для «1d, 2a…»: буква на пункт (site.js lxMatch, play.js mKey)
        if full: a[0]["n"] = (" · ".join(full))[:600]
        new = dict(e or {"t": "Половинки"}); new["m"] = "match"; new["a"] = a
        obj.setdefault("ex", {})[num] = new
        rep.append(f"✓ ПАРЫ {num}: {', '.join(str(i + 1) + x['a'] for i, x in enumerate(a))}")
    return rep


def bricks_check(obj, pages):
    """кирпичики («Собери предложение»: части через « / » и пустая строка): ключ должен состоять из всех частей.
    Обрывок ключа («Training noch bei mir vorbei?» вместо «Kommst du nach dem Training …») — верный ответ никогда не совпадает:
    нет «верно», нет перехода дальше в видеоуроке. Возвращает строки ⚠⚠ КИРПИЧИКИ."""
    out = []
    for h in pages:
        h = re.sub(r"<!--ia-layer-->.*?<!--/ia-layer-->", "", h, flags=re.S)
        for m in re.finditer(r'<span class="num">([\d.]+)</span>', h):
            num = m.group(1); nx = re.search(r'<span class="num">', h[m.end():]); body = h[m.end(): m.end() + nx.start()] if nx else h[m.end():]
            e = obj.get("ex", {}).get(num)
            if not e or e.get("m") != "items": continue
            for it in re.finditer(r'<p><span class="n">(\d+)\.</span>(.*?)</p>', body, re.S):
                inner = it.group(2)
                if '<span class="gap l"></span>' not in inner: continue
                head = H.unescape(re.sub(r"<[^>]+>", "", inner.split("<br>")[0])).strip()
                head = re.sub(r"^(Satz|Sentence|Речення|Предложение)\s*→\s*", "", head)
                if "→" in head: continue                    # «Вопрос к ответу» (слова-подсказки в начальной форме) — не кирпичики
                parts = head.split(" / ")
                n = int(it.group(1))
                if len(parts) < 3 or n > len(e["a"]): continue
                k, ch = norm(str(e["a"][n - 1].get("a", ""))), " ".join(norm(p) for p in parts)
                CON = {"not", "am", "is", "are", "will", "would", "have", "has", "had", "do", "does", "did", "us", "let"}
                miss = [x.strip() for x in parts if norm(x) and not re.search(r"(?:^| )" + re.escape(norm(x)) + r"(?: |$)", k)
                        and not (norm(x) in CON and "'" in k) and not re.search(re.escape(norm(x)), k)]
                if miss or len(k.split()) < .7 * len(ch.split()):      # в ключе должна быть КАЖДАЯ часть (обрывок «Aufzug, deshalb …» без «es gibt keinen»)
                    out.append(f"⚠⚠ КИРПИЧИКИ {num}.{n}: ключ «{e['a'][n - 1].get('a')}» короче частей ({' / '.join(x.strip() for x in parts)}) — верный ответ не будет засчитан. Проверь строку ключа.")
    return out


def _lc():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lesson_check as LC; return LC


def fix_dir(d, manual=None, write=True):
    LC = _lc(); slug = os.path.basename(os.path.normpath(d)); cp = os.path.join(d, "check.json")
    if not os.path.exists(cp): return [f"{slug}: нет check.json"]
    obj = LC.decode(json.load(open(cp, encoding="utf-8")), slug)
    pages = [open(p, encoding="utf-8").read() for p in sorted(glob.glob(os.path.join(d, "part*.html")))]
    before = json.dumps(obj, ensure_ascii=False, sort_keys=True); rep = fix_obj(obj, pages, manual)
    if write and json.dumps(obj, ensure_ascii=False, sort_keys=True) != before: json.dump(LC.encode(obj, slug), open(cp, "w", encoding="utf-8"))
    return [f"{slug}: {r}" for r in rep]


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("--audit", "--fix"): sys.exit(__doc__)
    if a[0] == "--audit":
        R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        for d in sorted(glob.glob(os.path.join(R, "lessons", "*", ""))):
            for r in fix_dir(d, write=False):
                if "⚠" in r or "✓" in r: print(r)
    else:
        man = {}
        if "--set" in a:
            for s in a[a.index("--set") + 1:]:
                if "=" in s: n, v = s.split("=", 1); man[n] = [x.strip()[-1] for x in v.split(",") if x.strip()]
        for r in fix_dir(a[1], man): print(r)
