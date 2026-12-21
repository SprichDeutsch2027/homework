#!/usr/bin/env python3
"""КАНДИДАТ, не установлен: действует facet_train.py. Признаки и правила v2 (21.12.2026) — сравнить на новых днях и заменить, если лучше:
  python3 tools/facet_train_v2.py <папка kern> --compare 2026-12-20      (ничего не пишет: v1 и v2 обучаются на днях до даты, проверка — на днях с этой даты)
21.12: перекрёстная на обучающих 73,9 → 78,3 %, но на отложенных 70,2 → 65,3 % (разница — одна группа из 13 примеров; среднее по группам 69,0 / 69,6 %).
Обучение отсюда пишет только в model/facet_cand.json и model/facet_cand_log.jsonl — рабочую модель не трогает.

Sprich-Kern · распознавание грани ошибки (17.12.2026, план «Sprich-Kern на уроках», этап 5).

Лёгкий классификатор без больших моделей (только stdlib, работает за секунды): по паре «что сказал / набрал ученик → ключ»
(и, если есть, номер упражнения и уровень) угадывает грань ошибки так, как её подписывает вечерний разбор в kb/ep/*.jsonl.

Признаки — из разницы «сказал → ключ»: какие слова пропущены / лишние (артикль, предлог, модальный, отделяемая приставка,
Partizip II, kein/nicht, als/wie …), слова те же, но переставлены (и что именно сдвинулось: глагол, приставка, причастие),
позиция глагола (1-е место в вопросе, 2-е место, конец после dass/weil, инфинитив после модального), умлауты, окончания,
слово набрано не до конца, другое слово, выбор номера (①②③④); + правила (чистый умлаут). Модели — наивный Байес и ближайшие
соседи (Жаккар); какая лучше — решает перекрёстная проверка «без одной группы» на обучающих данных.

v2 (21.12.2026, по ошибкам на новых днях 17–19.12): недонабранный ответ («Mob» → «Mobel sind neu») сначала доводится до того, что ученик
в итоге набрал (settle, по attempts); слово сравнивается со своим полем ключа («a ‖ b»); служебное начало ключа («weil: », «-s », «Imperativ du: »)
срезается; правила по слову — Partizip II, мн. число, 3-е лицо (-t), погода, ie / ei; порядок слов — придаточное и главное проверяются отдельно,
местоимения Akk/Dat, место nicht, V2 и при коротком первом члене; «пробел на месте ü» — только если в ключе есть ä/ö/ü/ß.
Главная метрика и порог — прежние; рядом в журнале — точность без недонабранных ответов (acc_real): они почти все «лексика» и завышают общую.

Лексика по темам («лексика: аэропорт») сводится к «лексика»: тему по паре «сказал → ключ» не узнать, её добавляет разбор по уроку.

Отложенная проверка: каждая 5-я ГРУППА (ученик·урок·упражнение·пункт; по crc32, одна и та же от запуска к запуску) — попытки
одного пункта почти одинаковы, и откладывать отдельные примеры значило бы проверять модель на копиях обучающих.
Новая модель принимается, только если на отложенных точность ≥ 70 % и не ниже, чем у прежней модели на тех же отложенных.

  python3 tools/facet_train.py <папка kern>            → обучить; model/facet_cand.json (если принята) и строка в model/facet_cand_log.jsonl
  python3 tools/facet_train.py --selftest              → проверка на синтетических данных (без папки)
Использование: hear.py GET /facet?said=…&key=…[&ex=2.5&lvl=B1]; episodes.py — «facet_guess» у эпизодов-ошибок (подсказка разбору).
"""
import collections, datetime, glob, json, math, os, re, sys, zlib

VERSION = 2
MIN_EP = 50          # меньше подписанных ошибок — не обучаем
MIN_ACC = 0.70
CIRC = "①②③④⑤⑥⑦⑧⑨⑩"
ARTS = set("der die das den dem des ein eine einen einem einer eines".split())
NEG = set("kein keine keinen keinem keiner keines nicht".split())
PREPS = set("an auf aus bei bis durch für gegen hinter in im ins am ans mit nach neben ohne seit über um unter von vom vor zu zum zur zwischen ab".split())
MODALS = set("muss musst müssen müsst kann kannst können könnt will willst wollen wollt soll sollst sollen sollt darf darfst dürfen dürft möchte möchtest möchten mag magst mögen".split())
AUX = set("bin bist ist sind seid war waren warst habe hast hat haben habt hatte hatten werde wirst wird werden werdet wurde wurden".split())
SEPP = set("aus an ein auf mit zu ab vor zurück weg los fern nach her hin um zusammen fest weiter".split())
SUBJ = set("dass weil wenn ob obwohl damit bevor nachdem während falls".split())
PRON = set("ich du er sie es wir ihr man".split())
POSS = set("mein meine dein deine sein seine ihr ihre unser unsere euer eure".split())
DATP = set("mir dir ihm uns euch ihnen".split())
QW = set("wer was wo wann wie warum wohin woher welche welcher welches wieso".split())
FUNC = ARTS | NEG | PREPS | MODALS | AUX | SUBJ | PRON | DATP | QW | {"und", "oder", "aber", "als", "wie", "so", "auch", "noch", "schon", "sehr", "dort", "hier", "jetzt", "fast"}

