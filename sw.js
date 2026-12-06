/* Sprich Deutsch · service worker (05.12) — быстрые повторные заходы и работа без сети.
   Регистрирует site.js (на всех страницах, где он подключён). Область — вся папка сайта (/homework/).
   Стратегии:
   - страницы (переходы): сначала сеть — всегда свежая версия; без сети — сохранённая копия;
   - скрипты, стили, шрифты, картинки, данные JSON: сразу из кэша, а в фоне — свежая копия для следующего раза
     (stale-while-revalidate). Файлы с ?v= меняют адрес при обновлении, поэтому старое не залипает;
   - запрос с cache: "no-cache" (список уроков и т. п.) — сначала сеть;
   - не трогаем: видеоурок (meet.*, mn.*, PeerJS), озвучку (запросы audio/Range), чужие сайты (Apps Script, счётчик, модели), POST.
   📲 Приложение (07.12, §64): при установке service worker сразу кладёт в отдельный кэш SHELL запасную страницу offline.html,
   манифест и значки; страница, которой нет ни в сети, ни в кэше, — offline.html (а не ошибка браузера).
   Главная хранится и как «./», и как «index.html» — приложение открывается со значка без сети, даже если ученик заходил по другому адресу.
   Сломалось — поднять VER (старый кэш удалится) или выложить sw.js с одним self.registration.unregister(). */
const VER = "sd-1";
const SHELL = "sd-shell-1";             // offline.html, манифест, значки — не вытесняются лимитом MAX
const SHELL_FILES = ["offline.html", "manifest.webmanifest", "img/app/icon-192.png", "img/app/icon-512.png", "img/app/maskable-512.png", "img/app/apple-touch-icon.png", "img/app/favicon-32.png"];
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

async function netFirst(req) {
  const c = await caches.open(VER);
  try {
    const r = await fetch(req);
    if (okRes(r)) c.put(req, r.clone()).then(() => trim(c)).catch(() => { });
    return r;
  } catch (e) {
    const hit = await c.match(req) || await c.match(req, { ignoreSearch: true });
    if (hit) return hit;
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
  e.respondWith(swr(e));
});
