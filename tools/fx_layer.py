#!/usr/bin/env python3
"""FX-слой страницы урока (22.12, решение преподавателя: «слова исчезают и появляются, стильно и под дизайн сайта», 3D).
Ставится в страницу так же, как interact.py — между <!--fx-layer--> и <!--/fx-layer-->; повторный запуск заменяет слой.
Работает вместе со слоем interact.py и с кругом сайта (play.js): обработчики — через document, состояние — по номеру упражнения.

Разметка, которую понимает слой:
  span.fx-f[data-l="1|2|3"]   — «исчезающая опора»: слово или кусок реплики. Слова с data-l ≤ ступени упражнения скрыты
                                 (размываются и тают, на месте — пунктирный след нужной длины). Ступень по умолчанию — 1;
                                 кнопка 🫥 у пункта прячет / показывает опору этого пункта; нажатие на скрытое слово — подсмотреть на 1,5 с.
                                 Каркас «исчезает к 3-му пункту»: в пункте 1 data-l="3", в пункте 2 — "2", в пункте 3 — "1".
  img.fx-card + span.fx-tr    — 1.10 «Згадай слово» (22.12, решение преподавателя: одной картинки мало): под карточкой — перевод слова на L1 (span.fx-tr),
                                 дальше предложение на изучаемом языке с пропуском. Картинку без перевода и предложения не ставить.
  img.fx-card                 — 3D-карточка (1.10): наклон за курсором, блик; когда в пропуск этого пункта
                                 вписано слово, карточка переворачивается и показывает написанное; род и цвет — из ключа урока, если слово и артикль верны
                                 (der — синий, die — красный, das — зелёный, мн. ч. — жёлтый); нажатие — перевернуть обратно.
  span.fx-k[data-k="…"]       — сочетание урока (1.2), которое возвращается в Тексте и Частях 2–3: только свет по краям букв, без заливки (25.12; до этого — цветная лента, 22.12, решение преподавателя:
                                 никаких цифр в тексте и никакой информации при наведении — подсказку, маршрут и подсветку не возвращать).
  p.fx-say[data-h="…; …; …|…|…"] — карточки-ответы (1.9 «Слово про мене»): в пункте — начало фразы на изучаемом языке и выбор [A / B / C] — её продолжения;
                                 кнопки становятся карточками, нажатая раскрывается: data-h — 2–3 фразы, которые помогут продолжить рассказ
                                 (варианты через «|», фразы через «;»).
  p[data-b="🧳 den Koffer {packen}; …|…|…"] — ветки: 2–3 сочетания для каждого варианта; в {…} видна первая буква, остальное ученик ВПИСЫВАЕТ (27.12, как в 1.9): Enter или ⏎ в самой подсказке — верное слово.
                                 В 1.9 сочетания стоят в самой раскрытой карточке СРАЗУ, вместе с фразами (23.12); в других пунктах с кнопками — в листе под ними.
                                 Скрытое слово не должно стоять в начале пункта, в варианте и в фразах этой карточки — проверяет --report («подсказан ответ»).
  p[data-q="Frage?; Frage?|…|…"] — вопросы по теме (23.12): 1–2 к каждому варианту (без «|» — общие для всех). Необязательно.
                                 Раскрытая карточка идёт шагами: слова → «скажи целиком» → вопрос → вопрос; виден всегда ОДИН шаг, новый появляется, когда прежний исчез.
                                 Состояние — FS["b<упр>:<пункт>"] (биты: вариант*4 + сочетание) и FS["s<упр>:<пункт>"] (вариант*16 + шаг), канал gm:send.
                                 Повторное нажатие — обратно. Выбор хранит и пересылает собеседнику слой interact.py (S.p) — переворот общий.
  p.fx-say[data-steps="📶 Im Keller habe ich {Netz}.; 🌿 Ich {surfe} auch auf dem Balkon.; Hast du Netz im Keller?; …|…|…"] — ГЛАВНАЯ разметка 1.9 с 24.12
                                 (решение преподавателя: сначала 2–3 фразы с пропущенным словом по одной, потом вопрос, к которому они пригодятся, потом следующие фразы и вопрос).
                                 Варианты через «|», шаги через «;» по порядку показа; шаг с «?» на конце и без {…} — вопрос, остальное — фраза, в {…} — пропущенное слово.
                                 27.12 (решение преподавателя): каждая фраза — дополнительный вопрос: видна первая буква, остальное ученик ВПИСЫВАЕТ (.fx-wi). Enter или кнопка «⏎ Enter»: верно — зелёное,
                                 неверно или пусто — слово встаёт само (жёлтое; своя ошибка — зачёркнута рядом с именем). Вписанное — FS["v<упр>:<пункт>:<вариант>.<фраза>"] (строка), видна обоим на видеоуроке.
                                 Слово открыто → следующая фраза приходит сама; у вопроса 💡 — фразы этого круга; в конце — «🎤 всё вместе». Правила и образцы — REGELN.md, раздел 8.
                                 Состояние — FS["g<упр>:<пункт>"] (биты: вариант*8 + фраза) и FS["t<упр>:<пункт>"] (💡*256 + вариант*16 + шаг).
                                 28.12 (решение преподавателя, главнее порядка «фразы → вопрос»): внутри карточки СРАЗУ три вопроса ученику, в каждом пропущено ключевое слово: «👩 Lea: 📺 Wie {oft} schaust du Krimis?».
                                 Вписал слово, Enter → вопрос целиком, без надписи «🎤 Ответь вслух» (убрана 28.12, решение преподавателя: мешает), следующий вопрос — кнопкой (сам не приходит). Отдельных фраз нет, карточек в упражнении 3. Фразы без «?» — только старая разметка.
                                 Говорящий (25.12, решение преподавателя: «выражения — от лица собеседников, вопрос — от одного из них»): шаг начинается с «👩 Lea: …» — фразы говорят двое,
                                 вопрос задаёт один из них; первый в варианте — слева, второй — справа. Без имён (уроки до 25.12) — те же двое, 👩 и 👨 по очереди. «‹» — шаг назад (открытые слова остаются открытыми).
                                 Нет data-steps (1.9 или есть data-q) — порядок собирается из data-h / data-b / data-q сам (в фразах data-h прячется слово);
                                 p.hl.fx-say (сцена 3.1, 3.3) и карточки 3.13 «Три слова» — по-старому.
  .it[data-scene="📍 …"]      — история упражнения (23.12, правила — tools/uebungen/REGELN.md): в круге над пунктом — строка сцены (кто, где, что случилось),
                                 потому что задание упражнения в круге не видно. На обычной странице — один раз, над первым пунктом.
  p.fx-step                   — шаг истории (2.1, 2.3, 2.5): в круге над пунктом бледно видна предыдущая реплика или собранное предложение.
  p.fx-find > span.fx-src     — 2.0 «Найди в тексте»: строка Текста 1.3 на «бумаге»; выбранный вариант подсвечивается маркером прямо в этой строке
                                 (правильно или нет — слой не говорит).
  p.fx-odd                    — «Что лишнее»: выбранный вариант зачёркивается.
  p[data-re="weil: Ganzer Satz.|gestern: Ganzer Satz."] — «Скажи иначе» (2.5, 23.12): предложение собрано → под ним кнопка «🔁 weil …»: ученик говорит то же
                                 с этим словом, потом нажимает — образец открывается по словам. Кнопок 1–2, подсказка — до двоеточия. Состояние — FS["r<упр>:<пункт>"].
  p.fx-own[data-tl="de|en"]   — 1.12 «Какие слова оставляем в Корзинке?» (28.12, решение преподавателя: не пустые поля, а прямой вопрос и под ним слова урока кнопками, как в рамке 1.5).
                                 Слова слой берёт сам из meta.json урока (words2 + words), нет его — из рамки 1.5. Нажал — слово в Корзинке и в тренажёре УЧЕНИКА (siteBkAuto), нажал ещё раз — убрано
                                 (siteBkCore.drop; только то, что положил этот выбор). Нажать может любой из двоих. Состояние — FS["o<упр>:<пункт>"] = "слово|слово"; выбор урока — localStorage sd_pick
                                 {<урок>: [слова]}: после видеоурока bkx.js (sweep) кладёт в Корзинку только выбранное, а не весь список. Прежняя разметка с пропусками (1–2 пункта) — inject() меняет сам.
  p.fx-aim                    — цель урока (3.14, до 28.12 и 1.0): крупные кнопки уверенности.
  p.fx-three                  — 1.0 (28.12): три варианта целого предложения, один под другим; цвет ставит site.js (pkPaint).
  слова рамки (ia-chip) и слова с артиклем в .fx-g — цветная метка рода.
Вместе (видеоурок, mn.js): состояние кнопок 🫥 и ручной переворот карточек идут каналом «gm:send» / «gm:recv» ({fx: {…}}).
Пример: python3 fx_layer.py part1.html part2.html part3.html   (после interact.py, перед публикацией)
        python3 fx_layer.py --report part2.html
"""
import html, re, sys
# 22.12: всюду .fx-k[data-k], не просто .fx-k — слой трогает только нитки из разметки урока, а не одноимённые классы оболочки (play.js)

