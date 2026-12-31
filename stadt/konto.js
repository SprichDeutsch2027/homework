import{woche}from'./fall.js?v=36';
// Прогресс города — в учётной записи ученика (тот же сервер, что у site.js; ключ lx_stadt). Вошедший ученик видит слова, места, талеры, вещи, поручения, миссии, знакомства, «Режиссёра», дело недели и свои фразы на любом устройстве.
// Слияние без потерь: облако ∪ устройство. Без входа всё остаётся в браузере, как раньше. Чужой прогресс на общем компьютере откладывается под ником до следующего входа (sd_keepst:<ник>).
const EP='https://script.google.com/macros/s/AKfycbyZrV1bz35yxbLZMEaNNCXC7BvaMmYV6dFYiTEX8qKbhrqB3rgSpaUmAg2FnjohKwxO/exec',TK='61319aa1a62c';
const G=k=>{try{return localStorage.getItem(k)}catch(e){return null}},S=(k,v)=>{try{v===null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(e){}},P=(s,d)=>{try{return s?JSON.parse(s)??d:d}catch(e){return d}};
export const wer=()=>{const a=P(G('sd_acc'),null);return a&&a.nick&&a.tok?a:null};
// ── остальная память города (поле m): ключ браузера → как сливать. Числа — больше, списки — вместе. Новая «память» города = новая строка здесь.
// Нарочно НЕ здесь: st_wahr («Моя правда» — ученику обещано «только в этом браузере»), st_alb4 (снимки, большие), st_fehl (исправленные ошибки оттуда удаляются), настройки устройства.
const mx=(a,b)=>{if(a==null)return b;if(b==null)return a;if(typeof a==='number'&&typeof b==='number')return Math.max(a,b);const A=Array.isArray(a),B=Array.isArray(b);if(A&&B)return[...new Set([...a,...b])];if(A||B||typeof a!=='object'||typeof b!=='object')return b;const o={...a};for(const k in b)o[k]=mx(o[k],b[k]);return o};
const jeTl=f=>(a,b)=>{const o={...a};for(const k in b)o[k]=k==='de'||k==='en'?o[k]&&b[k]?f(o[k],b[k]):o[k]||b[k]:mx(o[k],b[k]);return o};
// ряды чисел [раз, лучший счёт, …]: по местам, буквы (что узнали о жителе) — вместе
// цепочка событий: идёт та, что свежее; счёт пройденных — больший
const ketteM=(a,b)=>{const z=x=>Math.max(x.l||0,x.a?.t||0),n=z(b)>z(a)?b:a;return{...n,f:mx(a.f||{},b.f||{})}};
const reihe=(a,b)=>{const o={...a};for(const k in b){const x=o[k],y=b[k];o[k]=x&&y?Array.from({length:Math.max(x.length,y.length)},(_,i)=>typeof(x[i]??y[i])==='string'?[...new Set((x[i]||'')+(y[i]||''))].join(''):Math.max(x[i]||0,y[i]||0)):x||y}return o};
// дело недели: раскрытое важнее начатого, иначе — дело этой недели, иначе — кто дальше; раскрытые складываются. Повторный проход — как на этом устройстве (b)
const mFall=(a,b)=>{const ok=[...new Set([...(a.ok||[]),...(b.ok||[])])],w=woche(4),da=x=>(x.ok||[]).includes(x.nr),n=a.nr!==b.nr?(a.nr===w?a:b):da(a)!==da(b)?(da(a)?a:b):!da(a)&&(a.s||0)>(b.s||0)?a:b;return{...n,ok}};
// свои фразы: фраза та же, если совпали время и текст; повторение — которое новее, воспоминания — которых больше. Не больше 120, как в frei.js
const mFrei=(a,b)=>{const M=new Map;for(const e of[...a,...b]){const k=e.z0+'|'+e.r,x=M.get(k);if(!x){M.set(k,e);continue}const n=(e.z||0)>(x.z||0)||(e.z||0)===(x.z||0)&&(e.k||0)>(x.k||0)?e:x,g=(e.m||0)>(x.m||0)?e:x,r={...x,...n};if(g.m){r.m=g.m;r.mz=g.mz}M.set(k,r)}const L=[...M.values()].sort((x,y)=>x.z0-y.z0);while(L.length>120)L.splice(Math.max(0,L.findIndex(e=>!e.f)),1);return L};
// телефон героя: сообщения — вместе (одно и то же — которое с ответом), пришедшее сегодня второй раз не придёт
const mHandy=(a,b)=>{const M=new Map;for(const e of[...(a.L||[]),...(b.L||[])]){const x=M.get(e.id);M.set(e.id,!x?e:(e.a!=null)!==(x.a!=null)?(e.a!=null?e:x):{...x,...e})}return{d:Math.max(a.d||0,b.d||0)||undefined,z:[a.z,b.z].filter(Boolean).sort()[0],r:Math.max(a.r||0,b.r||0),u:[...new Set([...(a.u||[]),...(b.u||[])])],L:[...M.values()].sort((x,y)=>x.t-y.t).slice(-160)}};
const MK={st_handy:jeTl(mHandy),sd_miss:mx,sd_ablauf:mx,sd_nachher:mx,st_wille:mx,st_dt:mx,st_unter:jeTl(reihe),st_kette:jeTl(ketteM),st_vorfall:mx,st_regie:mx,st_ton:mx,st_bek:jeTl(reihe),st_fall:jeTl(mFall),st_frei:jeTl(mFrei),st_lx:jeTl(reihe),st_wu:mx,st_orte:mx,st_rd:mx,st_sz:mx,st_ex:mx,st_ex2:mx,st_ex3:mx,st_ex4:mx,st_ex5:mx,st_ex6:mx};
// «Мои фразы» у каждого ника свои (phrasen.js), поэтому в браузере их при смене ученика не трогаем
const mk=(k,n)=>k==='st_frei'?n&&k+':'+n:k,voll=x=>x&&typeof x==='object'&&Object.keys(x).length>0;
const mehr=n=>{const o={};for(const k in MK){const s=mk(k,n),x=s&&P(G(s),null);if(voll(x))o[k]=x}return o};
export const mM=(a={},b={})=>{const o={...a};for(const k in b)o[k]=o[k]?(MK[k]||mx)(o[k],b[k]):b[k];return o};
const KEYS=['sd_stadt','sd_taler','sd_bahn','sd_stadt_r','sd_stadt_g','sd_stadt_z','sd_leben','sd_zeit',...Object.keys(MK).filter(k=>k!=='st_frei')],leer=()=>KEYS.every(k=>!G(k));
// ── слияние
const mW=(a={},b={})=>{const o={...a};for(const k in b){const x=o[k],y=b[k];if(!x){o[k]=y;continue}const n=(y[4]||0)>(x[4]||0)||(y[4]||0)===(x[4]||0)&&y[0]>x[0]?y:x,r=[n[0],n[1],(x[2]|y[2]),x[3]||y[3]?1:0,n[4]||0];o[k]=r}return o};
const mT=(a={},b={})=>{const o={...a};for(const k in b)o[k]=o[k]?[0,1,2].map(i=>Math.max(o[k][i]||0,b[k][i]||0)):b[k];return o};
const mS=(a={},b={})=>{const o={};for(const l of['de','en']){const x=a[l],y=b[l];if(x||y)o[l]={w:mW(x?.w,y?.w),t:mT(x?.t,y?.t)}}return o};
export const mG=(a,b)=>{if(!a||!b)return a||b||null;const v={};for(const q of[a.v||{},b.v||{}])for(const k in q)v[k]=[Math.max(v[k]?.[0]||0,q[k][0]),Math.max(v[k]?.[1]||0,q[k][1])];return rechne({v,d:[...new Set([...(a.d||[]),...(b.d||[])])]})};
// кошелёк: у каждого устройства свои «заработано/потрачено», поэтому два устройства не затирают друг друга
export const rechne=a=>{let p=0,m=0;for(const k in a.v){p+=a.v[k][0];m+=a.v[k][1]}a.s=p;a.g=Math.max(0,10+p-m);return a};
const mB=(a={},b={})=>{const o={...a};for(const k in b){const x=o[k],y=b[k];o[k]=x?{...x,...y,n:Math.max(x.n||0,y.n||0),p:Math.max(x.p||0,y.p||0),s:[...new Set([...(x.s||[]),...(y.s||[])])]}:y}return o};
const auf=()=>Object.fromEntries(Object.keys(localStorage).filter(k=>/^st_auf\d+$/.test(k)).map(k=>[k,1]));
const lokal=(n=wer()?.nick.toLowerCase())=>({v:1,m:mehr(n),s:P(G('sd_stadt'),{}),g:P(G('sd_taler'),null),b:P(G('sd_bahn'),{}),a:auf(),r:P(G('sd_stadt_r'),{}),h:P(G('sd_stadt_g'),{}),z:P(G('sd_stadt_z'),{}),l:P(G('sd_leben'),{}),q:P(G('sd_zeit'),{})});
// незнакомые поля облака (их пишет более новая версия страницы) не выбрасываем
export const misch=(a,b)=>({...a,v:1,m:mM(a.m,b.m),s:mS(a.s,b.s),g:mG(a.g,b.g),b:mB(a.b,b.b),a:{...a.a,...b.a},r:mR(a.r,b.r),h:mH(a.h,b.h),z:mZ(a.z,b.z),l:mL(a.l,b.l),q:mQ(a.q,b.q)});
const mQ=(a={},b={})=>{const o={};for(const l of['de','en'])for(const q of[a?.[l]||{},b?.[l]||{}])for(const j in q)(o[l]??={})[j]=Math.max(o[l][j]||0,q[j]);return o};
// своя жизнь: выбор — тот, что новее; дни — где прожито больше
const mL=(a={},b={})=>{const o={},w=(x,y)=>!x||!y?x||y:(y.n>x.n||y.n===x.n&&y.i>x.i)?y:x;const h=(b?.h?.t_||0)>(a?.h?.t_||0)?b.h:a?.h||b?.h;if(h)o.h=h;for(const l of['de','en']){const q=w(a?.[l],b?.[l]);if(q)o[l]=q}return o};
// комната: порядок — тот, что новее; визиты Мии — сколько больше
const mZ=(a={},b={})=>{const n=(b?.t||0)>(a?.t||0)?b:a,v={};for(const q of[a?.v||{},b?.v||{}])for(const k in q)v[k]=Math.max(v[k]||0,q[k]);return n?.t?{t:n.t,v,L:n.L}:{}};
// сюжет: дальше пройденное, выборы и слова складываются
const mH=(a={},b={})=>{const o={},u=(x,y)=>[...new Set([...(x||[]),...(y||[])])];for(const l of['de','en']){const x=a[l],y=b[l];if(x||y)o[l]={s:Math.max(x?.s||0,y?.s||0),f:u(x?.f,y?.f),g:u(x?.g,y?.g),z:u(x?.z,y?.z),v:u(x?.v,y?.v)}}return o};
// маршрут дня: сегодняшний важнее, из двух сегодняшних — который дальше; счётчик не теряется
const mR=(a={},b={})=>{const o={};for(const l of['de','en']){const x=a[l],y=b[l];if(!x||!y){if(x||y)o[l]=x||y;continue}const n=y.t>x.t||y.t===x.t&&y.i>x.i?y:x;o[l]={...n,n:Math.max(x.n||0,y.n||0)}}return o};
const setz=o=>{const n_=wer()?.nick.toLowerCase();for(const k in MK){const s=mk(k,n_);if(s&&voll(o.m?.[k]))S(s,JSON.stringify(o.m[k]))}S('sd_stadt',JSON.stringify(o.s));if(o.g)S('sd_taler',JSON.stringify(o.g));if(Object.keys(o.b).length)S('sd_bahn',JSON.stringify(o.b));for(const k in o.a)S(k,'1');if(o.r&&Object.keys(o.r).length)S('sd_stadt_r',JSON.stringify(o.r));if(o.h&&Object.keys(o.h).length)S('sd_stadt_g',JSON.stringify(o.h));if(o.z&&o.z.t)S('sd_stadt_z',JSON.stringify(o.z));if(o.l&&Object.keys(o.l).length)S('sd_leben',JSON.stringify(o.l));if(o.q&&Object.keys(o.q).length)S('sd_zeit',JSON.stringify(o.q))};
// ── чей прогресс лежит в браузере
export function besitzer(){const a=wer(),n=a?a.nick.toLowerCase():'',o=G('sd_stadt_o')||'';if(o&&o!==n){if(!leer())S('sd_keepst:'+o,JSON.stringify(lokal('')));KEYS.forEach(k=>S(k,null));Object.keys(auf()).forEach(k=>S(k,null));S('sd_stadt_o',null)}
  if(n&&!o){const g=P(G('st_frei'),null);if(voll(g)){S('st_frei:'+n,JSON.stringify(MK.st_frei(P(G('st_frei:'+n),{}),g)));S('st_frei',null)}}
  if(n&&o!==n){const k=P(G('sd_keepst:'+n),null);if(k){setz(misch(lokal(),k));S('sd_keepst:'+n,null)}S('sd_stadt_o',n)}return n}
export const neuHier=()=>!!wer()&&!G('sd_stadt_c');
async function ruf(o,ms=20000){const c=new AbortController,t=setTimeout(()=>c.abort(),ms);try{const r=await fetch(EP,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify({token:TK,...o}),signal:c.signal});return JSON.parse(await r.text())}finally{clearTimeout(t)}}
let laeuft=null,noch=0,zeit=0,beimMischen=()=>{},stand='';
export const status=()=>wer()?stand||'…':'';
export const horch=f=>{beimMischen=f};
// забрать облако, слить, записать обратно. Не вышло — попробуем при следующем изменении или заходе (sd_stadt_d)
export function abgleich(){if(laeuft){noch=1;return laeuft}const a=wer();if(!a)return Promise.resolve(false);const n=a.nick.toLowerCase();return laeuft=(async()=>{try{
    const r=await ruf({type:'get',tok:a.tok,keys:['lx_stadt','lx_wd_de','lx_wd_en','lessons','lx_sd_progress']});if(!r||!r.ok){stand='!';return false}const d=r.data||{};if(wer()?.nick.toLowerCase()!==n)return false;
    // память прежнего тренажёра и уроки: на новом устройстве их ещё нет — берём копию облака
    for(const[k,c]of[['sd_wd_de','lx_wd_de'],['sd_wd_en','lx_wd_en'],['sd_lessons','lessons'],['sd_lp','lx_sd_progress']])if(!G(k)&&d[c]&&P(d[c],null))S(k,d[c]);
    const w=P(d.lx_stadt,null),m=w?misch(w,lokal()):lokal();setz(m);beimMischen(m);const s=JSON.stringify(m);S('sd_stadt_c','1');if(s!==d.lx_stadt){const q=await ruf({type:'put',tok:a.tok,key:'lx_stadt',data:s});if(!q||!q.ok){stand='!';return false}}
    S('sd_stadt_d',null);stand='✓';return true}catch(e){stand='!';return false}finally{laeuft=null;if(noch){noch=0;melde()}}})()}
// что-то изменилось: отправим через 6 секунд покоя (или сразу, если страницу прячут)
export function melde(){if(!wer())return;S('sd_stadt_d','1');clearTimeout(zeit);zeit=setTimeout(abgleich,6000)}
addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'&&G('sd_stadt_d')&&wer()){clearTimeout(zeit);abgleich()}else if(document.visibilityState==='visible'&&wer()&&stand)melde()});
addEventListener('online',()=>{if(G('sd_stadt_d'))abgleich()});
