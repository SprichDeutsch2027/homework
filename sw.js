/* Sprich Deutsch · service worker (05.12) — быстрые повторные заходы и работа без сети.
   Регистрирует site.js (на всех страницах, где он подключён). Область — вся папка сайта (/homework/).
   Стратегии:
   - страницы (переходы): сначала сеть — всегда свежая версия; без сети — сохранённая копия;
   - скрипты, стили, шрифты, картинки, данные JSON: сразу из кэша, а в фоне — свежая копия для следующего раза
     (stale-while-revalidate). Файлы с ?v= меняют адрес при обновлении, поэтому старое не залипает;
   - site.js (16.12) — сначала сеть с проверкой свежести: его адрес site.js?v=101 на страницах не меняется, а он сам грузит play.js?v=…;
   - запрос с cache: "no-cache" (список уроков и т. п.) — сначала сеть;
   - не трогаем: видеоурок (meet.*, mn.*, PeerJS), озвучку (запросы audio/Range), чужие сайты (Apps Script, счётчик, модели), POST.
   📲 Приложение (07.12, §64): при установке service worker сразу кладёт в отдельный кэш SHELL запасную страницу offline.html,
   манифест и значки; страница, которой нет ни в сети, ни в кэше, — offline.html (а не ошибка браузера).
   Главная хранится и как «./», и как «index.html» — приложение открывается со значка без сети, даже если ученик заходил по другому адресу.
   Сломалось — поднять VER (старый кэш удалится) или выложить sw.js с одним self.registration.unregister(). */
const VER = "sd-1";
const SHELL = "sd-shell-1";             // + push-state.json (site.js пишет, push читает)             // offline.html, манифест, значки — не вытесняются лимитом MAX
const SHELL_FILES = ["offline.html", "manifest.webmanifest", "img/app/icon-192.png?v=2", "img/app/icon-512.png?v=2", "img/app/maskable-512.png?v=2", "img/app/apple-touch-icon.png?v=2", "img/app/favicon-32.png?v=2", "img/app/logo-small.svg?v=1", "img/app/badge-96.png"];
const SKIP = /\/(meet\.(html|js|css)|mn\.(js|css)|lib\/peerjs\/|sw\.js$)/;
const MAX = 2500;                        // столько файлов держим, лишние (самые старые) удаляются
let puts = 0;

self.addEventListener("install", e => { self.skipWaiting();
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(SHELL_FILES.map(f => new URL(f, self.registration.scope).href))).catch(() => { })) });
self.addEventListener("activate", e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("sd-") && k !== VER && k !== SHELL) await caches.delete(k);
  await self.clients.claim();
})()));

async function trim(c) {
  if (++puts % 40) return;
  const ks = await c.keys(); for (let i = 0; i < ks.length - MAX; i++) await c.delete(ks[i]);
}
const okRes = r => r && r.status === 200 && r.type === "basic";

/* 14.12 (ночь): заслон от «вспышки старого дизайна» — тот же текст, что BOOT в tools/sd_boot.py (менять вместе!).
   Страницам с site.js, где его нет (новые тесты ДЗ навыка и т. п.), вставляем его сразу после <meta charset> / <head>. */
const BOOT = "<!--sd-boot--><style>html.sd-wait body{opacity:0!important}html.sd-wait.sd-wbg{background:#E4EEF6!important}@media print{html.sd-wait body{opacity:1!important}}</style><script>(function(R){R.classList.add(\"sd-wait\");if(!/[?&]embed=1\\b/.test(location.search))R.classList.add(\"sd-wbg\");var t=setTimeout(function(){R.classList.remove(\"sd-wait\",\"sd-wbg\")},2500);window.sdShow=function(){clearTimeout(t);R.classList.remove(\"sd-wait\",\"sd-wbg\")}})(document.documentElement)</script><!--/sd-boot-->";
async function boot(r) {
  try {
    if (!okRes(r) || !/text\/html/i.test(r.headers.get("content-type") || "")) return r;
    const t = await r.clone().text();
    if (t.includes("sd-boot") || !t.includes("site.js")) return r;
    const m = /<meta\s+charset=[^>]*>/i.exec(t.slice(0, 2048)) || /<head(\s[^>]*)?>/i.exec(t);
    if (!m) return r;
    const i = m.index + m[0].length, h = new Headers(r.headers); h.delete("content-length"); h.delete("content-encoding");
    return new Response(t.slice(0, i) + BOOT + t.slice(i), { status: r.status, statusText: r.statusText, headers: h });
  } catch (e) { return r }
}

async function netFirst(req) {
  const c = await caches.open(VER), nav = req.mode === "navigate";
  try {
    const r = await fetch(req);
    if (okRes(r)) c.put(req, r.clone()).then(() => trim(c)).catch(() => { });
    return nav ? boot(r) : r;
  } catch (e) {
    const hit = await c.match(req) || await c.match(req, { ignoreSearch: true });
    if (hit) return nav ? boot(hit) : hit;
    if (req.mode === "navigate") {
      const u = new URL(req.url), sc = self.registration.scope;
      if (u.href === sc || u.href === sc + "index.html") { const h = await c.match(sc) || await c.match(sc + "index.html"); if (h) return h }
      const off = await caches.match(new URL("offline.html", sc).href); if (off) return off;
    }
    throw e;
  }
}
async function swr(e) {
  const c = await caches.open(VER), req = e.request, hit = await c.match(req);
  const net = fetch(req).then(r => { if (okRes(r)) c.put(req, r.clone()).then(() => trim(c)).catch(() => { }); return r }).catch(() => null);
  if (hit) { e.waitUntil(net); return hit }
  const r = await net; if (r) return r;
  return Response.error();
}

