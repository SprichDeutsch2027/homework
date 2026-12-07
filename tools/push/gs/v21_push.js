// Code.gs v21 (07.12.2026) — 🔔 push-напоминания. v21 = v20 + этот блок + точечные правки ниже (делать поверх живого кода в редакторе).
// Ученик на сайте включает «Нагадування» и выбирает час → браузер даёт подписку (endpoint) → сервер хранит её на листе «Push».
// Раз в час (GitHub Actions .github/workflows/push-tick.yml дёргает GET ?pushtick=1; можно и триггер Apps Script на pushTick_) сервер
// шлёт пустой push тем, у кого сейчас выбранный час, кто сегодня ещё не получал напоминания и не заходил на сайт последние 8 часов.
// Текст уведомления сочиняет service worker на телефоне (sw.js) по сохранённому состоянию: домашка, слова на повторение, иначе — тренажёр.
// Шифрования нет: пустой push (RFC 8030) подписан только ключом VAPID (ES256). Ключ сервер создаёт сам при первом запросе
// и хранит в свойствах скрипта (VAPID_D, VAPID_PUB) — ни в хранилище сайта, ни в проекте его нет. Новых разрешений Google не нужно (UrlFetchApp уже есть).
//
// ===== Точечные правки =====
// 1) doPost: рядом с  if (d.type === 'save') return saveProgress_(d);
//      if (d.type === 'push') return json_(push_(d));                  // v21
// 2) doGet:  if (p.v) res = { v: 21 };
//      + else if (p.pushkey) res = { pk: pushPub_() };                 // v21 (вставить перед строкой else if (p.sched))
//      + else if (p.pushtick) res = pushTick_();                       // v21

// ===== 🔔 Push-напоминания (v21) =====
const PUSH_SHEET = 'Push';
const PUSH_SUBJ = 'https://sprichdeutsch2027.github.io/homework/';
const PUSH_HOSTS = /^https:\/\/(fcm\.googleapis\.com|android\.googleapis\.com|updates\.push\.services\.mozilla\.com|push\.services\.mozilla\.com|[a-z0-9.-]*\.push\.apple\.com|[a-z0-9.-]*\.notify\.windows\.com)\//;
const PUSH_HEAD = ['ID', 'Endpoint', 'Час UTC, хв', 'Мова', 'Створено', 'Був на сайті', 'Надіслано', 'Нік', 'Помилки', 'Час учня'];

function pushSheet_() {
  const ss = book_(); let sh = ss.getSheetByName(PUSH_SHEET);
  if (!sh) { sh = ss.insertSheet(PUSH_SHEET); sh.getRange(1, 1, 1, PUSH_HEAD.length).setValues([PUSH_HEAD]); sh.setFrozenRows(1); }
  return sh;
}
function pushRows_(sh) { const n = sh.getLastRow() - 1; return n > 0 ? sh.getRange(2, 1, n, PUSH_HEAD.length).getValues() : []; }
function pushId_(endpoint) { return pushHex_(pushSha_(pushUtf8_(endpoint))).slice(0, 20); }
const pushT_ = v => v instanceof Date ? v.getTime() : (+v || 0);

/* POST {type: 'push', act, ...}
   sub  {sub: {endpoint}, hour 0–23 (время ученика), tz (getTimezoneOffset, мин), lang, tok?} → {ok, id}
   seen {id, hour, tz} → {ok, on}  (on: false — подписки нет, сайт подпишется заново)
   off  {id} → {ok}
   test {id} → {ok, code}           (сразу одно уведомление, не чаще раза в минуту) */
