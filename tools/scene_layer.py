#!/usr/bin/env python3
"""scene_layer.py — «сцена по шагам»: пункт сам говорит, кто говорит, что сделать и что сказать (23.12.2026, решение преподавателя:
«навскидку вообще непонятно, что хотят», «добавь анимации и интерактив»). Правила и образцы — tools/uebungen/REGELN.md, раздел 6.

  python3 homework_site/tools/scene_layer.py part1.html part2.html part3.html     — после interact.py, fx_layer.py и au_layer.py
  python3 homework_site/tools/scene_layer.py --report part3.html                  — что стоит и чего не хватает

Разметка пункта (номера шагов ставит CSS, волну у говорящего — этот скрипт):
  <p class="hl"><span class="n">1.</span>
    <span class="hl-r"><span class="au" data-au="x3_1_1"></span><span class="hl-v">👵</span><span class="hl-b">„Kommen die Möbel heute?“<i>Мебель приедет сегодня?</i></span></span>
    <span class="hl-r"><span class="hl-x" data-a="👦" data-r1="😎" data-r2="🙈"></span><span class="hl-t">Тим прав? [✅ да / ❌ нет]</span></span></p>
  .hl-r — шаг (строка); .hl-v — кто говорит (эмодзи): качается и двигает волну, пока звучит запись этого пункта; .hl-c — тихая подпись («снова Лена»);
  .hl-b — облачко реплики, <i> внутри — перевод на L1 (только L1, без немецких слов внутри); .hl-t — текст шага;
  .hl-x — кто реагирует на ответ: data-a — до ответа, data-r1 … data-r4 — после нажатия 1-й … 4-й кнопки (нет — 🤔).
Анимация — только CSS (:has): повторный запуск заменяет слой, на печати и при «уменьшить движение» всё неподвижно."""
import re, sys
MS, ME = "<!--hl-layer-->", "<!--/hl-layer-->"
CSS = """.hl{counter-reset:hl}
.hl .hl-r{display:flex;align-items:center;justify-content:center;gap:10px;margin:7px 0;padding:0 8px}.page .hl .hl-r{justify-content:flex-start}
.hl .hl-r::before{counter-increment:hl;content:counter(hl);flex:none;width:1.6em;height:1.6em;border-radius:50%;background:#7357F6;color:#fff;font:700 .62em/1.6em system-ui,sans-serif;text-align:center}
.hl .hl-t,.hl .hl-b{min-width:0;text-align:left}.hl .hl-c{font-size:.72em;color:#5B5F77}
.hl .hl-v,.hl .hl-x{flex:none;display:inline-block;font-size:1.5em;line-height:1}
.hl .hl-b{display:inline-block;padding:7px 15px;border-radius:16px 16px 16px 5px;background:linear-gradient(180deg,#F6F3FF,#EAE4FF);color:#2B2840;box-shadow:0 5px 14px rgba(60,40,140,.10);animation:hlPop .55s cubic-bezier(.2,.9,.3,1.25) both}
.hl .hl-r~.hl-r .hl-b{animation-delay:.45s;background:linear-gradient(180deg,#EAF6FF,#DCEEFF)}
.hl .hl-b i{display:block;font:400 .68em/1.35 system-ui,sans-serif;color:#6A6E88;margin-top:2px}
.hl .hl-q{flex:none;display:inline-flex;align-items:center;gap:3px;height:1.2em}.hl .hl-q u{display:block;width:4px;height:24%;border-radius:3px;background:#E39A2D;opacity:.45;transition:opacity .3s}
.hl:has(.au-b.on) .hl-q u,.hl:has(.au-s.on) .hl-q u{opacity:1;animation:hlEq .7s ease-in-out infinite alternate}
.hl .hl-q u:nth-child(2){animation-delay:-.45s!important}.hl .hl-q u:nth-child(3){animation-delay:-.2s!important}.hl .hl-q u:nth-child(4){animation-delay:-.6s!important}
.hl:has(.au-b.on) .hl-v,.hl:has(.au-s.on) .hl-v{animation:hlTalk .5s ease-in-out infinite alternate}
.hl .hl-x::before{content:attr(data-a)}
%s
.hl.fx-say{min-width:min(100%%,27em)}.hl.fx-say .ia-pick{margin-top:9px}.page .ex .hl.fx-say .ia-pick.sd-pk-solved{font-size:var(--pkfs,16px)!important;white-space:normal}.page .hl.fx-say .fx-sc.on .fx-sw::before{content:""}
@keyframes hlEq{from{height:18%%}to{height:100%%}}@keyframes hlTalk{from{transform:rotate(-4deg)}to{transform:translateY(-3px) rotate(5deg)}}
@keyframes hlPop{from{opacity:0;transform:translateY(8px) scale(.85)}to{opacity:1;transform:none}}
@keyframes hlRx{0%%{transform:scale(.4) rotate(-20deg)}60%%{transform:scale(1.45) rotate(8deg)}100%%{transform:none}}
@media (max-width:640px){.hl .hl-r{flex-wrap:wrap;padding:0}.hl .hl-b{flex:1 1 100%%;box-sizing:border-box}.hl .hl-t{flex:1 1 0}}
@media (prefers-reduced-motion:reduce){.hl *{animation:none!important}}@media print{.hl *{animation:none!important}.hl .hl-q{display:none}}
"""
RX = ".hl:has(.ia-opt.on:nth-of-type(@):not(.fx-sc *)) .hl-x::before,.hl:has(.fx-sc.on:nth-of-type(@)) .hl-x::before{content:attr(data-r@)}" \
     ".hl:has(.ia-opt.on:nth-of-type(@):not(.fx-sc *)) .hl-x,.hl:has(.fx-sc.on:nth-of-type(@)) .hl-x{animation:hlRx .7s cubic-bezier(.2,.9,.3,1.3)}"
