/* Склад картинок и людей города — Cloudflare (30.12.2026): stadt/o и stadt/p лежат в ветке «bilder», отдаёт их воркер sprich-audio (tools/audio/worker.js).
   SDX(путь) — адрес на складе; SDX.roh(путь) — запасной (та же ветка прямо с GitHub). Новые картинки: python3 tools/stadt/bilder.py --push (версия BV растёт сама). */
(()=>{const BV=2,A='https://sprich-audio.crwtg8whw4.workers.dev/',B='https://raw.githubusercontent.com/SprichDeutsch2027/homework/bilder/',M=/^stadt\/[op]\//,lokal=/^(localhost|127\.|0\.0)/.test(location.hostname);let host=lokal?'':A;
try{if(host&&+localStorage.getItem('st_lager')>Date.now())host=B}catch(e){}
const mit=(h,p)=>h+p+(/\?/.test(p)?'&':'?')+'b='+BV;window.SDX=p=>host&&M.test(p)?mit(host,p):p;SDX.roh=p=>lokal||!M.test(p)?'':mit(B,p);
// склад молчит — на час переходим на запасной адрес
if(host===A)fetch(mit(A,'stadt/o/gasse_k.webp'),{signal:AbortSignal.timeout?.(6000)}).then(r=>{if(!r.ok)throw 0}).catch(()=>{host=B;try{localStorage.setItem('st_lager',Date.now()+36e5)}catch(e){}})})();
