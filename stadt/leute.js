// Жизнь вокруг: люди со своим делом. Выходят из двери или из-за угла, идут, смотрят на витрину, присаживаются, пишут в телефоне, здороваются друг с другом и уходят.
// leute(szene, wege, optionen) → {stop(), alle, begleite(p), …}. Работает и на улице, и в комнате — всё, что зависит от места, приходит в wege.
//   szene    — Buehne (mensch, leute, tick, s, c, t)
//   wege     — frei(x,z,r) можно ли стоять · weg(a,b) точки пути (нет — идут напрямую) · tore [{x,z,nx,nz}] откуда выходят и куда уходят · oeffne(tor) показать открытую дверь на пару секунд (необязательно) · laeden [{x,z,bx,bz}] где встать и куда смотреть · baenke [{x,z,w}] сиденье и куда лицом · ich() точка ученика · sicht(x,z) видно ли её сейчас (необязательно)
//   optionen — n сколько сразу · modelle [ключи stadt/p] · nah с какого расстояния появляются, fern где пропадают · lebt() пока true — живём · ruhig() true — никто не подходит к ученику (идёт задание) · tempo · bank/telefon/gruss = 0 выключить
//              bekannt {hol(): Promise<человек>, rede(p): Promise, nach} — знакомый сам подходит один раз
// зима: только те, у кого длинный рукав
const PASS=['male-adult-12','female-adult-15','business-male-03','male-adult-14','business-female-04','male-adult-04','female-alt-01','female-adult-07','male-alt-01','male-adult-13','female-adult-05','female-adult-14','male-alt-03','female-alt-02','female-alt-03','business-female-01','business-female-03','business-male-01','business-male-02'];
const hyp=Math.hypot,zz=(a,b)=>a+Math.random()*(b-a),wink=a=>Math.atan2(Math.sin(a),Math.cos(a)),wahl=L=>L[Math.random()*L.length|0];
export function leute(B,w,o={}){
  const V=(x,z)=>B.c.position.clone().set(x,0,z),lite=B.lite,N=o.n??(lite?2:4),nah=o.nah??13,fern=o.fern??(lite?34:44),lebt=o.lebt||(()=>true),ich=w.ich||(()=>null),frei=w.frei||(()=>true),L=[],besetzt=new Set;let aus=0,laedt=0,wart=.4,vorrat=[],gruss=0,ruf=o.bekannt?.nach??28,gerufen=0,bek=null,begl=null;
  const weg=(a,b)=>w.weg?w.weg(V(a.x,a.z),V(b.x,b.z)):[V(b.x,b.z)],ab=(a,b)=>hyp(a.x-b.x,a.z-b.z),andere=p=>B.leute.filter(q=>q!==p&&q.o.visible).map(q=>q.o.position);
  const modell=()=>{const da=new Set([...B.leute.map(p=>p.id),...L.map(m=>m.p.id),...(o.ohne||[])]);if(!vorrat.length)vorrat=[...(o.modelle||PASS)].sort(()=>Math.random()-.5);const i=vorrat.findIndex(x=>!da.has(x));return i<0?null:vorrat.splice(i,1)[0]};
  const platz=(x,z,p,r=.7)=>frei(x,z,.34)&&!andere(p).some(q=>hyp(q.x-x,q.z-z)<r)&&!(ich()&&hyp(ich().x-x,ich().z-z)<1.1);
  // откуда выйти: не под носом, лучше там, куда ученик сейчас не смотрит
  const tor=(von,min,max)=>{const e=von||ich()||{x:0,z:0},K=(w.tore||[]).filter(t=>{const l=hyp(t.x-e.x,t.z-e.z);return l>min&&l<max&&!(ich()&&hyp(t.x-ich().x,t.z-ich().z)<5)});if(!K.length)return null;const G=K.filter(t=>!w.sicht?.(t.x,t.z)||hyp(t.x-e.x,t.z-e.z)>24);return wahl(G.length?G:K)};
  async function neu(){const t=tor(null,nah,fern-6);if(!t)return;const id=modell();if(!id)return;laedt=1;const p=await B.mensch(id).catch(()=>null);laedt=0;if(!p)return;if(aus||!lebt()){ent(p);return}
    const k=/child/.test(id)?1:zz(.955,1.045);p.o.scale.setScalar(k);p.name='';p.wer=id;p.fremd=1;p.eigen=1;p.stell(t.x-(t.nx||0)*.9,t.z-(t.nz||0)*.9,Math.atan2(t.nx||0,t.nz||1));const m={p,k,tempo:zz(.86,1.12)*(o.tempo||1)*(/alt/.test(id)?.84:1),plan:[],z:'los',t:0,eng:0,aus:t.nx!=null||t.nz!=null?t:null};L.push(m);
    const n=1+(Math.random()*2.4|0);for(let i=0;i<n;i++){const u=Math.random();m.plan.push(u<.5?'laden':u<.72&&o.bank!==0?'bank':o.telefon!==0?'telefon':'laden')}m.plan.push('heim');
    if(m.aus){m.z='tuer';w.oeffne?.(t);geh(m,[V(t.x+t.nx*.75,t.z+t.nz*.75)]).then(()=>naechst(m))}else naechst(m)}
  function ent(p){B.weg(p);p.weg=null;p.frei?.()}
  const raus=m=>{const i=L.indexOf(m);if(i>=0)L.splice(i,1);besetzt.delete(m.ort);if(begl!==m)ent(m.p)};
  // шаг клипа = шаг по земле: рост меняет длину шага, поэтому скорость умножается на рост
  const geh=(m,P,tempo)=>{const p=m.p;p.schau(null);m.ziel=P[P.length-1];return new Promise(ok=>{m.ab=()=>ok(0);p.geh(P,{tempo:tempo||m.tempo}).then(()=>ok(1))})};
  const drosseln=m=>{const p=m.p,q=p.weg;if(q&&!q.k_){q.k_=1;q.v*=m.k}if(q&&!p.wart&&p.nm!=='walk')p.spiel('walk',{ein:.2,tempo:m.tempo})};
  async function hin(m,x,z){m.z='geht';const P=weg(m.p.o.position,{x,z});if(!P.length)return 0;return geh(m,P)}
  const lebtM=m=>!aus&&L.includes(m)&&m.z!=='reden';
  // ученик заговорил: человек останавливается; los — идёт дальше по своим делам
  const mit=p=>L.find(m=>m.p===p),halt=p=>{const m=mit(p);if(!m||m.z==='tuer'||m.z==='reden')return m?.z==='reden';const saß=m.z==='sitzt';m.z='reden';m.dann=null;m.gleit=null;p.weg=null;p.wart=0;m.ab?.();m.ab=null;if(saß){const r=p.o.rotation.y;m.gleit={a:p.o.position.clone(),b:V(p.o.position.x+Math.sin(r)*.8,p.o.position.z+Math.cos(r)*.8),t:0,d:.7}}p.spiel('idle',{ein:.4});return true},los=p=>{const m=mit(p);if(!m||m.z!=='reden')return;p.schau(null);p.laune=.2;m.z='steht';m.t=.6;m.dann=()=>naechst(m)};
  async function naechst(m){if(!lebtM(m))return;const p=m.p,q=p.o.position,was=m.plan.shift()||'heim';besetzt.delete(m.ort);m.ort=null;
    if(was==='heim'){const t=tor(q,6,40)||tor(q,2,90);if(!t)return raus(m);if(!await hin(m,t.x+(t.nx||0)*.5,t.z+(t.nz||0)*.5)||!lebtM(m))return;m.z='tuer';if(t.nx!=null){w.oeffne?.(t);if(w.oeffne){p.ruhe();await new Promise(r=>setTimeout(r,420));if(!lebtM(m))return}await geh(m,[V(t.x-t.nx*1.1,t.z-t.nz*1.1)])}return lebtM(m)&&raus(m)}
    if(was==='telefon'){const a=Math.random()*6.283;let z=null;for(let i=0;i<10&&!z;i++){const l=zz(6,14),x=q.x+Math.sin(a+i)*l,y=q.z+Math.cos(a+i)*l;if(platz(x,y,p)&&frei(x,y,.9)===true)z=[x,y]}if(!z)return naechst(m);if(!await hin(m,...z)||!lebtM(m))return;return steh(m,'handy',zz(6,12),null)}
    const K=(was==='bank'?w.baenke:w.laeden)||[],F=K.filter(k=>!besetzt.has(k)&&hyp(k.x-q.x,k.z-q.z)>2.5&&hyp(k.x-q.x,k.z-q.z)<26&&(was==='bank'||platz(k.x,k.z,p))&&(!ich()||hyp(k.x-ich().x,k.z-ich().z)>1.8));if(!F.length)return naechst(m);const k=wahl(F);besetzt.add(k);m.ort=k;
    if(was==='laden'){if(!await hin(m,k.x,k.z)||!lebtM(m))return;await p.dreh(Math.atan2(k.bx-k.x,k.bz-k.z),500);if(!lebtM(m))return;p.schau({isVector3:true,x:k.bx,y:1.35,z:k.bz});return steh(m,Math.random()<.25?'handy':'idle',zz(4,9),null,1)}
    // скамейка: подойти спереди, развернуться, сесть
    const vx=k.x+Math.sin(k.w)*.82,vz=k.z+Math.cos(k.w)*.82;if(!await hin(m,vx,vz)||!lebtM(m))return;await p.dreh(k.w,520);if(!lebtM(m))return;m.z='sitzt';const a=p.o.position.clone(),b=V(k.x+Math.sin(k.w)*.03,k.z+Math.cos(k.w)*.03);await p.spiel('sitz',{ein:.8});m.gleit={a,b,t:0,d:.8};m.t=zz(9,20);m.dann=async()=>{m.gleit={a:p.o.position.clone(),b:a,t:0,d:.7};await p.spiel('idle',{ein:.7});m.z='steht';m.t=.8;m.dann=()=>naechst(m)}}
  async function steh(m,clip,t,blick,halt){if(!lebtM(m))return;m.z='steht';if(!halt)m.p.schau(blick);await m.p.spiel(clip,{ein:.45,ab:Math.random()*6});m.t=t;m.dann=()=>naechst(m)}
  /* обойти: кто-то впереди ближе полутора метров — шаг вправо и дальше своей дорогой; некуда — подождать */
  function ausweichen(m,d){const p=m.p,q=p.o.position,g=p.weg;if(!g||m.z==='tuer')return;const r=p.o.rotation.y,sx=Math.sin(r),sz=Math.cos(r),e=ich(),O=andere(p);if(e)O.push(e);let v=null;for(const a of O){const dx=a.x-q.x,dz=a.z-q.z,l=hyp(dx,dz),f=dx*sx+dz*sz,s=dx*sz-dz*sx;if(f>-.05&&l<(a===e?1.9:1.55)&&Math.abs(s)<.62&&(!v||l<v.l))v={l,f,s,a}}
    if(w.gefahr?.(q.x+sx*1.6,q.z+sz*1.6)||w.gefahr?.(q.x+sx*.8,q.z+sz*.8)){if(!w.gefahr(q.x,q.z)){warte_(m);return}}
    if(!v){m.frei_=(m.frei_||0)+d;if(p.wart&&m.frei_>.35){p.wart=0;p.spiel('walk',{ein:.25,tempo:m.tempo})}if(!p.wart)m.eng=Math.max(0,m.eng-d*.5);return}m.frei_=0;m.eng+=d;
    if(!m.um||m.um<B.t){for(const s of v.s>.12?[1,-1]:[-1,1]){// s=1 → влево от идущего (смещение +x при взгляде на +z)
        const x=q.x+sx*(v.f+.35)-sz*s*-.0+(s>0?-1:1)*sz*.82,z=q.z+sz*(v.f+.35)+(s>0?1:-1)*sx*.82;if(platz(x,z,p,.62)&&frei((q.x+x)/2,(q.z+z)/2,.3)){while(g.pts.length>1&&(g.pts[0].x-q.x)*sx+(g.pts[0].z-q.z)*sz<v.f+.6)g.pts.shift();g.pts.unshift(V(x,z));m.um=B.t+1.6;if(p.wart){p.wart=0;p.spiel('walk',{ein:.25,tempo:m.tempo})}return}}}
    if(v.l<1.05)warte_(m);if(m.eng>5&&g.pts.length){m.eng=0;const P=weg(q,g.pts[g.pts.length-1]);if(P.length)g.pts=P}}
  const warte_=m=>{if(!m.p.wart){m.p.wart=1;m.p.ruhe()}};
  // двое встретились лицом к лицу — узнали друг друга
  function begegnung(d){gruss-=d;if(gruss>0||o.gruss===0)return;for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j];if(a.z!=='geht'||b.z!=='geht'||!a.p.weg||!b.p.weg||a.p===bek||b.p===bek)continue;const p=a.p.o.position,q=b.p.o.position,l=ab(p,q);if(l>3.4||l<1.5)continue;const g=(m,x)=>{const r=m.p.o.rotation.y;return((x.x-m.p.o.position.x)*Math.sin(r)+(x.z-m.p.o.position.z)*Math.cos(r))/l>.6};if(!g(a,q)||!g(b,p))continue;gruss=22+Math.random()*20;const lang=Math.random()<.45;[[a,b],[b,a]].forEach(([m,x],n)=>{const w_=m.p.weg;m.rest=w_?.pts.slice();m.p.weg=null;m.ab?.();m.z='gruesst';m.p.wart=0;m.p.schau(x.p);m.p.ruhe();m.p.dreh(Math.atan2(x.p.o.position.x-m.p.o.position.x,x.p.o.position.z-m.p.o.position.z),420);setTimeout(()=>{if(m.z==='gruesst'&&lebtM(m)&&(!n||!lang))m.p.spiel(n?'ja':'wink',{mal:1}).then(()=>setTimeout(()=>m.z==='gruesst'&&lebtM(m)&&(lang?m.p.spiel(n?'listen':'talk1'):m.p.ruhe()),1500))},n?700:350);m.t=lang?zz(6,10):2.6;m.dann=()=>{m.p.schau(null);const z=m.rest?.[m.rest.length-1];m.rest=null;if(z)hin(m,z.x,z.z).then(()=>naechst(m));else naechst(m)}});return}}
  /* ── знакомый подходит сам: один раз, и только когда ученик ничем не занят ── */
  async function kommt(){if(gerufen)return;gerufen=1;const b=o.bekannt,p=await b.hol?.();if(!p||aus||!lebt())return;const e=ich(),t=tor(null,10,30);if(!t){return}bek=p;p.stell(t.x+(t.nx||0)*.4,t.z+(t.nz||0)*.4,Math.atan2(t.nx||0,t.nz||1));p.o.visible=true;let n=0;const gen=()=>!aus&&lebt()&&bek===p;
    const lauf=async()=>{while(gen()&&n++<14){const e=ich(),q=p.o.position,l=ab(e,q);if(l<2.5)return 1;if(l>32)return 0;const P=weg(q,e);if(!P.length)return 0;let r=l-2.1;const K=[];let a=q;for(const s of P){const m=ab(a,s);if(m>=r){K.push(V(a.x+(s.x-a.x)*r/m,a.z+(s.z-a.z)*r/m));break}K.push(s);r-=m;a=s}p.schau(l<9?'du':null);await Promise.race([p.geh(K,{tempo:1.1}),new Promise(r=>setTimeout(r,2600))])}return 0};
    const da=await lauf();if(!gen())return;if(!da||o.ruhig?.()){p.weg=null;bek=null;return b.ende?.(p)}p.weg=null;p.ruhe();const f=ich();p.schau('du');p.dreh(Math.atan2(f.x-p.o.position.x,f.z-p.o.position.z),400);p.laune=.8;p.spiel('wink',{mal:1});await b.rede?.(p);if(!gen())return;bek=null;b.ende?.(p)}
  /* ── спутник: рядом, чуть сбоку и сзади; стоишь — стоит, иногда смотрит на тебя ── */
  function begleite(p,q={}){begl=p?{p,seite:q.seite||1,t:0,b:0}:null;return begl}
  function mitgehen(d){const g=begl,p=g.p,e=ich(),q=p.o.position,gi=w.gier?w.gier():0,v=g.alt?ab(e,g.alt)/Math.max(d,.001):0;g.alt=V(e.x,e.z);g.v=(g.v||0)+(v-(g.v||0))*(1-Math.exp(-d*5));if(g.v>.5)g.r=Math.atan2(e.x-(g.lx??e.x),e.z-(g.lz??e.z));if(g.lx==null||hyp(e.x-g.lx,e.z-g.lz)>.6){g.lx=e.x;g.lz=e.z}
    const r=g.r??gi+Math.PI,hoch=innerWidth<innerHeight;let z=null;for(const s of[g.seite,-g.seite]){const S=s*(hoch?.85:1.05),x=e.x-Math.sin(r)*.35+Math.cos(r)*S,y=e.z-Math.cos(r)*.35-Math.sin(r)*S;if(frei(x,y,.32)){z=V(x,y);if(s!==g.seite)g.seite=s;break}}z??=V(e.x-Math.sin(r)*1.3,e.z-Math.cos(r)*1.3);const l=ab(q,z),steht=g.v<.35;g.t-=d;
    // сильно отстал и его не видно — он уже за углом, рядом
    if(l>13&&w.sicht&&!w.sicht(q.x,q.z)){for(const s of[4.5,3.5,2.4]){const x=e.x-Math.sin(r)*s,y=e.z-Math.cos(r)*s;if(frei(x,y,.32)&&!w.sicht(x,y)){p.weg=null;p.stell(x,y,r);p.ruhe();return}}}
    if(p.weg){if(l<.3||(steht&&ab(q,e)<1.7&&ab(q,e)>.8)){p.weg=null;p.ruhe()}else if(g.t<=0){g.t=.3;const P=l>4?weg(q,z):[z],t=l>3?2:Math.min(1.75,Math.max(.8,(g.v+l*.55)/1.33));if(P.length){p.weg.pts=P;p.weg.v=(B.clips[p.sex+'_walk']?.v||1.33)*t*p.o.scale.x;if(p.nm!=='walk')p.spiel('walk',{ein:.2,tempo:t});else if(p.akt)p.akt.timeScale=t}}}
    else if(!(g.los>B.t)&&l>(steht?1.9:.7)){g.los=B.t+.2;const t=Math.min(l>3?2:1.7,Math.max(.8,(g.v+l*.5)/1.33));p.geh(l>4?weg(q,z):[z],{tempo:t});}
    g.b-=d;if(g.b<=0){g.b=zz(3,7);p.schau(Math.random()<(steht?.75:.4)?'du':null);if(steht&&!p.weg)p.dreh(Math.atan2(e.x-q.x,e.z-q.z),700)}}
  let n=0;const tick=(d,t)=>{if(aus)return;if(!lebt())return stop();for(const m of[...L]){drosseln(m);if(m.gleit){const g=m.gleit;g.t=Math.min(1,g.t+d/g.d);const k=g.t*g.t*(3-2*g.t);m.p.o.position.lerpVectors(g.a,g.b,k);if(g.t>=1)m.gleit=null}if(m.z==='geht')ausweichen(m,d);else if(m.z!=='tuer'&&m.dann&&(m.t-=d)<=0){const f=m.dann;m.dann=null;f()}
      const e=ich();if(e&&ab(e,m.p.o.position)>fern+8&&m.z!=='sitzt')raus(m)}
    if(begl&&ich())mitgehen(d);
    if(++n%6)return;begegnung(d*6);wart-=d*6;if(!laedt&&wart<=0&&L.length<N){wart=zz(2.5,7);neu()}
    if(o.bekannt&&!gerufen&&ich()){if(o.ruhig?.())ruf=Math.max(ruf,6);else if((ruf-=d*6)<=0)kommt()}};
  const stop=()=>{if(aus)return;aus=1;B.tick=B.tick.filter(f=>f!==tick);for(const m of L.splice(0))ent(m.p)};
  B.tick.push(tick);return{stop,alle:L,begleite,halt,los,get bekannt(){return bek}}}