CSS = r'''.page .it>p.fx-say{width:470px;max-width:100%;box-sizing:border-box}
.page .fx-say .ia-pick{display:flex!important;align-items:stretch;gap:9px;width:100%;max-width:470px;box-sizing:border-box;margin:12px auto 4px!important;padding:0!important;background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;white-space:normal;line-height:1.3;text-align:center}
.page .fx-say .ia-pick>i{display:none!important}
.fx-sc{display:flex;flex-direction:column;flex:1 1 0;box-sizing:border-box;border-radius:16px}
.page .fx-say .fx-sc>.ia-opt{flex:1 1 auto;box-sizing:border-box;width:auto!important;max-width:none!important;min-width:0;min-height:122px;display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:6px;margin:0!important;padding:12px 6px!important;border-radius:16px!important;white-space:normal!important;overflow-wrap:break-word;cursor:pointer;font-size:var(--fxs,.94em)!important;font-weight:600!important;line-height:1.3!important;color:#2C4566!important;background:linear-gradient(165deg,#FFFFFF,#EEF3FA)!important;border:1.5px solid #C3D0E3!important;box-shadow:0 6px 16px rgba(30,50,90,.13)!important;opacity:1!important;animation:none!important;transform:none!important;transition:border-color .2s,box-shadow .25s!important}
.page .fx-say .fx-sc>.ia-opt:hover,.page .fx-say .fx-sc>.ia-opt:focus-visible{border-color:#7357F6!important;box-shadow:0 10px 24px rgba(115,87,246,.25)!important}
.fx-say .fx-se{font-size:1.75em;line-height:1.1}
.fx-sc.fx-dim{flex:0 0 46px;opacity:.62;transition:opacity .3s}.fx-sc.fx-dim:hover{opacity:1}
.page .fx-say .fx-dim>.ia-opt{padding:8px 2px!important}.fx-say .fx-dim .fx-sw{display:none}.fx-say .fx-dim.fx-ne>.ia-opt::before{content:"⋯"}
.fx-sc.on,.fx-br{padding:10px 13px 11px;text-align:left;color:#2B2840;background:linear-gradient(160deg,#FFFBEF,#FFF0C9);border:2px solid #E39A2D;box-shadow:0 0 0 4px rgba(227,154,45,.22),0 10px 26px rgba(227,154,45,.32)}
.fx-sc.on{flex:1 1 0;min-width:0;animation:fxOpen .6s cubic-bezier(.2,.9,.25,1.1)}
@keyframes fxOpen{0%{transform:perspective(900px) rotateY(-82deg) scale(.94);opacity:.2}100%{transform:none;opacity:1}}
.page .fx-say .fx-sc.on>.ia-opt,.page .fx-say .fx-sc.on>.ia-opt:hover,.page .fx-say .fx-sc.on>.ia-opt:focus-visible{flex:none;flex-direction:row;gap:7px;min-height:0;padding:0 0 7px!important;font-size:.95em!important;font-weight:700!important;color:#9A5B00!important;background:none!important;border:0!important;border-bottom:1.5px dashed rgba(227,154,45,.6)!important;border-radius:0!important;box-shadow:none!important}
.fx-say .fx-sc.on .fx-se{font-size:1.25em}.fx-say .fx-sc.on .fx-sw::before{content:"… "}
@media(max-width:560px){.page .fx-say .ia-pick{flex-direction:column;max-width:340px}.fx-sc,.fx-sc.on,.fx-sc.fx-dim{flex:none}.page .fx-say .fx-sc:not(.on)>.ia-opt{min-height:62px}.page .fx-say .fx-sc.fx-dim>.ia-opt{min-height:0;flex-direction:row;padding:7px 10px!important}.fx-say .fx-dim .fx-sw{display:inline}.fx-say .fx-dim .fx-se{font-size:1.2em}.fx-say .fx-dim.fx-ne>.ia-opt::before{content:none}}
.fx-br{display:block;box-sizing:border-box;margin:10px auto 4px;max-width:470px;border-radius:16px;line-height:1.35}
.fx-br[hidden]{display:none}
.fx-sh{display:block;padding-top:9px;cursor:default;font-weight:400}.fx-br .fx-sh{padding-top:0}
.fx-ss{display:grid;grid-template-columns:minmax(0,1fr)}
.fx-st{grid-area:1/1;min-width:0;opacity:0;visibility:hidden;transform:translateY(9px);transition:opacity .26s,transform .3s,visibility 0s .3s}
.fx-st.now{opacity:1;visibility:visible;transform:none;transition:opacity .34s .3s,transform .4s .3s,visibility 0s .3s}
.fx-st u{display:block;text-decoration:none;font-size:.9em;line-height:1.32;font-weight:500;margin-bottom:4px}
.fx-st u::before{content:"＋ ";color:#D98A12;font-weight:700}
.fx-st .bl{display:flex;flex-wrap:wrap;gap:7px}.fx-st u+.bl{margin-top:9px}
.fx-st.s{display:flex;flex-direction:column;justify-content:center;gap:9px}
.fx-st.s .fs{font-size:1.02em;font-weight:600;line-height:1.35}
.fx-st.s .fp{display:flex;flex-wrap:wrap;gap:6px}.fx-st.s .fp>span{padding:3px 10px;border-radius:999px;background:#fff;box-shadow:0 1px 4px rgba(40,30,90,.1);font-size:.88em}.fx-st.s .fp>.ok{color:#16795A}.fx-st.s .fp>span,.fx-st.s .fp .fx-v{font-weight:500}.fx-st.s .fp .fx-v{padding:0}
.fx-st.s .mic{margin-left:7px;animation:fxPulse 1.8s ease-in-out infinite}
.fx-st.q{display:flex;align-items:center;justify-content:center;gap:9px;text-align:center;font-size:1.08em;font-weight:600;line-height:1.35;padding:4px 2px}
.fx-st.f{display:flex;flex-direction:column;align-items:center;justify-content:center;padding:6px 0}
.fx-st.f .fx-bc{max-width:100%;box-sizing:border-box;gap:9px;padding:9px 16px;border-radius:16px;font-size:1.06em;font-weight:600;white-space:normal;line-height:1.5}
.fx-st.f .fx-bc.pl{cursor:default}
.fx-st.q.r{flex-direction:column;gap:8px}.fx-st.q .qt{display:block;transform:translateY(var(--qy,0));transition:transform .35s cubic-bezier(.2,.9,.3,1)}.fx-st.q.lamp .qt{transform:none}.fx-st.q .mic{margin-left:7px;animation:fxPulse 1.8s ease-in-out infinite}
.fx-st.q .fp,.fx-st.s .fp{display:flex;flex-wrap:wrap;gap:6px}.fx-st.q .fp{justify-content:center;opacity:0;visibility:hidden;transform:translateY(6px);transition:opacity .3s,transform .3s,visibility 0s .3s}
.fx-st.q.lamp .fp{opacity:1;transform:none}.fx-st.q.now.lamp .fp{visibility:visible;transition:opacity .3s,transform .3s}
.fx-st.q .fp>span{padding:3px 10px;border-radius:12px;background:#fff;box-shadow:0 1px 4px rgba(40,30,90,.1);font-size:.8em;font-weight:500;line-height:1.35}
.fx-lp{flex:none;width:32px;height:32px;margin-left:auto;border-radius:50%;border:1.5px solid #E7C98B;background:#fff;font-size:15px;line-height:1;cursor:pointer;transition:box-shadow .25s,background .2s}
.fx-lp[hidden]{display:none}.fx-lp.on{background:#FFE9B0;border-color:#E39A2D}.fx-lp:hover,.fx-lp:focus-visible{box-shadow:0 5px 14px rgba(227,154,45,.32);outline:none}
.fx-ft{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:10px}
.fx-dt{display:flex;gap:5px}.fx-dt i{width:7px;height:7px;border-radius:50%;background:rgba(154,91,0,.24);transition:background .3s,transform .3s}.fx-dt i.now{background:#E39A2D;transform:scale(1.35)}
.fx-dt{align-items:center}.fx-dt i.q{width:9px;height:9px;background:rgba(115,87,246,.28)}.fx-dt i.q.now{background:#7357F6}
.fx-bk{flex:none;width:32px;height:32px;padding:0;border-radius:50%;border:1.5px solid #C9BEFA;background:#fff;color:#5B41DB;font:700 19px/1 system-ui,sans-serif;cursor:pointer;transition:box-shadow .25s,background .2s}
.fx-bk:hover,.fx-bk:focus-visible{background:#EFEAFF;box-shadow:0 5px 14px rgba(115,87,246,.26);outline:none}.fx-bk.no{visibility:hidden}
.fx-ft .fx-dt{margin-right:auto}
.fx-tk{display:flex;flex-direction:column;align-items:flex-start;gap:6px;align-self:flex-start;max-width:94%;text-align:left}
.fx-tk.r2{align-items:flex-end;align-self:flex-end}
.fx-wh{display:inline-flex;align-items:center;gap:7px;font-size:.8em;font-weight:700;line-height:1.2;color:#8A5200}.fx-tk.r2 .fx-wh{flex-direction:row-reverse;color:#4A3FA0}
.fx-wh i{display:grid;place-items:center;width:1.9em;height:1.9em;border-radius:50%;background:#fff;box-shadow:0 1px 5px rgba(40,30,90,.16);font-style:normal;font-size:1.15em;line-height:1}
.fx-st.f .fx-tk .fx-bc{border-radius:5px 17px 17px 17px}.fx-st.f .fx-tk.r2 .fx-bc{border-radius:17px 5px 17px 17px}
.fx-qb{display:block;padding:9px 16px;border-radius:5px 17px 17px 17px;background:linear-gradient(160deg,#F6F3FF,#E9E3FF);border:1.5px solid #7357F6;color:#2B2840;box-shadow:0 4px 14px rgba(115,87,246,.18)}.fx-tk.r2 .fx-qb{border-radius:17px 5px 17px 17px}
.fx-st.qa{gap:9px}.fx-st.qa .say{font-size:.82em;font-weight:600;line-height:1.3;color:#5B41DB;opacity:0;transition:opacity .35s .25s}.fx-st.qa.got .say{opacity:1}
.fx-st.q.r.tk .qt{align-self:stretch;display:flex;flex-direction:column}
.fx-nx{flex:none;padding:5px 10px;border-radius:999px;border:1.5px solid #7357F6;background:#fff;color:#5B41DB;font:inherit;font-size:.84em;font-weight:700;line-height:1.3;cursor:pointer;transition:background .2s,color .2s,box-shadow .25s}
.fx-nx:hover,.fx-nx:focus-visible{background:#7357F6;color:#fff;box-shadow:0 5px 14px rgba(115,87,246,.3);outline:none}
.fx-f{position:relative;display:inline;border-radius:6px;transition:filter .45s cubic-bezier(.2,.8,.2,1),opacity .45s,color .45s,background .45s;cursor:default}
.fx-f.fx-h{filter:blur(2.6px);opacity:.9;color:#6E5FD0;background:rgba(115,87,246,.16);box-shadow:inset 0 -2px 0 rgba(115,87,246,.55);padding:0 3px;cursor:pointer;user-select:none;-webkit-user-select:none}
.fx-f.fx-h.fx-peek{filter:none;opacity:1;color:inherit;background:rgba(115,87,246,.10)}
.fx-eye{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;margin-left:6px;border-radius:50%;border:1.5px solid var(--accline,#F2CF8E);background:#fff;font-size:14px;line-height:1;cursor:pointer;vertical-align:middle;transition:transform .25s,background .2s,border-color .2s}
.fx-eye:hover{transform:scale(1.12);border-color:var(--acc,#E39A2D)}.fx-eye.on{background:#EFEAFF;border-color:#7357F6}
.fx-3d{display:block;width:220px;max-width:100%;margin:6px auto 8px;perspective:900px}
.fx-in{position:relative;display:block;transform-style:preserve-3d;transition:transform .75s cubic-bezier(.2,.9,.25,1.15);border-radius:14px;box-shadow:0 10px 24px rgba(40,40,80,.16),0 2px 6px rgba(40,40,80,.08);cursor:pointer}
.fx-3d.fx-flip .fx-in{transform:rotateY(180deg)!important}
.fx-front,.fx-back{display:block;backface-visibility:hidden;-webkit-backface-visibility:hidden;border-radius:14px;overflow:hidden}
.fx-front img{display:block;width:100%;height:auto;margin:0!important;border-radius:14px!important}
.fx-front::after{content:"";position:absolute;inset:0;border-radius:14px;pointer-events:none;background:radial-gradient(circle at var(--fx-x,30%) var(--fx-y,20%),rgba(255,255,255,.45),rgba(255,255,255,0) 55%);opacity:var(--fx-sh,0);transition:opacity .3s}
.fx-tr{display:block;width:fit-content;max-width:100%;margin:0 auto 10px;padding:3px 14px;border-radius:999px;background:#EFEAFF;color:#4A3FA0;font-weight:600;font-size:.92em;line-height:1.35;text-align:center}
.fx-back{position:absolute;inset:0;transform:rotateY(180deg);display:flex;align-items:center;justify-content:center;flex-direction:column;gap:6px;padding:12px;background:linear-gradient(150deg,#FFFDF8,#F6F1FF);border:2px solid var(--fx-c,#7357F6)}
.fx-back b{font-family:"Caveat",cursive;font-size:30px;line-height:1.05;color:var(--fx-c,#3D6CB5);text-align:center;word-break:break-word}
.fx-back i{font-style:normal;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--fx-c,#7357F6);opacity:.8}
.fx-k[data-k]{--kw:47,143,214;text-shadow:0 0 0 rgba(var(--kw),0);transition:text-shadow 1.4s ease}
.fx-k:is([data-c="2"],[data-c="6"]){--kw:206,66,92}.fx-k:is([data-c="3"],[data-c="7"]){--kw:24,146,104}.fx-k:is([data-c="4"],[data-c="8"]){--kw:210,146,22}
.fx-k[data-k].fx-drawn{text-shadow:1.00px 0.00px 0 #fff,0.71px 0.71px 0 #fff,0.00px 1.00px 0 #fff,-0.71px 0.71px 0 #fff,-1.00px 0.00px 0 #fff,-0.71px -0.71px 0 #fff,-0.00px -1.00px 0 #fff,0.71px -0.71px 0 #fff,1.90px 0.00px 0 rgba(var(--kw),.42),1.65px 0.95px 0 rgba(var(--kw),.42),0.95px 1.65px 0 rgba(var(--kw),.42),0.00px 1.90px 0 rgba(var(--kw),.42),-0.95px 1.65px 0 rgba(var(--kw),.42),-1.65px 0.95px 0 rgba(var(--kw),.42),-1.90px 0.00px 0 rgba(var(--kw),.42),-1.65px -0.95px 0 rgba(var(--kw),.42),-0.95px -1.65px 0 rgba(var(--kw),.42),-0.00px -1.90px 0 rgba(var(--kw),.42),0.95px -1.65px 0 rgba(var(--kw),.42),1.65px -0.95px 0 rgba(var(--kw),.42),0 0 8px rgba(var(--kw),.5)}
.fx-k[data-k].fx-drawn.fx-full{text-shadow:1.00px 0.00px 0 #fff,0.71px 0.71px 0 #fff,0.00px 1.00px 0 #fff,-0.71px 0.71px 0 #fff,-1.00px 0.00px 0 #fff,-0.71px -0.71px 0 #fff,-0.00px -1.00px 0 #fff,0.71px -0.71px 0 #fff,2.00px 0.00px 0 rgba(var(--kw),.55),1.73px 1.00px 0 rgba(var(--kw),.55),1.00px 1.73px 0 rgba(var(--kw),.55),0.00px 2.00px 0 rgba(var(--kw),.55),-1.00px 1.73px 0 rgba(var(--kw),.55),-1.73px 1.00px 0 rgba(var(--kw),.55),-2.00px 0.00px 0 rgba(var(--kw),.55),-1.73px -1.00px 0 rgba(var(--kw),.55),-1.00px -1.73px 0 rgba(var(--kw),.55),-0.00px -2.00px 0 rgba(var(--kw),.55),1.00px -1.73px 0 rgba(var(--kw),.55),1.73px -1.00px 0 rgba(var(--kw),.55),0 0 10px rgba(var(--kw),.7)}
.fx-k[data-k].fx-spark{animation:fxSpark 1.4s ease}
@keyframes fxSpark{40%{text-shadow:0 0 2px #fff,0 0 5px rgba(var(--kw),1),0 0 18px rgba(var(--kw),.95)}}
.fx-k .gap,.fx-k :is(.ia-chip,.ia-opt,button,input){text-shadow:none}
.fx-3d.fx-rise{opacity:0;transform:translateY(22px) rotateX(24deg) scale(.94)}
.fx-3d.fx-rise.fx-seen{opacity:1;transform:none;transition:opacity .7s ease var(--fx-d,0s),transform .9s cubic-bezier(.2,.9,.25,1.1) var(--fx-d,0s)}
.ia-chip[data-fxg],.fx-g[data-fxg]{box-shadow:inset 4px 0 0 var(--fxg)}
.fx-pop{animation:fxPop .5s cubic-bezier(.2,.9,.3,1.3)}
@keyframes fxPop{0%{transform:scale(.85);opacity:.2}100%{transform:scale(1);opacity:1}}
.fx-msg{position:relative;max-width:min(560px,86%);margin:10px auto 10px 0!important;padding:10px 14px 11px!important;border-radius:18px 18px 18px 6px;background:linear-gradient(180deg,#F6F3FF,#EFEAFF);box-shadow:0 1px 0 rgba(115,87,246,.10),0 6px 16px rgba(60,40,140,.06);animation:fxMsgIn .5s cubic-bezier(.2,.9,.3,1.1) both}
.fx-msg.fx-me{margin:10px 0 10px auto!important;border-radius:18px 18px 6px 18px;background:linear-gradient(180deg,#EAF6FF,#DDEFFF);box-shadow:0 1px 0 rgba(11,143,208,.12),0 6px 16px rgba(11,100,160,.07)}
.fx-msg .who{display:block;margin:0 0 3px;font:700 11.5px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.04em;text-transform:uppercase;color:#7357F6}
.fx-msg.fx-me .who{color:#0B7FC0;text-align:right}
.fx-msg .tm{float:right;margin:6px 0 -4px 10px;font:11px system-ui,sans-serif;color:#9A97B0}
@keyframes fxMsgIn{from{opacity:0;transform:translateY(10px) scale(.97)}to{opacity:1;transform:none}}
.fx-mail{position:relative;margin:0 0 0 0!important;padding:9px 16px 9px 18px!important;background:#FFFDF8;border-left:3px solid #E7C98B;border-right:1px solid #F1E6CF}
.fx-mail:first-of-type{border-top:1px solid #F1E6CF;border-radius:12px 12px 0 0;padding-top:12px!important}
.fx-mail:last-of-type{border-bottom:1px solid #F1E6CF;border-radius:0 0 12px 12px;padding-bottom:13px!important;box-shadow:0 10px 24px rgba(120,90,30,.08)}
.fx-mail .mh{display:block;margin:-2px 0 9px;padding:0 0 8px;border-bottom:1px dashed #EAD9B6;font:600 12.5px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;color:#9A7A3A}
.fx-mail .mh b{color:#5E4A1E}
.fx-mail .mail-l{font-family:Georgia,"Times New Roman",serif;font-size:1.02em}
@media print{.fx-msg{animation:none;box-shadow:none;border:1px solid #DDD}}
.fx-prev{display:block;margin:-2px 0 8px;padding:6px 10px;border-radius:12px;background:rgba(255,255,255,.55);border:1px dashed rgba(115,87,246,.25);font-size:.78em;line-height:1.35;color:#6F6A8C;opacity:.85;text-align:left}
.fx-prev b{font:700 10.5px/1 system-ui,sans-serif;letter-spacing:.05em;text-transform:uppercase;color:#9C8FE8;margin-right:6px}
.fx-mail .fx-prev{border-color:#EAD9B6;color:#8A7A58;font-family:Georgia,serif}
.fx-prev i{font-style:normal;color:#7357F6;font-weight:600}
@media print{.fx-prev{display:none!important}}
.fx-scn{display:block;width:fit-content;max-width:100%;margin:0 auto 9px;padding:4px 13px;border-radius:999px;background:linear-gradient(180deg,#F6F3FF,#ECE7FF);color:#5B47C9;font:600 12.5px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;text-align:center;box-shadow:inset 0 0 0 1px rgba(115,87,246,.16)}
.fx-scn:has(~.fx-prev){display:none}
.fx-find{line-height:1.6}
.fx-src{display:block;width:fit-content;max-width:100%;margin:2px 0 10px;padding:10px 16px;border-left:3px solid #E7C98B;border-radius:4px 12px 12px 4px;background:#FFFDF6;box-shadow:0 6px 18px rgba(120,90,30,.09);font-family:Georgia,"Times New Roman",serif;color:#3E382C}
.fx-src mark{padding:1px 3px;margin:0 -3px;border-radius:5px;color:inherit;background:linear-gradient(100deg,rgba(255,214,94,.25),#FFDF7E 12%,#FFE79B 88%,rgba(255,214,94,.3)) no-repeat 0 0/0 100%;animation:fxMark .45s .05s cubic-bezier(.3,.8,.3,1) forwards}
@keyframes fxMark{to{background-size:100% 100%}}
.fx-odd .ia-opt.on{text-decoration:line-through;text-decoration-thickness:2px;text-decoration-color:#DC3F5B}
@media (prefers-reduced-motion:reduce){.fx-src mark{animation:none;background-size:100% 100%}}
@media print{.fx-src{box-shadow:none}.fx-src mark{background:none}}
.fx-re{display:flex;flex-direction:column;align-items:center;gap:7px;margin:12px auto 2px;animation:fxPop .5s cubic-bezier(.2,.9,.3,1.2)}
.fx-re button{display:inline-flex;align-items:center;gap:8px;max-width:100%;padding:7px 16px;border-radius:16px;border:1.5px dashed #7357F6;background:linear-gradient(180deg,#FBFAFF,#EFEAFF);color:#4A3FA0;font:inherit;font-size:.92em;font-weight:600;line-height:1.35;text-align:left;cursor:pointer;transition:box-shadow .25s,border-color .2s,background .3s}
.fx-re button:hover,.fx-re button:focus-visible{box-shadow:0 6px 16px rgba(115,87,246,.26);outline:none}
.fx-re button b{color:#5B41DB}.fx-re button .mic{animation:fxPulse 1.8s ease-in-out infinite}
.fx-re button.ok{border:1.5px solid #2BA57A;background:linear-gradient(180deg,#F4FFF9,#DDF6EA);color:#16573F;font-weight:500}
.fx-re .wd{display:inline-block;opacity:0;transform:translateY(-.4em);animation:fxCh .4s cubic-bezier(.2,.9,.3,1.3) forwards;animation-delay:calc(var(--c) * 80ms)}
.fx-re .wd.k{font-weight:700;color:#5B41DB}
.page p.fx-own{width:640px;max-width:100%;box-sizing:border-box;text-align:center}.page p.fx-own>.n{display:none}
.fx-oq{display:block;font-weight:700;line-height:1.3;margin:0 0 .55em}
.fx-ow{display:flex;flex-wrap:wrap;justify-content:center;gap:9px 10px;padding:4px 8px 14px}
.fx-oc{position:relative;font:inherit;font-size:.8em;line-height:1.75;padding:0 14px;border-radius:999px;border:1.5px solid #C9D5E6;background:#fff;color:#22324C;white-space:nowrap;cursor:pointer;box-shadow:0 5px 12px -6px rgba(27,42,68,.45);transform:rotate(var(--r,0deg));transition:transform .2s,box-shadow .2s,background .25s,border-color .25s;user-select:none;-webkit-user-select:none;touch-action:manipulation}
.fx-oc:hover,.fx-oc:focus-visible{outline:none;transform:rotate(0deg) scale(1.05);box-shadow:0 9px 18px -8px rgba(27,42,68,.55),0 0 0 3px rgba(150,175,210,.35)}
.fx-oc.on{transform:none;background:#DDF6EA;border-color:#2BA57A;color:#125F47;font-weight:600}
.fx-oc.on::after{content:"🧺";position:absolute;right:-7px;top:-9px;font-size:.82em;line-height:1.3;animation:fxPop .35s cubic-bezier(.2,.9,.3,1.5)}
@keyframes fxPop{from{transform:scale(.2);opacity:0}to{transform:none;opacity:1}}
.page .fx-aim .ia-opt{font-size:1.02em;padding:6px 14px!important;border-radius:999px!important}
.page .ex p.fx-three .ia-pick{display:flex!important;flex-direction:column;align-items:stretch;gap:7px;width:fit-content;max-width:100%;margin:8px 0 4px!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important;white-space:normal!important}
.page .ex p.fx-three .ia-pick>i{display:none!important}
.page .ex p.fx-three .ia-pick .ia-opt{text-align:left;white-space:normal;padding:8px 15px!important;border:1.5px solid #C9D5E5!important;border-radius:14px!important;line-height:1.35}
.page .ex p.fx-three .ia-pick:not(.sd-pk-solved) .ia-opt:not(.on){background:#fff!important}
@media (prefers-reduced-motion:reduce){.fx-re,.fx-re .wd,.fx-re .mic{animation:none!important;opacity:1;transform:none}}
@media print{.fx-re{display:none!important}.fx-oc{box-shadow:none;transform:none}}
.fx-bc{position:relative;display:inline-flex;align-items:center;gap:6px;padding:4px 11px 4px 9px;border-radius:999px;border:1.5px solid #E7C98B;background:#fff;color:#3A3326;font:inherit;font-size:.9em;font-weight:500;line-height:1.35;text-align:left;cursor:pointer;box-shadow:0 3px 10px rgba(185,130,30,.13);opacity:0;transform:translateY(10px) scale(.92);animation:fxBcIn .5s cubic-bezier(.2,.9,.3,1.25) forwards;animation-delay:var(--d,0s);transition:border-color .2s,box-shadow .25s,background .3s}
.fx-bc:hover,.fx-bc:focus-visible{border-color:#E39A2D;box-shadow:0 6px 16px rgba(227,154,45,.28);outline:none}
.fx-bc .be{font-size:1.15em}
.fx-v{display:inline-grid;padding:0 5px;border-radius:7px;background:rgba(115,87,246,.13);box-shadow:inset 0 -2px 0 rgba(115,87,246,.5);color:#6E5FD0;font-weight:700}
.fx-v>span{grid-area:1/1;white-space:nowrap}.fx-v .gh{visibility:hidden}
.fx-v i{font-style:normal;filter:blur(1.6px);opacity:.75;letter-spacing:.12em}
.fx-bc.ok{border-color:#2BA57A;background:linear-gradient(180deg,#F4FFF9,#DDF6EA);box-shadow:0 0 0 3px rgba(43,165,122,.16),0 6px 16px rgba(43,165,122,.18);cursor:default}
.fx-bc.ok .fx-v{background:none;box-shadow:inset 0 -2px 0 rgba(43,165,122,.55);color:#16795A}
.fx-v .ch{display:inline-block;opacity:0;transform:translateY(-.5em) rotateX(80deg);animation:fxCh .42s cubic-bezier(.2,.9,.3,1.3) forwards;animation-delay:calc(var(--c) * 55ms)}
.fx-bc.ask{cursor:text}.fx-bc.ask:focus-within{border-color:#7357F6;box-shadow:0 0 0 3px rgba(115,87,246,.16),0 6px 16px rgba(115,87,246,.2)}
.fx-bc.ask .fx-v{background:#fff;box-shadow:inset 0 0 0 1.5px rgba(115,87,246,.38),inset 0 -3px 0 #7357F6;color:#4A3FA0;cursor:text}.fx-bc.ask .fx-v>.in{display:inline-flex;align-items:baseline}
.fx-v .ll[hidden]{display:none}.fx-wi{flex:0 0 auto;min-width:.7em;outline:none;white-space:pre;color:#2B2840;caret-color:#7357F6;-webkit-user-select:text;user-select:text}
.fx-wi:empty::before{content:attr(data-ph);color:#6E5FD0;opacity:.6;letter-spacing:.12em;pointer-events:none}
.fx-bc.ok.sh{border-color:#E39A2D;background:linear-gradient(180deg,#FFFCF4,#FFF0D2);box-shadow:0 0 0 3px rgba(227,154,45,.16),0 6px 16px rgba(227,154,45,.18)}.fx-bc.ok.sh .fx-v{box-shadow:inset 0 -2px 0 rgba(227,154,45,.65);color:#9A5B00}
.fx-wh .mk{font-weight:700;color:#16795A;overflow-wrap:anywhere}.fx-wh .mk.no{color:#B23A2A}.fx-wh .mk.no s{text-decoration-thickness:1.5px}
.fx-st .bl .fx-bc{padding-right:2.5em;max-width:100%;box-sizing:border-box}.fx-st .bl{row-gap:11px}
.fx-en{position:absolute;right:4px;top:50%;width:1.95em;height:1.7em;margin-top:-.85em;padding:0;border:0;border-radius:999px;display:grid;place-items:center;background:none;color:#16795A;font:inherit;font-weight:700;line-height:1}
button.fx-en{background:rgba(115,87,246,.13);color:#5B43D6;cursor:pointer}button.fx-en:hover{background:#7357F6;color:#fff}button.fx-en::after{content:"";position:absolute;inset:-9px -6px}
.fx-bc>.mk{position:absolute;right:12px;top:-.95em;padding:0 7px;border-radius:999px;background:#fff;border:1px solid #E9B7AE;color:#B23A2A;font-size:.74em;font-weight:700;line-height:1.5;max-width:90%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@keyframes fxBcIn{to{opacity:1;transform:none}}
@keyframes fxCh{to{opacity:1;transform:none}}
@keyframes fxPulse{0%,100%{opacity:.65}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){.fx-st.q .qt{transition:none}.fx-bc,.fx-v .ch,.fx-sc.on,.fx-st.s .mic,.fx-st.q .mic{animation:none!important;opacity:1;transform:none}.fx-st,.fx-st.now{transition:none;transform:none}}
@media print{.fx-br,.fx-sh{display:none!important}}
@media (prefers-reduced-motion:reduce){.fx-msg{animation:none}}
@media (prefers-reduced-motion:reduce){.fx-f,.fx-in,.fx-eye,.fx-k[data-k],.fx-3d{transition:none!important}.fx-pop,.fx-k[data-k]{animation:none!important}.fx-3d.fx-rise{opacity:1;transform:none}}
@media print{.fx-sc.on,.fx-sc.fx-dim{flex:1 1 0;opacity:1;box-shadow:none}.fx-say .fx-dim .fx-sw{display:inline}.fx-k[data-k]{text-shadow:none!important;text-decoration:underline dotted 1.5px}.fx-3d.fx-rise{opacity:1!important;transform:none!important}.fx-eye{display:none!important}.fx-f.fx-h{filter:none;opacity:1;color:inherit;background:none}.fx-3d .fx-in{box-shadow:none;transform:none!important}.fx-back{display:none}}'''

