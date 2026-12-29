#!/usr/bin/env python3
"""Озвучка текстов Hören (DTZ) теми же нейросетевыми голосами, что на сайте преподавателя (Pocket TTS, Kyutai:
немецкая модель german_24l, голоса alba — женский (f) и juergen — мужской (m); f2 / m2 — те же голоса без изменений).
Как в тренажёре сайта (tools/voice: build.py, fix.py): тишина по краям обрезается, mp3 48 кбит/с; если установлен
faster-whisper, каждый кусок слушает Whisper, и непохожий дубль пишется заново (до 4 попыток, остаётся лучший).
Тон и темп записи скрипт НЕ меняет (никаких asetrate/atempo/rubberband): именно такая обработка давала «роботизированный»
призвук, а Whisper его не замечает — поэтому запрет жёсткий, а скорость 0,9 для S1 даёт плеер страницы (с сохранением тона).

  python3 tts_dtz.py part2.json [hw.json …] [--out audio] [--only u03_h1,u03_h2]
  → audio/<id>.mp3, audio/<id>.hash, audio/<id>.qa.json (готовые записи с тем же текстом не пересоздаются)
  python3 tts_dtz.py part2.json --lint        только проверка текстов перед озвучкой (без модели, секунды)
  python3 tts_dtz.py part2.json --qa          только проверка уже готовых записей

ДВЕ ПРОВЕРКИ, всегда:
  1) ДО озвучки — тексты (lint): время и порядковые числа цифрами, сокращения и аббревиатуры (VHS, z. B.), адреса сайтов
     и почты, скобки и косые черты, символы (&, §, +), длинные номера, буквы не из немецкого алфавита, слишком длинные
     предложения. ОШИБКА останавливает озвучку (исправь текст; --force — озвучить всё равно), ВНИМАНИЕ — подумай.
  2) ПОСЛЕ озвучки — каждая запись (QA): Whisper слушает запись целиком (узнаваемость текста), темп (слов в минуту),
     паузы внутри, живость интонации (разброс высоты голоса по репликам: ровный тон = «робот»). Запись, не прошедшая
     проверку, пишется заново (до 2 раз), остаётся лучшая; итог — таблица OK / ПРОВЕРЬ.

Нужны: pip install --break-system-packages pocket-tts soundfile faster-whisper (≈5–7 минут, один раз в сессии; модели качаются с huggingface.co), ffmpeg.
Без faster-whisper озвучка идёт без проверки (одна попытка на кусок) — скрипт об этом пишет.
Если озвучка недоступна, скрипт пишет почему и выходит с кодом 2: страница тогда читает текст голосом браузера.
Перед репликой автоответчика (art "telefon") — сигнал, перед Durchsage — гонг, перед радио — короткая заставка.
Лицензии: Pocket TTS — веса CC BY 4.0 (подпись есть на сайте преподавателя)."""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile

VERSION = "dtz-tts-2"
VOICE = {"f": "alba", "m": "juergen", "f2": "alba", "m2": "juergen", "n": "alba"}
TRIES, GOOD = 4, 0.86
ABBR = [(r"\bz\.\s?B\.", "zum Beispiel"), (r"\bca\.", "circa"), (r"\bNr\.", "Nummer"), (r"\bStr\.", "Straße"), (r"\bu\.\s?a\.", "unter anderem"),
        (r"\bd\.\s?h\.", "das heißt"), (r"\bbzw\.", "beziehungsweise"), (r"\bevtl\.", "eventuell"), (r"\binkl\.", "inklusive"),
        (r"€", " Euro"), (r"\bEUR\b", "Euro"), (r"%", " Prozent"), (r"\bTel\.", "Telefon"), (r"\bMo\.", "Montag"), (r"\bFr\.", "Freitag")]


def tts_text(t):
    for a, b in ABBR: t = re.sub(a, b, t)
    t = re.sub(r"\s*(…|\.\.\.)\s*", ", ", t)
    t = re.sub(r"[„“”\"«»‚‘›‹]", "", t).replace("ı", "i")
    t = re.sub(r"\s+[–—]\s+", ", ", t)
    return re.sub(r"\s+", " ", re.sub(r",\s*([,.!?])", r"\1", t)).strip(" ,")


def chunks(t, limit=40):
    """длинную реплику режем по предложениям: модель обрывает очень длинный ввод"""
    parts, cur = [], ""
    for s in re.split(r"(?<=[.!?])\s+", t):
        if cur and len((cur + " " + s).split()) > limit: parts.append(cur); cur = s
        else: cur = (cur + " " + s).strip()
    if cur: parts.append(cur)
    return parts


