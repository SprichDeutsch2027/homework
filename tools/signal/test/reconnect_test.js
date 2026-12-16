// Sprich Signal (16.12): тот же номер с новым соединением, пока старое ещё не закрылось (после смены сети).
// node test/reconnect_test.js <порт нашего сервера>
"use strict";
const port = +process.argv[2] || 9001, P = "sprichdeutsch-meet-", sleep = ms => new Promise(r => setTimeout(r, ms));
function client(id, token) {
  const ws = new WebSocket(`ws://127.0.0.1:${port}/peerjs?key=peerjs&id=${encodeURIComponent(id)}&token=${token}&version=1.5.5`), got = [];
  ws.onmessage = e => got.push(JSON.parse(e.data));
  return { ws, got, ready: new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no }), send: m => ws.send(JSON.stringify(m)),
    wait: async (f, ms = 3000) => { const t = Date.now(); while (Date.now() - t < ms) { const m = got.find(f); if (m) return m; await sleep(30) } return null } };
}
(async () => {
  const res = [], ok = (n, v) => { res.push(v); console.log((v ? "✓ " : "✗ ") + n) }, tag = Math.random().toString(36).slice(2, 7), A = P + tag + "-a", B = P + tag + "-b";
  const a1 = client(A, "ta"); await a1.ready; await a1.wait(m => m.type === "OPEN");
  const b = client(B, "tb"); await b.ready; await b.wait(m => m.type === "OPEN");
  const a2 = client(A, "ta"); await a2.ready;
  ok("тот же номер и токен при живом старом соединении — OPEN", await a2.wait(m => m.type === "OPEN"));
  ok("старое соединение сервер не закрыл", a1.ws.readyState === 1);
  b.send({ type: "OFFER", dst: A, payload: { connectionId: "mc_1", sdp: { type: "offer", sdp: "x" } } });
  ok("сообщение приходит в оба соединения номера", (await a1.wait(m => m.type === "OFFER")) && (await a2.wait(m => m.type === "OFFER")));
  a1.ws.close(); await sleep(300);
  b.send({ type: "OFFER", dst: A, payload: { connectionId: "mc_2", sdp: { type: "offer", sdp: "y" } } });
  ok("старое закрылось — номер жив, сообщения идут в новое", await a2.wait(m => m.type === "OFFER" && m.payload.connectionId === "mc_2"));
  a2.send({ type: "ANSWER", dst: B, payload: { sdp: { type: "answer", sdp: "z" } } });
  ok("из нового соединения отправка работает", await b.wait(m => m.type === "ANSWER"));
  a2.send({ type: "LEAVE", dst: A });
  ok("LEAVE самому себе возвращается (проверка «слышит ли нас сервер»)", await a2.wait(m => m.type === "LEAVE" && m.src === A));
  a2.ws.close(); await sleep(300);
  const a3 = client(A, "другой"); await a3.ready;
  ok("закрылось последнее — номер свободен", await a3.wait(m => m.type === "OPEN"));
  [a3, b].forEach(c => c.ws.close());
  const bad = res.filter(x => !x).length; console.log(bad ? `не прошло: ${bad}` : `все ${res.length} проверок прошли`); process.exit(bad ? 1 : 0);
})();