def coarse(f):
    f = str(f or "").strip()
    return "лексика" if f.startswith("лексика") else f

def fold(w): return w.replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "ss")

def toks(s, keep_case=False):
    s = re.sub("[" + CIRC + "]", " ", str(s or "").replace("‖", " "))
    T = re.findall(r"[A-Za-zÄÖÜäöüß][\wÄÖÜäöüß'-]*", s)
    return T if keep_case else [t.lower() for t in T]

def wclass(w, cap=False):
    if w in ARTS: return "art"
    if w in NEG: return "neg"
    if w in MODALS: return "modal"
    if w in AUX: return "aux"
    if w in SUBJ: return "subj"
    if w in PREPS: return "prep"
    if w in PRON or w in DATP: return "pron"
    if w in ("als", "wie"): return "cmp"
    if cap: return "noun"
    if re.match(r"ge\w{2,}(t|en)$", w) or re.match(r"\w+ge\w{2,}(t|en)$", w) and w[:-2] not in FUNC: return "part2"
    if w in SEPP: return "sep"
    if re.search(r"(en|ern|eln)$", w): return "inf"
    return "other"

def sim(a, b):
    """похожесть слов 0..1 (общий префикс и совпадение букв без умлаутов)"""
    a, b = fold(a), fold(b)
    if not a or not b: return 0.0
    p = 0
    while p < min(len(a), len(b)) and a[p] == b[p]: p += 1
    return max(p / max(len(a), len(b)), 1 - _lev(a, b) / max(len(a), len(b)))

def _lev(a, b):
    if len(a) > 40 or len(b) > 40: return max(len(a), len(b))
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def clean_key(k):
    """ключ без служебного начала: «weil: …», «Imperativ du: …», «-s My …»"""
    k = re.sub(r"^\s*-\w{1,3}\s+(?=[A-ZÄÖÜ])", "", str(k or ""))
    return re.sub(r"^\s*[A-Za-zÄÖÜäöüß /]{2,24}:\s+(?=[A-ZÄÖÜ])", "", k)

def _grown(a, b):
    """b — тот же ответ, что a, но набранный дальше: поля те же, последнее непустое поле a — начало поля b"""
    A, B = [x.strip().lower() for x in str(a).split("‖")], [x.strip().lower() for x in str(b).split("‖")]
    if len(A) != len(B): return False
    d = [i for i in range(len(A)) if A[i] != B[i]]
    if len(d) != 1: return False
    x, y = A[d[0]], B[d[0]]
    return bool(x) and len(y) > len(x) and y.startswith(x)

def settle(said, attempts, key=""):
    """к чему пришёл набор: цепочка attempts, пока каждый следующий ответ продолжает предыдущий; → (ответ, был ли недонабран);
    до самого ключа не доводим: «kitten» → «kittens» — это уже исправление"""
    ok = lambda x: [f.strip().lower() for f in str(x).split("‖")][-1] in [f.strip().lower() for f in str(key).split("‖")] or toks(x) == toks(clean_key(key))
    s = str(said or ""); L = [str(x or "") for x in (attempts or [])]
    if L and L[0] == s: L = L[1:]
    t = False
    for x in L:
        if not _grown(s, x): break
        if ok(x): return s, True
        s, t = x, True
    return s, t

def fields(said, key):
    """поле ответа ↔ поле ключа, где они расходятся (последнее непустое поле ответа)"""
    A, B = [x.strip() for x in str(said or "").split("‖")], [x.strip() for x in str(key or "").split("‖")]
    if len(A) == 1 and len(B) == 1: return A[0], B[0]
    if len(A) == len(B):
        d = [i for i in range(len(A)) if A[i] and A[i].lower() != B[i].lower()]
        return (A[d[-1]], B[d[-1]]) if d else ("", "")
    if len(B) == 1:
        d = [x for x in A if x and x.lower() != B[0].lower()]
        return (max(d, key=lambda x: sim(x.lower(), B[0].lower())), B[0]) if d else ("", "")
    return "", ""

WEATHER = {"regnet": "regnen", "schneit": "schneien", "hagelt": "hageln", "donnert": "donnern", "blitzt": "blitzen"}
def _stem(w): return re.sub(r"(en|n)$", "", w)
def is_part2(b):
    return b not in FUNC and bool(re.match(r"(ge\w{2,}|(ab|an|auf|aus|ein|mit|vor|zu|weg|los|fern|nach|her|hin|um|zurück|zusammen|fest|weiter)ge\w{2,}|(be|ver|er|ent|zer|miss|unter|über)\w{2,}|\w{2,}ier)(t|en)$", b))
