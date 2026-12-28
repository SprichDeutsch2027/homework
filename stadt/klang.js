// Звуки мест: тихие петли (stadt/k, см. tools/stadt/klang.py) и редкие короткие звуки. Когда кто-то говорит — фон уходит вниз. Выключатель — 🔊, localStorage st_klang.
import{laeuft}from'./stimme.js?v=7';
const T={uhr:12,tasten:10.3469,papier:15.4091,kochen:16.6984,blasen:4.5896,luefter:13.7928};
// место: петли {имя: громкость}, z — случайные звуки, an — один раз при входе
const O={abendsofa:[{feuer:.6,uhr:.22}],anmeldung:[{buero:.6,tasten:.2},'k_telefon'],bad:[{tropfen:.4,luefter:.15}],bahnhof:[{bahnhof:.75},'k_gong'],bank:[{buero:.5,papier:.12},'k_telefon'],bibliothek:[{bibliothek:.6,papier:.1}],bruecke:[{fluss:.3,moewen:.12,wind:.15},'k_schiff'],
cafe:[{cafe:.75},0,'k_tuer'],eisbahn:[{menge:.4,kirmes:.25,wind:.1}],festsaal:[{feier:.6}],fitness:[{luefter:.4,feier:.15}],flohmarkt:[{menge:.5,platte:.14,voegel:.1}],flughafen:[{flughafen:.75},'k_gong'],fotostudio:[{luefter:.25,platte:.12}],foyer:[{uhr:.25,wind:.14,menge:.07}],fruehstueck:[{kochen:.3,voegel:.2}],fundbuero:[{uhr:.25,papier:.16,buero:.2},0,'k_klingel'],
gasse:[{menge:.32,wind:.12},'k_kirche'],geburtstag:[{feier:.4}],gericht:[{bibliothek:.5,papier:.14}],hafen:[{wellen:.45,moewen:.32,wind:.12},'k_schiff'],haltestelle:[{strasse:.5,wind:.14},'k_tram'],handyladen:[{supermarkt:.35},'k_telefon'],hobbyraum:[{platte:.3,uhr:.15}],homeoffice:[{tasten:.32,uhr:.15}],hotel:[{cafe:.25,luefter:.1},'k_telefon','k_klingel'],
kantine:[{restaurant:.6}],kasse:[{supermarkt:.6},'k_kasse'],kino:[{menge:.3,blasen:.08}],kreuzung:[{verkehr:.55,strasse:.3},'k_tram'],kueche:[{kochen:.5,luefter:.12}],markt:[{menge:.55,kirmes:.16},'k_kirche'],mode:[{supermarkt:.25,menge:.08},0,'k_tuer'],moebelhaus:[{supermarkt:.3}],muell:[{autos:.25,wind:.15,kraehen:.14},'k_hund'],oma:[{uhr:.4,schnurren:.12}],
park:[{baeume:.3,voegel:.22,kraehen:.12},'k_hund'],physio:[{uhr:.2,luefter:.12}],platz:[{menge:.38,wind:.14},'k_kirche'],post:[{buero:.35,papier:.22},'k_klingel'],praxis:[{buero:.3,uhr:.2},'k_telefon'],radladen:[{baustelle:.14,autos:.1},0,'k_tuer'],restaurant:[{restaurant:.75}],schiff:[{boot:.6,wellen:.25,moewen:.1},'k_schiff'],schule:[{menge:.13,uhr:.16}],see:[{wellen:.35,voegel:.2,wind:.1}],
supermarkt:[{supermarkt:.75},'k_kasse'],taxi:[{autos:.35,verkehr:.15}],tierladen:[{voegel:.4,blasen:.2},'k_hund','k_tuer'],tram:[{zug:.45,verkehr:.12},'k_tram'],treppenhaus:[{menge:.05,wind:.12},'k_hund'],uhrmacher:[{uhr:.6,'uhr*1.21':.4,'uhr*.83':.45},'k_kuckuck','k_tuer'],unfall:[{verkehr:.45,wind:.1},'k_horn'],waschkeller:[{waschen:.6}],weihnacht:[{feuer:.95,uhr:.08},'k_kirche'],werkstatt:[{baustelle:.45}],wetter:[{sturm:.6}],wohnung:[{uhr:.24,autos:.08}],zug:[{zug:.7},'k_gong'],karte:[{wind:.3,menge:.1},'k_kirche']};
let c=null,g,puf={},da=[],weg=null,id='',tz=0,an=(()=>{try{return localStorage.getItem('st_klang')!=='0'}catch(e){return true}})(),Q=new URLSearchParams(location.search),still=!!Q.get('test')&&!Q.get('ton');
const basis=()=>(window.SDX?SDX('stadt/k/'):'stadt/k/');
const lade=n=>puf[n]||(puf[n]=fetch(basis()+n+'.mp3?v=1').then(r=>r.arrayBuffer()).then(a=>new Promise((ok,nein)=>c.decodeAudioData(a,ok,nein))).catch(()=>{delete puf[n];return null}));
const auf=(p,v,t=1.4)=>{const j=c.currentTime;p.cancelScheduledValues(j);p.setValueAtTime(p.value,j);p.linearRampToValueAtTime(v,j+t)};
function start(){if(c||still)return;const A=window.AudioContext||window.webkitAudioContext;if(!A)return;c=new A;g=c.createGain();g.gain.value=0;g.connect(c.destination);
  setInterval(()=>{if(!c||c.state!=='running')return;const z=an?(laeuft()?.22:.62):0;if(g.z!==z){g.z=z;auf(g.gain,z,z<.3?.25:1.1)}},120);
  document.addEventListener('visibilitychange',()=>{document.hidden?c.suspend():c.resume()});if(id){const i=id;id='';ort(i)}}
