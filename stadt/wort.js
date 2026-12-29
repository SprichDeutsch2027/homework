// Память слов города: активный запас, «скоро повторить», «впереди», пассивный. localStorage sd_stadt {de:{w:{слово:[сила,срок(день),ситуации]},t:{тема:[раз,лучший,последний день]}},en:{…}}
// Учитывает и старое: тренажёр (sd_wd_de) и метро (sd_bahn). Слово «знаю» — верно в 3+ разных ситуациях и хотя бы раз через 3+ дня.
const TAG=()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5),J=(k,d)=>{try{return JSON.parse(localStorage.getItem(k)||'')||d}catch(e){return d}};
export const SIT={ding:1,gespraech:2,auftrag:4,satz:8,weg:16,form:32},STUFE=[0,1,3,7,16,35,90];
export class Wort{
  constructor(tl){this.tl=tl;this.a=J('sd_stadt',{});this.m=this.a[tl]??={w:{},t:{}};this.alt=J(tl==='de'?'sd_wd_de':'sd_wd_en',{}).w||{};this.bahn=tl==='de'?J('sd_bahn',{}):{};this.tag=TAG()}
  static k(w){return w.toLowerCase()}
  sieh(w){return this.m.w[Wort.k(w)]}
  merk(w,ok,s){const k=Wort.k(w),r=this.m.w[k]||(this.m.w[k]=[0,0,0,0,0]),faellig=this.tag>=r[1],neu=ok&&!(r[2]&s);if(ok){r[2]|=s;if(faellig||!r[0])r[0]=Math.min(6,r[0]+1)}else r[0]=Math.max(0,r[0]-1);r[3]=r[3]||0;r[4]=Math.floor(Date.now()/1000);r[1]=this.tag+(ok?STUFE[r[0]]:0);
    // талеры: слово сработало в новой ситуации — 1, 2, 3…; вовремя повторено — 1; стало активным — ещё 5. За простое касание не платим
    if(ok&&s!==SIT.ding){let g=neu?Math.min(3,[1,2,4,8,16,32].filter(b=>r[2]&b).length):faellig?1:0;if(!r[3]&&this.stand(w)==='kann'){r[3]=1;g+=5}if(g)this.lohn?.(g)}}
  stand(w){const k=Wort.k(w),r=this.m.w[k],o=this.alt[this.tl==='en'?k.replace(/^(an?|the|some) /,''):k]||this.alt[k];if(r){const n=[1,2,4,8,16,32].filter(b=>r[2]&b).length;if(r[0]>=3&&n>=3)return'kann';if(r[1]<=this.tag&&o&&o.b>0&&(o.t||0)>r[4]*1000&&(o.due||0)>Date.now())return'bald';return r[1]<=this.tag?'heute':'bald'}if(o&&o.b>0)return o.b>=4?'kann':o.due<Date.now()?'heute':'bald';return'neu'}
  thema(id,plus){const t=this.m.t[id]||(this.m.t[id]=[0,0,0]);t[0]++;t[1]=Math.max(t[1],plus);t[2]=this.tag;this.sichern()}
  fertig(id){return this.m.t[id]||(this.bahn[id]?[this.bahn[id].n,this.bahn[id].p||0,0]:null)}
  zahl(){let kann=0,heute=0,bald=0;const S=new Set([...Object.keys(this.m.w),...Object.keys(this.alt).filter(k=>this.alt[k].b>0)]);for(const b of Object.values(this.bahn))for(const w of b.s||[])S.add(w.toLowerCase());for(const w of S){const s=this.stand(w);s==='kann'?kann++:s==='heute'?heute++:s==='bald'?bald++:bald++}return{kann,heute,bald,gesehen:S.size}}
  sichern(){try{const a=J('sd_stadt',{});a[this.tl]=this.m;localStorage.setItem('sd_stadt',JSON.stringify(a));this.beimSichern?.()}catch(e){}}
  // после слияния с облаком: живая память берёт общий результат
  neu(s){const o=s?.[this.tl];if(o){this.m.w=o.w;this.m.t=o.t;this.alt=J(this.tl==='de'?'sd_wd_de':'sd_wd_en',{}).w||{};if(this.tl==='de')this.bahn=J('sd_bahn',{})}}
}