def word_rule(said, key):
    """грань по одному слову: форма глагола, мн. число, ie / ei (служебные слова рядом — артикль, sich — не мешают)"""
    a, b = fields(said, key); A, B = toks(a, True), toks(b, True)
    if not (1 <= len(A) <= 3 and 1 <= len(B) <= 2): return None
    skip = ARTS | {"sich", "a", "an", "the", "to"}
    A = [w for w in A if w.lower() not in skip] or A[-1:]; B = [w for w in B if w.lower() not in skip] or B[-1:]
    x, y = A[-1].lower(), B[-1].lower()
    if x == y or len(x) < 3 or len(y) < 3: return None
    if y in WEATHER and (x == WEATHER[y] or x in ("regen", "schnee", "gewitter", "hagel")): return "безличные глаголы погоды (es regnet / es schneit)"
    if B[-1][0].islower() and re.search(r"(en|ern|eln)$", x):
        core = lambda w: re.sub(r"(t|en|n)$", "", re.sub(r"^((ab|an|auf|aus|ein|mit|vor|zu|weg|los|fern|nach|her|hin|um|zurück|zusammen|fest|weiter)?)ge", r"\1", w))
        if is_part2(y) and "ge" in y[:9] and sim(core(x), core(y)) >= 0.55: return "Perfekt: Partizip II"
        if is_part2(y) and y in (_stem(x) + "t", _stem(x) + "et"): return "Perfekt: Partizip II"
        if y in (_stem(x) + "t", _stem(x) + "et"): return "спряжение: 3-е лицо (-t)"
    if A[-1][0].isupper() and B[-1][0].isupper():      # существительное: die Jacke → Jacken, das Passwort → Passwörter
        if len(y) > len(x) and re.fullmatch(re.escape(fold(x)) + r"(e|en|n|er|s|nen)", fold(y)): return "множественное число"
    elif B[-1][0].islower() and not re.search(r"[äöüß]", a + b) and y in (x + "s", x + "es") and re.search(r"[^aeiou]s$|es$", y): return "множественное число"
    if x != y and len(x) >= 5 and (x.replace("ie", "ei") == y or x.replace("ei", "ie") == y): return "написание: ei / ie"
    return None

def bucket(n): return "0" if n == 0 else "1" if n == 1 else "2-3" if n <= 3 else "4-7" if n <= 7 else "8+"

