# Транскрипции (IPA) — Sprich-Stimme, шаг Г0

`de/pXX.json`, `en/pXX.json` — слово (как в словаре сайта, с регистром) → транскрипция; корзина `XX = trH(слово) % 256` (как `M.trH` в `morph.js`).

- `"ˈbaːnˌhoːf"` — из словаря; `"~ˈkʊndn̩ˌnʊmɐ"` — посчитано нашими правилами;
- `["moˈdɛʁn", "ˈmoːdɐn"]` — омограф: первое чтение — для значения из словаря сайта, дальше — другие.

Источники: немецкий — de.wiktionary.org (CC BY-SA) через kaikki.org, запасной — en.wiktionary.org;
английский (американское произношение) — CMUdict (© Carnegie Mellon University, BSD, см. `en/CMUdict-LICENSE.txt`) и en.wiktionary.org (CC BY-SA).
Сборка — `tools/ipa_ex.py` → `tools/ipa_build.py`; замеры — `tools/ipa_test.py` (отчёт `tools/ipa_report.txt`).