self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const u = new URL(req.url), scope = new URL(self.registration.scope);
  if (u.origin !== scope.origin || !u.pathname.startsWith(scope.pathname)) return;
  if (SKIP.test(u.pathname) || req.headers.has("range") || req.destination === "audio" || req.destination === "video") return;
  if (req.mode === "navigate" || req.destination === "document" || req.destination === "iframe") return e.respondWith(netFirst(req));
  if (req.cache === "no-cache" || req.cache === "no-store" || req.cache === "reload") return e.respondWith(netFirst(req));
  /* 16.12 (вечер): site.js — сначала сеть (с проверкой свежести, без 10 минут кэша браузера). На всех страницах он подключён как site.js?v=101
     и номер не поднимается, а уже сам site.js грузит play.js?v=… — из кэша первый заход после правки запускал СТАРЫЙ play.js
     (преподаватель: «нашёл автоматический переход, хотя их сегодня отменили» — это был play.js до AUTO = false). Без сети — копия из кэша. */
  if (/\/site\.js$/.test(u.pathname)) return e.respondWith(netFirst(new Request(req, { cache: "no-cache" })));
  e.respondWith(swr(e));
});

/* 🔔 Напоминания (push, 07.12, HANDOFF §65): сервер (Code.gs v21) шлёт пустой push раз в день в час ученика; текст — отсюда,
   по push-state.json, который пишет site.js (язык, домашка, сколько слов Корзинки пора повторить). Нажатие — открыть нужную страницу. */
const pushPl = (n, one, few, many) => n % 10 === 1 && n % 100 !== 11 ? one : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? few : many;
const PUSH_TXT = {
  uk: { hw: t => ["Домашка чекає 📝", `Урок «${t}» — кілька хвилин, і готово.`], due: n => ["Пора повторити слова 🔁", `${n} ${pushPl(n, "слово", "слова", "слів")} ${pushPl(n, "ось-ось погасне", "ось-ось погаснуть", "ось-ось погаснуть")}. Запали їх за кілька хвилин.`],
        day: [["5 хвилин сьогодні? 🙂", "Тренажер чекає: кілька слів — і день не пропав."], ["Твої слова сумують 🧺", "Зазирни в тренажер — це на 5 хвилин."], ["Маленький крок сьогодні 🪜", "Одна тема в тренажері — і ти ближче до мети."]] },
  ru: { hw: t => ["Домашка ждёт 📝", `Урок «${t}» — несколько минут, и готово.`], due: n => ["Пора повторить слова 🔁", `${n} ${pushPl(n, "слово", "слова", "слов")} ${pushPl(n, "вот-вот погаснет", "вот-вот погаснут", "вот-вот погаснут")}. Зажги их за несколько минут.`],
        day: [["5 минут сегодня? 🙂", "Тренажёр ждёт: несколько слов — и день не прошёл зря."], ["Твои слова скучают 🧺", "Загляни в тренажёр — это на 5 минут."], ["Маленький шаг сегодня 🪜", "Одна тема в тренажёре — и ты ближе к цели."]] } };
self.addEventListener("push", e => e.waitUntil((async () => {
  const sc = self.registration.scope;
  let st = {}; try { const r = await caches.match(new URL("push-state.json", sc).href); if (r) st = await r.json() } catch (x) { }
  let d = null; try { d = e.data ? e.data.json() : null } catch (x) { }
  const T = PUSH_TXT[st.l1 === "ru" ? "ru" : "uk"];
  let m, url;
  if (d && d.title) { m = [d.title, d.body || ""]; url = d.url }
  else if (st.hw && st.hw.t) { m = T.hw(st.hw.t); url = st.hw.url }
  else if ((st.wd || []).some(x => x <= Date.now())) { m = T.due(st.wd.filter(x => x <= Date.now()).length); url = "sprint.html?go=due" + (st.g ? "&tl=" + st.g : "") }      // 24.12: Гроза + Кузня, считается в минуту напоминания
  else if (st.due > 0) { m = T.due(st.due); url = st.g ? "sprint.html?go=due&tl=" + st.g : "sprint.html" }
  else { m = T.day[Math.floor(Date.now() / 864e5) % T.day.length]; url = "sprint.html" }
  await self.registration.showNotification(m[0], { body: m[1], icon: new URL("img/app/icon-192.png", sc).href, badge: new URL("img/app/badge-96.png", sc).href,
    tag: "sd-daily", renotify: true, lang: st.l1 === "ru" ? "ru" : "uk", data: { url: new URL(url || "./", sc).href } });
})()));
self.addEventListener("notificationclick", e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || self.registration.scope;
  e.waitUntil((async () => {
    const ws = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
    for (const w of ws) if (w.url.startsWith(self.registration.scope) && "focus" in w) { try { await w.navigate(url) } catch (x) { } return w.focus() }
    return self.clients.openWindow(url);
  })());
});