def features(said, key, ex="", lvl=""):
    F = set(); s = str(said or ""); k = clean_key(key)
    ex = str(ex or "").strip(); lvl = str(lvl or "").strip()
    if ex: F.add("ex:" + ex); F.add("part:" + ex.split(".")[0])
    if lvl: F.add("lvl:" + lvl[:3].lower())
    if "‖" in s: F.add("multi_field")
    sc = [c for c in s if c in CIRC]; kc = [c for c in k if c in CIRC]
    Kc = toks(k, True); K = [t.lower() for t in Kc]; S = toks(s)
    capset = {t.lower() for i, t in enumerate(Kc) if i and t[0].isupper()}
    if sc or kc:
        F.add("choice")
        if sc and kc and sc[0] != kc[0]: F.add("choice_wrong")
        if kc and len(K) > 2: F.add("choice_keytext")
    if not S: F.add("said_empty")
    if not K: F.add("key_empty")
    F.add("slen:" + bucket(len(S))); F.add("klen:" + bucket(len(K)))
    # что за предложение в ключе (важно для выбора номера и для порядка слов)
    for w in K:
        c = wclass(w, w in capset)
        if c in ("modal", "subj", "neg", "cmp", "part2", "aux"): F.add("key_has:" + c)
        if w in ("als", "wie"): F.add("key_has:" + w)
    if K:
        F.add("key0:" + wclass(K[0], False))
        if K[0] in AUX or K[0] in MODALS or (len(K) > 1 and K[1] in PRON and K[0] not in QW and K[0] not in PRON and K[0] not in ARTS and K[0] not in PREPS): F.add("key_q_verb1")
        if K[0] in PREPS or (K[0] not in PRON and K[0] not in ARTS and len(K) > 2 and (K[1] in AUX or K[1] in MODALS)): F.add("key_front_adv")
        if any(w in SUBJ for w in K): F.add("key_subclause")
        if len(K) > 2 and wclass(K[-1]) in ("part2", "inf", "sep"): F.add("key_end:" + wclass(K[-1]))
    # пробел на месте буквы внутри набранного слова («fl ssigkeit») — клавиатура без ä/ö/ü/ß
    for fld in s.split("‖") if re.search(r"[äöüßÄÖÜ]", k) else []:
        W = fld.split()
        if 2 <= len(W) <= 3 and re.fullmatch(r"[a-zäöü]{1,3}", W[0]) and W[0] not in FUNC and re.fullmatch(r"[a-zäöüß]{1,}", W[1]) and W[1] not in FUNC: F.add("char_gap")
    if len(K) == 1:      # одно слово в ключе: само служебное слово говорит о грани (ihm — Dativ, doch, wen …)
        F.add("key1:" + ("part2" if is_part2(K[0]) else wclass(K[0], Kc[0][0].isupper())))
        if K[0] in FUNC or K[0] in ("doch", "have", "has"): F.add("kw:" + K[0])
        if K[0] in DATP: F.add("key1:dat")
        if K[0] in QW or K[0] in ("wen", "wem", "wessen"): F.add("key1:qw")
    if not S or not K: return sorted(F)
    wr = None if sc or kc else word_rule(s, k)
    if wr: F.add("R:" + wr)
    rs = None if wr else sent_rule(S, K, Kc, k, bool(sc or kc))
    if rs: F.add("R:" + rs)
    # умлауты и правописание
    if fold(" ".join(S)) == fold(" ".join(K)) and S != K: F.add("umlaut_only")
    if S != K and 2 <= len(S) <= len(K) and not set(S) <= set(K) and all(any(a == b or (fold(a) == fold(b)) for b in K) for a in S): F.add("umlaut_only")      # «Mobel sind neu» — часть предложения, но ö пропущен
    if len(S) <= 3 and re.search(r"\b\w+ \w", s) and any(c in k for c in "äöüÄÖÜß") and fold(s.replace(" ", "")).lower().startswith(fold(k.replace(" ", "")).lower()[:3]): F.add("umlaut_gap")
    if len(S) <= 3 and any(c in k for c in "äöüÄÖÜ") and not any(c in s for c in "äöüÄÖÜ") and any(fold(a) == fold(b) or (len(a) > 2 and fold(b).startswith(fold(a))) for a in S for b in K if a != b): F.add("umlaut_missing")
    # набрано не до конца / другое слово / окончание / ge-
    if len(S) <= 3:
        best = [max((sim(a, b), b) for b in K) for a in S]
        if all(sc_ >= 0.99 for sc_, _ in best): F.add("same_word")
        for a, (sc_, b) in zip(S, best):
            if fold(b).startswith(fold(a)) and len(a) < len(b): F.add("prefix_of_key")
            elif sc_ < 0.45: F.add("other_word")
            elif sc_ < 0.99:
                if b.startswith("ge") and not a.startswith("ge") and fold(b[2:])[:3] == fold(a)[:3] or re.match(r"\w+ge", b) and "ge" not in a: F.add("ge_missing")
                elif fold(a)[:4] == fold(b)[:4]: F.add("ending")
                else: F.add("near_word")
        if any(a in ARTS for a in S) and not any(b in ARTS for b in K): F.add("extra_article")
        if any(a in ARTS for a in S) and any(b in ARTS for b in K) and not set(S) & set(K) & ARTS: F.add("article_diff")
        if any(w in DATP for w in S): F.add("said_datpron")
    ms, mk = collections.Counter(S), collections.Counter(K)
    miss, extra = mk - ms, ms - mk
    for w in miss: F.add("miss:" + wclass(w, w in capset))
    for w in extra: F.add("extra:" + wclass(w, False))
    if len(K) >= 3 and len(S) >= 3:
        common = sum((ms & mk).values()) / max(len(K), 1)
        F.add("overlap:" + ("hi" if common >= 0.8 else "mid" if common >= 0.5 else "lo"))
        if ms == mk and S != K: F.add("order_only")
        # что сдвинулось: позиции общих слов (первое вхождение)
        moved = set()
        for w in set(S) & set(K):
            ps, pk = S.index(w) / len(S), K.index(w) / len(K)
            if abs(ps - pk) > 0.15: moved.add(wclass(w, w in capset))
        for c in moved: F.add("moved:" + c)
        # позиция глагола
        vk = [i for i, w in enumerate(K) if w in AUX or w in MODALS]
        if vk:
            v = K[vk[0]]
            if v in S:
                isv = S.index(v)
                if vk[0] == 0 and isv != 0: F.add("verb1_broken")
                if vk[0] == 1 and isv != 1: F.add("v2_broken")
                if isv == 1 and S[0] in PRON and K[0] not in PRON: F.add("said_subject_first")
            if v in MODALS and K[-1] not in S[-1:]: F.add("modal_inf_not_end")
        if any(w in SUBJ for w in K):
            if K[-1] in S and S[-1] != K[-1]: F.add("subclause_verb_not_end")
        if wclass(K[-1]) == "part2" and K[-1] in S and S[-1] != K[-1]: F.add("part2_not_end")
        if "als" in K and K[-1] != "als":
            ia = K.index("als")
            if ia > 0 and wclass(K[ia - 1]) == "part2" and ("als" in S and K[ia - 1] in S and S.index(K[ia - 1]) > S.index("als")): F.add("part2_after_als")
        if any(w in SEPP for w in K) and any(w in SEPP and w in K for w in S):
            sp = next(w for w in S if w in SEPP and w in K)
            if (S.index(sp) / len(S) < 0.3) != (K.index(sp) / len(K) < 0.3) or abs(S.index(sp) / len(S) - K.index(sp) / len(K)) > 0.15: F.add("sep_moved")
        if any(w in NEG for w in K) and any(w in NEG for w in S) and abs(S.index(next(w for w in S if w in NEG)) / len(S) - K.index(next(w for w in K if w in NEG)) / len(K)) > 0.15: F.add("neg_moved")
        if ("als" in K) != ("als" in S) or ("wie" in K) != ("wie" in S): F.add("cmp_diff")
        if "?" in s and S[0] not in AUX and S[0] not in MODALS and S[0] not in QW and K[0] in (AUX | MODALS) | set(K[:1]): F.add("question_statement_order")
    return sorted(F)

