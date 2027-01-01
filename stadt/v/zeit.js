// Время суток на улице: утро, день, вечер (так нарисованы фасады) и ночь. Ночью всё синеет и темнеет, а окна, фонари и витрины остаются тёплыми; днём светлее и холоднее.
// tag: −1 ночь · 0 вечер · 1 день. По часам ученика; для проверки ?uhr=0…23.
import{T}from'../buehne.js?v=37';
const U={uT:{value:0},uP:{value:1}},COD=`
if(uP<1.){vec3 e=gl_FragColor.rgb;float o=smoothstep(.06,.26,e.r-e.b*1.15)*smoothstep(.16,.42,e.r);gl_FragColor.rgb=mix(e*vec3(.62,.66,.78),e*vec3(.16,.19,.3),o);}
{vec3 c=gl_FragColor.rgb;if(uT<0.){float w=smoothstep(.1,.32,c.r-c.b*1.2)*smoothstep(.2,.48,c.r);vec3 n=c*vec3(.2,.25,.43)+vec3(.002,.004,.01)+c*w*1.15;gl_FragColor.rgb=mix(c,n,-uT);}else{HIM}}`,
 TAGH='float l=dot(c,vec3(.3,.6,.1));gl_FragColor.rgb=mix(c,mix(vec3(.42,.6,.86),vec3(.8,.87,.95),smoothstep(.2,.75,l)),uT*.9);',TAGW='gl_FragColor.rgb=mix(c,pow(c,vec3(.86))*vec3(1.2,1.25,1.33),uT);';
// вблизи картинка фасада растягивается — усиливаем резкость и добавляем зерно штукатурки и дерева, чтобы стена не была мылом
const NAH=`#include <map_fragment>
{vec2 ts=vec2(textureSize(map,0)),fw=fwidth(vMapUv)*ts;float mg=1.-smoothstep(.22,.85,max(fw.x,fw.y));if(mg>0.){vec2 e=1.3/ts;vec3 b=(textureLod(map,vMapUv+vec2(e.x,0.),0.).rgb+textureLod(map,vMapUv-vec2(e.x,0.),0.).rgb+textureLod(map,vMapUv+vec2(0.,e.y),0.).rgb+textureLod(map,vMapUv-vec2(0.,e.y),0.).rgb)*.25,c0=textureLod(map,vMapUv,0.).rgb;vec3 d=clamp((c0-b)*1.5,-.085,.085);
vec2 q=vMapUv*ts;float g=nr(q*1.9)*.5+nr(q*4.3)*.3+nr(vec2(q.x*.5,q.y*7.))*.2-.5;diffuseColor.rgb=max(diffuseColor.rgb+(d+c0*g*.24)*mg*diffuse,0.);}}`,
 NR='float hr(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float nr(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hr(i),hr(i+vec2(1,0)),f.x),mix(hr(i+vec2(0,1)),hr(i+vec2(1,1)),f.x),f.y);}\n';
let FIX=null;export const uhrFix=h=>{FIX=h};   // «Мой день» и сцены со своим временем
export const stunde=()=>{if(FIX!=null)return FIX;const q=new URLSearchParams(location.search).get('uhr');return q!=null&&q!==''?+q:new Date().getHours()+new Date().getMinutes()/60};
export const wert=h=>{const P=[[0,-1],[6,-1],[7.5,-.25],[8.5,.45],[10,1],[14.5,1],[16.2,.3],[17,0],[18.5,-.2],[20.5,-.7],[22,-1],[24,-1]];for(let i=1;i<P.length;i++)if(h<=P[i][0]){const[a,b]=[P[i-1],P[i]];return a[1]+(b[1]-a[1])*(h-a[0])/(b[0]-a[0])}return-1};
export function faerbe(g){g.traverse(o=>{for(const m of[].concat(o.material||[])){if(!m||m.tz||m.isPointsMaterial||m.isSpriteMaterial||m.isShadowMaterial||m.isMeshStandardMaterial)continue;m.tz=1;
  if(m.isShaderMaterial){if(!/gl_FragColor/.test(m.fragmentShader))continue;m.uniforms.uT=U.uT;const i=m.fragmentShader.lastIndexOf('}');m.fragmentShader='uniform float uT;'+m.fragmentShader.slice(0,i)+'if(uT<0.)gl_FragColor.rgb=mix(gl_FragColor.rgb,gl_FragColor.rgb*vec3(.3,.36,.55),-uT);}';m.needsUpdate=true;continue}
  const h=m.side===T.BackSide&&!m.fog,nah=o.name==='haus'&&!!m.map;const v=m.onBeforeCompile,vk=v&&v!==T.Material.prototype.onBeforeCompile?v.toString().length:0;m.onBeforeCompile=(s,r)=>{v?.call(m,s,r);s.uniforms.uT=U.uT;s.uniforms.uP=U.uP;if(nah)s.fragmentShader=s.fragmentShader.replace('void main() {',NR+'void main() {').replace('#include <map_fragment>',NAH);s.fragmentShader='#define HATP\nuniform float uT,uP;\n'+s.fragmentShader.replace('#include <opaque_fragment>','#include <opaque_fragment>'+COD.replace('HIM',h?TAGH:TAGW))};m.customProgramCacheKey=()=>'tz'+(nah?2:h?1:0)+'_'+vk;m.needsUpdate=true}})}
const mix=(a,b,k)=>new T.Color(a).lerp(new T.Color(b),k);
// есть ли в городе свет (kette.js): 0 — окна и витрины тёмные
export const strom=v=>{U.uP.value=v};
export function stelle(VI,B){const t=U.uT.value=wert(stunde()),n=Math.max(0,-t),d=Math.max(0,t);if(VI.nebel)VI.nebel.color.copy(n?mix('#8b93ab','#0d1428',n):mix('#8b93ab','#cfdbe8',d));
  B.sun.color.copy(n?mix('#c9d6ff','#8ea6f0',n):mix('#c9d6ff','#fff6e6',d));B.sun.intensity=1.7-n*1.0+d*.8;B.fill.intensity=1.1+n*.25-d*.3;B.s.environmentIntensity=2.7-n*1.75+d*.7}

// комнаты: насколько темно за окном (0 — день, 1 — ночь); зимой в пять уже сумерки
export const dunkel=()=>Math.max(0,Math.min(1,(.35-wert(stunde()))/.5));
let AT=null;const atlas=b=>AT??=Promise.all([fetch(b+'v/nacht.json?v=37').then(r=>r.json()),new Promise((ok,no)=>{const i=new Image;i.onload=()=>ok(i);i.onerror=no;i.src=b+'v/nacht.webp?v=37'})]).catch(()=>null);
// маска окон места → текстура; [маска, 1 — под открытым небом]
export async function maske(b,id){const A=await atlas(b);if(!A||!(id in A[0].o))return null;const[J,im]=A,[n,a]=J.o[id],c=document.createElement('canvas');c.width=J.w;c.height=J.h;c.getContext('2d').drawImage(im,(n%J.k)*J.w,Math.floor(n/J.k)*J.h,J.w,J.h,0,0,J.w,J.h);const t=new T.CanvasTexture(c);t.generateMipmaps=false;t.minFilter=t.magFilter=T.LinearFilter;return[t,a]}
