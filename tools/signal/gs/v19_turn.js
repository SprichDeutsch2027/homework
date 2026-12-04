// ===== Sprich Meet: TURN для видеоурока (v13; v19 — защита) =====
// Metered: MT_TURN_USER — Username, MT_TURN_PASS — Password ключа в dashboard.metered.ca → TURN Server → Credentials (пробный объём кончился 04.12).
// Cloudflare: CF_TURN_ID — «Turn Token ID», CF_TURN_TOKEN — «API Token» (Realtime → TURN Server → sprich-meet).
// v19: каждому входу — свой пароль на 2 часа с меткой (customIdentifier: t_<код> — преподаватель, r_<код> — ученик комнаты, ln — пометки на полях),
// без общего кэша; не больше 60 паролей в час на метку. Дневной предел CF_DAY_CAP_GB (по умолчанию 20 ГБ за сутки по Киеву): сверх него новые
// пароли не выдаются (звонки — только напрямую) и приходит письмо. Учёт — turnUse_() через GraphQL Cloudflare (CF_STATS_TOKEN: Account Analytics — Read).
function turn_(tag) {
  const pr = PropertiesService.getScriptProperties(), id = pr.getProperty('CF_TURN_ID'), tk = pr.getProperty('CF_TURN_TOKEN');
  if (!id || !tk) {
    const u = pr.getProperty('MT_TURN_USER'), pw = pr.getProperty('MT_TURN_PASS');
    if (!u || !pw) return { ice: null };
    return { ice: ['turn:global.relay.metered.ca:80', 'turn:global.relay.metered.ca:80?transport=tcp',
                   'turn:global.relay.metered.ca:443', 'turns:global.relay.metered.ca:443?transport=tcp']
                  .map(x => ({ urls: x, username: u, credential: pw })) };
  }
  const use = turnUseCached_();
  if (use && use.capHit) return { ice: null, cap: true };
  const c = CacheService.getScriptCache(), t = String(tag || 'x').slice(0, 60), rk = 'turn_n_' + t, n = +(c.get(rk) || 0);
  if (n >= 60) return { ice: null, many: true };
  c.put(rk, String(n + 1), 3600);
  const ask = body => UrlFetchApp.fetch('https://rtc.live.cloudflare.com/v1/turn/keys/' + encodeURIComponent(id) + '/credentials/generate-ice-servers', {
    method: 'post', contentType: 'application/json', headers: { Authorization: 'Bearer ' + tk }, payload: JSON.stringify(body), muteHttpExceptions: true });
  let r = ask({ ttl: 7200, customIdentifier: t });
  if (r.getResponseCode() === 400) r = ask({ ttl: 7200 });             // если метку не приняли — пароль без метки
  if (r.getResponseCode() >= 300) { console.error('TURN: ' + r.getResponseCode() + ' ' + r.getContentText().slice(0, 300)); return { ice: null }; }
  let ice = JSON.parse(r.getContentText()).iceServers;
  if (!Array.isArray(ice)) ice = ice ? [ice] : [];
  ice = ice.filter(s => s && s.username && s.credential).map(s => ({ username: s.username, credential: s.credential,
    urls: [].concat(s.urls || []).filter(u => !/:53(\?|$)/.test(u)) }))       // порт 53 некоторые браузеры не пускают — убираем
    .filter(s => s.urls.length);
  return { ice: ice.length ? ice : null };
}
// v19: преподаватель сейчас в комнате (страница урока шлёт act: live раз в 4 минуты; живёт 10 минут; off — урок закончен)
function meetLive_(code) { return !!CacheService.getScriptCache().get('mlive_' + String(code || '').toLowerCase()); }