# ---------------- правила (высокая точность, раньше модели) ----------------
RULES = [("umlaut_only", "написание: умлауты"), ("umlaut_gap", "написание: умлауты"), ("char_gap", "написание: умлауты")]
def rule(F):
    for f, lab in RULES:
        if f in F: return lab
    for f in F:
        if f.startswith("R:"): return f[2:]
    return None

def _fv(K):
    """индекс первого спрягаемого глагола ключа (вспомогательный / модальный / слово перед местоимением-подлежащим)"""
    for i, w in enumerate(K):
        if w in AUX or w in MODALS: return i
        if i and i + 1 < len(K) and (K[i + 1] in PRON or K[i + 1] in POSS) and w not in FUNC and w not in POSS and K[i - 1] not in ARTS and K[i - 1] not in POSS: return i
    return -1

def _v2(S, K, fv):
    """V2 после первого члена не с подлежащего: глагол сразу после него, потом подлежащее"""
    if fv < 1 or fv + 1 >= len(K) or K[0] in PRON or K[0] in QW or not (K[fv + 1] in PRON or K[fv + 1] in ARTS or K[fv + 1] in POSS or K[fv + 1] in DATP): return False
    if fv == 1 and K[0] in ARTS | POSS: return False
    return K[fv] not in S or S.index(K[fv]) != fv or S[0] != K[0]

def _pron_pair(W):
    """пара местоимений Akk + Dat подряд (sie mir, es dir, ihn uns) в любом порядке → (Akk, Dat) в порядке слов"""
    for i in range(len(W) - 1):
        a, b = W[i], W[i + 1]
        if i and W[i - 1] in ("geht", "ging", "ist", "war", "gefällt", "tut", "gibt"): continue
        if (a in ("es", "sie", "ihn") and b in DATP) or (b in ("es", "sie", "ihn") and a in DATP): return (a, b)
    return None

def _clause(W, Q):
    """кусок W от союза, целиком составленный из слов придаточного Q → (начало, конец)"""
    i = next((i for i, w in enumerate(W) if w in SUBJ), -1)
    if i < 0: return None
    left = collections.Counter(Q); j = i
    while j < len(W) and left[W[j]] > 0: left[W[j]] -= 1; j += 1
    return i, j

def sent_rule(S, K, Kc, k, choice):
    """грань порядка слов / конструкции — по строению предложения-ключа (только когда ученик собирал то же предложение)"""
    if choice or len(K) < 2: return None
    common = sum((collections.Counter(S) & collections.Counter(K)).values()) / len(K)
    if common < 0.5 or S == K: return None
    fv = _fv(K)
    q = k.rstrip().endswith("?") or len(K) == 2
    if q and K[0] not in QW and fv == 0 and S[0] != K[0]: return "порядок слов в вопросе (глагол на 1-м месте)"
    if len(K) < 4: return None
    pk, ps = _pron_pair(K), _pron_pair(S)
    if pk and ps and pk != ps and set(pk) == set(ps): return "порядок слов: местоимения (Akk/Dat)"
    if any(w in SUBJ for w in K) and any(w in SUBJ for w in S):
        # придаточное ключа — от союза до запятой / конца; глагол в нём у ученика последний → ошибка не в нём, а в главном
        Q = next((toks(c) for c in k.split(",") if any(w in SUBJ for w in toks(c))), K); Q = Q[next(i for i, w in enumerate(Q) if w in SUBJ):]
        c = _clause(S, Q)
        if not c or S[c[0]] != Q[0] or c[1] - c[0] < len(Q) or S[c[1] - 1] != Q[-1]: return "порядок слов: глагол в конце (dass/weil)"
        S2, n = S[:c[0]] + S[c[1]:], len(Q); i = next(i for i in range(len(K)) if K[i:i + n] == Q)
        K2 = K[:i] + K[i + n:]
        if S2 == K2: return None
        if i == 0 and S[0] == K[0]:      # Wenn …, schaue ich …: первый член — само придаточное
            if S2[:1] != K2[:1]: return "порядок слов: V2 (инверсия)"
        S, K = S2, K2; fv = _fv(K)
        if len(K) < 3: return None
        if fv == 1 and K[0] not in PRON and len(K) > 2 and S[0] == K[0] and S[1] != K[1] and K[2] in PRON: return "порядок слов: V2 (инверсия)"
    for i, w in enumerate(K):
        if w == "als" and i and wclass(K[i - 1]) == "part2": return "порядок слов: Partizip II перед als"
    if ("als" in K and "als" not in S) or ("wie" in K and "wie" not in S and "so" in K): return "сравнение: so … wie / als"
    for i, w in enumerate(K):
        nxt = K[i + 1] if i + 1 < len(K) else ""
        if w in SEPP - {"ein", "mit", "zu", "vor", "nach", "um"} and i > max(fv, 0) and (not nxt or nxt in ("wie", "als", "und")) and w in S:
            if S.index(w) != len(S) - (len(K) - i): return "отделяемая приставка"
    if any(w in MODALS for w in K) and S[-1] != K[-1] and (K[-1] == "sein" or re.search(r"(en|ern|eln)$", K[-1])): return "порядок слов: модальный глагол + инфинитив в конце"
    nk, ns = [w for w in K if w in NEG], [w for w in S if w in NEG]
    if nk and ns and S.index(ns[0]) != K.index(nk[0]):
        i, j = K.index(nk[0]), S.index(ns[0])
        if (K[i + 1:i + 2] != S[j + 1:j + 2]): return "отрицание: место nicht" if nk[0] == ns[0] == "nicht" else "отрицание kein / nicht"
    if _v2(S, K, fv): return "порядок слов: V2 (инверсия)"
    return None