// браузер разрешает звук только после касания
for(const e of['pointerup','keydown'])addEventListener(e,()=>{start();if(c&&c.state!=='running'&&!document.hidden)c.resume()},{passive:true});
async function schleife(n,v,i){const[f,r]=n.split('*'),b=await lade(f);if(!b||i!==id)return;const s=c.createBufferSource(),q=c.createGain();s.buffer=b;s.loop=true;s.loopStart=.1;s.loopEnd=Math.min(b.duration,.1+(T[f]||18));if(r)s.playbackRate.value=+r;q.gain.value=0;s.connect(q).connect(g);s.start(0,.1+Math.random()*(T[f]||18)*.9);auf(q.gain,v,1.6);const x={s,q};da.push(x);return x}
async function kurz(n,v,i){const b=await lade(n);if(!b||i!==id||!an)return;const s=c.createBufferSource(),q=c.createGain();s.buffer=b;q.gain.value=v;s.connect(q);if(c.createStereoPanner){const p=c.createStereoPanner();p.pan.value=Math.random()*1.2-.6;q.connect(p).connect(g)}else q.connect(g);s.start()}
export function ort(n){if(n===id)return;id=n;clearTimeout(tz);if(!c)return;for(const x of da){auf(x.q.gain,0,1);x.s.stop(c.currentTime+1.1)}da=[];weg=null;const o=O[n];if(!o)return;for(const k in o[0])schleife(k,o[0][k],n);if(o[2])setTimeout(()=>kurz(o[2],.3,n),700);
  if(o[1]){const w=()=>{tz=setTimeout(()=>{if(id!==n)return;if(!laeuft()&&!document.hidden)kurz(o[1],n==='uhrmacher'?.4:.2,n);w()},8000+Math.random()*14000)};w()}}
// шаги по снегу — пока идём
export async function schritte(v){if(!c)return;if(!weg){if(!v)return;const i=id;weg={};const x=await schleife('schnee',0,i);if(!x){weg=null;return}weg=x}if(weg.q&&weg.v!==v){weg.v=v;auf(weg.q.gain,v?.55:0,.3)}}
export const istAn=()=>an;
export function schalte(){an=!an;try{localStorage.setItem('st_klang',an?'1':'0')}catch(e){}start();return an}
export const _=()=>({c,g,da,id,O});
