/* Sprich Deutsch · service worker (05.12) — быстрые повторные заходы и работа без сети.
   Регистрирует site.js (на всех страницах, где он подключён). Область — вся папка сайта (/homework/).
   Стратегии:
   - страницы (переходы): сначала сеть — всегда свежая версия; без сети — сохранённая копия;
   - скрипты, стили, шрифты, картинки, данные JSON: сразу из кэша, а в фоне — свежая копия для следующего раза
     (stale-while-revalidate). Файлы с ?v= меняют адрес при обновлении, поэтому старое не залипает;
   - запрос с cache: "no-cache" (список уроков и т. п.) — сначала сеть;
   - не трогаем: видеоурок (meet.*, mn.*, PeerJS), озвучку (запросы audio/Range), чужие сайты (Apps Script, счётчик, модели), POST.
   Сломалось — поднять VER (старый кэш удалится) или выложить sw.js с одним self.registration.unregister(). */
const VER = "sd-1";
const SKIP = /\/(meet\.(html|js|css)|mn\.(js|css)|lib\/peerjs\/|sw\.js$)/;
const MAX = 2500;                        // столько файлов держим, лишние (самые старые) удаляются
let puts = 0;

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("sd-") && k !== VER) await caches.delete(k);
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
    const hit = await c.match(req);
    if (hit) return hit;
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
