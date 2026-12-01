# Рисунки мелками (Wortreise)

Стиль: детский рисунок восковыми мелками (зернистый край, штриховка зигзагом, лица с точками-глазами и румянцем),
контур тёмно-коричневый #3a2a20. У каждой картинки своя бумага и 3–4 мелка из коробки `BOX` (kid.py) по смыслу слова,
главная деталь — самым ярким цветом. Букв в картинках нет (исключение — облачка «du» / «Sie»).

Сцены темы N — файл `tNNN.py` (словарь `SC` сцен и `KEYS` слово → сцена). Герои и постоянные персонажи — функции в t001.py
(rosa, amir, klaus, brandl, guenter, malik, clara, petra, lilli, hannah, tom, teen) — переносить в общий модуль, когда появятся в других темах.

    cd tools/art
    python3 render.py t001 out1            # все SVG → PNG 520 px + контактные листы out1/sheet_*.png (смотреть!)
    python3 render.py t001 out1 hallo,tag  # перерисовать выбранные сцены
    python3 export.py t001 out1 ../../words/img/T001   # → a_<slug>.webp 480 px (≈18 КБ)
    cd ../.. && python3 tools/build_words.py           # слова получают img (рисунок a_* имеет приоритет)

Нужны: rsvg-convert (librsvg2-bin), Pillow. out*/ не коммитить.

## Семья на диване (комментаторы тренажёра)
`family.py` — шесть персонажей (Даня, Ника, Ирина, Игорь, Людмила Ивановна, Виктор Петрович), ники на одежде (RU/UK — `FAMLANG`),
4 эмоции (joy, facepalm, wow, told) и сцена у телевизора. Экспорт в тренажёр:

    python3 export_family.py ../../words/img/fam     # → words/img/fam/{ru,uk}/<кто>[_<эмоция>|_head].webp, scene.webp

