// NOVA — корабельный ИИ: белый шар с тёмным забралом и двумя глазами, висит в воздухе рядом с людьми. Понимает слова буквально — образные выражения ей объясняет ученик.
// Место — доля экрана (0–1) и расстояние от глаз: NOVA всегда на виду и не под кнопками.
// nova(X) → {da(x,y,r), sag(a), laune(n), weg()}
import{T,V,mix}from'./buehne.js?v=34';
export function nova(X){
  const B=X.B,o=new T.Group,k=new T.Group;o.add(k);
  const hell=new T.MeshStandardMaterial({color:'#f3f6fb',roughness:.22,metalness:.12,envMapIntensity:1.2}),dunkel=new T.MeshStandardMaterial({color:'#0b1224',roughness:.12,metalness:.35,envMapIntensity:1.3}),licht=new T.MeshBasicMaterial({color:'#7fe0ff',toneMapped:false}),ring=new T.MeshBasicMaterial({color:'#58c8ff',transparent:true,opacity:.75,toneMapped:false});
  const kopf=new T.Mesh(new T.SphereGeometry(.17,48,32),hell);kopf.castShadow=true;k.add(kopf);
  // забрало — кусок чуть большей сферы, повёрнутый к ученику
  const vis=new T.Mesh(new T.SphereGeometry(.1735,48,24,Math.PI*.5-1.02,2.04,Math.PI*.5-.52,.98),dunkel);k.add(vis);
  const augen=[-1,1].map(s=>{const m=new T.Mesh(new T.CapsuleGeometry(.014,.034,6,14),licht);m.position.set(s*.052,.012,.1685);k.add(m);return m});
  const mund=new T.Mesh(new T.CapsuleGeometry(.0055,.034,4,10).rotateZ(Math.PI/2),licht);mund.position.set(0,-.052,.165);k.add(mund);
  const reif=new T.Mesh(new T.TorusGeometry(.225,.0075,10,72),ring);reif.rotation.x=1.25;o.add(reif);
  const ohr=[-1,1].map(s=>{const m=new T.Mesh(new T.CylinderGeometry(.045,.05,.03,24).rotateZ(Math.PI/2),hell);m.position.x=s*.168;k.add(m);return m});
  // мягкое сияние и тень на полу
  const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,4,64,64,62);g.addColorStop(0,'rgba(255,255,255,.75)');g.addColorStop(.4,'rgba(255,255,255,.2)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);const tx=new T.CanvasTexture(c);
  const sch=new T.Sprite(new T.SpriteMaterial({map:tx,color:'#58c8ff',transparent:true,opacity:.34,blending:T.AdditiveBlending,depthWrite:false}));sch.scale.setScalar(.95);sch.position.z=-.05;o.add(sch);
  const bod=new T.Mesh(new T.PlaneGeometry(.75,.75).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:tx,color:'#58c8ff',transparent:true,opacity:.3,depthWrite:false,blending:T.AdditiveBlending,polygonOffset:true,polygonOffsetFactor:-8,polygonOffsetUnits:-40}));B.s.add(o,bod);
  const F={froh:'#7fe0ff',frage:'#ffd166',sorge:'#ff9b6b',alarm:'#ff5a4d',stolz:'#8dffb0'},z=V(),ziel=V(),farbe=new T.Color(F.froh);let sp=null,la='froh',lid=2,ein=0,frisch=1;o.visible=bod.visible=false;
  const tick=(d,t)=>{if(!o.visible)return;ein=Math.min(1,ein+d*1.6);const e=1-Math.pow(1-ein,3);{const c=B.c,r=V(ziel.x*2-1,1-ziel.y*2,.5).unproject(c).sub(c.position).normalize();r.multiplyScalar(ziel.z).add(c.position);frisch?(z.copy(r),frisch=0):z.lerp(r,1-Math.exp(-d*4.5))}o.position.set(z.x,z.y+Math.sin(t*1.5)*.028+(1-e)*1.4,z.z);o.scale.setScalar(.4+.6*e);bod.position.set(z.x,.014,z.z);bod.material.opacity=.3*e;
    const a=sp?.audio,rede=sp&&(a?!a.paused&&!a.ended:(sp.t+=d)<sp.d);if(sp&&(a?a.ended:sp.t>=sp.d))sp=null;const v=rede?.35+.65*Math.abs(Math.sin(t*13)*Math.sin(t*5.3+1)):0;
    o.rotation.y=Math.atan2(B.c.position.x-z.x,B.c.position.z-z.z);k.rotation.x=-.04+Math.sin(t*.8)*.03+(la==='sorge'?.12:0);k.rotation.z=la==='frage'?mix(k.rotation.z,.26,1-Math.exp(-d*6)):mix(k.rotation.z,Math.sin(t*.9)*.03,1-Math.exp(-d*6));
    lid-=d;const bl=lid<.16?Math.abs(lid-.08)/.08:1;if(lid<=0)lid=2+Math.random()*3;const h={froh:1,frage:1.15,sorge:.6,alarm:1.3,stolz:.42}[la]||1;augen.forEach((m,i)=>{m.scale.set(la==='stolz'?1.7:1,mix(m.scale.y,h*Math.max(.08,bl),1-Math.exp(-d*16)),1);m.rotation.z=(la==='sorge'?.35:la==='alarm'?-.35:0)*(i?-1:1)});
    mund.scale.set(.55+v*.8,1+v*3.4,1);farbe.lerp(tmp.set(F[la]||F.froh),1-Math.exp(-d*5));licht.color.copy(farbe);ring.color.copy(farbe);sch.material.color.copy(farbe);bod.material.color.copy(farbe);sch.material.opacity=.28+v*.22;reif.rotation.z=t*.9;reif.scale.setScalar(1+v*.07)},tmp=new T.Color;
  B.tick.push(tick);
  return{o,name:'NOVA',da(x,y,r){ziel.set(x,y,r);if(!o.visible){frisch=1;ein=0;o.visible=bod.visible=true}},aus(){o.visible=bod.visible=false},laune(n){la=n||'froh'},sag(t,a){sp={audio:a.audio,d:a.dauer||t.length*.07,t:0}},still(){sp=null},
    weg(){B.tick=B.tick.filter(f=>f!==tick);B.s.remove(o,bod);o.traverse(m=>{m.geometry?.dispose();m.material?.dispose?.()});bod.geometry.dispose()}}}