JS = r'''(function () {
  "use strict";
  if (window.__fxLayer) return; window.__fxLayer = 1;
  var UK = (document.documentElement.lang || "").slice(0, 2) === "uk";
  var KEY = "fx1:" + location.pathname + "|" + document.title, FS = {};
  try { FS = JSON.parse(localStorage.getItem(KEY) || "{}") || {} } catch (e) { FS = {} }
  var GC = { der: "#2F7FC8", die: "#CF3F66", das: "#3A9550", pl: "#D99A00" };
  function save() { try { localStorage.setItem(KEY, JSON.stringify(FS)) } catch (e) { } }
  function send(o) { try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { fx: o } })) } catch (e) { } }
  function exNum(el) { var ex = el.closest(".ex"), n = ex && ex.querySelector(".num"); return n ? n.textContent.trim() : "?" }
  function itemOf(el) { return el.closest("p") || el.closest(".it") || el.parentNode }
  function keyOf(el) { var p = itemOf(el), ex = el.closest(".ex"); if (!ex || !p) return null;
    var ps = Array.prototype.slice.call(ex.querySelectorAll("p")); return exNum(el) + ":" + ps.indexOf(p) }
  function stepOf(p) { var k = keyOf(p.querySelector(".fx-f") || p); return k && FS["e" + k] != null ? FS["e" + k] : null }
  /* ---------- исчезающая опора ---------- */
  function paintItem(p) {
    var fs = p.querySelectorAll(".fx-f"); if (!fs.length) return; var st = stepOf(p);          // null — по разметке, 1 — всё видно, 2 — всё скрыто
    Array.prototype.forEach.call(fs, function (f) { var l = +f.getAttribute("data-l") || 1, hide = st === 1 ? false : st === 2 ? true : l <= 1;
      f.classList.toggle("fx-h", hide); if (hide) f.setAttribute("title", UK ? "Натисни — підглянути" : "Нажми — подсмотреть"); else f.removeAttribute("title") });
    var b = p.querySelector(".fx-eye"); if (!b) { b = document.createElement("button"); b.type = "button"; b.className = "fx-eye";
      b.setAttribute("aria-label", UK ? "Сховати / показати підказку" : "Скрыть / показать подсказку"); p.appendChild(b) }
    var anyHidden = p.querySelector(".fx-f.fx-h"); b.textContent = anyHidden ? "👁" : "🫥"; b.classList.toggle("on", !!anyHidden);
  }
  function paintAll() { var seen = []; Array.prototype.forEach.call(document.querySelectorAll(".fx-f"), function (f) { var p = itemOf(f); if (seen.indexOf(p) < 0) { seen.push(p); paintItem(p) } }) }
  /* ---------- 3D-карточки ---------- */
  function cardWrap(img) {
    if (img.closest(".fx-3d")) return; var w = document.createElement("span"); w.className = "fx-3d";
    w.innerHTML = '<span class="fx-in"><span class="fx-front"></span><span class="fx-back"><i></i><b></b></span></span>';
    img.parentNode.insertBefore(w, img); w.querySelector(".fx-front").appendChild(img); img.removeAttribute("style");
  }
  /* 22.12 (решение преподавателя, скриншот a2_5: «der Garage» → карточка «DER»): род карточки — из ключа урока (siteLX, check.json), а не из того, что вписал ученик.
     {a: род} — слово и артикль верны; {q: 1} — слово верное, а артикль неверный или пропущен: «der · die · das ?», серым; null — слово другое или ключа нет: род не показываем */
  function keyGender(w, t) {
    var L = window.siteLX, E = L && L.ex && L.ex(exNum(w)), p = itemOf(w), n = p && p.querySelector(".n"); if (!E || !Array.isArray(E.a)) return null;
    var e = E.a[(parseInt(n && n.textContent, 10) || 0) - 1]; if (!e) return null;
    var RX = /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|mein|meine|dein|deine|sein|seine|ihr|ihre|unser|unsere)\s+(.+)$/i;
    function nm(x) { return String(x || "").toLowerCase().replace(/ß/g, "ss").replace(/[.,!?;:]/g, "").replace(/\s+/g, " ").trim() }
    var V = [].concat(e.a, e.alt || []).join(" / ").replace(/\([^)]*\)/g, " ").split(/\s+\/\s+/).map(nm).filter(Boolean);
    var a = null; V.forEach(function (x) { a = a || gender(x + " ") }); if (!a) return null;
    var m = RX.exec(nm(t)), noun = m ? m[2] : nm(t), same = V.some(function (x) { var k = RX.exec(x); return (k ? k[2] : x) === noun }); if (!same) return null;
    return V.indexOf(nm(t)) >= 0 && m ? { a: a } : { q: 1 };
  }
  function gender(t) { var m = /^\s*(der|die|das)\s/i.exec(t || ""); return m ? m[1].toLowerCase() : null }
  function cardPaint(w) {
    var p = itemOf(w), g = p && p.querySelector(".gap"), t = g ? (g.textContent || "").trim() : "", k = keyOf(w), man = FS["f" + k];
    var back = w.querySelector(".fx-back"), b = back.querySelector("b"), i = back.querySelector("i");
    var flip = man != null ? !!man : !!t;
    if (t) { var kg = keyGender(w, t), a = kg && kg.a; back.style.setProperty("--fx-c", a ? GC[a] : kg ? "#8A8FA3" : "#7357F6"); if (b.textContent !== t) b.textContent = t; var lb = a ? a : kg ? "der · die · das ?" : (UK ? "твоє слово" : "твоё слово"); if (i.textContent !== lb) i.textContent = lb }
    else { back.style.setProperty("--fx-c", "#7357F6"); b.textContent = "?"; i.textContent = UK ? "напиши слово" : "напиши слово" }
    if (w.classList.contains("fx-flip") !== flip) { w.classList.toggle("fx-flip", flip); if (flip) back.classList.add("fx-pop") }
  }
  function cardsAll() { Array.prototype.forEach.call(document.querySelectorAll("img.fx-card"), cardWrap); Array.prototype.forEach.call(document.querySelectorAll(".fx-3d"), cardPaint) }
  document.addEventListener("pointermove", function (e) { var w = e.target.closest && e.target.closest(".fx-3d"); if (!w || w.classList.contains("fx-flip")) return;
    var r = w.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, inn = w.querySelector(".fx-in");
    inn.style.transform = "rotateY(" + ((x - .5) * 16).toFixed(1) + "deg) rotateX(" + ((.5 - y) * 12).toFixed(1) + "deg)";
    inn.style.setProperty("--fx-x", (x * 100).toFixed(0) + "%"); inn.style.setProperty("--fx-y", (y * 100).toFixed(0) + "%"); inn.style.setProperty("--fx-sh", "1") }, { passive: true });
  document.addEventListener("pointerout", function (e) { var w = e.target.closest && e.target.closest(".fx-3d"); if (!w || (e.relatedTarget && w.contains(e.relatedTarget))) return;
    var inn = w.querySelector(".fx-in"); inn.style.transform = ""; inn.style.setProperty("--fx-sh", "0") });
  /* ---------- раскрытая карточка (23.12, решение преподавателя: «слова — сразу, дальше шаги, и чтобы новое появлялось, когда прежнее исчезло») ----------
     Один лист .fx-sh на пункт: шаг 1 — фразы (data-h) и сочетания со скрытым словом (data-b), шаг 2 — «скажи целиком», дальше по одному вопросу (data-q).
     Видим всегда один шаг. В p.fx-say лист — внутри раскрытой карточки, в прочих пунктах с data-b — под кнопками (.fx-br).
     Размытие (filter) шагам не добавлять: плавный blur здесь роняет страницу в WebKit. Ширины — без переходов и без вложенных сеток: Safari после смены карточки оставлял высоту узкого столбца (959 px вместо 200), и круг ужимал шрифт. */
  var ALPHA = /[A-Za-zÄÖÜäöüßÀ-ÿА-Яа-яЁёІіЇїЄєҐґ0-9{]/;
  var NX = UK ? { s: "🗣️ Разом", q: "💬 Питання", w: "↺ До слів" } : { s: "🗣️ Целиком", q: "💬 Вопрос", w: "↺ К словам" };
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e }
  function semi(x) { return (x || "").split(";").map(function (y) { return y.trim() }).filter(Boolean) }
  function emoCut(s) { var m = /^\s*(\S+)\s+([\s\S]*)$/.exec(s || ""); return m && !ALPHA.test(m[1]) ? [m[1], m[2].trim()] : ["", (s || "").trim()] }
  function brParse(x) { var c = emoCut(x), t = c[1], h = /^([\s\S]*?)\{([^}]+)\}([\s\S]*)$/.exec(t);
    return h ? { e: c[0], a: h[1], w: h[2], z: h[3], t: (h[1] + h[2] + h[3]).replace(/\s+/g, " ").trim() } : { e: c[0], a: t, w: "", z: "", t: t } }
  function brStem(p) { var c = p.cloneNode(true); Array.prototype.forEach.call(c.querySelectorAll(".n,.emo,.ia-pick,.fx-br,.fx-eye,.fx-re,button"), function (x) { x.remove() });
    return (c.textContent || "").replace(/\s+/g, " ").replace(/[\s…\.]+$/, "").trim() }
  function brChip(c, open, d) { var b = el("button", "fx-bc" + (open ? " ok" : "")); b.type = "button"; b.style.setProperty("--d", d + "s"); if (c.e) b.appendChild(el("span", "be", c.e));
    var t = el("span"); t.appendChild(document.createTextNode(c.a));
    if (c.w) { var v = el("span", "fx-v"), w = el("span");                       // .gh — невидимое слово целиком: ширина не меняется, когда слово откроется
      if (open) c.w.split("").forEach(function (ch, k) { var q = el("span", "ch", ch === " " ? "\u00a0" : ch); q.style.setProperty("--c", k); w.appendChild(q) });
      else { w.appendChild(document.createTextNode(c.w.charAt(0))); w.appendChild(el("i", "", c.w.slice(1, c.w.length > 2 ? -1 : undefined).replace(/\S/g, "·"))); if (c.w.length > 2) w.appendChild(document.createTextNode(c.w.slice(-1))); var gh = el("span", "gh", c.w); gh.setAttribute("aria-hidden", "true"); v.appendChild(gh) }
      v.appendChild(w); t.appendChild(v) }
    t.appendChild(document.createTextNode(c.z)); b.appendChild(t); return b }
  /* фраза-вопрос (27.12, решение преподавателя): первая буква видна (с 30.12 — и последняя, в 1.9 и в ветках data-b), остальное вписывают; не <input> — круг (play.js) считает поля ввода ответами упражнения */
  function askChip(c, d, two) { var b = el("span", "fx-bc ask"); b.style.setProperty("--d", d + "s"); b.title = LB.t; if (c.e) b.appendChild(el("span", "be", c.e));
    var t = el("span"), v = el("span", "fx-v"), n = el("span", "in"), g = el("span", "gh", c.w), w = el("span", "fx-wi"), one = c.w.length < 2, end = two && c.w.length > 2; g.setAttribute("aria-hidden", "true");
    try { w.contentEditable = "plaintext-only" } catch (e) { w.contentEditable = "true" }
    [["role", "textbox"], ["aria-label", LB.t], ["data-ph", (one ? c.w : c.w.slice(1, end ? -1 : undefined)).replace(/\S/g, "·")], ["autocapitalize", "off"], ["autocorrect", "off"], ["spellcheck", "false"], ["enterkeyhint", "done"]].forEach(function (a) { w.setAttribute(a[0], a[1]) });
    t.appendChild(document.createTextNode(c.a)); if (!one) n.appendChild(el("span", "fl", c.w.charAt(0))); n.appendChild(w); if (end) { w.setAttribute("data-w", c.w); n.appendChild(el("span", "ll", c.w.slice(-1))) } v.appendChild(g); v.appendChild(n); t.appendChild(v); t.appendChild(document.createTextNode(c.z)); b.appendChild(t); return b }
  function wnz(x) { return String(x || "").toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss").replace(/[’`´]/g, "'").replace(/[.,!?;:]/g, "").replace(/\s+/g, " ").trim() }
  function wTry(w, x) { x = String(x || "").replace(/\s+/g, " ").trim(); if (!x) return ""; if (wnz(x) === wnz(w) || w.length < 2) return x;      // первую букву можно написать и самому: «read» и «ead» — одно и то же
    return x.charAt(0).toLowerCase() === w.charAt(0).toLowerCase() && (w.charAt(1).toLowerCase() !== w.charAt(0).toLowerCase() || x.length >= w.length) ? x : w.charAt(0) + x }
  function wTry2(w, x) { x = String(x || "").replace(/\s+/g, " ").trim(); if (!x || w.length < 3) return wTry(w, x); var f = w.charAt(0), l = w.slice(-1), A = [x, f + x, x + l, f + x + l], i;      // 30.12: видны первая и последняя буквы — их можно писать или не писать
    for (i = 0; i < 4; i++) if (wnz(A[i]) === wnz(w)) return A[i];
    x = wTry(w, x); return x.slice(-1).toLowerCase() === l.toLowerCase() ? x : x + l }
  function llSync(w) { var W = w && w.getAttribute("data-w"), l = w && w.nextSibling, x, h; if (!W || !l) return; x = w.textContent.trim().toLowerCase(); h = x.length > 1 && x.slice(-1) === W.slice(-1).toLowerCase() && (x.length >= W.length - 1); if (l.hidden !== h) l.hidden = h }      // дописал последнюю букву сам — подсказка уступает место
  function fine() { try { return matchMedia("(hover:hover) and (pointer:fine)").matches } catch (e) { return false } }
  function caretEnd(w) { try { var s = getSelection(), r = document.createRange(); r.selectNodeContents(w); r.collapse(false); s.removeAllRanges(); s.addRange(r) } catch (e) { } }
  function tell(p, sh, j, a, good) { try { if (a) document.dispatchEvent(new CustomEvent(good ? "sd:good" : "sd:oops", { detail: { k: [(location.pathname.match(/part(\d+)/) || [])[1] || "", keyOf(p), "w" + sh.__oi + "." + j, good ? "" : wnz(a)].join("|") } })) } catch (e) { } }
  function typed(w, v) { if (w && w.textContent !== v && !(document.activeElement === w && Date.now() - (w.__at || 0) < 3000)) w.textContent = v; llSync(w) }      // текст собеседника — в поле, если сам сейчас не пишешь
  function focIn(p, sh, find, ms) { if (!fine()) return; clearTimeout(sh.__fc);                             // на компьютере курсор сам встаёт в слово, после ответа — на кнопку «дальше»: весь круг проходится клавишей Enter; на телефоне клавиатура сама не выскакивает
    sh.__fc = setTimeout(function () { if (!sh.isConnected || !sh.getClientRects().length) return; var a = document.activeElement, z; if (a && a !== document.body && !p.contains(a)) return; z = find() || sh.querySelector(".fx-nx"); if (z) z.focus({ preventScroll: true }) }, ms) }
  /* ввод слова — общий для 1.9 и веток: at(поле) → { k: ключ вписанного, on: уже открыто, go: ответить } */
  function wire(sh, at) {
    function wi(e) { return e.target.closest && e.target.closest(".fx-wi") }
    function enter(e) { var q = at(wi(e)); e.preventDefault(); e.stopPropagation(); if (q && !q.on) q.go() }
    sh.addEventListener("keydown", function (e) { if (!wi(e) || e.isComposing) return;
      if (e.key === "Enter") return e.repeat ? e.preventDefault() : enter(e);
      if (/^Arrow(Left|Right)$/.test(e.key) && !e.target.textContent) e.target.blur() });                    // поле пустое — стрелки листают круг, как раньше
    sh.addEventListener("beforeinput", function (e) { if (wi(e) && /^insert(Paragraph|LineBreak)$/.test(e.inputType)) enter(e) });      // клавиатура Android: Enter приходит только так
    sh.addEventListener("paste", function (e) { if (!wi(e)) return; e.preventDefault(); var s = ((e.clipboardData && e.clipboardData.getData("text/plain")) || "").replace(/\s+/g, " ").trim().slice(0, 40); if (s) document.execCommand("insertText", false, s) });
    sh.addEventListener("input", function (e) { var w = wi(e), q = w && at(w); if (!q) return; if (!w.textContent.replace(/\n/g, "")) w.textContent = ""; w.__at = Date.now(); llSync(w);
      clearTimeout(w.__vt); w.__vt = setTimeout(function () { var z = w.isConnected && at(w); if (!z || z.on || z.k !== q.k) return; var o = {}, s = w.textContent.slice(0, 40); if (s) FS[q.k] = o[q.k] = s; else { delete FS[q.k]; o[q.k] = null } save(); send(o) }, 220) }) }      // собеседник видит, что пишет ученик
  function brSpan(c, open) { var x = el("span", open ? "ok" : ""), b = brChip(c, false, 0); if (open) x.textContent = (c.e ? c.e + " " : "") + c.t; else { if (c.e) x.textContent = c.e + " "; x.appendChild(b.lastChild) } return x }
  function onIdx(pk) { return Array.prototype.findIndex.call(pk.querySelectorAll(".ia-opt"), function (b) { return b.classList.contains("on") }) }
  function sheet(p, oi) {                                                       // собрать лист варианта oi
    var D = p.__fx, H = D.h[oi] || [], B = D.b[oi] || [], Q = D.q.length === 1 ? D.q[0] : D.q[oi] || [], sh = el("span", "fx-sh"), ss = el("span", "fx-ss"); sh.appendChild(ss); sh.__k = [];
    function add(kind) { var s = el("span", "fx-st " + kind); ss.appendChild(s); sh.__k.push(kind); return s }
    if (H.length || B.length) { var w = add("w"); H.forEach(function (x) { w.appendChild(el("u", "", x)) });
      if (B.length) { var bl = el("span", "bl"); B.forEach(function (c, j) { var ch = c.w ? askChip(c, .12 * j + .25, 1) : brChip(c, true, .12 * j + .25), en; ch.setAttribute("data-j", j); if (c.w) { en = el("button", "fx-en", "⏎"); en.type = "button"; en.title = "Enter"; en.setAttribute("aria-label", "Enter"); en.tabIndex = -1; ch.appendChild(en) } bl.appendChild(ch) }); w.appendChild(bl) } }
    if (B.length) { var s = add("s"); var fs = el("span", "fs"); fs.appendChild(el("span")); fs.appendChild(el("span", "mic", "🎤")); s.appendChild(fs); s.appendChild(el("span", "fp")) }
    Q.forEach(function (x) { var q = add("q"); q.appendChild(el("span", "", x)) });
    if (sh.__k.length > 1) { var f = el("span", "fx-ft"), dt = el("span", "fx-dt"), nx = el("button", "fx-nx"), bk = backB(); nx.type = "button"; sh.__k.forEach(function () { dt.appendChild(el("i")) }); f.appendChild(bk); f.appendChild(dt); f.appendChild(nx); sh.appendChild(f) }
    sh.__oi = oi;
    function on(j) { return !!((FS["b" + keyOf(p)] || 0) & (1 << (oi * 4 + j))) }
    function box(j) { return sh.querySelector('.fx-bc[data-j="' + j + '"] .fx-wi') }
    function next() { return stageOf(p, sh) ? null : sh.querySelector(".fx-bc.ask .fx-wi") }
    function ans(j) { var k = keyOf(p), w = box(j), c = B[j], a = wTry2(c.w, w && w.textContent), vk = vKey(p, sh, { j: j }), o = {}; sh.__at = Date.now();
      if (a) o[vk] = FS[vk] = a.slice(0, 40); else if (FS[vk] != null) { delete FS[vk]; o[vk] = null } if (w) w.blur(); tell(p, sh, j, a, !!a && wnz(a) === wnz(c.w));
      o["b" + k] = FS["b" + k] = (FS["b" + k] || 0) | (1 << (oi * 4 + j)); save(); send(o); sheetPaint(p, sh); focIn(p, sh, next, 360) }
    sh.__field = function (ms) { focIn(p, sh, next, ms) };
    wire(sh, function (w) { var c = w && w.closest(".fx-bc"), j = c ? +c.getAttribute("data-j") : -1; return keyOf(p) && j >= 0 ? { k: vKey(p, sh, { j: j }), on: on(j), go: function () { ans(j) } } : null });
    sh.addEventListener("click", function (ev) { ev.stopPropagation(); var k = keyOf(p), t = ev.target, c = t.closest(".fx-bc.ask"), o = {}, w; if (!k) return;
      if (c) { w = c.querySelector(".fx-wi"); if (t.closest(".fx-en")) ans(+c.getAttribute("data-j")); else if (!t.closest(".fx-wi")) { w.focus({ preventScroll: true }); caretEnd(w) } return }
      if (t.closest(".fx-nx")) { if (Date.now() - (sh.__at || 0) < 350) return;
        if (!stageOf(p, sh)) { var no = B.map(function (y, j) { return j }).filter(function (j) { var z = box(j); return !on(j) && z && z.textContent.trim() }); if (no.length) return no.forEach(ans) }      // вписал и нажал «Целиком» без Enter — сначала проверка
        o["s" + k] = FS["s" + k] = oi * 16 + (stageOf(p, sh) + 1) % sh.__k.length }
      else if (t.closest(".fx-bk") && stageOf(p, sh)) o["s" + k] = FS["s" + k] = oi * 16 + stageOf(p, sh) - 1;
      else return; save(); send(o); sheetPaint(p, sh) });
    return sh }
  function stageOf(p, sh) { var v = FS["s" + keyOf(p)]; return v != null && v >> 4 === sh.__oi ? Math.min(v & 15, sh.__k.length - 1) : 0 }
  function sheetPaint(p, sh) {
    var oi = sh.__oi, bits = FS["b" + keyOf(p)] || 0, B = p.__fx.b[oi] || [], n = stageOf(p, sh), K = sh.__k, open = [];
    B.forEach(function (c, j) { open[j] = !c.w || !!(bits & (1 << (oi * 4 + j))); var ch = sh.querySelector('.fx-bc[data-j="' + j + '"]'), a = FS[vKey(p, sh, { j: j })] || ""; if (!ch || ch.classList.contains("ok")) return;
      if (!open[j]) return typed(ch.querySelector(".fx-wi"), a);
      var nw = brChip(c, true, 0), good = !!a && wnz(a) === wnz(c.w), mk; nw.style.animation = "none"; nw.style.opacity = 1; nw.style.transform = "none"; nw.setAttribute("data-j", j); nw.appendChild(el("span", "fx-en", good ? "✓" : ""));
      if (!good) { nw.classList.add("sh"); if (a) { mk = el("span", "mk", "✗ "); mk.appendChild(el("s", "", a)); nw.appendChild(mk) } } ch.replaceWith(nw) });
    var s = sh.querySelector(".fx-st.s"); if (s) { var o = emoCut((p.querySelectorAll(".ia-pick .ia-opt")[oi] || {}).textContent), say = p.classList.contains("fx-say") && p.__fx.stem ? p.__fx.stem + " " + o[1].replace(/[.!?]+$/, "") + "." : (o[0] ? o[0] + " " : "") + o[1];
      if (s.__t !== say) s.querySelector(".fs").firstChild.textContent = s.__t = say;
      if (s.__b !== open.join()) { s.__b = open.join(); var fp = s.querySelector(".fp"); fp.textContent = ""; B.forEach(function (c, j) { fp.appendChild(brSpan(c, open[j])) }) } }      // не открытое слово и здесь под туманом; место занято сразу — карточка не прыгает
    Array.prototype.forEach.call(sh.querySelectorAll(".fx-st"), function (x, j) { if (x.classList.contains("now") !== (j === n)) x.classList.toggle("now", j === n); x.setAttribute("aria-hidden", j === n ? "false" : "true") });
    Array.prototype.forEach.call(sh.querySelectorAll(".fx-dt i"), function (x, j) { if (x.classList.contains("now") !== (j === n)) x.classList.toggle("now", j === n) });
    var nx = sh.querySelector(".fx-nx"), lb = NX[K[(n + 1) % K.length]]; if (nx && nx.textContent !== lb) nx.textContent = lb; backP(sh, n) }
  function backB() { var b = el("button", "fx-bk no", "‹"); b.type = "button"; b.title = "Назад"; b.setAttribute("aria-label", b.title); return b }      // шаг назад (25.12)
  function backP(sh, n) { var b = sh.querySelector(".fx-bk"); if (b && b.classList.contains("no") !== !n) { b.classList.toggle("no", !n); b.tabIndex = n ? 0 : -1 } }
  /* ---------- круги «фразы → вопрос» (24.12, решение преподавателя): фразы с пропущенным словом по одной, потом вопрос, потом следующие фразы ---------- */
  var LB = UK ? { w: "⏎ Enter", f: "Далі →", q: "💬 Питання", s: "🗣️ Усе разом", z: "↺ Спочатку", a: "Відповідай уголос", l: "Фрази, які допоможуть", t: "Впиши слово і натисни Enter. Не пам’ятаєш — просто Enter" }
              : { w: "⏎ Enter", f: "Дальше →", q: "💬 Вопрос", s: "🗣️ Всё вместе", z: "↺ Сначала", a: "Ответь вслух", l: "Фразы, которые помогут", t: "Впиши слово и нажми Enter. Не помнишь — просто Enter" };
  function lw(x) { return (x || "").toLowerCase().match(/[\p{L}]+(?:['’-][\p{L}]+)*/gu) || [] }
  function autoGap(x, used) {                                                   // старая фраза без {…}: прячем последнее заметное слово, которого нет в начале пункта и в варианте
    if (/\{/.test(x) || /…\s*$/.test(x)) return x; var W = x.match(/[\p{L}]+(?:['’-][\p{L}]+)*/gu) || [], h = null;
    for (var i = W.length - 1; i > 0 && !h; i--) if (W[i].length > 3 && used.indexOf(W[i].toLowerCase()) < 0) h = W[i];
    if (!h) return x; var at = x.lastIndexOf(h); return x.slice(0, at) + "{" + h + "}" + x.slice(at + h.length) }
  function isQ(x) { return /\?\s*$/.test(x) && !/\{/.test(x) }
  function whoCut(x) { var m = /^\s*(\S+)\s+(\p{L}[\p{L}-]*):\s+([\s\S]+)$/u.exec(x); return m && !ALPHA.test(m[1]) ? { e: m[1], n: m[2], t: m[3] } : null }      // «👩 Lea: 🧖 Danach …»
  function talk(x, body) { if (!x.h) return body; var t = el("span", "fx-tk" + (x.h.r ? " r2" : "")), w = el("span", "fx-wh"); w.appendChild(el("i", "", x.h.e)); if (x.h.n) w.appendChild(el("span", "", x.h.n)); t.appendChild(w); t.appendChild(body); return t }
  function cut(a, n, r) { return a.slice(Math.ceil(a.length * r / n), Math.ceil(a.length * (r + 1) / n)) }
  function rounds(D, i, opt) { var L = D.st[i];
    if (!L) { var H = D.h[i] || [], B = D.bs[i] || [], Q = H.filter(isQ).concat(D.q.length === 1 ? D.q[0] : D.q[i] || []), used = lw(D.stem + " " + opt), n = Math.max(1, Q.length);
      H = H.filter(function (x) { return !isQ(x) }).map(function (x) { return autoGap(x, used) }); L = [];
      for (var r = 0; r < n; r++) { L = L.concat(cut(H, n, r), cut(B, n, r)); if (Q[r]) L.push(Q[r]) } }
    var j = 0, from = 0, R = [], N = []; L.slice(0, 14).forEach(function (x) { var h = whoCut(x); if (h) { x = h.t; if (N.indexOf(h.n) < 0) N.push(h.n); h.r = N.indexOf(h.n) % 2 }
      if (isQ(x)) { R.push({ k: "q", t: x, a: from, b: j, h: h }); from = j } else if (j < 8) R.push({ k: "f", qa: /\?\s*$/.test(x), c: brParse(x), j: j++, h: h }) });      // qa — вопрос ученику, в нём самом пропущено слово (28.12)
    if (!N.length) R.forEach(function (x, i) { x.h = { e: i % 2 ? "👨" : "👩", n: "", r: i % 2 } });      // уроки до 25.12: имён в разметке нет — фразы по очереди говорят двое, вопрос — следующий из них
    if (j) R.push({ k: "s" }); return R }
  function tOf(p, sh) { var v = FS["t" + keyOf(p)]; return v != null && (v >> 4 & 15) === sh.__oi ? { n: Math.min(v & 15, sh.__r.length - 1), l: v >> 8 & 1 } : { n: 0, l: 0 } }
  function vKey(p, sh, x) { return "v" + keyOf(p) + ":" + sh.__oi + "." + x.j }
  function isOpen(p, sh, x) { return !x.c.w || !!((FS["g" + keyOf(p)] || 0) & (1 << (sh.__oi * 8 + x.j))) }
  function sheetR(p, oi) {
    var R = p.__fx.r[oi], sh = el("span", "fx-sh"), ss = el("span", "fx-ss"); sh.appendChild(ss); sh.__oi = oi; sh.__r = R;
    R.forEach(function (x) { var s = el("span", "fx-st " + x.k + (x.k === "q" ? " r" : "") + (x.qa ? " qa" : "") + (x.h ? " tk" : "")); ss.appendChild(s);
      if (x.k === "f") { var c = x.c.w ? askChip(x.c, 0, 1) : brChip(x.c, true, 0); if (!x.c.w) { c.className = "fx-bc pl"; c.tabIndex = -1 } s.appendChild(talk(x, c)) }
      else if (x.k === "q") { var t = el("span", "qt", x.h ? null : x.t), qb = x.h ? el("span", "fx-qb", x.t) : t; if (x.h) t.appendChild(talk(x, qb)); qb.appendChild(el("span", "mic", "🎤")); s.appendChild(t); if (x.b > x.a) s.appendChild(el("span", "fp")) }
      else { var fs = el("span", "fs"); fs.appendChild(el("span")); fs.appendChild(el("span", "mic", "🎤")); s.appendChild(fs); s.appendChild(el("span", "fp")) } });
    var f = el("span", "fx-ft"), dt = el("span", "fx-dt"), lp = el("button", "fx-lp", "💡"), nx = el("button", "fx-nx"), bk = backB(); nx.type = lp.type = "button"; lp.title = LB.l; lp.setAttribute("aria-label", LB.l);
    R.forEach(function (x) { dt.appendChild(el("i", x.k === "q" || x.qa ? "q" : "")) }); f.appendChild(bk); f.appendChild(dt); f.appendChild(lp); f.appendChild(nx); if (R.length > 1) sh.appendChild(f);
    function put(o, still) { Object.keys(o).forEach(function (k) { if (o[k] === null) delete FS[k]; else FS[k] = o[k] }); save(); send(o); paintR(p, sh); if (!still) toField(360) }
    function field() { var s = sh.querySelectorAll(".fx-st")[tOf(p, sh).n]; return s && s.querySelector(".fx-wi") }
    function toField(ms) { focIn(p, sh, field, ms) }
    sh.__field = toField;
    function go(n, l) { var o = {}; o["t" + keyOf(p)] = (l ? 256 : 0) + oi * 16 + n; return o }
    function openW(x, n) { var o = {}, k = keyOf(p), w = field(), a = wTry2(x.c.w, w && w.textContent), good = !!a && wnz(a) === wnz(x.c.w), vk = vKey(p, sh, x); sh.__at = Date.now();
      if (a) o[vk] = a.slice(0, 40); else if (FS[vk] != null) o[vk] = null; if (w) w.blur();      // курсор ушёл — круг может пересчитать размер
      tell(p, sh, x.j, a, good);
      o["g" + k] = (FS["g" + k] || 0) | (1 << (oi * 8 + x.j)); put(o); clearTimeout(sh.__tm); if (x.qa) return;      // 28.12: в вопросе слово встало — ученик отвечает вслух, дальше листает сам; фраза (старая разметка) → следующий шаг приходит сам
      sh.__tm = setTimeout(function () { if (sh.isConnected && tOf(p, sh).n === n && n + 1 < R.length) put(go(n + 1)) }, (a && !good ? 2600 : 1500) + 55 * x.c.w.length) }
    sh.addEventListener("click", function (ev) { ev.stopPropagation(); if (!keyOf(p)) return; var T = tOf(p, sh), x = R[T.n], t = ev.target;
      if (t.closest(".fx-lp")) return put(go(T.n, !T.l), 1);
      if (t.closest(".fx-bk")) { clearTimeout(sh.__tm); if (T.n) put(go(T.n - 1)); return }
      if (x.k === "f" && !isOpen(p, sh, x)) { if (t.closest(".fx-nx")) openW(x, T.n); else if (t.closest(".fx-bc") && !t.closest(".fx-wi")) { var w = field(); if (w) { w.focus({ preventScroll: true }); caretEnd(w) } } return }
      if (!t.closest(".fx-nx") || Date.now() - (sh.__at || 0) < 350) return; clearTimeout(sh.__tm);
      if (T.n + 1 < R.length) return put(go(T.n + 1));
      var o = go(0), k = "g" + keyOf(p); o[k] = (FS[k] || 0) & ~(255 << (oi * 8)); R.forEach(function (y) { if (y.k === "f" && FS[vKey(p, sh, y)] != null) o[vKey(p, sh, y)] = null }); put(o) });      // ↺ — слова снова спрятаны
    wire(sh, function () { var T = tOf(p, sh), x = R[T.n]; return keyOf(p) && x.k === "f" ? { k: vKey(p, sh, x), on: isOpen(p, sh, x), go: function () { openW(x, T.n) } } : null });
    return sh }
  function paintR(p, sh) {
    var R = sh.__r, T = tOf(p, sh), x = R[T.n], nxt = R[T.n + 1], F = R.filter(function (y) { return y.k === "f" }), st = sh.querySelectorAll(".fx-st"), sig = F.map(function (y) { return isOpen(p, sh, y) ? 1 : 0 }).join("");
    if (sh.__sig !== sig) { sh.__sig = sig;
      R.forEach(function (y, i) { if (y.k === "f") { if (!y.c.w) return; var c = st[i].querySelector(".fx-bc"), on = isOpen(p, sh, y); if (c.classList.contains("ok") === on) return;
          var nw = on ? brChip(y.c, true, 0) : askChip(y.c, 0, 1), wh = st[i].querySelector(".fx-wh"), mk = wh && wh.querySelector(".mk"); nw.style.animation = "none"; nw.style.opacity = 1; nw.style.transform = "none"; if (mk) mk.remove();
          if (on) { var a = FS[vKey(p, sh, y)], good = !!a && wnz(a) === wnz(y.c.w); if (!good) nw.classList.add("sh"); if (a && wh) { mk = el("span", "mk" + (good ? "" : " no"), good ? "✓" : "✗ "); if (!good) mk.appendChild(el("s", "", a)); wh.appendChild(mk) } }
          c.replaceWith(nw); return }
        var fp = st[i].querySelector(".fp"); if (!fp) return; fp.textContent = "";
        F.forEach(function (z) { if (y.k === "q") { if (z.j >= y.a && z.j < y.b) { var sp = brSpan(z.c, isOpen(p, sh, z)); if (z.h) sp.insertBefore(document.createTextNode(z.h.e + " "), sp.firstChild); fp.appendChild(sp) } return }                    // 💡 — целые фразы этого круга; в конце — только эмодзи и ключевые слова
          var on = isOpen(p, sh, z); fp.appendChild(brSpan(z.c.w ? { e: z.c.e, a: "", w: z.c.w, z: "", t: z.c.w } : z.c, on)) }) }) }
    if (x.k === "f" && !isOpen(p, sh, x)) { typed(st[T.n].querySelector(".fx-wi"), FS[vKey(p, sh, x)] || "") }
    var s = sh.querySelector(".fx-st.s .fs"); if (s) { var o = emoCut((p.querySelectorAll(".ia-pick .ia-opt")[sh.__oi] || {}).textContent), say = (p.__fx.stem ? p.__fx.stem + " " : "") + (/[!?]$/.test(o[1]) ? o[1] : o[1].replace(/\.+$/, "") + ".");
      if (s.__t !== say) s.firstChild.textContent = s.__t = say }
    Array.prototype.forEach.call(st, function (y, j) { var on = j === T.n; if (y.classList.contains("now") !== on) y.classList.toggle("now", on); if (R[j].qa) y.classList.toggle("got", isOpen(p, sh, R[j])); if (R[j].k === "q") { y.classList.toggle("lamp", on && !!T.l); var fq = y.querySelector(".fp"), qy = fq ? Math.round(fq.offsetHeight / 2 + 4) + "px" : "0"; if (y.__qy !== qy) { y.__qy = qy; y.style.setProperty("--qy", qy) } }      // пока 💡 закрыта, вопрос стоит посередине: место под фразы занято заранее
      y.setAttribute("aria-hidden", on ? "false" : "true"); var c = y.querySelector(".fx-bc"); if (c && c.tagName === "BUTTON") c.tabIndex = on && c.className.indexOf("pl") < 0 ? 0 : -1 });
    Array.prototype.forEach.call(sh.querySelectorAll(".fx-dt i"), function (y, j) { y.classList.toggle("now", j === T.n) });
    var lp = sh.querySelector(".fx-lp"); if (lp) { var hid = !(x.k === "q" && x.b > x.a); if (lp.hidden !== hid) lp.hidden = hid; lp.classList.toggle("on", !!T.l) }
    var nx = sh.querySelector(".fx-nx"), lb = x.k === "f" && !isOpen(p, sh, x) ? LB.w : nxt ? LB[nxt.qa ? "q" : nxt.k] : LB.z; if (nx && nx.textContent !== lb) nx.textContent = lb; backP(sh, T.n) }
  function pickPaint(p, pk) { var oi = onIdx(pk), say = p.classList.contains("fx-say"), cur = p.querySelector(".fx-sh"), has = function (i) { var D = p.__fx; return D.r ? D.r[i].length : (D.h[i] || []).length || (D.b[i] || []).length };
    if (say) Array.prototype.forEach.call(pk.querySelectorAll(".fx-sc"), function (w, j) { if (w.classList.contains("on") !== (j === oi)) w.classList.toggle("on", j === oi); var dim = oi >= 0 && j !== oi; if (w.classList.contains("fx-dim") !== dim) w.classList.toggle("fx-dim", dim);
      w.querySelector(".ia-opt").setAttribute("aria-pressed", j === oi ? "true" : "false") });
    if (cur && cur.__oi !== oi) { cur.remove(); cur = null }
    var br = p.querySelector(":scope > .fx-br"); if (br && br.hidden !== (oi < 0 || !has(oi))) br.hidden = !br.hidden;
    if (oi < 0 || !has(oi)) return;
    if (!cur) { cur = (p.__fx.r ? sheetR : sheet)(p, oi); (say ? pk.querySelectorAll(".fx-sc")[oi] : br).appendChild(cur); if (cur.__field && Date.now() - (p.__tap || 0) < 900) cur.__field(900) }      // курсор — после того, как круг подогнал размер под раскрытую карточку
    (p.__fx.r ? paintR : sheetPaint)(p, cur) }
  function pickAll() { Array.prototype.forEach.call(document.querySelectorAll("p.fx-say[data-h],p.fx-say[data-steps],p[data-b]"), function (p) {
      var pk = p.querySelector(".ia-pick"); if (!pk) return; var say = p.classList.contains("fx-say");
      if (!p.__tapOn) { p.__tapOn = 1; p.addEventListener("click", function (e) { if (e.isTrusted) p.__tap = Date.now() }, true) }
      if (!p.__fx) { var at = function (n) { var v = p.getAttribute(n); return v ? v.split("|").map(semi) : [] };
        p.__fx = { h: say ? at("data-h") : [], b: at("data-b").map(function (o) { return o.map(brParse) }), q: at("data-q"), stem: brStem(p) };
        if (say && !p.classList.contains("hl") && (p.hasAttribute("data-steps") || p.hasAttribute("data-q") || exNum(p) === "1.9")) {      // 3.13 «Три слова» и сцены Части 3 — прежний лист
          var D = p.__fx; D.st = at("data-steps"); D.bs = at("data-b"); D.r = Array.prototype.map.call(pk.querySelectorAll(".ia-opt"), function (b, i) { return rounds(D, i, emoCut(b.textContent)[1]) }) } }
      if (say && !pk.querySelector(".fx-sc")) { var mx = 0;
        Array.prototype.forEach.call(pk.querySelectorAll(".ia-opt"), function (b) { var c = emoCut(b.textContent), w = el("span", "fx-sc" + (c[0] ? "" : " fx-ne")); b.title = c[1]; b.textContent = "";
          if (c[0]) { b.appendChild(el("span", "fx-se", c[0])); b.appendChild(document.createTextNode(" ")) } b.appendChild(el("span", "fx-sw", c[1]));
          b.parentNode.insertBefore(w, b); w.appendChild(b); c[1].split(/\s+/).forEach(function (x) { mx = Math.max(mx, x.length) }) });
        if (mx > 9) pk.style.setProperty("--fxs", (.94 * 9.2 / mx).toFixed(3) + "em") }          // длинное слово (department, Erdgeschoss) — шрифт карточек мельче, чтобы не касалось края
      if (!say && !p.querySelector(":scope > .fx-br")) { var br = el("span", "fx-br"); br.hidden = true; p.appendChild(br) }
      if (pk.__fxo !== p) { pk.__fxo = p; try { new MutationObserver(function (ms) { if (ms.some(function (m) { return m.target.classList && m.target.classList.contains("ia-opt") })) pickPaint(p, pk) }).observe(pk, { attributes: true, attributeFilter: ["class"], subtree: true }) } catch (e) { } }
      pickPaint(p, pk) }) }
  /* ---------- «Скажи иначе» (data-re) и «Мои слова» (fx-own) ---------- */
  function reAll() { Array.prototype.forEach.call(document.querySelectorAll("p[data-re]"), function (p) {
      var bd = p.querySelector(".ia-build"), full = !!bd && bd.querySelectorAll(".ia-chip").length > 1 && p.querySelectorAll(".ia-chip").length === bd.querySelectorAll(".ia-chip").length;
      if (!bd) { var gl = p.querySelector(".gap.l"); full = !!(gl && gl.textContent.trim().split(/\s+/).length > 2) }
      var box = p.querySelector(":scope > .fx-re"), k = keyOf(p); if (!full || !k) { if (box) box.remove(); return }
      var V = p.getAttribute("data-re").split("|").map(function (x) { var i = x.indexOf(":"); return i < 0 ? null : [x.slice(0, i).trim(), x.slice(i + 1).trim()] }).filter(Boolean).slice(0, 2), bits = FS["r" + k] || 0;
      if (box && box.__v === bits) return; if (!box) { box = el("span", "fx-re"); p.appendChild(box) }
      var was = box.__v || 0; box.__v = bits; box.textContent = "";
      V.forEach(function (v, j) { var on = !!(bits & (1 << j)), b = el("button", on ? "ok" : ""); b.type = "button"; b.setAttribute("data-r", j);
        if (!on) { b.appendChild(document.createTextNode("🔁 ")); b.appendChild(el("b", "", v[0] + " …")); b.appendChild(el("span", "mic", "🎤")); b.title = UK ? "Скажи інакше, потім натисни" : "Скажи иначе, потом нажми" }
        else { var t = el("span"), hot = v[0].toLowerCase().split(/\s+/); v[1].split(/\s+/).forEach(function (w, c) { var q = el("span", "wd" + (hot.indexOf(w.toLowerCase().replace(/[^\p{L}]/gu, "")) >= 0 ? " k" : ""), w); q.style.setProperty("--c", c);
            if (was & (1 << j)) { q.style.animation = "none"; q.style.opacity = 1; q.style.transform = "none" } t.appendChild(q); t.appendChild(document.createTextNode(" ")) }); b.appendChild(document.createTextNode("✓ ")); b.appendChild(t) }
        box.appendChild(b) }) }) }
  var OWN = {}; try { OWN = JSON.parse(localStorage.getItem("fx1own") || "{}") || {} } catch (e) { OWN = {} }
  /* 1.12 «Какие слова оставляем в Корзинке?» (28.12): слова урока — кнопками; выбор — FS["o…"] = "слово|слово" */
  var SLUG = (/\/lessons\/([^\/]+)\//.exec(location.pathname) || [])[1] || "", OW = null, OWQ = 0;
  function ownClean(w) { return String(w || "").replace(/<[^>]*>/g, "").replace(/\s*\/[^\/]*\/|\s*\([^)]*\)/g, "").replace(/[|°]/g, " ").replace(/\s+/g, " ").trim() }
  function ownKey(w) { return ownClean(w).toLowerCase() }
  function ownList(M) { var L = [], by = {}, lg = M && M.lang; M = M || {};
    var w2 = M.words2 || []; w2.concat(M.words || []).forEach(function (x, i) { var w = ownClean(x.w), k = ownKey(w), o = by[k]; if (!w || !o && w2.length && i >= w2.length) return; if (!o) {      // список — words2 (чистые слова), из words — пример и перевод
      o = by[k] = { w: w, tr: { uk: "", ru: "" }, ex: "" }; L.push(o) }
      o.tr.uk = o.tr.uk || x.uk || (lg === "uk" && x.tr) || ""; o.tr.ru = o.tr.ru || x.ru || (lg === "ru" && x.tr) || ""; o.ex = o.ex || String(x.ex || "").replace(/<[^>]*>/g, "") });
    if (!L.length) { var b = document.querySelector(".box.bank,.box.ia-bank"), ch = b ? b.querySelectorAll(".ia-chip") : [];      // списка слов ещё нет (часть выложена раньше) — слова рамки 1.5
      (ch.length ? Array.prototype.map.call(ch, function (c) { return c.textContent }) : b ? b.textContent.split("·") : []).forEach(function (w) { w = ownClean(w); if (w && !by[ownKey(w)]) { by[ownKey(w)] = 1; L.push({ w: w, tr: null, ex: "" }) } }) }
    return L }
  function ownLoad() { if (OWQ) return; OWQ = 1; var done = function (M) { OW = ownList(M); ownAll() };
    try { fetch("meta.json").then(function (r) { return r.ok ? r.json() : null }).then(done, function () { done(null) }) } catch (e) { done(null) } }
  function ownSaveIds() { try { localStorage.setItem("fx1own", JSON.stringify(OWN)) } catch (e) { } }
  /* Корзинка ученика = выбор: новое слово — положить, снятое — убрать (только положенное отсюда: OWN = 1; было в Корзинке раньше — 2, не трогаем). У преподавателя — ничего */
  var OWT = 0, OWB = false; function ownSync(p, on) { clearTimeout(OWT); OWT = setTimeout(function () { ownPut(p, on) }, 350) }
  function ownPut(p, on) { var C = window.siteBkCore, tl = p.getAttribute("data-tl") || "de", pre = location.pathname + "|"; if (!window.siteBkAuto || !C) return; if (OWB) return ownSync(p, on);
    OWB = true; Promise.resolve(C.isT ? C.isT() : false).then(function (t) { if (t) return;
      if (SLUG) try { var P = JSON.parse(localStorage.getItem("sd_pick") || "{}") || {}; if (on.length) P[SLUG] = on; else delete P[SLUG]; localStorage.setItem("sd_pick", JSON.stringify(P)) } catch (e) { }
      var add = [], del = []; OW.forEach(function (o) { var id = pre + ownKey(o.w), yes = on.indexOf(o.w) >= 0, it = { w: o.w, tl: tl, ex: o.ex, tr: o.tr, k: "les" };
        if (yes && !OWN[id]) { if (C.has && C.has(it)) OWN[id] = 2; else { OWN[id] = 1; add.push(it) } } else if (!yes && OWN[id]) { if (OWN[id] === 1) del.push(it); delete OWN[id] } });
      ownSaveIds(); if (del.length && C.drop) C.drop(del);
      if (add.length) return window.siteBkAuto(add, document.title.split("·")[0].trim(), add.length).catch(function () { add.forEach(function (o) { delete OWN[pre + ownKey(o.w)] }); ownSaveIds() }) }).then(function () { OWB = false }, function () { OWB = false }) }
  function ownOn(k) { var v = String(FS["o" + k] || "").split("|"); return OW.filter(function (o) { return v.indexOf(o.w) >= 0 }).map(function (o) { return o.w }) }
  function ownAll() { var ps = document.querySelectorAll("p.fx-own"); if (!ps.length) return; if (!OW) return ownLoad();
    Array.prototype.forEach.call(ps, function (p) { var k = keyOf(p); if (!k) return; var on = ownOn(k), box = p.querySelector(".fx-ow"), sig = on.join("|");
      if (!box) { box = el("span", "fx-ow"); box.setAttribute("data-nobk", ""); OW.forEach(function (o, i) { var b = el("button", "fx-oc", o.w), tr = o.tr && o.tr[UK ? "uk" : "ru"]; b.type = "button"; b.lang = p.getAttribute("data-tl") || "de"; if (tr) b.title = tr;
          b.style.setProperty("--r", [-2, 1.5, -1, 2, -1.5, 1][i % 6] + "deg"); box.appendChild(b) }); p.appendChild(box) }
      if (box.__v === sig) return; var first = box.__v == null; box.__v = sig;
      Array.prototype.forEach.call(box.children, function (b, i) { var y = on.indexOf(OW[i].w) >= 0; b.classList.toggle("on", y); b.setAttribute("aria-pressed", y ? "true" : "false") });
      if (!first || on.length) ownSync(p, on) }) }
  document.addEventListener("click", function (e) { var t = e.target; if (!t.closest) return; var r = t.closest(".fx-re button"), o = t.closest(".fx-oc"), p = (r || o) && (r || o).closest("p"), k = p && keyOf(p), m = {}; if (!k) return;
    e.preventDefault(); e.stopPropagation(); if (r) { m["r" + k] = FS["r" + k] = (FS["r" + k] || 0) ^ (1 << +r.getAttribute("data-r")) }
    else { var W = ownOn(k), w = o.textContent, j = W.indexOf(w); if (j < 0) W.push(w); else W.splice(j, 1); if (W.length) FS["o" + k] = W.join("|"); else delete FS["o" + k]; m["o" + k] = W.length ? FS["o" + k] : null }
    save(); send(m); reAll(); ownAll() }, true);
  /* ---------- сочетания урока и род ---------- */
  var KC = ["#7357F6", "#E0457B", "#0B8FD0", "#E39A2D", "#2BA57A", "#B04FC4", "#3F6FD8", "#D2662B"];
  function rgba(h, a) { var n = parseInt(h.slice(1), 16); return "rgba(" + (n >> 16 & 255) + "," + (n >> 8 & 255) + "," + (n & 255) + "," + a + ")" }
  var io = null; try { io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add(e.target.classList.contains("fx-k") ? "fx-drawn" : "fx-seen"); io.unobserve(e.target) } }) }, { threshold: .35 }) } catch (e) { io = null }
  function reveal(el, cls) { if (el.__fxr) return; el.__fxr = 1; if (io) io.observe(el); else el.classList.add(cls) }
  function kAll() { Array.prototype.forEach.call(document.querySelectorAll(".fx-k[data-k]"), function (k) {
      var c = +k.getAttribute("data-c") || 0, col = KC[(c ? c - 1 : 0) % KC.length];
      if (!k.__fxc) { k.__fxc = 1; k.style.setProperty("--kc", col); k.style.setProperty("--kc2", rgba(col, .2)); k.style.setProperty("--kc3", rgba(col, .34)) }
      var gs = k.querySelectorAll(".gap"), full = gs.length > 0; Array.prototype.forEach.call(gs, function (g) { if (!(g.textContent || "").trim()) full = false });
      if (full && !k.classList.contains("fx-full")) { k.classList.add("fx-spark"); setTimeout(function () { k.classList.remove("fx-spark") }, 900) }
      k.classList.toggle("fx-full", full); reveal(k, "fx-drawn") });
    Array.prototype.forEach.call(document.querySelectorAll(".fx-3d"), function (w, i) { if (!w.classList.contains("fx-rise")) { w.classList.add("fx-rise"); var it = w.closest(".it"), n = it ? Array.prototype.indexOf.call(it.querySelectorAll(".fx-3d"), w) : 0; w.style.setProperty("--fx-d", (n * .09).toFixed(2) + "s") } reveal(w, "fx-seen") }) }
  function gAll() { Array.prototype.forEach.call(document.querySelectorAll(".ia-chip,.fx-g"), function (c) { var a = gender(c.textContent); if (a) { c.setAttribute("data-fxg", a); c.style.setProperty("--fxg", GC[a]) } }) }

  /* ---------- связная история в круге: предыдущая реплика / строка письма над текущей ---------- */
  function plain(p) { var c = p.cloneNode(true), bl = null; Array.prototype.forEach.call(c.querySelectorAll("br"), function (x) { x.replaceWith(" ") }); Array.prototype.forEach.call(c.querySelectorAll(".ia-pick"), function (k) { var o = k.querySelector(".ia-opt.on"); var v = o ? o.textContent.trim() : ""; if (/_{3,}/.test(c.textContent)) { bl = v.replace(/^[^\p{L}\d'’]+/u, ""); k.remove(); return } k.replaceWith(v ? "\u0001" + v + "\u0002" : "…") });
    Array.prototype.forEach.call(c.querySelectorAll(".n,.fx-prev,.fx-scn,.mh,.who,.fx-eye,.au,button"), function (x) { x.remove() });
    var ml = p.classList.contains("fx-mail"), asm = p.classList.contains("fx-step") && p.querySelector(".ia-build,.gap.l"), fix = "";
    if (asm) { var cs = asm.querySelectorAll(".ia-chip"), av = (cs.length ? Array.prototype.map.call(cs, function (x) { return x.textContent.trim() }).join(" ") : asm.textContent || "").replace(/\s+/g, " ").trim(); return av ? "\u0001" + av + "\u0002" : "" }
    Array.prototype.forEach.call(c.querySelectorAll(".gap"), function (g, k) { var v = ((p.querySelectorAll(".gap")[k] || {}).textContent || "").trim();
      if (ml && g.classList.contains("l")) { if (v) fix = v; g.remove(); return } g.replaceWith(v ? "\u0001" + v + "\u0002" : "…") });
    if (fix) return "\u0001" + fix + "\u0002";
    var tx = (c.textContent || "").replace(/\s+/g, " ").trim(); if (bl != null) { var N = tx.match(/_{3,}/g) || [], V = N.length > 1 ? bl.split(/\s*…\s*/) : [bl], i = 0; tx = tx.replace(/_{3,}/g, function () { var x = V.length === N.length ? V[i++] : ""; return x ? "\u0001" + x + "\u0002" : "…" }) } return tx }
  function esc(x) { return x.replace(/[&<>]/g, function (m) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;" }[m] }) }
  function scene(it) { var s = it.getAttribute("data-scene"); if (!s) return; var first = true;
    Array.prototype.forEach.call(it.children, function (p) { if (p.tagName !== "P" || !p.querySelector(":scope > .n")) return;
      var vis = p.offsetParent && getComputedStyle(p).display !== "none", c = p.querySelector(":scope > .fx-scn"), want = vis ? first : false; if (vis) first = false;
      if (!want) { if (c) c.remove(); return }
      if (!c) { c = document.createElement("span"); c.className = "fx-scn"; c.textContent = s; p.insertBefore(c, p.firstChild) } }) }
  function srcAll() { Array.prototype.forEach.call(document.querySelectorAll("p.fx-find"), function (p) { var s = p.querySelector(".fx-src"), o = p.querySelector(".ia-opt.on"); if (!s) return;
      if (s.__t == null) s.__t = s.textContent; var w = o ? o.textContent.replace(/^[^\p{L}\d]+/u, "").trim() : ""; if (s.__w === w) return; s.__w = w;
      var i = -1; if (w) { var m = new RegExp("(^|[^\\p{L}])(" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")(?![\\p{L}])", "u").exec(s.__t); if (m) i = m.index + m[1].length }
      if (i < 0) { s.textContent = s.__t; return }
      s.textContent = ""; s.appendChild(document.createTextNode(s.__t.slice(0, i))); var k = document.createElement("mark"); k.textContent = w; s.appendChild(k); s.appendChild(document.createTextNode(s.__t.slice(i + w.length))) }) }
  function prevAll() { srcAll();  Array.prototype.forEach.call(document.querySelectorAll(".it"), function (it) {
      var ps = Array.prototype.filter.call(it.children, function (x) { return x.matches && x.matches("p.fx-msg,p.fx-mail,p.fx-step") });
      scene(it);
      ps.forEach(function (p, k) { var g = p.querySelector(":scope > .fx-prev"); if (!k) { if (g) g.remove(); return }
        var pr = ps[k - 1], hid = !pr.offsetParent || getComputedStyle(pr).display === "none";
        if (!hid) { if (g) g.remove(); return }
        var who = pr.querySelector(".who"), txt = esc(plain(pr)).replace(/\u0001/g, "<i>").replace(/\u0002/g, "</i>");
        if (!txt) { if (g) g.remove(); return }
        var html = (who ? "<b>" + esc(who.textContent) + "</b>" : "↑ ") + txt;
        if (!g) { g = document.createElement("span"); g.className = "fx-prev"; var n = p.querySelector(":scope > .n"); p.insertBefore(g, n ? n.nextSibling : p.firstChild) }
        if (g.innerHTML !== html) g.innerHTML = html }) }) }
  var pvT = 0; function prevSoon() { clearTimeout(pvT); pvT = setTimeout(prevAll, 120) }
  ["click", "keyup", "input", "ia:change", "gm:recv"].forEach(function (ev) { document.addEventListener(ev, prevSoon, true) });
  setInterval(function () { if (!document.hidden && document.querySelector(".fx-msg,.fx-mail,.fx-step,.it[data-scene]")) prevAll() }, 900);
  /* ---------- клики ---------- */
  document.addEventListener("click", function (e) {
    var t = e.target; if (!t.closest) return;
    var eye = t.closest(".fx-eye"); if (eye) { e.preventDefault(); e.stopPropagation(); var p = itemOf(eye), k = keyOf(p.querySelector(".fx-f") || eye); if (!k) return;
      var hidden = !!p.querySelector(".fx-f.fx-h"); FS["e" + k] = hidden ? 1 : 2; save(); paintItem(p); var o = {}; o["e" + k] = FS["e" + k]; send(o); return }
    var f = t.closest(".fx-f.fx-h"); if (f) { e.preventDefault(); f.classList.add("fx-peek"); setTimeout(function () { f.classList.remove("fx-peek") }, 1500); return }
    var w = t.closest(".fx-3d"); if (w) { var k2 = keyOf(w); if (!k2) return; FS["f" + k2] = w.classList.contains("fx-flip") ? 0 : 1; save(); cardPaint(w); var o2 = {}; o2["f" + k2] = FS["f" + k2]; send(o2) }
  }, true);
  document.addEventListener("input", function (e) { if (e.target.closest && e.target.closest(".fx-k[data-k]")) kAll(); var w = e.target.closest && e.target.closest("p"); if (w && w.querySelector(".fx-3d")) { var k = keyOf(w.querySelector(".fx-3d")); delete FS["f" + k]; save(); cardPaint(w.querySelector(".fx-3d")) } });
  /* ---------- вместе (mn.js) ---------- */
  document.addEventListener("gm:recv", function (e) { var m = e.detail || {}; if (!m.fx || typeof m.fx !== "object") return;
    Object.keys(m.fx).forEach(function (k) { if (/^[efbsrgt][\d.]+:\d+$/.test(k) && (m.fx[k] === null || typeof m.fx[k] === "number") || /^v[\d.]+:\d+:\d\.\d$/.test(k) && (m.fx[k] === null || typeof m.fx[k] === "string" && m.fx[k].length <= 40) || /^o[\d.]+:\d+$/.test(k) && (m.fx[k] === null || typeof m.fx[k] === "string" && m.fx[k].length <= 1500)) { if (m.fx[k] === null) delete FS[k]; else FS[k] = m.fx[k] } });
    if (m.fx.all) { } save(); paintAll(); cardsAll(); pickAll(); reAll(); ownAll() });
  document.addEventListener("gm:link", function () { var o = {}; Object.keys(FS).forEach(function (k) { o[k] = FS[k] }); if (Object.keys(o).length) send(o) });
  /* ---------- запуск и слежение (круг сайта, слой interact.py) ---------- */
  var busy = false; function all() { if (busy) return; busy = true; try { paintAll(); cardsAll(); pickAll(); kAll(); gAll(); reAll(); ownAll(); prevSoon() } finally { busy = false } }
  var tm; try { new MutationObserver(function () { clearTimeout(tm); tm = setTimeout(all, 120) }).observe(document.body, { childList: true, subtree: true, characterData: true }) } catch (e) { }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", all); else all();
  document.addEventListener("ia:ready", all);
  (function lx(n) { if (window.siteLX && window.siteLX.ready && window.siteLX.ready()) return cardsAll(); if (n < 60) setTimeout(function () { lx(n + 1) }, 500) })(0);      // ключ загрузился — род на карточках
})();'''

