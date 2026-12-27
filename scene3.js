/* 🏔 Объёмная картинка: фото + карта глубины → WebGL (27.12.2026). Сдвигает близкое сильнее далёкого, мерцают окна, течёт сияние, снег падает между ёлками.
   SdScene.mount(box, {img, depth, fx, fy — что держать в центре, at(pos)}) → {stop, shift(z) → [x, y] в долях ширины и высоты}. Без WebGL или при «меньше движения» остаётся обычная картинка. */
(function () {
  "use strict";
  const VS = "attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;v.y=1.-v.y;gl_Position=vec4(p,0.,1.);}";
  const FS = `precision mediump float;varying vec2 v;uniform sampler2D I,D;uniform vec2 m,s,o,r;uniform float t;
float h(vec2 q){return fract(sin(dot(q,vec2(41.3,289.1)))*43758.5);}
float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float dz(vec2 u){return texture2D(D,clamp(u,.002,.998)).r;}
void main(){vec2 u=o+v*s;vec2 q=u;for(int i=0;i<5;i++){q=u-m*(dz(q)-.35);}
float z=dz(q);vec3 c=texture2D(I,clamp(q,.002,.998)).rgb;
float sky=smoothstep(.06,.0,z);float a=n(vec2(q.x*5.+t*.12,q.y*2.6-t*.05))*n(vec2(q.x*11.-t*.09,q.y*1.3+t*.03));
c+=sky*vec3(.10,.42,.30)*a*smoothstep(.62,.1,q.y)*.9*smoothstep(.25,.8,q.x);
float st=step(.9965,h(floor(q*vec2(260.,146.))))*sky;c+=st*(.35+.35*sin(t*2.+h(floor(q*vec2(260.,146.)))*40.));
float w=smoothstep(.22,.5,c.r-c.b)*smoothstep(.55,.9,c.r);vec2 k=floor(q*vec2(34.,20.));c*=1.+w*(.16*sin(t*(2.1+h(k)*3.)+h(k)*6.)+.10*n(vec2(t*4.,h(k)*50.)));
for(int i=0;i<5;i++){float f=float(i);float l=.10+f*.21;float g=mix(46.,13.,l);vec2 e=v*vec2(r.x/r.y,1.)*g*.5+vec2(sin(t*.35+f)*.5-m.x*l*26.+f*7.3,-t*(.32+l*.55)+f*3.1);vec2 id=floor(e),fr=fract(e)-.5;float R=h(id+f*17.);vec2 of=vec2(h(id+3.)-.5,h(id+9.)-.5)*.6;of.x+=sin(t*(.6+R)+R*6.)*.12;float dd=length(fr-of);float rad=.05+.07*R;float sn=smoothstep(rad,rad*.25,dd)*step(.55,R);c=mix(c,vec3(.97,.98,1.),sn*step(z,l+.28)*(.45+.45*l));}
gl_FragColor=vec4(c,1.);}`;
  const calm = () => matchMedia("(prefers-reduced-motion:reduce)").matches, img = s => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = s });
  function mount(box, o) {
    let dead = 0, raf = 0, gl = null, vis = true, mx = 0, my = 0, tx = 0, ty = 0, last = -9e9, pr = 0; const cv = document.createElement("canvas"), AR = o.ar || 1340 / 753, fx = o.fx === undefined ? .5 : o.fx, fy = o.fy === undefined ? .5 : o.fy; let S = [1, 1], O = [0, 0]; cv.setAttribute("aria-hidden", "true"); cv.style.cssText = "position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .6s";
    const im = document.createElement("img"); im.src = o.img; im.alt = ""; im.style.cssText = `position:absolute;inset:0;width:100%;height:100%;object-fit:cover`; box.prepend(im); im.after(cv);
    /* какая часть картинки видна: как object-fit: cover, плюс запас 4 % под сдвиг */
    function fit() { const w = box.clientWidth || 1, h = box.clientHeight || 1, a = w / h; S = a > AR ? [1, AR / a] : [a / AR, 1]; const k = gl ? .955 : 1; S = [S[0] * k, S[1] * k]; O = [Math.max(0, Math.min(1 - S[0], fx - S[0] / 2)), Math.max(0, Math.min(1 - S[1], fy - S[1] / 2))]; im.style.objectPosition = `${S[0] < .999 ? O[0] / (1 - S[0]) * 100 : 50}% ${S[1] < .999 ? O[1] / (1 - S[1]) * 100 : 50}%`; const d = Math.min(1.75, devicePixelRatio || 1); if (gl && (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d))) { cv.width = Math.round(w * d); cv.height = Math.round(h * d) } o.at && o.at(pos) }
    const pos = (x, y, z) => { const k = (z || .5) - .35; return [(x + mx * k - O[0]) / S[0], (y + my * k - O[1]) / S[1]] };
    const mv = e => { const r = box.getBoundingClientRect(); tx = ((e.clientX - r.left) / r.width - .5) * -.034; ty = ((e.clientY - r.top) / r.height - .5) * -.02; last = performance.now() };
    const ro = new ResizeObserver(fit); ro.observe(box); fit();
    const io = new IntersectionObserver(e => { vis = e[0].isIntersecting; if (vis && gl && !raf) raf = requestAnimationFrame(loop) }); io.observe(box); addEventListener("pointermove", mv, { passive: true });
    /* поверх открыта игра — не рисуем: раз в секунду смотрим, видна ли середина картинки */
    let cn = 0, cov = false; const under = () => { const r = box.getBoundingClientRect(), y = Math.max(4, Math.min(innerHeight - 4, r.top + r.height / 2)), e = document.elementFromPoint(r.left + r.width / 2, y); return !!e && !box.contains(e) && e !== box };
    let U = null; function loop(n) { raf = 0; if (dead || !vis || document.hidden) return; if (n - cn > 900) { cn = n; cov = under() } if (cov) { setTimeout(() => { if (!raf && !dead) raf = requestAnimationFrame(loop) }, 700); return } if (n - pr < 30) { raf = requestAnimationFrame(loop); return } pr = n; const s = n / 1000; if (n - last > 2500) { tx = Math.sin(s * .32) * .017; ty = Math.cos(s * .23) * .006 } mx += (tx - mx) * .08; my += (ty - my) * .08; gl.viewport(0, 0, cv.width, cv.height); gl.uniform2f(U.m, mx, my); gl.uniform2f(U.s, S[0], S[1]); gl.uniform2f(U.o, O[0], O[1]); gl.uniform2f(U.r, cv.width, cv.height); gl.uniform1f(U.t, s % 3600); gl.drawArrays(gl.TRIANGLES, 0, 3); o.at && o.at(pos); raf = requestAnimationFrame(loop) }
    const wake = () => { if (!document.hidden && gl && !raf) raf = requestAnimationFrame(loop) }; document.addEventListener("visibilitychange", wake);
    if (!calm()) Promise.all([img(o.img), img(o.depth)]).then(([a, b]) => { if (dead) return; const g = cv.getContext("webgl", { antialias: false, alpha: false, powerPreference: "low-power" }); if (!g) return; const sh = (t, s) => { const x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(x)); return x }, P = g.createProgram(); g.attachShader(P, sh(g.VERTEX_SHADER, VS)); g.attachShader(P, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(P); g.useProgram(P);
      g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); const l = g.getAttribLocation(P, "p"); g.enableVertexAttribArray(l); g.vertexAttribPointer(l, 2, g.FLOAT, false, 0, 0);
      [a, b].forEach((q, i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, q); g.uniform1i(g.getUniformLocation(P, i ? "D" : "I"), i) });
      U = {}; ["m", "s", "o", "r", "t"].forEach(k => U[k] = g.getUniformLocation(P, k)); gl = g; fit(); cv.style.opacity = 1; raf = requestAnimationFrame(loop) }).catch(e => { gl = null; console.warn("scene3:", e && e.message); fit() });
    return { stop() { dead = 1; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); removeEventListener("pointermove", mv); document.removeEventListener("visibilitychange", wake) }, pos, get gl() { return !!gl } } }
  window.SdScene = { mount };
})();
