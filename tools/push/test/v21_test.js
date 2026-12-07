// Проверка блока v21 (push) в Node: имитация Utilities/Properties/Cache/Lock/таблицы/UrlFetchApp; подпись VAPID проверяется настоящим crypto Node.
// node tools/push/test/v21_test.js
const fs = require('fs'), path = require('path'), crypto = require('crypto'), vm = require('vm');
const src = fs.readFileSync(path.join(__dirname, '../gs/v21_push.js'), 'utf8');
const S = b => Buffer.from(b.map(x => x & 255));
const signed = buf => Array.from(buf).map(b => b > 127 ? b - 256 : b);
const props = {}, cache = {}, calls = [];
let code = 201, rowsData = [];
const sheet = {
  getLastRow: () => rowsData.length + 1,
  getRange: (r, c, nr = 1, nc = 1) => ({
    getValues: () => rowsData.slice(r - 2, r - 2 + nr).map(x => x.slice(c - 1, c - 1 + nc)),
    getValue: () => (rowsData[r - 2] || [])[c - 1],
    setValues: v => { v.forEach((row, i) => { rowsData[r - 2 + i] = rowsData[r - 2 + i] || []; row.forEach((x, j) => rowsData[r - 2 + i][c - 1 + j] = x) }) },
    setValue: x => { rowsData[r - 2][c - 1] = x } }),
  appendRow: x => rowsData.push(x.slice()), deleteRow: r => rowsData.splice(r - 2, 1), setFrozenRows() { } };
const ctx = {
  BigInt, Date, Math, JSON, String, Array, Number, Error, console,
  Utilities: {
    DigestAlgorithm: { SHA_256: 'sha256' }, MacAlgorithm: { HMAC_SHA_256: 'sha256' },
    computeDigest: (a, b) => signed(crypto.createHash('sha256').update(S(b)).digest()),
    computeHmacSignature: (a, v, k) => { if (v.some(x => x > 127 || x < -128) || k.some(x => x > 127 || x < -128)) throw new Error('byte range'); return signed(crypto.createHmac('sha256', S(k)).update(S(v)).digest()) },
    newBlob: s => ({ getBytes: () => signed(Buffer.from(s, 'utf8')) }),
    base64EncodeWebSafe: b => { if (b.some(x => x > 127 || x < -128)) throw new Error('byte range'); return S(b).toString('base64').replace(/\+/g, '-').replace(/\//g, '_') },
    getUuid: () => crypto.randomUUID() },
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] || null, setProperty: (k, v) => props[k] = v }) },
  CacheService: { getScriptCache: () => ({ get: k => cache[k] || null, put: (k, v) => cache[k] = v, remove: k => delete cache[k] }) },
  LockService: { getScriptLock: () => ({ waitLock() { }, tryLock: () => true, releaseLock() { } }) },
  UrlFetchApp: { fetch: (u, o) => { calls.push([u, o]); return { getResponseCode: () => typeof code === 'function' ? code(u) : code } } },
  Logger: { log: s => console.log('  log:', s) },
  book_: () => ({ getSheetByName: () => sheet, insertSheet: () => sheet }),
  accNickByTok_: t => t === 'tok1' ? 'Olena' : null };
vm.createContext(ctx); vm.runInContext(src, ctx);
let ok = 0, bad = 0; const t = (name, cond) => { cond ? ok++ : bad++; console.log((cond ? '✓ ' : '✗ ') + name) };

// 1. ключ и подпись
const pk = ctx.pushPub_(), raw = Buffer.from(pk, 'base64url');
t('открытый ключ — 65 байт, 0x04', raw.length === 65 && raw[0] === 4);
t('ключ сохранён и не меняется', ctx.pushPub_() === pk && props.VAPID_D);
const pub = crypto.createPublicKey({ key: { kty: 'EC', crv: 'P-256', x: raw.subarray(1, 33).toString('base64url'), y: raw.subarray(33).toString('base64url') }, format: 'jwk' });
t('точка на кривой (Node принял ключ)', !!pub);
for (const aud of ['https://fcm.googleapis.com', 'https://web.push.apple.com', 'https://updates.push.services.mozilla.com']) {
  const j = ctx.pushJwt_(aud), [h, p, s] = j.split('.');
  const v = crypto.verify('sha256', Buffer.from(h + '.' + p), { key: pub, dsaEncoding: 'ieee-p1363' }, Buffer.from(s, 'base64url'));
  const pl = JSON.parse(Buffer.from(p, 'base64url'));
  t(`JWT ES256 верна (${aud.slice(8, 30)}), aud/sub/exp`, v && pl.aud === aud && pl.sub.startsWith('https://') && pl.exp > Date.now() / 1000 + 11 * 3600);
}
// RFC 6979 A.2.5 (P-256, SHA-256, "sample") — эталон k-подписи
{ const d = BigInt('0xC9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721');
  const sig = Buffer.from(ctx.pushSign_(Array.from(Buffer.from('sample')), d)).toString('hex').toUpperCase();
  t('RFC 6979 A.2.5 «sample»: r и s как в эталоне', sig === 'EFD48B2AACB6A8FD1140DD9CD45E81D69D2C877B56AAF991C34D0EA84EAF3716' + 'F7CB1C942D657C41D436C7A1B6E29F65F3E900DBB9AFF4064DC4AB2F843ACDA8'); }

