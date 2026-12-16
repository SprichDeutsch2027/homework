#!/usr/bin/env node
/* Sprich Signal — свой сервер «знакомства» для Sprich Meet (04.12.2026).
   Браузеры преподавателя и ученика через него находят друг друга; видео и звук идут напрямую между браузерами, не через сервер.
   Говорит на протоколе PeerJS 1.x (как 0.peerjs.com), поэтому сайту хватает своей библиотеки PeerJS — меняется только адрес.
   Без чужих пакетов: только Node.js (18+). WebSocket — свой (RFC 6455, только то, что нужно).

   Запуск:  node server.js            — настройки из config.json рядом (см. config.example.json)
            node server.js --test     — без туннеля и без публикации адреса (для проверки)
   Что делает:
     • http://127.0.0.1:<port>/            — {name, v, peers, url} (живой ли сервер)
     • GET  /<key>/id                       — случайный id (PeerJS спрашивает, если id не задан)
     • WS   /peerjs?key=&id=&token=         — очередь сообщений OFFER / ANSWER / CANDIDATE / LEAVE / EXPIRE / HEARTBEAT
     • туннель Cloudflare (cloudflared, без учётной записи) → постоянно меняющийся адрес https://….trycloudflare.com
       публикуется в Code.gs (type: "meetsrv"), сайт берёт его вместе с комнатой. Адрес проверяется раз в 5 минут; умер — новый туннель. */
"use strict";
const http = require("node:http");
const crypto = require("node:crypto");
const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");

const V = 3;                                     // 3 — 16.12: несколько соединений на номер, «OPEN» при замене
const DIR = __dirname;
const TEST = process.argv.includes("--test");
const CFG = Object.assign({
  port: 9000,
  host: "127.0.0.1",
  key: "peerjs",                                  // ключ PeerJS (клиент по умолчанию шлёт «peerjs»)
  idPrefix: "sprichdeutsch-meet-",                // чужие id не принимаем: сервер только для Sprich Meet
  origins: ["https://sprichdeutsch2027.github.io", "http://localhost:8123"],
  maxPeers: 200,
  aliveMs: 90000,                                 // нет HEARTBEAT 90 с — клиент считается ушедшим
  expireMs: 5000,                                 // сообщение для того, кого нет, ждёт 5 с, потом EXPIRE отправителю
  maxMsg: 256 * 1024,
  tunnel: "quick",                                // "quick" — туннель cloudflared; "none" — без туннеля; "https://…" — свой постоянный адрес
  cloudflared: "",                                // путь к cloudflared (пусто — рядом с server.js или в PATH)
  endpoint: "",                                   // адрес Code.gs (…/exec)
  token: "",                                      // TOKEN Code.gs
  publishKey: "",                                 // MEET_SRV_KEY — тот же, что в свойствах скрипта Code.gs
  publishEveryMs: 5 * 60000,
}, readJson(path.join(DIR, "config.json")) || {});
if (TEST) { CFG.tunnel = "none"; CFG.endpoint = ""; if (!CFG.origins.includes("http://localhost:8123")) CFG.origins = CFG.origins.concat("http://localhost:8123"); }   // проверка: сайт с диска
const ENV_PORT = +process.env.SIGNAL_PORT; if (ENV_PORT) CFG.port = ENV_PORT;

function readJson(f) { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { return null; } }
function log(...a) { console.log(new Date().toISOString().replace("T", " ").slice(0, 19), ...a); }

