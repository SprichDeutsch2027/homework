// Записи нового голоса: words/audio/host.json (адрес) + words/audio/<язык>/v5.json (список). Нет записи — тишина, рот двигается по тексту.
const A='words/audio/',L={};let H='',B='',v='';
const key=s=>String(s||'').replace(/<[^>]+>/g,'').replace(/[„“”"«»]/g,'').replace(/\s+/g,' ').trim().toLowerCase();
function voH(str){let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<str.length;i++){const c=str.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}a=Math.imul(a^(a>>>16),2246822507)^Math.imul(b^(b>>>13),3266489909);b=Math.imul(b^(b>>>16),2246822507)^Math.imul(a^(a>>>13),3266489909);return(4294967296*(2097151&b)+(a>>>0)).toString(36)}
export async function bereit(tl){if(L[tl])return;const[h,l]=await Promise.all([fetch(A+'host.json').then(r=>r.json()).catch(()=>null),fetch(A+tl+'/v5.json').then(r=>r.json()).catch(()=>[])]);if(h){H=(h.u||'').replace(/\/?$/,'/');B=(h.b||'').replace(/\/?$/,'/');v=h.v?'?v='+h.v:''}L[tl]=new Set(l)}
export const hat=(tl,t)=>!!(L[tl]&&L[tl].has('ex/'+voH(key(t))));
let au=null,ende=null;export const laeuft=()=>!!(au&&!au.paused&&!au.ended);export const still=()=>{if(au){au.pause();au=null}if(ende){const e=ende;ende=null;e()}};
export function entsperr(){try{const a=new Audio('data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=');a.play().catch(()=>{})}catch(e){}}
// → {audio, fertig}: audio — для губ, fertig — конец
export function sprich(tl,t){still();if(tl==='en'&&!hat(tl,t)){const b=t.replace(/^(an?|the) /i,'');if(hat(tl,b))t=b}if(!hat(tl,t))return{audio:null,fertig:new Promise(r=>{const d=700+t.length*62,i=setTimeout(()=>{ende=null;r()},window.STADT_SCHNELL?60:d);ende=()=>{clearTimeout(i);r()}}),dauer:(700+t.length*62)/1000};
  const p=A+tl+'/ex/'+voH(key(t))+'.mp3',a=au=new Audio(H+p+v);a.preload='auto';return{audio:a,fertig:new Promise(r0=>{let alt=-1,leer=0;const wa=setInterval(()=>{if(a.currentTime>alt+.01){alt=a.currentTime;leer=0}else if(++leer>=12)r()},500),r=()=>{clearInterval(wa);if(ende===r)ende=null;r0()};ende=r;let z=0;a.onended=()=>{ende=null;r()};a.onerror=()=>{if(!z++&&B){a.src=B+p;a.play().catch(r)}else r()};a.play().catch(e=>{if(e.name!=='AbortError')r()})})}}