function push_(d) {
  const act = String(d.act || ''), now = Date.now();
  const utcMin = () => { const h = Math.max(0, Math.min(23, Math.round(+d.hour))), tz = Math.max(-840, Math.min(840, Math.round(+d.tz || 0)));
    return (((h * 60 + tz) % 1440) + 1440) % 1440; };
  const label = () => String(Math.max(0, Math.min(23, Math.round(+d.hour)))).padStart(2, '0') + ':00 (UTC' + (d.tz > 0 ? '−' : '+') + Math.abs(Math.round(+d.tz || 0) / 60) + ')';
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const sh = pushSheet_(), rows = pushRows_(sh);
    const at = id => { for (let i = 0; i < rows.length; i++) if (String(rows[i][0]) === String(id)) return i + 2; return 0; };
    if (act === 'sub') {
      const ep = String(d.sub && d.sub.endpoint || '');
      if (!PUSH_HOSTS.test(ep) || ep.length > 1000) return { ok: false, err: 'endpoint' };
      const id = pushId_(ep), r = at(id);
      let nick = ''; try { nick = d.tok ? (accNickByTok_(d.tok) || '') : ''; } catch (e) { }
      const row = [id, ep, utcMin(), d.lang === 'ru' ? 'ru' : 'uk', r ? sh.getRange(r, 5).getValue() : new Date(), new Date(now), r ? sh.getRange(r, 7).getValue() : '', "'" + nick, 0, label()];
      if (r) sh.getRange(r, 1, 1, row.length).setValues([row]); else sh.appendRow(row);
      return { ok: true, id: id };
    }
    const r = at(d.id);
    if (act === 'seen') {
      if (!r) return { ok: true, on: false };
      const v = [[new Date(now)]]; sh.getRange(r, 6, 1, 1).setValues(v);
      if (d.hour != null) { sh.getRange(r, 3).setValue(utcMin()); sh.getRange(r, 10).setValue(label()); }
      return { ok: true, on: true };
    }
    if (act === 'off') { if (r) sh.deleteRow(r); return { ok: true }; }
    if (act === 'test') {
      if (!r) return { ok: false, err: 'none' };
      const c = CacheService.getScriptCache(), k = 'pt_' + d.id; if (c.get(k)) return { ok: false, err: 'wait' }; c.put(k, '1', 60);
      const code = pushSend_(String(rows[r - 2][1]));
      if (code === 404 || code === 410) { sh.deleteRow(r); return { ok: false, err: 'gone' }; }
      return { ok: code >= 200 && code < 300, code: code };
    }
    return { ok: false, err: 'act' };
  } finally { lock.releaseLock(); }
}

/* раз в час: кому пора — выбранный час прошёл не больше 90 минут назад, сегодня (20 ч) не отправляли, на сайте не был 8 ч */
function pushTick_() {
  const c = CacheService.getScriptCache(); if (c.get('push_tick')) return { ok: true, skip: 'recent' };
  const lock = LockService.getScriptLock(); if (!lock.tryLock(5000)) return { ok: true, skip: 'busy' };
  try {
    c.put('push_tick', '1', 600);                               // не чаще раза в 10 минут, кто бы ни звал
    const sh = pushSheet_(), rows = pushRows_(sh), now = Date.now(), d = new Date(now), mNow = d.getUTCHours() * 60 + d.getUTCMinutes();
    let sent = 0, gone = 0, err = 0; const del = [];
    rows.forEach((x, i) => {
      const tgt = +x[2], since = ((mNow - tgt) % 1440 + 1440) % 1440;
      if (!(since < 90) || now - pushT_(x[6]) < 20 * 3600e3 || now - pushT_(x[5]) < 8 * 3600e3) return;
      const code = pushSend_(String(x[1]));
      if (code >= 200 && code < 300) { sh.getRange(i + 2, 7).setValue(new Date(now)); sh.getRange(i + 2, 9).setValue(0); sent++; }
      else if (code === 404 || code === 410) { del.push(i + 2); gone++; }
      else { const f = (+x[8] || 0) + 1; sh.getRange(i + 2, 9).setValue(f); if (f >= 10) del.push(i + 2); err++; }
    });
    del.sort((a, b) => b - a).forEach(r => sh.deleteRow(r));
    return { ok: true, n: rows.length, sent: sent, gone: gone, err: err };
  } finally { lock.releaseLock(); }
}

function pushSend_(endpoint) {
  const aud = endpoint.match(/^https:\/\/[^/]+/)[0], c = CacheService.getScriptCache(), ck = 'pj_' + pushId_(aud);
  let jwt = c.get(ck);
  if (!jwt) { jwt = pushJwt_(aud); c.put(ck, jwt, 6 * 3600); }
  try {
    const r = UrlFetchApp.fetch(endpoint, { method: 'post', payload: '', contentType: 'application/octet-stream', muteHttpExceptions: true, followRedirects: false,
      headers: { TTL: '43200', Urgency: 'normal', Topic: 'daily', Authorization: 'vapid t=' + jwt + ', k=' + pushPub_() } });
    return r.getResponseCode();
  } catch (e) { return 0; }
}