/* ===================== WebSocket (RFC 6455, сервер) ===================== */
const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
class WS {
  constructor(sock) {
    this.sock = sock; this.buf = Buffer.alloc(0); this.frag = null; this.open = true; this.h = {};
    sock.setNoDelay(true);
    sock.on("data", d => this._data(d));
    sock.on("close", () => this._closed());
    sock.on("error", () => this._closed());
  }
  on(ev, fn) { this.h[ev] = fn; return this; }
  _emit(ev, x) { const f = this.h[ev]; if (f) try { f(x); } catch (e) { log("ошибка обработчика", ev, e && e.message); } }
  _data(d) {
    this.buf = this.buf.length ? Buffer.concat([this.buf, d]) : d;
    for (;;) {
      const b = this.buf; if (b.length < 2) return;
      const fin = b[0] & 0x80, op = b[0] & 0x0f, masked = b[1] & 0x80; let len = b[1] & 0x7f, o = 2;
      if (!masked) return this.close(1002);                      // клиент обязан маскировать
      if (len === 126) { if (b.length < 4) return; len = b.readUInt16BE(2); o = 4; }
      else if (len === 127) { if (b.length < 10) return; const hi = b.readUInt32BE(2); if (hi) return this.close(1009); len = b.readUInt32BE(6); o = 10; }
      if (len > CFG.maxMsg) return this.close(1009);
      if (b.length < o + 4 + len) return;
      const mask = b.subarray(o, o + 4), p = Buffer.from(b.subarray(o + 4, o + 4 + len));
      for (let i = 0; i < p.length; i++) p[i] ^= mask[i & 3];
      this.buf = b.subarray(o + 4 + len);
      if (op === 0x8) { this.close(1000); return; }
      if (op === 0x9) { this._send(0xA, p); continue; }        // ping → pong
      if (op === 0xA) continue;
      if (op === 0x1 || op === 0x2) { if (this.frag) return this.close(1002); if (fin) this._emit("message", p.toString("utf8")); else this.frag = [p]; continue; }
      if (op === 0x0) { if (!this.frag) return this.close(1002); this.frag.push(p);
        if (this.frag.reduce((s, x) => s + x.length, 0) > CFG.maxMsg) return this.close(1009);
        if (fin) { const m = Buffer.concat(this.frag).toString("utf8"); this.frag = null; this._emit("message", m); } continue; }
      return this.close(1002);
    }
  }
  _send(op, data) {
    if (!this.open || this.sock.destroyed) return;
    const n = data.length; let head;
    if (n < 126) head = Buffer.from([0x80 | op, n]);
    else if (n < 65536) { head = Buffer.alloc(4); head[0] = 0x80 | op; head[1] = 126; head.writeUInt16BE(n, 2); }
    else { head = Buffer.alloc(10); head[0] = 0x80 | op; head[1] = 127; head.writeUInt32BE(0, 2); head.writeUInt32BE(n, 6); }
    try { this.sock.write(Buffer.concat([head, data])); } catch (e) { this._closed(); }
  }
  send(s) { this._send(0x1, Buffer.from(String(s), "utf8")); }
  close(code) {
    if (!this.open) return;
    const p = Buffer.alloc(2); p.writeUInt16BE(code || 1000, 0); this._send(0x8, p);
    this.open = false; try { this.sock.end(); } catch (e) { } setTimeout(() => { try { this.sock.destroy(); } catch (e) { } }, 1000).unref();
    this._closed();
  }
  _closed() { if (this.dead) return; this.dead = true; this.open = false; this._emit("close"); }
}
function upgrade(req, sock) {
  const k = req.headers["sec-websocket-key"];
  if (!k || String(req.headers.upgrade || "").toLowerCase() !== "websocket") { sock.destroy(); return null; }
  const acc = crypto.createHash("sha1").update(k + GUID).digest("base64");
  sock.write("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + acc + "\r\n\r\n");
  return new WS(sock);
}

/* ===================== PeerJS: клиенты и сообщения ===================== */
const clients = new Map();                       // id → {id, token, wss: Set открытых соединений, ping}
/* 16.12: у одного номера может быть несколько соединений сразу — после смены сети браузер переподключается, а старое соединение
   ещё не закрылось (или новая попытка пришла позже другой). Раньше сервер помнил одно — и не всегда то, что осталось у браузера:
   тот мог слать, но ничего не получал. Теперь сообщения идут во все живые соединения номера; номер забывается, когда закрылось последнее. */
const queues = new Map();                        // id получателя → {read: время, list: [сообщения]}
const stat = { conn: 0, msg: 0, since: Date.now() };

function deliver(m) {                            // как TransmissionHandler PeerJS
  const dst = clients.get(m.dst);
  if (dst) {
    const live = [...dst.wss].filter(w => w.open);
    if (live.length) { const s = JSON.stringify(m); live.forEach(w => { try { w.send(s); } catch (e) { } }); stat.msg++; return; }
    clients.delete(m.dst);                       // получатель «мёртв» — сообщим отправителю
    if (m.src) deliver({ type: "LEAVE", src: m.dst, dst: m.src });
    return;
  }
  if (m.type !== "LEAVE" && m.type !== "EXPIRE" && m.dst) {
    let q = queues.get(m.dst); if (!q) { q = { read: Date.now(), list: [] }; queues.set(m.dst, q); }
    if (q.list.length < 200) q.list.push(m);
  } else if (m.type === "LEAVE" && !m.dst) clients.delete(m.src);
}
function onSocket(req, sock) {
  const u = new URL(req.url, "http://x"), q = u.searchParams;
  const origin = req.headers.origin || "";
  if (origin && CFG.origins.length && !CFG.origins.includes(origin)) { sock.end("HTTP/1.1 403 Forbidden\r\n\r\n"); log("чужой сайт:", origin); return; }
  const ws = upgrade(req, sock); if (!ws) return;
  const fail = msg => { ws.send(JSON.stringify({ type: "ERROR", payload: { msg } })); ws.close(1000); };
  const id = q.get("id"), token = q.get("token"), key = q.get("key");
  if (!id || !token || !key) return fail("No id, token, or key supplied to websocket server");
  if (key !== CFG.key) return fail("Invalid key provided");
  if (CFG.idPrefix && !id.startsWith(CFG.idPrefix)) return fail("Invalid id");
  if (id.length > 80 || token.length > 80) return fail("Invalid id");
  let c = clients.get(id);
  if (c) {
    if (c.token !== token) { ws.send(JSON.stringify({ type: "ID-TAKEN", payload: { msg: "ID is taken" } })); ws.close(1000); return; }
    ws.send(JSON.stringify({ type: "OPEN" }));                       // 16.12: тот же номер с новым соединением (сменилась сеть) — тоже «открыто», иначе PeerJS ждёт вечно
  } else {
    if (clients.size >= CFG.maxPeers) return fail("Server has reached its concurrent user limit");
    c = { id, token, wss: new Set(), ping: Date.now() }; clients.set(id, c);
    ws.send(JSON.stringify({ type: "OPEN" }));
  }
  c.wss.add(ws); c.ping = Date.now(); stat.conn++;
  ws.on("close", () => { c.wss.delete(ws); if (!c.wss.size && clients.get(id) === c) clients.delete(id); });
  ws.on("message", s => {
    let m; try { m = JSON.parse(s); } catch (e) { return; }
    if (!m || typeof m !== "object") return;
    const type = m.type;
    if (type === "HEARTBEAT") { c.ping = Date.now(); return; }
    if (!["OFFER", "ANSWER", "CANDIDATE", "LEAVE", "EXPIRE"].includes(type)) return;
    deliver({ type, src: id, dst: typeof m.dst === "string" ? m.dst : undefined, payload: m.payload });
  });
  const qd = queues.get(id);                     // что пришло, пока его не было
  if (qd) { queues.delete(id); qd.list.forEach(m => deliver(m)); }
}
setInterval(() => {                              // ушедшие без закрытия сокета
  const now = Date.now();
  for (const [id, c] of clients) if (now - c.ping > CFG.aliveMs) { c.wss.forEach(w => { try { w.close(1000); } catch (e) { } }); clients.delete(id); queues.delete(id); }
}, 3000).unref();
setInterval(() => {                              // неотвеченные сообщения → EXPIRE отправителю
  const now = Date.now();
  for (const [dst, q] of queues) {
    if (now - q.read < CFG.expireMs) continue;
    const seen = new Set();
    q.list.forEach(m => { const k = m.src + "_" + m.dst; if (!seen.has(k)) { seen.add(k); deliver({ type: "EXPIRE", src: m.dst, dst: m.src }); } });
    queues.delete(dst);
  }
}, 1000).unref();

/* ===================== HTTP ===================== */
let PUBLIC = CFG.tunnel && /^https:\/\//.test(CFG.tunnel) ? CFG.tunnel.replace(/\/+$/, "") : "";
const server = http.createServer((req, res) => {
  const origin = req.headers.origin || "";
  const h = { "Access-Control-Allow-Origin": origin && CFG.origins.includes(origin) ? origin : (CFG.origins[0] || "*"), "Vary": "Origin", "Cache-Control": "no-store" };
  if (req.method === "OPTIONS") { res.writeHead(204, Object.assign(h, { "Access-Control-Allow-Methods": "GET", "Access-Control-Max-Age": "86400" })); return res.end(); }
  const p = new URL(req.url, "http://x").pathname;
  if (p === "/" || p === "/health") {
    res.writeHead(200, Object.assign(h, { "Content-Type": "application/json" }));
    return res.end(JSON.stringify({ name: "Sprich Signal", v: V, peers: clients.size, up: Math.round((Date.now() - stat.since) / 1000), url: PUBLIC || null }));
  }
  if (p === "/" + CFG.key + "/id") { res.writeHead(200, Object.assign(h, { "Content-Type": "text/html" })); return res.end(CFG.idPrefix + "x-" + crypto.randomUUID()); }
  if (p === "/" + CFG.key + "/peers") { res.writeHead(401, h); return res.end("Unauthorized"); }
  res.writeHead(404, h); res.end("Not found");
});
server.on("upgrade", (req, sock) => {
  sock.on("error", () => { });
  const p = new URL(req.url, "http://x").pathname;
  if (p !== "/peerjs") { sock.end("HTTP/1.1 404 Not Found\r\n\r\n"); return; }
  onSocket(req, sock);
});
server.on("error", e => { log("сервер не запустился:", e.message); process.exit(1); });
server.listen(CFG.port, CFG.host, () => {
  log(`Sprich Signal v${V}: http://${CFG.host}:${CFG.port}${TEST ? " (проверка)" : ""}`);
  if (CFG.tunnel === "quick") tunnel(); else if (PUBLIC) publish(PUBLIC);
});

/* ===================== туннель cloudflared и публикация адреса ===================== */
let cf = null, cfTry = 0, checkFails = 0;
function cfBin() {
  if (CFG.cloudflared) return CFG.cloudflared;
  const local = path.join(DIR, "bin", process.platform === "win32" ? "cloudflared.exe" : "cloudflared");
  return fs.existsSync(local) ? local : "cloudflared";
}
function tunnel() {
  if (cf) return;
  const bin = cfBin();
  log("туннель: запускаю", bin);
  PUBLIC = ""; checkFails = 0;
  const p = cf = spawn(bin, ["tunnel", "--no-autoupdate", "--url", `http://${CFG.host}:${CFG.port}`], { stdio: ["ignore", "pipe", "pipe"] });
  const scan = d => {
    const m = String(d).match(/https:\/\/[a-z0-9-]+\.trycloudflare\.com/);
    if (m && m[0] !== PUBLIC) { PUBLIC = m[0]; cfTry = 0; log("туннель:", PUBLIC); setTimeout(() => publish(PUBLIC), 4000); }   // DNS нового адреса появляется не сразу
  };
  p.stdout.on("data", scan); p.stderr.on("data", scan);
  p.on("error", e => log("туннель: не удалось запустить cloudflared —", e.message));
  p.on("exit", code => {
    if (cf !== p) return; cf = null; PUBLIC = "";
    const wait = Math.min(60000, 3000 * 2 ** Math.min(cfTry++, 5));
    log(`туннель закрылся (${code}), новый через ${wait / 1000} с`);
    setTimeout(tunnel, wait);
  });
}
async function publish(url) {
  if (!CFG.endpoint || !CFG.publishKey) { if (url) log("адрес не публикуется: в config.json нет endpoint / publishKey"); return false; }
  try {
    const r = await fetch(CFG.endpoint, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, redirect: "follow",
      body: JSON.stringify({ token: CFG.token, type: "meetsrv", key: CFG.publishKey, url: url || "" }), signal: AbortSignal.timeout(45000) });
    const t = await r.text(); let j = null; try { j = JSON.parse(t); } catch (e) { }
    if (j && j.ok) { if (url) log("адрес опубликован"); return true; }
    log("публикация не принята:", t.slice(0, 200)); return false;
  } catch (e) { log("публикация не удалась:", e.message); if (url && url === PUBLIC && !stopping) setTimeout(() => { if (url === PUBLIC) publish(url) }, 60000).unref(); return false; }   // Google ответил медленно — повтор через минуту, а не через 5
}
async function selfCheck() {                     // адрес отвечает снаружи? нет дважды — новый туннель
  if (CFG.tunnel === "none" || !PUBLIC) return;
  try {
    const r = await fetch(PUBLIC + "/health", { signal: AbortSignal.timeout(15000) });
    const j = await r.json(); if (j && j.name === "Sprich Signal") { checkFails = 0; publish(PUBLIC); return; }
    throw new Error("не тот ответ");
  } catch (e) {
    checkFails++; log(`проверка адреса не прошла (${checkFails}):`, e.message);
    if (checkFails >= 2 && CFG.tunnel === "quick" && cf) { log("перезапускаю туннель"); try { cf.kill(); } catch (x) { } }
    else setTimeout(selfCheck, 30000).unref();   // не ждём 5 минут — перепроверим через 30 с
  }
}
if (!TEST) {
  setInterval(selfCheck, CFG.publishEveryMs).unref();
  let tick = Date.now();                         // Mac проснулся (часы прыгнули) — проверить адрес через 15 с, а не через 5 минут
  setInterval(() => { const now = Date.now(); if (now - tick > 60000) { log("компьютер проснулся"); setTimeout(selfCheck, 15000).unref(); } tick = now; }, 10000).unref();
}

let stopping = false;
async function stop(sig) {
  if (stopping) return; stopping = true; log("остановка:", sig);
  const c = cf; cf = null; if (c) try { c.kill(); } catch (e) { }
  if (!TEST) await publish("");                  // сайт сразу перестанет звать на выключенный сервер
  process.exit(0);
}
process.on("SIGINT", () => stop("SIGINT"));
process.on("SIGTERM", () => stop("SIGTERM"));
module.exports = { server, clients, CFG };
