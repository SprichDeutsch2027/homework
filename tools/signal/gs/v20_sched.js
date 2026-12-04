// Code.gs v20 (04.12.2026) — расписание видеоуроков Sprich Meet. v20 = v19 + этот блок + точечные правки ниже (делать поверх живого кода в редакторе).
// Урок = отдельная комната с временем: t — начало (мс), m — минут (15–240, по умолчанию 60), who — ник учётной записи ученика (необязательно).
// Комната урока работает только в окне: с t − 30 минут до t + m + 1 ч (exp). До окна meetOk_ её не признаёт (ни звонка, ни TURN, ни роли преподавателя),
// а GET ?room=<код> отвечает {room: false, at: t, m} — сайт показывает «Урок ещё не начался — откроется в …» и сам открывает комнату.
// После exp сервер комнату забывает; «Завершить урок» удаляет её сразу (как одноразовую, v15).
// Ученики видят только время уроков: GET ?sched=1 → {slots: [{t, m}]} (без кодов, подписей и ников). Ученик со входом — свои уроки со ссылкой: act: mine.
//
// ===== Точечные правки =====
// 1) doGet: if (p.v) res = { v: 20 };
//           + else if (p.sched) res = { slots: meetSched_() };   // v20 (вставить перед строкой else if (p.room))
// 2) meet_: первой строкой, ДО проверки meetIsHost_:
//      if (d.act === 'mine') return meetMine_(nick);              // v20: ученик со входом — свои запланированные уроки
//    после проверки meetIsHost_ (рядом с act: host / list):
//      if (d.act === 'students') return { ok: true, students: meetStudents_() };   // v20
// 3) meet_, act 'new': перед a.push(...)
//      const sc = meetSchedOf_(d); if (sc.err) return { ok: false, err: sc.err };   // v20
//    и сам push:
//      a.push(sc.t ? { c: code, lb: lb, at: Date.now(), exp: sc.exp, t: sc.t, m: sc.m, who: sc.who }
//                  : { c: code, lb: lb, at: Date.now(), exp: d.once ? Date.now() + 4 * 3600e3 : 0 });   // v15: одноразовая — 4 часа; v20: урок по расписанию
// 5) meetOk_ — окно урока (заменить функцию целиком):
//      function meetOk_(code) { const c = String(code || '').toLowerCase(), now = Date.now();
//        return /^[a-z0-9]{6,12}$/.test(c) && meetRooms_().some(r => r.c === c && (!r.t || now >= r.t - MEET_OPEN)); }
// 6) doGet, строка p.room: если комнаты нет — может, это урок, который ещё не открылся:
//      else if (p.room) res = meetOk_(p.room) ? { room: true, srv: meetSrv_(), key: meetKey_() } : meetSoon_(p.room);   // v20
// 4) meet_: + act 'sched' {code, when, m, who} — перенести урок (рядом с label/touch):
//      else if (d.act === 'sched') { const sc = meetSchedOf_(d); if (sc.err || !sc.t) return { ok: false, err: sc.err || 'when' };
//        a.forEach(r => { if (r.c === c) { r.t = sc.t; r.m = sc.m; r.who = sc.who; r.exp = sc.exp; } }); }

// ===== Sprich Meet: расписание видеоуроков (v20) =====
const MEET_OPEN = 30 * 60000;          // комната урока открывается за 30 минут до начала
function meetSoon_(code) {             // ?room для урока, который ещё не открылся: {room: false, at, m}; иначе {room: false}
  const c = String(code || '').toLowerCase(), r = meetRooms_().filter(x => x.c === c && x.t)[0];
  return r ? { room: false, at: r.t, m: r.m || 60 } : { room: false };
}
function meetSchedOf_(d) {             // время урока из запроса преподавателя: {} — без времени, {err} — ошибка
  if (d.when == null || d.when === '') return {};
  const t = Math.round(+d.when), now = Date.now(), m = Math.max(15, Math.min(240, Math.round(+d.m || 60)));
  if (!(t > now - 3600e3 && t < now + 400 * 86400e3)) return { err: 'when' };
  let who = '';
  if (d.who) { const row = accRow_(d.who); if (!row) return { err: 'who' }; who = String(accSheet_().getRange(row, 1).getValue()).replace(/^'/, ''); }
  return { t: t, m: m, who: who, exp: t + m * 60000 + 3600e3 };
}
function meetSched_() {                // GET ?sched=1: только время ближайших уроков (с часу назад), не больше 80
  const now = Date.now();
  return meetRooms_().filter(r => r.t && r.t + (r.m || 60) * 60000 > now - 3600e3).sort((a, b) => a.t - b.t).slice(0, 80).map(r => ({ t: r.t, m: r.m || 60 }));
}
function meetMine_(nick) {             // act: mine — уроки этого ученика: код комнаты и время
  const k = accKey_(nick), now = Date.now();
  return { ok: true, rooms: meetRooms_().filter(r => r.t && r.who && accKey_(r.who) === k && r.t + (r.m || 60) * 60000 > now - 3600e3)
    .sort((a, b) => a.t - b.t).map(r => ({ c: r.c, t: r.t, m: r.m || 60 })) };
}
function meetStudents_() {             // act: students (только преподаватель) — ники учётных записей, недавние сверху
  const sh = accSheet_(), n = sh.getLastRow() - 1; if (n < 1) return [];
  const h = accKey_(PropertiesService.getScriptProperties().getProperty('MEET_HOST') || '');
  return sh.getRange(2, 1, n, 6).getValues()
    .map(r => ({ n: String(r[0]).replace(/^'/, ''), k: String(r[1]).replace(/^'/, ''), at: r[5] instanceof Date ? r[5].getTime() : 0 }))
    .filter(x => x.n && x.k !== h).sort((a, b) => b.at - a.at).slice(0, 500).map(x => ({ n: x.n, at: x.at }));
}
// Проверка в редакторе: в логах — ближайшие уроки (время) и число учеников в списке
function testSched() { console.log(JSON.stringify(meetSched_()), 'учеников:', meetStudents_().length); }
