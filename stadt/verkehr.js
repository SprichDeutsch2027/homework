// Машины, велосипедист и автобус на улице: едут по кольцевой дороге через весь город, тормозят перед людьми, трамваем и друг перед другом, выезжают из-за угла и пропадают только там, где их не видно; ещё несколько машин стоят у обочины.
// verkehr(VI, {autos, rad, lebt}) → {stop()}. Дороги: трамвайная улица, набережная, бульвар; в узких пешеходных улочках машин нет. Сетки и картинки — tools/stadt/viertel_neu/verkehr3d.py и verkehr_bild.py.
import{T,V,cl,mix,Mensch}from'./buehne.js?v=36';import{wert,stunde,faerbe}from'./v/zeit.js?v=36';
const O='stadt/v/',PI=Math.PI,hyp=Math.hypot,wink=a=>Math.atan2(Math.sin(a),Math.cos(a)),zz=(a,b)=>a+Math.random()*(b-a),url=p=>window.SDX?SDX(p):p;
/* ── дорога: замкнутая линия середины полосы, точка каждые 0,25 м ── */
const DS=.25,OST=-34.15,WEST=-37.1,SUED=72.5,NORD=75.6,KS=-75,KN=-71.9;
// разворот каплей: чуть вправо, круг влево, обратно на встречную полосу; m — центр, h — куда ехали, g — полполосы
function wende(mx,mz,hx,hz,g,R=4.4,q=5){const rx=-hz,rz=hx,l=Math.sqrt((R+q)**2-(g+q)**2),e=Math.atan2(l,g+q),o=[],p=(a,b)=>o.push([mx+hx*a+rx*b,mz+hz*a+rz*b]);for(let i=0;i<=20;i++){const f=e*i/20;p(-l+q*Math.sin(f),g+q-q*Math.cos(f))}for(let i=1;i<60;i++){const f=-e+(PI+2*e)*i/60;p(R*Math.sin(f),R*Math.cos(f))}for(let i=20;i>=0;i--){const f=e*i/20;p(-l+q*Math.sin(f),-(g+q-q*Math.cos(f)))}return o}
// поворот на углу: скругление радиуса r
const ecke=(x,z,ax,az,bx,bz,r)=>{const o=[];for(let i=0;i<=16;i++){const f=i/16*PI/2;o.push([x-ax*r*(1-Math.sin(f))+bx*r*(1-Math.cos(f)),z-az*r*(1-Math.sin(f))+bz*r*(1-Math.cos(f))])}return o};
const LINIE=()=>{const we=(OST+WEST)/2,wg=(OST-WEST)/2,bx=(SUED+NORD)/2,kx=(KS+KN)/2,g=(NORD-SUED)/2;return[...wende(-121.3,we,-1,0,wg,4.15),...ecke(SUED,OST,1,0,0,1,5),...wende(bx,14.7,0,1,g),...wende(bx,-67.5,0,-1,g,4.1),...ecke(SUED,WEST,0,1,-1,0,4.5),
  ...ecke(KN,WEST,-1,0,0,-1,4.5),...wende(kx,-88,0,-1,g),...wende(kx,-9,0,1,g),...ecke(KN,WEST,0,-1,-1,0,5.5)]};
// автобус: с моста по трамвайной улице, налево на бульвар, конечная у киоска (по кругу ему не развернуться)
const BUSLINIE=()=>[[-114,OST],...ecke(NORD,OST,1,0,0,-1,8),[NORD,-90]];
class Bahn{constructor(L,offen){const X=[],Z=[];let r=0;for(let i=0;i<L.length-(offen?1:0);i++){const a=L[i],b=L[(i+1)%L.length],l=hyp(b[0]-a[0],b[1]-a[1]);for(;r<l;r+=DS){X.push(a[0]+(b[0]-a[0])*r/l);Z.push(a[1]+(b[1]-a[1])*r/l)}r-=l}this.X=X;this.Z=Z;this.n=X.length;this.offen=offen;this.L=this.n*DS;const N=offen?i=>Math.max(0,Math.min(this.n-1,i)):i=>(i%this.n+this.n)%this.n;this.N=N;
    // кривизна (сглажено на 2 м) → предел скорости: в повороте не быстрее 2 м/с² вбок
    this.K=X.map((_,i)=>{const w=j=>Math.atan2(X[N(j+4)]-X[N(j-4)],Z[N(j+4)]-Z[N(j-4)]);return wink(w(i+4)-w(i-4))/2})}
  i(s){return this.N(Math.round(s/DS))}
  vor(a,b){return this.offen?b<a?1e6:b-a:((b-a)%this.L+this.L)%this.L}   // сколько по дороге от a до b
  p(s,q=0,o={}){const a=this.offen?cl(s/DS,0,this.n-1.01):((s/DS)%this.n+this.n)%this.n,N=this.N,i=a|0,f=a-i,j=N(i+1),x=mix(this.X[i],this.X[j],f),z=mix(this.Z[i],this.Z[j],f);const u=N(i-2),v=N(i+3),dx=this.X[v]-this.X[u],dz=this.Z[v]-this.Z[u],l=hyp(dx,dz)||1;o.x=x-dz/l*q;o.z=z+dx/l*q;o.w=Math.atan2(dx,dz);return o}}
// перекрёстки: внутри — кто-то один; трамвай — всегда первый
const KREUZ=[{x0:64.5,x1:83,z0:-47.6,z1:-27},{x0:-81,x1:-65,z0:-43.5,z1:-27.5}];
const ZEBRA={x:74.05,z:-45.2,b:6.6,t:3};
// стоят у обочины: x, z, куда носом, цвет, номер
export const PARKT=[[-67.8,-70.6,0,'#7f8894',1],[70.1,-53,PI,'#8c1f1f',2],[77.9,-1.2,0,'#d9dcdf',0]];
const FARBEN=['#a81c1c','#1d3f73','#c9ccd0','#3b4046','#2d6a57','#d8d5c8','#6d7681','#b06a1e'];
// размеры: ось задних колёс — точка на дороге; m — середина кузова от неё, l/b — полдлины и полширины, nase — до переднего бампера
const AUTO={m:1.318,l:2.02,b:.9,nase:3.32,rad:2.516,r:.318,v:6.4,kr:[-1.15,0,1.15],kb:.92},BUS={m:2.145,l:5.27,b:1.25,nase:7.41,rad:4.942,r:.455,v:5.8,kr:[-4.3,-3,-1.5,0,1.5,3,4.3],kb:1.3,ende:4.6},VELO={m:.54,l:.92,b:.32,nase:1.44,rad:1.08,r:.345,v:3.8,kr:[-.45,.45],kb:.42};
const FAHRER=['male-adult-04','male-alt-01','male-adult-14'];
export const WORTV={auto:['das Auto','a car','автомобіль, машина','автомобиль, машина','Das Auto hält an und lässt uns vorbei.','The car stops and lets us pass.','Машина зупиняється і пропускає нас.','Машина останавливается и пропускает нас.',1.1],parkauto:['das Auto','a car','автомобіль, машина','автомобиль, машина','Das Auto steht am Straßenrand.','The car is parked by the side of the road.','Машина стоїть край дороги.','Машина стоит у края дороги.',1.1],radler:['der Radfahrer','a cyclist','велосипедист','велосипедист','Der Radfahrer fährt auch im Winter mit dem Fahrrad.','The cyclist rides his bike even in winter.','Велосипедист їздить велосипедом навіть узимку.','Велосипедист ездит на велосипеде даже зимой.',1.3],bus:['der Bus','a bus','автобус','автобус','Der Bus fährt bis zur Endhaltestelle.','The bus goes to the last stop.','Автобус їде до кінцевої зупинки.','Автобус едет до конечной остановки.',1.9],zebra:['der Zebrastreifen','a crosswalk','пішохідний перехід, зебра','пешеходный переход, зебра','Am Zebrastreifen müssen die Autos anhalten.','Cars have to stop at the crosswalk.','На зебрі машини мусять зупинитися.','На зебре машины должны остановиться.',.3]};
// слова на том, что ездит: точка едет вместе с машиной (пока её нет — далеко в стороне). Список готов сразу, чтобы маленькая карта его увидела
export function worteV(VI){return VI.worteF??=(()=>{const n=VI.B.lite?1:3,L=[];for(let i=0;i<n;i++)L.push({n:'auto',p:V(1e4,0,1e4)});L.push({n:'radler',p:V(1e4,0,1e4)},{n:'bus',p:V(1e4,0,1e4)});for(const[x,z]of parkt(VI))L.push({n:'parkauto',p:V(x,1.1,z),fest:1});L.push({n:'zebra',p:V(ZEBRA.x,.3,ZEBRA.z),fest:1});return L})()}
const parkt=VI=>VI.B.lite?PARKT.slice(0,2):PARKT;