BLOCK = "<!--fx-layer--><style>" + CSS + "</style><script>" + JS + "</script><!--/fx-layer-->"


OWN_T = {"ru": ("Какие слова оставляем в Корзинке?", "Слова в Корзинку", "Нажми на слова, которые хочешь выучить как следует: они лягут в Корзинку и в тренажёр. Нажмёшь ещё раз — слово уйдёт."),
         "uk": ("Які слова залишаємо в Кошику?", "Слова в Кошик", "Натисни на слова, які хочеш вивчити як слід: вони ляжуть у Кошик і в тренажер. Натиснеш ще раз — слово зникне.")}


def own_new(t):
    """1.12: пустые поля «⭐ ____» (до 28.12) → вопрос «Какие слова оставляем в Корзинке?»; слова-кнопки слой рисует сам из meta.json"""
    P = r'<p class="fx-own" data-tl="(\w+)"><span class="n">\d\.</span>⭐ <span class="gap[^"]*"[^>]*></span></p>\s*'
    m = re.search(f"(?:{P})+", t)
    if not m: return t
    lg = "uk" if re.search(r'<html[^>]*lang="uk', t) else "ru"; q, ti, ta = OWN_T[lg]
    a = t.rfind('<div class="ex', 0, m.start()); h = t[a:m.start()]; tl = re.search(r'data-tl="(\w+)"', m.group(0)).group(1)
    h = re.sub(r"<span>⭐</span>[^<]*</h2>", f"<span>🧺</span>{ti}</h2>", h)
    h = re.sub(r'(<p class="task">).*?(?=\s*(?:Совет|Порада):|</p>)', lambda z: z.group(1) + ta, h, count=1, flags=re.S)
    h = h.replace("так оно запомнится", "так слова запомнятся").replace("так воно запам’ятається", "так слова запам’ятаються")
    return t[:a] + h + f'<p class="fx-own" data-tl="{tl}"><span class="n">1.</span><b class="fx-oq">{q}</b></p>\n' + t[m.end():]