Для подписей нужен шрифт Caveat в ~/.fonts (ttf из words/fonts/*.woff2 через fontTools).
Каналы Lindenbrück и диван: `words/src/kanal/T###.txt`, `words/src/divan/T###.json` → `python3 tools/build_kanal.py`.

## Английский вариант
Тексты: `words/src_en/s*.txt` (тот же формат, что `words/src`, + NAME и уровень слова) → `python3 tools/build_en.py` → `words/data_en/`.
Каналы и диван: `words/src_en/{kanal,divan}` → `python3 tools/build_kanal.py en`. Реакции семьи — `words/data_en/family.json`.
Рисунки к словам берутся из немецкой темы (`img/T001/a_*.webp`) по таблице IMG в build_en.py.

## 3D-фигурки семьи (сейчас на сайте)
`tools/art3d/` — свой маленький 3D-рендер (ray marching, numba): фигурки из шаров, капсул и скруглённых блоков,
мягкие тени, пластилиновая фактура, ники на одежде — текстурой (шрифт Caveat). Нужны numpy, numba, Pillow.

    cd tools/art3d && python3 export3d.py ../../words/img/fam      # ≈ 6 мин на оба языка
Рисунки мелками семьи (tools/art/family.py) остаются в истории и могут быть возвращены export_family.py.
Короткие 3D-ролики эмоций (анимированный webp, 240 px): `cd tools/art3d && python3 anim3d.py ../../words/img/fam` (≈ 9 мин на оба языка);
они заменяют статичные <кто>_<эмоция>.webp. Анимация реплик на диване — CSS в words/app.css («фигурки оживают»).
Фирменные движения с предметами (`<кто>_act.webp`, главная страница): `cd tools/art3d && python3 act3d.py ../../words/img/fam`.
Жесты-подсказки («Крокодил»: член семьи показывает слово): `cd tools/art3d && python3 gestures.py ../../words/img/fam`
(≈ 25 мин) → `<lang>/g_<жест>.webp` и `words/data{,_en}/gesture.json` (слово → жест). Новые слова — добавить в MAP, новый жест — в G() и GEST.
Векторные копии рисунков (анимация «рисуется мелками» в сценке): `python3 export_svg.py t001 ../../words/img/T001` → `a_<slug>.svg` рядом с webp.
Для новой темы N — то же с `tNNN` после export.py.
Малыш (7-й член семьи) рисует за столом: `cd tools/art3d && python3 malysh3d.py ../../words/img/fam` → malysh_draw / malysh_joy / malysh_head.
Комната (вся семья у стола, Малыш рисует; петля 12 кадров): `cd tools/art3d && python3 room.py ../../words/img/fam` (≈ 14 мин)
→ `<lang>/room.webp`, `room_still.webp`, `words/data/room.json` (положение листа на столе).
Семейный вечер (сценарий по состояниям, без табличек, с котёнком и щенком): `cd tools/art3d && python3 evening.py ../../words/img/fam/ev`
(≈ 55 мин; можно перерисовать одно состояние: `… ev talk_igor`) → `ev/<состояние>.webp`, `words/data/evening.json` (головы для пузырей, лист, телевизор).

## Минимализм и локация темы (T001)
- `tools/art3d/gest_noplates.py` — жесты без табличек с никами → `words/img/fam/g/<жест>.webp`.
- `tools/art3d/loc1.py` — исходная локация темы 1 (Treffpunkt Nord): Роза, Амир, щенок и Малыш за столиком.
  Клипы `words/img/loc/T001/<state>.webp` (hello, draw, done, idle, cheer, talk_*, oops_*), разметка `words/data/loc/T001.json`
  (головы для пузырей, четырёхугольник стола, лист в руках). Список тем с локацией — `words/data/loc/index.json`.
- В приложении: старт темы — картинка + «Го!»; знакомство — рисунок + фигурка-жест (клик: слово, ещё клик: перевод);
  отработка — `runLoc`: Малыш рисует лист «к себе», поворачивает к нам, вопрос сверху, 3 версии от персонажей, примеры без перевода.

## Тема 2 (класс господина Йылмаза)
- Рисунки: `tools/art/t002.py` (68 сцен; флажки в пузырях вместо букв) → `python3 render.py t002 out2` → `export.py t002 out2 ../../words/img/T002` и `export_svg.py t002 ../../words/img/T002`.
- Локация: `tools/art3d/loc2.py ../../words/img/loc/T002` (класс: доска, карта, глобус; дверь и детский столик как в теме 1) — фон для живой сцены.
- Жесты темы: 21 новый жест в `gestures.py` (значки `icon2`), ролики для знакомства — `intro3d.gest_clips`.
- Подсказки и карта жестов: `python3 tools/hints_T002.py`.
- Живые персонажи (спрайты) общие для всех тем: `tools/art3d/cast3d.py sprites ../../words/img/loc/sp`; реплики — `tools/dlg_build.py`.

## Тема 4 (блошиный рынок: Лиза и Макс)
- Рисунки: `tools/art/t004.py` (63 сцены; Лиза — бордовый пиджак и хвост, Макс — зелёная парка и вязаная шапка; цифры, € и % в рисунках можно —
  это смысл темы) → `python3 render.py t004 out4` → `export.py t004 out4 ../../words/img/T004` и `export_svg.py t004 ../../words/img/T004`, `python3 tools/attach_img.py 4`.
- Локация: `tools/art3d/loc4.py ../../words/img/loc/T004` (прилавки в полосатых скатертях, лампа, часы, тарелки, копилка, гирлянда).
- Жесты: `tools/art3d/gest4.py` (25 новых: €, ct, %, «дорого», «дёшево», копилка, торг, весы, округление…) → `g/` без табличек и `intro4.py` → `i/`.
- Подсказки и карта жестов: `python3 tools/hints_T004.py`, английские — `python3 tools/hints_en_T004.py`.

## Тема 5 (кухня Беккеров: Яна, Том, Бен, Лилли)
- Рисунки: `tools/art/t005.py` (73 сцены; дни недели — полоска из 7 клеток, время — сектора циферблата; «morgen» — повтор темы 1, без рисунка).
- Локация: `tools/art3d/loc5.py` (кухня: стойка, часы на стене, холодильник с расписанием, календарь).
- Жесты: `tools/art3d/gest5.py` (35: дни wd0–wd6, часы c_*, календарь, опоздал/вовремя, перенос, летнее/зимнее время, пояса) → `g/` и `intro5.py` → `i/`.
- Подсказки: `python3 tools/hints_T005.py`, английские — `python3 tools/hints_en_T005.py`.

## Тема 6 (Meine Familie: Беккеры и родня)
- Рисунки: `tools/art/t006.py` (73 сцены + `tante` для английского «aunt»). Новые персонажи: бабушка Гизела (седой пучок, очки, сиреневое платье с шалью),
  Штефан (полицейская фуражка), кузен из Вены; тётя Лиза — из `t004`, Ханна — из `t001`, Беккеры — из `t005`. «Кто именно» — красная стрелка `mark` над человеком;
  портреты в рамках и пузырях — `head()` (как голова `person`, с плечами). → `python3 render.py t006 out6` → `export.py t006 out6 ../../words/img/T006` и `export_svg.py t006 ../../words/img/T006`, `python3 tools/attach_img.py 6`.
- Локация: `tools/art3d/loc6.py` (гостиная: диван, стена семейных фото, плакат Лилли с домиком-крышей, торшер).
- Жесты: `tools/art3d/gest6.py` (56: портреты родни, кольца, разбитое сердце, аист, гнездо, ёлка с роднёй…) → `g/` и `intro6.py` → `i/`; значки без 3D — `python3 gest6.py x icons`.
- Подсказки: `python3 tools/hints_T006.py`, английские — `python3 tools/hints_en_T006.py`.
