// РАЗВЁРНУТ 12.12.2026, 11:39 (развёртывание «Версия 19», описание «v23 · записи голоса ученика из Meet письмом»). ?v=1 → {v: 23}.
// Code.gs v23 (12.12.2026) — 🎙 записи голоса ученика из Sprich Meet письмом преподавателю (HANDOFF §73).
// v23 = v22 + этот блок + две точечные правки (делать поверх живого кода в редакторе Apps Script):
// 1) doPost: рядом с  if (d.type === 'mark') return json_(mark_(d));
//      if (d.type === 'rec') return json_(rec_(d));                   // v23
// 2) doGet:  if (p.v) res = { v: 23 };
// 3) «Развернуть» → «Управление развёртываниями» → ✏️ → Версия: «Новая версия» → «Развернуть» (адрес /exec прежний).
//    Новых разрешений не нужно: письма с вложениями скрипт уже шлёт (v22, weeklyReport).
// Что делает: Meet (meet.js, только учётка MEET_HOST) в конце звонка присылает записи: {type: 'rec', tok, part: '1/2' | '', items: [{file, mime, b64, ex, name, title, les, at, sec, who, room}]}.
// Скрипт кладёт их вложениями в одно письмо владельцу (до ~24 МБ на письмо; больше — Meet сам делит на части по ~12 МБ).

function rec_(d) {
  const who = markHost_(d.tok); if (!who) return { ok: false, err: 'host' };
  const items = Array.isArray(d.items) ? d.items.slice(0, 60) : []; if (!items.length) return { ok: false, err: 'empty' };
  const cl = (s, n) => String(s == null ? '' : s).replace(/[\u0000-\u001f]/g, ' ').slice(0, n);
  const mmss = s => Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2);
  let size = 0; const att = [], lines = [];
  items.forEach((x, i) => {
    const bytes = Utilities.base64Decode(String(x.b64 || '')); size += bytes.length;
    const mime = /^audio\/[\w.+-]+$/.test(String(x.mime || '')) ? String(x.mime) : 'audio/webm';
    const file = cl(x.file, 140).replace(/[\\/:*?"<>|]/g, '_') || ('zapis_' + (i + 1) + '.webm');
    att.push(Utilities.newBlob(bytes, mime, file));
    const t = +x.at ? Utilities.formatDate(new Date(+x.at), 'Europe/Kiev', 'dd.MM HH:mm') : '', sec = Math.max(0, Math.round(+x.sec || 0));
    lines.push((i + 1) + '. ' + cl(x.ex, 12) + ' ' + cl(x.name, 80) + ' — ' + mmss(sec) + (t ? ' · ' + t : '') +
      '\n   ' + cl(x.title, 140) + (x.les ? '\n   ' + SITE_URL + 'lessons/' + cl(x.les, 80).replace(/[^\w.-]/g, '') + '/' : '') + '\n   файл: ' + file);
  });
  if (size > 24 * 1024 * 1024) return { ok: false, err: 'size' };
  const stu = cl(items[0].who, 40) || cl(items[0].room, 40) || 'ученик';
  const day = Utilities.formatDate(new Date(+items[0].at || Date.now()), 'Europe/Kiev', 'dd.MM.yyyy');
  MailApp.sendEmail({ to: Session.getEffectiveUser().getEmail(),
    subject: '🎙 Sprich Meet: записи ученика ' + stu + ' · ' + day + (d.part ? ' (' + cl(d.part, 9) + ')' : ''),
    body: 'Записи голоса ученика с видеоурока (' + stu + ', ' + day + '), по упражнениям на говорение:\n\n' + lines.join('\n\n') +
      '\n\nФайлы — во вложении (.webm открывается в Chrome, VLC; .m4a — где угодно). Их можно приложить к следующему уроку для разбора ошибок.\n',
    attachments: att });
  return { ok: true, n: att.length };
}
