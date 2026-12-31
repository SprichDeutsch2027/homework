// Сцена «Живой город»: фотолокация с глубиной + настоящие 3D-люди с тенями. Без сторонних зависимостей, кроме drei.js (three.js + GLTFLoader).
import * as T from './drei.js';
import{dunkel,maske}from'./v/zeit.js?v=31';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),cl=(v,a,b)=>v<a?a:v>b?b:v,mix=(a,b,k)=>a+(b-a)*k,ease=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
// слабое устройство: телефон, мало памяти или в прошлый раз картинка не успевала (st_kraft, две недели); проверка: ?leicht=1 / ?leicht=0
const schwach=()=>{try{const q=new URLSearchParams(location.search).get('leicht');if(q!==null)return q==='1';return Date.now()-(+localStorage.getItem('st_kraft')||0)<12096e5}catch(e){return false}};
export const klein=()=>matchMedia('(max-width:760px),(max-height:500px)').matches||(navigator.deviceMemory||8)<(matchMedia('(pointer:coarse)').matches?5:4)||schwach();
const Z=u=>window.SDX?SDX(u):u,ersatz=u=>window.SDX?.roh?SDX.roh(u):'',hol=async u=>{try{const r=await fetch(Z(u));if(r.ok)return r;throw 0}catch(e){const v=ersatz(u);if(!v)throw e;return fetch(v)}};
const img=src=>new Promise((ok,no)=>{const i=new Image;let n=0;i.crossOrigin='anonymous';i.onload=()=>ok(i);i.onerror=e=>{const v=ersatz(src);if(!n++&&v)i.src=v;else no(e)};i.src=Z(src)});
const d0=o=>o.d,KL=new Set('f_akte f_arbeit f_bitte f_handy f_idle f_ja f_listen f_nein f_schulter f_sitz f_talk1 f_talk2 f_talk3 f_tasche f_tisch f_trink f_walk f_wink f_zeigr m_akte m_arbeit m_bitte m_denk m_handy m_idle m_idle2 m_ja m_listen m_nein m_schulter m_sitz m_talk1 m_talk2 m_talk3 m_tasche m_tisch m_trink m_walk m_wink m_zeigl m_zeigr'.split(' '));
// живая вода: рябь в перспективе — вдали мельче и медленнее, вблизи крупнее; блики бегут по гребням
const WASSER=`float waK=texture2D(uWa,vMapUv).r;vec2 waU=vMapUv;float waG=0.;
 if(waK>.01){float h=max(.012,(1.-vMapUv.y)-uWh);float Z=1./h,X=(vMapUv.x-.5)/h;float a=sin(Z*3.1+uT*1.25+X*.9),b=sin(X*4.3-Z*1.7+uT*.95),c=sin(Z*7.7-X*2.6-uT*2.1);waG=(a*.5+b*.3+c*.35);waU+=waK*min(h*.042,.010)*vec2(b*.8+c*.35,a*.55+c*.4);}
 vec4 sampledDiffuseColor=texture2D(map,waU);diffuseColor*=sampledDiffuseColor;diffuseColor.rgb*=1.+waK*waG*.11;diffuseColor.rgb+=waK*pow(max(0.,waG),6.)*.05*sampledDiffuseColor.rgb;`;
