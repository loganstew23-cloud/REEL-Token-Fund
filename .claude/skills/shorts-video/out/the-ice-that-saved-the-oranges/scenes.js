// THE ICE THAT SAVED THE ORANGES — doc-process DEFAULT look (reference/default-look-*.png) built on the L11 world kit:
// white round-head stick figures in flat-colour clothes (kit/costume.js), toon props with ink hulls, stylised 3D orchard.
// 11 shots timed to voice.mp3 (shots.json). No captions. Every prop sits on the ground or hangs from something.
import * as THREE from 'three';
import { makeSky } from '/engine/kit/sky.js';
import { makeLand, valley, grass, flowers, rocks, forest, fence } from '/engine/kit/land.js';
import { makeStickManHD } from '/engine/kit/hero.js';
import { costume } from '/engine/kit/costume.js';
import { emoTrack, chatter } from '/engine/kit/emote.js';
import { ACT, moveAlong, springStep, env, HAND } from '/engine/kit/anim.js';
import { toon, outline } from '/engine/kit/toon.js';
import { noOutline } from '/engine/kit/toonfx.js';
import { makePost } from '/engine/kit/post.js';
import { shake, makeFlash, makeRing } from '/engine/kit/impact.js';

export const duration = 45.6;
export const fps = 30;
export const subframes = 2;
export const vo = [];          // no captions, ever
export const pace = false;     // the voice drives the pacing (every shot 2.3-5.8 s, action from frame 1)
const T = [0, 4.24, 8.45, 12.91, 16.0, 19.99, 24.61, 29.1, 33.3, 35.6, 39.78, 45.6];   // shot starts (shots.json cut_in)
export const shots = [{ start: 0, end: duration, move: 'static', from: { pos: [0, 2, 10], look: [0, 1, 0] }, to: { pos: [0, 2, 10], look: [0, 1, 0] } }];
const shotOf = (t) => { for (let i = T.length - 2; i >= 0; i--) if (t >= T[i]) return i; return 0; };

// ---------- layout ----------
const FROWS = [-3.2, -8.2, -13.2, -18.2], RROWS = [3.2, 8.2, 13.2, 18.2], ZS = Array.from({ length: 12 }, (_, i) => -34 + i * 4);   // trees z -34..10
const AISLE_F = -5.7, AISLE_R = 5.7;
const inBarnYard = (x, z) => Math.abs(x - 11) < 5.0 && Math.abs(z + 21) < 6.6;   // barn footprint + yard: no trees, no pots
const POT_ROWS = [5.7, 10.7, 15.7], POT_Z = Array.from({ length: 23 }, (_, i) => -34 + i * 2);   // 69 pots + the front row's 5 = the 87 he owns (rest off screen)
const BARN = [11, -21], TRUCK = [-10.2, 16.2], SIGN = [-3.95, 4.1];
const TOP = 1.2;   // trunk height
let sky, L, post, flash, rings = [], skyKey = '';
let farmer, rival, driver, farmerHat, rivalHat;
const V = new THREE.Vector3(), V2 = new THREE.Vector3(), Q = new THREE.Quaternion(), M4 = new THREE.Matrix4(), S3 = new THREE.Vector3(), E = new THREE.Euler();
let rnd = 1; const R = () => (rnd = (rnd * 16807) % 2147483647) / 2147483647;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); }, lerp = (a, b, k) => a + (b - a) * k;
const ink = (m, w = 0.02) => { outline(THREE, m, w); m.castShadow = true; m.receiveShadow = true; return m; };
const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };

// ---------- orchard trees (instanced: trunks, canopy blobs, oranges, ink hulls, ice shells, icicles) ----------
function orchard(scene, xs, key) {
  const trees = []; for (const x of xs) for (const z of ZS) trees.push({ x: x + (R() - 0.5) * 0.3, z: z + (R() - 0.5) * 0.3, s: 0.92 + R() * 0.18 });
  for (let i = trees.length - 1; i >= 0; i--) if (inBarnYard(trees[i].x, trees[i].z)) trees.splice(i, 1);
  const blobs = [], fruit = [];
  for (const tr of trees) {
    const B = [[0, 2.25, 0, 1.15], [-0.75, 1.95, 0.35, 0.8], [0.72, 2.0, -0.3, 0.82], [0.2, 2.95, 0.15, 0.78], [-0.25, 2.15, -0.8, 0.75], [0.3, 2.05, 0.82, 0.72]];
    tr.b0 = blobs.length; for (const [x, y, z, r] of B) blobs.push({ tr, x: x * tr.s, y: y * tr.s, z: z * tr.s, r: r * tr.s });
    tr.f0 = fruit.length; for (let k = 0; k < 26; k++) { const b = blobs[tr.b0 + Math.floor(R() * B.length)]; const a = R() * 6.28, el = (R() - 0.35) * 1.6;
      const dx = Math.cos(a) * Math.cos(el), dy = Math.sin(el), dz = Math.sin(a) * Math.cos(el); if (b.y + dy * b.r < 1.25) continue;
      fruit.push({ tr, x: b.x + dx * b.r * 0.97, y: b.y + dy * b.r * 0.97, z: b.z + dz * b.r * 0.97 }); }
  }
  const leafM = toon(THREE, '#3f8f3a'), barkM = toon(THREE, '#7a5332'), fruitM = toon(THREE, '#ff8a12', { emissive: new THREE.Color('#5a2a00'), emissiveIntensity: 0.25 });
  const inkM = new THREE.MeshBasicMaterial({ color: '#141414', side: THREE.BackSide }); const hull = (w) => { const m = inkM.clone(); m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n transformed += normalize(normal) * ${w.toFixed(3)};`); }; m.customProgramCacheKey = () => 'hull' + w; return m; };
  const leafG = new THREE.SphereGeometry(1, 30, 22); { const p = leafG.attributes.position; for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i); const n = 1 + 0.07 * Math.sin(V.x * 5 + 1) * Math.sin(V.y * 4) * Math.sin(V.z * 5 + 2) + 0.025 * Math.sin(V.x * 13) * Math.sin(V.z * 11); p.setXYZ(i, V.x * n, V.y * n, V.z * n); } leafG.computeVertexNormals(); }
  const trunkG = new THREE.CylinderGeometry(0.11, 0.17, 1, 10).translate(0, 0.5, 0), fruitG = new THREE.SphereGeometry(0.085, 14, 10);
  const mk = (geo, mat, n, hw) => { const m = new THREE.InstancedMesh(geo, mat, n); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; scene.add(m);
    let h = null; if (hw) { h = new THREE.InstancedMesh(geo, hull(hw), n); h.instanceMatrix = m.instanceMatrix; h.frustumCulled = false; scene.add(h); } return { m, h }; };
  const T1 = mk(trunkG, barkM, trees.length, 0.03), C = mk(leafG, leafM, blobs.length, 0.045), F = mk(fruitG, fruitM, fruit.length, 0.012);
  // trunks are static
  trees.forEach((tr, i) => { T1.m.setMatrixAt(i, M4.compose(V.set(tr.x, 0, tr.z), Q.identity(), S3.set(tr.s, TOP * tr.s + 1.2, tr.s))); }); T1.m.instanceMatrix.needsUpdate = true;
  let ice = null, icicles = null;
  if (key === 'farmer') {   // clear ice shells + icicles (grow with iceK)
    const iceM = new THREE.MeshStandardMaterial({ color: '#dff6ff', transparent: true, opacity: 0, roughness: 0.04, metalness: 0.1, envMapIntensity: 2.2, emissive: new THREE.Color('#7fc8ff'), emissiveIntensity: 0.12, depthWrite: false });
    ice = new THREE.InstancedMesh(leafG, iceM, blobs.length); ice.frustumCulled = false; ice.renderOrder = 2; scene.add(ice);
    const icG = new THREE.ConeGeometry(0.035, 1, 6).rotateX(Math.PI).translate(0, -0.5, 0); const icM = new THREE.MeshStandardMaterial({ color: '#e9fbff', transparent: true, opacity: 0.85, roughness: 0.05, envMapIntensity: 2.0, emissive: new THREE.Color('#9fd8ff'), emissiveIntensity: 0.2 });
    const tips = []; for (const b of blobs) for (let k = 0; k < 3; k++) { const a = R() * 6.28, rr = b.r * (0.4 + R() * 0.5); tips.push({ b, x: Math.cos(a) * rr, z: Math.sin(a) * rr, l: 0.12 + R() * 0.28 }); }
    icicles = { m: new THREE.InstancedMesh(icG, icM, tips.length), tips }; icicles.m.frustumCulled = false; scene.add(icicles.m);
  }
  const hidden = new Set();
  // per frame: sag (ice weight), wind (bend toward +x), canopy + fruit follow
  function update(t, { sag = 0, wind = 0, iceK = 0 }) {
    const off = (b) => { const h = b.y / 3; return [wind * h * h * 0.9 + Math.sin(t * 9 + b.tr.x + b.tr.z) * 0.05 * wind, -sag * (b.y - 1.2) * 0.16, 0]; };
    blobs.forEach((b, i) => { const [ox, oy] = off(b); const sy = 1 - sag * 0.12;
      C.m.setMatrixAt(i, M4.compose(V.set(b.tr.x + b.x + ox, b.y + oy, b.tr.z + b.z), Q.identity(), S3.set(b.r, b.r * sy, b.r)));
      if (ice) ice.setMatrixAt(i, M4.compose(V.set(b.tr.x + b.x + ox, b.y + oy - 0.02, b.tr.z + b.z), Q.identity(), S3.set(b.r * 1.06, b.r * sy * 1.06, b.r * 1.06))); });
    C.m.instanceMatrix.needsUpdate = true; if (ice) { ice.instanceMatrix.needsUpdate = true; ice.material.opacity = (iceK > 0.7 && iceK < 0.8 ? 0.16 : 0.36) * iceK; ice.visible = iceK > 0.01; }
    fruit.forEach((f, i) => { const b = { y: f.y, tr: f.tr }; const [ox, oy] = off(b); const s = hidden.has(i) ? 0 : 1;
      F.m.setMatrixAt(i, M4.compose(V.set(f.tr.x + f.x + ox, f.y + oy, f.tr.z + f.z), Q.identity(), S3.set(s, s, s))); }); F.m.instanceMatrix.needsUpdate = true;
    if (icicles) { icicles.m.visible = iceK > 0.05; icicles.tips.forEach((p, i) => { const b = p.b; const [ox, oy] = off(b); const yb = b.y + oy - Math.sqrt(Math.max(0, b.r * b.r - p.x * p.x - p.z * p.z)) * (1 - sag * 0.12) + 0.03;
      icicles.m.setMatrixAt(i, M4.compose(V.set(b.tr.x + b.x + ox + p.x, yb, b.tr.z + b.z + p.z), Q.identity(), S3.set(1, p.l * iceK + 0.001, 1))); }); icicles.m.instanceMatrix.needsUpdate = true; }
  }
  return { trees, blobs, fruit, leafM, fruitM, update, hidden, fruitPos: (i, out) => out.set(fruit[i].tr.x + fruit[i].x, fruit[i].y, fruit[i].tr.z + fruit[i].z) };
}
let FO, RO;
let SAGF = 0;   // farmer-orchard sag of the current frame (cameras + macro orange stay clear of the drooping canopies)
function clearOf(p, pad, sagF = SAGF) {
  for (let pass = 0; pass < 3; pass++) for (const [O, sg] of [[FO, sagF], [RO, 0]]) for (const b of O.blobs) {
    const cx = b.tr.x + b.x, cz = b.tr.z + b.z; if (Math.abs(p.x - cx) > 3 || Math.abs(p.z - cz) > 3) continue;
    const cy = b.y - sg * (b.y - 1.2) * 0.16, sy = 1 - sg * 0.12, R0 = b.r * 1.08 + pad;
    const dx = p.x - cx, dy = (p.y - cy) / sy, dz = p.z - cz, d = Math.hypot(dx, dy, dz);
    if (d < R0) { const h = Math.hypot(dx, dz) || 1e-3, k = R0 / Math.max(d, 1e-3); if (d < 1e-3) { p.x = cx + R0; continue; } p.x = cx + dx * k; p.y = cy + dy * k * sy; p.z = cz + dz * k; } }
  return p; }

// ---------- fire pots (smudge pots): iron body, chimney, flame sprite, smoke puffs ----------
const flameTex = () => canvasTex(64, 128, (g, w, h) => { g.save(); g.translate(w / 2, h * 0.62); g.scale(1, 1.55); const r = w * 0.46; const gr = g.createRadialGradient(0, r * 0.35, 1, 0, 0, r);
  gr.addColorStop(0, 'rgba(255,250,215,1)'); gr.addColorStop(0.3, 'rgba(255,200,70,0.95)'); gr.addColorStop(0.62, 'rgba(255,110,20,0.55)'); gr.addColorStop(1, 'rgba(255,60,0,0)'); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.restore(); });
const glowTex = (c = '255,170,70') => canvasTex(64, 64, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, `rgba(${c},0.9)`); gr.addColorStop(0.4, `rgba(${c},0.3)`); gr.addColorStop(1, `rgba(${c},0)`); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
const smokeTex = () => canvasTex(64, 64, (g, w) => { for (let k = 0; k < 7; k++) { const x = 18 + Math.random() * 28, y = 18 + Math.random() * 28, r = 10 + Math.random() * 12; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, w); } });
let pots = [], potLights = [];
function makePots(scene) {
  const iron = toon(THREE, '#2d2d33'), rust = toon(THREE, '#5a3a2a');
  const body = new THREE.CylinderGeometry(0.17, 0.2, 0.34, 16).translate(0, 0.17, 0), lid = new THREE.CylinderGeometry(0.09, 0.17, 0.08, 16).translate(0, 0.38, 0), stack = new THREE.CylinderGeometry(0.045, 0.05, 0.5, 10).translate(0, 0.67, 0), lip = new THREE.CylinderGeometry(0.06, 0.05, 0.05, 10).translate(0, 0.93, 0);
  const fT = flameTex(), gT = glowTex(), sT = smokeTex();
  const add = (x, z, label) => { const g = new THREE.Group(); g.position.set(x, 0, z);
    for (const [geo, m] of [[body, iron], [lid, iron], [stack, rust], [lip, iron]]) g.add(ink(new THREE.Mesh(geo, m), 0.012));
    const fl = new THREE.Sprite(new THREE.SpriteMaterial({ map: fT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); fl.center.set(0.5, 0.08); fl.position.y = 0.94; g.add(fl);
    const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: gT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.7 })); gl.position.y = 1.0; g.add(gl);
    const sm = [0, 1, 2].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: sT, transparent: true, depthWrite: false, color: '#9a9aa2', opacity: 0 })); g.add(s); return s; });
    if (label) { const d = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.2), new THREE.MeshBasicMaterial({ map: canvasTex(128, 96, (c, w, h) => { c.fillStyle = '#2d2d33'; c.fillRect(0, 0, w, h); c.font = 'bold 78px Arial Black, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#f2efe6'; c.fillText(label, w / 2, h / 2 + 4); }), transparent: false }));
      d.position.set(0, 0.17, 0.201); g.add(d); }
    scene.add(g); const p = { g, fl, gl, sm, x, z, on: 1e9, off: 1e9, seed: R() * 10 }; pots.push(p); return p; };
  for (const x of POT_ROWS) for (const z of POT_Z) { if (x === AISLE_R && z > 0) continue; add(x + 0.45, z + 1, null); }
  [2, 4, 6, 8].forEach((z) => add(AISLE_R + 0.45, z + 0.3, null)); add(AISLE_R + 0.45, 10.3, '87');
  pots = pots.filter((p) => { const k = inBarnYard(p.x, p.z) && Math.abs(p.z + 21) < 5.2; if (k) scene.remove(p.g); return !k; });
  // warm light pool: the 6 lit pots nearest the camera get a real light each
  for (let i = 0; i < 6; i++) { const l = new THREE.PointLight('#ff9a3c', 0, 9, 1.6); scene.add(l); potLights.push(l); }
}
function updatePots(t, cam) {
  const lit = [];
  for (const p of pots) { const a = sm(p.on, p.on + 0.15, t) * (1 - sm(p.off, p.off + 0.25, t)); const fl = 0.85 + 0.15 * Math.sin(t * 23 + p.seed * 7) * Math.sin(t * 13 + p.seed);
    p.fl.visible = p.gl.visible = a > 0.01; p.fl.scale.set(0.2 * a * fl, 0.42 * a * (0.9 + 0.2 * Math.sin(t * 17 + p.seed)), 1); p.gl.scale.setScalar(0.9 * a); p.gl.material.opacity = 0.55 * a;
    // smoke: thin while burning, a thick curl right after it is blown out (drifting with the wind toward +x)
    const out = t > p.off ? cl((t - p.off) / 1.5) : -1;
    p.sm.forEach((s, k) => { if (out >= 0 && out < 1) { const u = cl(out * 1.3 - k * 0.12); s.position.set(u * 1.1, 1.0 + u * 0.9, 0); s.scale.setScalar(0.25 + u * 0.7); s.material.opacity = 0.35 * (1 - u) * (u > 0 ? 1 : 0); }
      else if (a > 0.5) { const u = ((t * 0.45 + k / 3 + p.seed) % 1); s.position.set(u * 0.25, 1.1 + u * 1.3, 0); s.scale.setScalar(0.18 + u * 0.5); s.material.opacity = 0.16 * Math.sin(u * Math.PI); }
      else s.material.opacity = 0; });
    if (a > 0.2) lit.push([p, a * fl]); }
  lit.sort((A, B) => (cam.position.distanceToSquared(V.set(A[0].x, 1, A[0].z)) - cam.position.distanceToSquared(V2.set(B[0].x, 1, B[0].z))));
  potLights.forEach((l, i) => { const q = lit[i]; if (q) { l.position.set(q[0].x + 0.15, 0.95, q[0].z); l.intensity = 1.6 * q[1]; } else l.intensity = 0; });
}

// ---------- set pieces ----------
function sign400(scene) { const g = new THREE.Group(); g.position.set(SIGN[0], 0, SIGN[1]); g.rotation.y = -0.35;
  const wood = toon(THREE, '#9a6a3e'); for (const s of [-1, 1]) { const p = ink(new THREE.Mesh(new THREE.BoxGeometry(0.09, 1.3, 0.09), wood), 0.012); p.position.set(s * 0.42, 0.65, 0); g.add(p); }
  const bd = ink(new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.5, 0.06), toon(THREE, '#b98352')), 0.014); bd.position.y = 1.05; g.add(bd);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.98, 0.44), new THREE.MeshToonMaterial({ map: canvasTex(256, 116, (c, w, h) => { c.fillStyle = '#c99561'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 29) { c.fillStyle = 'rgba(90,50,20,0.25)'; c.fillRect(0, y, w, 2); }
    c.font = 'bold 92px Arial Black, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fbf6ea'; c.strokeStyle = '#3a2412'; c.lineWidth = 8; c.strokeText('400', w / 2, h / 2 + 6); c.fillText('400', w / 2, h / 2 + 6); }) }));
  face.position.set(0, 1.05, 0.032); g.add(face); scene.add(g); }
function factory(scene) {   // juice factory on the far hill: big orange on the roof (the prize)
  const z = -150, y = L.h(0, z) - 0.5, g = new THREE.Group(); g.position.set(6, y, z);
  const wall = toon(THREE, '#f1e4c8'), roof = toon(THREE, '#b8543a'), win = toon(THREE, '#3a5a7a');
  const add = (geo, m, x, yy, zz, w = 0.25) => { const o = ink(new THREE.Mesh(geo, m), w); o.position.set(x, yy, zz); g.add(o); return o; };
  add(new THREE.BoxGeometry(26, 10, 12), wall, 0, 5, 0); add(new THREE.BoxGeometry(27, 1.2, 13), roof, 0, 10.6, 0);
  add(new THREE.BoxGeometry(10, 7, 10), wall, -16, 3.5, 2); add(new THREE.BoxGeometry(10.8, 1, 10.8), roof, -16, 7.4, 2);
  add(new THREE.CylinderGeometry(1.1, 1.4, 16, 16), toon(THREE, '#c9573c'), 10, 18, -2);
  for (let i = 0; i < 6; i++) add(new THREE.BoxGeometry(2.2, 2.6, 0.2), win, -10 + i * 4, 5.5, 6.05, 0.12);
  const orange = add(new THREE.SphereGeometry(5.2, 32, 22), toon(THREE, '#ff8a12', { emissive: new THREE.Color('#6a3000'), emissiveIntensity: 0.3 }), -1, 16.5, 0, 0.3);
  const leaf = add(new THREE.SphereGeometry(1.6, 16, 10), toon(THREE, '#3f9a3a'), 0.6, 21.9, 0, 0.2); leaf.scale.set(1.6, 0.4, 0.8);
  add(new THREE.CylinderGeometry(0.25, 0.3, 1.5, 8), toon(THREE, '#6a4a2a'), -1, 21.8, 0, 0.12);
  scene.add(g); return { g, orange };
}
let factoryG;
function barn(scene) {   // red barn: open door onto a lit hay interior, round clock at 3:00 on the gable
  const g = new THREE.Group(); g.position.set(BARN[0], 0, BARN[1]); const red = toon(THREE, '#b8322c'), white = toon(THREE, '#f2ece0'), roofM = toon(THREE, '#4a3f3a');
  const W = 7, D = 9, H = 4.2, shape = new THREE.Shape([[-W / 2, 0], [W / 2, 0], [W / 2, H], [0, H + 2.6], [-W / 2, H]].map(([x, y]) => new THREE.Vector2(x, y)));
  const hole = new THREE.Path([[-1.3, 0], [1.3, 0], [1.3, 2.9], [-1.3, 2.9]].map(([x, y]) => new THREE.Vector2(x, y))); shape.holes.push(hole);
  const front = ink(new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: 0.25, bevelEnabled: false }), red), 0.04); front.position.z = D / 2 - 0.25; g.add(front);
  const back = ink(new THREE.Mesh(new THREE.ExtrudeGeometry(new THREE.Shape(shape.getPoints()), { depth: 0.25, bevelEnabled: false }), red), 0.04); back.position.z = -D / 2; g.add(back);
  for (const s of [-1, 1]) { const w = ink(new THREE.Mesh(new THREE.BoxGeometry(0.25, H, D), red), 0.04); w.position.set(s * (W / 2 - 0.125), H / 2, 0); g.add(w);
    const r = ink(new THREE.Mesh(new THREE.BoxGeometry(Math.hypot(W / 2, 2.6) + 0.6, 0.2, D + 0.8), roofM), 0.04); r.position.set(s * W / 4, H + 1.3, 0); r.rotation.z = -s * Math.atan2(2.6, W / 2); g.add(r); }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), toon(THREE, '#6a5034')); floor.rotation.x = -Math.PI / 2; floor.position.y = 0.02; g.add(floor);
  const hay = toon(THREE, '#e0b85a'); for (const [x, z, y] of [[-2, -2, 0.45], [-1.1, -2.2, 0.45], [-1.6, -2.1, 1.3], [2, -1, 0.45]]) { const b = ink(new THREE.Mesh(new THREE.BoxGeometry(1, 0.9, 1.6), hay), 0.03); b.position.set(x, y, z); g.add(b); }
  const lamp = new THREE.PointLight('#ffcf80', 6, 9, 1.5); lamp.position.set(0, 3, 0); g.add(lamp);
  // door frame trim + open doors swung out
  for (const s of [-1, 1]) { const d = ink(new THREE.Mesh(new THREE.BoxGeometry(1.3, 2.9, 0.1), red), 0.03); d.position.set(s * 2.0, 1.45, D / 2 + 0.55); d.rotation.y = s * 1.2; g.add(d);
    const x1 = ink(new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.12, 0.12), white), 0.02); x1.position.copy(d.position); x1.rotation.copy(d.rotation); g.add(x1); }
  const clock = new THREE.Group(); clock.position.set(0, H + 1.0, D / 2 + 0.05); g.add(clock);
  clock.add(ink(new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.12, 40).rotateX(Math.PI / 2), white), 0.04));
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.56, 40), new THREE.MeshBasicMaterial({ map: canvasTex(256, 256, (c, w) => { c.fillStyle = '#fbf7ec'; c.beginPath(); c.arc(w / 2, w / 2, w / 2, 0, 7); c.fill();
    c.fillStyle = '#222'; for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; c.save(); c.translate(w / 2 + Math.sin(a) * 104, w / 2 - Math.cos(a) * 104); c.rotate(a); c.fillRect(-4, -12, 8, k % 3 ? 14 : 24); c.restore(); } }), color: '#b9b2a2' }));
  face.position.z = 0.065; clock.add(face);
  const hand = (len, wid, a) => { const m = new THREE.Mesh(new THREE.BoxGeometry(wid, len, 0.02).translate(0, len / 2 - 0.05, 0), new THREE.MeshBasicMaterial({ color: '#1a1a1a' })); m.position.z = 0.08; m.rotation.z = -a; clock.add(m); };
  hand(0.42, 0.05, 0); hand(0.3, 0.07, Math.PI / 2);   // minute at 12, hour at 3 -> 3:00
  scene.add(g); }
function truck(scene) {   // green juice-factory truck with an orange painted on the box
  const g = new THREE.Group(); g.position.set(TRUCK[0], 0, TRUCK[1]); g.rotation.y = 0;
  const grn = toon(THREE, '#3fa64a'), dark = toon(THREE, '#202226'), glass = toon(THREE, '#9fd0f0'), chrome = toon(THREE, '#cfd3da');
  const add = (geo, m, x, y, z, w = 0.03) => { const o = ink(new THREE.Mesh(geo, m), w); o.position.set(x, y, z); g.add(o); return o; };
  add(new THREE.BoxGeometry(4.2, 2.2, 2.3), grn, 0.6, 1.7, 0); add(new THREE.BoxGeometry(1.7, 1.5, 2.2), grn, -2.4, 1.35, 0); add(new THREE.BoxGeometry(0.05, 0.7, 1.9), glass, -3.26, 1.6, 0, 0.01);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.9, 0.6, 0.05), glass, -2.4, 1.65, s * 1.11, 0.01);
  add(new THREE.BoxGeometry(6.3, 0.35, 2.2), dark, -0.4, 0.55, 0); add(new THREE.BoxGeometry(0.2, 0.3, 2.3), chrome, -3.35, 0.75, 0);
  for (const x of [-2.4, 0.2, 1.7]) for (const s of [-1, 1]) add(new THREE.CylinderGeometry(0.45, 0.45, 0.32, 20).rotateX(Math.PI / 2), dark, x, 0.45, s * 1.05);
  const cream = toon(THREE, '#f2ead8'); add(new THREE.BoxGeometry(4.24, 0.28, 2.34), cream, 0.6, 2.62, 0, 0.012); add(new THREE.BoxGeometry(4.24, 0.12, 2.34), dark, 0.6, 0.66, 0, 0.01);
  for (let k = 0; k < 7; k++) add(new THREE.BoxGeometry(0.04, 0.05, 2.0), cream, 2.72, 0.9 + k * 0.24, 0, 0.004);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.5, 0.18, 0.06), toon(THREE, '#ffd23a'), -3.15, 1.0, s * 0.85, 0.006);
  for (const s of [-1, 1]) { const o = add(new THREE.CircleGeometry(0.75, 32), toon(THREE, '#ff8a12'), 0.6, 1.75, s * 1.16, 0); o.rotation.y = s > 0 ? 0 : Math.PI;
    const lf = add(new THREE.CircleGeometry(0.22, 16), toon(THREE, '#3f9a3a'), 0.85, 2.45, s * 1.17, 0); lf.scale.set(1.5, 0.6, 1); lf.rotation.y = o.rotation.y; }
  scene.add(g); }
const crateG = new THREE.BoxGeometry(0.6, 0.38, 0.42);
function crate(scene, x, z, y = 0, full = 0) { const g = new THREE.Group(); g.position.set(x, y, z); const wood = toon(THREE, '#c49a62');
  for (const yy of [0.06, 0.19, 0.32]) for (const s of [-1, 1]) { const b = ink(new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.09, 0.03), wood), 0.008); b.position.set(0, yy, s * 0.2); g.add(b); const c = ink(new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.09, 0.42), wood), 0.008); c.position.set(s * 0.29, yy, 0); g.add(c); }
  const bot = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.03, 0.4), wood); bot.position.y = 0.02; g.add(bot);
  const fr = []; const fm = toon(THREE, '#ff8a12'); for (let i = 0; i < 12; i++) { const o = ink(new THREE.Mesh(new THREE.SphereGeometry(0.085, 12, 9), fm), 0.008); o.position.set(-0.19 + (i % 4) * 0.125, 0.12 + Math.floor(i / 8) * 0.1, -0.12 + (Math.floor(i / 4) % 2) * 0.24); o.visible = i < full; g.add(o); fr.push(o); }
  scene.add(g); return { g, fr }; }
let crates = [], carried;

// ---------- the macro orange (thermometer reads 32 inside its ice shell) ----------
let hero = {}; const FARMER_TAP = [-5.05, 2.55];   // nudged at build so the macro orange hangs clear of the canopy
function macroOrange(scene) {
  const g = new THREE.Group(); scene.add(g); hero.g = g;
  const o = ink(new THREE.Mesh(new THREE.SphereGeometry(0.09, 32, 24), toon(THREE, '#ff8a12', { emissive: new THREE.Color('#5a2a00'), emissiveIntensity: 0.3 })), 0.006); g.add(o); hero.o = o;
  // dimpled peel highlight + leaf + stem up to the branch
  const lf = ink(new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 8), toon(THREE, '#3f9a3a')), 0.004); lf.scale.set(1.3, 0.25, 0.6); lf.position.set(0.03, 0.095, 0); lf.rotation.z = 0.4; g.add(lf);
  const st = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.009, 1, 6), toon(THREE, '#5a3a22')); g.add(st); hero.stem = st;
  // thermometer: white card, glass tube, red column to the 32 line
  const th = new THREE.Group(); th.position.set(0.135, 0.02, 0.07); th.rotation.set(0, -0.35, -0.1); g.add(th); hero.th = th;
  const card = ink(new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.24, 0.008), toon(THREE, '#f7f4ec')), 0.003); th.add(card);
  const scale = new THREE.Mesh(new THREE.PlaneGeometry(0.046, 0.23), new THREE.MeshBasicMaterial({ map: canvasTex(96, 480, (c, w, h) => { c.fillStyle = '#f7f4ec'; c.fillRect(0, 0, w, h); c.fillStyle = '#333';
    for (let k = 0; k < 22; k++) { const y = 40 + k * 18; c.fillRect(w - 30, y, k % 5 ? 10 : 22, 3); } c.fillStyle = '#c21d1d'; c.fillRect(8, 238, w - 16, 5); c.font = 'bold 40px Arial Black, Arial'; c.fillStyle = '#c21d1d'; c.fillText('32', 4, 226); }) }));
  scale.position.z = 0.0045; th.add(scale);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.2, 10), new THREE.MeshStandardMaterial({ color: '#ffffff', transparent: true, opacity: 0.45, roughness: 0.05 })); tube.position.set(0.012, 0.005, 0.012); th.add(tube);
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.0035, 0.0035, 1, 8).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ color: '#d0201d' })); col.position.set(0.012, -0.095, 0.012); col.scale.y = 0.115; th.add(col);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.011, 12, 8), new THREE.MeshBasicMaterial({ color: '#d0201d' })); bulb.position.set(0.012, -0.1, 0.012); th.add(bulb);
  // ice shell (grows layer by layer in the reveal) + warm inner glow
  const shell = new THREE.Mesh(new THREE.SphereGeometry(0.19, 40, 30), new THREE.MeshStandardMaterial({ color: '#e8f8ff', transparent: true, opacity: 0.3, roughness: 0.03, metalness: 0.1, envMapIntensity: 2.5, emissive: new THREE.Color('#8fd0ff'), emissiveIntensity: 0.06, depthWrite: false }));
  shell.scale.set(1, 1.2, 1); shell.position.set(0, -0.0, 0.04); shell.renderOrder = 3; g.add(shell); hero.shell = shell;
  { const p = shell.geometry.attributes.position; for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i); const n = 1 + 0.05 * Math.sin(V.x * 60) * Math.sin(V.y * 50 + 1) * Math.sin(V.z * 40); p.setXYZ(i, V.x * n, V.y * n, V.z * n); } shell.geometry.computeVertexNormals(); }
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('255,160,60'), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0 })); glow.scale.setScalar(0.5); g.add(glow); hero.glow = glow;
  hero.drops = Array.from({ length: 14 }, (_, i) => { const d = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), new THREE.MeshStandardMaterial({ color: '#cfefff', transparent: true, opacity: 0.85, roughness: 0.02, envMapIntensity: 2 })); g.add(d);
    const a = R() * 6.28, el = 0.3 + R() * 0.9; return { d, a, el, t0: T[9] + 0.25 + i * 0.27 + R() * 0.1 }; });
  hero.light = new THREE.PointLight('#bfe0ff', 0, 2.5, 2); g.add(hero.light); hero.light.position.set(-0.4, 0.5, 0.6);
  hero.warm = new THREE.PointLight('#ff9a40', 0, 1.2, 2); g.add(hero.warm);
}

// ---------- characters ----------
const EYE = { skin: '#f6f4ee', iris: '#15110d', iris2: '#2a2119', scarf: false, eyeWhite: '#d9d5cc', teeth: '#dcd7cc' };
function cast(scene) {
  farmer = makeStickManHD(THREE, { ...EYE, seed: 1, shoe: '#5a3a22', lace: '#5a3a22' });
  farmerHat = costume(THREE, farmer, { shirt: '#f4f1ea', torso: '#3d6fb6', torsoDenim: true, pants: '#3d6fb6', denim: true, sleeves: 'short', hands: '#8a5a33', hat: 'straw', straps: '#2f5a99', hair: 'part', hairColor: '#6b3f1f' }).hat;
  rival = makeStickManHD(THREE, { ...EYE, seed: 3, shoe: '#2a1a12', lace: '#2a1a12' });
  rivalHat = costume(THREE, rival, { flannel: '#c8262c', flannel2: '#1c1414', pants: '#4a3a2c', hat: 'cowboy', stache: true }).hat; rival.h = 1.06;
  driver = makeStickManHD(THREE, { ...EYE, seed: 5, shoe: '#222', lace: '#222' });
  costume(THREE, driver, { shirt: '#2f8a3a', pants: '#2b3a2a', hat: 'cap', hatColor: '#2f8a3a' }); driver.h = 0.96;
  farmer.h = 1;
  for (const c of [farmer, rival, driver]) { scene.add(c.g); c.g.traverse((o) => { if (o.isMesh) o.castShadow = true; }); }
}
// pose + place: forward = rig +x; face = world heading (rad, atan2(dx,dz)); look = [x,z] to turn the head toward
function place(c, p, x, z, face, t, look, extra = {}) {
  let yaw = p.yaw;
  if (look) { const wa = Math.atan2(look[0] - x, look[1] - z), rel = wa - (face - Math.PI / 2); yaw = cl(Math.atan2(Math.sin(rel), Math.cos(rel)), -0.9, 2.4); }
  c.pose({ ...p, ...extra, yaw, x: 0, z: 0 }, t); c.g.scale.multiplyScalar(c.h ?? 1);
  c.g.position.set(x, (p.y ?? 0.9) * (c.h ?? 1) - 0.9 * (c.h ?? 1) + 0.9 * (c.h ?? 1) * 0 + (p.y ?? 0) * 0, z); c.g.position.y = (p.y ?? 0) * (c.h ?? 1);
  c.g.rotation.y = face - Math.PI / 2; c.g.visible = true;
}
const arm = (p, side, a, hand) => { p['a' + side] = a; if (hand) p['hand' + side] = hand; return p; };

// ---------- props carried in hands ----------
let hose, hoseMat, spray, torch, lantern, popsicle, handOrange, shards, tossed = [], leaves;
function props(scene) {
  hoseMat = toon(THREE, '#2f9a44'); hose = new THREE.Mesh(new THREE.BufferGeometry(), hoseMat); hose.castShadow = true; scene.add(hose); hose.frustumCulled = false;
  const nz = new THREE.Group(); nz.add(ink(new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.03, 0.16, 12).rotateZ(-Math.PI / 2), toon(THREE, '#c9a23a')), 0.006)); scene.add(nz); hose.nozzle = nz;
  // water: 600 droplets, pure in t (age from index), streaks via size
  const N = 600, pos = new Float32Array(N * 3); const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  spray = new THREE.Points(geo, new THREE.PointsMaterial({ color: '#d6f2ff', size: 0.045, transparent: true, opacity: 0.85, depthWrite: false, map: glowTex('220,245,255'), blending: THREE.NormalBlending }));
  spray.frustumCulled = false; spray.N = N; spray.seed = Array.from({ length: N }, () => [R(), R(), R()]); scene.add(spray);
  const fT = flameTex(), gT = glowTex();
  torch = new THREE.Group(); torch.add(ink(new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.45, 8).translate(0, 0.1, 0), toon(THREE, '#6a4426')), 0.006));
  const tf = new THREE.Sprite(new THREE.SpriteMaterial({ map: fT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); tf.center.set(0.5, 0.1); tf.position.y = 0.33; tf.scale.set(0.22, 0.45, 1); torch.add(tf); torch.fl = tf;
  const tg = new THREE.Sprite(new THREE.SpriteMaterial({ map: gT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.5 })); tg.position.y = 0.42; tg.scale.setScalar(0.85); torch.add(tg);
  torch.light = new THREE.PointLight('#ffa24a', 0.9, 6, 1.6); torch.light.position.y = 0.45; torch.add(torch.light); scene.add(torch);
  lantern = new THREE.Group(); lantern.add(ink(new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.2, 10).translate(0, -0.16, 0), new THREE.MeshBasicMaterial({ color: '#ffe0a0' })), 0.008));
  lantern.add(ink(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.085, 0.05, 10).translate(0, -0.04, 0), toon(THREE, '#2a2a2e')), 0.006));
  const lg = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('255,220,150'), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.8 })); lg.position.y = -0.16; lg.scale.setScalar(0.5); lg.material.opacity = 0.6; lantern.add(lg);
  lantern.light = new THREE.PointLight('#ffd890', 1.4, 6, 1.6); lantern.light.position.y = -0.16; lantern.add(lantern.light); scene.add(lantern);
  popsicle = new THREE.Group(); popsicle.add(ink(new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.16, 0.008).translate(0, -0.08, 0), toon(THREE, '#e8d2a0')), 0.004));
  popsicle.ball = ink(new THREE.Mesh(new THREE.SphereGeometry(0.085, 18, 14), toon(THREE, '#ff8a12')), 0.007); popsicle.ball.position.y = 0.06; popsicle.add(popsicle.ball); scene.add(popsicle);
  const frozenM = toon(THREE, '#ffc690', { emissive: new THREE.Color('#ff7a2a'), emissiveIntensity: 0.12 });
  const iceSkin = () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.108, 2), new THREE.MeshStandardMaterial({ color: '#e8f8ff', transparent: true, opacity: 0.5, roughness: 0.04, metalness: 0.1, envMapIntensity: 2.4, emissive: new THREE.Color('#9fd8ff'), emissiveIntensity: 0.3, flatShading: true, depthWrite: false })); m.renderOrder = 3; return m; };
  handOrange = ink(new THREE.Mesh(new THREE.SphereGeometry(0.085, 18, 14), frozenM), 0.007); handOrange.add(iceSkin()); scene.add(handOrange);
  popsicle.frozenM = toon(THREE, '#ff9a3a', { emissive: new THREE.Color('#ff6a10'), emissiveIntensity: 0.18 }); popsicle.ball.shell = iceSkin(); popsicle.ball.shell.material.opacity = 0.26; popsicle.ball.shell.material.emissiveIntensity = 0.12; popsicle.ball.add(popsicle.ball.shell); popsicle.ball.shell.visible = false;
  // ice shards (crack at sunrise) + tossed oranges + wind leaves
  shards = Array.from({ length: 40 }, () => { const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.05 + R() * 0.05), new THREE.MeshStandardMaterial({ color: '#e6f8ff', transparent: true, opacity: 0.8, roughness: 0.05, envMapIntensity: 2 })); scene.add(m); return { m, v: [(R() - 0.5) * 2.4, 1 + R() * 2, (R() - 0.5) * 2.4], r: R() }; });
  tossed = [0, 1, 2].map(() => { const m = ink(new THREE.Mesh(new THREE.SphereGeometry(0.085, 14, 10), FO.fruitM), 0.007); scene.add(m); return m; });
  leaves = Array.from({ length: 90 }, () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.05), toon(THREE, R() > 0.5 ? '#4a9a3a' : '#7ab04a', { side: THREE.DoubleSide })); scene.add(m); return { m, s: [R(), R(), R()] }; });
}
function setHose(pts) { const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, 'centripetal'); hose.geometry.dispose(); hose.geometry = new THREE.TubeGeometry(c, 60, 0.02, 6, false); hose.visible = true; }

// ---------- setup ----------
const base = valley({ flat: 60, hills: 2.2, mount: 120 });
export async function setup({ scene, renderer, camera }) {
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  camera.near = 0.02; camera.far = 6000; camera.updateProjectionMatrix();
  sky = makeSky(THREE, scene, renderer, { preset: 'dusk', shadowSize: 26 }); noOutline(sky.dome);
  L = makeLand(THREE, { height: base, flats: [{ x: 0, z: -10, r: 46, y: 0, blend: 20 }] }); scene.add(L.terrain);
  const trunkClear = (x, z) => { for (const xs of [FROWS, RROWS]) for (const tx of xs) if (Math.abs(x - tx) < 0.55 && ((z + 34) % 4 + 4) % 4 < 0.55) return false; return true; };
  const keep = (x, z) => Math.abs(x) > 0.35 && trunkClear(x, z) && !(Math.abs(x - BARN[0]) < 4.2 && Math.abs(z - BARN[1]) < 5.4) && !(Math.abs(x - TRUCK[0]) < 4 && Math.abs(z - TRUCK[1]) < 1.8);
  scene.add(grass(THREE, L, { n: 90000, area: [-24, 24, -40, 22], keep, hMin: 0.12, hMax: 0.3 }).mesh);
  scene.add(flowers(THREE, L, { n: 900, area: [-24, 24, -40, 22], keep }));
  scene.add(rocks(THREE, L, { n: 30, area: [-40, 40, -60, 40], keep: (x, z) => Math.abs(x) > 24 || z > 24 || z < -42 }));
  const far = []; for (let i = 0; i < 260; i++) { const a = R() * 6.28, d = 48 + R() * 120, x = Math.cos(a) * d, z = Math.sin(a) * d - 10; if (Math.abs(x - 6) < 22 && z < -110) continue; far.push([x, z, d > 100 ? 'pine' : ['oak', 'bush', 'oak', 'oak'][i % 4], 0.8 + R() * 0.5]); }
  scene.add(forest(THREE, L, far));
  scene.add(fence(THREE, L, [[0, -38], [0, 18]], { gap: 2.4, h: 1.05, color: '#9a7350' }));
  FO = orchard(scene, FROWS, 'farmer'); RO = orchard(scene, RROWS, 'rival');
  makePots(scene); sign400(scene); factoryG = factory(scene); barn(scene); truck(scene);
  crates = [crate(scene, -6.35, 10.95, 0, 3), crate(scene, -6.6, 12.25, 0, 12), crate(scene, -6.6, 12.25, 0.4, 12), crate(scene, -7.25, 12.3, 0, 12)];
  carried = crate(scene, 0, 0, 0, 12);
  macroOrange(scene); cast(scene); props(scene);
  // pot lighting times: the rival walks the front row and lights each pot as he passes it (shot 5)
  const W5 = walk5(); for (const p of pots) { if (p.x === AISLE_R + 0.45 && p.z > 1.5) { let tt = T[4]; for (; tt < T[5]; tt += 0.02) { if (moveAlong(tt, W5.pts, W5.o).z > p.z - 0.4) break; } p.on = tt; } else p.on = T[4] - 0.5; }
  // 3 a.m.: the gust blows them out left -> right (+x), a little ragged in z
  for (const p of pots) p.off = T[7] + 0.7 + (p.z + 34) / 45 * 2.4 + (p.x - 5) * 0.02 + R() * 0.12;   // far rows first, the wave rolls to the front '87' pot
  // macro orange: hangs exactly where the farmer's pointing fingertip lands (evaluated once, pure)
  farmerTapPose(T[6] + 2.0); farmer.g.updateMatrixWorld(true); const tip = new THREE.Vector3(); farmer.handRigs.R.fingers[1].b2.getWorldPosition(tip);
  hero.g.position.set(tip.x + 0.17, tip.y - 0.02, tip.z + 0.02);
  { const want = hero.g.position.clone(), ok = clearOf(want.clone(), 0.3, 1); ok.y = want.y; clearOf(ok, 0.3, 1);   // keep height, slide out sideways
    FARMER_TAP[0] += ok.x - want.x; FARMER_TAP[1] += ok.z - want.z; hero.g.position.copy(ok); }
  const top = new THREE.Vector3(hero.g.position.x + 0.15, 2.05, hero.g.position.z); const len = top.y - hero.g.position.y - 0.08; hero.stem.position.set(0.075, 0.09 + len / 2, 0); hero.stem.scale.y = len; hero.stem.rotation.z = Math.atan2(0.15, len) * -1;
  { const t0 = T[8] + 0.62; act(t0, 8); rival.g.updateMatrixWorld(true); rival.handRigs.R.g.getWorldPosition(V); let best = 1e9;
    RO.fruit.forEach((_, i) => { const d = RO.fruitPos(i, V2).distanceTo(V); if (d < best) { best = d; GRAB_I = i; } }); RO.hidden.clear(); }
  scene.add(camera); flash = makeFlash(THREE, camera, { max: 0.35 });
  rings = [makeRing(THREE, scene, 3.45, 1.0, 2.2, T[8] + 1.25, { r: 0.6 })];
  post = makePost(THREE, renderer, { bloom: 0.45, threshold: 0.85, radius: 0.55 });
  if (typeof window !== 'undefined') window.__audit = (t) => { update(t, { camera, renderer }); return audit(); };   // self-review: scene logic only, no draw
}
const walk5 = () => ({ pts: [[AISLE_R - 0.15, 0.4], [AISLE_R - 0.15, 9.6]], o: { speed: 2.15, t0: T[4] + 0.05, acc: 0.35, seed: 7 } });
function farmerTapPose(t) { const u = t - T[6]; const k = springStep(u - 0.3, 7, 0.85); const tap = u > 1.9 ? Math.max(0, Math.sin((u - 1.9) * 9)) ** 6 * Math.exp(-(u - 1.9) * 0.6) : 0;
  const p = ACT.idleHD(t, { seed: 2 }); arm(p, 'R', [lerp(-0.05, 1.42, k) + tap * 0.05, lerp(0.15, 0.12, k) - tap * 0.18, 0.1, 0.05], k > 0.3 ? HAND.point : HAND.relax); p.lean = 0.06 * k;
  place(farmer, p, FARMER_TAP[0], FARMER_TAP[1], Math.PI / 2, t, null, { yaw: 1.2, gaze: [0.1, -0.15], emo: emoTrack([[0, 'thinking'], [T[6] + 2.3, 'smile']], t) }); }

// ---------- per-shot acting ----------
function hideAll() { for (const c of [farmer, rival, driver]) c.g.visible = false; for (const o of [hose, hose.nozzle, spray, torch, lantern, popsicle, handOrange, carried.g]) o.visible = false;
  for (const s of shards) s.m.visible = false; for (const m of tossed) m.visible = false; for (const l of leaves) l.m.visible = false; hero.g.visible = false; }
// hose in the farmer's right hand: nozzle points along the body heading + sweep; water arcs out of it
function sprayFrom(t, on, sweep, face, aimUp = 0.35) {
  farmer.g.updateMatrixWorld(true); const hand = farmer.handRigs.R.g; hand.getWorldPosition(V);
  const yaw = face + sweep, dir = new THREE.Vector3(Math.sin(yaw), aimUp, Math.cos(yaw)).normalize();
  hose.nozzle.position.copy(V).addScaledVector(dir, 0.08); hose.nozzle.lookAt(V2.copy(hose.nozzle.position).add(dir)); hose.nozzle.rotateY(-Math.PI / 2); hose.nozzle.visible = true;
  const p = spray.geometry.attributes.position, N = spray.N, life = 0.85; spray.visible = on > 0;
  for (let i = 0; i < N; i++) { const [a, b, c] = spray.seed[i]; const age = ((t + a * life) % life); const sp = 5.2 + b * 1.6, j = (c - 0.5) * 0.22, jy = (a - 0.5) * 0.18;
    const sw = face + sweep + j - 0 * age; const d = V2.set(Math.sin(sw), aimUp + jy, Math.cos(sw)).normalize();
    p.setXYZ(i, hose.nozzle.position.x + d.x * sp * age, hose.nozzle.position.y + d.y * sp * age - 4.9 * age * age, hose.nozzle.position.z + d.z * sp * age);
    if (p.getY(i) < 0.02 || on <= 0) p.setXYZ(i, 0, -50, 0); }
  p.needsUpdate = true; return dir; }
function hoseTrail(back, face) {   // nozzle -> hand -> down the hand's side of the hip -> along the ground behind (no loops through the legs)
  const n = hose.nozzle.position, hb = [Math.sin(face + Math.PI), Math.cos(face + Math.PI)], g = farmer.g.position, pp = [Math.cos(face), -Math.sin(face)];
  const sg = Math.sign((n.x - g.x) * pp[0] + (n.z - g.z) * pp[1]) || 1, sx = pp[0] * sg, sz = pp[1] * sg;
  setHose([[n.x, n.y, n.z], [n.x - Math.sin(face) * 0.1, n.y - 0.1, n.z - Math.cos(face) * 0.1], [g.x + sx * 0.24 + hb[0] * 0.05, 0.6, g.z + sz * 0.24 + hb[1] * 0.05], [g.x + sx * 0.22 + hb[0] * 0.55, 0.03, g.z + sz * 0.22 + hb[1] * 0.55], ...back.map(([x, z]) => [x, 0.03, z])]); }

function act(t, s) {
  const u = t - T[s];
  if (s === 0) {   // HOOK: farmer walks toward camera spraying the 400 trees at dusk
    const m = moveAlong(t, [[AISLE_F, -3.5], [AISLE_F, 2.6]], { speed: 1.25, t0: -0.6, acc: 0.6, seed: 1 }); const p = m.pose; const sw = 0.75 * Math.sin(t * 1.7);
    arm(p, 'R', [0.45, 0.35, 1.15, 0.1], HAND.fist); arm(p, 'L', [0.3, 0.9, 0.2, 0.1], HAND.fist); p.twist = sw * 0.15;
    place(farmer, p, m.x, m.z, 0, t, null, { yaw: 0.45, gaze: [sw * 0.15, 0.1], emo: emoTrack([[0, 'determined']], t) });
    sprayFrom(t, 1, sw * 0.4, -Math.PI / 2, 0.42); hoseTrail([[m.x + 0.1, m.z - 3], [m.x - 0.1, m.z - 7], [m.x, -16]], 0);
  } else if (s === 1) {   // SETUP: both at the fence, look up at the factory on the hill, then glare
    const look = u < 1.9, k = springStep(u - 1.9, 8, 0.8);
    const pf = ACT.idleHD(t, { seed: 2 }), pr = ACT.idleHD(t, { seed: 5 });
    pf.tilt = -0.22 * (1 - k); pr.tilt = -0.22 * (1 - k); pr.lean = 0.05 * k; pf.lean = 0.05 * k;
    const fac = [6, -150];
    place(farmer, pf, -0.75, 6.6, Math.PI / 2, t, look ? fac : [0.8, 6.6], { gaze: look ? [0, 0.55] : [0, -0.05], emo: emoTrack([[0, 'thinking'], [T[1] + 2.0, 'determined']], t) });
    place(rival, pr, 0.85, 6.6, -Math.PI / 2, t, look ? fac : [-0.75, 6.6], { gaze: look ? [0, 0.55] : [0, -0.05], emo: emoTrack([[0, 'smug'], [T[1] + 2.0, 'angry']], t) });
  } else if (s === 2) {   // DOUBT: rival laughs over the fence, points, mimes licking an orange popsicle; farmer keeps spraying
    const ph = u < 1.5 ? 0 : u < 2.75 ? 1 : 2; let p;
    if (ph === 0) p = ACT.laugh(t, { seed: 2 }); else if (ph === 1) p = ACT.point(u - 1.5, { seed: 5, up: 0.05 }); else { p = ACT.idleHD(t, { seed: 5 }); const k = springStep(u - 2.75, 10, 0.75); arm(p, 'R', [lerp(0.2, 1.0, k), lerp(0.15, 1.1, k), 0.4, -0.15], HAND.fist); p.tilt = -0.08 * k; }
    place(rival, p, 0.6, 8.3, -Math.PI / 2 - 0.35, t, [-5.7, 0], { gaze: [0.1, 0], emo: emoTrack([[0, 'happy'], [T[2] + 1.5, 'smug'], [T[2] + 2.8, 'happy']], t), talk: ph === 2 ? chatter(t, 3, 0.45) : ph === 0 ? 0.25 + 0.2 * Math.abs(Math.sin(t * 11)) : 0 });
    if (ph === 2) { rival.g.updateMatrixWorld(true); rival.handRigs.R.g.getWorldPosition(V); popsicle.position.copy(V).add(V2.set(0, 0.06, 0)); popsicle.rotation.set(0, 0, 0.3); popsicle.visible = true; }
    const pf = ACT.idleHD(t, { seed: 2 }); const sw = 0.7 * Math.sin(t * 1.5); arm(pf, 'R', [1.05, 0.55, 0.2, 0.15], HAND.fist); arm(pf, 'L', [0.55, 1.2, 0.25, 0.1], HAND.fist); pf.twist = sw * 0.3;
    place(farmer, pf, AISLE_F, 0.8, Math.PI * 0.85, t, null, { yaw: 1.4, emo: emoTrack([[0, 'neutral']], t) });
    sprayFrom(t, 1, sw, Math.PI * 0.85 - Math.PI / 2 + 0.3, 0.5); hoseTrail([[AISLE_F + 0.2, 4], [AISLE_F, 9]], Math.PI * 0.85);
  } else if (s === 3) {   // the farmer just smiles (at us) and drags his hose down the row toward camera
    const m = moveAlong(t, [[AISLE_F, -1.6], [AISLE_F, 2.4]], { speed: 1.3, t0: T[3] + 0.5, acc: 0.5, seed: 3 });
    const p = u < 0.5 ? ACT.idleHD(t, { seed: 2 }) : m.pose; arm(p, 'R', [0.4, 0.7, 0.3, 0.05], HAND.fist);
    place(farmer, p, m.x, m.z, 0, t, [AISLE_F + 0.35, m.z + 3.2], { gaze: [0, 0.05], emo: emoTrack([[0, 'smile'], [T[3] + 0.4, 'happy']], t), blink: u > 1.6 && u < 1.75 ? 1 : 0 });
    farmer.g.updateMatrixWorld(true); farmer.handRigs.R.g.getWorldPosition(V); const g = farmer.g.position;
    const sd = Math.sign(V.x - g.x) || -1; setHose([[V.x, V.y + 0.02, V.z], [V.x + sd * 0.02, V.y - 0.22, V.z - 0.06], [g.x + sd * 0.32, 0.35, g.z - 0.4], [g.x + sd * 0.28, 0.03, g.z - 0.9], [g.x + sd * 0.22, 0.03, g.z - 2.6], [g.x + sd * 0.3, 0.03, -12]]);
  } else if (s === 4) {   // night: rival lights the fire pots with a torch, walking toward camera
    const W5 = walk5(); const m = moveAlong(t, W5.pts, W5.o); const p = m.pose; const dip = Math.max(...pots.filter((q) => q.on > T[4]).map((q) => Math.exp(-((t - q.on) ** 2) / 0.02)), 0);
    arm(p, 'R', [0.3 - dip * 0.25, 0.4, 0.55 + dip * 0.3, 0.1], HAND.fist);
    place(rival, p, m.x, m.z, m.yaw, t, null, { yaw: 1.1 - dip * 0.5, gaze: [dip * 0.3, -0.1 - dip * 0.2], emo: emoTrack([[0, 'smug']], t) });
    rival.g.updateMatrixWorld(true); rival.handRigs.R.g.getWorldPosition(V); torch.position.copy(V); torch.rotation.set(0.25, 0, -0.35 - dip * 0.4); torch.visible = true; torch.fl.scale.set(0.22, 0.42 + 0.05 * Math.sin(t * 19), 1);
  } else if (s === 5) {   // midnight: iced trees; rival steps to the fence, points at them, shouts with a hand cupped
    const m = moveAlong(t, [[0.9, 10.3], [0.75, 9.3]], { speed: 1.3, t0: T[5], acc: 0.4, seed: 4 }); let p;
    if (u < 1.0) p = m.pose; else if (u < 2.6) p = ACT.point(u - 1.0, { seed: 4, up: 0.1 }); else { p = ACT.laugh(t, { seed: 3 }); const k = springStep(u - 2.6, 10, 0.8); arm(p, 'R', [lerp(0.5, 1.95, k), lerp(1.7, 2.45, k), 0.05, -0.2], HAND.open); }
    place(rival, p, m.x, m.z, u < 1.0 ? m.yaw : -Math.PI / 2 + 0.6, t, [-0.6, 14.0], { gaze: [-0.1, 0.05], emo: emoTrack([[0, 'smug'], [T[5] + 2.6, 'angry']], t), talk: u > 2.7 ? 0.45 + 0.3 * Math.abs(Math.sin(t * 9)) : 0 });
    const pf = ACT.idleHD(t, { seed: 2 }); const sw = 0.6 * Math.sin(t * 1.4); arm(pf, 'R', [1.05, 0.55, 0.2, 0.15], HAND.fist); arm(pf, 'L', [0.55, 1.2, 0.25, 0.1], HAND.fist);
    place(farmer, pf, AISLE_F, -1.5, Math.PI, t, null, { yaw: 1.4, emo: emoTrack([[0, 'determined']], t) }); sprayFrom(t, 1, sw, Math.PI, 0.55); hoseTrail([[AISLE_F + 0.2, 3], [AISLE_F, 9]], Math.PI);
  } else if (s === 6 || s === 9) {   // macro: thermometer reads 32 inside the ice / reveal: water freezes and gives off heat
    hero.g.visible = true;
    if (s === 6) farmerTapPose(t); else { farmerTapPose(T[6]); farmer.g.visible = false; }
  } else if (s === 7) {   // 3 a.m.: the gust blows every pot out; rival runs out of the barn with a lantern
    const m = moveAlong(t, [[BARN[0], BARN[1] + 4.2], [10.2, BARN[1] + 5.4], [10.2, BARN[1] + 12.5]], { speed: 3.2, t0: T[7] + 1.4, acc: 0.3, gait: 'run', seed: 6 });
    const p = m.pose; arm(p, 'R', [0.35, 0.9, 0.3, 0.1], HAND.fist);
    place(rival, p, m.x, m.z, m.done || u < 1.4 ? 0.3 : m.yaw, t, null, { yaw: 0.5, gaze: [-0.1, 0], emo: emoTrack([[0, 'shock'], [T[7] + 2.2, 'scream']], t), talk: 0.7 });
    rival.g.updateMatrixWorld(true); rival.handRigs.R.g.getWorldPosition(V); lantern.position.copy(V); lantern.visible = true;
    leaves.forEach((l, i) => { const [a, b, c] = l.s; const k = ((t * (0.5 + a * 0.4) + b) % 1); l.m.visible = t > T[7] + 0.6; l.m.position.set(6 + a * 9, 0.3 + c * 3.2 + Math.sin(t * 5 + i) * 0.3, -24 + k * 26); l.m.rotation.set(t * 7 * a, t * 5 * b, t * 3); });
  } else if (s === 8) {   // frost spreads; rival grabs an orange, knocks it on the trunk: rock solid
    const GR = T[8] + 0.65, KN = T[8] + 1.25; let p = ACT.idleHD(t, { seed: 5 });
    const k1 = springStep(t - (GR - 0.35), 11, 0.75), kn = t > KN - 0.25 ? Math.max(0, Math.sin((t - (KN - 0.25)) / 0.25 * Math.PI / 2)) * Math.exp(-Math.max(0, t - KN) * 4) : 0;
    const k2 = springStep(t - (GR + 0.2), 9, 0.8); arm(p, 'R', [lerp(lerp(-0.05, 1.45, k1), 0.95, k2) - kn * 0.3, lerp(lerp(0.15, 0.4, k1), 1.45, k2) + kn * 0.3, 0.25 * k2, 0.05], k1 > 0.4 ? HAND.fist : HAND.relax);
    const tn = springStep(t - (GR + 0.15), 7, 0.85); place(rival, p, 4.45, 2.6, lerp(-Math.PI / 2 + 0.9, 0.35, tn), t, tn > 0.5 ? [5.4, 6.4] : [3.7, 2.9], { gaze: [0, t > KN ? 0.0 : 0.2], emo: emoTrack([[0, 'worried'], [KN + 0.05, 'shock']], t) });
    if (t > GR) { rival.g.updateMatrixWorld(true); rival.handRigs.R.g.getWorldPosition(V); handOrange.position.copy(V).add(V2.set(0, 0.07, 0)); handOrange.visible = true; RO.hidden.add(GRAB_I); } else RO.hidden.delete(GRAB_I);
    lantern.position.set(5.05, 0.27, 3.45); lantern.visible = true;   // set down at his feet: warm key light on the frost
  } else if (s === 10) {   // sunrise payoff: farmer cracks the ice + fills crates, driver loads the truck, rival holds his frozen 'popsicle'
    const p = ACT.idleHD(t, { seed: 2 }); const cyc = (u % 1.5) / 1.5, hit = Math.exp(-((cyc - 0.35) ** 2) / 0.004);
    arm(p, 'R', [1.4 + 0.5 * Math.sin(cyc * Math.PI * 2), 0.5 + hit * 0.3, 0.15, 0.1], cyc < 0.5 ? HAND.fist : HAND.open); arm(p, 'L', [0.3, 0.4, 0.15, 0.05]);
    place(farmer, p, -5.65, 10.3, Math.PI / 2 - 0.1, t, [-4.8, 10.3], { emo: emoTrack([[0, 'happy']], t), gaze: [0, 0.1] });
    shards.forEach((s1, i) => { const n = Math.floor(i / 20), t0 = T[10] + 0.5 + n * 1.5, a = t - t0; s1.m.visible = a > 0 && a < 1.2; if (!s1.m.visible) return;
      s1.m.position.set(-4.85 - Math.abs(s1.v[0]) * a * 0.6, 1.6 + s1.v[1] * a - 4.9 * a * a, 10.3 + s1.v[2] * a * 0.6); if (s1.m.position.y < 0.03) s1.m.position.y = 0.03; s1.m.rotation.set(a * 9 * s1.r, a * 7, 0); });
    tossed.forEach((m, i) => { const t0 = T[10] + 1.0 + i * 1.5, a = (t - t0) / 0.55; m.visible = a > 0 && a < 1; if (!m.visible) return; m.position.set(lerp(-5.0, -6.35, a), 1.3 + Math.sin(a * Math.PI) * 0.5 - a * 1.0, lerp(10.3, 10.95, a)); });
    crates[0].fr.forEach((o, i) => { o.visible = i < 3 + tossed.filter((_, k) => t > T[10] + 1.55 + k * 1.5).length; });
    // driver: carry crate stack -> truck tail, back, repeat
    const C = 2.9, ph = (u + 0.4) % C, go = ph < C / 2, a = go ? ph : ph - C / 2; const A = [-7.0, 13.0], B = [-6.85, 15.9];
    const m = moveAlong(a, go ? [A, B] : [B, A], { speed: 1.6, t0: 0.15, acc: 0.3, seed: 8 }); const pd = m.pose;
    if (go) { arm(pd, 'R', [1.1, 0.9, 0.05, 0], HAND.open); arm(pd, 'L', [1.1, 0.9, 0.05, 0], HAND.open); }
    place(driver, pd, m.x, m.z, m.done ? (go ? -Math.PI / 2 : Math.PI) : m.yaw, t, null, { yaw: 1.3, emo: emoTrack([[0, 'smile']], t) });
    if (go) { driver.g.updateMatrixWorld(true); driver.handRigs.R.g.getWorldPosition(V); driver.handRigs.L.g.getWorldPosition(V2); carried.g.position.copy(V).add(V2).multiplyScalar(0.5); carried.g.position.y -= 0.12; carried.g.rotation.y = driver.g.rotation.y; carried.g.visible = true; }
    const pr = ACT.idleHD(t, { seed: 5 }); pr.lean = 0.12; pr.tilt = 0.25; arm(pr, 'R', [0.9, 1.3, 0.1, 0], HAND.fist);
    place(rival, pr, 1.2, 11.6, -Math.PI / 2 + 0.5, t, [-1.5, 14.5], { gaze: [0, -0.2], emo: emoTrack([[0, 'sad']], t) });
    rival.g.updateMatrixWorld(true); rival.handRigs.R.g.getWorldPosition(V); popsicle.position.copy(V).add(V2.set(0, 0.06, 0)); popsicle.rotation.set(0, 0, 0.15); popsicle.visible = true; popsicle.ball.material = popsicle.frozenM; popsicle.ball.shell.visible = true;
  }
  if (s !== 10) { popsicle.ball.material = popsicle.ballM ?? (popsicle.ballM = popsicle.ball.material); popsicle.ball.shell.visible = false; }
}
let GRAB_I = 0;

// ---------- world state per shot (sky, ice, frost, wind) ----------
const SKIES = ['dusk', 'dusk', 'dusk', 'blue', 'night', 'night', 'night', 'night', 'night', 'night', 'sunrise'];
const SKYX = { dusk: ['golden', { elev: 5, azim: -30, sunI: 2.2, hemiI: 1.1, hor: '#ffc48a', zen: '#3a5aa0' }], blue: ['dusk', { elev: -1, azim: -25, sunI: 0.7, hemiI: 0.8, night: 0.55, zen: '#16224a', hor: '#c27a6a' }],
  night: ['night', { sunI: 0.9, hemiI: 0.75, elev: 40, azim: 150, hemiSky: '#6a7ac0' }], sunrise: ['golden', { elev: 7, azim: 30, sunI: 2.6, hemiI: 1.0 }] };
function world(t, s, renderer) {
  const key = SKIES[s]; if (key !== skyKey) { skyKey = key; const [n, x] = SKYX[key]; sky.set(n, x); renderer.toneMappingExposure = key === 'night' ? 1.25 : key === 'blue' ? 1.15 : 1.05; }
  const iceK = s < 4 ? 0 : s === 4 ? 0.35 : s === 10 ? 0.75 : 1, sag = iceK * (s === 10 ? 0.6 : 1);
  const wind = s === 7 ? sm(T[7] + 0.6, T[7] + 1.2, t) * (0.8 + 0.2 * Math.sin(t * 3)) : 0;
  const frost = s >= 8 ? (s === 8 ? sm(T[8], T[8] + 0.9, t) : 1) : 0;
  SAGF = sag; FO.update(t, { sag, iceK }); RO.update(t, { wind });
  RO.leafM.color.set('#3f8f3a').lerp(new THREE.Color('#b4c9cf'), frost * (s === 10 ? 0.7 : 0.45)); RO.fruitM.color.set('#ff8a12').lerp(new THREE.Color('#f4e8d6'), frost * 0.85); RO.fruitM.emissiveIntensity = 0.25 * (1 - frost);
  // macro orange: ice shell grows during the reveal, warm glow pulses as each drop freezes
  if (s === 6 || s === 9) { const H = hero; H.light.intensity = 1.2; let pulse = 0;
    H.drops.forEach((d) => { const a = t - d.t0; const r = 0.2 + 0.03 * (s === 9 ? 1 : 0); const end = V.set(Math.cos(d.a) * Math.cos(d.el) * r, Math.sin(d.el) * r * 1.2, Math.sin(d.a) * Math.cos(d.el) * r + 0.04);
      d.d.visible = s === 9 && a > -0.3; if (!d.d.visible) return; if (a < 0) { d.d.position.copy(end).add(V2.set(0, -a * 1.6, 0)); d.d.scale.set(0.6, 1.9, 0.6); } else { d.d.position.copy(end); d.d.scale.set(0.9, 0.55, 0.9); d.d.material.color.set('#eaf9ff'); pulse += Math.exp(-a * 3) * (a < 2 ? 1 : 0); } });
    H.glow.material.opacity = s === 9 ? cl(0.12 + 0.3 * pulse, 0, 0.45) : 0.05; H.glow.scale.setScalar(0.4 + 0.08 * pulse); H.warm.intensity = 0; H.o.material.emissive.set(s === 9 ? '#ff6a10' : '#5a2a00'); H.o.material.emissiveIntensity = s === 9 ? 0.3 + 0.55 * cl(pulse, 0, 1) : 0.3;
    H.shell.scale.set(1 + (s === 9 ? 0.06 * sm(T[9], T[10], t) : 0), 1.2, 1); }
}

// ---------- cameras (pure, always moving) ----------
function camKeys(cam, keys, u, fov = 40) { const e = u * u * (3 - 2 * u); const pts = keys.map((k) => new THREE.Vector3(...k[0])), lks = keys.map((k) => new THREE.Vector3(...k[1]));
  cam.position.copy(pts.length > 1 ? new THREE.CatmullRomCurve3(pts, false, 'centripetal').getPoint(e) : pts[0]); clearOf(cam.position, 0.35); cam.lookAt(lks.length > 1 ? new THREE.CatmullRomCurve3(lks, false, 'centripetal').getPoint(e) : lks[0]); cam.fov = fov; cam.updateProjectionMatrix(); }
function camera(t, s, cam) {
  const u = (t - T[s]) / (T[s + 1] - T[s]); const f = farmer.g.position, r = rival.g.position, h = hero.g.position;
  if (s === 0) camKeys(cam, [[[-4.65, 0.8, 8.7], [-4.5, 1.3, f.z - 0.5]], [[-4.7, 0.83, 8.45], [-4.5, 1.33, f.z - 0.5]]], u, 48);
  else if (s === 1) { if (t - T[1] < 1.9) camKeys(cam, [[[0.05, 1.4, 13.4], [0.5, 3.0, -40]], [[0.05, 1.45, 12.9], [0.5, 3.1, -40]]], (t - T[1]) / 1.9, 44); else camKeys(cam, [[[0.55, 2.05, 0.4], [0.05, 1.65, 6.6]], [[0.5, 2.0, 0.9], [0.05, 1.65, 6.6]]], (t - T[1] - 1.9) / (T[2] - T[1] - 1.9), 48); }
  else if (s === 2) camKeys(cam, [[[-0.95, 1.45, 5.6], [0.55, 1.6, 8.3]], [[-0.85, 1.5, 6.1], [0.6, 1.62, 8.3]]], u, 44);
  else if (s === 3) camKeys(cam, [[[AISLE_F + 0.4, 1.45, f.z + 3.5], [f.x, 1.3, f.z]], [[AISLE_F + 0.32, 1.4, f.z + 3.0], [f.x, 1.3, f.z]]], u, 44);
  else if (s === 4) camKeys(cam, [[[6.1, 0.85, 14.4], [5.6, 1.0, r.z - 1]], [[6.5, 1.0, 13.6], [5.7, 1.0, r.z - 1]]], u, 46);
  else if (s === 5) camKeys(cam, [[[1.6, 1.6, 14.5], [r.x - 0.9, 1.7, r.z - 0.3]], [[1.35, 1.62, 13.6], [r.x - 0.8, 1.72, r.z - 0.3]]], u, 46);
  else if (s === 6) camKeys(cam, [[[h.x - 0.2, h.y + 0.1, h.z + 1.3], [h.x + 0.0, h.y + 0.02, h.z + 0.05]], [[h.x - 0.12, h.y + 0.07, h.z + 1.08], [h.x + 0.01, h.y + 0.02, h.z + 0.06]]], u, 38);
  else if (s === 7) camKeys(cam, [[[10.55, 2.7, 1.5], [10.9, 1.5, -17]], [[10.6, 2.3, -0.5], [10.85, 1.3, -14]], [[10.65, 1.9, -2.2], [10.8, 1.2, r.z - 1.5]]], u, 46);
  else if (s === 8) camKeys(cam, [[[5.55, 1.6, 6.4], [4.15, 1.45, 2.5]], [[5.45, 1.55, 6.0], [4.15, 1.45, 2.55]]], u, 40);
  else if (s === 9) { const a = -0.75 + u * 0.75; camKeys(cam, [[[h.x + 0.06 + Math.sin(a) * 0.88, h.y + 0.12, h.z + Math.cos(a) * 0.88], [h.x + 0.06, h.y + 0.01, h.z + 0.04]]], 0, 40); }
  else { const K = [[[-7.6, 2.0, 25.5], [-8.0, 1.5, 16.3]], [[-7.3, 1.95, 24.7], [-7.9, 1.5, 16.3]], [[-4.6, 1.65, 14.6], [-5.2, 1.35, 10.3]], [[-4.75, 1.6, 14.1], [-5.3, 1.35, 10.3]], [[-0.2, 1.45, 15.1], [1.2, 1.2, 11.6]], [[-0.05, 1.42, 14.6], [1.2, 1.2, 11.6]]];
    const S = [0, 0.3, 0.42, 0.6, 0.72, 1]; let i = 0; while (i < 4 && u > S[i + 1]) i++; const w = cl((u - S[i]) / (S[i + 1] - S[i])), e = w * w * (3 - 2 * w);
    cam.position.lerpVectors(V.set(...K[i][0]), V2.set(...K[i + 1][0]), e); clearOf(cam.position, 0.35); cam.lookAt(V.set(...K[i][1]).lerp(V2.set(...K[i + 1][1]), e)); cam.fov = 44; cam.updateProjectionMatrix(); }
}

export function update(t, { camera: cam, renderer }) {
  const s = shotOf(t); hideAll(); world(t, s, renderer); act(t, s); camera(t, s, cam);
  updatePots(t, cam);
  shake(cam, t, [[T[8] + 1.25, 0.7], [T[7] + 0.8, 0.5]], { amp: 0.035 }); flash.update(t, [T[8] + 1.25]); rings.forEach((r) => r.update(t));
  L.tick(t, [[farmer.g.position.x, farmer.g.position.z, 0.5], [rival.g.position.x, rival.g.position.z, 0.5]]);
  sky.update(t, cam, V.set(cam.position.x, 0, cam.position.z));
}
export function render(ctx, t) {
  const cutB = T.slice(1, -1).reduce((b, c) => Math.max(b, Math.exp(-Math.abs(t - c) * 16) * 0.08), 0);
  post.frame({ drawA: () => ctx.renderer.render(ctx.scene, ctx.camera), blur: cutB, vig: 0.3, sat: 1.12 });
}

// ---------- overlap audit (self-review only; never used by the render) ----------
function inCanopy(p, sagF = SAGF) { for (const [O, sg] of [[FO, sagF], [RO, 0]]) for (const b of O.blobs) { const cx = b.tr.x + b.x, cz = b.tr.z + b.z; if (Math.abs(p.x - cx) > 2.5 || Math.abs(p.z - cz) > 2.5) continue;
  const cy = b.y - sg * (b.y - 1.2) * 0.16, sy = 1 - sg * 0.12; if (Math.hypot(p.x - cx, (p.y - cy) / sy, p.z - cz) < b.r * 0.98) return true; } return false; }
function audit() {
  const out = [], C = [['farmer', farmer], ['rival', rival], ['driver', driver]].filter(([, c]) => c.g.visible), hp = {};
  for (const [n, c] of C) { c.head.getWorldPosition(hp[n] = new THREE.Vector3()); }
  for (let i = 0; i < C.length; i++) for (let j = i + 1; j < C.length; j++) { const a = C[i][1].g.position, b = C[j][1].g.position; if (Math.hypot(a.x - b.x, a.z - b.z) < 0.5) out.push(C[i][0] + '~' + C[j][0]); }
  for (const [n, c] of C) { const p = c.g.position;
    for (const O of [FO, RO]) for (const tr of O.trees) if (Math.hypot(p.x - tr.x, p.z - tr.z) < 0.17 * tr.s + 0.2) out.push(n + '~trunk');
    for (const q of pots) if (q.g.visible && Math.hypot(p.x - q.x, p.z - q.z) < 0.45) out.push(n + '~pot');
    for (const k of crates) if (k.g.visible && Math.abs(p.x - k.g.position.x) < 0.5 && Math.abs(p.z - k.g.position.z) < 0.4) out.push(n + '~crate');
    if (p.x > -12.8 && p.x < -7.3 && p.z > 14.85 && p.z < 17.55) out.push(n + '~truck');
    if (Math.abs(p.x) < 0.22) out.push(n + '~fence'); if (Math.hypot(p.x - SIGN[0], p.z - SIGN[1]) < 0.55) out.push(n + '~sign');
    if (inCanopy(hp[n])) out.push(n + ' head~canopy');
    for (const [pn, o] of [['handOrange', handOrange], ['popsicle', popsicle], ['lantern', lantern], ['torch', torch]]) if (o.visible && o.getWorldPosition(V).distanceTo(hp[n]) < 0.26 * (c.h ?? 1)) out.push(n + ' head~' + pn); }
  if (hero.g.visible && inCanopy(hero.g.position)) out.push('hero~canopy');
  return [...new Set(out)]; }