/* ── сетки ── */
// из .glb: всё в обычные числа, уже в метрах
function roh(k){const g=k.geometry,A=g.attributes,n=A.position.count,p=new Float32Array(n*3),q=new Float32Array(n*3),v=V(),m=k.matrixWorld,N=new T.Matrix3().getNormalMatrix(m);for(let i=0;i<n;i++){v.fromBufferAttribute(A.position,i).applyMatrix4(m).toArray(p,i*3);v.fromBufferAttribute(A.normal,i).applyMatrix3(N).normalize().toArray(q,i*3)}const o=new T.BufferGeometry;o.setAttribute('position',new T.BufferAttribute(p,3));o.setAttribute('normal',new T.BufferAttribute(q,3));for(const[a,b,c]of[['uv','uv',2],['color','color',3]])if(A[a]){const w=new Float32Array(n*c);for(let i=0;i<n;i++){w[i*c]=A[a].getX(i);w[i*c+1]=A[a].getY(i);if(c>2)w[i*c+2]=A[a].getZ(i)}o.setAttribute(b,new T.BufferAttribute(w,c))}o.setIndex([...g.index.array]);return o}
async function lade(VI){const B=VI.B,[g,f,m,bu]=await Promise.all([B.gl.loadAsync(url(O+'verkehr.glb')),VI.tex('auto_f'),VI.tex('auto_m'),VI.tex('bus')]);f.flipY=m.flipY=bu.flipY=false;bu.needsUpdate=true;m.colorSpace=T.NoColorSpace;m.needsUpdate=f.needsUpdate=true;g.scene.updateMatrixWorld(true);const G={};g.scene.traverse(k=>{if(k.isMesh)G[k.name]=roh(k)});return{G,f,m,bu}}
// краска, стекло, фары, снег на крыше и соль на порогах — одним материалом; у каждой машины свои цвет, свет, снег и номер
function lack(f,mk,lite){const m=lite?new T.MeshStandardMaterial({map:f}):new T.MeshPhysicalMaterial({map:f,clearcoat:1,clearcoatRoughness:.05});m.onBeforeCompile=s=>{s.uniforms.tM={value:mk};s.vertexShader=s.vertexShader.replace('void main() {','attribute vec3 aF;attribute vec4 aW;varying vec3 vF,vP,vO;varying vec4 vW;void main(){vF=aF;vW=aW;vP=position;vO=normalize(mat3(instanceMatrix)*normal);').replace('#include <uv_vertex>','#include <uv_vertex>\nif(vMapUv.x>.512&&vMapUv.x<.5885&&vMapUv.y>.146&&vMapUv.y<.85)vMapUv.x+=aW.w*.07617;');
    s.fragmentShader=s.fragmentShader.replace('void main() {','uniform sampler2D tM;varying vec3 vF,vP,vO;varying vec4 vW;float h3(vec3 p){return fract(sin(dot(p,vec3(41.3,289.1,97.7)))*43758.5);}float no3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}\nvoid main(){')
    .replace('#include <map_fragment>',`vec4 tx=texture2D(map,vMapUv);vec3 mk=texture2D(tM,vMapUv).rgb;float la=smoothstep(.08,.42,mk.r);diffuseColor.rgb=mix(tx.rgb,vF*pow(max(tx.r,.001),.62)*.66,la);
 float sa=smoothstep(.50,.2,vP.y+(no3(vP*13.)-.5)*.10)*.22;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.13,.127,.125),sa*max(la,.35));
 float sn=vW.z*smoothstep(.52,.80,vO.y+(no3(vP*1.7)-.5)*.26+(no3(vP*14.)-.5)*.07)*step(.7,vP.y);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.66,.72,.82)*(.86+.2*no3(vP*17.)),sn);`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(mix(mix(.55,.26,la),.06,mk.g),.95,max(sn,sa*.8));')
    .replace('#include <metalnessmap_fragment>','float metalnessFactor=la*.34*(1.-sn);')
    .replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat*=max(la,mk.g)*(1.-sn);\n#endif')
    .replace('#include <emissivemap_fragment>','if(vP.z>0.)totalEmissiveRadiance+=vec3(1.,.93,.78)*mk.b*vW.x*2.4;else totalEmissiveRadiance+=vec3(1.,.035,.02)*mk.b*vW.y*(1.-sn);')};m.customProgramCacheKey=()=>'auto1'+(lite?'k':'');return m}
// резина матовая, металл блестит: по яркости цвета
function glanz(m,k,mehr){m.onBeforeCompile=s=>{mehr?.(s);s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>','float gz=smoothstep(.03,.3,max(vColor.r,vColor.g));float roughnessFactor=mix(.86,.34,gz);diffuseColor.rgb*=.72;').replace('#include <metalnessmap_fragment>','float metalnessFactor=gz*.55;')};m.customProgramCacheKey=()=>k;return m}
// велосипед одной сеткой: у каждой части своя матрица (рама, руль с вилкой, колёса, шатуны, педали)
function velo(G){const T_=['velo_rahmen','velo_vorn','velo_rad','velo_rad','velo_kurbel','velo_pedal','velo_pedal'],p=[],n=[],c=[],t=[],ix=[];T_.forEach((k,j)=>{const g=G[k],o=p.length/3;p.push(...g.attributes.position.array);n.push(...g.attributes.normal.array);c.push(...g.attributes.color.array);for(let i=0;i<g.attributes.position.count;i++)t.push(j);for(const i of g.index.array)ix.push(i+o)});const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setAttribute('teil',new T.Float32BufferAttribute(t,1));g.setIndex(ix);
  const M=T_.map(()=>new T.Matrix4),dreht=s=>{s.uniforms.uM={value:M};s.vertexShader=s.vertexShader.replace('void main() {','uniform mat4 uM[7];attribute float teil;void main(){mat4 mT=uM[int(teil+.5)];').replace('#include <beginnormal_vertex>','vec3 objectNormal=mat3(mT)*normal;').replace('#include <begin_vertex>','vec3 transformed=(mT*vec4(position,1.)).xyz;')};
  const m=glanz(new T.MeshStandardMaterial({vertexColors:true}),'velo1',dreht);const d=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});d.onBeforeCompile=dreht;d.customProgramCacheKey=()=>'velo1t';const o=new T.Mesh(g,m);o.customDepthMaterial=d;o.frustumCulled=false;o.receiveShadow=true;o.M=M;return o}
const flaeche=(w,h,mal)=>{const c=document.createElement('canvas');c.width=w;c.height=h;mal(c.getContext('2d'));const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t};

/* ── человек на велосипеде: таз на седле, ноги за педалями, руки на руле ── */
const _a=V(),_b=V(),_c=V(),_q=new T.Quaternion,_r=new T.Quaternion;
function richte(k,kind,ziel){k.updateWorldMatrix(true,false);kind.updateWorldMatrix(false,false);_a.setFromMatrixPosition(k.matrixWorld);_b.setFromMatrixPosition(kind.matrixWorld).sub(_a).normalize();_q.setFromUnitVectors(_b,_c.copy(ziel).normalize());drehe(k,_q)}
function drehe(k,q){k.updateWorldMatrix(true,false);const w=k.getWorldQuaternion(new T.Quaternion).premultiply(q);k.quaternion.copy(k.parent.getWorldQuaternion(_r).invert().multiply(w));k.updateWorldMatrix(false,false)}
// две кости до точки: колено (локоть) смотрит в сторону pol
function glied(o,u,e,ziel,pol){o.updateWorldMatrix(true,false);u.updateWorldMatrix(false,false);e.updateWorldMatrix(false,false);const A=V().setFromMatrixPosition(o.matrixWorld),K=V().setFromMatrixPosition(u.matrixWorld),E=V().setFromMatrixPosition(e.matrixWorld),l1=A.distanceTo(K),l2=K.distanceTo(E),d=ziel.clone().sub(A),l=cl(d.length(),Math.abs(l1-l2)+.01,(l1+l2)*.998);d.normalize();const c=cl((l1*l1+l*l-l2*l2)/(2*l1*l),-1,1),p=pol.clone().addScaledVector(d,-pol.dot(d)).normalize();richte(o,u,d.clone().multiplyScalar(c).addScaledVector(p,Math.sqrt(1-c*c)));u.updateWorldMatrix(true,false);A.setFromMatrixPosition(u.matrixWorld);richte(u,e,ziel.clone().sub(A))}

export function verkehr(VI,o={}){
  if(VI.verkehr)return VI.verkehr;
  const B=VI.B,lite=B.lite,N=o.autos??(lite?1:3),lebt=o.lebt||(()=>VI.an&&B.ort===VI.o),W=VI.bahn??=new Bahn(LINIE()),WB=VI.bahnB??=new Bahn(BUSLINIE(),1),PK=parkt(VI),worte=worteV(VI),F=[];let aus=0,S=null,n=0;
  /* ── где дорога ── */
  const zelle=VI.fahrb??=(()=>{const s=new Set;for(let i=0;i<W.n;i++){const ost=Math.abs(W.Z[i]-OST)<.02&&W.X[i]>-112&&W.X[i]<64;for(let a=-1.25;a<=(ost?2.3:1.25);a+=.25){const p=W.p(i*DS,a);s.add(Math.round(p.x*2)*4096+Math.round(p.z*2))}}for(let i=0;i<WB.n;i++)for(let a=-1.25;a<=1.25;a+=.25){const p=WB.p(i*DS,a);s.add(Math.round(p.x*2)*4096+Math.round(p.z*2))}return s})();
  const fahrbahn=(x,z)=>zelle.has(Math.round(x*2)*4096+Math.round(z*2));
  // где вход в перекрёсток и выход из него
  const tore=W=>{const T_=[];for(const[k,q]of KREUZ.entries()){const in_=i=>{i=W.N(i);const x=W.X[i],z=W.Z[i];return x>q.x0&&x<q.x1&&z>q.z0&&z<q.z1};for(let i=1;i<=W.n-(W.offen?1:0);i++)if(in_(i)&&!in_(i-1)){let j=i;while(in_(j)&&j<i+W.n)j++;const e=W.N(i);T_.push({k,a:e*DS,b:j*DS,ost:Math.abs(W.Z[e]-OST)<.3&&W.X[e]<W.X[W.N(e+4)]})}}return T_};
  const TW=tore(W),TB=tore(WB);
  const halter=KREUZ.map(()=>null);
  /* ── кто едет ── */
  const neuF=(art,i)=>({art,M:art==='auto'?AUTO:art==='bus'?BUS:VELO,W:art==='bus'?WB:W,T:art==='bus'?TB:TW,s:0,v:0,a:0,q:0,x:1e4,z:1e4,g:0,an:0,roll:0,lenk:0,kurbel:0,neig:0,nick:0,farbe:new T.Color(FARBEN[0]),nr:i%3,w:null,weg:0,warte:zz(.2,1.5)*(i+1),steht:0});
  for(let i=0;i<N;i++){const f=neuF('auto',i);f.w=worte[i];F.push(f)}const Rf=o.rad===0?null:neuF('rad',0);if(Rf){Rf.w=worte.find(w=>w.n==='radler');Rf.warte=2.5;F.push(Rf)}
  const Bf=o.bus===0?null:neuF('bus',0);if(Bf){Bf.w=worte.find(w=>w.n==='bus');Bf.warte=lite?20:6;F.push(Bf)}
  const ich=()=>VI.p,lage=f=>{const h=f.W.p(f.s,f.q),v=f.W.p(f.s+f.M.rad,f.q);f.g=Math.atan2(v.x-h.x,v.z-h.z);f.hx=h.x;f.hz=h.z;f.x=h.x+Math.sin(f.g)*f.M.m;f.z=h.z+Math.cos(f.g)*f.M.m;f.zl=wink(v.w-f.g)};
  // точка внутри кузова (с запасом r); vorn — сколько ещё занято перед носом
  const drin=(f,x,z,r,vorn=0)=>{const dx=x-f.x,dz=z-f.z,s=Math.sin(f.g),c=Math.cos(f.g),l=dx*s+dz*c,q=dx*c-dz*s;return l>-f.M.l-r&&l<f.M.l+r+vorn&&Math.abs(q)<f.M.b+r};
  /* ── видно ли с места ученика: в поле зрения и не за домом ── */
  const waende=()=>S_w??=[...VI.waende,...VI.plan].map(w=>[w.a[0],w.a[1],w.d[0]*w.l,w.d[1]*w.l]);let S_w=null;
  const verdeckt=(x,z)=>{const p=ich(),dx=x-p.x,dz=z-p.z;for(const[a,b,c,d]of waende()){const n=dx*d-dz*c;if(Math.abs(n)<1e-6)continue;const t=((a-p.x)*d-(b-p.z)*c)/n,u=((a-p.x)*dz-(b-p.z)*dx)/n;if(t>.001&&t<.995&&u>=0&&u<=1)return true}return false};
  const unsichtbar=(x,z,g,M)=>{const p=ich(),l=hyp(x-p.x,z-p.z);if(l>104)return true;const f=Math.atan(Math.tan(B.c.fov*PI/360)*B.c.aspect)+.3,s=Math.sin(g),c=Math.cos(g);for(const[a,b]of[[0,0],[1,1],[1,-1],[-1,1],[-1,-1],[.5,0],[-.5,0]]){const X=x+s*a*M.l+c*b*M.b,Z=z+c*a*M.l-s*b*M.b,w=Math.abs(wink(Math.atan2(-(X-p.x),-(Z-p.z))-VI.gier));if((w<f||l<30)&&!verdeckt(X,Z))return false}return true};
  const nahAn=(W,s,weit)=>{const p=ich();for(let d=0;d<weit;d+=4){const i=W.i(s+d);if(hyp(W.X[i]-p.x,W.Z[i]-p.z)<44)return d}return-1};
  // выехать: место, которого ученик не видит, и дорога оттуда ведёт к нему
  // улица перекрыта (авария): машины встают перед барьером, автобус и велосипед сюда не едут
  const zuVor=(W,s,weit)=>{const Z=VI.strassezu;if(!Z)return 1e9;const o={};for(let e=0;e<weit;e+=1.5){if(W.offen&&s+e>W.L)break;W.p(s+e,0,o);if(Z.some(([x,z,r])=>hyp(o.x-x,o.z-z)<r+1.1))return e}return 1e9};
  function raus(f){const W=f.W;if(lite&&(f===Bf?Rf:f===Rf?Bf:null)?.an)return false;for(let k=0;k<16;k++){const s=Math.random()*(W.offen?170:W.L),h=W.p(s),M=f.M,p=ich(),l=hyp(h.x-p.x,h.z-p.z);if(l>110||l<16||nahAn(W,s,l<40?70:110)<0)continue;if(f.T.some(t=>W.vor(t.a-M.nase-3,s)<t.b-t.a+M.nase+3+M.l))continue;if(VI.strassezu){const e=zuVor(W,s,140);if(e<26||(e<1e9&&(f!==F[0])))continue}f.s=s;f.q=0;lage(f);if(!unsichtbar(f.x,f.z,f.g,M)||F.some(q=>q!==f&&q.an&&hyp(q.x-f.x,q.z-f.z)<12+M.l+q.M.l)||tramNah(f.x,f.z,4+M.l)||B.leute.some(q=>hyp(q.o.position.x-f.x,q.o.position.z-f.z)<3+M.l)||(W.offen&&hyp(f.x-VI.p.x,f.z-VI.p.z)<14))continue;f.an=1;f.v=f.M.v*.7;f.weg=0;f.steht=0;if(f.art==='auto'){const da=F.filter(q=>q!==f&&q.an).map(q=>q.fi);let i;do i=Math.random()*FARBEN.length|0;while(da.includes(i));f.fi=i;f.farbe.set(FARBEN[i])}return true}lage(f);return false}
  const hinein=f=>{f.an=0;f.v=0;f.x=f.z=1e4;f.warte=f===Bf?zz(25,55):lite&&f===Rf?zz(8,25):zz(1.5,6);f.w.p.set(1e4,0,1e4);halter.forEach((h,i)=>{if(h===f)halter[i]=null})};
  /* ── трамвай ── */
  const tramX=()=>VI.tram.visible?VI.tram.position.x:null,tramNah=(x,z,r)=>tramX()!=null&&Math.abs(z+34.35)<1.45+r&&Math.abs(x-tramX())<12.9+r;
  /* ── водитель: сколько метров свободно впереди ── */
  const MENSCHEN=()=>{const L=[[VI.p.x,VI.p.z,0,0]];for(const p of B.leute)if(p.o.visible){const q=p.o.position,w=p.weg&&!p.wart?p.weg.v*.9:0;L.push([q.x,q.z,Math.sin(p.o.rotation.y)*w,Math.cos(p.o.rotation.y)*w,p])}return L};
  function frei(f,L){const M=f.M,W=f.W,bis=f.v*f.v/3.6+f.v*.6+5,q=f.q,o={};let d=99,wer=0;const naht=(x,z,r,luft,t)=>{for(let e=-.2;e<bis&&e<d+luft;e+=.4){W.p(f.s+M.nase+e,q,o);if((o.x-x)**2+(o.z-z)**2<r*r){const l=e-luft;if(l<d){d=l;wer=t}return}}};
    f.bl=null;for(const[x,z,vx,vz,p]of L){if(Math.abs(x-f.x)>30||Math.abs(z-f.z)>30)continue;const d0=d;naht(x,z,M.b+.55,.7,1);if(d<d0)f.bl=p;if(vx||vz){naht(x+vx*.7,z+vz*.7,M.b+.4,.7,1);naht(x+vx*1.3,z+vz*1.3,M.b+.3,.7,1)}}
    for(const g of F)if(g!==f&&g.an&&hyp(g.x-f.x,g.z-f.z)<32)for(const k of g.M.kr)naht(g.x+Math.sin(g.g)*k,g.z+Math.cos(g.g)*k,M.b+g.M.kb+.22,1.1,2);
    const t=tramX();if(t!=null)for(let e=-.2;e<bis;e+=.4){W.p(f.s+M.nase+e,q,o);if(Math.abs(o.z+34.35)<1.5+M.b&&Math.abs(o.x-t)<13.2){if(e-1.6<d){d=e-1.6;wer=3}break}}
    // зебра: стоит или идёт человек — ждём перед ней
    for(let e=0;e<bis;e+=.5){W.p(f.s+M.nase+e,q,o);if(Math.abs(o.z-ZEBRA.z)<ZEBRA.t/2+.6&&Math.abs(o.x-ZEBRA.x)<4){if(e>.8&&L.some(([x,z,vx])=>Math.abs(z-ZEBRA.z)<ZEBRA.t/2+.2&&Math.abs(x+vx-ZEBRA.x)<ZEBRA.b/2+.9)&&e-.9<d){d=e-.9;wer=4}break}}
    if(VI.strassezu)for(let e=-1;e<bis+2;e+=.4){W.p(f.s+M.nase+e,q,o);if(VI.strassezu.some(([x,z,r])=>hyp(o.x-x,o.z-z)<r+M.b)){if(e-1.2<d){d=e-1.2;wer=7}break}}
    if(W.offen){const e=W.L-M.ende-f.s-M.nase;if(e<d){d=e;wer=6}}   // конечная
    // перекрёсток: занять можно, если он пуст и трамвай не подходит
    for(const t of f.T){const e=W.vor(f.s+M.nase,t.a),z=KREUZ[t.k];if(e>bis||halter[t.k]===f)continue;const x=tramX(),tr=!t.ost&&(x!=null?x+12.9>z.x0-30&&x-12.9<z.x1+1:t.k===1&&!!VI.tramF);if(!halter[t.k]&&!tr&&!(wer===2&&d<e+1)&&!F.some(g=>g!==f&&g.an&&g.W===W&&W.vor(g.s+g.M.nase,t.a)<Math.min(e,40))){halter[t.k]=f;f.tor=t;f.nimmt=0;continue}if(e-.6<d){d=e-.6;wer=5}}
    f.wer=wer;return d}
  // велосипедист объезжает стоящего на пути, если рядом есть место
  function spur(f,L,d){const i=W.i(f.s+1),ost=Math.abs(W.Z[i]-OST)<.02&&W.X[i]>-108&&W.X[i]<66,basis=ost?1.9:.25,frei_=q=>{const o={};for(let e=0;e<8;e+=.7){W.p(f.s+1+e,q,o);if(L.some(([x,z])=>hyp(x-o.x,z-o.z)<.95))return false}return true};let z=basis;if((n+7)%8===0||f.qz==null){for(const q of ost?[1.9,1.3,.8,.3]:[.25,-.35,.8])if(frei_(q)){z=q;break}f.qz=z}const k=cl(f.qz-f.q,-1,1)*Math.min(.8,f.v*.22);f.q+=k*d}
  function fahre(f,L,d){const M=f.M,W=f.W;
    // занял перекрёсток, а сам застрял перед ним — уступить
    if(f.steht>2.5)for(let k=0;k<halter.length;k++)if(halter[k]===f&&f.tor?.k===k&&W.vor(f.s+M.nase,f.tor.a)<30)halter[k]=null;
    for(let k=0;k<halter.length;k++)if(halter[k]===f&&f.tor?.k===k&&(W.offen?f.s-(M.l-M.m)-.4>f.tor.b:W.vor(f.tor.a,f.s-(M.l-M.m)-.4)>W.vor(f.tor.a,f.tor.b)&&W.vor(f.tor.a,f.s-M.l)<W.L/2))halter[k]=null;
    if(f.art==='rad')spur(f,L,d);const l=frei(f,L);let v=M.v*(f.art==='auto'?f.nr===1?.94:1:1);
    // впереди поворот — заранее медленнее
    for(let e=0;e<14;e+=1){const k=Math.abs(W.K[W.i(f.s+M.rad*.5+e)]);if(k>.03){const g=Math.sqrt((f.art==='rad'?2.4:f.art==='bus'?1.6:2)/k);v=Math.min(v,Math.sqrt(g*g+2*1.6*Math.max(0,e-1)))}}
    const a=2.3;v=Math.min(v,l<=0?0:Math.sqrt(2*a*l));const vor_=f.v;if(v>f.v)f.v=Math.min(v,f.v+d*(f.art==='auto'?1.5:f.art==='bus'?1:.9));else f.v=Math.max(v,f.v-d*(l<1?9:l<f.v*f.v/5?6:3.4));if(f.v<.03&&v<.05)f.v=0;f.a=mix(f.a,(f.v-vor_)/Math.max(d,.001),1-Math.exp(-d*6));f.steht=f.v<.05?f.steht+d:0;
    const w0=f.g;f.s+=f.v*d;if(!W.offen)f.s%=W.L;lage(f);f.dg=mix(f.dg||0,wink(f.g-w0)/Math.max(d,.001),1-Math.exp(-d*5));f.roll+=f.v*d/M.r;f.lenk=mix(f.lenk,f.zl,1-Math.exp(-d*9))}
  /* ── люди рядом с машинами: не выходят под колёса, стоящую обходят ── */
  const sperre=(x,z,r=.3)=>F.some(f=>f.an&&drin(f,x,z,r)),gefahr=(x,z)=>F.some(f=>f.an&&f.v>.5&&drin(f,x,z,.35,f.v*1.5+1)),voll=(x,z,r=.3)=>F.some(f=>f.an&&drin(f,x,z,r,f.v>.4?f.v*f.v/14+.5:0));
  // шаг ученика: в машину и под колёса нельзя, а отойти от неё можно всегда
  const abst=(f,x,z)=>{const dx=x-f.x,dz=z-f.z,s=Math.sin(f.g),c=Math.cos(f.g);return Math.max(Math.abs(dx*s+dz*c)-f.M.l,Math.abs(dx*c-dz*s)-f.M.b)},darf=(x0,z0,x,z)=>!F.some(f=>{if(!f.an)return false;const e=f.v>.4?f.v*f.v/14+.5:0;return drin(f,x,z,.28,e)&&!(drin(f,x0,z0,.28,e)&&abst(f,x,z)>=abst(f,x0,z0))});
  function umgehen(p,f){const g=p.weg,q=p.o.position,z=g.pts[0],s=Math.sin(f.g),c=Math.cos(f.g),E=[[1,1],[1,-1],[-1,-1],[-1,1]].map(([a,b])=>{const l=(f.M.l+.62)*a,k=(f.M.b+.62)*b;return V(f.x+s*l+c*k,0,f.z+c*l-s*k)}),ok=(a,b)=>{for(let i=0;i<=8;i++)if(drin(f,mix(a.x,b.x,i/8),mix(a.z,b.z,i/8),.28))return false;return true};let best=null;for(let i=0;i<4;i++){if(VI.fest(E[i].x,E[i].z,.3)||!ok(q,E[i]))continue;for(const w of[[E[i]],[E[i],E[(i+1)%4]],[E[i],E[(i+3)%4]]]){const e=w[w.length-1];if(!ok(e,z)||(w[1]&&(VI.fest(e.x,e.z,.3)||!ok(w[0],e))))continue;let l=q.distanceTo(w[0])+e.distanceTo(z)+(w[1]?w[0].distanceTo(e):0);if(!best||l<best.l)best={l,w}}}if(best)g.pts.unshift(...best.w);return!!best}
  function leuteAcht(d){for(const p of B.leute){if(!p.o.visible)continue;if(!p.weg){if(p.vw){p.vw=0;p.wart=0}continue}const q=p.o.position,zi=p.weg.pts[0];if(!zi)continue;const zl=hyp(zi.x-q.x,zi.z-q.z)||1,s=(zi.x-q.x)/zl,c=(zi.z-q.z)/zl,x=q.x+s*.6,z=q.z+c*.6,f=F.find(f=>f.an&&drin(f,x,z,.3)),ge=!f&&!gefahr(q.x,q.z)&&(gefahr(q.x+s*.8,q.z+c*.8)||gefahr(q.x+s*1.5,q.z+c*1.5));
      if(f&&f.v<.3){p.vt=(p.vt||0)+d;if(p.vt>1.2){p.vt=0;if(umgehen(p,f)){if(p.wart&&p.eigen)p.wart=0,p.spiel('walk',{ein:.25})}continue}}else p.vt=0;
      if(p.eigen)continue;   // прохожие ждут сами (leute.js)
      if(f||ge){if(!p.wart){p.wart=1;p.vw=p.akt?.timeScale||1;p.ruhe()}}else if(p.vw){const t=p.vw;p.vw=0;p.wart=0;p.spiel('walk',{ein:.25,tempo:t})}}
    // поворачивая, машина чуть заносит корму — ученик отступает на полшага
    for(const f of F)if(f.an&&f.v>.05&&drin(f,VI.p.x,VI.p.z,.34)){const s=Math.sin(f.g),c=Math.cos(f.g),q=(VI.p.x-f.x)*c-(VI.p.z-f.z)*s,k=Math.min(.05,f.M.b+.36-Math.abs(q))*(q<0?-1:1),x=VI.p.x+c*k,z=VI.p.z-s*k;if(!VI.fest(x,z,.2)){VI.p.x=x;VI.p.z=z}}
    // кто-то стоит на дороге и держит машину или трамвай — отойти в сторону
    const weg_=p=>{if(!p||(p.weg&&!(p.wart&&p.eigen))||VI.halt||p.b!==B)return;const q=p.o.position;let b=null;for(let r=.5;r<5&&!b;r+=.5)for(let i=0;i<16;i++){const w=i*PI/8,x=q.x+Math.sin(w)*r,z=q.z+Math.cos(w)*r;if(!fahrbahn(x,z)&&Math.abs(z+34.35)>2.3&&VI.frei(x,z,.36)&&hyp(x-VI.p.x,z-VI.p.z)>1.1&&!B.leute.some(g=>g!==p&&g.o.visible&&hyp(g.o.position.x-x,g.o.position.z-z)<.8)){b=V(x,0,z);break}}if(b){const w=p.o.rotation.y;if(p.weg){p.weg.pts.unshift(b);p.wart=0;p.spiel('walk',{ein:.25})}else p.geh([b],{ende:w})}};
    for(const f of F)if(f.an&&f.wer===1&&f.steht>3.5&&f.bl){weg_(f.bl);f.steht=.1}
    if((n&63)===0&&tramX()!=null){const x=tramX()+12.9;for(const p of B.leute)if(p.o.visible&&!p.weg&&Math.abs(p.o.position.z+34.35)<2.1&&p.o.position.x>x-1&&p.o.position.x<x+4)weg_(p)}
    // ученик идёт сам по точкам и упёрся в стоящую машину — новая дорога
    const A=VI.auto,ge=hyp(VI.p.x-(VI.px_??0),VI.p.z-(VI.pz_??0))/Math.max(d,.001);VI.px_=VI.p.x;VI.pz_=VI.p.z;if(A?.L?.length&&ge<.35&&!VI.halt){VI.vt=(VI.vt||0)+d;if(VI.vt>.8&&F.some(f=>f.an&&drin(f,VI.p.x,VI.p.z,1))){VI.vt=0;if((VI.vn=(VI.vn||0)+1)>4){VI.vn=0;VI.auto=null;A.ok?.()}else A.L=VI.weg(VI.p,A.L[A.L.length-1])}}else{VI.vt=0;if(ge>1)VI.vn=0}}
  /* ── рисуем ── */
  const mA=new T.Matrix4,mB=new T.Matrix4,mC=new T.Matrix4,eu=new T.Euler(0,0,0,'YXZ'),qu=new T.Quaternion,eins=V(1,1,1),ps=V(),setz=(m,x,y,z,a=0,b=0,c=0)=>m.compose(ps.set(x,y,z),qu.setFromEuler(eu.set(a,b,c)),eins);
  async function baue(){const{G,f,m,bu}=await lade(VI);if(aus)return;const g=new T.Group;g.name='verkehr';const all=N+PK.length,la=lack(f,m,lite),inst=(geo,mat,n)=>{const q=new T.InstancedMesh(geo,mat,n);q.frustumCulled=false;q.count=0;g.add(q);return q},karo=(geo,n)=>{const q=inst(geo,la,n);geo.setAttribute('aF',new T.InstancedBufferAttribute(new Float32Array(n*3),3));geo.setAttribute('aW',new T.InstancedBufferAttribute(new Float32Array(n*4),4));q.receiveShadow=true;return q};
    S={g,uT:{value:0},nah:karo(G.karosse,2),fern:karo(G.karosse_fern,all),rad:inst(G.rad_auto,glanz(new T.MeshStandardMaterial({vertexColors:true}),'rad1'),all*4)};
    // тень под днищем
    const ts=flaeche(96,176,x=>{for(const[u,b,a,r]of[[11,13,.5,20],[5,20,.75,14]]){x.filter=`blur(${u}px)`;x.fillStyle=`rgba(0,0,0,${a})`;x.beginPath();x.roundRect(b,b,96-2*b,176-2*b,r);x.fill()}});S.sch=inst(new T.PlaneGeometry(1,1).rotateX(-PI/2),new T.MeshBasicMaterial({map:ts,color:'#05070d',transparent:true,opacity:.9,depthWrite:false}),all+2);S.sch.renderOrder=1;
    // свет фар на снегу
    const tl=flaeche(128,192,x=>{for(const s of[42,86]){const r=x.createRadialGradient(s,152,2,s,96,92);r.addColorStop(0,'rgba(255,255,255,.62)');r.addColorStop(.45,'rgba(255,255,255,.2)');r.addColorStop(1,'rgba(255,255,255,0)');x.save();x.beginPath();x.moveTo(s-9,176);x.lineTo(s+9,176);x.lineTo(s+44,0);x.lineTo(s-44,0);x.filter='blur(6px)';x.fillStyle=r;x.fill();x.restore()}});S.pool=inst(new T.PlaneGeometry(4.6,8.4).rotateX(-PI/2).rotateY(PI),new T.MeshBasicMaterial({map:tl,transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}),N+2);S.pool.renderOrder=2;S.pool.material.tz=S.sch.material.tz=1;   // zeit.js их не перекрашивает: свет фар ночью ярче, тень — всегда тень
    const pn=N*4+6,pg=new T.BufferGeometry;pg.setAttribute('position',new T.Float32BufferAttribute(new Float32Array(pn*3),3));pg.setAttribute('color',new T.Float32BufferAttribute(new Float32Array(pn*3),3));S.gl=new T.Points(pg,new T.PointsMaterial({map:VI.kreis(),size:1.15,vertexColors:true,transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}));S.gl.frustumCulled=false;S.gl.renderOrder=3;g.add(S.gl);
    // зебра
    if(!VI.zebra){const tz=flaeche(256,128,x=>{for(let i=0;i<7;i++){x.fillStyle='rgba(226,230,238,.86)';x.fillRect(8+i*36,3,20,122)}x.globalCompositeOperation='destination-out';for(let i=0;i<900;i++){x.fillStyle=`rgba(0,0,0,${Math.random()*.5})`;x.beginPath();x.arc(Math.random()*256,Math.random()*128,Math.random()*2.6,0,7);x.fill()}});tz.anisotropy=8;const z=VI.zebra=new T.Mesh(new T.PlaneGeometry(ZEBRA.b,ZEBRA.t).rotateX(-PI/2),new T.MeshBasicMaterial({map:tz,color:'#aab3c6',transparent:true,depthWrite:false}));z.position.set(ZEBRA.x,.015,ZEBRA.z);z.renderOrder=1;VI.o.g.add(z)}
    // велосипедист
    if(Rf){const v=S.velo=velo(G),k=S.vg=new T.Group;k.rotation.order='YXZ';k.add(v);k.visible=false;g.add(k)}
    // автобус: снимки на объёмном кузове; салон, табло и фары ночью горят (альфа листа), кузов темнеет, как дома в zeit.js
    if(Bf){bu.anisotropy=8;const mb=new T.MeshBasicMaterial({map:bu,vertexColors:true,alphaTest:.5,side:T.DoubleSide,color:'#dfe2ec'});mb.tz=1;mb.onBeforeCompile=s=>{s.uniforms.uT=S.uT;s.fragmentShader='uniform float uT;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`#include <opaque_fragment>
{vec3 c=gl_FragColor.rgb;float gl=smoothstep(.96,.82,texture2D(map,vMapUv).a);if(uT<0.)gl_FragColor.rgb=mix(c,mix(c*vec3(.2,.25,.43)+vec3(.002,.004,.01),c*vec3(1.12,.94,.68),gl),-uT);else gl_FragColor.rgb=mix(c,pow(c,vec3(.86))*vec3(1.12,1.16,1.22),uT*(1.-gl*.6));}`)};S.bus=new T.Mesh(G.bus,mb);S.bus.visible=S.bus.frustumCulled=false;g.add(S.bus);S.brad=inst(G.bus_rad,mb,4)}
    VI.o.g.add(g);faerbe(g);if(Rf)fahrer().catch(()=>{})}
  async function fahrer(){const p=new Mensch(B,R_.fahrer);await p.lade();for(const m of p.fuss)B.s.remove(m);if(aus)return p.frei();p.k.traverse(q=>{if(q.isMesh&&lite)q.castShadow=false});p.name='';p.laune=.35;await p.spiel('idle',{ein:0});const kn=p.kn;p.fing=Object.keys(kn).filter(k=>/Finger/.test(k)&&!/Finger0/.test(k)).map(k=>kn[k]);S.vg.add(p.o);S.p=p}
  // поза: k — вес «нога на земле» при остановке
  const GRIFF=V(.303,.358,-.182),ACHSE=V(0,.9397,-.3419),KOPF=V(0,.687,.448);
  function sitze(f,d){const p=S.p,k=p.kn,g=S.vg;p.schritt(d);g.updateMatrixWorld(true);const w=(x,y,z)=>g.localToWorld(V(x,y,z)),r=(x,y,z)=>V(x,y,z).transformDirection(g.matrixWorld),st=f.fuss=mix(f.fuss||0,f.v<.35?1:0,1-Math.exp(-d*5));
    const be=k.Bip01_Pelvis,ab=w(0,1.055,-.235);p.k.updateMatrixWorld(true);const q0=be.getWorldPosition(V()),dq=k.Bip01.parent.worldToLocal(ab.clone()).sub(k.Bip01.parent.worldToLocal(q0));k.Bip01.position.add(dq);k.Bip01.updateMatrixWorld(true);
    const X=r(1,0,0);drehe(k.Bip01_Spine,_q.setFromAxisAngle(X,.30));if(k.Bip01_Spine1)drehe(k.Bip01_Spine1,_q.setFromAxisAngle(X,.22));drehe(k.Bip01_Neck,_q.setFromAxisAngle(X,-.22));drehe(k.Bip01_Head,_q.setFromAxisAngle(X,-.22));
    for(const s of[1,-1]){const n=s>0?'L':'R',c=f.kurbel+(s>0?PI:0),py=.285+.17*Math.cos(c),pz=.17*Math.sin(c),fu=s>0?st:0,ne=.10+.22*Math.max(0,-Math.sin(c))*1;   // подошва на педали: носок чуть вниз на подъёме
      const zi=w(mix(s*.115,.30,fu),mix(py+.022+.105,.10,fu),mix(pz-.105,.10,fu));glied(k[`Bip01_${n}_Thigh`],k[`Bip01_${n}_Calf`],k[`Bip01_${n}_Foot`],zi,r(s*.16+(fu?.25:0),.2,1));richte(k[`Bip01_${n}_Foot`],k[`Bip01_${n}_Toe0`],r(s*.09,mix(-.42-ne,-.35,fu),1))}
    // руки: ладонь на ручке руля, руль поворачивается вместе с вилкой
    const qv=new T.Quaternion().setFromAxisAngle(ACHSE,f.lenk);for(const s of[1,-1]){const n=s>0?'L':'R',U=k[`Bip01_${n}_Forearm`],H=k[`Bip01_${n}_Hand`],hd=V(-s*.42,-.16,.9).normalize(),h=GRIFF.clone().setX(GRIFF.x*s).addScaledVector(hd,-.082).add(V(0,.030,0)).applyQuaternion(qv).add(KOPF),D=hd.applyQuaternion(qv).transformDirection(g.matrixWorld),A=V(s*.72,0,-.69).applyQuaternion(qv).transformDirection(g.matrixWorld);glied(k[`Bip01_${n}_UpperArm`],U,H,w(h.x,h.y,h.z),r(s*.5,-1,-.3));
      // ладонь вниз: половину поворота берёт предплечье
      const rolle=(b,a,t)=>{const u=k[`Bip01_${n}_Finger4`].getWorldPosition(V()).sub(k[`Bip01_${n}_Finger1`].getWorldPosition(V()));u.addScaledVector(a,-u.dot(a)).normalize();const z=A.clone().addScaledVector(a,-A.dot(a)).normalize(),e=Math.atan2(u.clone().cross(z).dot(a),u.dot(z));drehe(b,_q.setFromAxisAngle(a,e*t))};
      rolle(U,H.getWorldPosition(V()).sub(U.getWorldPosition(V())).normalize(),.55);richte(H,k[`Bip01_${n}_Finger2`],D);rolle(H,D,1)}
    for(const q of p.fing)q.rotateZ(q.name.length>13?.95:.62)}
  const cF=new T.Color,WEISS=new T.Color('#ffe9c4');
  function male(d,t){if(!S)return;const c=B.c.position,cw=VI.gier,fv=Math.atan(Math.tan(B.c.fov*PI/360)*B.c.aspect)+.12,L=[];
    for(const f of F)if(f.an&&f.art==='auto')L.push(f);for(const f of S.pk??=PK.map(([x,z,g,farbe,nr])=>({x,z,g,hx:x-Math.sin(g)*AUTO.m,hz:z-Math.cos(g)*AUTO.m,farbe:new T.Color(farbe),nr,pk:1,roll:x*7%6,lenk:.12,neig:0,nick:0,a:0,v:0})))L.push(f);
    // только то, что в кадре; ближним — подробный кузов
    const Z=[];for(const f of L){const dx=f.x-c.x,dz=f.z-c.z,l=f.l=hyp(dx,dz),w=Math.abs(wink(Math.atan2(-dx,-dz)-cw));if(l<100&&(l<6||w<fv+Math.atan(2.6/l)))Z.push(f)}Z.sort((a,b)=>a.l-b.l);let nn=0,nf=0,nr=0,ns=0,np=0,ng=0;const gp=S.gl.geometry.attributes.position,gc=S.gl.geometry.attributes.color,punkt=(x,y,z,r,g,b)=>{gp.setXYZ(ng,x,y,z);gc.setXYZ(ng++,r,g,b)};const tz=S.uT.value=wert(stunde()),hell=tz<0?1-tz*.7:1-tz*.7;let sch=0;
    for(const f of Z){const nah=nn<(lite?1:2)&&f.l<(lite?9:nn?10:16),M=nah?S.nah:S.fern,i=nah?nn++:nf++,s=Math.sin(f.g),e=Math.cos(f.g);if(nah&&f.l<9)sch=1;
      if(!f.pk){f.nick=mix(f.nick,cl(-f.a*.008,-.02,.028),1-Math.exp(-d*7));f.neig=mix(f.neig,cl((f.dg||0)*f.v*.011,-.035,.035),1-Math.exp(-d*5))}
      setz(mA,f.hx,0,f.hz,0,f.g,0);setz(mB,0,Math.sin(t*9+f.nr)*.0025*Math.min(1,f.v/3),.975,f.nick,0,f.neig);mB.premultiply(mA);M.setMatrixAt(i,mB);M.geometry.attributes.aF.setXYZ(i,f.farbe.r,f.farbe.g,f.farbe.b);const br=f.pk?0:f.a<-.45||f.v<.05?1.7:.62;M.geometry.attributes.aW.setXYZW(i,f.pk?0:1,br,f.pk?1:.16,f.nr);
      for(const[x,z,l]of[[.775,AUTO.rad,1],[-.775,AUTO.rad,1],[.775,0,0],[-.775,0,0]]){setz(mB,x,AUTO.r,z,x>0?f.roll:-f.roll,(x>0?0:PI)+(l?f.lenk:0),0);S.rad.setMatrixAt(nr++,mC.multiplyMatrices(mA,mB))}
      mB.compose(ps.set(f.x,.022,f.z),qu.setFromEuler(eu.set(0,f.g,0)),_a.set(3.35,1,6));S.sch.setMatrixAt(ns++,mB);
      if(!f.pk){const k=cl(1-f.l/85,0,1);setz(mB,f.hx+s*(3.2+4.1),.024,f.hz+e*(3.2+4.1),0,f.g,0);S.pool.setMatrixAt(np,mB);S.pool.setColorAt(np++,cF.copy(WEISS).multiplyScalar(.55*k*hell));
        // блеск фар: спереди белый, сзади красный
        const bl=((c.x-f.x)*s+(c.z-f.z)*e)/Math.max(f.l,1),k2=Math.exp(-((f.l*.0125)**2))*Math.min(1,hell+.15);for(const x of[.62,-.62]){const h=cl(bl*1.6-.1,0,1)*k2;punkt(f.hx+s*3.16+e*x,.70,f.hz+e*3.16-s*x,h,h*.9,h*.7);const r=cl(-bl*1.6-.1,0,1)*k2*(br>1?.75:.34);punkt(f.hx-s*.72+e*x,.93,f.hz-e*.72-s*x,r,r*.05,r*.03)}}}
    // автобус
    if(S.bus){const f=Bf,dx=f.x-c.x,dz=f.z-c.z,l=hyp(dx,dz),da=S.bus.visible=!!f.an&&l<104&&(l<9||Math.abs(wink(Math.atan2(-dx,-dz)-cw))<fv+Math.atan(6/l));S.brad.count=da?4:0;if(da){const s=Math.sin(f.g),e=Math.cos(f.g);f.nick=mix(f.nick,cl(-f.a*.004,-.008,.012),1-Math.exp(-d*5));f.neig=mix(f.neig,cl((f.dg||0)*f.v*.02,-.03,.03),1-Math.exp(-d*4));setz(mA,f.hx,0,f.hz,0,f.g,0);setz(mB,0,Math.sin(t*7)*.004,2.442,f.nick,0,f.neig);S.bus.matrixAutoUpdate=false;S.bus.matrix.multiplyMatrices(mA,mB);S.bus.matrixWorldNeedsUpdate=true;let i=0;
      for(const[x,z,l]of[[1.235,BUS.rad,1],[-1.235,BUS.rad,1],[1.235,0,0],[-1.235,0,0]]){setz(mB,x-(l?Math.sign(x)*.06:0),BUS.r,z,x>0?f.roll:-f.roll,(x>0?0:PI)+(l?f.lenk*.8:0),0);S.brad.setMatrixAt(i++,mC.multiplyMatrices(mA,mB))}S.brad.instanceMatrix.needsUpdate=true;
      mB.compose(ps.set(f.x,.024,f.z),qu.setFromEuler(eu.set(0,f.g,0)),_a.set(4.3,1,12.6));S.sch.setMatrixAt(ns++,mB);const k=cl(1-l/95,0,1);setz(mB,f.hx+s*11.4,.026,f.hz+e*11.4,0,f.g,0);S.pool.setMatrixAt(np,mB);S.pool.setColorAt(np++,cF.copy(WEISS).multiplyScalar(.5*k*hell));
      const nx=f.hx+s*7.45,nz=f.hz+e*7.45,hx=f.hx-s*3.2,hz=f.hz-e*3.2,bl=((c.x-nx)*s+(c.z-nz)*e)/Math.max(hyp(c.x-nx,c.z-nz),1),bh=-((c.x-hx)*s+(c.z-hz)*e)/Math.max(hyp(c.x-hx,c.z-hz),1),k2=Math.exp(-((l*.0125)**2))*Math.min(1,hell+.15),br=f.a<-.45||f.v<.05?.75:.34;for(const x of[1,-1]){const h=cl(bl*1.6-.1,0,1)*k2,r=cl(bh*1.6-.1,0,1)*k2*br;punkt(nx+e*x,.80,nz-s*x,h,h*.9,h*.7);punkt(hx+e*x*1.12,1.16,hz-s*x*1.12,r,r*.05,r*.03)}}}
    S.nah.castShadow=!!sch&&!lite;S.nah.count=nn;S.fern.count=nf;S.rad.count=nr;for(const M of[S.nah,S.fern,S.rad]){M.instanceMatrix.needsUpdate=true;const A=M.geometry.attributes;if(A.aF)A.aF.needsUpdate=A.aW.needsUpdate=true}
    // велосипед
    const f=Rf,v=S.vg;if(v){const dx=f.x-c.x,dz=f.z-c.z,l=hyp(dx,dz),da=f.an&&S.p&&l<95&&(l<4||Math.abs(wink(Math.atan2(-dx,-dz)-cw))<fv+Math.atan(1.6/l));v.visible=!!da;if(da){if(f.a>-.35&&f.v>.3)f.kurbel+=f.v*d/VELO.r/2.15;f.neig=mix(f.neig,cl(-(f.dg||0)*f.v/9.8,-.3,.3)+Math.sin(t*2.1)*.012*Math.min(1,f.v)-(f.fuss||0)*.07,1-Math.exp(-d*5));v.position.set(f.hx+Math.sin(f.g)*.46,0,f.hz+Math.cos(f.g)*.46);v.rotation.set(0,f.g,-f.neig);
        const M=S.velo.M;setz(M[0],0,0,0);M[1].compose(KOPF,_q.setFromAxisAngle(ACHSE,f.lenk),eins);setz(M[2],0,.345,-.46,f.roll,0,0);setz(mB,0,.345-.687,.62-.448,f.roll,0,0);M[3].multiplyMatrices(M[1],mB);setz(M[4],0,.285,0,f.kurbel,0,0);for(const s of[1,-1]){const w=f.kurbel+(s>0?PI:0);setz(M[s>0?5:6],s*.125,.285+.17*Math.cos(w),.17*Math.sin(w),0,0,0)}
        S.velo.castShadow=l<8&&!lite;S.p.k.traverse(q=>{if(q.isMesh&&q.sch0==null)q.sch0=q.castShadow;if(q.isMesh)q.castShadow=q.sch0&&l<8});if(l<60||n%3===0)sitze(f,l<60?d:d*3);
        const s=Math.sin(f.g),e=Math.cos(f.g);mB.compose(ps.set(f.x,.018,f.z),qu.setFromEuler(eu.set(0,f.g,0)),_a.set(.85,1,2.3));S.sch.setMatrixAt(ns++,mB);const k=cl(1-l/60,0,1);mB.compose(ps.set(f.x+s*3.9,.023,f.z+e*3.9),qu,_a.set(.5,1,.7));S.pool.setMatrixAt(np,mB);S.pool.setColorAt(np++,cF.copy(WEISS).multiplyScalar(.3*k*hell));const bl=((c.x-f.x)*s+(c.z-f.z)*e)/Math.max(l,1),h=cl(bl*1.6,0,1)*.6*k,r=cl(-bl*1.6,0,1)*.45*k;punkt(f.x+s*.72,.72,f.z+e*.72,h,h*.92,h*.75);punkt(f.x-s*.86,.68,f.z-e*.86,r,r*.05,r*.03)}}
    S.sch.count=ns;S.pool.count=np;S.sch.instanceMatrix.needsUpdate=S.pool.instanceMatrix.needsUpdate=true;if(S.pool.instanceColor)S.pool.instanceColor.needsUpdate=true;S.gl.geometry.setDrawRange(0,ng);S.gl.visible=ng>0;gp.needsUpdate=gc.needsUpdate=true;
    // точки-слова едут вместе
    for(const f of F)if(f.an){f.w.p.set(f.x,f.art==='auto'?1.1:f.art==='bus'?1.7:1.25,f.z);const b=f.w.b;if(b?.isConnected&&b.style.display!=='none'){const s=B.proj(f.w.p);b.style.transform=`translate(${s.x}px,${s.y}px)`}}}
  /* ── шаг ── */
  const tick=(d,t)=>{if(aus)return;if(!lebt())return stop();if(!VI.neu?.fertig)return;n++;d=Math.min(d,.05);const L=MENSCHEN();
    for(const f of F){if(!f.an){if(!S||(f===Rf&&!S.p)||(f===Bf&&!S.bus))continue;if((f.warte-=d)<=0&&!raus(f))f.warte=.35;continue}fahre(f,L,d);if((n+F.indexOf(f)*3)%12===0){const u=unsichtbar(f.x,f.z,f.g,f.M);f.weg=u?f.weg+d*12:0;if(f.weg>2.2&&(hyp(f.x-VI.p.x,f.z-VI.p.z)>104||nahAn(f.W,f.s,90)<0||(VI.strassezu&&f.v<.1)||(f.W.offen&&f.s+f.M.nase>f.W.L-f.M.ende-1.5&&f.weg>5)))hinein(f)}}
    leuteAcht(d);male(d,t)};
  const stop=()=>{if(aus)return;aus=1;B.tick=B.tick.filter(f=>f!==tick);for(const w of worte)if(!w.fest)w.p.set(1e4,0,1e4);if(S){VI.o.g.remove(S.g);S.p?.frei();S.g.traverse(q=>{if(q.isMesh||q.isPoints){q.geometry?.dispose();q.material?.map?.dispose?.();q.material?.dispose?.();q.dispose?.()}})}if(VI.verkehr===R_)VI.verkehr=null};
  // стоящие машины занимают место всегда, как скамейки
  if(!VI.parkt){VI.parkt=1;for(const[x,z,g]of PK){const s=Math.abs(Math.sin(g)),c=Math.abs(Math.cos(g));VI.hind.push([x,z,0,.95*c+2.05*s,.95*s+2.05*c])}}
  const R_=VI.verkehr={stop,alle:F,fahrer:(da=>FAHRER.find(i=>!da.has(i))||FAHRER[0])(new Set(B.leute.map(p=>p.id))),sperre,darf,steht:(x,z,r)=>F.some(f=>f.an&&f.v<.05&&drin(f,x,z,r)),gefahr,voll,fahrbahn,bahn:W,get bau(){return S},
    // рельсы: сколько метров до ближайшей машины перед трамваем; свободен ли кусок и перекрёсток у моста
    vorTram:x=>{let l=99;for(const f of F)if(f.an)for(const k of f.M.kr){const a=f.x+Math.sin(f.g)*k,b=f.z+Math.cos(f.g)*k;if(Math.abs(b+34.35)<1.4+f.M.kb&&a+f.M.kb>x-.5)l=Math.min(l,a-f.M.kb-x)}return l},
    aufGleis:(a,b)=>!!(halter[1]&&!halter[1].tor?.ost)||F.some(f=>f.an&&Math.abs(f.z+34.35)<2.4&&f.x>a-f.M.l-.2&&f.x<b+f.M.l+.2),
    // касание машины: какое слово
    unter:(x,y)=>{const c=B.c,q=V(x/innerWidth*2-1,1-y/innerHeight*2,.5).unproject(c).sub(c.position).normalize();let b=null;for(const f of[...F.filter(f=>f.an),...(S?.pk||[])]){const M=f.M||AUTO,h=M===AUTO?1.5:M===BUS?2.9:1.75;for(let l=1;l<30;l+=.25){const X=c.position.x+q.x*l,Y=c.position.y+q.y*l,Z=c.position.z+q.z*l;if(Y<.05)break;if(Y<h&&drin({...f,M},X,Z,.02)){if(!b||l<b[0])b=[l,f];break}}}return b?b[1].w||worte.find(w=>w.fest&&w.n==='parkauto'&&hyp(w.p.x-b[1].x,w.p.z-b[1].z)<.5):null}};
  baue().catch(e=>console.warn('verkehr',e));B.tick.push(tick);return R_}