def inject(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"<!--fx-layer-->.*?<!--/fx-layer-->", "", t, flags=re.S)
    t = re.sub(r'\s*<span class="hint">\((?:урок|lesson|Lektion)\s*\d+\)</span>', "", t)      # «(урок 7)» у слова прошлого урока — цифр в тексте нет (22.12)
    t = re.sub(r'(<span class="fx-k"[^>]*?) data-w="[^"]*"', r"\1", t)                          # маршрут «1.3 · 1.9 · 2.1» больше не показывается
    t = own_new(t)
    i = t.rfind("</body>")
    t = t[:i] + BLOCK + t[i:] if i >= 0 else t + BLOCK
    open(path, "w", encoding="utf-8").write(t)


def leaks(b):
    """скрытое слово {…} уже видно в этом же пункте: в начале фразы, в варианте или в фразах карточки"""
    out = []
    for m in re.finditer(r"<p\b([^>]*\bdata-b=\"([^\"]*)\"[^>]*)>(.*?)</p>", b, re.S):
        h = re.search(r'data-h="([^"]*)"', m.group(1)); H = h.group(1).split("|") if h else []
        body = re.sub(r"<[^>]+>", " ", m.group(3)); o = re.search(r"\[([^\[\]]*/[^\[\]]*)\]", body); O = o.group(1).split("/") if o else []
        stem = body.replace(o.group(0), " ") if o else body
        for i, br in enumerate(m.group(2).split("|")):
            seen = " ".join([stem, O[i] if i < len(O) else "", H[i] if i < len(H) else "", re.sub(r"\{[^}]*\}", " ", br)]).lower()
            for w in re.findall(r"\{([^}]+)\}", br):
                if len(w.strip()) < 2 or " " in w.strip(): out.append(f"⚠ слово «{w}» ученик вписывает по первой букве: нужно одно слово от двух букв (вариант {i + 1})")
                r = w.lower(); r = r[:max(4, len(r) - 2)] if len(r) > 4 else r
                if re.search(r"(?<!\w)" + re.escape(r) + (r"\w*" if len(w) > 4 else r"(?!\w)"), seen): out.append(f"⚠ подсказан ответ «{w}» (вариант {i + 1})")
    return out


