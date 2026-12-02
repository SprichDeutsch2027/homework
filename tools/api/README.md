# Свой языковой сервер для сайта (Cloudflare Worker)

Нужен для предложений, которых нет в готовых разборах (`words/data/sx`): чужие тексты в «Чтиве», новые страницы до разбора.
Без него сайт тоже работает — разбирает такие предложения по правилам, перевод даёт встроенный переводчик Chrome.

## Включить (≈10 минут, бесплатно)

1. Зарегистрироваться на https://dash.cloudflare.com (бесплатный план).
2. Workers & Pages → Create → Worker → имя `sprich-api` → Deploy. Потом «Edit code», вставить весь `worker.js`, Deploy.
3. Хранилище кэша: Storage & Databases → KV → Create namespace `SXCACHE`. В настройках воркера: Settings → Bindings → Add → KV namespace,
   имя переменной `SXCACHE`, выбрать `SXCACHE`.
4. Модель — одно из двух:
   - бесплатно: Settings → Bindings → Add → Workers AI, имя переменной `AI` (по умолчанию Llama 3.1 8B; можно задать переменную `CF_MODEL`);
   - лучше для украинского: Settings → Variables and Secrets → Add → Secret `ANTHROPIC_API_KEY` (ключ с https://console.anthropic.com).
     Модель — `CLAUDE_MODEL` (по умолчанию `claude-haiku-5-5`, доли цента за предложение).
5. Необязательно: переменная `DAILY_LIMIT` (новых разборов в сутки на один адрес, по умолчанию 200), `ALLOW_ORIGIN` (по умолчанию `https://sprichdeutsch2027.github.io`).
6. Адрес воркера (`https://sprich-api.<ник>.workers.dev`) вписать в `site.js`: `const SX_API = "https://…";` и выложить сайт.

Проверка: `curl -X POST https://sprich-api.<ник>.workers.dev -d '{"type":"sx","s":"Ich fange morgen an.","tl":"de"}'`.

Формат ответа — как в `tools/sx/INSTRUCTIONS.md`; сервер проверяет, что блоки складываются в предложение и что ru/uk не перепутаны, иначе спрашивает модель ещё раз.
