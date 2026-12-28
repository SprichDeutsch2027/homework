/* Sprich Deutsch · 3D-городок (27.12.2026) — строитель: модели (KayKit, CC0), склейка неподвижного, снег и тёплый свет в вершинах, дома с настоящими дверями и окнами.
   Всё неподвижное склеено по материалам: на экране десятки вызовов отрисовки, а не тысячи — городок идёт и на телефоне. */
import * as T from "./three.js";
export const V = (x, y, z) => new T.Vector3(x, y, z), rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647 })();
export const NIGHT = "#3B4486", U = { time: { value: 0 } };
export const PK = {}, SOL = [];            /* SOL — стены и предметы: {x0,x1,z0,z1,b} (b — закрывает вид) */
export const OPT = { snow: true };          /* снег сверху — только зимний город */
export const LIGHTS = [];                  /* тёплые огни, «запекаются» в вершины: {p,c,r} */
export const sol = (x0, x1, z0, z1, b) => { const o = { x0: Math.min(x0, x1), x1: Math.max(x0, x1), z0: Math.min(z0, z1), z1: Math.max(z0, z1), b: !!b }; SOL.push(o); return o };

/* материал неподвижного мира: снег сверху (по нормали), тёплый свет и горящие окна — в вершинах */
export function worldMat(o, snow) {
  const m = new T.MeshLambertMaterial(o);
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec4 glow;varying vec4 vG;varying vec3 vN2;varying vec3 vP2;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvG=glow;vN2=normal;vP2=position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec4 vG;varying vec3 vN2;varying vec3 vP2;float h2(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}")
      .replace("#include <color_fragment>", "#include <color_fragment>\n" + (snow ? "{float n=normalize(vN2).y+" + (snow > 1 ? "(ns(vec2(vP2.x+vP2.z,vP2.y*1.5)*1.5)-.5)*.4+(ns(vP2.xz*6.)-.5)*.08;" : "(ns(vP2.xz*1.7)-.5)*.34+(ns(vP2.xz*6.)-.5)*.12;") + "diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.91,1.),smoothstep(" + (snow > 1 ? ".36,.52" : ".62,.8") + ",n)*(1.-step(.005,vG.a)));}" : ""))
      .replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vG.rgb;if(vG.a>.02)totalEmissiveRadiance+=vG.a*vec3(1.,.62,.24);");
  };
  m.customProgramCacheKey = () => "w" + (snow ? +snow : 0); return m;
}
const groups = {}, MATS = {};
const G = g => groups[g] || (groups[g] = { by: {}, o: new T.Group() });
function bake(pos, nor, n, out, isWin, inside) {
  const g = new Float32Array(n * 4), p = V(), q = V(), l = V();
  for (let i = 0; i < n; i++) {
    p.fromArray(pos, i * 3); q.fromArray(nor, i * 3); let r = 0, gg = 0, b = 0;
    for (const L of LIGHTS) { if (!!L.in !== !!inside) continue; l.copy(L.p).sub(p); const d = l.length(); if (d > L.r) continue; const k = Math.max(0, q.dot(l) / (d || 1) * .8 + .2) * (1 - d / L.r) ** 2 * L.k; r += k * L.c.r; gg += k * L.c.g; b += k * L.c.b }
    g[i * 4] = r; g[i * 4 + 1] = gg; g[i * 4 + 2] = b; g[i * 4 + 3] = isWin ? isWin[i] : 0;
  }
  return g;
}
function flat(mesh, m4) {   /* копия сетки в обычных числах и в мировых координатах */
  const g = mesh.geometry, P = g.attributes.position, N = g.attributes.normal, Uv = g.attributes.uv, n = P.count, p = new Float32Array(n * 3), q = new Float32Array(n * 3), uv = new Float32Array(n * 2), a = V(), nm = new T.Matrix3().getNormalMatrix(m4);
  for (let i = 0; i < n; i++) { a.fromBufferAttribute(P, i).applyMatrix4(m4).toArray(p, i * 3); a.fromBufferAttribute(N, i).applyMatrix3(nm).normalize().toArray(q, i * 3); if (Uv) { uv[i * 2] = Uv.getX(i); uv[i * 2 + 1] = Uv.getY(i) } }
  const ix = g.index ? Array.from(g.index.array) : [...Array(n).keys()]; if (m4.determinant() < 0) for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]];
  return { p, q, uv, ix, n };
}
/* модель: файл рядом или из window.SD_PACK (страница-образец, где модели лежат одним файлом) */
export const glb = (base, n) => { const L = new T.GLTFLoader(), q = window.SD_PACK && window.SD_PACK[n]; return q ? L.parseAsync(q, "") : L.loadAsync(base + n + ".glb") };
export async function loadPacks(base, names, on) {
  let k = 0;
  await Promise.all(names.map(async n => { const g = await glb(base, n); PK[n] = g; g.map = null; g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if (o.isMesh && o.material.map) { g.map = o.material.map; g.map.colorSpace = T.SRGBColorSpace } }); on && on(++k / names.length) }));
}
/* модель в неподвижный мир; win — доля горящих окон */
export function put(pack, name, x, y, z, ry = 0, s = 1, o = {}) {
  const src = PK[pack].scene.getObjectByName("@" + name) || PK[pack].scene.children.find(c => c.name.replace(/^@/, "") === name); if (!src) throw new Error("нет модели " + name);
  const M = new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(o.rx || 0, ry, o.rz || 0)), Array.isArray(s) ? V(...s) : V(s, s, s)), inv = src.matrixWorld.clone().invert(), g = G(o.g || "out"), L = g.by[pack] || (g.by[pack] = []);
  src.traverse(m => {
    if (!m.isMesh || (o.skip && o.skip.test(m.name))) return; const f = flat(m, M.clone().multiply(inv).multiply(m.matrixWorld));
    if (o.win) { const w = new Float32Array(f.n), seed = {}; for (let i = 0; i < f.n; i++) if (Math.abs(f.q[i * 3 + 1]) < .5 && o.glass(f.uv[i * 2], f.uv[i * 2 + 1])) { const c = [f.p[i * 3], f.p[i * 3 + 1], f.p[i * 3 + 2]].map(v => Math.round(v / 1.6)).join(); if (!(c in seed)) seed[c] = rnd() < o.win ? .5 + rnd() * .3 : 0; w[i] = seed[c] } f.w = w }
    if (o.ns) f.w = new Float32Array(f.n).fill(.01);
    L.push(f);
  });
  if (o.sol) { const c = o.sol; sol(x - c[0], x + c[0], z - c[1], z + c[1], c[2]) }
}
/* подвижная копия модели */
export function obj(pack, name, s = 1) { const src = PK[pack].scene.children.find(c => c.name.replace(/^@/, "") === name), o = src.clone(true); const g = new T.Group(); o.position.set(0, 0, 0); g.add(o); g.scale.setScalar(s); g.traverse(m => { if (m.isMesh) m.material = MOB[pack] || (MOB[pack] = new T.MeshLambertMaterial({ map: PK[pack].map })) }); return g }
const MOB = {};
/* свои коробки и крыши: цвет — в вершинах */
export function box(x0, x1, y0, y1, z0, z1, col, o = {}) {
  const w = x1 - x0, h = y1 - y0, d = z1 - z0, st = o.st || 1.6, k = v => Math.max(1, Math.min(24, Math.ceil(v / st))), g = new T.BoxGeometry(w, h, d, k(w), k(h), k(d)); let m = new T.Matrix4().makeTranslation((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); if (o.m) m = o.m.clone().multiply(m); own(g, m, col, o);
}
export function own(g, m, col, o = {}) {
  const f = flat({ geometry: g }, m), c = new T.Color(col), a = new Float32Array(f.n * 3); for (let i = 0; i < f.n; i++) { const v = 1 + (o.v ? (rnd() - .5) * o.v : 0); a[i * 3] = c.r * v; a[i * 3 + 1] = c.g * v; a[i * 3 + 2] = c.b * v } f.c = a; if (o.e) f.w = new Float32Array(f.n).fill(o.e); const G0 = G(o.g || "out"); (G0.by.own || (G0.by.own = [])).push(f);
}
export function finish(scene) {
  for (const [n, g] of Object.entries(groups)) {
    const inside = n !== "out";
    for (const [k, L] of Object.entries(g.by)) {
      const N = L.reduce((a, f) => a + f.n, 0), I = L.reduce((a, f) => a + f.ix.length, 0), p = new Float32Array(N * 3), q = new Float32Array(N * 3), uv = new Float32Array(N * 2), gl = new Float32Array(N * 4), c = k === "own" ? new Float32Array(N * 3) : null, ix = new Uint32Array(I); let a = 0, b = 0;
      for (const f of L) { p.set(f.p, a * 3); q.set(f.q, a * 3); uv.set(f.uv, a * 2); if (c) c.set(f.c, a * 3); gl.set(bake(f.p, f.q, f.n, null, f.w, inside), a * 4); for (let i = 0; i < f.ix.length; i++) ix[b + i] = f.ix[i] + a; a += f.n; b += f.ix.length }
      const ge = new T.BufferGeometry(); ge.setAttribute("position", new T.BufferAttribute(p, 3)); ge.setAttribute("normal", new T.BufferAttribute(q, 3)); ge.setAttribute("glow", new T.BufferAttribute(gl, 4)); if (c) ge.setAttribute("color", new T.BufferAttribute(c, 3)); else ge.setAttribute("uv", new T.BufferAttribute(uv, 2)); ge.setIndex(new T.BufferAttribute(ix, 1));
      const key = k + inside, mat = MATS[key] || (MATS[key] = worldMat(k === "own" ? { vertexColors: true } : { map: PK[k].map }, !inside && (OPT.snow === 2 ? (k === "dorf" || k === "stadt") && 2 : OPT.snow))), m = new T.Mesh(ge, mat); m.castShadow = !inside; m.receiveShadow = !inside; g.o.add(m);
    }
    g.by = {}; scene.add(g.o);
  }
  return Object.fromEntries(Object.entries(groups).map(([k, g]) => [k, g.o]));
}
/* дом, в который можно войти. side: на какой стене дверь (w/e/n/s), holes: {сторона:[{a,b,y0,y1,door}]} */
export function house(o) {
  const { x0, x1, z0, z1, h = 4, g, out = "#EFE4D0", inA, inB, roof = "#A8443A", beam = "#6E4530" } = o, t = .34;
  const wall = (side, H) => {
    const hor = side === "n" || side === "s", c = side === "n" ? z0 : side === "s" ? z1 : side === "w" ? x0 : x1, sg = side === "n" || side === "w" ? 1 : -1, A = hor ? x0 : z0, B = hor ? x1 : z1, cuts = (H || []).slice().sort((p, q) => p.a - q.a), P = [];
    let a = A; for (const k of cuts) { P.push([a, k.a, 0, h]); if (k.y0 > 0) P.push([k.a, k.b, 0, k.y0, 1]); P.push([k.a, k.b, k.y1, h, 2]); a = k.b } P.push([a, B, 0, h]);
    const bx = (a, b, y0, y1, d0, d1, col, oo) => hor ? box(a, b, y0, y1, Math.min(c + sg * d0, c + sg * d1), Math.max(c + sg * d0, c + sg * d1), col, oo) : box(Math.min(c + sg * d0, c + sg * d1), Math.max(c + sg * d0, c + sg * d1), y0, y1, a, b, col, oo);
    for (const [a, b, y0, y1, k] of P) { if (b - a < .02) continue; bx(a, b, y0, y1, 0, t / 2, out); if (y0 < 1.3) bx(a, b, y0, Math.min(1.3, y1), t / 2, t, inA, { g }); if (y1 > 1.3) bx(a, b, Math.max(1.3, y0), y1, t / 2, t, inB, { g }); if (k !== 2) hor ? sol(a, b, c, c + sg * t, !k) : sol(c, c + sg * t, a, b, !k) }
    /* фахверк снаружи */
    const e = -.09, bb = (a, b, y0, y1) => bx(a, b, y0, y1, e, .02, beam, { v: .08 }); for (const [a, b, y0, y1] of [[A, B, 0, .34], [A, B, h - .3, h], [A - .05, A + .3, 0, h], [B - .3, B + .05, 0, h]]) { if (y0 === 0 && y1 < 1) { let q = a; for (const k of cuts) if (k.y0 === 0) { bb(q, k.a, y0, y1); q = k.b } bb(q, b, y0, y1) } else bb(a, b, y0, y1) }
    for (const k of cuts) { bb(k.a - .22, k.a, k.y0, k.y1 + .2); bb(k.b, k.b + .22, k.y0, k.y1 + .2); bb(k.a - .22, k.b + .22, k.y1, k.y1 + .22); if (k.y0) bx(k.a - .3, k.b + .3, k.y0 - .16, k.y0, -.22, .4, beam) }
    a = A + .3; for (const k of [...cuts, { a: B - .3 }]) { const w = k.a - .22 - a; if (w > 1.7) { const L = Math.min(w, 2.6), n = Math.hypot(L, 2.2), an = Math.atan2(2.2, L), dir = rnd() < .5 ? 1 : -1, cx = a + w / 2, m = new T.Matrix4().compose(hor ? V(cx, 2.05, c + sg * e / 2) : V(c + sg * e / 2, 2.05, cx), new T.Quaternion().setFromEuler(hor ? new T.Euler(0, 0, an * dir) : new T.Euler(an * dir, 0, 0)), V(1, 1, 1)); hor ? box(-n / 2, n / 2, -.12, .12, -.05, .05, beam, { m }) : box(-.05, .05, -.12, .12, -n / 2, n / 2, beam, { m }) } a = (k.b || 0) + .22 }
  };
  for (const s of ["n", "s", "w", "e"]) wall(s, (o.holes || {})[s]);
  /* пол из досок, потолок с балками */
  for (let x = x0 + t, i = 0; x < x1 - t - .01; x += .8, i++) box(x, Math.min(x + .78, x1 - t), -.05, .06, z0 + t, z1 - t, o.floor || "#A9713F", { g, v: 0, st: 1.4 });
  box(x0 + t, x1 - t, h - .02, h + .1, z0 + t, z1 - t, o.ceil || "#F0E3CC", { g }); for (let z = z0 + 2; z < z1 - 1; z += 2.6) box(x0 + t, x1 - t, h - .3, h, z, z + .3, beam, { g });
  /* крыша: конёк вдоль z */
  const W = (x1 - x0) / 2, cx = (x0 + x1) / 2, R = o.rise || 4.2, an = Math.atan2(R, W), L = Math.hypot(W, R) + .9;
  for (const s of [-1, 1]) for (let z = z0 - .8, i = 0; z < z1 + .79; z += .92, i++) { const lift = (i % 3) * .05, m = new T.Matrix4().compose(V(cx, h + R + .1 + lift, z + .46), new T.Quaternion().setFromEuler(new T.Euler(0, 0, -s * an)), V(1, 1, 1)); box(s > 0 ? 0 : -L, s > 0 ? L : 0, -.16, .06, -.46, .46, roof, { m, v: .1 }) }
  for (const z of [z0, z1]) { const S = new T.Shape(); S.moveTo(-W, 0); S.lineTo(W, 0); S.lineTo(0, R); const ge = new T.ExtrudeGeometry(S, { depth: .16, bevelEnabled: false }); own(ge, new T.Matrix4().makeTranslation(cx, h, z === z0 ? z0 : z1 - .16), out); const f = z === z0 ? z0 - .09 : z1; box(cx - .15, cx + .15, h, h + R - .4, f, f + .09, beam); box(cx - W * .62, cx + W * .62, h + R * .36, h + R * .36 + .26, f, f + .09, beam); box(cx - .7, cx + .7, h + R * .42 + .1, h + R * .42 + 1.2, f - .01, f + .1, "#FFD27A", { e: .9 }); box(cx - .06, cx + .06, h + R * .42 + .1, h + R * .42 + 1.2, f - .04, f + .13, beam) }
  box(cx + W * .45, cx + W * .45 + .9, h + 1, h + R + 1, z0 + 1.6, z0 + 2.5, "#7C6A66", { v: .15, st: .5 });
}
/* рисованные плитки: снег и брусчатка */
function cv(w, f) { const c = document.createElement("canvas"); c.width = c.height = w; f(c.getContext("2d"), w); return c }
const tex = c => { const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t };
/* верх площадки для станций: брусчатка, доски, плитка, сетка */
const TOP = {
  stein: (x, w) => { x.fillStyle = "#C9BFB2"; x.fillRect(0, 0, w, w); const n = 8, s = w / n; for (let j = 0; j < n; j++) for (let i = -1; i <= n; i++) { const q = 170 + (((i + n) % n) * 37 + j * 53) % 40; x.fillStyle = `rgb(${q + 14},${q + 4},${q - 8})`; x.beginPath(); x.roundRect(i * s + j % 2 * s / 2 + 3, j * s + 3, s - 6, s - 6, 10); x.fill() } },
  holz: (x, w) => { for (let j = 0; j < 8; j++) { const q = 160 + j * 31 % 34; x.fillStyle = `rgb(${q + 20},${q - 28},${q - 78})`; x.fillRect(0, j * w / 8, w, w / 8 - 3); x.fillStyle = "rgba(90,50,20,.16)"; for (let i = 0; i < 7; i++) x.fillRect((i * 97 + j * 61) % w, j * w / 8 + 8 + i * 7 % 44, 70 + i * 13, 2); x.fillStyle = "rgba(70,36,16,.55)"; x.fillRect(0, (j + 1) * w / 8 - 3, w, 3); x.fillRect((j * 173) % w, j * w / 8, 3, w / 8) } },
  fliesen: (x, w) => { x.fillStyle = "#C7D3E0"; x.fillRect(0, 0, w, w); for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { x.fillStyle = (i + j) % 2 ? "#F4F7FB" : "#E3EAF3"; x.fillRect(i * w / 4 + 2, j * w / 4 + 2, w / 4 - 4, w / 4 - 4) } },
  netz: (x, w) => { x.fillStyle = "#1E2553"; x.fillRect(0, 0, w, w); x.strokeStyle = "#4FC3D9"; x.lineWidth = 4; for (let i = 0; i < 4; i++) { x.strokeRect(i * w / 4, 0, w / 4, w); x.strokeRect(0, i * w / 4, w, w / 4) } }
};
export function ground(paint, kind) {
  const snow = kind ? tex(cv(256, (x, w) => { x.fillStyle = kind[0]; x.fillRect(0, 0, w, w); for (let i = 0; i < 1100; i++) { const r = 2 + rnd() * 10, a = rnd() * w, b = rnd() * w; x.globalAlpha = .13; x.fillStyle = kind[1][i % kind[1].length]; for (const dx of [-w, 0, w]) for (const dy of [-w, 0, w]) { x.beginPath(); x.ellipse(a + dx, b + dy, r, r * .5, i, 0, 7); x.fill() } } x.globalAlpha = 1 })) : tex(cv(256, (x, w) => { x.fillStyle = "#DCE6F7"; x.fillRect(0, 0, w, w); for (let i = 0; i < 900; i++) { const r = 3 + rnd() * 16, a = rnd() * w, b = rnd() * w; x.fillStyle = `rgba(${rnd() < .5 ? "255,255,255" : "176,194,228"},.07)`; for (const dx of [-w, 0, w]) for (const dy of [-w, 0, w]) { x.beginPath(); x.ellipse(a + dx, b + dy, r, r * .6, 0, 0, 7); x.fill() } } for (let i = 0; i < 160; i++) { x.fillStyle = "rgba(255,255,255,.9)"; x.fillRect(rnd() * w, rnd() * w, 1.2, 1.2) } }));
  const cob = kind ? tex(cv(512, TOP[kind[2]])) : tex(cv(512, (x, w) => { x.fillStyle = "#CBD6EA"; x.fillRect(0, 0, w, w); const n = 10, s = w / n; for (let j = 0; j < n; j++) for (let i = -1; i <= n; i++) { const ox = j % 2 * s / 2, g = 92 + rnd() * 46 | 0, a = 2.5 + rnd() * 2, X = i * s + ox + a, Y = j * s + a, W = s - a * 2 + rnd() * 2, H = s - a * 2; const ii = (i + n) % n; x.fillStyle = `rgb(${84 + (ii * 37 + j * 53) % 40},${82 + (ii * 37 + j * 53) % 40},${104 + (ii * 37 + j * 53) % 40})`; x.beginPath(); x.roundRect(X, Y, s - 7, H, 11); x.fill(); x.fillStyle = "rgba(255,255,255,.10)"; x.beginPath(); x.roundRect(X + 3, Y + 3, s - 16, H * .35, 8); x.fill() } }));
  const S = 160, mask = cv(1024, (x, w) => { x.fillStyle = "#000"; x.fillRect(0, 0, w, w); x.globalCompositeOperation = "lighter"; x.setTransform(w / S, 0, 0, w / S, w / 2, w / 2); paint(x) }), mt = new T.CanvasTexture(mask); mt.flipY = false;
  const m = new T.MeshLambertMaterial({ map: snow });
  m.onBeforeCompile = s => { s.uniforms.tC = { value: cob }; s.uniforms.tM = { value: mt }; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vW;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvW=position.xz;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec2 vW;uniform sampler2D tC;uniform sampler2D tM;").replace("#include <map_fragment>", `vec3 mk=texture2D(tM,vW/${S}.+.5).rgb;vec3 sn=texture2D(map,vW*.21).rgb*(.9+.2*texture2D(map,vW*.031).g);vec3 cb=texture2D(tC,vW*.17).rgb;float nn=texture2D(map,vW*.09).g;diffuseColor.rgb*=mix(sn,cb,smoothstep(.35,.62,mk.r+${kind ? '0.' : '(nn-.86)*1.6'}));diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.05,.055,.085)+cb.r*.012,vec3(.62,.66,.78),smoothstep(.4,.6,mk.r)*.8),smoothstep(.4,.6,mk.b+(nn-.86)*2.));`).replace("#include <emissivemap_fragment>", "totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.6,.26)*mk.g*2.1;") };
  const ge = new T.PlaneGeometry(S, S).rotateX(-Math.PI / 2), me = new T.Mesh(ge, m); me.receiveShadow = true; return me;
}
export function glowTex() { const c = cv(128, (x, w) => { const g = x.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.18, "rgba(255,236,190,.62)"); g.addColorStop(.5, "rgba(255,190,100,.16)"); g.addColorStop(1, "rgba(255,170,80,0)"); x.fillStyle = g; x.fillRect(0, 0, w, w) }); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t }