# ---------------- модели ----------------
def nb_fit(X, Y, alpha=0.5):
    labs = sorted(set(Y)); N = len(Y); V = sorted({f for x in X for f in x})
    cnt = collections.Counter(Y); fc = {l: collections.Counter() for l in labs}
    for x, y in zip(X, Y): fc[y].update(x)
    M = {"kind": "nb", "labels": labs, "prior": {l: math.log(cnt[l] / N) for l in labs}, "lp": {}, "lq": {}}
    for l in labs:
        n = cnt[l]
        M["lp"][l] = {f: math.log((fc[l][f] + alpha) / (n + 2 * alpha)) for f in V if fc[l][f]}
        M["lq"][l] = {"_": math.log(alpha / (n + 2 * alpha)), "_n": n}
    M["vocab"] = V
    return M

def nb_scores(M, F):
    F = set(F) & set(M["vocab"]); out = {}
    for l in M["labels"]:
        n = M["lq"][l]["_n"]; s = M["prior"][l]; miss = M["lq"][l]["_"]; lp = M["lp"][l]
        for f in F: s += lp.get(f, miss)
        out[l] = s
    return out

def knn_scores(M, F, k=5):
    F = set(F); D = []
    for x, y in M["ex"]:
        x = set(x); j = len(F & x) / max(len(F | x), 1); D.append((j, y))
    D.sort(key=lambda t: -t[0]); out = collections.Counter()
    for j, y in D[:k]: out[y] += j + 1e-6
    return {l: math.log(out[l] + 1e-9) for l in M["labels"]}

def knn_fit(X, Y): return {"kind": "knn", "labels": sorted(set(Y)), "ex": [[sorted(x), y] for x, y in zip(X, Y)]}

def scores(M, F): return nb_scores(M, F) if M["kind"] == "nb" else knn_scores(M, F)

def softmax(sc):
    if not sc: return {}
    m = max(sc.values()); e = {l: math.exp(v - m) for l, v in sc.items()}; z = sum(e.values())
    return {l: v / z for l, v in e.items()}

def predict(M, said, key, ex="", lvl="", top=3):
    F = features(said, key, ex, lvl); r = rule(F)
    P = softmax(scores(M, F)) if M else {}
    if r:
        P = {l: p * 0.1 for l, p in P.items()}; P[r] = P.get(r, 0) + 0.9
    T = sorted(P.items(), key=lambda t: -t[1])[:top]
    return {"facet": T[0][0] if T else (r or ""), "p": round(T[0][1], 3) if T else (0.9 if r else 0), "top": [[l, round(p, 3)] for l, p in T], "feats": F}

# ---------------- данные ----------------
def load(K):
    raw = {}
    for p in sorted(glob.glob(os.path.join(K, "kb", "raw", "*.jsonl"))):
        for l in open(p, encoding="utf-8"):
            try: o = json.loads(l)
            except Exception: continue
            if o.get("type") == "error": raw[o.get("id")] = o
    D = []
    for p in sorted(glob.glob(os.path.join(K, "kb", "ep", "*.jsonl"))):
        for l in open(p, encoding="utf-8"):
            try: e = json.loads(l)
            except Exception: continue
            f = e.get("facet"); r = raw.get(e.get("id"))
            if not f or not r or not isinstance(f, str): continue
            g = "|".join(str(r.get(x, "")) for x in ("sess", "les", "ex", "item"))
            said, typing = settle(r.get("said", ""), r.get("attempts"), r.get("key", ""))
            D.append({"id": e["id"], "typing": typing, "said0": r.get("said", ""), "said": said, "key": r.get("key", ""), "ex": r.get("ex", ""), "lvl": r.get("level", ""), "y": coarse(f), "g": g})
    return D

def held(g): return zlib.crc32(g.encode("utf-8")) % 5 == 0

def featurize(D): return [features(d["said"], d["key"], d["ex"], d["lvl"]) for d in D]

def acc_of(M, D, X=None):
    X = X or featurize(D); ok = 0; err = collections.Counter()
    for d, F in zip(D, X):
        r = rule(F); y = r or (max(scores(M, F).items(), key=lambda t: t[1])[0] if M else "")
        if y == d["y"]: ok += 1
        else: err[(d["y"], y)] += 1
    return (ok / len(D) if D else 0.0), err

