// Слияние прогресса города между устройствами. Сервер подставной, в сеть ничего не уходит. node tools/stadt/konto_test.mjs
import assert from'node:assert/strict';
const geraet=(o={})=>{const s=Object.create({getItem(k){return Object.hasOwn(this,k)?this[k]:null},setItem(k,v){this[k]=String(v)},removeItem(k){delete this[k]}});for(const k in o)s[k]=typeof o[k]==='string'?o[k]:JSON.stringify(o[k]);return s};
let LS=geraet(),netz=true,puts=0;const DB={};
Object.defineProperty(globalThis,'localStorage',{get:()=>LS,configurable:true});globalThis.addEventListener=()=>{};globalThis.document={visibilityState:'visible'};
globalThis.fetch=async(u,{body})=>{if(!netz)throw Error('нет сети');const d=JSON.parse(body);let r={ok:true};if(d.type==='get')r.data=Object.fromEntries(d.keys.filter(k=>DB[d.tok+k]).map(k=>[k,DB[d.tok+k]]));else{assert.equal(d.type,'put');assert.equal(d.key,'lx_stadt');DB[d.tok+d.key]=d.data;puts++}return{text:async()=>JSON.stringify(r)}};
const K=await import('../../stadt/konto.js'),{woche}=await import('../../stadt/fall.js');
const nick=n=>({nick:n,tok:n}),J=k=>JSON.parse(LS.getItem(k)||'null'),sync=async d=>{LS=d;K.besitzer();assert.equal(await K.abgleich(),netz)};
let n=0;const t=async(name,f)=>{await f();n++;console.log('✓',name)};
const w=woche(4),fr=(z0,r,x={})=>({z0,z:z0,q:['F?','',''],r,t:r+'!',f:1,k:0,d:z0+5,w:'Mia',...x});

const A=geraet({sd_acc:nick('Olha'),sd_miss:{de:{m1:3,m2:1}},sd_ablauf:{de:{brot:2}},st_wille:{de:{geh_park:4}},st_vorfall:{de:{hund:1}},st_regie:{de:{n:2,w:['rot','blau']}},
  st_bek:{_q:3,de:{'male-1':[5,'BL',0],'male-2':[1,'']}},st_fall:{de:{nr:w,s:3,f:2,ok:[(w+1)%4]}},'st_frei:olha':{de:[fr(1,'a',{k:2,z:50,d:99}),fr(2,'b',{m:2,mz:70})]},st_lx:{de:{villa:[1,9]}},st_orte:['de1'],st_wu:{de:[0,1]},st_wahr:{de:{x:1}},'st_wahr:olha':{de:{geheim:1}},st_alb4:[{d:'bild'}],st_fehl:[{tl:'de',f:'x',r:'y',n:1}]});
const B=geraet({sd_acc:nick('Olha'),sd_miss:{de:{m1:1,m3:2},en:{m1:2}},sd_ablauf:{de:{brot:3,arzt:1}},st_wille:{de:{geh_park:1,sag_hallo:1}},st_vorfall:{de:{rad:2}},st_regie:{de:{n:1,w:['blau','gelb']}},
  st_bek:{_q:1,de:{'male-1':[2,'HD',1],'fem-3':[1,'T',0]}},st_fall:{de:{nr:w,s:1,f:0,ok:[(w+2)%4]}},'st_frei:olha':{de:[fr(1,'a',{m:1,mz:60}),fr(3,'c')],en:[fr(4,'d')]},st_lx:{de:{villa:[2,4]}},st_orte:['de2'],st_wu:{de:[1,2]}});

await t('два устройства: ничего не потеряно, оба видят одно и то же',async()=>{
  await sync(A);await sync(B);await sync(A);
  for(const d of[A,B]){LS=d;
    assert.deepEqual(J('sd_miss'),{de:{m1:3,m2:1,m3:2},en:{m1:2}});assert.deepEqual(J('sd_ablauf'),{de:{brot:3,arzt:1}});
    assert.deepEqual(J('st_wille'),{de:{geh_park:4,sag_hallo:1}});assert.deepEqual(J('st_vorfall'),{de:{hund:1,rad:2}});
    assert.equal(J('st_regie').de.n,2);assert.deepEqual(J('st_regie').de.w.sort(),['blau','gelb','rot']);
    const b=J('st_bek');assert.equal(b._q,3);assert.deepEqual([b.de['male-1'][0],[...b.de['male-1'][1]].sort().join(''),b.de['male-1'][2]],[5,'BDHL',1]);assert.deepEqual(Object.keys(b.de).sort(),['fem-3','male-1','male-2']);
    const f=J('st_fall').de;assert.deepEqual([f.nr,f.s,f.f,f.ok.length],[w,3,2,2]);
    const p=J('st_frei:olha');assert.deepEqual(p.de.map(e=>e.r),['a','b','c']);assert.deepEqual([p.de[0].k,p.de[0].d,p.de[0].m,p.de[0].mz],[2,99,1,60]);assert.equal(p.de[1].m,2);assert.equal(p.en.length,1);
    assert.deepEqual(J('st_lx').de.villa,[2,9]);assert.deepEqual(J('st_orte').sort(),['de1','de2']);assert.deepEqual(J('st_wu').de.sort(),[0,1,2])}});