def steps_check(t, starter=False, num=""):
    """1.9 (data-steps): три карточки, в каждом варианте три вопроса с одним пропущенным словом: [(пункт, «✗»|«⚠», замечание)] — берёт и ex_lint.py. Правила — REGELN.md, раздел 8 (28.12.2026)."""
    out = []; W = lambda s: re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", s.lower()); cards = 0
    if num == "1.9" and re.search(r'class="n">\s*0\.', t): out.append(("0", "✗", "образец «0.» убери: в круге он выглядит сломанным пунктом (REGELN, раздел 8)"))
    for at, x in re.findall(r"<p\b([^>]*\bfx-say\b[^>]*)>(.*?)</p>", t, re.S):
        if re.search(r'class="[^"]*\bhl\b', at): continue
        n = re.search(r'class="n">\s*(\d+)', x); n = n.group(1) if n else "?"; A = lambda s: out.append((n, "✗", s)); B = lambda s: out.append((n, "⚠", s))
        body = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))); o = re.search(r"\[([^\[\]]*/[^\[\]]*)\]", body); O = [z.strip() for z in o.group(1).split("/")] if o else []
        stem = body.replace(o.group(0), " ") if o else body
        m = re.search(r'data-steps="([^"]*)"', at)
        if not m and num != "1.9" and "data-q=" not in at and not re.search(r"Слово про м", t): continue      # 3.13 «Три слова» — другое упражнение
        cards += 1
        if not m: A("карточка без data-steps: в каждом варианте нужны три вопроса с пропущенным словом (REGELN, раздел 8)"); continue
        V = html.unescape(m.group(1)).split("|")
        if len(V) != len(O): A(f"вариантов в data-steps {len(V)}, а кнопок {len(O)}")
        for i, v in enumerate(V):
            S = [z.strip() for z in v.split(";") if z.strip()]; w = f"вариант {i + 1}: "
            H = [re.match(r"^([^\w\s{]\S*)\s+([^\W\d_][\w-]*):\s+(.+)$", z) for z in S]; N = [h.group(2) if h else "" for h in H]; S = [h.group(3) if h else z for h, z in zip(H, S)]      # говорящий: «👩 Lea: …» (25.12)
            if not all(N): A(w + "не у каждого вопроса есть говорящий: «👩 Lea: 📺 Wie {oft} schaust du Krimis?» (REGELN, раздел 8)")
            elif len(set(N)) != 2: A(w + f"говорящих {len(set(N))}, нужно двое, по очереди")
            if len(S) != 3: A(w + f"вопросов {len(S)}, нужно 3")
            seen = W(stem + " " + (O[i] if i < len(O) else ""))
            for z in S:
                g = re.findall(r"\{([^}]+)\}", z); full = z.replace("{", "").replace("}", "")
                if not z.endswith("?"): A(w + f"«{full}» — не вопрос: внутри карточки только вопросы ученику"); seen += W(full); continue
                if len(g) != 1: A(w + f"в вопросе «{full}» пропусков {len(g)}, нужен один {{…}}"); seen += W(full); continue
                if len(g[0].strip()) < 2 or " " in g[0].strip(): B(w + f"слово «{g[0]}» ученик вписывает по первой букве: нужно одно слово от двух букв")
                k = W(g[0]); rest = W(re.sub(r"\{[^}]+\}", " ", z))
                if k and all(any(y == a or (len(a) > 4 and y.startswith(a[:max(4, len(a) - 2)])) for y in seen + rest) for a in k): A(w + f"слово «{g[0]}» уже видно раньше в этой карточке")
                if len(W(full)) > (7 if starter else 10): B(w + f"вопрос длинный ({len(W(full))} слов): «{full}»")
                seen += W(full)
    if cards and cards != 3: out.append(("–", "✗", f"карточек {cards}, нужно 3"))
    return out


