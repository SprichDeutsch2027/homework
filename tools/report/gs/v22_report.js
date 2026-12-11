// Code.gs v22 (11.12.2026) — ✓ отметки «пройдено на уроке», 🔁 воскресный отчёт для уроков-повторения, 📡 ежедневный отчёт TURN письмом.
// v22 = v21 (или v20, если push ещё не ставили) + этот блок + точечные правки ниже (делать поверх живого кода в редакторе Apps Script).
// Все отчёты — письмом от самого скрипта, без Claude: кредиты не тратятся.
//
// ===== Точечные правки =====
// 1) doPost: рядом с  if (d.type === 'save') return saveProgress_(d);
//      if (d.type === 'mark') return json_(mark_(d));                 // v22
// 2) doGet:  if (p.v) res = { v: 22 };
// 3) Один раз: выбрать функцию setupV22 → «Выполнить» (создаст триггеры: weeklyReport — воскресенье 19:00 по Киеву,
//    turnDaily — каждый день ~21:00). Проверка сразу: выбрать weeklyReport → «Выполнить» — письмо придёт на вашу почту.
// После этого плановую задачу Claude «Отчёт TURN Cloudflare» можно удалить — письмо TURN теперь шлёт сам скрипт.

const SITE_URL = 'https://sprichdeutsch2027.github.io/homework/';
const MARK_SHEET = 'Пройдено';
const MARK_HEAD = ['Дата', 'Урок', 'Упражнение', 'Пройдено', 'Кто'];

function markSheet_() {
  const ss = book_(); let sh = ss.getSheetByName(MARK_SHEET);
  if (!sh) { sh = ss.insertSheet(MARK_SHEET); sh.getRange(1, 1, 1, MARK_HEAD.length).setValues([MARK_HEAD]); sh.setFrozenRows(1); }
  return sh;
}
function markHost_(tok) {             // ник преподавателя (MEET_HOST) по токену входа, иначе ''
  let n = ''; try { n = accNickByTok_(tok) || ''; } catch (e) { return ''; }
  const h = PropertiesService.getScriptProperties().getProperty('MEET_HOST') || '';
  return n && h && accKey_(n) === accKey_(h) ? n : '';
}
/* POST {type: 'mark', act, tok, slug, ex?, on?}
   set {slug, ex: '2.4', on: 1|0} → {ok}       (только преподаватель)
   get {slug} → {ok, ex: ['1.2', '2.4', …]}     (только преподаватель) */