// v19: сколько ушло через TURN Cloudflare — сегодня (по Киеву) и с начала месяца, по меткам. GET ?turnuse=1 → только числа (коды комнат обрезаны).
const CF_ACC_DEFAULT = '9be837dffb93dd7b878bc55b309f38be';
function turnUse_() {
  const pr = PropertiesService.getScriptProperties(), tk = pr.getProperty('CF_STATS_TOKEN'), acc = pr.getProperty('CF_ACCOUNT_ID') || CF_ACC_DEFAULT;
  const cap = +(pr.getProperty('CF_DAY_CAP_GB') || 20);
  if (!tk) return { ok: false, err: 'CF_STATS_TOKEN', cap: cap };
  const now = new Date(), kyiv = f => new Date(Utilities.formatDate(now, 'Europe/Kiev', f));
  const d0 = kyiv("yyyy-MM-dd'T'00:00:00XXX").toISOString(), m0 = kyiv("yyyy-MM-01'T'00:00:00XXX").toISOString(), d1 = now.toISOString();
  const g = (a, f) => `${a}: callsTurnUsageAdaptiveGroups(filter: {datetimeMinute_geq: "${f}", datetimeMinute_leq: "${d1}"}, limit: ${a === 'rooms' ? 20 : 1}` +
    (a === 'rooms' ? `, orderBy: [sum_egressBytes_DESC]) { dimensions { customIdentifier } sum { egressBytes } }` : `) { sum { egressBytes } }`);
  const q = `{ viewer { accounts(filter: {accountTag: "${acc}"}) { ${g('day', d0)} ${g('month', m0)} ${g('rooms', d0)} } } }`;
  let j;
  try {
    const r = UrlFetchApp.fetch('https://api.cloudflare.com/client/v4/graphql', { method: 'post', contentType: 'application/json',
      headers: { Authorization: 'Bearer ' + tk }, payload: JSON.stringify({ query: q }), muteHttpExceptions: true });
    j = JSON.parse(r.getContentText());
  } catch (e) { return { ok: false, err: String(e).slice(0, 200), cap: cap }; }
  if (!j || j.errors && j.errors.length || !j.data) return { ok: false, err: String(j && j.errors && j.errors[0] && j.errors[0].message || 'graphql').slice(0, 200), cap: cap };
  const a = (j.data.viewer.accounts || [])[0] || {}, GB = b => Math.round((+b || 0) / 1e7) / 100;
  const sum = x => (x || []).reduce((s, y) => s + (+(y.sum && y.sum.egressBytes) || 0), 0);
  const mask = id => { id = String(id || ''); const m = id.match(/^([tr])_([a-z0-9]{3})/); return m ? (m[1] === 't' ? 'преп. ' : 'ученик ') + m[2] + '…' : (id === 'ln' ? 'пометки' : id ? 'другое' : 'без метки'); };
  const day = GB(sum(a.day));
  return { ok: true, day: day, month: GB(sum(a.month)), cap: cap, capHit: day > cap, at: Utilities.formatDate(now, 'Europe/Kiev', 'yyyy-MM-dd HH:mm'),
    rooms: (a.rooms || []).map(x => ({ r: mask(x.dimensions && x.dimensions.customIdentifier), gb: GB(x.sum && x.sum.egressBytes) })).filter(x => x.gb > 0) };
}
function turnUseCached_() {                                    // для предела: не чаще раза в 10 минут; письмо — раз в сутки
  const c = CacheService.getScriptCache(), hit = c.get('turn_use');
  if (hit) return JSON.parse(hit);
  const u = turnUse_();
  if (!u.ok) { c.put('turn_use', JSON.stringify({ ok: false }), 600); return null; }
  c.put('turn_use', JSON.stringify(u), 600);
  if (u.capHit) {
    const pr = PropertiesService.getScriptProperties(), dk = Utilities.formatDate(new Date(), 'Europe/Kiev', 'yyyy-MM-dd');
    if (pr.getProperty('CF_CAP_MAILED') !== dk) {
      pr.setProperty('CF_CAP_MAILED', dk);
      MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'Sprich Meet: TURN Cloudflare — предел за день',
        'Сегодня через сервер-посредник Cloudflare ушло ' + u.day + ' ГБ (предел ' + u.cap + ' ГБ, свойство CF_DAY_CAP_GB).\n' +
        'Новые пароли TURN до полуночи не выдаются: звонки идут только напрямую.\n\nПо меткам: ' + u.rooms.map(x => x.r + ' — ' + x.gb + ' ГБ').join(', '));
    }
  }
  return u;
}