def report(path):
    t = re.sub(r"<!--fx-layer-->.*?<!--/fx-layer-->", "", open(path, encoding="utf-8").read(), flags=re.S)
    on = "<!--fx-layer-->" in open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'<span class="num">([\d.]+)</span>(.*?)(?=<span class="num">|$)', t, re.S):
        b = m.group(2); k = []
        if 'class="fx-f"' in b: k.append(f"исчезающая опора ({b.count('class=\"fx-f\"')})")
        if 'class="fx-say' in b: k.append(f"карточки-ответы ({b.count('class=\"fx-say')})")
        if 'data-b="' in b: k.append(f"ветки ({b.count('data-b=')})")
        if 'data-scene="' in b: k.append("история")
        nr = re.findall(r'<p\b[^>]*\sdata-re="([^"]*)"', b)
        if nr:
            k.append(f"скажи иначе ({len(nr)})")
            for z in nr:
                for v in z.split("|"):
                    if ":" not in v or len(v.split(":", 1)[1].split()) < 3: k.append(f"⚠ data-re без образца: «{v[:40]}»")
        if 'class="fx-own' in b: k.append("свои слова")
        if 'class="fx-three' in b: k.append(f"тест по новой теме ({b.count('class=\"fx-three')})")
        if 'class="fx-aim' in b: k.append("цели урока")
        if 'class="fx-find' in b: k.append(f"находка в тексте ({b.count('class=\"fx-find')})")
        nq = len(re.findall(r'<p\b[^>]*\sdata-q="', b))
        if nq: k.append(f"вопросы ({nq})")
        if 'data-steps="' in b: k.append(f"вопросы с пропуском ({b.count('data-steps=')})")
        k += [f"{s} п. {n}: {z}" for n, s, z in steps_check(b, num=m.group(1))]
        k += leaks(b)
        if 'fx-card' in b: k.append(f"3D-карточки ({b.count('fx-card')})")
        if 'class="fx-k' in b: k.append(f"сочетания урока ({b.count('class=\"fx-k')})")
        if k: out.append(f"{m.group(1)}: " + ", ".join(k))
    print(path + ": " + ("; ".join(out) if out else "fx-разметки нет") + (" · слой стоит" if on else " · слоя нет"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--report":
        for p in a[1:]: report(p)
    else:
        for p in a: inject(p); print(p + ": fx-слой поставлен")