/* ---- VAPID: ключ P-256 и подпись ES256 (RFC 6979: k без случайности) — BigInt, только вызовы BigInt(), без литералов 0n ---- */
function pushKeys_() {
  const pr = PropertiesService.getScriptProperties(); let dh = pr.getProperty('VAPID_D'), pub = pr.getProperty('VAPID_PUB');
  if (dh && pub) return { d: BigInt('0x' + dh), pub: pub };
  const C = pushCurve_(); let seed = [];
  for (let i = 0; i < 8; i++) seed = seed.concat(pushUtf8_(Utilities.getUuid() + ':' + Date.now() + ':' + i));
  let d = pushInt_(pushSha_(seed)) % (C.n - C.one) + C.one;
  const Q = pushMul_(d, C.G, C);
  pub = pushB64_([4].concat(pushBytes_(Q[0], 32), pushBytes_(Q[1], 32)));
  dh = d.toString(16); pr.setProperty('VAPID_D', dh); pr.setProperty('VAPID_PUB', pub);
  return { d: d, pub: pub };
}
function pushPub_() { return pushKeys_().pub; }
function pushJwt_(aud) {
  const enc = o => pushB64_(pushUtf8_(JSON.stringify(o)));
  const msg = enc({ typ: 'JWT', alg: 'ES256' }) + '.' + enc({ aud: aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: PUSH_SUBJ });
  return msg + '.' + pushB64_(pushSign_(pushUtf8_(msg), pushKeys_().d));
}
function pushCurve_() {
  const B = BigInt;
  return { p: B('0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff'), n: B('0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551'),
    G: [B('0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296'), B('0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5')],
    zero: B(0), one: B(1), two: B(2), three: B(3) };
}
function pushMod_(a, m) { const r = a % m; return r < BigInt(0) ? r + m : r; }
function pushInv_(a, m) {                                       // обратный по модулю (расширенный Евклид)
  let [r0, r1, s0, s1] = [pushMod_(a, m), m, BigInt(1), BigInt(0)];
  while (r1 !== BigInt(0)) { const q = r0 / r1; [r0, r1] = [r1, r0 - q * r1]; [s0, s1] = [s1, s0 - q * s1]; }
  return pushMod_(s0, m);
}
function pushAdd_(P, Q, C) {                                    // сложение точек (a = −3), null — бесконечность
  if (!P) return Q; if (!Q) return P;
  const p = C.p; let l;
  if (P[0] === Q[0]) { if (pushMod_(P[1] + Q[1], p) === C.zero) return null;
    l = pushMod_((C.three * P[0] * P[0] - C.three) * pushInv_(C.two * P[1], p), p); }
  else l = pushMod_((Q[1] - P[1]) * pushInv_(Q[0] - P[0], p), p);
  const x = pushMod_(l * l - P[0] - Q[0], p);
  return [x, pushMod_(l * (P[0] - x) - P[1], p)];
}
function pushMul_(k, P, C) { let R = null, A = P; while (k > C.zero) { if (k & C.one) R = pushAdd_(R, A, C); A = pushAdd_(A, A, C); k >>= C.one; } return R; }
function pushSign_(msgBytes, d) {
  const C = pushCurve_(), n = C.n, x = pushBytes_(d, 32), h = pushSha_(msgBytes), e = pushInt_(h) % n, h1 = pushBytes_(e, 32);
  const H = (key, data) => pushHmac_(data, key);
  let V = new Array(32).fill(1), K = new Array(32).fill(0);
  K = H(K, V.concat([0], x, h1)); V = H(K, V); K = H(K, V.concat([1], x, h1)); V = H(K, V);
  for (let t = 0; t < 100; t++) {
    V = H(K, V); const k = pushInt_(V);
    if (k >= C.one && k < n) {
      const r = pushMod_(pushMul_(k, C.G, C)[0], n);
      const s = pushMod_(pushInv_(k, n) * (e + r * d), n);
      if (r !== C.zero && s !== C.zero) return pushBytes_(r, 32).concat(pushBytes_(s, 32));
    }
    K = H(K, V.concat([0])); V = H(K, V);
  }
  throw new Error('sign');
}
/* байты: внутри — 0…255; в Utilities — со знаком (−128…127) */
const pushS_ = a => a.map(b => (b & 255) > 127 ? (b & 255) - 256 : (b & 255));
const pushU_ = a => Array.prototype.map.call(a, b => b & 255);
function pushSha_(bytes) { return pushU_(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, pushS_(bytes))); }
function pushHmac_(data, key) { return pushU_(Utilities.computeHmacSignature(Utilities.MacAlgorithm.HMAC_SHA_256, pushS_(data), pushS_(key))); }
function pushUtf8_(s) { return pushU_(Utilities.newBlob(String(s)).getBytes()); }
function pushB64_(bytes) { return Utilities.base64EncodeWebSafe(pushS_(bytes)).replace(/=+$/, ''); }
function pushHex_(bytes) { return bytes.map(b => (b < 16 ? '0' : '') + b.toString(16)).join(''); }
function pushInt_(bytes) { return BigInt('0x' + (pushHex_(bytes) || '0')); }
function pushBytes_(v, len) { let h = v.toString(16); while (h.length < len * 2) h = '0' + h; const o = []; for (let i = 0; i < len * 2; i += 2) o.push(parseInt(h.slice(i, i + 2), 16)); return o; }

/* проверка в редакторе: ▶ testPush — ключ, подпись, лист */
function testPush() { const pk = pushPub_(), j = pushJwt_('https://fcm.googleapis.com'); Logger.log('pk ' + pk.length + ' ' + pk); Logger.log('jwt ' + j.split('.').length + ' частей'); pushSheet_(); }