def lint(tx):
    """проверка текста ДО озвучки: (ошибки, замечания)"""
    E, W = [], []
    for ln in tx.get("lines", []):
        t = ln.get("t", ""); q = f"«{t[:50]}…»" if len(t) > 50 else f"«{t}»"
        if not t.strip(): E.append("пустая реплика"); continue
        if ln.get("sp", "f") not in VOICE: E.append(f"голос {ln.get('sp')} — только f или m: {q}")
        if re.search(r"\b\d{1,2}[:.]\d{2}\b", t): E.append(f"время цифрами — напиши словами (um halb neun, um acht Uhr dreißig): {q}")
        if re.search(r"\b\d{1,2}\.\s+(?=[A-ZÄÖÜa-zäöü])", t): E.append(f"порядковое число цифрой («3. Stock», «1. März») — напиши словом (dritten, ersten): {q}")
        if re.search(r"www\.|https?:|@|\.de\b|\.com\b", t): E.append(f"адрес сайта или почты — модель читает его плохо; скажи словами («auf unserer Internetseite»): {q}")
        if re.search(r"[()\[\]/&§+=#*_]", t): E.append(f"скобки, косая черта или символ — перепиши словами: {q}")
        if re.search(r"[^\x00-\x7FäöüÄÖÜßéèàçñ„“”‚‘’–—…€%]", t): W.append(f"буквы не из немецкого алфавита (имя?) — модель может исказить; проверь на слух: {q}")
        for ab in re.findall(r"\b[A-ZÄÖÜ]{2,5}\b", t):
            if ab not in ("OK",): W.append(f"аббревиатура «{ab}» — лучше полностью (Volkshochschule) или так, как говорят (Ve-Ha-Es): {q}")
        if re.search(r"\b\d{5,}\b|\b\d{2,4}\s\d{2,4}\s\d{2,4}\b", t): W.append(f"длинный номер — модель читает числом; группы по две цифры словами или «unter der Nummer auf der Webseite»: {q}")
        for sent in re.split(r"(?<=[.!?])\s+", t):
            if len(sent.split()) > 28: W.append(f"предложение длиннее 28 слов — интонация сползает; раздели: «{sent[:50]}…»")
        if re.search(r"\b(z\.\s?B|bzw|usw|ca|evtl|Nr|Str|Tel)\.", t): W.append(f"сокращение — скрипт раскроет, но надёжнее написать полностью: {q}")
    return E, W


def pitch_st(w, sr):
    """разброс высоты голоса (полутоны) по озвученным кадрам: < 1,6 — ровный, «роботский» тон"""
    import numpy as np
    fr, hop = int(0.04 * sr), int(0.01 * sr); lo, hi = int(sr / 400), int(sr / 70); f0 = []
    for i in range(0, len(w) - fr, hop):
        x = w[i:i + fr]
        if np.sqrt(np.mean(x * x)) < 0.02: continue
        x = x - x.mean(); ac = np.correlate(x, x, "full")[fr - 1:]
        if ac[0] <= 0: continue
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / ac[0] > 0.45: f0.append(sr / k)
    if len(f0) < 20: return None
    st = 12 * np.log2(np.array(f0) / np.median(f0))
    st = st[np.abs(st) < 12]
    return float(np.std(st)) if len(st) > 10 else None


def texts_of(doc):
    ex = doc.get("exercises") or [dict(x, type="hoeren") for x in doc.get("hoeren", [])]
    for e in ex:
        if e.get("type") == "hoeren":
            if (e.get("beispiel") or {}).get("lines"): yield e["beispiel"]
            for tx in e.get("texte", []):
                yield tx


