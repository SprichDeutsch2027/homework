/* 22.12.2026: украинский перевод там, где в словаре words/data/tr2 есть только русский (каждое четвёртое слово).
   node tools/tr_uk_fill.js [de|en] [--write]   — по словам русского перевода через ruuk.js; незнакомое слово → значение не трогаем.
   «≈» — перевод получен автоматически с русского (на выборке верно ≈ 9 из 10). Запускать после tools/tr_build.py. */
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..");
const M = require(path.join(R, "morph.js")), K = require(path.join(R, "ruuk.js"));
/* вручную: частые слова, где и русский перевод словаря был неверный или ruuk.js не справился — [ru, uk] */
const FIX = { de: { Sehen: ["зрение; видеть", "зір; бачити"], "übrig": ["остальной, оставшийся", "решта, що залишився"], "zerstört": ["разрушенный", "зруйнований"], gelernt: ["выученный; квалифицированный", "вивчений; кваліфікований"],
  "Kämpfen": ["борьба; бороться", "боротьба; боротися"], integriert: ["интегрированный, встроенный", "інтегрований, вбудований"], definiert: ["определённый", "визначений"], angepasst: ["приспособленный, адаптированный", "пристосований, адаптований"],
  "Gießen": ["полив, поливать", "поливання, поливати"], "stoßen": ["толкать, ударять", "штовхати, ударяти"], "gänzlich": ["полностью, совершенно", "цілком, зовсім"], "unverändert": ["без изменений", "без змін, незмінний"], verbrannt: ["сгоревший", "згорілий"],
  qualifiziert: ["квалифицированный", "кваліфікований"], Duschen: ["душ, принимать душ", "душ, приймати душ"], lose: ["незакреплённый, свободный", "незакріплений, вільний"], viermal: ["четыре раза", "чотири рази"], verkleidet: ["переодетый", "переодягнений"],
  kontaktieren: ["связаться (с кем-то)", "зв'язатися (з кимось)"], kippen: ["опрокидывать, наклонять", "перекидати, нахиляти"], "gefärbt": ["окрашенный", "пофарбований"], Zuwachs: ["прирост", "приріст"], Vermeidung: ["избежание", "уникнення"],
  Sprecherin: ["диктор (ж.), представительница", "дикторка, речниця"], Anlauf: ["разбег; попытка", "розбіг; спроба"], geordnet: ["упорядоченный", "упорядкований"], angefertigt: ["изготовленный", "виготовлений"], Demo: ["демонстрация", "демонстрація"],
  Serenade: ["серенада", "серенада"], Septum: ["перегородка", "перетинка"], Hoax: ["мистификация, обман", "містифікація, обман"], Windows: ["Windows", "Windows"], netto: ["нетто", "нетто"], schichten: ["укладывать слоями", "складати шарами"] }, en: {} };
const J = p => { try { return JSON.parse(fs.readFileSync(path.join(R, p), "utf8")) } catch (e) { return null } };
const env = { M, load: async (tl, f) => J(`words/data/mo/${tl}/${f}.json`), dload: async f => J(`words/data/ruuk/${f}.json`) };
(async () => {
  for (const tl of [process.argv[2] || "de"]) {
    const dir = path.join(R, "words/data/tr2", tl); let need = 0, done = 0; const out = [], miss = [];
    for (const f of fs.readdirSync(dir).filter(f => /^l\d+\.json$/.test(f))) {
      const D = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")); let ch = 0;
      for (const k of Object.keys(D)) { const e = D[k]; if (!e || !e[1] || e[2]) continue; need++;
        const fx = (FIX[tl] || {})[e[0]]; if (fx) { e[1] = fx[0]; e[2] = fx[1]; ch++; done++; continue }
        const ok = [];
        for (const p of e[1].split(/([;,]\s*)/)) { if (/^[;,]\s*$/.test(p) || !p.trim()) continue; const r = await K.translate(p.trim(), env).catch(() => null);
          if (r && r.uk && !(r.unk || []).length && !/[ыэёъ]/i.test(r.uk)) ok.push(r.uk.trim().replace(/[.]$/, "")) }
        const uk = [...new Set(ok.map(x => /^[А-ЯІЇЄҐ]/.test(e[1]) ? x : /^[A-ZА-Я]{2}/.test(x) || /^[A-Z]/.test(x) ? x : x[0].toLowerCase() + x.slice(1)))].join(", ");
        if (uk) { e[2] = "≈ " + uk; ch++; done++; out.push([e[3] || 0, e[0], e[1], uk]) } else miss.push([e[3] || 0, e[0], e[1]]) }
      if (ch && process.argv.includes("--write")) fs.writeFileSync(path.join(dir, f), JSON.stringify(D));
    }
    console.log(tl, "без украинского:", need, "заполнено:", done);
    fs.writeFileSync(`/tmp/t/fill_${tl}.json`, JSON.stringify({ out, miss }));
  }
})();
