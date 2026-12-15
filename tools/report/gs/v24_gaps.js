// ===== v24 (15.12.2026) · 📋 Пробелы таблиц-подсказок — письмом раз в день (по просьбе преподавателя) =====
// Sprich-Kern (kernhint.js на сайте) при ошибке ученика, под которую нет таблички на среднем ободке, сам отправляет запрос с примером
// на языковой сервер (Cloudflare Worker sprich-api, «пометки» part = "tips"). Каждый вечер gapsDaily забирает новые запросы
// (GET ?flags=<FLAG_KEY>, ключ — в свойствах скрипта) и присылает письмо: темы, примеры («ответ ученика → ключ»), файл .md для нового чата
// («Дострой таблицы-подсказки по файлу»). Нет новых запросов — письма нет. Один раз: свойство FLAG_KEY + выполнить setupV24.
const GAPS_API = 'https://sprich-api.crwtg8whw4.workers.dev/';

function gapsDaily() {
  const P = PropertiesService.getScriptProperties(), key = P.getProperty('FLAG_KEY'); if (!key) return;
  const last = P.getProperty('GAPS_LAST') || '';
  let raw = [];
  try { raw = JSON.parse(UrlFetchApp.fetch(GAPS_API + '?flags=' + encodeURIComponent(key), { muteHttpExceptions: true }).getContentText()) || []; } catch (e) { return; }
  const L = raw.filter(r => r && r.part === 'tips' && String(r.at || '') > last).sort((a, b) => String(a.at).localeCompare(String(b.at)));
  if (!L.length) return;
  const G = {}, seen = {};
  L.forEach(r => { let n = {}; try { n = JSON.parse(r.note || '{}'); } catch (e) { }
    const sk = [r.tl, n.u, n.k, n.les, n.ex].join('|'); if (seen[sk]) return; seen[sk] = 1;      // один и тот же пробел дважды подряд — один раз
    (n.g && n.g.length ? n.g : ['?']).forEach(g => { const k = (r.tl || 'de').toUpperCase() + ' · ' + g + ' · ' + (n.w || '?'); (G[k] = G[k] || []).push({ r: r, n: n }); }); });
  const keys = Object.keys(G).sort((a, b) => G[b].length - G[a].length), day = Utilities.formatDate(new Date(), 'Europe/Kiev', 'dd.MM.yyyy');
  const WHY = { 'no-table': 'тема найдена, таблички нет', 'no-topic': 'правило не распознано' };
  let txt = '', md = '# 📋 Пробелы таблиц-подсказок · ' + day + '\n\nДля нового чата: приложите файл и напишите «Дострой таблицы-подсказки по этому файлу» ' +
    '(tools/tips_build.py — таблицы, kernhint.js — правила распознавания; HANDOFF.md, раздел «15.12 (день)»).\n';
  keys.forEach(k => { const E = G[k], w = k.split(' · ')[2];
    txt += '\n' + k.replace(' · ' + w, '') + ' — ' + (WHY[w] || w) + ' — ' + E.length + ' шт.\n';
    md += '\n## ' + k + ' (' + E.length + ')\n\n';
    E.slice(0, 10).forEach(x => { const n = x.n, d = (n.d || []).map(p => (p[0] || '∅') + ' → ' + (p[1] || '∅')).join('; ');
      txt += '  · «' + (n.u || '') + '» вместо «' + (n.k || '') + '»' + (d ? ' [' + d + ']' : '') + ' — ' + (n.les || '') + ' ' + (n.ex || '') + '\n    ' + (x.r.s || '') + '\n';
      md += '- «' + (n.u || '') + '» → «' + (n.k || '') + '»' + (d ? ' (' + d + ')' : '') + ' · ' + (n.les || '') + ' ' + (n.ex || '') + '  \n  ' + (x.r.s || '') + '\n'; });
  });
  MailApp.sendEmail({ to: Session.getEffectiveUser().getEmail(), subject: '📋 Sprich-Kern: нет таблички под ошибку — ' + L.length + ' · ' + day,
    body: 'Ученики ошибались там, где на среднем ободке не нашлось таблички-подсказки. Sprich-Kern собрал примеры:\n' + txt +
      '\nФайл .md — для нового чата: «Дострой таблицы-подсказки по этому файлу».\n',
    attachments: [Utilities.newBlob(md, 'text/markdown', 'Probely_tablic_' + day + '.md')] });
  P.setProperty('GAPS_LAST', String(L[L.length - 1].at));
}

function setupV24() {
  ScriptApp.getProjectTriggers().forEach(t => { if (t.getHandlerFunction() === 'gapsDaily') ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('gapsDaily').timeBased().everyDays(1).atHour(20).inTimezone('Europe/Kiev').create();
  console.log('v24: триггер gapsDaily (ежедневно 20–21 ч); FLAG_KEY ' + (PropertiesService.getScriptProperties().getProperty('FLAG_KEY') ? 'есть' : 'НЕ ВПИСАН'));
}