def logo_cv(fit, D, X):
    """перекрёстная проверка «без одной группы» (по группам пунктов)"""
    G = sorted({d["g"] for d in D}); ok = 0
    for g in G:
        tr = [i for i, d in enumerate(D) if d["g"] != g]; te = [i for i, d in enumerate(D) if d["g"] == g]
        if not tr: continue
        M = fit([X[i] for i in tr], [D[i]["y"] for i in tr])
        for i in te:
            r = rule(X[i]); y = r or max(scores(M, X[i]).items(), key=lambda t: t[1])[0]
            ok += y == D[i]["y"]
    return ok / max(len(D), 1)

def train(K, write=True, log=print):
    D = load(K); MD = os.path.join(K, "model"); os.makedirs(MD, exist_ok=True)
    mp, lp = os.path.join(MD, "facet_cand.json"), os.path.join(MD, "facet_cand_log.jsonl")
    rec = {"t": datetime.datetime.now().isoformat(timespec="seconds"), "v": VERSION, "n": len(D), "labels": len({d["y"] for d in D})}
    if len(D) < MIN_EP:
        rec.update(ok=False, why=f"мало подписанных ошибок: {len(D)} < {MIN_EP}"); log(rec["why"])
        if write: open(lp, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec
    TR = [d for d in D if not held(d["g"])]; HO = [d for d in D if held(d["g"])]
    Xtr, Xho = featurize(TR), featurize(HO)
    cv = {"nb": logo_cv(nb_fit, TR, Xtr), "knn": logo_cv(knn_fit, TR, Xtr)}
    kind = max(cv, key=cv.get); fit = nb_fit if kind == "nb" else knn_fit
    M = fit(Xtr, [d["y"] for d in TR])
    acc, err = acc_of(M, HO, Xho)
    real = [i for i, d in enumerate(HO) if not d["typing"]]      # без недонабранных ответов («Kü» → «Küche») — настоящие ошибки
    acc_real = acc_of(M, [HO[i] for i in real], [Xho[i] for i in real])[0] if real else None
    old = None
    try: old = json.load(open(mp, encoding="utf-8"))
    except Exception: pass
    old_acc = acc_of(old["m"], HO)[0] if old and old.get("m") else None
    accept = bool(HO) and acc >= MIN_ACC and (old_acc is None or acc >= old_acc)
    # принятая модель доучивается на всех данных (отложенные тоже), метрика — та, что на отложенных
    final = fit(Xtr + Xho, [d["y"] for d in TR + HO]) if accept else None
    rec.update(kind=kind, cv={k: round(v, 3) for k, v in cv.items()}, train=len(TR), hold=len(HO), hold_groups=len({d["g"] for d in HO}),
               acc=round(acc, 3), acc_real=None if acc_real is None else round(acc_real, 3), hold_real=len(real), old_acc=None if old_acc is None else round(old_acc, 3), ok=accept,
               errors=[[a, b, n] for (a, b), n in err.most_common(8)],
               by_label={l: c for l, c in collections.Counter(d["y"] for d in D).most_common()})
    if not accept: rec["why"] = "точность на отложенных < 70 %" if acc < MIN_ACC else "хуже прежней модели" if old_acc is not None else "нет отложенных"
    log(f"грань ошибки: {len(D)} подписанных, {rec['labels']} граней; модель {kind} (внутр. проверка nb {cv['nb']:.1%}, knn {cv['knn']:.1%});"
        f" отложенные {len(HO)} в {rec['hold_groups']} группах: {acc:.1%}" + (f" (без недонабранных, {len(real)}: {acc_real:.1%})" if real else "") + (f" (прежняя {old_acc:.1%})" if old_acc is not None else "") + (" → принята" if accept else f" → не принята: {rec['why']}"))
    if write:
        if accept:
            tmp = mp + ".tmp"
            json.dump({"v": VERSION, "made": rec["t"], "acc": rec["acc"], "hold": len(HO), "n": len(D), "kind": kind, "m": final}, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
            if os.path.isfile(mp): os.replace(mp, mp.replace(".json", ".prev.json"))
            os.replace(tmp, mp)
        open(lp, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec

# ---------------- для hear.py / episodes.py ----------------
_C = {"p": None, "mt": 0, "M": None}
def guess(K, said, key, ex="", lvl="", attempts=None):
    said, typing = settle(said, attempts, key)
    p = os.path.join(K, "model", "facet_cand.json")
    try:
        mt = os.path.getmtime(p)
        if _C["p"] != p or _C["mt"] != mt: _C.update(p=p, mt=mt, M=json.load(open(p, encoding="utf-8")))
    except Exception:
        return {"ok": False, "err": "нет модели (model/facet_cand.json)"}
    W = _C["M"]; r = predict(W["m"], said, key, ex, lvl)
    r.update(ok=True, model={"made": W.get("made"), "acc": W.get("acc"), "n": W.get("n")}); r.pop("feats", None)
    if typing: r["typing"] = True
    return r

# ---------------- сравнение с действующим facet_train.py на новых днях ----------------
def compare(K, since):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import facet_train as V1
    me = sys.modules[__name__]; res = {}
    for name, F in (("v1", V1), ("v2", me)):
        D = F.load(K); old = [d for d in D if d["id"][:10] < since]; new = [d for d in D if d["id"][:10] >= since]
        if not old or not new: print(f"нет данных: до {since} — {len(old)}, с {since} — {len(new)}"); return None
        M = F.knn_fit(F.featurize(old), [d["y"] for d in old])
        res[name] = [(F.rule(x) or max(F.scores(M, x).items(), key=lambda t: t[1])[0]) == d["y"] for d, x in zip(new, F.featurize(new))]
    G = collections.defaultdict(list)
    for i, d in enumerate(new): G[d["g"]].append(i)      # new — от v2 (последней), порядок и группы у обеих одни
    real = [i for i, d in enumerate(new) if not d["typing"]]
    out = {"since": since, "n": len(new), "groups": len(G), "real": len(real)}
    for v, ok in res.items():
        out[v] = {"acc": round(sum(ok) / len(ok), 3), "acc_real": round(sum(ok[i] for i in real) / len(real), 3) if real else None,
                  "by_group": round(sum(sum(ok[i] for i in L) / len(L) for L in G.values()) / len(G), 3)}
    dif = [sum(res["v2"][i] for i in L) - sum(res["v1"][i] for i in L) for L in G.values()]
    out["groups_v2_better"] = sum(x > 0 for x in dif); out["groups_v2_worse"] = sum(x < 0 for x in dif)
    print(json.dumps(out, ensure_ascii=False)); return out

# ---------------- самопроверка ----------------
def selftest():
    import random, tempfile
    random.seed(7); T = tempfile.mkdtemp(); os.makedirs(os.path.join(T, "kb", "raw")); os.makedirs(os.path.join(T, "kb", "ep"))
    S = [("Am Montag ist das Wetter schön.", ["am Montag das Wetter ist schön", "das Wetter am Montag ist schön"], "порядок слов: V2 (инверсия)", "2.5"),
         ("Ist es dort auch kalt?", ["es ist dort auch kalt?", "es ist auch kalt dort?"], "порядок слов в вопросе (глагол на 1-м месте)", "2.5"),
         ("Wir müssen um acht am Gate sein.", ["wir müssen sein um acht am Gate", "wir müssen um acht sein am Gate"], "порядок слов: модальный глагол + инфинитив в конце", "2.5"),
         ("Er sagt, dass er heute kommt.", ["er sagt dass er kommt heute", "er sagt dass kommt er heute"], "порядок слов: глагол в конце (dass/weil)", "2.5"),
         ("Die Möbel sind neu.", ["Die Mobel sind neu", "die Mobel sind neu"], "написание: умлауты", "2.8"),
         ("gelandet", ["landen", "landet"], "Perfekt: Partizip II", "1.5"),
         ("Bordkarte", ["Koffer", "Pass", "abgeben"], "лексика: аэропорт", "1.3"),
         ("Stühle", ["Tisch", "Bett", "Sofa"], "лексика: мебель", "1.3")]
    i = 0; raw, ep = [], []
    for g in range(40):
        key, saids, fac, ex = S[g % len(S)]
        for a in range(random.randint(1, 3)):
            i += 1; idd = f"d_{g}_{a}"
            raw.append({"id": idd, "type": "error", "sess": f"s{g}", "les": "L", "ex": ex, "item": str(g), "level": "B1", "said": random.choice(saids), "key": key})
            ep.append({"id": idd, "facet": fac})
    open(os.path.join(T, "kb", "raw", "d.jsonl"), "w").write("\n".join(json.dumps(o, ensure_ascii=False) for o in raw))
    open(os.path.join(T, "kb", "ep", "d.jsonl"), "w").write("\n".join(json.dumps(o, ensure_ascii=False) for o in ep))
    r1 = train(T); assert r1["ok"], r1
    r = guess(T, "es ist dort kalt?", "Ist es dort kalt?", "2.5", "B1"); print("guess:", r["facet"], r["p"])
    assert r["ok"] and r["facet"].startswith("порядок слов"), r
    assert guess(T, "Mobel", "Möbel")["facet"] == "написание: умлауты"
    r2 = train(T); assert r2["ok"] and r2["old_acc"] is not None
    assert os.path.isfile(os.path.join(T, "model", "facet_cand.prev.json"))
    # мало данных — не обучает
    T2 = tempfile.mkdtemp(); os.makedirs(os.path.join(T2, "kb", "ep")); r3 = train(T2); assert not r3["ok"]
    print("selftest ok:", r1["acc"], r1["kind"])

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit(0)
    if "--compare" in sys.argv:
        i = sys.argv.index("--compare"); compare(os.path.abspath(sys.argv[1]), sys.argv[i + 1]); sys.exit(0)
    K = next((a for a in sys.argv[1:] if not a.startswith("-")), os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    r = train(os.path.abspath(K))
    sys.exit(0)
