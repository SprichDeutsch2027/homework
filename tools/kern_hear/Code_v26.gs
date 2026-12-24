// Code.gs v26 (24.12.2026) — 🧠 Sprich-Kern: итоги домашних и журнал игр тренажёра — на Mac преподавателя (просьба: «связь урока с домашкой», «какие игры работают лучше»).
// v26 = v25 + этот блок + две точечные правки (в редакторе Apps Script, поверх живого кода):
// 1) doPost: рядом с  if (d.type === 'kernmail') return json_(kernMail_(d));
//      if (d.type === 'kernget') return json_(kernGet_(d));            // v26
// 2) doGet:  if (p.v) res = { v: 26 };
// 3) Новая версия развёртывания (адрес /exec прежний). Новых разрешений не нужно (таблицу и папку скрипт уже читает).
// Что делает: «слух» Sprich-Kern на Mac (hear.py v22) раз в ночь спрашивает {type: 'kernget', key, since} — key = свойство MEET_SRV_KEY (тот же, что у kernmail).
// Только чтение. Отдаёт: rows — новые строки листа «Результати» (дата, имя, ник, урок, минуты, отчёт по пунктам БЕЗ текстов писем, номер sid);
// acc — файлы учеников lx_sd_gl (журнал игр, glog.js) и lx_sd_hwr (итоги тестов по пунктам, hwx.js), изменённые после since. Паролей, писем, записей голоса не отдаёт.
// Откат: «Управление развёртываниями» → прежняя версия (v25); сайт и письма от этого не зависят.

/* since — мс; acc — с какого ученика продолжать (0 — с начала) */
function kernGet_(d) {
  const key = PropertiesService.getScriptProperties().getProperty('MEET_SRV_KEY');
  if (!key || String(d.key || '') !== key) return { ok: false, err: 'key' };
  const since = Math.max(0, +d.since || 0), T0 = Date.now(), un = v => String(v == null ? '' : v).replace(/^'/, '');
  const sh = book_().getSheetByName('Результати'), n = sh ? sh.getLastRow() - 1 : 0, rows = [];
  let more = 0;
  if (n > 0) {
    const at = sh.getRange(2, 1, n, 1).getValues().map(r => r[0] instanceof Date ? r[0].getTime() : 0);
    let a = at.findIndex(t => t > since);                               // строки идут по времени
    if (a >= 0) {
      const m = Math.min(300, n - a); more = n - a - m;                 // не больше 300 за раз: остальное — следующим запросом
      sh.getRange(a + 2, 1, m, 22).getValues().forEach(r => rows.push({ at: r[0] instanceof Date ? r[0].getTime() : 0, name: un(r[1]).slice(0, 40), lesson: un(r[2]).slice(0, 120), min: +r[7] || 0,
        rep: un(r[15]).replace(/<<<[\s\S]*?>>>/g, '').slice(0, 9000), sid: un(r[17]), acc: un(r[21]).slice(0, 40) }));
    }
  }
  const as = accSheet_(), an = as.getLastRow() - 1, nicks = an > 0 ? as.getRange(2, 1, an, 1).getValues().map(r => un(r[0])).filter(Boolean) : [], acc = [], from = Math.max(0, Math.floor(+d.acc || 0));
  let next = 0;                                                         // поиск по точному имени файла; не успели за 4 минуты — next: с какого ученика продолжить
  for (let i = from; i < nicks.length; i++) {
    if (Date.now() - T0 > 240000) { next = i; break; }
    ['gl', 'hwr'].forEach(k => { const it = accFolder_().getFilesByName(accFile_(nicks[i], 'lx_sd_' + k)); if (!it.hasNext()) return; const f = it.next(); if (f.getLastUpdated().getTime() <= since) return;
      let o = null; try { o = JSON.parse(f.getBlob().getDataAsString()); } catch (e) { } if (o) acc.push({ f: accFile_(nicks[i], k).split('__')[0], nick: nicks[i], k: k, data: o }); });
  }
  return { ok: true, now: T0, rows: rows, more: more, next: next, acc: acc };
}

// Проверка в редакторе: в логах — сколько строк и файлов (без содержимого).
function testKernGet() {
  const r = kernGet_({ key: PropertiesService.getScriptProperties().getProperty('MEET_SRV_KEY'), since: Date.now() - 30 * 864e5 });
  console.log(JSON.stringify({ ok: r.ok, rows: r.rows && r.rows.length, more: r.more, acc: r.acc && r.acc.length }));
}
