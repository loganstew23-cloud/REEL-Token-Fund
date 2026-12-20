// Realistic nature pieces (L9) that sit with the toon cast:
//   makeSkyDome(T, { r, sun, zenith, horizon, cover }) -> mesh (shader sky: Rayleigh-like gradient, sun + Mie glow,
//     drifting lit fbm cumulus with self-shadow and horizon fade). Call dome.update(t). fog-free, renderOrder -10.
//   makeRidges(T, { cx, cz, r0, r1, h, haze, seed, arc }) -> mesh (ridged-noise mountain ring, grass->rock->snow by height
//     and slope, atmospheric perspective baked into vertex colours, fog-free).
//   grassClumps(T, u, pts, { n, h, k, root, tipA, tipB }) -> InstancedMesh of 9-blade curved clumps, root-to-tip colour gradient (colours: savanna gold etc.), wind sway.
//   groundDetailTex(T) -> tiling grass/soil detail map (multiply over vertex colours).
import { fbm } from './terrain.js';
import { sway } from './toon.js';

const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const NOISE = `float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hh(i), hh(i + vec2(1, 0)), f.x), mix(hh(i + vec2(0, 1)), hh(i + vec2(1, 1)), f.x), f.y); }
  float fb(vec2 p){ float s = 0., a = 0.5; for (int i = 0; i < 6; i++) { s += a * vn(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }`;
