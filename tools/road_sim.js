// Минуты в день до 2 000 / 5 000 / 10 000 слов по модели памяти mem.js: node tools/road_sim.js (12 с на повторение, 60 с на новое слово)
const M=require('../mem.js'),DAY=864e5; const out={};
for(const T of [2000,5000,10000]) for(const N of [5,10,15,20,30]){ let s=7; const r=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296},q=new Map(),t0=Date.parse('2027-01-01T18:00:00'),days=Math.ceil(T/N); let rev=0,last=0; const add=(w,d)=>{if(!q.has(d))q.set(d,[]);q.get(d).push(w)};
 for(let day=0;day<days;day++){const now=t0+day*DAY,L=q.get(day)||[];q.delete(day);for(const w of L){const g=r()<M.recall({},w,now,now)?3:1;M.review({goal:{}},w,g,now);if(g===1)M.review({goal:{}},w,3,now);add(w,day+Math.max(1,Math.round((w.due-now)/DAY+.4)))}rev+=L.length;if(day>=days-40)last+=L.length;for(let i=0;i<N;i++){const w={};M.review({goal:{}},w,3,now);add(w,day+1)}}
 (out[T]=out[T]||{})[N]=[Math.round((rev/days*12+N*60)/60),Math.round((last/40*12+N*60)/60)] }
console.log(JSON.stringify(out));
