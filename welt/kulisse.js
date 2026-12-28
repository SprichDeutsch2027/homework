/* Нарисованная даль вокруг места (Gemini, аккаунт преподавателя, 28.12.2026): картинка обходит горизонт по кругу — прямо, зеркально, прямо, зеркально; сверху тает в небо.
   Живёт: мигают окна и фонари, переливается сияние, плывёт свет. KUL — цвета и линия снега каждой картинки (считает tools/welt/kulissen.py). */
import * as T from "./three.js";
import { KUL } from "./kulissen.js";
export const KU = { "01": "dorf", "02": "siedlung", "03": "hof", "04": "klinik", "05": "abend", "06": "stadt", "07": "bank", "08": "uni", "09": "stern", 10: "netz", 11: "wald", 12: "wind", 13: "reise", 14: "sport", 15: "medien", 16: "rathaus", 17: "gericht", 18: "park", 19: "burg", 20: "kultur", 21: "buch", 22: "kloster", 23: "markt", 24: "hafen", 25: "boulevard" };   // дальний план линии
export const kuBild = l => new URL("../img/welt/k_" + KU[l] + ".webp", import.meta.url).href;
export function kulisse(S, U, name, o = {}) {
  const K = KUL[name]; if (!K) return null; const R = o.r || 150, H = R * Math.PI / 2 * K.h;
  const ge = new T.CylinderGeometry(R, R, H, 72, 1, true), u = { t: U.time, m: { value: null }, on: { value: 0 }, n: { value: K.n } };
  const mat = new T.ShaderMaterial({ side: T.BackSide, transparent: true, depthWrite: false, fog: false, uniforms: u, vertexShader: "varying vec3 p;varying float y;void main(){p=position;y=uv.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: "varying vec3 p;varying float y;uniform sampler2D m;uniform float t,on,n;float h(vec2 q){return fract(sin(dot(q,vec2(12.98,78.23)))*43758.5);}void main(){float u=atan(p.x,-p.z)*.63662+.5;float w=smoothstep(.55,.8,y)*n;vec2 q=vec2(u+sin(y*11.+t*.22)*.006*w,y+sin(u*9.+t*.3)*.006*w);vec3 c=texture2D(m,q).rgb;vec3 z=(texture2D(m,q+vec2(.012,.012)).rgb+texture2D(m,q+vec2(-.012,.012)).rgb+texture2D(m,q+vec2(.012,-.012)).rgb+texture2D(m,q-vec2(.012,.012)).rgb)*.25;float l=smoothstep(.1,.3,dot(c-z,vec3(.45,.45,.1)))*smoothstep(.05,.3,c.r-c.b)*smoothstep(.62,.5,y)*n;vec2 g=floor(vec2(u*70.,y*46.));c+=c*l*(.35*sin(t*(.6+h(g)*2.2)+h(g+7.)*40.)+.12);float a=smoothstep(1.,.72,y)*on;gl_FragColor=vec4(c,a);\n#include <colorspace_fragment>\n}" });
  const q = new T.Mesh(ge, mat); q.position.set(o.x || 0, H * (.5 - K.b) + (o.y || 0), o.z || 0); q.renderOrder = -1; q.frustumCulled = false; S.add(q);
  const im = new Image(); im.decoding = "async"; im.onload = () => { const x = new T.Texture(im); x.colorSpace = T.SRGBColorSpace; x.wrapS = T.MirroredRepeatWrapping; x.wrapT = T.ClampToEdgeWrapping; x.minFilter = T.LinearFilter; x.generateMipmaps = false; x.needsUpdate = true; u.m.value = x; u.on.value = 1; q.ready = 1 }; im.src = new URL("../img/welt/k_" + name + ".webp", import.meta.url).href;
  return Object.assign(K, { mesh: q });
}
