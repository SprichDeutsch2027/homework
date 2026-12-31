// «Дела» в жизни города: 3–4 дела на сегодня (по дате, уровню и тому, чего ещё не было) — у дверей на улице, в «Моём дне», после урока и сверху карты дел. Сделанное город помнит: на улице об этом говорят.
// Дела — ablauf.js; что говорят потом — tools/stadt/nachher.txt → bau_nachher.py → t/{de,en}/nachher.json. Память: sd_heute {tl:{d:день, L:[id]}}, sd_nachher {tl:{id: день дела | 1e9 — уже сказано}}
import{T,V}from'./buehne.js?v=34';import{getan}from'./ablauf.js?v=34';import{ORTE}from'./v/plan.js?v=34';
const les=k=>{try{return JSON.parse(localStorage.getItem(k)||'{}')||{}}catch(e){return{}}},sch=(k,o)=>{try{localStorage.setItem(k,JSON.stringify(o))}catch(e){}},NK='sd_nachher',FERTIG=1e9;
export const merkeTat=(tl,id,tag)=>{const o=les(NK);(o[tl]??={})[id]=tag;sch(NK,o)};
// утро, день, вечер: когда такое дело бывает
const FRUEH=new Set('baecker coffeeshop krankmelden sickcall arztruf callingdoctor brezelbacken ersttag firstday heizungkalt noheat shoekid wasserhahn steuerid schrankaufbau fruehdienst kitamorgen nurseaide daycare'.split(' ')),ABEND=/^(treppenhaus|waschkeller|kueche|restaurant|party|wg|festsaal|hochzeit|hof|geburtstag|lesecafe|hotel|homeoffice|weihnacht|freundin|hobbyraum)$/,
  wann=m=>FRUEH.has(m.id)?'m':ABEND.test(m.o)||/^(erstesdate|nachtlaerm|apttour|hoabins|muelltrennung|kellner|rezeption|frontdesk|kuechenrush)$/.test(m.id)?'a':'t';