CSS = CSS.replace("%s", "\n".join(RX.replace("@", str(k)) for k in (1, 2, 3, 4))).replace("%%", "%")
EQ = '<span class="hl-q" aria-hidden="true"><u></u><u></u><u></u><u></u></span>'
NEED = ("1.7", "1.8", "2.12", "2.13", "3.1", "3.3")                  # здесь пункт без сцены непонятен: задание упражнения в круге не видно


def inject(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(re.escape(MS) + r".*?" + re.escape(ME), "", s, flags=re.S)
    s = s.replace(EQ, "")
    s = re.sub(r'(<span class="hl-v">[^<]*</span>)', lambda m: m.group(1) + EQ, s)

    def rx(m):
        a = m.group(0)
        for k in (1, 2, 3, 4):
            if f"data-r{k}=" not in a: a = a[:-1] + f' data-r{k}="🤔">'
        return a
    s = re.sub(r'<span class="hl-x"[^>]*>', rx, s)
    layer = f"{MS}<style>{CSS}</style>{ME}"; i = s.rfind("</body>")
    open(path, "w", encoding="utf-8").write(s[:i] + layer + s[i:] if i >= 0 else s + layer)
    print(f"{path}: сцен — {len(re.findall(chr(60) + 'p class=.hl', s))}")


def report(path):
    s = open(path, encoding="utf-8").read(); out = []; bad = 0
    s = re.sub(r"<(style|script)\b.*?</\1>", "", s, flags=re.S)
    for m in re.finditer(r'<span class="num">([\d.]+)</span>(.*?)(?=<span class="num">|$)', s, re.S):
        n, b = m.groups(); ps = re.findall(r'<p\b[^>]*>(?=<span class="n">).*?</p>', b, re.S); hl = [p for p in ps if re.match(r'<p class="hl', p)]
        if hl: out.append(f"  {n}: сцена {len(hl)} из {len(ps)}")
        elif n in NEED and ps: out.append(f"  ⚠ {n}: нет сцены — REGELN, раздел 6"); bad += 1
        for k, p in enumerate(hl, 1):
            if p.count('class="hl-r"') < 2: out.append(f"  ✗ {n}.{k}: один шаг — нужны «послушай / прочитай» и «сделай»"); bad += 1
            for t in re.findall(r"<i>([^<]*)</i>", p):
                if re.search(r"[А-Яа-яІіЇїЄє]", t) and re.search(r"[A-Za-zÄÖÜäöüß]{3,}", t): out.append(f"  ✗ {n}.{k}: перевод вперемешку с изучаемым языком: «{t}»"); bad += 1
    print(path + ":"); print("\n".join(out) or "  сцен нет"); return bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--report": sys.exit(1 if sum(report(p) for p in a[1:]) else 0)
    for p in a: inject(p)
