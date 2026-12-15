// Code.gs v25 — РАЗВЁРНУТ 15.12.2026, 18:28 (развёртывание «Версия 21», описание «v25 · вечерний отчёт Sprich-Kern по ученикам», адрес /exec прежний). Внёс Claude через редактор Apps Script по поручению преподавателя. Проверено: ?v=1 → {v: 25}; POST kernmail с чужим ключом → {ok: false, err: "key"}.
// Code.gs v25 (15.12.2026) — 🧠 Sprich-Kern: вечерний отчёт по ученикам письмом (по просьбе преподавателя).
// v25 = v24 + этот блок + две точечные правки:
// 1) doPost: рядом с  if (d.type === 'rec') return json_(rec_(d));
//      if (d.type === 'kernmail') return json_(kernMail_(d));          // v25
// 2) doGet:  if (p.v) res = { v: 25 };
// 3) Новая версия развёртывания (адрес /exec прежний). Новых разрешений не нужно (письма с вложениями скрипт уже шлёт).
// Что делает: «слух» Sprich-Kern на Mac преподавателя (~/SprichSignal/kern/hear.py) после вечернего разбора (21:30) присылает
// {type: 'kernmail', key, day, subject, text, files: [{name, text}]} — key = свойство скрипта MEET_SRV_KEY (тот же ключ, что у Sprich Signal).
// Скрипт шлёт одно письмо владельцу: текст — сводка по ученикам, вложения — отчёт .md по каждому ученику.

function kernMail_(d) {
  const key = PropertiesService.getScriptProperties().getProperty('MEET_SRV_KEY');
  if (!key || String(d.key || '') !== key) return { ok: false, err: 'key' };
  const cl = (s, n) => String(s == null ? '' : s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ' ').slice(0, n);
  const files = (Array.isArray(d.files) ? d.files : []).slice(0, 20).map((f, i) =>
    Utilities.newBlob(cl(f.text, 400000), 'text/markdown', cl(f.name, 90).replace(/[\\/:*?"<>|]/g, '_') || ('otchet_' + (i + 1) + '.md')));
  MailApp.sendEmail({ to: Session.getEffectiveUser().getEmail(),
    subject: cl(d.subject, 180) || ('🧠 Sprich-Kern: ученики за ' + cl(d.day, 10)),
    body: cl(d.text, 60000) || 'Отчёт — во вложениях.', attachments: files });
  return { ok: true, n: files.length };
}

// Проверка в редакторе: в логах {ok: true} и письмо «🧠 Sprich-Kern: проверка» на вашей почте.
function testKernMail() {
  const key = PropertiesService.getScriptProperties().getProperty('MEET_SRV_KEY');
  console.log(JSON.stringify(kernMail_({ key: key, day: 'тест', subject: '🧠 Sprich-Kern: проверка', text: 'Проверка письма вечернего отчёта.', files: [{ name: 'proverka.md', text: '# Проверка\n' }] })));
}