await t('повторное слияние ничего не меняет и не пишет зря',async()=>{const p=puts,c=DB.Olhalx_stadt;await sync(A);await sync(B);await sync(A);assert.equal(puts,p);assert.equal(DB.Olhalx_stadt,c)});
await t('«только в этом браузере», снимки и ошибки в облако не уходят',()=>{assert.doesNotMatch(DB.Olhalx_stadt,/geheim|st_wahr|bild|st_alb4|st_fehl/);LS=A;assert.ok(J('st_wahr:olha'))});
await t('новое устройство получает всё',async()=>{const C=geraet({sd_acc:nick('Olha')});await sync(C);assert.equal(J('sd_miss').de.m1,3);assert.equal(J('st_frei:olha').de.length,3);assert.equal(J('st_bek').de['male-1'][0],5)});
await t('дело недели: раскрытое не «открывается» снова из старой записи облака',async()=>{LS=A;const o=J('st_fall');o.de={nr:w,s:0,f:0,ok:[...o.de.ok,w]};A.setItem('st_fall',JSON.stringify(o));await sync(A);assert.equal(J('st_fall').de.s,0);assert.ok(J('st_fall').de.ok.includes(w));await sync(B);assert.equal(J('st_fall').de.s,0);
  const m=K.mM({st_fall:{de:{nr:(w+3)%4,s:4,f:0,ok:[]}}},{st_fall:{de:{nr:w,s:1,f:0,ok:[]}}});assert.equal(m.st_fall.de.nr,w)});
await t('общий компьютер: чужое убрано и возвращается хозяину',async()=>{LS=B;B.setItem('sd_acc',JSON.stringify(nick('Petro')));await sync(B);assert.equal(J('sd_miss'),null);assert.equal(J('st_bek'),null);assert.equal(J('st_frei:petro'),null);assert.doesNotMatch(DB.Petrolx_stadt,/"m1"|male-1/);
  B.setItem('sd_miss',JSON.stringify({de:{p9:1}}));await sync(B);B.setItem('sd_acc',JSON.stringify(nick('Olha')));netz=false;await sync(B);netz=true;assert.equal(J('sd_miss').de.m1,3);assert.equal(J('sd_miss').de.p9,undefined);assert.equal(J('st_frei:olha').de.length,3)});
await t('гость зарегистрировался: его фразы и миссии остаются с ним',async()=>{const G=geraet({st_frei:{de:[fr(7,'g')]},sd_miss:{de:{m5:2}}});LS=G;K.besitzer();G.setItem('sd_acc',JSON.stringify(nick('Ihor')));await sync(G);assert.equal(J('st_frei'),null);assert.equal(J('st_frei:ihor').de[0].r,'g');assert.match(DB.Ihorlx_stadt,/m5/)});
await t('старая запись облака (без поля m) и поля более новой версии',async()=>{DB.Altlx_stadt=JSON.stringify({v:1,s:{},g:null,b:{},a:{},zukunft:{x:1},m:{st_neu:{q:1}}});const D=geraet({sd_acc:nick('Alt'),sd_miss:{de:{m1:1}}});await sync(D);const c=JSON.parse(DB.Altlx_stadt);assert.deepEqual([c.zukunft.x,c.m.st_neu.q,c.m.sd_miss.de.m1],[1,1,1]);assert.equal(D.getItem('st_neu'),null);
  DB.Ohnelx_stadt=JSON.stringify({v:1,s:{},g:null,b:{},a:{}});const E=geraet({sd_acc:nick('Ohne'),st_wille:{de:{a:1}}});await sync(E);assert.equal(JSON.parse(DB.Ohnelx_stadt).m.st_wille.de.a,1)});
await t('фраз не больше 120: первыми уходят старые без ошибок',()=>{const L=(a,f)=>Array.from({length:80},(_,i)=>fr(a+i,'s'+(a+i),{f})),m=K.mM({st_frei:{de:L(1000,0)}},{st_frei:{de:L(2000,1)}}).st_frei.de;assert.equal(m.length,120);assert.equal(m.filter(e=>e.f).length,80);assert.equal(m[0].z0,1040)});
await t('размер при полной игре',()=>{const x=Object.fromEntries(Array.from({length:300},(_,i)=>['aufgabe_nr_'+i,3])),q='Was machst du am liebsten am Wochenende, wenn das Wetter schön ist?',F=Array.from({length:120},(_,i)=>fr(1.79e12+i,'Am Wochenende gehe ich gern mit meine Freunde in der Park und wir spielen zusammen Fussball. '+i,{q:[q,q,q]})),b=Object.fromEntries(Array.from({length:100},(_,i)=>['female-adult-'+i,[20,'BLHTD',3]]));
  const s=JSON.stringify({sd_miss:{de:x,en:x},sd_ablauf:{de:x,en:x},st_wille:{de:x,en:x},st_vorfall:{de:x,en:x},st_bek:{de:b,en:b},st_frei:{de:F,en:F}}).length;console.log('  поле m ≈',Math.round(s/1024),'КБ');assert.ok(s<400e3)});
console.log(n,'проверок — всё верно');process.exit(0);