// 2. подписка, seen, tick
const R = o => ctx.push_(Object.assign({ type: 'push' }, o));
t('чужой адрес подписки отклонён', R({ act: 'sub', sub: { endpoint: 'https://evil.example/x' }, hour: 19, tz: -120 }).err === 'endpoint');
const s1 = R({ act: 'sub', sub: { endpoint: 'https://fcm.googleapis.com/fcm/send/abc' }, hour: 19, tz: -120, lang: 'ru', tok: 'tok1' });
t('подписка → id, строка, ник, 17:00 UTC', s1.ok && rowsData.length === 1 && rowsData[0][2] === 17 * 60 && rowsData[0][7] === "'Olena" && rowsData[0][3] === 'ru');
R({ act: 'sub', sub: { endpoint: 'https://fcm.googleapis.com/fcm/send/abc' }, hour: 20, tz: -120 });
t('повторная подписка — та же строка, новый час', rowsData.length === 1 && rowsData[0][2] === 18 * 60);
const s2 = R({ act: 'sub', sub: { endpoint: 'https://web.push.apple.com/QWE' }, hour: 9, tz: -120, lang: 'uk' });
t('вторая подписка (Apple)', rowsData.length === 2);
t('seen неизвестного → on:false', R({ act: 'seen', id: 'nope' }).on === false);
// время: «сейчас» = 18:30 UTC; первый ученик заходил 10 ч назад, второй — 9:00 местного (07:00 UTC) — не сейчас
const RealNow = Date.now, base = Date.UTC(2026, 11, 7, 18, 30);
ctx.Date.now = () => base;
rowsData[0][5] = new Date(base - 10 * 3600e3); rowsData[1][5] = new Date(base - 30 * 3600e3);
let r1 = ctx.pushTick_();
t('tick: отправлено 1 (тот, у кого 18:00 UTC)', r1.sent === 1 && calls.length === 1 && calls[0][0].includes('fcm'));
const hd = calls[0][1].headers;
t('заголовки: vapid t=…, k=ключ; TTL; пустое тело', /^vapid t=[\w-]+\.[\w-]+\.[\w-]+, k=/.test(hd.Authorization) && hd.Authorization.endsWith(pk) && hd.TTL && calls[0][1].payload === '');
t('tick сразу ещё раз — пропуск (10 мин)', ctx.pushTick_().skip === 'recent');
delete cache.push_tick;
t('tick снова через 10 мин — не дублирует сегодня', ctx.pushTick_().sent === 0);
delete cache.push_tick;
rowsData[0][6] = ''; rowsData[0][5] = new Date(base - 3600e3);
t('был на сайте час назад — не беспокоим', ctx.pushTick_().sent === 0);
delete cache.push_tick; rowsData[0][5] = new Date(base - 10 * 3600e3);
code = 410; const r4 = ctx.pushTick_();
t('410 — подписка удалена', r4.gone === 1 && rowsData.length === 1);
code = 201; delete cache.push_tick;
t('test → сразу отправлено', R({ act: 'test', id: s2.id }).ok === true);
t('test второй раз за минуту — wait', R({ act: 'test', id: s2.id }).err === 'wait');
t('seen обновляет час', R({ act: 'seen', id: s2.id, hour: 8, tz: -60 }).on && rowsData[0][2] === 7 * 60);
t('off — удалено', R({ act: 'off', id: s2.id }).ok && rowsData.length === 0);
console.log(`\n${ok} ✓, ${bad} ✗`); process.exit(bad ? 1 : 0);