function mark_(d) {
  const who = markHost_(d.tok); if (!who) return { ok: false, err: 'host' };
  const slug = String(d.slug || '').slice(0, 80);
  if (!/^[\w.-]+$/.test(slug)) return { ok: false, err: 'slug' };
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const sh = markSheet_(), n = sh.getLastRow() - 1, rows = n > 0 ? sh.getRange(2, 1, n, 4).getValues() : [];
    if (d.act === 'get') return { ok: true, ex: rows.filter(r => String(r[1]) === slug && +r[3] === 1).map(r => String(r[2]).replace(/^'/, '')) };
    if (d.act === 'set') {
      const ex = String(d.ex || '').slice(0, 8); if (!/^[\dП.]+$/.test(ex)) return { ok: false, err: 'ex' };
      const v = d.on ? 1 : 0; let at = 0;
      for (let i = 0; i < rows.length; i++) if (String(rows[i][1]) === slug && String(rows[i][2]).replace(/^'/, '') === ex) { at = i + 2; break; }
      const row = [new Date(), slug, "'" + ex, v, who];
      if (at) sh.getRange(at, 1, 1, row.length).setValues([row]); else sh.appendRow(row);
      return { ok: true };
    }
    return { ok: false, err: 'act' };
  } finally { lock.releaseLock(); }
}

// ===== 🔁 Воскресный отчёт (триггер weeklyReport, воскресенье вечером) =====
// По каждому ученику (ник в листе «Результати»): последние 3 урока, по которым он сдал домашку за 21 день,
// и упражнения этих уроков, которые на уроке НЕ отмечены «пройдено». Письмо + файл .md для нового чата («Урок-повторение»).
function weeklyReport() {
  const get = u => { try { return JSON.parse(UrlFetchApp.fetch(SITE_URL + u + '?t=' + Date.now(), { muteHttpExceptions: true }).getContentText()); } catch (e) { return null; } };
  const L = get('lessons.json') || [], X = get('archive/lessons_ex.json') || {};
  const norm = s => String(s || '').toLowerCase().replace(/ё/g, 'е').replace(/\s+/g, ' ').trim();
  const key = t => { const m = String(t || '').match(/(?:урок|lesson|lektion)\s*(\d+)/i);
    const tp = String(t || '').split('·').map(x => x.trim()).filter(x => x && !/^(урок|lesson|lektion)\s*\d+/i.test(x)).join(' · ');
    return norm(tp) + '|' + (m ? m[1] : ''); };
  const byKey = {}; L.forEach(l => { const k = key(l.title); if (!byKey[k]) byKey[k] = l; });
  const ss = book_(), rs = ss.getSheetByName('Результати'); if (!rs) return;
  const since = Date.now() - 21 * 864e5, n = rs.getLastRow() - 1, rows = n > 0 ? rs.getRange(2, 1, n, 3).getValues() : [];
  const S = {};                                    // ник → {slug: {l, at}}
  rows.forEach(r => { const at = r[0] instanceof Date ? r[0].getTime() : 0, nick = String(r[1] || '').replace(/^'/, '').trim(); if (at < since || !nick) return;
    const l = byKey[key(r[2])]; if (!l) return; (S[nick] = S[nick] || {})[l.slug] = { l: l, at: Math.max(at, ((S[nick] || {})[l.slug] || {}).at || 0) }; });
  const ms = markSheet_(), mn = ms.getLastRow() - 1, M = {};
  (mn > 0 ? ms.getRange(2, 1, mn, 4).getValues() : []).forEach(r => { if (+r[3] === 1) (M[String(r[1])] = M[String(r[1])] || {})[String(r[2]).replace(/^'/, '')] = 1; });
  const day = Utilities.formatDate(new Date(), 'Europe/Kiev', 'dd.MM.yyyy'), PART = { 1: 'слова', 2: 'грамматика', 3: 'говорение' };
  let txt = '', md = '# 🔁 Уроки-повторения · ' + day + '\n\nФайл для нового чата: приложите его (или вставьте блок ученика) и напишите «Урок-повторение для <ник>».\n' +
    'Навык урока соберёт урок из непройденных упражнений скриптом `tools/review_lesson.py` (без генерации) и сделает к нему домашний тест.\n';
  Object.keys(S).sort().forEach(nick => {
    const ls = Object.values(S[nick]).sort((a, b) => String(b.l.date).localeCompare(String(a.l.date))).slice(0, 3);
    const src = [], lines = [];
    ls.forEach(x => { const all = X[x.l.slug] || [], done = M[x.l.slug] || {}, marked = Object.keys(done).length;
      const left = all.filter(e => !done[e[0]]);
      if (!marked) { lines.push('  · ' + x.l.title + ': отметок «пройдено» нет — отметьте на уроке кнопкой ☐ пройдено'); return; }
      if (!left.length) { lines.push('  · ' + x.l.title + ': всё пройдено ✓'); return; }
      lines.push('  · ' + x.l.title + ': не пройдено ' + left.length + ' — ' + [1, 2, 3].map(p => { const e = left.filter(y => y[2] === p); return e.length ? PART[p] + ': ' + e.map(y => y[0] + ' ' + y[1]).join(', ') : ''; }).filter(Boolean).join('; '));
      src.push(x.l.slug + ':' + left.map(e => e[0]).join(',')); });
    txt += '\n👤 ' + nick + ' — уроков с домашкой: ' + ls.length + '\n' + lines.join('\n') + '\n';
    if (src.length) txt += '  → Урок-повторение: ' + src.join(';') + '\n';
    md += '\n## ' + nick + '\n\n' + lines.map(s => s.replace(/^  · /, '- ')).join('\n') + '\n' + (src.length ? '\n```text\n🔁 Урок-повторение · ' + nick + '\n--src "' + src.join(';') + '" --for "' + nick + '"\n```\n' : '');
  });
  if (!txt) txt = '\nЗа последние 3 недели домашек с ником ученика не было.';
  MailApp.sendEmail({ to: Session.getEffectiveUser().getEmail(), subject: '🔁 Sprich: уроки-повторения · ' + day,
    body: 'Непройденные упражнения последних уроков (по отметкам «пройдено» и сданным домашкам):\n' + txt +
      '\nФайл .md — для нового чата: «Урок-повторение для <ник>» + этот файл.\n',
    attachments: [Utilities.newBlob(md, 'text/markdown', 'Повторение_' + day + '.md')] });
}

// ===== 📡 Отчёт TURN письмом (триггер turnDaily, каждый день ~21:00) — вместо плановой задачи Claude =====
function turnDaily() {
  const u = turnUse_(), d = Utilities.formatDate(new Date(), 'Europe/Kiev', 'dd.MM.yyyy');
  let s, b;
  if (!u.ok) { s = 'Sprich Meet: отчёт TURN не получился'; b = 'Ошибка: ' + u.err + (u.err === 'CF_STATS_TOKEN' ? '\nКлюч статистики Cloudflare не вписан в свойства скрипта.' : ''); }
  else {
    const warn = u.day > 5 ? '⚠️ Тревога: за день ' + u.day + ' ГБ (порог 5 ГБ). Обычный урок через посредника — около 0,5–1,5 ГБ в час; если уроков столько не было, возможно, ссылкой на комнату пользуется кто-то чужой.\n\n' : '';
    s = (u.day > 5 ? '⚠️ ' : '') + 'TURN Cloudflare за ' + d + ': ' + u.day + ' ГБ, за месяц ' + u.month + ' ГБ';
    b = warn + 'Сегодня: ' + (u.day ? u.day + ' ГБ' : 'через посредника ничего не шло (все звонки напрямую)') + '\nЗа месяц: ' + u.month + ' ГБ из 1000 бесплатных' +
      (u.month > 800 ? ' — месяц близок к пределу, дальше $0,05 за ГБ' : '') + (u.capHit ? '\n🔴 Достигнут дневной предел ' + u.cap + ' ГБ: до полуночи TURN не выдаётся.' : '') +
      (u.rooms && u.rooms.length ? '\nПо комнатам: ' + u.rooms.map(x => x.r + ' — ' + x.gb + ' ГБ').join(', ') : '');
  }
  if (u.ok && !u.day && !u.capHit && new Date().getDay() !== 0) return;   // пустой день — письмо только по воскресеньям, чтобы не засорять почту
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), s, b);
}

function setupV22() {
  ScriptApp.getProjectTriggers().forEach(t => { if (['weeklyReport', 'turnDaily'].includes(t.getHandlerFunction())) ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('weeklyReport').timeBased().onWeekDay(ScriptApp.WeekDay.SUNDAY).atHour(19).inTimezone('Europe/Kiev').create();
  ScriptApp.newTrigger('turnDaily').timeBased().everyDays(1).atHour(21).inTimezone('Europe/Kiev').create();
  markSheet_();
  console.log('v22: триггеры созданы — weeklyReport (вс 19–20 ч), turnDaily (ежедневно 21–22 ч)');
}
