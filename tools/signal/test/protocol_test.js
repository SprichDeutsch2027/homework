// Проверка протокола: наш сервер и эталонный PeerJS-сервер (npm «peer») должны отвечать одинаково.
// node test/protocol_test.js <порт нашего> [<порт эталона>]
"use strict";
const ports = process.argv.slice(2).map(Number);
const P = "sprichdeutsch-meet-";
const sleep = ms => new Promise(r => setTimeout(r, ms));

function client(port, id, token, key = "peerjs") {
  const ws = new WebSocket(`ws://127.0.0.1:${port}/peerjs?key=${key}&id=${encodeURIComponent(id)}&token=${token}&version=1.5.5`);
  const got = [];
  ws.onmessage = e => got.push(JSON.parse(e.data));
  const ready = new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
  return { ws, got, ready, send: m => ws.send(JSON.stringify(m)), wait: async (f, ms = 8000) => {
    const t = Date.now(); while (Date.now() - t < ms) { const m = got.find(f); if (m) return m; await sleep(50); } return null; } };
}

async function run(port) {
  const res = [];
  const ok = (name, v) => res.push([name, !!v]);
  const tag = Math.random().toString(36).slice(2, 7);
  const A = client(port, P + tag + "-a", "ta"); await A.ready;
  ok("OPEN", await A.wait(m => m.type === "OPEN"));
  const A2 = client(port, P + tag + "-a", "other"); await A2.ready;
  ok("ID-TAKEN", await A2.wait(m => m.type === "ID-TAKEN"));
  const K = client(port, P + tag + "-k", "tk", "wrong"); await K.ready.catch(() => { });
  const e = await K.wait(m => m.type === "ERROR"); ok("bad key → ERROR", e && /Invalid key/.test(e.payload.msg));
  // очередь: B подключается после того, как ему отправили
  A.send({ type: "OFFER", dst: P + tag + "-b", payload: { sdp: { type: "offer", sdp: "v=0 x" }, connectionId: "mc_1", type: "media" } });
  await sleep(1000);
  const B = client(port, P + tag + "-b", "tb"); await B.ready;
  const off = await B.wait(m => m.type === "OFFER");
  ok("очередь OFFER", off && off.src === P + tag + "-a" && off.payload.sdp.sdp === "v=0 x" && off.payload.connectionId === "mc_1");
  B.send({ type: "ANSWER", dst: P + tag + "-a", payload: { sdp: { type: "answer", sdp: "v=0 y" } } });
  const ans = await A.wait(m => m.type === "ANSWER"); ok("ANSWER напрямую", ans && ans.src === P + tag + "-b" && ans.payload.sdp.sdp === "v=0 y");
  const big = "c".repeat(70000);
  A.send({ type: "CANDIDATE", dst: P + tag + "-b", payload: { candidate: { candidate: big } } });
  const cand = await B.wait(m => m.type === "CANDIDATE"); ok("CANDIDATE 70 КБ", cand && cand.payload.candidate.candidate.length === 70000);
  A.send({ type: "HEARTBEAT" });
  // никого нет → EXPIRE
  A.send({ type: "OFFER", dst: P + tag + "-nobody", payload: {} });
  const ex = await A.wait(m => m.type === "EXPIRE", 9000); ok("EXPIRE через ~5 с", ex && ex.src === P + tag + "-nobody");
  // LEAVE
  B.send({ type: "LEAVE", dst: P + tag + "-a" }); const lv = await A.wait(m => m.type === "LEAVE"); ok("LEAVE", lv && lv.src === P + tag + "-b");
  // id после закрытия освобождается
  A.ws.close(); await sleep(500);
  const A3 = client(port, P + tag + "-a", "new"); await A3.ready; ok("id свободен после закрытия", await A3.wait(m => m.type === "OPEN"));
  const r = await fetch(`http://127.0.0.1:${port}/peerjs/id`); ok("GET /peerjs/id", r.ok && (await r.text()).length > 5);
  [A2, B, A3, K].forEach(c => { try { c.ws.close(); } catch (e) { } });
  return res;
}

(async () => {
  const all = [];
  for (const port of ports) all.push(await run(port));
  const names = all[0].map(x => x[0]);
  let bad = 0;
  names.forEach((n, i) => { const v = all.map(r => r[i][1] ? "✓" : "✗"); if (v.includes("✗")) bad++; console.log(v.join("  "), n); });
  console.log(bad ? `не совпало: ${bad}` : `все ${names.length} проверок прошли`);
  process.exit(bad ? 1 : 0);
})();
