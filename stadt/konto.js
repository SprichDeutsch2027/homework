// Прогресс города — в учётной записи ученика (тот же сервер, что у site.js; ключ lx_stadt). Вошедший ученик видит слова, места, талеры, вещи и поручения на любом устройстве.
// Слияние без потерь: облако ∪ устройство. Без входа всё остаётся в браузере, как раньше. Чужой прогресс на общем компьютере откладывается под ником до следующего входа (sd_keepst:<ник>).
const EP='https://script.google.com/macros/s/AKfycbyZrV1bz35yxbLZMEaNNCXC7BvaMmYV6dFYiTEX8qKbhrqB3rgSpaUmAg2FnjohKwxO/exec',TK='61319aa1a62c';
const G=k=>{try{return localStorage.getItem(k)}catch(e){return null}},S=(k,v)=>{try{v===null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(e){}},P=(s,d)=>{try{return s?JSON.parse(s)??d:d}catch(e){return d}};
export const wer=()=>{const a=P(G('sd_acc'),null);return a&&a.nick&&a.tok?a:null};
const KEYS=['sd_stadt','sd_taler','sd_bahn','sd_stadt_r','sd_stadt_g','sd_stadt_z','sd_leben','sd_zeit'],leer=()=>KEYS.every(k=>!G(k));
// ── слияние
const mW=(a={},b={})=>{const o={...a};for(const k in b){const x=o[k],y=b[k];if(!x){o[k]=y;continue}const n=(y[4]||0)>(x[4]||0)||(y[4]||0)===(x[4]||0)&&y[0]>x[0]?y:x,r=[n[0],n[1],(x[2]|y[2]),x[3]||y[3]?1:0,n[4]||0];o[k]=r}return o};
const mT=(a={},b={})=>{const o={...a};for(const k in b)o[k]=o[k]?[0,1,2].map(i=>Math.max(o[k][i]||0,b[k][i]||0)):b[k];return o};
const mS=(a={},b={})=>{const o={};for(const l of['de','en']){const x=a[l],y=b[l];if(x||y)o[l]={w:mW(x?.w,y?.w),t:mT(x?.t,y?.t)}}return o};
export const mG=(a,b)=>{if(!a||!b)return a||b||null;const v={};for(const q of[a.v||{},b.v||{}])for(const k in q)v[k]=[Math.max(v[k]?.[0]||0,q[k][0]),Math.max(v[k]?.[1]||0,q[k][1])];return rechne({v,d:[...new Set([...(a.d||[]),...(b.d||[])])]})};
// кошелёк: у каждого устройства свои «заработано/потрачено», поэтому два устройства не затирают друг друга
export const rechne=a=>{let p=0,m=0;for(const k in a.v){p+=a.v[k][0];m+=a.v[k][1]}a.s=p;a.g=Math.max(0,10+p-m);return a};
const mB=(a={},b={})=>{const o={...a};for(const k in b){const x=o[k],y=b[k];o[k]=x?{...x,...y,n:Math.max(x.n||0,y.n||0),p:Math.max(x.p||0,y.p||0),s:[...new Set([...(x.s||[]),...(y.s||[])])]}:y}return o};
const auf=()=>Object.fromEntries(Object.keys(localStorage).filter(k=>/^st_auf\d+$/.test(k)).map(k=>[k,1]));
const lokal=()=>({v:1,s:P(G('sd_stadt'),{}),g:P(G('sd_taler'),null),b:P(G('sd_bahn'),{}),a:auf(),r:P(G('sd_stadt_r'),{}),h:P(G('sd_stadt_g'),{}),z:P(G('sd_stadt_z'),{}),l:P(G('sd_leben'),{}),q:P(G('sd_zeit'),{})});
const misch=(a,b)=>({v:1,s:mS(a.s,b.s),g:mG(a.g,b.g),b:mB(a.b,b.b),a:{...a.a,...b.a},r:mR(a.r,b.r),h:mH(a.h,b.h),z:mZ(a.z,b.z),l:mL(a.l,b.l),q:mQ(a.q,b.q)});
const mQ=(a={},b={})=>{const o={};for(const l of['de','en'])for(const q of[a?.[l]||{},b?.[l]||{}])for(const j in q)(o[l]??={})[j]=Math.max(o[l][j]||0,q[j]);return o};
// своя жизнь: выбор — тот, что новее; дни — где прожито больше
const mL=(a={},b={})=>{const o={},w=(x,y)=>!x||!y?x||y:(y.n>x.n||y.n===x.n&&y.i>x.i)?y:x;const h=(b?.h?.t_||0)>(a?.h?.t_||0)?b.h:a?.h||b?.h;if(h)o.h=h;for(const l of['de','en']){const q=w(a?.[l],b?.[l]);if(q)o[l]=q}return o};
// комната: порядок — тот, что новее; визиты Мии — сколько больше
const mZ=(a={},b={})=>{const n=(b?.t||0)>(a?.t||0)?b:a,v={};for(const q of[a?.v||{},b?.v||{}])for(const k in q)v[k]=Math.max(v[k]||0,q[k]);return n?.t?{t:n.t,v,L:n.L}:{}};
// сюжет: дальше пройденное, выборы и слова складываются
const mH=(a={},b={})=>{const o={},u=(x,y)=>[...new Set([...(x||[]),...(y||[])])];for(const l of['de','en']){const x=a[l],y=b[l];if(x||y)o[l]={s:Math.max(x?.s||0,y?.s||0),f:u(x?.f,y?.f),g:u(x?.g,y?.g),z:u(x?.z,y?.z),v:u(x?.v,y?.v)}}return o};
// маршрут дня: сегодняшний важнее, из двух сегодняшних — который дальше; счётчик не теряется
const mR=(a={},b={})=>{const o={};for(const l of['de','en']){const x=a[l],y=b[l];if(!x||!y){if(x||y)o[l]=x||y;continue}const n=y.t>x.t||y.t===x.t&&y.i>x.i?y:x;o[l]={...n,n:Math.max(x.n||0,y.n||0)}}return o};
const setz=o=>{S('sd_stadt',JSON.stringify(o.s));if(o.g)S('sd_taler',JSON.stringify(o.g));if(Object.keys(o.b).length)S('sd_bahn',JSON.stringify(o.b));for(const k in o.a)S(k,'1');if(o.r&&Object.keys(o.r).length)S('sd_stadt_r',JSON.stringify(o.r));if(o.h&&Object.keys(o.h).length)S('sd_stadt_g',JSON.stringify(o.h));if(o.z&&o.z.t)S('sd_stadt_z',JSON.stringify(o.z));if(o.l&&Object.keys(o.l).length)S('sd_leben',JSON.stringify(o.l));if(o.q&&Object.keys(o.q).length)S('sd_zeit',JSON.stringify(o.q))};
// ── чей прогресс лежит в браузере
export function besitzer(){const a=wer(),n=a?a.nick.toLowerCase():'',o=G('sd_stadt_o')||'';if(o&&o!==n){if(!leer())S('sd_keepst:'+o,JSON.stringify(lokal()));KEYS.forEach(k=>S(k,null));Object.keys(auf()).forEach(k=>S(k,null));S('sd_stadt_o',null)}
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
