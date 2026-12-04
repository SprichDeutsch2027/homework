const vm=require("vm"),fs=require("fs");
const props={CF_TURN_ID:"id1",CF_TURN_TOKEN:"tk",CF_STATS_TOKEN:"st"}; const cache={}; const mails=[]; const calls=[];
let gql={data:{viewer:{accounts:[{day:[{sum:{egressBytes:1.5e9}}],month:[{sum:{egressBytes:7.25e9}}],rooms:[{dimensions:{customIdentifier:"r_nx9bx984"},sum:{egressBytes:1.2e9}},{dimensions:{customIdentifier:"t_nx9bx984"},sum:{egressBytes:3e8}}]}]}}};
let rejectTag=false;
const resp=(code,obj)=>({getResponseCode:()=>code,getContentText:()=>JSON.stringify(obj)});
const ctx={console,JSON,Date,Math,String,Array,Object,encodeURIComponent,
 PropertiesService:{getScriptProperties:()=>({getProperty:k=>props[k]??null,setProperty:(k,v)=>props[k]=v})},
 CacheService:{getScriptCache:()=>({get:k=>cache[k]??null,put:(k,v)=>cache[k]=v,remove:k=>delete cache[k]})},
 UrlFetchApp:{fetch:(u,o)=>{calls.push([u,JSON.parse(o.payload)]); if(/graphql/.test(u)) return resp(200,gql); const b=JSON.parse(o.payload); if(rejectTag&&b.customIdentifier) return resp(400,{e:1});
   return resp(201,{iceServers:[{urls:["stun:stun.cloudflare.com:3478","stun:stun.cloudflare.com:53"]},{urls:["turn:turn.cloudflare.com:3478?transport=udp","turn:turn.cloudflare.com:53?transport=udp"],username:"u"+calls.length,credential:"c"}]})}},
 Utilities:{formatDate:(d,tz,f)=>{const k=new Date(d.getTime()+2*3600e3).toISOString(); if(f==='yyyy-MM-dd') return k.slice(0,10); if(f==='yyyy-MM-dd HH:mm') return k.slice(0,16).replace('T',' ');
   if(f.startsWith("yyyy-MM-dd'T'")) return k.slice(0,10)+"T00:00:00+02:00"; if(f.startsWith("yyyy-MM-01")) return k.slice(0,8)+"01T00:00:00+02:00"; return k}},
 MailApp:{sendEmail:(...a)=>mails.push(a)}, Session:{getEffectiveUser:()=>({getEmail:()=>"me@x"})}};
vm.createContext(ctx); vm.runInContext(fs.readFileSync("v19_turn.js","utf8"),ctx);
const r=[];const ok=(n,v)=>r.push((v?"✓ ":"✗ ")+n);
let a=ctx.turn_("r_nx9bx984"), b=ctx.turn_("r_nx9bx984");
ok("пароль выдан, порт 53 убран", a.ice && a.ice.length===1 && a.ice[0].urls.length===1);
ok("каждому свой пароль", a.ice[0].username!==b.ice[0].username);
const gen=calls.filter(c=>!/graphql/.test(c[0]));
ok("ttl 2 ч и метка", gen[0][1].ttl===7200 && gen[0][1].customIdentifier==="r_nx9bx984");
rejectTag=true; const c2=ctx.turn_("r_zz"); ok("метку не приняли — без метки", c2.ice && calls.slice(-1)[0][1].customIdentifier===undefined); rejectTag=false;
const u=ctx.turnUse_(); ok("учёт: 1.5 ГБ сегодня, 7.25 месяц", u.ok && u.day===1.5 && u.month===7.25);
ok("коды комнат обрезаны", JSON.stringify(u.rooms)==='[{"r":"ученик nx9…","gb":1.2},{"r":"преп. nx9…","gb":0.3}]');
const q=calls.find(c=>/graphql/.test(c[0]))[1].query; ok("запрос: сутки с полуночи по Киеву", /datetimeMinute_geq: "\d{4}-\d\d-\d\dT22:00:00.000Z"/.test(q));
for(let i=0;i<60;i++) ctx.turn_("r_flood"); ok("61-й пароль в час на метку — нет", ctx.turn_("r_flood").many===true);
delete cache.turn_use; gql.data.viewer.accounts[0].day[0].sum.egressBytes=25e9;
ok("предел 20 ГБ — пароли не выдаются", ctx.turn_("r_nx9bx984").cap===true);
ctx.turn_("r_other"); ok("письмо о пределе — один раз", mails.length===1);
props.CF_DAY_CAP_GB="30"; delete cache.turn_use; ok("предел из свойства 30 ГБ", !!ctx.turn_("r_x1").ice);
delete props.CF_STATS_TOKEN; delete cache.turn_use; ok("нет ключа статистики — пароли всё равно выдаются", !!ctx.turn_("r_x2").ice && ctx.turnUse_().err==="CF_STATS_TOKEN");
cache['mlive_nx9bx984']="1"; ok("meetLive_", ctx.meetLive_("NX9BX984") && !ctx.meetLive_("other1"));
console.log(r.join("\n"));