export class Buehne{
  constructor(cv,{base='stadt/',lite=klein()}={}){
    this.cv=cv;this.base=base;this.lite=lite;this.t=0;this.leute=[];this.tick=[];
    const r=this.r=new T.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'});
    r.setPixelRatio(Math.min(devicePixelRatio||1,lite?1.6:2));r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.toneMapping=T.NoToneMapping;
    this.s=new T.Scene;this.c=new T.PerspectiveCamera(48,1,.1,200);
    this.sun=new T.DirectionalLight(0xffffff,2);this.sun.castShadow=true;const S=this.sun.shadow;S.mapSize.set(lite?1024:2048,lite?1024:2048);S.radius=5;S.bias=-.0004;S.normalBias=.02;
    Object.assign(S.camera,{left:-4.5,right:4.5,top:4.5,bottom:-4.5,near:.5,far:24});this.s.add(this.sun,this.sun.target);
    this.fill=new T.DirectionalLight(0xffffff,.35);this.s.add(this.fill,this.fill.target);
    this.pm=new T.PMREMGenerator(r);this.cam={p:V(0,1.6,0),b:V(0,1.45,-4),z:1};this.schau=0;this.neig=0;this.atem=1;
    this.gl=new T.GLTFLoader;this.gl.setMeshoptDecoder(T.MeshoptDecoder);this.clips={};this.gross();addEventListener('resize',()=>this.gross());if(window.ResizeObserver)new ResizeObserver(()=>this.gross()).observe(this.cv);   // стили могли прийти позже движка: размер берём заново
    this.lahm=0;this.last=performance.now();
    this.loop=()=>{if(this.aus)return;requestAnimationFrame(this.loop);const n=performance.now(),e=(n-this.last)/1000,d=Math.min(.05,e);this.last=n;this.takt(e);if(!document.hidden){for(let i=1;i<(this.schnell||1);i++)this.schritt(.05,1);this.schritt(d)}};
  }
  los(){this.last=performance.now();this.loop()}
  // не успевает (меньше 37 кадров четыре секунды подряд) → ступень вниз: чёткость → тени мельче → чёткость ещё ниже → тени выкл. Загрузку места и свёрнутую вкладку не считаем
  takt(e){if(e>1.5||document.hidden||this.schnell>1){this.lahm=0;return}if(this.takto!==this.ort){this.takto=this.ort;this.ruhe=3}if((this.ruhe=(this.ruhe||0)-e)>0)return;this.mw=(this.mw||.016)*.94+Math.min(e,.4)*.06;if(this.mw<.027){this.lahm=0;return}if((this.lahm+=e)<4)return;this.lahm=0;this.mw=.016;this.runter()}
  runter(){const q=this.r.getPixelRatio(),S=this.sun.shadow,z=k=>{this.r.setPixelRatio(k);this.gw=0;this.gross()};if(q<=.6&&!this.sun.castShadow)return;this.stufe=(this.stufe||0)+1;if(q>1)z(Math.max(1,q*.78));else if(S.mapSize.x>1024){S.mapSize.set(1024,1024);S.map?.dispose();S.map=null}else{if(q>.8)z(.75);else if(this.sun.castShadow)this.sun.castShadow=false;else if(q>.6)z(.6);else return;try{localStorage.setItem('st_kraft',Date.now())}catch(e){}}}
  gross(){const w=this.cv.clientWidth||innerWidth,h=this.cv.clientHeight||innerHeight;if(w===this.gw&&h===this.gh)return;this.gw=w;this.gh=h;this.r.setSize(w,h,false);this.c.aspect=w/h;this.sicht()}
  sicht(){const o=this.ort;if(!o)return;if(o.frei){const a=this.c.aspect,g=a<.8?66:a<1.2?60:54;this.c.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(T.MathUtils.degToRad(g)/2)/this.cam.z));this.rand=0;this.schau=0;this.c.updateProjectionMatrix();return}const f=T.MathUtils.degToRad(o.d.fov),h=2*Math.tan(f/2),w=h*o.d.asp,a=this.c.aspect;   // кадр не шире фотографии
    const sv=this.versatz||0;let k=Math.min(h*.96/(1+Math.abs(sv)),w*.97/a);this.c.fov=T.MathUtils.radToDeg(2*Math.atan(k/this.cam.z/2));this.c.updateProjectionMatrix();const M=this.c.projectionMatrix,vs=(o.d.hor-.5)/o.f;M.elements[9]=M.elements[5]*vs-sv;this.c.projectionMatrixInverse.copy(M).invert();this.rand=Math.max(0,w*.49/(k*a/2/this.cam.z)-1);this.schau=cl(this.schau||0,-this.rand,this.rand)}
  // сдвиг кадра, чтобы голова стояла на нужной высоте над панелью (oben — доля полувысоты)
  rahmen(kopf,z,oben){const o=this.ort;if(o.frei)return;const h=2*Math.tan(T.MathUtils.degToRad(o.d.fov)/2),w=h*o.d.asp,a=(kopf-o.d.H)/Math.abs(z)-(o.d.hor-.5)/o.f,k0=h*.96,kw=w*.97/this.c.aspect,A=a/(k0/2);let sv=oben>=A?(oben-A)/(1+A):(oben-A)/(1-Math.min(A,.8));if(k0/(1+Math.abs(sv))>kw)sv=oben-a/(kw/2);this.versatz=cl(sv,-.34,.34);this.sicht()}
  // ── локация
  async lade(id){
    this.orte??={};if(this.orte[id])return this.orte[id];
    const b=this.base+'o/'+id,[d,foto,tief]=await Promise.all([hol(b+'.json').then(r=>r.json()),img(b+(this.lite?'_m':'')+'.webp'),img(b+'.png')]);
    const c=document.createElement('canvas');c.width=tief.width;c.height=tief.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(tief,0,0);const px=x.getImageData(0,0,c.width,c.height).data;
    const W=c.width,H=c.height,f=.5/Math.tan(T.MathUtils.degToRad(d.fov/2)),Z=new Float32Array(W*H);for(let i=0;i<Z.length;i++)Z[i]=1/(d.lo+(d.hi-d.lo)*(px[i*4]*256+px[i*4+1])/65535);
    const o={id,d,f,W,H,Z};
    o.z=(u,v)=>Z[cl(Math.round(v*(H-1)),0,H-1)*W+cl(Math.round(u*(W-1)),0,W-1)];
    o.punkt=(u,v,z=o.z(u,v))=>V((u-.5)*d.asp/f*z,d.H+(d.hor-v)/f*z,-z);           // точка фото → мир
    o.bild=p=>({u:.5+p.x/-p.z*f/d.asp,v:d.hor-(p.y-d.H)/-p.z*f});                     // мир → точка фото (камера в начале)
    o.boden=p=>{const q=o.bild(V(p.x,0,p.z));if(q.u<.02||q.u>.98||q.v>.995)return q.v>.995&&Math.abs(q.u-.5)<.45;return o.z(q.u,q.v)>-p.z*.9};
    const nx=this.lite?200:320,ny=Math.round(nx*9/16),g=new T.PlaneGeometry(1,1,nx,ny),P=g.attributes.position,uv=g.attributes.uv;
    for(let i=0;i<P.count;i++){const u=uv.getX(i),v=1-uv.getY(i),p=o.punkt(u,v);P.setXYZ(i,p.x,p.y,p.z)}g.computeBoundingSphere();
    if(d.maske)o.mk=await img(this.base+'o/'+d.maske+'.png');const t=new T.Texture(foto);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.needsUpdate=true;
    o.g=new T.Group;o.m=new T.Mesh(g,new T.MeshBasicMaterial({map:t,side:T.DoubleSide}));o.m.frustumCulled=false;this.leuchten(o);if(d.maske)await this.fenster(o);
    const gs=new T.BufferGeometry;gs.setAttribute('position',g.attributes.position);{const I=g.index.array,n=[];for(let i=0;i<I.length;i+=3)if(P.getZ(I[i])>-14)n.push(I[i],I[i+1],I[i+2]);gs.setIndex(n)}o.sch=new T.Mesh(gs,new T.ShadowMaterial({color:new T.Color(d.schatten||'#0b0d14'),opacity:d.dunkel??.5,side:T.DoubleSide}));o.sch.receiveShadow=true;o.sch.renderOrder=1;o.sch.frustumCulled=false;o.sch.material.depthWrite=false;
    o.g.add(o.m,o.sch);
    // свет: фото вокруг (зеркально) → мягкое освещение людей теми же цветами
    const e=document.createElement('canvas');e.width=512;e.height=256;const y=e.getContext('2d');y.filter='blur(3px)';for(const[a,s]of[[0,1],[256,-1]]){y.save();y.translate(a+(s<0?256:0),0);y.scale(s,1);y.drawImage(foto,0,0,256,256);y.restore()}
    const px2=y.getImageData(0,0,512,256).data;let L=0,R=0,G=0,B=0,n=0;for(let i=0;i<px2.length;i+=64){const a=Math.pow(px2[i]/255,2.2),b=Math.pow(px2[i+1]/255,2.2),c=Math.pow(px2[i+2]/255,2.2);R+=a;G+=b;B+=c;L+=a*.21+b*.72+c*.07;n++}o.L=L/n;o.ton=new T.Color(R/n,G/n,B/n);
    const et=new T.CanvasTexture(e);et.colorSpace=T.SRGBColorSpace;et.mapping=T.EquirectangularReflectionMapping;o.env=this.pm.fromEquirectangular(et).texture;et.dispose();
    return this.orte[id]=o}
  /* предмет светится по своему контуру: o/umriss/<место>.png — номер предмета в каждой точке снимка (tools/stadt/umriss.py). li: до трёх предметов сразу {id, s — сила, z — куда тянется, c — цвет} */
  leuchten(o){const leer_=new T.DataTexture(new Uint8Array([0]),1,1,T.RedFormat);leer_.needsUpdate=true;const u={uIx:{value:leer_},uGr:{value:new T.Vector2(1,1)},uI:{value:[0,0,0]},uS:{value:[0,0,0]},uC:{value:[1,1,1].map(()=>new T.Color('#ffe9c0'))},uWa:{value:leer_},uT:{value:0},uWh:{value:o.d.hor},uNm:{value:leer_},uNv:{value:new T.Vector2(0,0)}};o.nacht=async()=>{const n=dunkel();if(!n){u.uNv.value.x=0;return 0}o.nm??=await maske(this.base,o.id);if(!o.nm)return 0;u.uNm.value=o.nm[0];u.uNv.value.set(n,o.nm[1]);return n*(o.nm[1]?.62:.22)};if(o.d.wasser)img(this.base+'o/'+o.id+'_w.png').then(im=>{const t=new T.Texture(im);t.minFilter=t.magFilter=T.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;u.uWa.value=t}).catch(()=>{});o.li=[0,1,2].map(i=>({id:0,s:0,z:0}));o.leuchte=(k,id,z,c)=>{const l=o.li[k];if(id&&id!==l.id){if(l.s>.04&&k!==0){l.z=0;return}l.id=id;l.s=k?0:l.s*.3}l.z=id?z:0;if(c)u.uC.value[k].set(c)};
    o.licht=d=>{u.uT.value+=d;for(let k=0;k<3;k++){const l=o.li[k];l.s+=(l.z-l.s)*(1-Math.exp(-d*(l.z>l.s?7:4.5)));if(l.s<.004&&!l.z)l.s=0;u.uS.value[k]=l.s;u.uI.value[k]=l.id}};
    o.umriss=()=>o.um_??=Promise.all([this.umL??=hol(this.base+'o/umriss/i.json?v=31').then(r=>r.json()),img(this.base+'o/umriss/'+o.id+'.png')]).then(([J,im])=>{const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0);const p=x.getImageData(0,0,c.width,c.height).data,D=new Uint8Array(c.width*c.height);for(let i=0;i<D.length;i++)D[i]=p[i*4];const t=new T.DataTexture(D,c.width,c.height,T.RedFormat);t.unpackAlignment=1;t.minFilter=t.magFilter=T.NearestFilter;t.needsUpdate=true;u.uIx.value=t;u.uGr.value.set(c.width,c.height);const L=J[o.id]||[];const K={};for(let y=0;y<c.height;y+=2)for(let i=0;i<c.width;i+=2){const n=D[y*c.width+i];if(n){const q=K[n]??=[i,i,y];if(i<q[0])q[0]=i;if(i>q[1])q[1]=i}}return{D,K,W:c.width,H:c.height,nr:(a,b)=>L.findIndex(q=>Math.abs(q[0]-a)<.0015&&Math.abs(q[1]-b)<.0015)+1}}).catch(()=>null);
    o.m.material.onBeforeCompile=sh=>{Object.assign(sh.uniforms,u);sh.fragmentShader=(o.d.wasser?'uniform sampler2D uWa;uniform float uT;uniform float uWh;\n':'')+'uniform sampler2D uNm;uniform vec2 uNv;uniform sampler2D uIx;uniform vec2 uGr;uniform float uI[3];uniform float uS[3];uniform vec3 uC[3];\n'+sh.fragmentShader.replace('#include <map_fragment>',`${o.d.wasser?WASSER:'#include <map_fragment>'}
      if(uNv.x>0.){vec3 c=diffuseColor.rgb;float w=smoothstep(.1,.32,c.r-c.b*1.2)*smoothstep(.2,.48,c.r),m=smoothstep(.3,.7,texture2D(uNm,vMapUv).r)*(1.-uNv.y);
        vec3 aus=c*vec3(.2,.25,.43)+vec3(.002,.004,.01)+c*w*1.15,fe=c*vec3(.03,.045,.1)+vec3(.003,.0045,.011),in_=c*vec3(.86,.72,.56);
        diffuseColor.rgb=mix(c,mix(mix(in_,fe,m),aus,uNv.y),uNv.x);}
      {vec2 q=vec2(vMapUv.x,1.-vMapUv.y);for(int k=0;k<3;k++){if(uS[k]>.003){float m=0.,h=0.;for(int j=0;j<10;j++){float w=float(j)*.62832;vec2 e=vec2(cos(w),sin(w))/uGr;m+=step(abs(texture2D(uIx,q+e*1.3).r*255.-uI[k]),.5);h+=step(abs(texture2D(uIx,q+e*4.5).r*255.-uI[k]),.5)+step(abs(texture2D(uIx,q+e*9.).r*255.-uI[k]),.5);}m*=.1;h*=.05;
      float r=m*(1.-m)*4.;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.55+uC[k]*.06,m*uS[k]);diffuseColor.rgb+=uC[k]*(r*.95+h*(1.-m)*.5)*uS[k];}}}`)}}
  // какой предмет под курсором: луч из камеры → точка снимка → номер
  unter(o,x,y,U){const q=V(x/innerWidth*2-1,1-y/innerHeight*2,.5).unproject(this.c).sub(this.c.position).normalize();if(q.z>-.01)return 0;let z=4,b=null;for(let i=0;i<6;i++){const p=this.c.position.clone().addScaledVector(q,(z+this.c.position.z)/-q.z);b=o.bild(p);if(b.u<0||b.u>1||b.v<0||b.v>1)return 0;z=o.z(b.u,b.v)}const X=Math.round(b.u*(U.W-1)),Y=Math.round(b.v*(U.H-1));for(const[r,n]of[[0,1],[5,8],[10,8]])for(let i=0;i<n;i++){const a=i/n*6.283,k=U.D[cl(Math.round(Y+Math.sin(a)*r),0,U.H-1)*U.W+cl(Math.round(X+Math.cos(a)*r),0,U.W-1)];if(k)return k}return 0}
  async fenster(o){const a=new T.Texture(o.mk);a.needsUpdate=true;Object.assign(o.m.material,{alphaMap:a,transparent:false});const vor=o.m.material.onBeforeCompile;o.m.material.onBeforeCompile=sh=>{vor?.(sh);sh.fragmentShader=sh.fragmentShader.replace('#include <alphamap_fragment>','if(texture2D(alphaMap,vAlphaMapUv).g>.5)discard;')};
    const S=o.d.band||['fluss',4.6];const im=await img(this.base+'o/'+S[0]+(this.lite?'_m':'')+'.webp'),t=new T.Texture(im);t.colorSpace=T.SRGBColorSpace;t.wrapS=T.MirroredRepeatWrapping;t.needsUpdate=true;o.tempo=1;o.str=[-1,1].map(q=>{const u=t.clone();u.needsUpdate=true;u.repeat.set(4,1);const m=new T.Mesh(new T.PlaneGeometry(4*26,14.6),new T.MeshBasicMaterial({map:u,color:'#f4f6fa'}));m.rotation.y=-q*Math.PI/2;m.position.set(q*9.5,S[1],-30);m.u=u;m.q=q;o.g.add(m);return m});
    o.tick=(d,tm)=>{for(const m of o.str)m.u.offset.x+=m.q*-1*d*o.tempo*9/26;this.ruck=o.tempo}}
  // салют над мостом: залпы искр далеко в небе, за людьми
  feuerwerk(an=1){if(this.fw){this.s.remove(this.fw);this.fw.geometry.dispose();this.fw.material.dispose();this.fw=null}if(!an)return;const K=7,N=this.lite?70:130,p=new Float32Array(K*N*3),f=new Float32Array(K*N*3),v=new Float32Array(K*N*3),S=[],g=new T.BufferGeometry;g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('color',new T.BufferAttribute(f,3));
    const c=document.createElement('canvas');c.width=c.height=32;const x=c.getContext('2d'),r=x.createRadialGradient(16,16,0,16,16,15);r.addColorStop(0,'#fff');r.addColorStop(.35,'rgba(255,255,255,.7)');r.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=r;x.fillRect(0,0,32,32);
    const m=this.fw=new T.Points(g,new T.PointsMaterial({map:new T.CanvasTexture(c),size:.42,transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexColors:true}));m.frustumCulled=false;const FB=[[1,.78,.35],[1,.35,.3],[.55,.8,1],[.7,1,.6],[1,.6,.95],[1,1,1]];
    const los=k=>{const b=FB[Math.random()*FB.length|0],b2=Math.random()<.4?FB[Math.random()*FB.length|0]:b;S[k]={t:0,l:2.1+Math.random()*.9,x:(Math.random()-.5)*26,y:7.5+Math.random()*5.5,z:-27-Math.random()*5,b,b2};const w=2.6+Math.random()*2.2;for(let i=0;i<N;i++){const a=Math.random()*6.283,u=Math.random()*2-1,q=Math.sqrt(1-u*u),e=w*(i%5?1:.55),j=(k*N+i)*3;v[j]=Math.cos(a)*q*e;v[j+1]=u*e;v[j+2]=Math.sin(a)*q*e*.4}};
    for(let k=0;k<K;k++){los(k);S[k].t=-k*.55}
    m.tick=d=>{for(let k=0;k<K;k++){const s=S[k];s.t+=d;if(s.t>s.l){los(k);S[k].t=-Math.random()*1.3}const o=S[k],t=Math.max(0,o.t),h=o.t<0?0:Math.pow(1-t/o.l,1.4),e=(1-Math.exp(-2.1*t))/1.05;for(let i=0;i<N;i++){const j=(k*N+i)*3,b=i%3?o.b:o.b2,fl=h*(t>o.l*.55?.45+Math.random()*.75:1);p[j]=o.x+v[j]*e;p[j+1]=o.y+v[j+1]*e-.42*t*t;p[j+2]=o.z+v[j+2]*e;f[j]=b[0]*fl;f[j+1]=b[1]*fl;f[j+2]=b[2]*fl}}g.attributes.position.needsUpdate=g.attributes.color.needsUpdate=true};this.s.add(m)}
  schnee(n=500){const g=new T.BufferGeometry,p=new Float32Array(n*3);for(let i=0;i<n;i++)p.set([(Math.random()-.5)*16,Math.random()*7,-1-Math.random()*15],i*3);g.setAttribute('position',new T.BufferAttribute(p,3));const c=document.createElement('canvas');c.width=c.height=32;const x=c.getContext('2d'),r=x.createRadialGradient(16,16,0,16,16,15);r.addColorStop(0,'rgba(255,255,255,.95)');r.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=r;x.fillRect(0,0,32,32);
    const m=new T.Points(g,new T.PointsMaterial({map:new T.CanvasTexture(c),size:.055,transparent:true,depthWrite:false,opacity:.85}));m.frustumCulled=false;m.tick=(d,t)=>{for(let i=0;i<n;i++){let y=p[i*3+1]-d*(.55+(i%7)*.07);if(y<0)y+=7;p[i*3+1]=y;p[i*3]+=Math.sin(t*.7+i)*d*.12}g.attributes.position.needsUpdate=true};return m}
  async zeig(id){const o=await this.lade(id);if(this.ort){this.ort.aus?.();this.s.remove(this.ort.g)}this.ort=o;this.beiOrt?.(id);this.schau=0;o.zuletzt=++this.nr||(this.nr=1);
    {const L=Object.values(this.orte).filter(x=>x!==o&&x.zuletzt&&x.id!=='gasse').sort((a,b)=>a.zuletzt-b.zuletzt);while(L.length>(this.lite?3:6)){const x=L.shift();x.m.geometry.dispose();x.m.material.map.dispose();x.m.material.dispose();x.sch.geometry.dispose();x.sch.material.dispose();x.env.dispose();for(const m of x.str||[]){m.geometry.dispose();m.material.map.dispose();m.material.dispose()}delete this.orte[x.id]}}this.s.add(o.g);this.ruck=0;this.feuerwerk(0);if(this.sn)this.s.remove(this.sn);this.sn=null;if(d0(o).schnee){this.sn=this.schnee(this.lite?260:600);this.s.add(this.sn)}this.s.environment=o.env;const d=o.d;
    const ziel=1.12*(d.hell??cl(.30/Math.sqrt(o.L+.02)*o.L*3.2,.18,.62));                    // яркость людей под фото
    this.s.environmentIntensity=d.env??cl(ziel/(o.L+.03),.8,2.6);this.sun.color.set(d.sonne?.[3]||'#fff4e6');this.sun.intensity=d.sonne?.[4]??cl(ziel*3,.5,2);this.sd=V(...(d.sonne?.slice(0,3)||[-2.5,6,2.5]));this.fill.color.copy(o.ton).multiplyScalar(1/Math.max(o.ton.r,o.ton.g,o.ton.b));this.fill.intensity=d.fill??ziel*.9;{const e0=this.s.environmentIntensity,s0=this.sun.intensity,f0=this.fill.intensity;o.nacht().then(k=>{if(this.ort!==o||!k)return;this.s.environmentIntensity=e0*(1-k);this.sun.intensity=s0*(1-k*.9);this.fill.intensity=f0*(1-k);if(o.nm[1])this.sun.color.lerp(new T.Color('#9fb2f0'),k)})}
    this.kamera({p:[0,d.H,0],b:[0,d.H,-6],z:1},0);this.ptr=null;this.sicht();return o}
  // ── камера: плавно к точке p, взгляд в b, приближение z
  // крупный план говорящего: лицо видно в деталях; уходит само, когда человек идёт или появляются предметы
  portraet(p,oben=.7,zo=1.7){const o=this.ort;if(!o||o.frei||!p.kopf)return;const k=p.kopf.getWorldPosition(V()),H=o.d.H,Z=Math.abs(k.z);if(k.z>-.9||Z>4.6||p.weg)return;const f=2*Math.tan(T.MathUtils.degToRad(o.d.fov)/2),w=f*o.d.asp,sv=this.versatz||0,a=this.c.aspect,kh=Math.min(f*.96/(1+Math.abs(sv)),w*.97/a);zo=cl(zo*Z/2.15,1.2,2.1);const my=2*zo/kh,mx=my/a,vs=(o.d.hor-.5)/o.f,ax=k.x/Z,x0=ax*mx/zo;
    let py=(k.y+.2-H)/Z-vs-(oben-sv)/my,px=ax-(a<.8?.1:cl(x0*.6,-.5,.5))/mx;const y0=-f*.485+(1+sv)/my,y1=f*.485-(1-sv)/my,xr=Math.max(0,w*.485-1/mx);py=y0>y1?(y0+y1)/2:cl(py,y0,y1);px=cl(px,-xr,xr);this.ptr=p;return this.kamera_({p:[0,H,0],b:[px*6,H+py*6,-6],z:zo},1.15)}
  weit(d=.8){if(!this.ptr)return;this.ptr=null;const H=this.ort.d.H;return this.kamera_({p:[0,H,0],b:[0,H,-6],z:1},d)}
  kamera(o,dauer){if(this.ptr){this.ptr=null;const H=this.ort.d.H;o={p:[0,H,0],b:[0,H,-6],z:1,...o}}return this.kamera_(o,dauer)}
  kamera_({p,b,z},dauer=1.6){const n={p:p?V(...p):this.cam.p.clone(),b:b?V(...b):this.cam.b.clone(),z:z??this.cam.z};if(!dauer){this.cam=n;this.kf=null;this.sicht();return Promise.resolve()}
    return new Promise(ok=>this.kf={a:{p:this.cam.p.clone(),b:this.cam.b.clone(),z:this.cam.z},n,t:0,d:dauer,ok})}
  schritt(d,nur){this.t+=d;
    if(this.kf){const k=this.kf;k.t+=d;const e=ease(cl(k.t/k.d,0,1));this.cam.p.lerpVectors(k.a.p,k.n.p,e);this.cam.b.lerpVectors(k.a.b,k.n.b,e);this.cam.z=mix(k.a.z,k.n.z,e);this.sicht();if(k.t>=k.d){this.kf=null;k.ok()}}
    for(const p of this.leute)p.schritt(d);for(const f of this.tick)f(d,this.t);this.ort?.tick?.(d,this.t);this.ort?.licht?.(d);this.sn?.tick(d,this.t);this.fw?.tick(d);
    const c=this.c,t=this.t,a=this.atem,rk=this.ruck||0;c.position.copy(this.cam.p).add(V(Math.sin(t*.37)*.018*a+Math.sin(t*2.1)*.006*rk,Math.sin(t*.53)*.012*a+(Math.sin(t*13)*.0022+Math.sin(t*3.3)*.005)*rk+(this.schritte||0)*Math.abs(Math.sin(t*5.6))*.022,0));c.lookAt(this.cam.b);if(this.ptr)this.schau*=Math.exp(-d*4);this.schau=cl(this.schau,-(this.rand||0),this.rand||0);c.projectionMatrix.elements[8]=this.schau;c.projectionMatrixInverse.copy(c.projectionMatrix).invert();c.updateMatrixWorld();
    const f=this.fokus||V(0,0,-4);this.sun.target.position.copy(f);this.sun.position.copy(f).add(this.sd||V(-2,6,2));this.fill.position.copy(c.position).add(V(.6,.8,0));this.fill.target.position.copy(f).setY(1.4);
    if(!nur)this.r.render(this.s,c)}
  proj(p){const q=p.clone().project(this.c);return{x:(q.x+1)/2*this.cv.clientWidth,y:(1-q.y)/2*this.cv.clientHeight,v:q.z<1}}
  async clip(n){if(this.clips[n])return this.clips[n];if(!KL.has(n))n=n.replace(/_.*/,'_idle');if(this.clips[n])return this.clips[n];const u=await hol(this.base+'b/'+n+'.bin').then(r=>r.arrayBuffer()),hl=new DataView(u).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(u,4,hl))),q=new Int16Array(u,4+hl),N=h.n,B=h.b.length,z=[...Array(N+1)].map((_,i)=>i*h.d/N),tr=[];
    h.b.forEach((b,k)=>{const v=new Float32Array((N+1)*4);for(let i=0;i<=N;i++)for(let j=0;j<4;j++)v[i*4+j]=q[((i%N)*B+k)*4+j]/32767;tr.push(new T.QuaternionKeyframeTrack(('Bip01 '+b).trim().replace(/ /g,'_')+'.quaternion',z,v))});
    const p=new Float32Array((N+1)*3);for(let i=0;i<=N;i++)p.set(h.p[i%N],i*3);tr.push(new T.VectorKeyframeTrack('Bip01.position',z,p));const c=new T.AnimationClip(n,h.d,tr);c.v=h.v||0;return this.clips[n]=c}
  async mensch(id,sex){const p=new Mensch(this,id,sex);await p.lade();this.leute.push(p);this.s.add(p.o);return p}
  weg(p){this.leute=this.leute.filter(x=>x!==p);this.s.remove(p.o)}
}
// ── человек
const VI={a:'10_aa',ä:'11_E',e:'11_E',i:'12_I',o:'13_O',ö:'13_O',u:'14_U',ü:'14_U',y:'12_I',p:'01_PP',b:'01_PP',m:'01_PP',f:'02_FF',v:'02_FF',w:'02_FF',t:'04_DD',d:'04_DD',l:'08_nn',n:'08_nn',k:'05_KK',g:'05_KK',c:'06_CH',j:'12_I',s:'07_SS',z:'07_SS',ß:'07_SS',x:'07_SS',r:'09_RR',h:'11_E',q:'05_KK'};
// лицо: сколько каждый звук открывает рот и как сильно виден на губах
const ST={'10_aa':.82,'11_E':.7,'12_I':.62,'13_O':.85,'14_U':.9,'01_PP':1,'02_FF':.9,'04_DD':.42,'08_nn':.4,'05_KK':.38,'06_CH':.8,'07_SS':.55,'09_RR':.45},KI={'10_aa':.26,'11_E':.13,'13_O':.12,'12_I':.05,'05_KK':.05,'14_U':.04},RU={'13_O':1,'14_U':1,'06_CH':.6};
const NEIN=/^(nicht|kein\w*|nie|niemand|leider|schade|falsch|not|no|never|nothing|sorry|wrong|\w+n't|\w+n’t)$/i;
// живая кожа: мелкий рельеф из самой фотографии лица, влажный глаз с бликом, губы с лёгким блеском
function haut(m){m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
 vec2 gA=(vMapUv-vec2(.2635,.932))/.056;float gR=length(gA);float gAug=1.-smoothstep(.92,1.,gR);
 vec2 gL=(vMapUv-vec2(.5,.404))/vec2(.052,.017);float gLip=(1.-smoothstep(.55,1.1,length(gL)))*(1.-gAug);
 float gKopf=step(vMapUv.y,.7)*(1.-gAug);float gHell=dot(diffuseColor.rgb,vec3(.3,.59,.11));
 roughnessFactor=mix(roughnessFactor,.36,gLip*.75);roughnessFactor=mix(roughnessFactor,.07,gAug);
 diffuseColor.rgb*=mix(1.,mix(1.,.80,smoothstep(.30,.95,gR)),gAug);`)
 .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {float hD=length(fwidth(vMapUv));float nah=1.-smoothstep(.0012,.0045,hD);if(nah>.01&&gKopf>.5){float e=1./2048.;vec3 w=vec3(.3,.59,.11);float h0=dot(texture2D(map,vMapUv).rgb,w),hx=dot(texture2D(map,vMapUv+vec2(e,0.)).rgb,w)-h0,hy=dot(texture2D(map,vMapUv+vec2(0.,e)).rgb,w)-h0;
  vec3 pX=dFdx(-vViewPosition),pY=dFdy(-vViewPosition);vec2 uX=dFdx(vMapUv),uY=dFdy(vMapUv);float dX=(hx*uX.x+hy*uX.y)/e,dY=(hx*uY.x+hy*uY.y)/e;vec3 r1=cross(pY,normal),r2=cross(normal,pX);float de=dot(pX,r1);
  normal=normalize(abs(de)*normal-sign(de)*(clamp(dX,-.4,.4)*r1+clamp(dY,-.4,.4)*r2)*.0016*nah);}}`).replace('#include <opaque_fragment>',`{float hoehle=step(.595,vMapUv.y)*step(vMapUv.x,.235)*(1.-gAug);vec3 innen=(reflectedLight.directDiffuse*.4+reflectedLight.indirectDiffuse*.8)*vec3(1.25,.92,.9)+reflectedLight.directSpecular*.12;outgoingLight=mix(outgoingLight,innen,hoehle);}
#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'haut3'}
export class Mensch{
  constructor(b,id,sex){this.b=b;this.id=id;this.sex=sex||(/female/.test(id)?'f':'m');this.o=new T.Group;this.ziel=null;this.mm={};this.auge={x:0,y:0};this.lid=2;this.laune=.25;this.phase=Math.random()*9;this.schief=.86+Math.random()*.14;this.seite=Math.random()<.5;this.sak={x:0,y:0,t:0};this.ni=this.sc=this.ne=0}
  async lade(){const g=await this.b.gl.loadAsync(Z(this.b.base+'p/'+this.id+'.glb')).catch(()=>this.b.gl.loadAsync(ersatz(this.b.base+'p/'+this.id+'.glb')||this.b.base+'p/'+this.id+'.glb'));this.k=g.scene;this.kn={};let haar;this.k.traverse(o=>{this.kn[o.name]=o;if(o.isMesh){o.castShadow=o.receiveShadow=true;o.frustumCulled=false;const m=o.material;m.envMapIntensity=1;m.roughness=/head/.test(m.name)?.52:.78;if(m.map)m.map.anisotropy=8;if(/opacity/.test(m.name)){m.alphaTest=.55;m.transparent=false;m.side=T.DoubleSide;m.roughness=.6;(haar??=[]).push(o)}if(/body/.test(m.name)){o.geometry.morphAttributes={};o.morphTargetInfluences=o.morphTargetDictionary=undefined}else if(o.morphTargetDictionary)(this.mo??=[]).push(o);if(/head/.test(m.name))haut(m)}});
    for(const h of haar||[]){const w=h.clone(false);w.material=h.material.clone();Object.assign(w.material,{alphaTest:.03,transparent:true,depthWrite:false});w.castShadow=false;w.renderOrder=3;if(h.isSkinnedMesh)w.bind(h.skeleton,h.bindMatrix);w.morphTargetInfluences=h.morphTargetInfluences;w.morphTargetDictionary=h.morphTargetDictionary;w.frustumCulled=false;h.parent.add(w)}this.o.add(this.k);this.k.visible=false;setTimeout(()=>this.k.visible=true,6000);this.mx=new T.AnimationMixer(this.k);this.h0=this.kn.Bip01.position.y;this.kopf=this.kn.Bip01_Head;this.k.updateMatrixWorld(true);this.fq=this.kopf.getWorldQuaternion(new T.Quaternion).invert();
    // мягкая тень-контакт под ногами
    const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),gr=x.createRadialGradient(32,32,2,32,32,31);gr.addColorStop(0,'rgba(0,0,0,.62)');gr.addColorStop(.5,'rgba(0,0,0,.25)');gr.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=gr;x.fillRect(0,0,64,64);
    const mt=new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false,depthTest:true,polygonOffset:true,polygonOffsetFactor:-8,polygonOffsetUnits:-40});this.fuss=['L','R'].map(()=>{const m=new T.Mesh(new T.PlaneGeometry(.42,.42),mt);m.rotation.x=-Math.PI/2;m.renderOrder=2;this.b.s.add(m);return m})}
  async spiel(n,{ein=.35,mal=0,ab=0,tempo=1}={}){const c=await this.b.clip(this.sex+'_'+n),a=this.mx.clipAction(c);a.reset();a.time=ab||0;a.timeScale=tempo;a.setLoop(mal?T.LoopOnce:T.LoopRepeat,mal||Infinity);a.clampWhenFinished=true;if(this.akt&&this.akt!==a){a.play();a.crossFadeFrom(this.akt,ein,false)}else a.play();this.akt=a;this.nm=n;if(!this.k.visible){this.mx.update(0);this.k.visible=true}return c}
  stell(x,z,zu){this.o.position.set(x,0,z);if(zu!=null)this.o.rotation.y=zu;return this}
  async ruhe(){await this.spiel(this.ruh||'idle',{ein:.4,ab:Math.random()*8})}
  winkel(p){return Math.atan2(p.x-this.o.position.x,p.z-this.o.position.z)}
  geh(pts,{tempo=1,ende}={}){if(this.b.ptr===this)this.b.weit();pts=[].concat(pts).map(p=>Array.isArray(p)?V(p[0],0,p[1]):p);return new Promise(async ok=>{const c=await this.spiel('walk',{ein:.25,tempo});this.weg={pts,v:c.v*tempo,ok,ende}})}
  dreh(w,ms=500){return new Promise(ok=>this.wd={w,ok,k:4/(ms/1000)})}
  schau(z){this.blick=z}                                   // точка, человек или null
  // речь: звук → форма губ; ударные слова, вопросы и паузы → брови, кивок, моргание
  rede(text,audio,dauer){const F=[],E=[];let s=0;const t=text.toLowerCase();let wi=0,vok=0;const W=[];text.replace(/[\p{L}'’]+/gu,(w,o)=>{W.push([o,o+w.length,w])});let satz0=0,stark=0;
    for(let i=0;i<t.length;i++){while(wi<W.length&&i>=W[wi][1])wi++,vok=0;const wo=W[wi]&&i>=W[wi][0]?W[wi]:null,ch=t[i];let v=VI[ch],w=/[aeiouäöüy]/.test(ch)?1.5:.8,k=1;
      if(wo&&i===wo[0]){const gr=/^\p{Lu}/u.test(wo[2])&&i>0||wo[2].length>6;stark=gr?1.12:wo[2].length<4?.72:.94;if(NEIN.test(wo[2]))E.push([s,'nein']);else if(gr&&s-(this.lE??-9)>7){this.lE=s;E.push([s+.8,'ton'])}}
      if(/[aeiouäöüy]/.test(ch)){k=(vok++?.72:1)*stark;if(i&&/[aeiouäöü]/.test(t[i-1]))w=.9}
      if(t.startsWith('sch',i)||t.startsWith('sh',i)){v='06_CH';w=1.4;i+=t[i+1]==='c'?2:1}else if(t.startsWith('th',i)){v='04_DD';i++}else if(t.startsWith('ch',i)){v='06_CH';w=1;i++}
      else if(/[.!?,;:–…]/.test(ch)){v=null;w=/[.!?…]/.test(ch)?4:2;if(ch==='?')E.push([Math.max(satz0,s-9),'frage',s+2]);if(ch==='!')E.push([satz0,'ruf',s]);E.push([s+.6,'lid']);if(w===4)satz0=s+w}
      else if(ch===' '){v=null;w=.35}else if(!v)continue;F.push([s,s+=w,v,k])}
    this.lE=-9;return this.spr={F,E,s,audio,d:dauer||s*.075,t:0,text,ei:0}}
  still(){this.spr=null}
  async sag(text,audio,o={}){const n=o.geste||('talk'+(1+Math.floor(Math.random()*(this.gesten||1))));this.rede(text,audio,o.dauer);if(this.nm!==n)await this.spiel(n,{ein:.5,ab:o.ab??Math.random()*10});}
  schritt(d){const o=this.o,q=(k,v,g=14)=>{this.mm[k]=mix(this.mm[k]||0,v,1-Math.exp(-d*g))};
    if(this.weg&&!this.wart){const w=this.weg,p=w.pts[0],dx=p.x-o.position.x,dz=p.z-o.position.z,l=Math.hypot(dx,dz),z=Math.atan2(dx,dz);let r=z-o.rotation.y;r=Math.atan2(Math.sin(r),Math.cos(r));o.rotation.y+=r*(1-Math.exp(-d*6));const s=w.v*d*cl(1-Math.abs(r)*.5,.25,1);
      if(l<=s+.02||(w.pts.length>1&&l<.35)){w.pts.shift();if(!w.pts.length){this.weg=null;this.ruhe();if(w.ende!=null)this.dreh(w.ende);w.ok()}}else{o.position.x+=Math.sin(o.rotation.y)*s;o.position.z+=Math.cos(o.rotation.y)*s;if(l<.8){o.position.x+=dx/l*s*.3;o.position.z+=dz/l*s*.3}}}
    if(this.wd){let r=this.wd.w-o.rotation.y;r=Math.atan2(Math.sin(r),Math.cos(r));o.rotation.y+=r*(1-Math.exp(-d*this.wd.k));if(Math.abs(r)<.03){const k=this.wd.ok;this.wd=null;k()}}
    this.mx.update(d);
    // взгляд: шея/голова + глаза поверх движения
    let z=this.blick;if(z){z=z.isVector3?z:z.o?z.kopf.getWorldPosition(V()):z==='du'?this.b.c.position:null}
    if(this.kopf){const k=this.kopf;let gy=0,gx=0;if(z){k.updateWorldMatrix(true,false);const h=k.getWorldPosition(V()),a=Math.atan2(z.x-h.x,z.z-h.z);let y=a-o.rotation.y;y=Math.atan2(Math.sin(y),Math.cos(y));gy=Math.abs(y)>1.7?0:cl(y,-1.05,1.05);gx=cl(Math.atan2(z.y-h.y,Math.hypot(z.x-h.x,z.z-h.z)),-.45,.4)}
      this.gy=mix(this.gy||0,gy,1-Math.exp(-d*5));this.gx=mix(this.gx||0,gx,1-Math.exp(-d*5));
      if(z&&(Math.abs(this.gy)>.002||Math.abs(this.gx)>.002)){const fw=V(0,0,1).applyQuaternion(this.gesicht(k)),ist=Math.atan2(fw.x,fw.z)-o.rotation.y,nei=Math.asin(cl(fw.y,-1,1));let dy=Math.atan2(Math.sin(this.gy-ist),Math.cos(this.gy-ist))*.72,dx=(this.gx-nei)*.6;dy=cl(dy,-1,1);
        const wq=k.getWorldQuaternion(new T.Quaternion),up=new T.Quaternion().setFromAxisAngle(V(0,1,0),dy),ri=new T.Quaternion().setFromAxisAngle(V(Math.cos(o.rotation.y+this.gy),0,-Math.sin(o.rotation.y+this.gy)),-dx),pq=k.parent.getWorldQuaternion(new T.Quaternion).invert();k.quaternion.copy(pq.multiply(up).multiply(ri).multiply(wq))}}
    this.miene(d,q,z);
    ['L','R'].forEach((s,i)=>{const f=this.kn[`Bip01_${s}_Foot`],t=this.kn[`Bip01_${s}_Toe0`];if(!f)return;const a=f.getWorldPosition(V()),b=t.getWorldPosition(V());const m=this.fuss[i];m.position.set((a.x+b.x)/2,.012,(a.z+b.z)/2);m.material.opacity=1;m.scale.setScalar(cl(1.15-Math.max(0,b.y-.06)*3,.3,1.15));m.visible=o.visible})}
  frei(){for(const m of this.fuss)this.b.s.remove(m);this.k.traverse(o=>{if(o.isMesh){o.geometry.dispose();for(const k of['map','normalMap','roughnessMap','metalnessMap','aoMap']){const t=o.material[k];if(t){t.dispose();t.source?.data?.close?.()}}o.material.dispose()}o.skeleton?.dispose()})}
  miene(d,q,z){const o=this.o,mm=this.mm,t=this.b.t+this.phase,sp=this.spr,V_={};let kief=0,rund=0,spricht=0,zu=0;
    if(sp){sp.t+=d;const A=sp.audio,k=A&&A.duration?A.currentTime/A.duration:sp.t/sp.d;if(A?A.ended:k>=1)this.spr=null;
      else if(!A||(!A.paused&&A.currentTime>0)){const x=cl((k-.03)/.94,0,1)*sp.s+.45;spricht=1;            // губы чуть опережают звук
        for(let i=Math.max(0,(sp.fi||0)-3);i<sp.F.length;i++){const f=sp.F[i];if(f[1]<x-1.2){sp.fi=i;continue}if(f[0]>x+1.3)break;if(!f[2])continue;const m=(f[0]+f[1])/2,h=(f[1]-f[0])/2+.62,g=1-Math.abs(x-m)/h;if(g<=0)continue;const w=Math.min(1,g*g*(3-2*g)*ST[f[2]]*(f[2]==='01_PP'?1:f[3]*1.15));V_[f[2]]=Math.max(V_[f[2]]||0,w);kief+=w*(KI[f[2]]||0);if(RU[f[2]])rund=Math.max(rund,w*RU[f[2]]);if(f[2]==='01_PP'||f[2]==='02_FF')zu=Math.max(zu,w)}
        while(sp.ei<sp.E.length&&sp.E[sp.ei][0]<=x){const e=sp.E[sp.ei++];if(e[1]==='ton'){this.br=.42;this.nk=.05+Math.random()*.035}else if(e[1]==='nein'){this.kopfN=1.05;this.st_=.5}else if(e[1]==='frage'){this.fr=1;this.frE=e[2]}else if(e[1]==='ruf'){this.wt=.38;this.br=.35}else if(e[1]==='lid'&&Math.random()<.62)this.lid=Math.min(this.lid,.2)}
        if(this.fr&&x>this.frE)this.fr=0}}
    if(!sp)this.fr=0;if(zu>.45){const n=1-(zu-.45)*1.5;for(const k in V_)if(k!=='01_PP'&&k!=='02_FF')V_[k]*=Math.max(.12,n);kief*=Math.max(0,n)}
    for(const v of new Set(Object.values(VI)))q('AA_VI_'+v,V_[v]||0,30);q('AK_25_JawOpen',kief*.75,24);
    // слушает: иногда кивает и приподнимает брови
    const hoert=!sp&&this.blick&&this.blick.spr;if(hoert&&(this.hn=(this.hn??1.4)-d)<0){this.hn=1.7+Math.random()*2.6;this.nk=.055+Math.random()*.03;if(Math.random()<.45)this.br=.3}
    this.br=Math.max(0,(this.br||0)-d*.75);this.wt=Math.max(0,(this.wt||0)-d*.4);this.st_=Math.max(0,(this.st_||0)-d*.45);
    const la=this.laune,ern=cl((.18-la)*3.2,0,.6),fr=this.fr?1:0,ruhig=.5+.5*Math.sin(t*.7);
    q('AK_03_BrowInnerUp',.03+.03*ruhig+spricht*.07+this.br*.75+fr*.34+ern*.55,8);mm.b4=this.br*.8+fr*.42+spricht*.04;q('AK_04_BrowOuterUpLeft',mm.b4*(this.seite?1:.7),8);q('AK_05_BrowOuterUpRight',mm.b4*(this.seite?.7:1),8);q('AK_01_BrowDownLeft',this.st_*.62,9);q('AK_02_BrowDownRight',this.st_*.62,9);
    q('AK_21_EyeWideLeft',this.wt+fr*.12,9);q('AK_22_EyeWideRight',this.wt+fr*.12,9);
    // улыбка: губы, щёки и глаза вместе, слегка несимметрично; на «о» и «у» она отступает
    const l=Math.max(0,la)*1.9*(1-rund*.6)*(spricht?.72:1)*(.92+.08*ruhig),S1=this.seite?1:this.schief,S2=this.seite?this.schief:1;
    q('AK_44_MouthSmileLeft',l*S1,5);q('AK_45_MouthSmileRight',l*S2,5);const w=Math.max(0,l-.2);q('AK_07_CheekSquintLeft',w*.8*S1,4);q('AK_08_CheekSquintRight',w*.8*S2,4);q('AK_19_EyeSquintLeft',w*.55+this.st_*.3,5);q('AK_20_EyeSquintRight',w*.55+this.st_*.3,5);q('AK_28_MouthDimpleLeft',w*.3,4);q('AK_29_MouthDimpleRight',w*.3,4);
    q('AK_30_MouthFrownLeft',ern*.5+this.st_*.2,4);q('AK_31_MouthFrownRight',ern*.5+this.st_*.2,4);q('AK_48_MouthUpperUpLeft',spricht*(V_['11_E']||V_['12_I']||0)*.16*S1+w*.12,14);q('AK_49_MouthUpperUpRight',spricht*(V_['11_E']||V_['12_I']||0)*.16*S2+w*.12,14);const pr=spricht||hoert?0:cl(Math.sin(t*.31)*6-5.2,0,1)*.35;q('AK_36_MouthPressLeft',pr,4);q('AK_37_MouthPressRight',pr,4);
    // веки: быстро вниз, мягче вверх; изредка двойное моргание
    this.lid-=d;let bl=0;const T0=.24;if(this.lid<T0){const x=1-this.lid/T0;bl=x<.36?x/.36:1-(x-.36)/.64;bl=bl*bl*(3-2*bl)}if(this.lid<=0)this.lid=Math.random()<.14?.34:1.9+Math.random()*3.6;
    // взгляд: глаза идут первыми, голова догоняет; короткие скачки между глазами и губами собеседника
    const a=this.sak;a.t-=d;if(a.t<=0){if(spricht&&!a.weg&&Math.random()<.2){a.weg=1;a.x=(Math.random()<.5?-1:1)*(.16+Math.random()*.12);a.y=.05+Math.random()*.1;a.t=.35+Math.random()*.45}else{a.weg=0;a.x=(Math.random()-.5)*.075;a.y=(Math.random()-.6)*.06;a.t=.35+Math.random()*1.5}}
    let ex=0,ey=0;if(z&&this.kopf){const h=this.kopf.getWorldPosition(V()),fw=V(0,0,1).applyQuaternion(this.gesicht(this.kopf));ex=Math.atan2(z.x-h.x,z.z-h.z)-Math.atan2(fw.x,fw.z);ex=Math.atan2(Math.sin(ex),Math.cos(ex));ey=Math.atan2(z.y-h.y-.06,Math.hypot(z.x-h.x,z.z-h.z))-Math.asin(cl(fw.y,-1,1));if(Math.abs(ex)>1.2)ex=ey=0}
    ex=cl(ex+a.x,-.5,.5)/.52;ey=cl(ey+a.y,-.36,.32)/.44;const g=1-Math.exp(-d*38);this.auge.x=mix(this.auge.x,ex,g);this.auge.y=mix(this.auge.y,ey,g);const X=this.auge.x,Y=this.auge.y;
    mm.AK_15_EyeLookOutLeft=mm.AK_14_EyeLookInRight=Math.max(0,X);mm.AK_13_EyeLookInLeft=mm.AK_16_EyeLookOutRight=Math.max(0,-X);mm.AK_17_EyeLookUpLeft=mm.AK_18_EyeLookUpRight=Math.max(0,Y);mm.AK_11_EyeLookDownLeft=mm.AK_12_EyeLookDownRight=Math.max(0,-Y);
    mm.AK_09_EyeBlinkLeft=mm.AK_10_EyeBlinkRight=cl(.05+bl,0,1);
    for(const m of this.mo||[])for(const k in m.morphTargetDictionary)m.morphTargetInfluences[m.morphTargetDictionary[k]]=mm[k]||0;
    // голова: кивок на ударном слове, «нет», лёгкий наклон на вопросе
    this.nk=Math.max(0,(this.nk||0)-d*.17);this.kopfN=Math.max(0,(this.kopfN||0)-d);this.ni=mix(this.ni,(this.nk>.02?this.nk:0)*1.5,1-Math.exp(-d*11));this.sc=this.kopfN>0?Math.sin(this.kopfN*13)*.075*Math.min(1,this.kopfN*2.2):mix(this.sc,0,1-Math.exp(-d*8));this.ne=mix(this.ne,(fr*.075+(hoert?.045:0))*(this.seite?1:-1),1-Math.exp(-d*4));
    if(this.kopf&&(Math.abs(this.ni)+Math.abs(this.sc)+Math.abs(this.ne)>.001)){const k=this.kopf,y=o.rotation.y+(this.gy||0);k.updateWorldMatrix(true,false);const wq=k.getWorldQuaternion(new T.Quaternion),pq=k.parent.getWorldQuaternion(new T.Quaternion).invert(),Q=(x,yy,zz,w)=>new T.Quaternion().setFromAxisAngle(V(x,yy,zz),w);k.quaternion.copy(pq.multiply(Q(Math.cos(y),0,-Math.sin(y),this.ni)).multiply(Q(0,1,0,this.sc)).multiply(Q(Math.sin(y),0,Math.cos(y),this.ne)).multiply(wq))}}
  gesicht(k){return k.getWorldQuaternion(new T.Quaternion).multiply(this.fq)}
  get hoehe(){return this.kopf.getWorldPosition(V()).y}
}
export{T,V,cl,mix,ease};
