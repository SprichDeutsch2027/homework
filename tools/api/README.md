# Свой языковой сервер для сайта (Cloudflare Worker)

**Работает с 02.12.2026:** `https://sprich-api.crwtg8whw4.workers.dev/` (аккаунт Cloudflare владельца сайта, воркер `sprich-api`,
KV `SXCACHE`, Workers AI `AI`, секрет `FLAG_KEY`). Адрес вписан в `site.js` (`SX_API`). Ключ `FLAG_KEY` в репозиторий не кладём —
он есть у владельца сайта; забыли — задать новый в Settings → Variables and Secrets.

Как это работает на сайте: выделил предложение → «Структура». Если готового разбора нет, сразу виден разбор по правилам
(с пометкой «⏳ уточняю…»), а через 10–25 с его заменяет ответ сервера. Ответ кэшируется в KV навсегда — второй раз приходит мгновенно
и бесплатно. Кнопка «⚑ Тут помилка» складывает жалобы в KV; посмотреть — `GET https://sprich-api.crwtg8whw4.workers.dev/?flags=<FLAG_KEY>`.

Модель по умолчанию — `@cf/mistralai/mistral-small-3.1-24b-instruct` (12–25 с), вторая попытка — `@cf/openai/gpt-oss-120b` (35 с, точнее).
Сравнение 02.12 на трёх предложениях: Llama 3.1 8B снята с каталога; Llama 3.3 70B — путает роли и украинский; Gemma 4 и Qwen 3.8 —
пустой ответ; Llama 4 Scout — битый JSON; Mistral Small 3.1 и gpt-oss-120b — годятся. Сервер сам чинит мелочи (точка в конце,
уровень «A1–C1» → убрать, темы грамматики только из списка, битые упражнения выбрасывает).
Проверить другую модель, не трогая кэш: `POST {"type":"sx","s":"…","tl":"de","key":"<FLAG_KEY>","model":"@cf/…"}`.
Бесплатно: 10 000 «нейронов» в сутки ≈ 80–100 новых разборов; дальше Workers AI отвечает ошибкой, и сайт остаётся с разбором по правилам.

Обновить код: Workers & Pages → sprich-api → Edit code → заменить всё содержимое `worker.js` → Deploy.

Нужен для предложений, которых нет в готовых разборах (`words/data/sx`): чужие тексты в «Чтиве», новые страницы до разбора.
Без него сайт тоже работает — разбирает такие предложения по правилам, перевод даёт встроенный переводчик Chrome.

## Как включали (если понадобится заново, ≈10 минут, бесплатно)

1. Зарегистрироваться на https://dash.cloudflare.com (бесплатный план).
2. Workers & Pages → Create → Worker → имя `sprich-api` → Deploy. Потом «Edit code», вставить весь `worker.js`, Deploy.
3. Хранилище кэша: Storage & Databases → KV → Create namespace `SXCACHE`. В настройках воркера: Settings → Bindings → Add → KV namespace,
   имя переменной `SXCACHE`, выбрать `SXCACHE`.
4. Модель — одно из двух:
   - бесплатно: Settings → Bindings → Add → Workers AI, имя переменной `AI` (модель — см. выше; можно задать переменную `CF_MODEL`, несколько через запятую);
   - лучше для украинского: Settings → Variables and Secrets → Add → Secret `ANTHROPIC_API_KEY` (ключ с https://console.anthropic.com).
     Модель — `CLAUDE_MODEL` (по умолчанию `claude-haiku-5-5`, доли цента за предложение).
5. Необязательно: переменная `DAILY_LIMIT` (новых разборов в сутки на один адрес, по умолчанию 200), `ALLOW_ORIGIN` (по умолчанию `https://sprichdeutsch2027.github.io`).
6. Адрес воркера (`https://sprich-api.<ник>.workers.dev`) вписать в `site.js`: `const SX_API = "https://…";` и выложить сайт.

Проверка: `curl -X POST https://sprich-api.<ник>.workers.dev -d '{"type":"sx","s":"Ich fange morgen an.","tl":"de"}'`.

Формат ответа — как в `tools/sx/INSTRUCTIONS.md`; сервер проверяет, что блоки складываются в предложение и что ru/uk не перепутаны, иначе спрашивает модель ещё раз.