def text_hash(tx):
    return hashlib.md5(json.dumps([VERSION, tx.get("art"), tx.get("lines")], ensure_ascii=False).encode()).hexdigest()[:12]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+"); ap.add_argument("--out", default="audio"); ap.add_argument("--only", default="")
    ap.add_argument("--lint", action="store_true"); ap.add_argument("--qa", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    only = {x.strip() for x in a.only.split(",") if x.strip()}
    todo, alltx, nerr = [], [], 0
    for f in a.files:
        for tx in texts_of(json.load(open(f, encoding="utf-8"))):
            if not tx.get("id") or not tx.get("lines"):
                print("ВНИМАНИЕ: текст без id или без lines пропущен"); continue
            if only and tx["id"] not in only: continue
            alltx.append(tx)
            er, wa = lint(tx); nerr += len(er)
            for m in er: print(f"ОШИБКА {tx['id']}: {m}")
            for m in wa: print(f"ВНИМАНИЕ {tx['id']}: {m}")
            h = text_hash(tx); hp = os.path.join(a.out, tx["id"] + ".hash")
            if os.path.exists(os.path.join(a.out, tx["id"] + ".mp3")) and os.path.exists(hp) and open(hp).read().strip() == h:
                continue
            todo.append((tx, h))
    print(f"Проверка текстов: {len(alltx)} текстов, ошибок {nerr}")
    if a.lint: sys.exit(1 if nerr else 0)
    if nerr and not a.qa and not a.force: sys.exit("СТОП: исправь тексты (ОШИБКИ выше) и запусти снова; --force — озвучить как есть")
    if a.qa: todo = []
    elif not todo:
        print("Все записи уже готовы."); return
    try:
        import difflib, numpy as np, soundfile as sf, torch
        torch.set_num_threads(int(os.environ.get("THREADS", "2")))
        if not a.qa:
            from pocket_tts import TTSModel
            model = TTSModel.load_model(language="german_24l")
    except Exception as e:
        print(f"Озвучка недоступна ({type(e).__name__}: {str(e)[:160]}). Страница будет читать тексты голосом браузера.")
        sys.exit(2)
    sr = 24000 if a.qa else model.sample_rate; states = {}; cache = {}; stats = {"retake": 0, "low": []}
    try:
        from faster_whisper import WhisperModel
        from scipy.signal import resample_poly
        wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
    except Exception as e:
        wm = None; print(f"Проверка Whisper недоступна ({type(e).__name__}) — по одной попытке на кусок")
    norm = lambda x: re.sub(r"\s+", " ", re.sub(r"[^\wäöüß ]", " ", x.lower())).strip()

    def score(w, text):
        if wm is None: return 1.0
        a16 = resample_poly(w, 2, 3).astype(np.float32) if sr == 24000 else w
        heard = " ".join(x.text for x in wm.transcribe(a16, language="de", beam_size=5, condition_on_previous_text=False)[0])
        return difflib.SequenceMatcher(None, norm(heard), norm(text), autojunk=False).ratio()

    def trim(w, thr=0.012):   # тишина по краям куска, как silenceremove в build.py сайта
        idx = np.where(np.abs(w) > thr)[0]
        if not len(idx): return w
        a, b = max(idx[0] - int(0.03 * sr), 0), min(idx[-1] + int(0.08 * sr), len(w))
        return w[a:b]

    def say(text, sp):
        name = VOICE.get(sp, VOICE["f"])
        if name not in states: states[name] = model.get_state_for_audio_prompt(name)
        key = (text, sp)
        if key in cache: return cache[key]
        pieces = []
        for c in chunks(tts_text(text)):
            best, bs = None, -1.0
            for k in range(TRIES if wm else 1):
                w = trim(model.generate_audio(states[name], c, max_tokens=400).float().numpy().squeeze())
                s = score(w, c)
                if s > bs: best, bs = w, s
                if s >= GOOD: break
                stats["retake"] += 1
            if bs < GOOD: stats["low"].append((round(bs, 2), c[:70]))
            if pieces: pieces.append(np.zeros(int(0.45 * sr), np.float32))
            pieces.append(best)
        w = np.concatenate(pieces) if pieces else np.zeros(1, np.float32)
        cache[key] = w; return w

    def qa(tx, w, line_waves):
        """проверка записи ПОСЛЕ озвучки: узнаваемость, темп, паузы, живость интонации"""
        text = " ".join(tts_text(ln.get("t", "")) for ln in tx["lines"])
        r = {"id": tx["id"], "sek": round(len(w) / sr, 1)}
        if wm is not None:
            a16 = resample_poly(w, 2, 3).astype(np.float32) if sr == 24000 else w
            segs = list(wm.transcribe(a16, language="de", beam_size=5, condition_on_previous_text=False)[0])
            heard = " ".join(x.text for x in segs)
            r["whisper"] = round(difflib.SequenceMatcher(None, norm(heard), norm(text), autojunk=False).ratio(), 2)
            r["logprob"] = round(float(np.mean([x.avg_logprob for x in segs])), 2) if segs else None
        voiced = np.abs(w) > 0.012; speech = voiced.mean() * len(w) / sr
        r["wpm"] = round(len(text.split()) / max(len(w) / sr - 0.0, 1) * 60)
        run = mx = 0
        for v in voiced[::int(sr * 0.01)]:
            run = 0 if v else run + 1; mx = max(mx, run)
        r["pause"] = round(mx * 0.01, 1)
        ps = [p for p in (pitch_st(x, sr) for x in line_waves) if p is not None]
        r["ton"] = round(float(np.median(ps)), 1) if ps else None
        bad = []
        if r.get("whisper") is not None and r["whisper"] < 0.85: bad.append(f"Whisper {r['whisper']}")
        if not 100 <= r["wpm"] <= 175: bad.append(f"темп {r['wpm']} слов/мин")
        if r.get("logprob") is not None and r["logprob"] < -0.7: bad.append(f"Whisper неуверен ({r['logprob']}) — возможны искажения")
        if r["pause"] > 1.6: bad.append(f"пауза {r['pause']} с")
        if r["ton"] is not None and r["ton"] < 1.6: bad.append(f"ровный тон {r['ton']}")
        r["ok"] = not bad; r["why"] = ", ".join(bad)
        return r

    def tone(freqs, dur, vol=0.25):
        t = np.arange(int(dur * sr)) / sr
        return np.concatenate([(vol * np.sin(2 * np.pi * f * t) * np.exp(-3.5 * t)).astype(np.float32) for f in freqs])

    fx = {"durchsage": tone([784, 659, 523], 0.45), "telefon": tone([1000], 0.3, 0.18), "radio": tone([523, 659, 784, 1047], 0.18, 0.15)}
    os.makedirs(a.out, exist_ok=True); report = []
    if a.qa:   # только проверка готовых записей
        for tx in alltx:
            mp = os.path.join(a.out, tx["id"] + ".mp3")
            if not os.path.exists(mp): print(f"{tx['id']}: записи нет"); continue
            with tempfile.TemporaryDirectory() as d:
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp, "-ac", "1", "-ar", str(sr), f"{d}/x.wav"], check=True)
                w, _ = sf.read(f"{d}/x.wav", dtype="float32")
            report.append(qa(tx, w, [w] if len({ln.get("sp") for ln in tx["lines"]}) == 1 else []))
    for i, (tx, h) in enumerate(todo, 1):
        best = None
        for attempt in range(3):
            if attempt:   # повтор: новые дубли всех реплик текста
                for ln in tx["lines"]: cache.pop((ln.get("t", ""), ln.get("sp", "f")), None)
            seg, prev, lw = [], None, []
            if tx.get("art") in fx: seg += [fx[tx["art"]], np.zeros(int(0.5 * sr), np.float32)]
            for ln in tx["lines"]:
                sp = ln.get("sp", "f")
                if prev is not None: seg.append(np.zeros(int((0.7 if sp != prev else 0.45) * sr), np.float32))
                x = say(ln.get("t", ""), sp); seg.append(x); lw.append(x); prev = sp
            w = np.concatenate(seg); r = qa(tx, w, lw); r["попытка"] = attempt + 1
            if best is None or (r["ok"], r.get("whisper") or 0) > (best[1]["ok"], best[1].get("whisper") or 0): best = (w, r)
            if r["ok"]: break
            print(f"  {tx['id']}: не прошла проверку ({r['why']}) — пишу заново", flush=True)
        w, r = best; report.append(r)
        json.dump(r, open(os.path.join(a.out, tx["id"] + ".qa.json"), "w"), ensure_ascii=False)
        with tempfile.TemporaryDirectory() as d:
            sf.write(f"{d}/a.wav", w, sr)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/a.wav", "-af", "loudnorm=I=-18:TP=-2:LRA=11,apad=pad_dur=0.3",
                            "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "128k", os.path.join(a.out, tx["id"] + ".mp3")], check=True)
        open(os.path.join(a.out, tx["id"] + ".hash"), "w").write(h)
        print(f"[{i}/{len(todo)}] {tx['id']}: {len(w) / sr:.1f} с", flush=True)
    if todo: print("Готово:", len(todo), "записей в", a.out, f"· перезаписано дублей кусков: {stats['retake']}")
    for sc, c in stats["low"]: print(f"  ВНИМАНИЕ: Whisper узнал кусок на {sc} — послушай или упрости текст: «{c}»")
    if report:
        print("\nПроверка записей (норма: Whisper ≥ 0,85 и уверенность ≥ −0,7 · темп 100–175 слов/мин · пауза ≤ 1,6 с · тон ≥ 1,6 полутона):")
        print("id | сек | Whisper | уверенность | темп | пауза | тон | итог")
        for r in report:
            print(f"{r['id']} | {r['sek']} | {r.get('whisper', '—')} | {r.get('logprob', '—')} | {r['wpm']} | {r['pause']} | {r.get('ton') if r.get('ton') is not None else '—'} | "
                  + ("OK" if r["ok"] else "ПРОВЕРЬ: " + r["why"]))
        nb = sum(1 for r in report if not r["ok"])
        print(f"Итог: {len(report) - nb} из {len(report)} записей в норме" + (" — тексты «ПРОВЕРЬ» упрости и перезапусти, или послушай сам" if nb else ""))


if __name__ == "__main__":
    main()