// в выходной закрыто; с детьми — только если они есть
const ZU=/^(amt|arbeit|gesundheit)$/,ZUO=/^(bank|post|schule|kita|buero|maklerbuero|callcenter)$/,KIND=/^(kindergeld|elternabend|ptconf|shoekid)$/;
// область темы урока (1–25) → область дел
const GEB={1:'familie',2:'wohnen',3:'essen',4:'gesundheit',5:'leute',6:'arbeit',7:'geld',10:'technik',11:'freizeit',12:'wohnen',13:'verkehr',14:'freizeit',16:'amt',17:'amt',18:'leute',22:'leute',23:'freizeit',24:'haushalt',25:'einkauf'};
const RD={A1:0,A2:1,'A2-B1':1.5,B1:2,B2:3,C1:4,C2:4},hyp=Math.hypot;
const zufall=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const STERN='<svg viewBox="0 0 24 24"><path d="M12 3.500l2.600 5.400 5.900.8-4.300 4.100 1 5.900-5.200-2.800-5.200 2.800 1-5.900L3.500 9.700l5.900-.8z"/></svg>';
let BILD=null;const bild=()=>{if(BILD)return BILD;const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,16,64,64,64);g.addColorStop(0,'rgba(255,214,120,.95)');g.addColorStop(.42,'rgba(255,196,84,.4)');g.addColorStop(1,'rgba(255,190,80,0)');x.fillStyle=g;x.fillRect(0,0,128,128);x.fillStyle='#F5C35B';x.beginPath();x.arc(64,64,25,0,7);x.fill();x.lineWidth=3;x.strokeStyle='#fff6df';x.stroke();x.fillStyle='#3a2503';x.beginPath();for(let i=0;i<10;i++){const r=i%2?6.500:15,w=-Math.PI/2+i*Math.PI/5;x.lineTo(64+Math.cos(w)*r,65+Math.sin(w)*r)}x.fill();BILD=new T.CanvasTexture(c);BILD.colorSpace=T.SRGBColorSpace;return BILD};
export function alltag(X,AB){
  const{el,esc,tr,ui}=X,ru=ui==='ru',DAT={};
  // всё о делах этого языка; нет данных — null, и город живёт как раньше
  return()=>DAT[X.TL]??=(async()=>{const tl=X.TL,[D,N]=await Promise.all([AB().daten(),fetch(`stadt/t/${tl}/nachher.json?v=34`).then(r=>r.json()).catch(()=>({N:{},K:{}}))]);return stadt(tl,D.A,N)})().catch(e=>{console.warn('alltag',e);return null});
  function stadt(tl,A,NA){
    const von=id=>A.find(m=>m.id===id),offen=m=>!getan(tl)[m.id],kurz=m=>NA.K[m.id]?.[ru?1:0]||m.t[ru?2:1],
      stufe=()=>RD[X.ALLE.find(x=>!X.W.fertig(x[0]))?.[3]]??4,passt=m=>RD[m.lv]<=Math.max(1,stufe()+1),fern=m=>Math.abs(RD[m.lv]-Math.max(1,stufe()));
    // дела на сегодня: утреннее, дневное, вечернее и ещё одно; разные места и области; весь день одни и те же
    function heute(){const o=les('sd_heute'),t=o[tl];if(t&&t.d===X.W.tag){const L=t.L.map(von).filter(Boolean);if(L.length)return L}
      const r=zufall(X.W.tag*31+(tl==='de'?7:19)),K=A.map(m=>[fern(m)*.8+r(),m]).filter(([,m])=>offen(m)&&passt(m)&&ORTE[m.o]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]),L=[],frei=m=>!L.some(x=>x.o===m.o||x.b===m.b);for(const s of['m','t','a','']){const m=K.find(m=>(!s||wann(m)===s)&&!L.includes(m)&&frei(m))||(!s||L.length<3?K.find(m=>!L.includes(m)&&frei(m)):null);if(m)L.push(m)}
      o[tl]={d:X.W.tag,L:L.map(m=>m.id)};sch('sd_heute',o);return L}
    // дело за этой дверью
    const bei=k=>heute().find(m=>m.o===k&&offen(m))||A.filter(m=>m.o===k&&offen(m)&&passt(m)).sort((a,b)=>fern(a)-fern(b))[0]||null;
    // вторая кнопка у двери; los() → true, если можно уйти; heim() — обратно на улицу
    function paar(b,o,los,heim){const m=o.wo&&bei(o.wo);if(!m)return b;const w=el('div','paar'),k=el('button','gl an tat',`${STERN}<span>${esc(kurz(m))}</span>`);k.setAttribute('aria-label',`${tr('Справа','Дело')}: ${m.t[ru?2:1]}`);k.dataset.t=m.id;k.onclick=async()=>{if(!los())return;const a=await AB().geh(m.id,{wo:'ab=bummel',weiter:tr('Гуляти далі','Гулять дальше')});if(a!=='weg')heim()};b.classList.add('zwei');w.append(k,b);return w}
    // мягкий огонёк над дверями сегодняшних дел
    function lichter(ORT,VI,lebt){const G=new T.Group,S=[];for(const m of heute()){if(!offen(m))continue;const t=VI.wo[m.o],o=ORT.find(o=>o.wo===m.o);if(!t||!o)continue;o.tat=1;const s=new T.Sprite(new T.SpriteMaterial({map:bild(),transparent:true,depthWrite:false,fog:false,toneMapped:false})),n=t.nn||V();s.position.set(t.p.x+n.x*.42,t.frei?2.5:3.02,t.p.z+n.z*.42);s.userData={y:s.position.y,w:S.length*1.7};G.add(s);S.push(s)}
      if(!S.length)return;VI.o.g.add(G);const B=X.B,f=(d,t)=>{if(!lebt()){B.tick=B.tick.filter(x=>x!==f);G.removeFromParent();S.forEach(s=>s.material.dispose());return}for(const s of S){const q=Math.sin(t*1.7+s.userData.w);s.position.y=s.userData.y+q*.045;s.material.opacity=.82+q*.16;const l=hyp(s.position.x-VI.p.x,s.position.z-VI.p.z),g=(1.02+q*.04)*Math.min(2,Math.max(1,l/13));s.scale.set(g,g,1)}};B.tick.push(f)}
    // кто сегодня заговорит о сделанном: свежее — раньше
    function nachher(VI,lebt,still){const o=les(NK)[tl]||{},t=X.W.tag,id=Object.keys(o).filter(i=>NA.N[i]&&o[i]<FERTIG&&t-o[i]<15&&(NA.N[i].w==='h'||t>o[i])&&!X.B.leute.some(p=>p.wer===NA.N[i].p[0])).sort((a,b)=>o[b]-o[a])[0];if(!id)return null;const n=NA.N[id];let sagte=0;
      return{wer:n.p[0],nach:X.TEST?2:9,hol:()=>X.mensch(n.p[0],n.p[1]),rede:async p=>{p.name=n.p[1];merkeTat(tl,id,FERTIG);sagte=1;for(const s of n.l){if(!lebt())return;await X.redet(p,s);if(!lebt())return;await X.pause(260)}if(n.g)X.G.plus(n.g);await X.pause(900);if(lebt()&&!still())X.leer()},
        // сказано — и пошёл дальше
        ende:p=>{if(!lebt())return;p.schau(null);p.laune=.3;const q=p.o.position,z=VI.tueren.filter(t=>t.nn&&hyp(t.v.x-q.x,t.v.z-q.z)>9).sort((a,b)=>hyp(a.v.x-q.x,a.v.z-q.z)-hyp(b.v.x-q.x,b.v.z-q.z))[0],W=z?VI.weg(q,z.v):[],weg=()=>{if(X.B.leute.includes(p))X.B.weg(p);p.weg=null};if(sagte)p.spiel('wink',{mal:1}).catch(()=>{});setTimeout(()=>{if(!lebt()||!W.length)return weg();p.geh(W,{tempo:1.1}).then(()=>{if(lebt())VI.oeffne(z);weg()}).catch(weg)},sagte?1500:0)}}}
    // «Мой день»: одно дело из сегодняшних — туда, где ему место по времени
    function tag(P,h,n){const we=n%7>4,ok=m=>offen(m)&&!(we&&(ZU.test(m.b)||ZUO.test(m.o)))&&!(KIND.test(m.id)&&!h.k?.length),L=heute().filter(ok),s=['t','m','a'][n%3],m=L.find(m=>wann(m)===s)||L[0]||A.filter(m=>ok(m)&&passt(m)).sort((a,b)=>fern(a)-fern(b))[0];if(!m)return P;const z={m:we?'9:00':'7:45',t:we?'12:00':'12:30',a:we?'19:45':'19:30'}[wann(m)],min=t=>{const[a,b]=t.split(':');return a*60+ +b};if(n%4===3)P=P.filter(p=>!/^[erksgft]$/.test(p[1]));P.push([z,'d',m.id]);return P.sort((a,b)=>min(a[0])-min(b[0]))}
    const titel=id=>von(id)?.t||['…','',''];
    // после урока: дело в том же месте, иначе — той же области
    function zuThema(ort,l,lv){const nah=q=>heute().find(m=>q(m)&&offen(m))||A.filter(m=>q(m)&&offen(m)&&(passt(m)||RD[m.lv]<=(RD[lv]??0))).sort((a,b)=>fern(a)-fern(b))[0],m=nah(m=>m.o===ort)||(GEB[+l]&&nah(m=>m.b===GEB[+l]));return m?{id:m.id,n:kurz(m),los:tag=>tag?AB().geh(m.id,{weiter:tr('Далі: мій день','Дальше: мой день')}).then(a=>a!=='weg'&&tag()):AB().allein(m.id)}:null}
    return{heute,bei,paar,lichter,nachher,tag,titel,zuThema,kurz,wann}}}