export function makeSkyDome(T, o = {}) {
  const u = { uT: { value: 0 }, sun: { value: new T.Vector3(...(o.sun ?? [0.5, 0.35, -0.8])).normalize() }, zen: { value: new T.Color(o.zenith ?? '#2a66d8') }, hor: { value: new T.Color(o.horizon ?? '#cfe6ff') },
    warm: { value: new T.Color(o.warm ?? '#ffe2b8') }, cover: { value: o.cover ?? 0.5 } };
  const m = new T.Mesh(new T.SphereGeometry(o.r ?? 1400, 64, 32), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: u,
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float uT, cover; uniform vec3 sun, zen, hor, warm; varying vec3 vD; ${NOISE}
      void main(){ vec3 d = normalize(vD); float h = max(d.y, 0.);
        vec3 sky = mix(hor, zen, pow(h, 0.45)); float s = max(dot(d, sun), 0.);
        sky = mix(sky, warm, exp(-h * 9.) * 0.55 * (0.4 + 0.6 * s));
        sky += vec3(1., 0.9, 0.7) * (pow(s, 8.) * 0.16 + pow(s, 64.) * 0.22 + pow(s, 900.) * 0.4) + vec3(1., 0.97, 0.88) * 0.85 * smoothstep(0.9988, 0.9992, s);
        if (d.y > 0.0) { vec2 p = d.xz / (d.y + 0.08) * 1.6 + vec2(uT * 0.012, uT * 0.004);
          float n = fb(p * 1.3); float c = smoothstep(1. - cover - 0.05, 1. - cover + 0.25, n);
          float n2 = fb(p * 1.3 + sun.xz * 0.08); float lit = clamp(0.55 + (n - n2) * 6., 0., 1.);
          vec3 cc = mix(vec3(0.62, 0.68, 0.8), vec3(1.), lit); cc += warm * pow(s, 4.) * 0.25 * (1. - c * 0.5);
          float fade = smoothstep(0.0, 0.18, d.y); sky = mix(sky, cc, c * fade * 0.95); }
        if (d.y < 0.) sky = mix(hor, hor * 0.92, min(1., -d.y * 4.));
        gl_FragColor = vec4(min(sky, vec3(1.)), 1.); }` }));
  m.renderOrder = -10; m.frustumCulled = false; m.update = (t) => (u.uT.value = t); return m;
}

export function makeRidges(T, o = {}) {
  const cx = o.cx ?? 0, cz = o.cz ?? 0, r0 = o.r0 ?? 80, r1 = o.r1 ?? 200, hm = o.h ?? 60, seed = o.seed ?? 3, A = o.arc ?? [0, Math.PI * 2];
  const NA = o.na ?? 360, NR = o.nr ?? 48; const pos = [], col = [], idx = [];
  const haze = new T.Color(o.haze ?? '#c8dcf2'), grass = new T.Color(o.grass ?? '#5f8f45'), rock = new T.Color(o.rock ?? '#7d7a76'), snow = new T.Color('#f4f8ff'), c = new T.Color();
  const hf = (a, r) => { const x = Math.cos(a) * r, z = Math.sin(a) * r; const k = (r - r0) / (r1 - r0);
    let n = 0, amp = 1, f = o.freq ?? 0.012; for (let i = 0; i < 5; i++) { const v = 1 - Math.abs(fbm(x * f + seed * 7, z * f - seed * 3, 1) * 2 - 1); n += v * v * amp; amp *= 0.5; f *= 2.1; }
    return hm * n * 0.55 * Math.min(1, k * 3.5) * (0.6 + 0.4 * Math.sin(k * Math.PI)) - 2; };
  for (let j = 0; j <= NR; j++) for (let i = 0; i <= NA; i++) { const a = A[0] + (A[1] - A[0]) * i / NA, r = r0 + (r1 - r0) * (j / NR) ** 1.2; const y = hf(a, r); pos.push(cx + Math.cos(a) * r, y, cz + Math.sin(a) * r);
    const sl = Math.abs(hf(a, r + 2) - y) + Math.abs(hf(a + 0.01, r) - y); const hk = y / hm;
    c.copy(grass).lerp(rock, Math.min(1, Math.max(0, (hk - 0.18) * 3 + sl * 0.15))); if (hk > 0.48 && sl < 2.5) c.lerp(snow, Math.min(1, (hk - 0.48) * 5));
    c.offsetHSL(0, 0, (H(i, j) - 0.5) * 0.04); c.lerp(haze, Math.min(0.85, 0.25 + ((r - r0) / (r1 - r0)) * 0.6)); col.push(c.r, c.g, c.b); }
  for (let j = 0; j < NR; j++) for (let i = 0; i < NA; i++) { const a = j * (NA + 1) + i, b = a + NA + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
  const m = new T.Mesh(g, new T.MeshLambertMaterial({ vertexColors: true, fog: false, side: T.DoubleSide })); m.receiveShadow = false; return m;
}

export function grassClumps(T, u, pts, o = {}) {
  const parts = [], hgt = o.h ?? 0.28;
  for (let b = 0; b < 9; b++) { const a = b / 9 * Math.PI * 2 + H(b, 1), lean = 0.25 + H(b, 2) * 0.35, h = hgt * (0.6 + H(b, 3) * 0.6), w = 0.022 + H(b, 4) * 0.012; const SEG = 5;
    const geo = new T.PlaneGeometry(w, h, 1, SEG); geo.translate(0, h / 2, 0); const p = geo.attributes.position; const cl = [];
    for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = y / h; p.setX(i, p.getX(i) * (1 - k * 0.92)); p.setZ(i, k * k * lean * h * 1.4); const cc = new T.Color(o.root ?? '#2f6a1e').lerp(new T.Color(H(b, 5) > 0.5 ? (o.tipA ?? '#b8e06a') : (o.tipB ?? '#8fcf4a')), k); cl.push(cc.r, cc.g, cc.b); }
    geo.setAttribute('color', new T.Float32BufferAttribute(cl, 3)); geo.rotateY(a); geo.translate(Math.cos(a) * 0.03, 0, Math.sin(a) * 0.03); parts.push(geo); }
  const merged = mergeAll(T, parts); merged.computeVertexNormals();
  const mat = sway(new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide }), u, o.k ?? 1.1);
  const n = pts.length; const im = new T.InstancedMesh(merged, mat, n); const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), s = new T.Vector3();
  pts.forEach(([x, y, z], i) => { const sc = 0.7 + H(i, 9) * 0.7; im.setMatrixAt(i, m4.compose(v.set(x, y - 0.01, z), q.setFromEuler(e.set(0, H(i, 8) * 6.28, 0)), s.set(sc, sc * (0.8 + H(i, 7) * 0.5), sc))); });
  im.receiveShadow = true; return im;
}
function mergeAll(T, gs) { const out = new T.BufferGeometry(); const ps = gs.map((g) => g.toNonIndexed()); for (const k of ['position', 'color']) { const n = ps.reduce((s, g) => s + g.attributes[k].array.length, 0), arr = new Float32Array(n); let off = 0; for (const g of ps) { arr.set(g.attributes[k].array, off); off += g.attributes[k].array.length; } out.setAttribute(k, new T.BufferAttribute(arr, 3)); } return out; }

export function groundDetailTex(T) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#d8d8d8'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) { const px = H(i, 1) * 512, py = H(i, 2) * 512, l = 4 + H(i, 3) * 9, a = -Math.PI / 2 + (H(i, 4) - 0.5) * 0.9; const v = 170 + H(i, 5) * 85;
    x.strokeStyle = `rgb(${v * 0.92},${v},${v * 0.85})`; x.lineWidth = 1 + H(i, 6) * 1.5; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); }
  for (let i = 0; i < 600; i++) { x.fillStyle = `rgba(90,70,40,${0.08 + H(i, 7) * 0.12})`; x.beginPath(); x.arc(H(i, 8) * 512, H(i, 9) * 512, 2 + H(i, 10) * 6, 0, 7); x.fill(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 16; return t;
}

// ---- realistic trees (L9 #2): vertex-coloured Lambert, many leaf clusters, branches, crown AO; instanced by forest()
//   treeGeo(T, 'oak' | 'pine' | 'bush', seed) -> BufferGeometry (position, normal, color), base at y=0, ~2.6 tall (bush ~0.6)
//   forest(T, items[{x,y,z,s,kind,rot}], { shadow }) -> Group of InstancedMeshes (3 seeded variants per kind)
const lerpC = (T, a, b, k) => new T.Color(a).lerp(new T.Color(b), Math.max(0, Math.min(1, k)));
function paint(T, g, fn) { g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position, n = g.attributes.normal, cl = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const c = fn(p.getX(i), p.getY(i), p.getZ(i), n ? n.getY(i) : 0, i); cl[i * 3] = c.r; cl[i * 3 + 1] = c.g; cl[i * 3 + 2] = c.b; }
  g.setAttribute('color', new T.BufferAttribute(cl, 3)); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); return g; }
function sphereN(g, cx, cy, cz) { const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { const x = p.getX(i) - cx, y = p.getY(i) - cy, z = p.getZ(i) - cz, l = Math.hypot(x, y, z) || 1; n.setXYZ(i, x / l, y / l, z / l); } return g; }
function bumpy(T, g, amp, seed) { const p = g.attributes.position; const v = new T.Vector3(); const cache = new Map();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const key = `${v.x.toFixed(4)},${v.y.toFixed(4)},${v.z.toFixed(4)}`; let k = cache.get(key);
    if (k === undefined) { k = 1 + (H(v.x * 9 + seed, v.y * 7 + v.z * 5) - 0.5) * amp; cache.set(key, k); } p.setXYZ(i, v.x * k, v.y * k, v.z * k); } g.computeVertexNormals(); return g; }
function mergeG(T, gs) { const out = new T.BufferGeometry(); for (const k of ['position', 'normal', 'color']) { const n = gs.reduce((s, g) => s + g.attributes[k].array.length, 0), arr = new Float32Array(n); let off = 0;
  for (const g of gs) { arr.set(g.attributes[k].array, off); off += g.attributes[k].array.length; } out.setAttribute(k, new T.BufferAttribute(arr, 3)); } return out; }
export function treeGeo(T, kind = 'oak', seed = 1) {
  const R = (k) => H(seed * 13.7 + k, k * 3.1 + seed), parts = [];
  const bark = (g) => paint(T, g, (x, y, z, ny, i) => lerpC(T, '#3a2618', '#6e5038', 0.4 + (H(i, seed) - 0.5) * 0.5 + y * 0.1));
  const limb = (a, b, r0, r1) => { const d = new T.Vector3().subVectors(b, a); const g = new T.CylinderGeometry(r1, r0, d.length(), 7, 1, true); g.translate(0, d.length() / 2, 0);
    g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.clone().normalize())); g.translate(a.x, a.y, a.z); parts.push(bark(g)); };
  if (kind === 'pine') {
    const h = 2.7 + R(1) * 0.5; limb(new T.Vector3(0, -0.1, 0), new T.Vector3(0, h * 0.9, 0), 0.09, 0.02);
    const tiers = 11; for (let k = 0; k < tiers; k++) { const u = k / (tiers - 1), y = 0.45 + u * (h - 0.75), r = (1 - u) * 0.85 + 0.12, th = 0.5 - u * 0.15;
      const g = new T.ConeGeometry(r, th, 14, 2, true); const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) { const yy = p.getY(i); if (yy < -th / 2 + 0.01) { const a = Math.atan2(p.getZ(i), p.getX(i)), j = 0.8 + H(Math.round(a * 10) + k * 31, seed) * 0.45; p.setX(i, p.getX(i) * j); p.setZ(i, p.getZ(i) * j); p.setY(i, yy - (j - 0.8) * 0.25); } }
      g.rotateY(R(k + 5) * 6.28); g.translate(0, y + th / 2, 0); g.computeVertexNormals();
      parts.push(paint(T, g, (x, yy, z, ny, i) => { const out = Math.hypot(x, z) / r; const c = lerpC(T, '#12301a', '#2f6a34', out * 0.9 + (yy - y) * 0.4); c.lerp(new T.Color('#5a8a3a'), Math.max(0, ny) * 0.25 * out); c.multiplyScalar(0.85 + H(i, k + seed) * 0.3); return c; })); }
  } else if (kind === 'bush') {
    for (let k = 0; k < 9; k++) { const a = R(k) * 6.28, rr = 0.15 + R(k + 20) * 0.25, r = 0.16 + R(k + 40) * 0.12; const g = sphereN(bumpy(T, new T.IcosahedronGeometry(r, 2), 0.3, seed + k), 0, 0, 0);
      const cx = Math.cos(a) * rr, cy = r * 0.7 + R(k + 60) * 0.2, cz = Math.sin(a) * rr; g.translate(cx, cy, cz);
      parts.push(paint(T, g, (x, y, z, ny, i) => { const c = lerpC(T, '#1f4a1a', R(k + 80) > 0.5 ? '#6aa23e' : '#5a9a36', y / 0.6 + ny * 0.25); c.multiplyScalar(0.85 + H(i, k) * 0.3); return c; })); }
  } else {
    const h = 1.15 + R(1) * 0.3, lean = (R(2) - 0.5) * 0.15, top = new T.Vector3(lean, h, 0); limb(new T.Vector3(0, -0.1, 0), top, 0.15, 0.08);
    const tips = []; const nb = 5 + Math.floor(R(3) * 2);
    for (let b = 0; b < nb; b++) { const a = b / nb * 6.28 + R(b + 4), up = 0.5 + R(b + 9) * 0.5, L = 0.6 + R(b + 14) * 0.35; const s = new T.Vector3(lean * 0.8, h * (0.72 + R(b + 19) * 0.25), 0);
      const e = s.clone().add(new T.Vector3(Math.cos(a) * L, up * L, Math.sin(a) * L)); limb(s, e, 0.06, 0.025); tips.push(e); }
    tips.push(top.clone().add(new T.Vector3(0, 0.5, 0)));
    const cy = h + 0.55, n = 30; for (let k = 0; k < n; k++) { const tp = tips[k % tips.length]; const r = 0.26 + R(k + 30) * 0.2;
      const o = new T.Vector3((R(k + 50) - 0.5) * 0.55, (R(k + 70) - 0.3) * 0.45, (R(k + 90) - 0.5) * 0.55); const c0 = tp.clone().add(o); c0.y = Math.max(c0.y, h * 0.85);
      const g = sphereN(bumpy(T, new T.IcosahedronGeometry(r, 2), 0.32, seed * 7 + k), 0, 0, 0); g.translate(c0.x, c0.y, c0.z);
      const hueK = R(k + 110); parts.push(paint(T, g, (x, y, z, ny, i) => { const ao = Math.min(1, Math.max(0, (y - (h * 0.8)) / 1.3)), rim = Math.min(1, Math.hypot(x - lean, z) / 1.1);
        const c = lerpC(T, '#163a14', hueK > 0.6 ? '#7ab648' : '#5e9e38', ao * 0.75 + rim * 0.3 + ny * 0.2); c.multiplyScalar(0.82 + H(i, k * 3 + seed) * 0.36); return c; })); }
  }
  const g = mergeG(T, parts); g.computeBoundingSphere(); return g;
}
export function forest(T, items, o = {}) {
  const G = new T.Group(); const mat = new T.MeshLambertMaterial({ vertexColors: true }); const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), s = new T.Vector3();
  for (const kind of ['oak', 'pine', 'bush']) for (let vr = 0; vr < 3; vr++) { const list = items.filter((it, i) => (it.kind ?? 'oak') === kind && (it.v ?? i % 3) === vr); if (!list.length) continue;
    const im = new T.InstancedMesh(treeGeo(T, kind, vr + 1 + (o.seed ?? 0) * 5), mat, list.length);
    list.forEach((it, i) => { const sc = it.s ?? 1; im.setMatrixAt(i, m4.compose(v.set(it.x, it.y ?? 0, it.z), q.setFromEuler(e.set(0, it.rot ?? H(i, vr + 7) * 6.28, 0)), s.set(sc, sc * (0.9 + H(i, vr) * 0.2), sc))); });
    im.castShadow = o.shadow ?? true; im.receiveShadow = true; im.computeBoundingSphere(); G.add(im); }
  return G;
}
