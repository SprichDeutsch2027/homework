const fs = require("fs"), path = require("path"), R = require("path").join(__dirname, "..", "..");
const src = fs.readFileSync(path.join(R, "site.js"), "utf8"), code = src.slice(src.indexOf("/*TR{"), src.indexOf("/*}TR*/"));
const fetch = async u => { const p = path.join(R, u.replace(/^\/homework\//, "").split("?")[0]); return fs.existsSync(p) ? { ok: true, json: async () => JSON.parse(fs.readFileSync(p, "utf8")) } : { ok: false } };
const trLook = new Function("BASE", "fetch", code + "\nreturn trLook;")("/homework/", fetch);
(async () => {
  const tl = process.argv[2], L = JSON.parse(fs.readFileSync(`/tmp/tr_audit/forms_${tl}.json`, "utf8")), out = [];
  for (const [w, s, n] of L) { let r = null; try { r = await trLook(w, tl, s) } catch (e) { r = { err: String(e) } }
    out.push([w, n, s, r ? r.lem || "" : "", r && r.tr ? r.tr.ru || "" : "", r && r.tr ? r.tr.uk || "" : "", r && r.part ? 1 : 0, r && r.name ? 1 : 0]) }
  fs.writeFileSync(`/tmp/tr_audit/res_${tl}.json`, JSON.stringify(out));
  console.log(tl, out.length, out.filter(x => !x[4]).length, "без перевода");
})();
