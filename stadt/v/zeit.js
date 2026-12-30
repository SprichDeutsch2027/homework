// Время суток на улице: утро, день, вечер (так нарисованы фасады) и ночь. Ночью всё синеет и темнеет, а окна, фонари и витрины остаются тёплыми; днём светлее и холоднее.
// tag: −1 ночь · 0 вечер · 1 день. По часам ученика; для проверки ?uhr=0…23.
import{T}from'../buehne.js?v=24';
const U={uT:{value:0}},COD=`
{vec3 c=gl_FragColor.rgb;if(uT<0.){float w=smoothstep(.1,.32,c.r-c.b*1.2)*smoothstep(.2,.48,c.r);vec3 n=c*vec3(.2,.25,.43)+vec3(.002,.004,.01)+c*w*1.15;gl_FragColor.rgb=mix(c,n,-uT);}else{HIM}}`,
 TAGH='float l=dot(c,vec3(.3,.6,.1));gl_FragColor.rgb=mix(c,mix(vec3(.42,.6,.86),vec3(.8,.87,.95),smoothstep(.2,.75,l)),uT*.9);',TAGW='gl_FragColor.rgb=mix(c,pow(c,vec3(.86))*vec3(1.2,1.25,1.33),uT);';
export const stunde=()=>{const q=new URLSearchParams(location.search).get('uhr');return q!=null&&q!==''?+q:new Date().getHours()+new Date().getMinutes()/60};
export const wert=h=>{const P=[[0,-1],[6,-1],[7.5,-.25],[8.5,.45],[10,1],[14.5,1],[16.2,.3],[17,0],[18.5,-.2],[20.5,-.7],[22,-1],[24,-1]];for(let i=1;i<P.length;i++)if(h<=P[i][0]){const[a,b]=[P[i-1],P[i]];return a[1]+(b[1]-a[1])*(h-a[0])/(b[0]-a[0])}return-1};
export function faerbe(g){g.traverse(o=>{for(const m of[].concat(o.material||[])){if(!m||m.tz||m.isPointsMaterial||m.isSpriteMaterial||m.isShadowMaterial||m.isMeshStandardMaterial)continue;m.tz=1;
  if(m.isShaderMaterial){if(!/gl_FragColor/.test(m.fragmentShader))continue;m.uniforms.uT=U.uT;const i=m.fragmentShader.lastIndexOf('}');m.fragmentShader='uniform float uT;'+m.fragmentShader.slice(0,i)+'if(uT<0.)gl_FragColor.rgb=mix(gl_FragColor.rgb,gl_FragColor.rgb*vec3(.3,.36,.55),-uT);}';m.needsUpdate=true;continue}
  const h=m.side===T.BackSide&&!m.fog;const v=m.onBeforeCompile,vk=v&&v!==T.Material.prototype.onBeforeCompile?v.toString().length:0;m.onBeforeCompile=(s,r)=>{v?.call(m,s,r);s.uniforms.uT=U.uT;s.fragmentShader='uniform float uT;\n'+s.fragmentShader.replace('#include <opaque_fragment>','#include <opaque_fragment>'+COD.replace('HIM',h?TAGH:TAGW))};m.customProgramCacheKey=()=>'tz'+(h?1:0)+'_'+vk;m.needsUpdate=true}})}
const mix=(a,b,k)=>new T.Color(a).lerp(new T.Color(b),k);
export function stelle(VI,B){const t=U.uT.value=wert(stunde()),n=Math.max(0,-t),d=Math.max(0,t);if(VI.nebel)VI.nebel.color.copy(n?mix('#8b93ab','#0d1428',n):mix('#8b93ab','#cfdbe8',d));
  B.sun.color.copy(n?mix('#c9d6ff','#8ea6f0',n):mix('#c9d6ff','#fff6e6',d));B.sun.intensity=1.7-n*1.0+d*.8;B.fill.intensity=1.1+n*.25-d*.3;B.s.environmentIntensity=2.7-n*1.75+d*.7}
