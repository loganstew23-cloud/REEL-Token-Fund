// What if every ant on Earth fused into one giant ant? (L9: detailed ant kit, growth hook, instanced swarms,
// sky dome + toon clouds + river city, x-ray tracheae, square-cube blueprint, smooth orbit cameras + iris on every cut)
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { buildMeadow, meadowHeight } from '/engine/kit/toonworld.js';
import { toon, outline, skyGradient } from '/engine/kit/toon.js';
import { makeAnt, makeSwarmGeo } from '/engine/kit/ant.js';
import { shotCamera } from '/engine/camera.js';
import { makePost, screenOf } from '/engine/kit/post.js';
import { makeDiagram, toPx, fmt, C as DC } from '/engine/kit/diagram.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { makeSkyDome, makeRidges, grassClumps, groundDetailTex, forest } from '/engine/kit/nature.js';

export const duration = 53.02;
export const vo = [];
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
// smooth keyframes: kf(t, [[t0, v0], [t1, v1], ...]) eases (smoothstep) between keys, holds outside
const kf = (t, K) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const k = sm(K[i - 1][0], K[i][0], t); return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * k; } return K[K.length - 1][1]; };

// sets: L leaf macro (600), M meadow (0), C city (300; 1 unit = 25 m), Q square-cube blueprint (-300), X x-ray (-600)
const L = 600, C = 300, Q = -300, X = -600;
const gy = (x, z) => meadowHeight(x, z);
const fbm2 = (x, z) => { let s = 0, a = 0.5; for (let i = 0; i < 4; i++) { const ix = Math.floor(x), iz = Math.floor(z), fx_ = x - ix, fz = z - iz, u = fx_ * fx_ * (3 - 2 * fx_), w = fz * fz * (3 - 2 * fz);
  s += a * ((H(ix, iz) * (1 - u) + H(ix + 1, iz) * u) * (1 - w) + (H(ix, iz + 1) * (1 - u) + H(ix + 1, iz + 1) * u) * w); x *= 2.03; z *= 2.03; a *= 0.5; } return s / 0.9375; };
const SC = [14, -6], g0 = gy(0, 0), gs = gy(...SC);
const AS = 56;                                  // giant ant scale: 56 units = 1.4 km
const AX = C - 6, AZ = -12;                     // giant ant position (head +x)
const TW = [C + 35, -15];                       // world's tallest tower (828 m = 33 units)
const RF = [C + 25, 25, 9];                     // rooftop of the stick man's building [x, z, height]
const RIV = [33, 45];                           // river band (z)
const P = (x, y, z, lx, ly, lz = 0) => ({ pos: [x, y, z], look: [lx ?? x, ly ?? y, lz] });
// hook: the ant grows in three pulses, x1 -> x8; the camera keeps it framed
const growK = (t) => (sm(0.85, 1.35, t) + sm(1.85, 2.35, t) + sm(2.85, 3.45, t)) / 3;
const grow = (t) => t < 4.6 ? Math.pow(8, growK(t)) * (1 + 0.07 * [0.85, 1.85, 2.85].reduce((s, a) => s + (t > a ? Math.sin((t - a) * 18) * Math.exp(-(t - a) * 5) : 0), 0)) : 1;
const leafCam = (s, t) => { const c = Math.pow(s, 0.8), ax = L + 0.15 - 0.22 * s; return P(ax + 1.25 * c + 0.1 * s, 0.2 + 0.2 * c, 2.3 * c, ax + 0.18 * s, 0.24 * s + 0.04, 0); };
export const shots = [
  { set: 'L', start: 0, end: 4.4, move: 'push', fov: 40, from: leafCam(1, 0), to: leafCam(8, 4.4) },
  { set: 'M', start: 4.4, end: 7.7, move: 'orbit', fov: 50, from: P(-2.6, g0 + 0.6, 2.6, -1.4, g0 + 0.1, -1.4), to: P(5, g0 + 14, 12, -1.2, g0, -3.6) },
  { set: 'M', start: 7.7, end: 11.1, move: 'orbit', fov: 42, from: P(1.8, g0 + 2.1, 6.0, 0, g0 + 1.25, 0), to: P(-0.9, g0 + 1.8, 5.1, 0, g0 + 1.2, 0) },
  { set: 'M', start: 11.1, end: 16.3, move: 'orbit', fov: 45, from: P(SC[0] - 3.2, gs + 2.4, SC[1] + 10.2, SC[0], gs + 0.95, SC[1]), to: P(SC[0] + 1.6, gs + 1.9, SC[1] + 9.0, SC[0], gs + 0.9, SC[1]) },
  { set: 'C', start: 16.3, end: 18.9, move: 'orbit', fov: 58, from: P(C + 34, 3.2, 39, AX + 4, 28, AZ), to: P(C + 12, 2.6, 39.5, AX + 4, 31, AZ) },
  { set: 'C', start: 18.9, end: 21.3, move: 'orbit', fov: 55, from: P(AX + 42, 24, AZ + 100, AX - 3, 11, AZ), to: P(AX - 10, 19, AZ + 110, AX - 3, 11, AZ) },
  { set: 'C', start: 21.3, end: 23.7, move: 'push', fov: 50, from: P(C + 3, 10, 138, C + 6, 24, AZ), to: P(C + 8, 12, 152, C + 6, 25, AZ) },
  { set: 'C', start: 23.7, end: 27.5, move: 'push', fov: 72, from: P(RF[0] + 0.35, RF[2] + 0.17, RF[1] + 1.3, RF[0] - 3, RF[2] + 2.4, RF[1] - 8), to: P(RF[0] + 0.25, RF[2] + 0.18, RF[1] + 1.0, RF[0] - 3, RF[2] + 2.8, RF[1] - 8) },
  { set: 'C', start: 27.5, end: 29.8, move: 'orbit', fov: 40, from: P(AX + 40, 30, AZ + 50, AX + 20, 30, AZ), to: P(AX + 30, 26, AZ + 24, AX + 22, 28, AZ) }, // retargeted on the head in setup
  { set: 'Q', start: 29.8, end: 34.0, move: 'orbit', fov: 42, from: P(Q - 2.2, 4.2, 13.4, Q + 0.1, 1.9, 0), to: P(Q + 2.6, 3.6, 12.6, Q + 0.1, 1.9, 0) },
  { set: 'X', start: 34.0, end: 40.0, move: 'orbit', fov: 40, from: P(X - 3.6, 2.8, 15.0, X - 1.5, 1.6, 0), to: P(X - 0.6, 2.5, 13.2, X - 1.5, 1.6, 0) },
  { set: 'C', start: 40.0, end: 44.1, move: 'push', fov: 55, from: P(C + 50, 9, 84, AX + 4, 13, AZ), to: P(C + 52, 11, 92, AX + 4, 10, AZ) },
  { set: 'C', start: 44.1, end: 46.3, move: 'orbit', fov: 50, from: P(AX + 34, 62, AZ + 58, AX, 0, AZ), to: P(AX - 12, 56, AZ + 66, AX, 0, AZ) },
  { set: 'C', start: 46.3, end: 49.0, move: 'push', fov: 46, from: P(RF[0] + 0.5, RF[2] + 0.21, RF[1] + 1.0, RF[0] - 0.05, RF[2] + 0.17, RF[1]), to: P(RF[0] + 0.36, RF[2] + 0.2, RF[1] + 0.76, RF[0] - 0.05, RF[2] + 0.17, RF[1]) },
  { set: 'L', start: 49.0, end: 53.02, move: 'orbit', fov: 40, from: P(L + 2.6, 0.75, 1.7, L + 0.05, 0.25, 0), to: P(L + 1.2, 0.6, 2.6, L + 0.05, 0.25, 0) },
];

// ---------- helpers ----------
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); }
function puffTex() { // cartoon cloud puff: overlapping discs, shaded underside, ink edge
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const B = [[128, 140, 70], [80, 150, 50], [176, 150, 52], [105, 105, 50], [155, 108, 46], [128, 175, 52]];
  x.fillStyle = '#1a1410'; for (const [a, b, r] of B) { x.beginPath(); x.arc(a, b, r + 5, 0, 7); x.fill(); }
  for (const [a, b, r] of B) { const g = x.createLinearGradient(0, b - r, 0, b + r); g.addColorStop(0, '#ffffff'); g.addColorStop(0.6, '#f2ece2'); g.addColorStop(1, '#c9bfae'); x.fillStyle = g; x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); }
  x.fillStyle = 'rgba(255,255,255,0.7)'; x.beginPath(); x.arc(100, 100, 18, 0, 7); x.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), SV = new THREE.Vector3();
function lights(G, key = '#fff1d6', ki = 2.4, sky = '#d6ecff', grd = '#6f7b5c', hi = 1.25, at = [6, 10, 7]) {
  const d = new THREE.DirectionalLight(key, ki); d.position.set(...at); G.add(d); G.add(d.target);
  G.add(new THREE.HemisphereLight(sky, grd, hi)); const rim = new THREE.DirectionalLight('#cfe6ff', 1.2); rim.position.set(-4, 5, -8); G.add(rim); return d;
}
function swarm(n, mat) { const m = new THREE.InstancedMesh(swarmGeo, mat, n); m.frustumCulled = false; return m; }
function setAnt(im, i, x, y, z, yaw, s, pitch = 0, roll = 0) { EE.set(roll, yaw, pitch, 'YXZ'); QQ.setFromEuler(EE); M4.compose(V1.set(x, y, z), QQ, SV.set(s, s, s)); im.setMatrixAt(i, M4); }

let ctx, sets = {}, meadow, skyBg, leafBg, bpBg, xBg, man, roofMan, swarmGeo, antMat, ants = {}, trails = [], heap, pile = {}, scaleRig = {}, city = {}, giant, xa, xr = {}, cube = {}, fx = {}, post, camB, D, dg = {}, PUFF;

export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  camera.far = 2400; camera.updateProjectionMatrix();
  PUFF = puffTex();
  meadow = buildMeadow(THREE, scene, { clear: [[0, 0, 0.35], [SC[0], SC[1], 0.7]] }); sets.M = meadow.group; skyBg = null; buildMeadowPlus();
  leafBg = skyGradient(THREE, '#6cc4ff', '#bfeaa0', '#fff1c0');
  bpBg = skyGradient(THREE, '#06142e', '#0b2350', '#123a74'); xBg = skyGradient(THREE, '#2a3a7a', '#7a6ab0', '#ffb490');
  for (const [k, x] of [['L', L], ['C', C], ['Q', Q], ['X', X]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  swarmGeo = makeSwarmGeo(THREE); antMat = toon(THREE, '#3a160a');
  buildLeaf(); buildTrails(); buildHeap(); buildScale(); buildSky(); buildCity(); buildSwarm(); buildCube(); buildXray(); buildDiagrams();
  man = makeStickMan(THREE); sets.M.add(man.g);
  // aim the plot-twist push at the giant's face
  poseGiant(28.6); giant.head.getWorldPosition(V1); const tw = shots[8]; tw.from = P(V1.x + 30, V1.y + 4, V1.z + 44, V1.x, V1.y, V1.z); tw.to = P(V1.x + 15, V1.y - 1, V1.z + 21, V1.x, V1.y - 1, V1.z);
  { poseGiant(23.0); giant.head.getWorldPosition(V1); const x0 = Math.min(V1.x - 22, AX - 30), x1 = TW[0] + 8, top = Math.max(V1.y + 10, 42); const cx = (x0 + x1) / 2, ly = top * 0.48, tn = Math.tan(THREE.MathUtils.degToRad(25));
    const d = Math.max(top * 1.15 / (2 * tn), (x1 - x0) * 1.08 / (2 * tn * 0.5625)); shots[6].from = P(cx - 3, 8, AZ + d, cx, ly, AZ); shots[6].to = P(cx + 3, 10, AZ + d * 1.08, cx, ly + 1, AZ); }
  poseGiant(25.5); giant.head.getWorldPosition(V1); { const hd = new THREE.Vector3(V1.x - RF[0], 0, V1.z - RF[1]).normalize(), rt = new THREE.Vector3(-hd.z, 0, hd.x); for (const [k, back] of [['from', 1.25], ['to', 0.95]]) { const cp = new THREE.Vector3(RF[0], RF[2] + 0.2, RF[1]).addScaledVector(hd, -back).addScaledVector(rt, 0.22); shots[7][k].pos = cp.toArray(); shots[7][k].look = [cp.x + hd.x * 10, cp.y + 10 * Math.tan(0.36), cp.z + hd.z * 10]; } city.manYaw = Math.atan2(hd.x, hd.z); }
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 0.9 }); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 2400);
  const st = document.getElementById('stage'); fx.flash = document.createElement('div'); fx.flash.style.cssText = 'position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none'; st.insertBefore(fx.flash, document.getElementById('cap'));
  // whoosh on every transition (shots are orbit/push, so declare them here)
  const sfx = shots.slice(1).map((s) => s.start); let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = sfx; } });
}

// ---------- L: one ant on a leaf, macro with bokeh ----------
function buildLeaf() {
  const G = sets.L; lights(G, '#fff4dc', 2.3, '#e8ffd8', '#4a7a2a', 1.3, [3, 6, 5]);
  const lc = document.createElement('canvas'); lc.width = 512; lc.height = 1024; const x = lc.getContext('2d');
  const gr = x.createLinearGradient(0, 0, 512, 0); gr.addColorStop(0, '#3a9426'); gr.addColorStop(0.5, '#73cf3c'); gr.addColorStop(1, '#3a9426'); x.fillStyle = gr; x.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 200; i++) { const r = 10 + H(i, 3) * 40; const g2 = x.createRadialGradient(H(i, 1) * 512, H(i, 2) * 1024, 0, H(i, 1) * 512, H(i, 2) * 1024, r); g2.addColorStop(0, `rgba(${H(i, 4) > 0.5 ? '200,255,140' : '20,80,10'},0.08)`); g2.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g2; x.fillRect(0, 0, 512, 1024); }
  x.strokeStyle = 'rgba(210,255,160,0.75)'; x.lineWidth = 9; x.beginPath(); x.moveTo(256, 1024); x.lineTo(256, 0); x.stroke();
  for (let i = 0; i < 12; i++) { const y = 980 - i * 80; for (const s of [-1, 1]) { x.lineWidth = 4; x.strokeStyle = 'rgba(200,255,150,0.45)'; x.beginPath(); x.moveTo(256, y); x.quadraticCurveTo(256 + s * 120, y - 60, 256 + s * 250, y - 150); x.stroke();
    x.lineWidth = 1.5; x.strokeStyle = 'rgba(200,255,150,0.25)'; for (let k = 1; k < 4; k++) { x.beginPath(); x.moveTo(256 + s * k * 55, y - k * 30); x.lineTo(256 + s * (k * 55 + 30), y - k * 30 + 40); x.stroke(); } } }
  const tex = new THREE.CanvasTexture(lc); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const shape = new THREE.Shape(); shape.moveTo(0, -3.2); const N = 40; // serrated edge
  for (let i = 1; i <= N; i++) { const u = i / N, a = u * Math.PI; const w = Math.sin(a) ** 0.8 * 2.0 * (1 + (i % 2) * 0.04); shape.lineTo(w, -3.2 + u * 6.5); }
  for (let i = N - 1; i >= 0; i--) { const u = i / N, a = u * Math.PI; const w = Math.sin(a) ** 0.8 * 2.0 * (1 + (i % 2) * 0.04); shape.lineTo(-w, -3.2 + u * 6.5); }
  const lg = new THREE.ShapeGeometry(shape, 8); const p = lg.attributes.position; const uv = lg.attributes.uv;
  const lg2 = lg.toNonIndexed(); const p2 = lg2.attributes.position, uv2 = lg2.attributes.uv;
  for (let i = 0; i < p2.count; i++) { const px = p2.getX(i), py = p2.getY(i); p2.setZ(i, -px * px * 0.09 - Math.abs(py) * 0.02 + Math.sin(py * 1.3) * 0.05); uv2.setXY(i, px / 4.2 + 0.5, (py + 3.2) / 6.5); }
  lg2.rotateX(-Math.PI / 2); lg2.rotateY(Math.PI / 2 - 0.15); lg2.computeVertexNormals();
  const leaf = new THREE.Mesh(lg2, toon(THREE, '#ffffff', { map: tex, side: THREE.DoubleSide })); leaf.receiveShadow = true; leaf.position.y = -0.02; G.add(leaf); fx.leaf = leaf;
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 4, 12), toon(THREE, '#4a9a2a')); stem.rotation.z = Math.PI / 2 - 0.3; stem.position.set(-4.6, -0.5, 0.4); outline(THREE, stem, 0.01); G.add(stem);
  for (const [dx, dz, r] of [[1.6, -0.55, 0.13], [-1.2, 0.7, 0.08], [2.4, 0.4, 0.06]]) { const drop = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), new THREE.MeshToonMaterial({ color: '#d8f4ff', transparent: true, opacity: 0.6 })); drop.scale.y = 0.65; drop.position.set(dx, r * 0.4, dz); outline(THREE, drop, 0.008); G.add(drop);
    const gl = new THREE.Mesh(new THREE.SphereGeometry(r * 0.25, 12, 8), new THREE.MeshBasicMaterial({ color: '#ffffff' })); gl.position.set(dx - r * 0.3, r * 0.75, dz + r * 0.4); G.add(gl); }
  const bk = glowTex([[0, 'rgba(255,255,255,0.85)'], [0.72, 'rgba(255,255,255,0.7)'], [0.8, 'rgba(255,255,255,0.95)'], [0.86, 'rgba(255,255,255,0)'], [1, 'rgba(255,255,255,0)']]);
  for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: bk, color: ['#fff6a8', '#c8ff9a', '#ffffff', '#9fe27a', '#ffd27a'][i % 5], transparent: true, opacity: 0.18 + H(i, 3) * 0.22, depthWrite: false, fog: false }));
    s.position.set(-40 + H(i, 1) * 80, -4 + H(i, 2) * 30, -30 - H(i, 4) * 20); s.scale.setScalar(2 + H(i, 5) * 6); G.add(s); }
  const sunG = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,250,220,0.9)'], [0.3, 'rgba(255,235,170,0.35)'], [1, 'rgba(255,220,150,0)']]), transparent: true, depthWrite: false, fog: false })); sunG.position.set(62, 42, -66); sunG.scale.setScalar(60); G.add(sunG);
  // painted out-of-focus meadow backdrop (macro depth of field)
  const bc = document.createElement('canvas'); bc.width = 2048; bc.height = 1024; const bx = bc.getContext('2d'); const HZ = 560;
  const sg = bx.createLinearGradient(0, 0, 0, HZ); sg.addColorStop(0, '#3f8fe8'); sg.addColorStop(0.6, '#9ccdf6'); sg.addColorStop(1, '#e4f0f6'); bx.fillStyle = sg; bx.fillRect(0, 0, 2048, HZ);
  const sunR = bx.createRadialGradient(1480, 250, 0, 1480, 250, 420); sunR.addColorStop(0, 'rgba(255,252,235,1)'); sunR.addColorStop(0.08, 'rgba(255,246,210,0.95)'); sunR.addColorStop(0.3, 'rgba(255,236,190,0.35)'); sunR.addColorStop(1, 'rgba(255,230,180,0)'); bx.fillStyle = sunR; bx.fillRect(0, 0, 2048, HZ + 100);
  bx.filter = 'blur(10px)'; for (let i = 0; i < 9; i++) { const cx = H(i, 21) * 2048, cy = 80 + H(i, 22) * 260; for (let k = 0; k < 7; k++) { bx.fillStyle = `rgba(255,255,255,${0.5 + H(k, i) * 0.3})`; bx.beginPath(); bx.ellipse(cx + (k - 3) * 45 + H(k, i + 3) * 20, cy - Math.sin(k / 6 * Math.PI) * 30, 60 + H(k, i + 5) * 40, 30 + H(k, i + 6) * 20, 0, 0, 7); bx.fill(); }
    bx.fillStyle = 'rgba(160,180,210,0.35)'; bx.beginPath(); bx.ellipse(cx, cy + 22, 170, 16, 0, 0, 7); bx.fill(); }
  const ridge = (base, amp, fr, col, snow, seed) => { bx.fillStyle = col; bx.beginPath(); bx.moveTo(0, HZ + 40); for (let x = 0; x <= 2048; x += 8) { const n = Math.abs(Math.sin(x * fr + seed)) * 0.6 + Math.abs(Math.sin(x * fr * 2.3 + seed * 3)) * 0.3 + H(Math.floor(x / 8), seed) * 0.05; bx.lineTo(x, base - n * amp); } bx.lineTo(2048, HZ + 40); bx.fill();
    if (snow) { bx.fillStyle = 'rgba(245,250,255,0.85)'; for (let x = 0; x <= 2048; x += 8) { const n = Math.abs(Math.sin(x * fr + seed)) * 0.6 + Math.abs(Math.sin(x * fr * 2.3 + seed * 3)) * 0.3; if (n > 0.62) { const y = base - n * amp; bx.fillRect(x, y, 8, (n - 0.62) * amp * 0.6); } } } };
  bx.filter = 'blur(5px)'; ridge(HZ - 10, 260, 0.004, '#9fb6cf', true, 1.3); ridge(HZ + 10, 150, 0.007, '#86a3a4', false, 4.1);
  bx.filter = 'blur(7px)'; for (let i = 0; i < 260; i++) { const x = H(i, 31) * 2100 - 20, y = HZ + 30 + H(i, 32) * 30, pine = H(i, 33) > 0.5, h = 70 + H(i, 34) * 80; bx.fillStyle = ['#3e6a46', '#4a7a4c', '#355f3c', '#577f4e'][i % 4];
    bx.beginPath(); if (pine) { bx.moveTo(x - h * 0.25, y); bx.lineTo(x, y - h * 1.2); bx.lineTo(x + h * 0.25, y); } else bx.ellipse(x, y - h * 0.55, h * 0.45, h * 0.6, 0, 0, 7); bx.fill(); }
  const gg = bx.createLinearGradient(0, HZ + 40, 0, 1024); gg.addColorStop(0, '#6aa84a'); gg.addColorStop(1, '#3f7a2a'); bx.fillStyle = gg; bx.filter = 'blur(4px)'; bx.fillRect(0, HZ + 40, 2048, 1024);
  bx.filter = 'blur(12px)'; for (let i = 0; i < 70; i++) { bx.fillStyle = ['#ffe36a', '#ffffff', '#ff8ab0', '#fff0a0', '#c9a0ff'][i % 5]; bx.globalAlpha = 0.75; bx.beginPath(); bx.arc(H(i, 5) * 2048, HZ + 120 + H(i, 6) * 360, 8 + H(i, 7) * 16, 0, 7); bx.fill(); } bx.globalAlpha = 1;
  bx.filter = 'blur(9px)'; for (let i = 0; i < 260; i++) { bx.strokeStyle = ['#3f8a2a', '#5aaa38', '#2f7a22', '#7cbf48'][i % 4]; bx.lineWidth = 8 + H(i, 8) * 12; bx.beginPath(); const x0 = H(i, 9) * 2048; bx.moveTo(x0, 1024); bx.quadraticCurveTo(x0 + (H(i, 10) - 0.5) * 90, 880, x0 + (H(i, 11) - 0.5) * 200, 640 + H(i, 12) * 260); bx.stroke(); }
  bx.filter = 'none';
  const btex = new THREE.CanvasTexture(bc); btex.colorSpace = THREE.SRGBColorSpace;
  btex.anisotropy = 8; const back = new THREE.Mesh(new THREE.PlaneGeometry(300, 150), new THREE.MeshBasicMaterial({ map: btex, fog: false })); back.position.set(0, 6.5, -70); G.add(back);
  ants.L = makeAnt(THREE); G.add(ants.L.g);
}
function updateL(t) { const a = ants.L; const end = t > 48; const s = end ? 1 + 0.25 * sm(52.3, 53.0, t) : grow(t);
  const look = end ? [lerp(0, 0.75, sm(49.4, 50.3, t)), lerp(0, 0.15, sm(49.4, 50.3, t))] : [Math.sin(t * 0.9) * 0.15 + 0.25 * sm(3.2, 3.8, t), 0.12 * sm(3.2, 3.8, t)];
  a.pose(t, { walk: end ? (t < 49.4 ? 0.25 : 0) : 0.06, mand: end ? 0.2 + 0.6 * sm(51, 51.3, t) * (1 - sm(52.0, 52.4, t)) : 0.2 + 0.5 * sm(3.4, 3.7, t), look, antTap: end ? Math.sin(t * 7) * 0.5 * sm(50.4, 50.9, t) : 0, rear: end ? 0 : 0.15 * sm(3.2, 3.9, t) });
  a.g.scale.setScalar(s); a.g.position.set(end ? 0.05 : -0.2 * s + 0.15, 0, 0); a.g.position.y = -a.ground() - 0.004; a.g.rotation.y = end ? 0.3 : 0.12;
  fx.leaf.position.y = -0.02 - (end ? 0 : 0.06 * sm(1, 4, t)); }

// ---------- M: realistic sky, ridged mountains, ground detail, dense grass ----------
function buildMeadowPlus() {
  const G = sets.M; G.traverse((o) => { if (o.isMesh && o.geometry.type === 'ConeGeometry' && o.geometry.parameters.radius > 3 && o.getWorldPosition(V1).z < -40) o.visible = false; });
  meadow.clouds.forEach((c) => (c.visible = false)); meadow.mounts.forEach((m) => (m.visible = false));
  fx.skyM = makeSkyDome(THREE, { sun: [0.32, 0.3, -0.9], zenith: '#2a68d8', horizon: '#d4e8f8', cover: 0.42 }); G.add(fx.skyM);
  G.add(makeRidges(THREE, { cx: 0, cz: -10, r0: 95, r1: 330, h: 95, haze: '#d4e8f8', seed: 2, na: 720, nr: 80 }));
  // realistic trees replace the toon blobs; a hazy forest band fills the back hills
  const items = []; meadow.trees.forEach((t, i) => { t.g.visible = false; items.push({ x: t.x, z: t.z, y: gy(t.x, t.z), s: t.kind === 'pine' ? t.s * 0.92 : t.s * 0.95, kind: t.kind }); });
  meadow.bushes.forEach((b) => { b.g.visible = false; items.push({ x: b.x, z: b.z, y: gy(b.x, b.z), s: b.s * 1.15, kind: 'bush' }); });
  G.add(forest(THREE, items));
  const far = []; for (let i = 0; i < 1400; i++) { const x = (H(i, 140) - 0.5) * 210, z = -16 - H(i, 141) ** 0.8 * 100; if (Math.hypot(x, z) < 15 || Math.abs(x - (2.6 + Math.sin(z * 0.18) * 1.6)) < 2.5) continue;
    if (fbm2(x * 0.03, z * 0.03) < 0.42 && Math.hypot(x, z) < 45) continue; far.push({ x, z, y: gy(x, z) - 0.1, s: 1.6 + H(i, 142) * 1.6, kind: H(i, 143) > 0.45 ? 'pine' : 'oak' }); }
  G.add(forest(THREE, far, { shadow: false, seed: 3 }));
  const det = groundDetailTex(THREE); det.repeat.set(90, 90); const gm = meadow.ground.material; gm.map = det; gm.needsUpdate = true;
  meadow.sun.intensity = 2.7; meadow.sun.position.set(7, 11, 9); meadow.sun.shadow.mapSize.set(4096, 4096); meadow.sun.shadow.radius = 4;
  Object.assign(meadow.sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 60 }); meadow.sun.target.position.set(4, 0, -3); meadow.sun.shadow.camera.updateProjectionMatrix();
  const pts = []; const spots = [[0, 0, 6, 9000], [SC[0], SC[1], 4.5, 5000], [-1.5, -2.5, 8, 9000]];
  for (const [cx, cz, R, n] of spots) for (let i = 0; i < n; i++) { const r = Math.sqrt(H(i, cx * 3 + 1)) * R, a = H(i, cz * 5 + 2) * 6.283, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
    if (Math.hypot(x, z) < 0.3 || Math.hypot(x - SC[0], z - SC[1]) < 0.65 || Math.hypot(x - HILL[0], z - HILL[1]) < 1.2) continue; pts.push([x, gy(x, z), z]); }
  G.add(grassClumps(THREE, meadow.u, pts, { h: 0.26 }));
}

// ---------- M: anthill + trails, heap around the man, balance scale ----------
const HILL = [-3.2, -5.2];
function buildTrails() {
  const G = sets.M; const hy = gy(...HILL);
  const hill = new THREE.Mesh(new THREE.ConeGeometry(1.1, 0.7, 40, 6), toon(THREE, '#b07a45', { flatShading: true })); const hp = hill.geometry.attributes.position;
  for (let i = 0; i < hp.count; i++) { const yy = hp.getY(i); if (yy < 0.34) { hp.setX(i, hp.getX(i) * (0.92 + H(i, 1) * 0.16)); hp.setZ(i, hp.getZ(i) * (0.92 + H(i, 2) * 0.16)); } } hill.geometry.computeVertexNormals();
  hill.position.set(HILL[0], hy + 0.3, HILL[1]); outline(THREE, hill, 0.02); G.add(hill);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.1, 16), new THREE.MeshBasicMaterial({ color: '#1a0e06' })); hole.rotation.x = -Math.PI / 2; hole.position.set(HILL[0], hy + 0.66, HILL[1]); G.add(hole);
  for (let i = 0; i < 40; i++) { const gr = new THREE.Mesh(new THREE.DodecahedronGeometry(0.04), toon(THREE, '#8a5a30')); const a = H(i, 3) * 6.28, r = 1.0 + H(i, 4) * 0.5; gr.position.set(HILL[0] + Math.cos(a) * r, gy(HILL[0] + Math.cos(a) * r, HILL[1] + Math.sin(a) * r) + 0.02, HILL[1] + Math.sin(a) * r); G.add(gr); }
  const ends = [[6, 4], [-7, 3], [3, -12], [-9, -10], [9, -4], [-2, 6], [10, 7], [-11, -2]];
  for (const [k, [ex, ez]] of ends.entries()) { const pts = []; for (let j = 0; j <= 8; j++) { const u = j / 8; const x = lerp(HILL[0], ex, u) + Math.sin(u * 6 + k) * 0.9 * Math.sin(u * Math.PI), z = lerp(HILL[1], ez, u) + Math.cos(u * 5 + k * 2) * 0.9 * Math.sin(u * Math.PI); pts.push(new THREE.Vector3(x, gy(x, z) + 0.015, z)); }
    const cv = new THREE.CatmullRomCurve3(pts); const S = cv.getSpacedPoints(400); trails.push({ S, len: cv.getLength() }); }
  ants.trail = swarm(4800, antMat); G.add(ants.trail);
}
function updateTrails(t) { const im = ants.trail, n = im.count;
  for (let i = 0; i < n; i++) { const tr = trails[i % trails.length], j = Math.floor(i / trails.length); const dir = j % 2 ? 1 : -1; let u = (H(i, 5) + dir * t * (1.5 / tr.len)) % 1; if (u < 0) u += 1;
    const k = Math.min(399, Math.floor(u * 399)), a = tr.S[k], b = tr.S[Math.min(399, k + 1)]; const lat = (H(i, 6) - 0.5) * 0.24; const dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1;
    const x = a.x - dz / l * lat, z = a.z + dx / l * lat; setAnt(im, i, x, gy(x, z) + 0.005, z, Math.atan2(-dz * dir, dx * dir), 0.07 * (0.85 + H(i, 7) * 0.3)); }
  im.instanceMatrix.needsUpdate = true; }
function buildHeap() {
  const G = sets.M; heap = { g: new THREE.Group() }; heap.g.position.set(0, g0, 0); G.add(heap.g);
  const geo = new THREE.ConeGeometry(1.3, 1.25, 64, 14); const cp = geo.attributes.position;
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i), z = cp.getZ(i); const a = Math.atan2(z, x); const lump = 1 + 0.12 * Math.sin(a * 5 + y * 3) + 0.08 * Math.sin(a * 11 - y * 7) + (H(i, 3) - 0.5) * 0.08; cp.setX(i, x * lump); cp.setZ(i, z * lump); }
  geo.computeVertexNormals(); const cone = new THREE.Mesh(geo, toon(THREE, '#1a0904')); cone.position.y = 0.6; heap.cone = cone; heap.g.add(cone);
  heap.prof = (a, hh) => (1.3 * (1 - hh / 1.25)) * (1 + 0.12 * Math.sin(a * 5 + (hh - 0.6) * 3) + 0.08 * Math.sin(a * 11 - (hh - 0.6) * 7));
  const mat = toon(THREE, '#ffffff'); heap.im = swarm(4200, mat); heap.g.add(heap.im);
  const c = new THREE.Color(); for (let i = 0; i < heap.im.count; i++) heap.im.setColorAt(i, c.set(['#6a2410', '#8a3214', '#4a1a0a', '#a03c18', '#5a200c'][Math.floor(H(i, 40) * 5)]));
}
function updateHeap(t) { const im = heap.im; const k = sm(7.6, 8.4, t);
  heap.cone.scale.set(k, k, k); heap.cone.position.y = 0.6 * k - 0.02;
  const hands = man.hands ?? { L: [0, 1.2, 0], R: [0, 1.2, 0] };
  for (let i = 0; i < im.count; i++) { let x, y, z, yaw, pitch = 0, s = 0.16 * (0.8 + H(i, 17) * 0.4);
    if (i < 3300) { // surface lattice: rows up the mound, crawling sideways, slowly tumbling down
      const row = i % 33, col = Math.floor(i / 33); const hh = ((row + H(i, 18) * 0.8) / 33 * 1.2 - ((t * 0.03 + H(i, 19) * 0.02) % 0.036)) * k; const a = (col / 100) * 6.283 + H(i, 12) * 0.08 + t * (0.05 + H(i, 13) * 0.12) * (i % 2 ? 1 : -1);
      const rr = heap.prof(a, hh / Math.max(k, 0.01)) * k + 0.025; x = Math.cos(a) * rr; z = Math.sin(a) * rr; y = hh - 0.02; yaw = -a + (i % 2 ? 0 : Math.PI) + Math.sin(t * 3 + i) * 0.4; pitch = (H(i, 20) - 0.5) * 0.8; s *= Math.min(1, k * 1.4); }
    else if (i < 3420) { // climbing the stick man's arms
      const j = i - 3300, hd = j % 2 ? hands.L : hands.R; const f = (H(j, 21) + t * 0.15) % 1; x = hd[0] * (1 - f * 0.4) + (H(j, 22) - 0.5) * 0.05; y = (hd[1] + 0.9) * (1 - f) + 1.2 * f + (H(j, 23) - 0.5) * 0.05; z = hd[2] + (H(j, 24) - 0.5) * 0.06; yaw = H(j, 25) * 6; pitch = 1.2; s = 0.11 * Math.min(1, k * 1.4); }
    else { const j = i - 3420; const R = 3 + H(j, 14) * 3.5, a = H(j, 15) * 6.283 + Math.sin(t * 0.3 + j) * 0.05, f = (H(j, 16) + t * 0.14) % 1; const rr = R * (1 - f) + 1.25; x = Math.cos(a) * rr; z = Math.sin(a) * rr; y = gy(x, z) - g0 + 0.005; yaw = -a + Math.PI; s = 0.11; }
    setAnt(im, i, x, y, z, yaw, s, pitch); }
  im.instanceMatrix.needsUpdate = true; }
function animal(kind) { const g = new THREE.Group(); const add = (geo, col, x, y, z, o = 0.01) => { const m = new THREE.Mesh(geo, toon(THREE, col)); m.position.set(x, y, z); m.castShadow = true; if (o) outline(THREE, m, o); g.add(m); return m; };
  if (kind === 'eleph') { const b = add(new THREE.SphereGeometry(0.2, 20, 14), '#9aa0ac', 0, 0.24, 0); b.scale.set(1.3, 1, 1); add(new THREE.SphereGeometry(0.12, 16, 12), '#9aa0ac', 0.26, 0.32, 0);
    for (const s of [1, -1]) { const e = add(new THREE.CircleGeometry(0.1, 16), '#8a909c', 0.24, 0.34, s * 0.11, 0); e.rotation.y = s * 1.2; e.material.side = THREE.DoubleSide; for (const fx2 of [0.13, -0.13]) add(new THREE.CylinderGeometry(0.05, 0.05, 0.16, 10), '#8a909c', fx2, 0.08, s * 0.09); }
    const tr = add(new THREE.CylinderGeometry(0.035, 0.022, 0.24, 10), '#9aa0ac', 0.36, 0.2, 0); tr.rotation.z = 0.3; add(new THREE.SphereGeometry(0.016, 8, 6), '#111', 0.33, 0.37, 0.07, 0); add(new THREE.SphereGeometry(0.016, 8, 6), '#111', 0.33, 0.37, -0.07, 0);
    for (const s of [1, -1]) { const tk = add(new THREE.ConeGeometry(0.015, 0.1, 8), '#fff8e8', 0.33, 0.25, s * 0.06, 0); tk.rotation.z = -1.9; } }
  else if (kind === 'bird') { add(new THREE.SphereGeometry(0.08, 16, 12), '#3a8aff', 0, 0.1, 0).scale.set(1.3, 1, 1); add(new THREE.SphereGeometry(0.055, 14, 10), '#3a8aff', 0.09, 0.17, 0); const bk = add(new THREE.ConeGeometry(0.02, 0.06, 8), '#ffb02a', 0.15, 0.17, 0); bk.rotation.z = -Math.PI / 2; add(new THREE.SphereGeometry(0.012, 8, 6), '#111', 0.12, 0.19, 0.035, 0);
    for (const s of [1, -1]) { const w = add(new THREE.SphereGeometry(0.06, 12, 8), '#2a6ad8', -0.02, 0.12, s * 0.07); w.scale.set(1.3, 0.4, 0.6); } }
  else if (kind === 'deer') { add(new THREE.SphereGeometry(0.12, 16, 12), '#b5793f', 0, 0.26, 0).scale.set(1.5, 0.8, 0.8); add(new THREE.SphereGeometry(0.07, 14, 10), '#b5793f', 0.2, 0.38, 0); for (const [lx, lz] of [[0.1, 0.05], [0.1, -0.05], [-0.1, 0.05], [-0.1, -0.05]]) add(new THREE.CylinderGeometry(0.018, 0.015, 0.2, 8), '#8a5a2a', lx, 0.1, lz);
    for (const s of [1, -1]) { const an = add(new THREE.CylinderGeometry(0.008, 0.008, 0.14, 6), '#5a3a1a', 0.2, 0.5, s * 0.04, 0); an.rotation.x = s * 0.4; } add(new THREE.SphereGeometry(0.012, 8, 6), '#111', 0.25, 0.4, 0.05, 0); }
  else { add(new THREE.SphereGeometry(0.1, 16, 12), '#ff8a2a', 0, 0.12, 0).scale.set(1.4, 0.9, 0.9); add(new THREE.SphereGeometry(0.075, 14, 10), '#ff8a2a', 0.15, 0.2, 0); const tl = add(new THREE.CylinderGeometry(0.04, 0.01, 0.2, 8), '#ff8a2a', -0.18, 0.16, 0); tl.rotation.z = 1.1;
    for (const s of [1, -1]) add(new THREE.ConeGeometry(0.03, 0.06, 8), '#ff8a2a', 0.16, 0.29, s * 0.04); add(new THREE.SphereGeometry(0.03, 8, 6), '#ffffff', -0.27, 0.22, 0, 0); }
  return g; }
function buildScale() {
  const G = new THREE.Group(); G.position.set(SC[0], gs, SC[1]); sets.M.add(G); scaleRig.g = G;
  const brass = toon(THREE, '#e8b84a'), wood = toon(THREE, '#7a4a2a');
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.6, 0.12, 40), wood); base.position.y = 0.06; outline(THREE, base, 0.02); G.add(base);
  const post2 = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.6, 20), brass); post2.position.y = 0.9; outline(THREE, post2, 0.02); G.add(post2);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 12), brass); knob.position.y = 1.72; outline(THREE, knob, 0.02); G.add(knob);
  const beam = new THREE.Group(); beam.position.y = 1.65; G.add(beam); scaleRig.beam = beam;
  const bar = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.06, 0.06), brass); outline(THREE, bar, 0.02); beam.add(bar);
  const needle = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.4, 8), toon(THREE, '#ff3d4d')); needle.position.y = 0.22; beam.add(needle);
  scaleRig.pans = [-1.25, 1.25].map((x) => { const hang = new THREE.Group(); hang.position.x = x; beam.add(hang);
    for (const a of [0, 2.094, 4.189]) { const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.9, 6), toon(THREE, '#9a8a6a')); ch.position.set(Math.cos(a) * 0.22, -0.45, Math.sin(a) * 0.22); ch.rotation.set(Math.sin(a) * 0.24, 0, -Math.cos(a) * 0.24); hang.add(ch); }
    const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.36, 0.08, 40), brass); pan.position.y = -0.92; outline(THREE, pan, 0.02); hang.add(pan); return hang; });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.44, 32, 16, 0, 6.283, 0, Math.PI / 2), toon(THREE, '#8a5a32')); dome.scale.y = 0.75; dome.position.y = -0.88; outline(THREE, dome, 0.02); scaleRig.pans[0].add(dome);
  pile.im = swarm(800, antMat); pile.im.position.y = -0.88; scaleRig.pans[0].add(pile.im);
  const kinds = ['eleph', 'deer', 'bird', 'fox', 'bird', 'deer', 'bird'];
  const spots = [[0, 0, 0, 0.3], [-0.24, 0, 0.18, 1.2], [0.25, 0.42, 0.05, -0.4], [0.2, 0, -0.22, 2.2], [-0.1, 0.48, -0.05, 0.8], [-0.22, 0, -0.2, -0.6], [0.32, 0, 0.25, 1.9]];
  scaleRig.animals = kinds.map((k, i) => { const a = animal(k); const [x, y, z, r] = spots[i]; a.position.set(x, -0.88 + y, z); a.rotation.y = r; a.scale.setScalar(k === 'eleph' ? 1.15 : 1); scaleRig.pans[1].add(a); return a; });
}
function updateScale(t) { const tip = sm(13.0, 14.4, t); scaleRig.beam.rotation.z = 0.2 * tip + Math.sin(t * 1.3) * 0.03 * (1 - tip) + Math.sin(t * 6) * 0.012 * tip * (1 - sm(14.4, 15.5, t)); scaleRig.pans.forEach((p) => (p.rotation.z = -scaleRig.beam.rotation.z));
  const im = pile.im; for (let i = 0; i < im.count; i++) { const u = H(i, 21), a = H(i, 22) * 6.283 + t * (0.2 + H(i, 23) * 0.3) * (i % 2 ? 1 : -1); const el = Math.acos(1 - u); const r = 0.45; const x = Math.cos(a) * Math.sin(el) * r, z = Math.sin(a) * Math.sin(el) * r, y = Math.cos(el) * r * 0.75;
    setAnt(im, i, x, y, z, -a + (i % 2 ? 0 : Math.PI), 0.055, -(Math.PI / 2 - el) * 0.8); } im.instanceMatrix.needsUpdate = true;
  scaleRig.animals.forEach((a, i) => (a.position.y = -0.88 + [0, 0, 0.42, 0, 0.48, 0, 0][i] + Math.abs(Math.sin(t * 5 + i)) * 0.015)); }

// ---------- C: sky dome, clouds, mountains ----------
function buildSky() {
  const G = sets.C; city.sky = makeSkyDome(THREE, { r: 1800, sun: [0.55, 0.32, -0.77], zenith: '#2a62cc', horizon: '#dce8f6', warm: '#ffd9a8', cover: 0.5 }); G.add(city.sky);
  G.add(makeRidges(THREE, { cx: 0, cz: 0, r0: 700, r1: 1500, h: 210, haze: '#dce8f6', grass: '#6f9a5a', seed: 5, na: 300, nr: 36, freq: 0.006 }));
  const skyl = new THREE.MeshBasicMaterial({ color: '#c3d2ea', fog: false }); const parts = [];
  for (let i = 0; i < 260; i++) { const a = -Math.PI + i / 260 * Math.PI * 2, r = 560 + H(i, 31) * 60, h = 10 + H(i, 32) ** 2 * 60; const b = new THREE.BoxGeometry(14 + H(i, 33) * 10, h, 14); b.translate(0, h / 2, 0); b.rotateY(-a); b.translate(Math.cos(a) * r, 0, Math.sin(a) * r); parts.push(b); }
  G.add(new THREE.Mesh(mergeGeometries(parts), skyl));
}

// ---------- C: city ----------
function facadeTex(kind) { // 512px = 4x4 units of facade; plain pixel kept at (0,0) for roofs
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, 512, 512);
  const glass = (gx, gy, w, h, lit, seed) => { const g = x.createLinearGradient(gx, gy, gx + w * 0.6, gy + h); g.addColorStop(0, lit ? '#fff0b8' : '#cfe6ff'); g.addColorStop(0.45, lit ? '#ffd27a' : '#7fa8d8'); g.addColorStop(1, lit ? '#f0a848' : '#3d5f94'); x.fillStyle = g; x.fillRect(gx, gy, w, h);
    if (!lit) { x.fillStyle = 'rgba(255,255,255,0.35)'; x.beginPath(); x.moveTo(gx + w * 0.15, gy + h); x.lineTo(gx + w * 0.45, gy); x.lineTo(gx + w * 0.6, gy); x.lineTo(gx + w * 0.3, gy + h); x.fill(); }
    if (H(seed, 3) > 0.6) { x.fillStyle = 'rgba(240,235,220,0.8)'; x.fillRect(gx, gy, w, h * (0.2 + H(seed, 4) * 0.4)); } };
  if (kind === 0) { for (let r = 0; r < 8; r++) { x.fillStyle = '#e4e0d8'; x.fillRect(0, r * 64 + 52, 512, 6); for (let q = 0; q < 8; q++) { const gx = q * 64 + 12, gy = r * 64 + 10; x.fillStyle = '#9a968e'; x.fillRect(gx - 3, gy - 3, 46, 46); glass(gx, gy, 40, 40, H(r + 3, q * 7) > 0.88, r * 8 + q); x.fillStyle = '#9a968e'; x.fillRect(gx + 19, gy, 2, 40); x.fillStyle = '#cfcac0'; x.fillRect(gx - 5, gy + 42, 50, 5); } } }
  else if (kind === 1) { for (let r = 0; r < 8; r++) { glass(0, r * 64 + 4, 512, 54, false, r); x.fillStyle = '#5a6f8a'; x.fillRect(0, r * 64 + 56, 512, 8); for (let q = 0; q <= 8; q++) { x.fillStyle = '#e6eef8'; x.fillRect(q * 64 - 2, r * 64, 4, 64); } for (let q = 0; q < 8; q++) if (H(q, r + 9) > 0.9) { x.fillStyle = 'rgba(255,220,140,0.75)'; x.fillRect(q * 64 + 4, r * 64 + 8, 56, 46); } } }
  else if (kind === 2) { x.fillStyle = '#ffffff'; for (let i = 0; i < 2600; i++) { x.fillStyle = `rgba(150,110,90,${0.05 + H(i, 1) * 0.08})`; x.fillRect(H(i, 2) * 512, H(i, 3) * 512, 10, 4); }
    for (let r = 0; r < 8; r++) { for (let q = 0; q < 6; q++) { const gx = q * 85 + 16, gy = r * 64 + 14; x.fillStyle = '#6a5a52'; x.fillRect(gx - 4, gy - 4, 32, 42); glass(gx, gy, 24, 34, H(q, r + 30) > 0.85, r * 6 + q); }
      x.fillStyle = 'rgba(80,70,64,0.85)'; for (let q = 0; q < 3; q++) if (H(q, r + 50) > 0.45) { const bx = q * 170 + 20; x.fillRect(bx, r * 64 + 50, 130, 6); for (let k = 0; k < 9; k++) x.fillRect(bx + k * 16, r * 64 + 38, 3, 12); } } }
  else { x.fillStyle = '#3a3f4a'; x.fillRect(0, 0, 512, 512); for (let q = 0; q < 4; q++) { glass(q * 128 + 10, 150, 108, 330, H(q, 7) > 0.5, q); x.fillStyle = '#dfe4ea'; x.fillRect(q * 128 + 62, 150, 4, 330); }
    for (let q = 0; q < 4; q++) { const cols = ['#e8433a', '#2a9d8f', '#f4a261', '#3a6ea8', '#e9c46a']; x.fillStyle = cols[Math.floor(H(q, 11) * 5)]; x.fillRect(q * 128, 70, 128, 70); x.fillStyle = 'rgba(255,255,255,0.85)'; for (let k = 0; k < 8; k += 2) x.fillRect(q * 128 + k * 16, 70, 16, 70); x.fillStyle = '#ffffff'; x.font = 'bold 34px sans-serif'; x.fillText(['CAFE', 'SHOP', 'BANK', 'DELI', 'BOOKS', 'PIZZA'][Math.floor(H(q, 12) * 6)], q * 128 + 14, 50); } }
  x.fillStyle = '#ffffff'; x.fillRect(0, 0, 4, 4);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; return t; }
function boxGeo(w, h, d, tw = 4, th = 4) { // box with facade UVs scaled to its size (1 tile = 4 units); roof/floor uvs pinned to the plain corner
  const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv; const dims = [[d, h], [d, h], [0, 0], [0, 0], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; const [fw, fh] = dims[f]; if (!fw) uv.setXY(i, 0.004, 0.996); else uv.setXY(i, uv.getX(i) * fw / tw, uv.getY(i) * fh / th); }
  g.translate(0, h / 2, 0); return g; }
function buildCity() {
  const G = sets.C; city.sun = lights(G, '#ffe2bc', 2.6, '#cfe0ff', '#6a7a6a', 1.15, [80, 110, -60]);
  const sun = city.sun; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.08; sun.shadow.radius = 3; Object.assign(sun.shadow.camera, { left: -95, right: 95, top: 95, bottom: -95, near: 10, far: 450 }); sun.target.position.set(0, 0, -5);
  const fill = new THREE.DirectionalLight('#9fc2ff', 0.7); fill.position.set(-60, 40, 90); G.add(fill);
  // ground: blocks, sidewalks, road markings
  const rc = document.createElement('canvas'); rc.width = rc.height = 512; const rx = rc.getContext('2d'); rx.fillStyle = '#5a606c'; rx.fillRect(0, 0, 512, 512);
  rx.fillStyle = '#d3d6dc'; rx.fillRect(70, 70, 442, 442); rx.fillStyle = '#b9c8a4'; rx.fillRect(84, 84, 414, 414);
  rx.fillStyle = '#ffe27a'; for (let i = 90; i < 512; i += 46) { rx.fillRect(i, 33, 24, 4); rx.fillRect(33, i, 4, 24); } rx.fillStyle = '#f4f4f4'; for (let i = 0; i < 6; i++) { rx.fillRect(74 + i * 10, 4, 6, 62); rx.fillRect(4, 74 + i * 10, 62, 6); }
  const rt = new THREE.CanvasTexture(rc); rt.colorSpace = THREE.SRGBColorSpace; rt.wrapS = rt.wrapT = THREE.RepeatWrapping; rt.repeat.set(140, 140); rt.offset.set(0.047, 0.047); rt.anisotropy = 16;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: rt })); ground.receiveShadow = true; G.add(ground);
  // river with banks + bridges
  const river = new THREE.Mesh(new THREE.PlaneGeometry(1400, RIV[1] - RIV[0]).rotateX(-Math.PI / 2), toon(THREE, '#3f9fe0')); river.position.set(0, 0.06, (RIV[0] + RIV[1]) / 2); river.receiveShadow = true; G.add(river);
  for (const z of RIV) { const bank = new THREE.Mesh(new THREE.BoxGeometry(1400, 0.4, 0.8), toon(THREE, '#c9c2b4')); bank.position.set(0, 0.2, z); G.add(bank); }
  fx.ripples = []; for (let i = 0; i < 40; i++) { const r = new THREE.Mesh(new THREE.PlaneGeometry(3 + H(i, 1) * 4, 0.18).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#c8ecff', transparent: true, opacity: 0.6 })); r.position.set(-160 + H(i, 2) * 320, 0.08, RIV[0] + 1.5 + H(i, 3) * (RIV[1] - RIV[0] - 3)); G.add(r); fx.ripples.push(r); }
  for (const bx of [-60, 0, 60]) { const br = new THREE.Mesh(new THREE.BoxGeometry(5, 0.6, RIV[1] - RIV[0] + 2), toon(THREE, '#e8e2d6')); br.position.set(bx, 1.4, (RIV[0] + RIV[1]) / 2); outline(THREE, br, 0.04); G.add(br);
    for (const s of [-1, 1]) { const rail = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.5, RIV[1] - RIV[0] + 2), toon(THREE, '#ff6a4a')); rail.position.set(bx + s * 2.4, 1.95, (RIV[0] + RIV[1]) / 2); G.add(rail); }
    for (const z of [RIV[0] + 3, (RIV[0] + RIV[1]) / 2, RIV[1] - 3]) { const pier = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.7, 1.2, 10), toon(THREE, '#c9c2b4')); pier.position.set(bx, 0.6, z); G.add(pier); } }
  // buildings: 2x2 lots per 10-unit block; podium storefronts, facade shafts, ledges, parapets, setbacks, glass fins,
  // rooftop gear. Merged per material; lots under the giant stay separate so they can be crushed.
  const kinds = [facadeTex(0), facadeTex(1), facadeTex(2), facadeTex(3)]; const cols = ['#ffffff', '#f3efe6', '#e9e2d4', '#dfe4ea', '#f2e0d2', '#e6efe8', '#d8dde6'];
  const groups = new Map(); const add = (kind, col, geo) => { const key = kind + col; if (!groups.has(key)) groups.set(key, { kind, col, geos: [] }); groups.get(key).geos.push(geo); };
  const roofG = [], detG = [], trimG = [], finG = [], tankG = [], padG = []; city.crush = [];
  const bx = (w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y + h / 2, z); return g; };
  for (let gx = -16; gx <= 16; gx++) for (let gz = -16; gz <= 17; gz++) for (let q = 0; q < 4; q++) {
    const cx = gx * 10 + 5 + (q & 1 ? 1.8 : -1.8) + (H(gx, gz + q) - 0.5) * 0.3, cz = gz * 10 + 5 + (q & 2 ? 1.8 : -1.8) + (H(gz, gx + q) - 0.5) * 0.3;
    const wx = C + cx; if (Math.hypot(wx - TW[0], cz - TW[1]) < 8) continue; if (Math.abs(wx - RF[0]) < 4.5 && Math.abs(cz - RF[1]) < 4.5) continue; if (cz > RIV[0] - 3.5 && cz < RIV[1] + 3.5) continue;
    if (H(gx + 9, gz + q * 3) < 0.07) continue;
    const dAnt = Math.hypot((wx - AX) / 40, (cz - AZ) / 26); const dc = Math.hypot(cx, cz + 10) / 160;
    let h = 1.6 + Math.pow(H(gx * 3 + q, gz * 5 + q), 2.0) * 15 * Math.max(0.22, 1 - dc * 0.8); if (dAnt < 1) h = Math.min(h, 1.3 + H(gx, gz * 7 + q) * 1.8); if (gz > 8) h = Math.min(h, 1.4 + H(gx * 5, gz + q) * 3.2);
    const w = 2.2 + H(gx * 7 + q, gz) * 1.0, d = 2.2 + H(gx, gz * 7 + q) * 1.0; const kind = h > 9 ? (H(gx, gz + q) > 0.45 ? 1 : 0) : (H(gz + q, gx) > 0.5 ? 2 : 0); const col = cols[Math.floor(H(gx + 1, gz + 2 + q) * cols.length)];
    const P0 = 0.7; const parts = [], trims = [], fins = [], tops = [];
    const pod = boxGeo(w + 0.16, P0, d + 0.16, 4, P0); // storefront band: whole texture height over the podium
    trims.push(bx(w + 0.26, 0.08, d + 0.26, cx, P0, cz));
    let shaftH = h - P0; const shaft = boxGeo(w, shaftH, d); shaft.translate(0, P0, 0); parts.push(shaft);
    for (let yy = P0 + 2; yy < h - 0.6; yy += 2) trims.push(bx(w + 0.1, 0.07, d + 0.1, cx, yy, cz));
    let top = h, tw = w, td = d;
    if (h > 6 && H(gx, gz + 3 + q) > 0.4) { const h2 = h * (0.22 + H(gx, gz + 5) * 0.2); tw = w * 0.68; td = d * 0.68; const g2 = boxGeo(tw, h2, td); g2.translate(0, h, 0); parts.push(g2); trims.push(bx(w + 0.12, 0.22, d + 0.12, cx, h - 0.1, cz)); top = h + h2; }
    for (const [ox, oz, sx, sz] of [[0, td / 2, tw, 0.08], [0, -td / 2, tw, 0.08], [tw / 2, 0, 0.08, td], [-tw / 2, 0, 0.08, td]]) trims.push(bx(sx + 0.08, 0.28, sz + 0.08, cx + ox, top, cz + oz));
    if (kind === 1) for (const [ox, oz] of [[w / 2, d / 2], [-w / 2, d / 2], [w / 2, -d / 2], [-w / 2, -d / 2]]) fins.push(bx(0.14, h - P0, 0.14, cx + ox, P0, cz + oz));
    const bg = mergeGeometries(parts); bg.translate(cx, 0, cz); pod.translate(cx, 0, cz);
    const rf = new THREE.BoxGeometry(tw * 0.96, 0.08, td * 0.96); rf.translate(cx, top + 0.04, cz);
    const nAC = Math.floor(H(gx + q, gz) * 4); for (let k = 0; k < nAC; k++) tops.push(bx(0.5, 0.3, 0.4, cx + (H(k, gx + q) - 0.5) * tw * 0.6, top, cz + (H(gz + q, k) - 0.5) * td * 0.6));
    if (top > 11 && H(gx, gz + 4 + q) > 0.5) { const sp = new THREE.CylinderGeometry(0.05, 0.09, 3.2, 6); sp.translate(cx, top + 1.6, cz); tops.push(sp); }
    const tankHere = kind !== 1 && top < 9 && H(gx + 3, gz + q) > 0.6;
    if (dAnt < 0.8) {
      const grp = new THREE.Group(); grp.position.set(cx, 0, cz); G.add(grp); const m = new THREE.Mesh(bg, toon(THREE, col, { map: kinds[kind] })); m.position.set(-cx, 0, -cz); m.castShadow = m.receiveShadow = true; outline(THREE, m, 0.06); grp.add(m);
      const pm = new THREE.Mesh(pod, toon(THREE, '#ffffff', { map: kinds[3] })); pm.position.set(-cx, 0, -cz); grp.add(pm); city.crush.push(grp); continue; }
    add(kind, col, bg); add(3, '#ffffff', pod); trimG.push(...trims); finG.push(...fins); roofG.push(rf); detG.push(...tops);
    if (tankHere) { const tk = new THREE.CylinderGeometry(0.28, 0.28, 0.5, 12); tk.translate(cx + tw * 0.2, top + 0.55, cz - td * 0.2); tankG.push(tk); const cn = new THREE.ConeGeometry(0.32, 0.22, 12); cn.translate(cx + tw * 0.2, top + 0.91, cz - td * 0.2); tankG.push(cn); }
    if (kind === 1 && top > 12 && H(gx + 5, gz + q) > 0.55) { const pad = new THREE.CylinderGeometry(Math.min(tw, td) * 0.38, Math.min(tw, td) * 0.38, 0.06, 24); pad.translate(cx, top + 0.1, cz); padG.push(pad); }
  }
  const nonIdx = (gs) => gs.map((g) => (g.index ? g.toNonIndexed() : g));
  for (const { kind, col, geos } of groups.values()) { const m = new THREE.Mesh(mergeGeometries(geos), toon(THREE, col, { map: kinds[kind] })); m.castShadow = m.receiveShadow = true; if (kind !== 3) outline(THREE, m, 0.06); G.add(m); }
  const addM = (gs, col, o = 0, nonI = false) => { if (!gs.length) return; const m = new THREE.Mesh(mergeGeometries(nonI ? nonIdx(gs) : gs), toon(THREE, col)); m.castShadow = true; m.receiveShadow = true; if (o) outline(THREE, m, o); G.add(m); return m; };
  addM(trimG, '#f4f1ea', 0.03); addM(finG, '#e8eef6', 0.03); addM(roofG, '#8a93a3'); addM(detG, '#c4cad4', 0.02, true); addM(tankG, '#8a5a3a', 0.02, true);
  addM(padG, '#4a5160'); { const hs = []; for (const pg of padG) { pg.computeBoundingBox(); const c2 = pg.boundingBox.getCenter(new THREE.Vector3()); hs.push(bx(0.08, 0.02, 0.5, c2.x - 0.15, c2.y + 0.03, c2.z), bx(0.08, 0.02, 0.5, c2.x + 0.15, c2.y + 0.03, c2.z), bx(0.3, 0.02, 0.08, c2.x, c2.y + 0.03, c2.z)); } addM(hs, '#ffffff'); }
  // traffic on the road grid
  { const cg = mergeGeometries([new THREE.BoxGeometry(0.42, 0.13, 0.2).translate(0, 0.1, 0), new THREE.BoxGeometry(0.22, 0.1, 0.18).translate(-0.03, 0.2, 0)].map((g) => g.toNonIndexed()));
    city.cars = new THREE.InstancedMesh(cg, toon(THREE, '#ffffff'), 1600); city.cars.frustumCulled = false; G.add(city.cars); const cc = new THREE.Color();
    for (let i = 0; i < city.cars.count; i++) city.cars.setColorAt(i, cc.set(['#e63946', '#f4f4f4', '#1d3557', '#ffb703', '#2a9d8f', '#6c757d', '#111111'][Math.floor(H(i, 77) * 7)])); }
  // park trees around the plaza + along the river
  const treeG = [], trunkG = [];
  const cityTrees = []; const tree = (x, z, s) => cityTrees.push({ x, z, y: 0.02, s: s * 0.85 });
  for (let i = 0; i < 110; i++) { const a = H(i, 50) * 6.283, r = 6 + H(i, 51) * 26; tree(AX - C + Math.cos(a) * r * 1.4, AZ + Math.sin(a) * r * 0.8, 0.9 + H(i, 52) * 0.6); }
  for (let i = 0; i < 90; i++) tree(-170 + i * 3.8 + H(i, 53), (i % 2 ? RIV[0] - 2.2 : RIV[1] + 2.2), 0.8 + H(i, 54) * 0.4);
  G.add(forest(THREE, cityTrees.map((t, i) => ({ ...t, kind: i % 5 === 4 ? 'pine' : 'oak' }))));
  const park = new THREE.Mesh(new THREE.CircleGeometry(1, 64).rotateX(-Math.PI / 2), toon(THREE, '#8fd06a')); park.scale.set(44, 1, 26); park.position.set(AX - C, 0.03, AZ); park.receiveShadow = true; G.add(park);
  // tallest tower: tapering tiers, glass, spire, beacon
  const tw = new THREE.Group(); tw.position.set(TW[0] - C, 0, TW[1]); G.add(tw); city.tower = tw; const glass = toon(THREE, '#dcecff', { map: kinds[1] });
  let y = 0; const tiers = [[3.4, 6], [2.9, 6], [2.4, 5.5], [1.9, 5], [1.4, 4], [0.9, 3]];
  for (const [r, h] of tiers) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.88, r, h, 12), glass); m.position.y = y + h / 2; m.castShadow = true; outline(THREE, m, 0.06); tw.add(m); const ring = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.95, r * 0.95, 0.3, 12), toon(THREE, '#ffffff')); ring.position.y = y + h; tw.add(ring); y += h; }
  const spire = new THREE.Mesh(new THREE.ConeGeometry(0.4, 33 - y, 10), toon(THREE, '#eef4ff')); spire.position.y = y + (33 - y) / 2; outline(THREE, spire, 0.04); tw.add(spire); city.towerTop = new THREE.Object3D(); city.towerTop.position.y = 33; tw.add(city.towerTop);
  // the stick man's rooftop
  const rb = new THREE.Mesh(boxGeo(5, RF[2], 5), toon(THREE, '#fff0dc', { map: kinds[0] })); rb.position.set(RF[0] - C, 0, RF[1]); rb.castShadow = rb.receiveShadow = true; outline(THREE, rb, 0.05); G.add(rb);
  const roofC = document.createElement('canvas'); roofC.width = roofC.height = 512; { const x = roofC.getContext('2d'); x.fillStyle = '#7d8189'; x.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 26000; i++) { const v = 95 + H(i, 91) * 90; x.fillStyle = `rgba(${v},${v},${v + 6},0.55)`; x.fillRect(H(i, 92) * 512, H(i, 93) * 512, 2, 2); }
    x.strokeStyle = 'rgba(40,42,48,0.55)'; x.lineWidth = 3; for (let k = 0; k <= 4; k++) { x.beginPath(); x.moveTo(k * 128, 0); x.lineTo(k * 128, 512); x.stroke(); x.beginPath(); x.moveTo(0, k * 128); x.lineTo(512, k * 128); x.stroke(); }
    for (let i = 0; i < 14; i++) { x.fillStyle = `rgba(50,52,58,${0.12 + H(i, 94) * 0.15})`; x.beginPath(); x.ellipse(H(i, 95) * 512, H(i, 96) * 512, 20 + H(i, 97) * 50, 10 + H(i, 98) * 30, H(i, 99) * 3, 0, 7); x.fill(); } }
  const roofT = new THREE.CanvasTexture(roofC); roofT.colorSpace = THREE.SRGBColorSpace; roofT.wrapS = roofT.wrapT = THREE.RepeatWrapping; roofT.repeat.set(2, 2); roofT.anisotropy = 16;
  const rtop = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.05, 4.8), toon(THREE, '#ffffff', { map: roofT })); rtop.position.set(RF[0] - C, RF[2] + 0.025, RF[1]); rtop.receiveShadow = true; G.add(rtop);
  for (const [dx, dz, sx, sz] of [[0, 2.42, 4.9, 0.08], [0, -2.42, 4.9, 0.08], [2.42, 0, 0.08, 4.9], [-2.42, 0, 0.08, 4.9]]) { const pr = new THREE.Mesh(new THREE.BoxGeometry(sx, 0.12, sz), toon(THREE, '#d4d8e0')); pr.position.set(RF[0] - C + dx, RF[2] + 0.06, RF[1] + dz); G.add(pr); }
  const TK = [1.5, 1.5]; const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.6, 16), toon(THREE, '#8a5a3a')); tank.position.set(RF[0] - C + TK[0], RF[2] + 0.75, RF[1] + TK[1]); outline(THREE, tank, 0.02); G.add(tank);
  const hat = new THREE.Mesh(new THREE.ConeGeometry(0.4, 0.25, 16), toon(THREE, '#6a3a22')); hat.position.set(RF[0] - C + TK[0], RF[2] + 1.18, RF[1] + TK[1]); G.add(hat);
  for (const s of [-1, 1]) for (const s2 of [-1, 1]) { const lg = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.45, 6), toon(THREE, '#444')); lg.position.set(RF[0] - C + TK[0] + s * 0.25, RF[2] + 0.22, RF[1] + TK[1] + s2 * 0.25); G.add(lg); }
  for (let i = 0; i < 3; i++) { const ac = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.25, 0.3), toon(THREE, '#c4cad4')); ac.position.set(RF[0] - C + 1.2, RF[2] + 0.13, RF[1] - 1.5 + i * 0.5); outline(THREE, ac, 0.01); G.add(ac); }
  const rm = new THREE.Group(); rm.position.set(RF[0] - C, RF[2] + 0.05, RF[1]); rm.scale.setScalar(0.15); G.add(rm); roofMan = makeStickMan(THREE, { lw: 0.05 }); rm.add(roofMan.g); city.roofMan = rm;
  // giant ant
  giant = makeAnt(THREE); giant.g.scale.setScalar(AS); giant.g.position.set(AX - C, 0, AZ); G.add(giant.g);
  // tapped building under the lowest antenna dip
  let lo = null; for (let tt = 24; tt < 27.5; tt += 0.05) { poseGiant(tt); giant.tipL.getWorldPosition(V1); if (!lo || V1.y < lo.y) lo = V1.clone(); }
  const tb = new THREE.Mesh(boxGeo(4, lo.y - 0.3, 4), toon(THREE, '#eef2ff', { map: kinds[1] })); tb.position.set(lo.x - C, 0, lo.z); tb.castShadow = true; outline(THREE, tb, 0.06); G.add(tb); city.tapped = tb;
  // collapse dust (cartoon puffs), debris, shock ring; vinegar cloud
  fx.dust = []; for (let i = 0; i < 110; i++) { const d = new THREE.Sprite(new THREE.SpriteMaterial({ map: PUFF, color: ['#f2e2c4', '#e8d2ac', '#fff2dc'][i % 3], transparent: true, depthWrite: false })); const a = H(i, 60) * 6.283; d.userData = { a, r: 0.35 + H(i, 61) * 0.65, s: 5 + H(i, 62) * 7, h: H(i, 63), rot: H(i, 64) * 6 }; G.add(d); fx.dust.push(d); }
  fx.debris = []; for (let i = 0; i < 40; i++) { const d = new THREE.Mesh(new THREE.DodecahedronGeometry(0.4 + H(i, 70) * 0.8), toon(THREE, ['#9aa0aa', '#c8ccd4', '#5a2a16', '#7a8494'][i % 4], { flatShading: true })); outline(THREE, d, 0.06); const a = H(i, 71) * 6.283, el = 0.4 + H(i, 72) * 0.9, sp = 10 + H(i, 73) * 18; d.userData = { v: new THREE.Vector3(Math.cos(a) * Math.cos(el) * sp, Math.sin(el) * sp, Math.sin(a) * Math.cos(el) * sp), x0: (H(i, 74) - 0.5) * 50 }; G.add(d); fx.debris.push(d); }
  fx.ring = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 96).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#fff4dc', transparent: true, side: THREE.DoubleSide })); fx.ring.position.set(AX - C, 0.5, AZ); G.add(fx.ring);
  const GAS = glowTex([[0, 'rgba(255,255,255,0.75)'], [0.45, 'rgba(255,255,255,0.35)'], [1, 'rgba(255,255,255,0)']]); fx.vin = []; for (let i = 0; i < 34; i++) { const v = new THREE.Sprite(new THREE.SpriteMaterial({ map: GAS, color: ['#e2f07a', '#cfe25a', '#f2f7b0'][i % 3], transparent: true, opacity: 0.5, depthWrite: false })); v.userData = { o: new THREE.Vector3((H(i, 80) - 0.5) * 4, H(i, 81) * 1.6, (H(i, 82) - 0.5) * 3), s: 0.6 + H(i, 83) * 0.9 }; G.add(v); fx.vin.push(v); }
  fx.stink = []; for (let i = 0; i < 3; i++) { const pts = []; for (let j = 0; j <= 12; j++) pts.push(new THREE.Vector3(Math.sin(j * 1.2) * 0.012, j * 0.008, 0)); const s = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.0028, 6), new THREE.MeshBasicMaterial({ color: '#6a8a10', transparent: true })); G.add(s); fx.stink.push(s); }
}
function poseGiant(t) { const a = giant;
  const rear = kf(t, [[21.4, 0], [22.4, 1], [23.5, 1], [24.5, 0.5], [29.2, 0.5], [30.2, 0.3], [40.3, 0.3], [41.2, 0]]);
  const walk = kf(t, [[20.9, 0.12], [21.5, 0]]);
  const yaw = kf(t, [[21, 0], [21.6, 0.2], [23.4, 0.2], [24.3, -0.45], [27.6, -0.45], [28.2, 0.5], [40.2, 0.3], [42.2, 0]]) + 0.08 * Math.sin(t * 0.9) * (t < 21 ? 1 : 0.4);
  const pitch = kf(t, [[23.4, 0], [24.3, -0.25], [27.6, -0.25], [28.2, -0.1], [40.4, -0.1], [42.2, -0.3]]);
  const tap = kf(t, [[23.6, 0], [24.4, 1]]) * (0.6 + Math.sin(t * 5.5) * 0.45) * (1 - sm(27.3, 27.8, t));
  const mand = kf(t, [[21.9, 0.3], [22.6, 0.7], [23.6, 0.3], [27.7, 0.2], [28.0, 0.9], [29.0, 0.5], [40.4, 0.6], [42.2, 0]]);
  const splay = sm(40.5, 42.2, t), shiver = Math.sin(t * 13) * 0.05 * sm(39.5, 40.5, t) * (1 - splay);
  a.pose(t, { rear, walk, splay, mand, look: [yaw + shiver, pitch], antTap: tap, tilt: -0.05 * splay });
  a.g.position.y = -a.ground() - 0.6 * sm(41.6, 42.3, t); }
function buildSwarm() {
  const G = sets.C; ants.sky = swarm(8000, toon(THREE, '#2a120a')); G.add(ants.sky);
  city.vortex = new THREE.Vector3(AX - C + 4, 30, AZ);
  fx.core = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 3), toon(THREE, '#3a160a')); fx.core.position.copy(city.vortex); outline(THREE, fx.core, 0.05); G.add(fx.core);
}
function updateSwarm(t) { const im = ants.sky, k = sm(16.1, 18.6, t), v = city.vortex;
  for (let i = 0; i < im.count; i++) { const a0 = H(i, 91) * 6.283, el = 0.05 + H(i, 92) * 0.5, R0 = 150 + H(i, 93) * 90; const ph = Math.min(1, Math.max(0, k * 1.35 - H(i, 94) * 0.35));
    const e = ph * ph * (3 - 2 * ph); const r = lerp(R0, 2 + H(i, 95) * 6, e); const spin = a0 + e * (3 + H(i, 96) * 2) + t * 0.6 * e; const yy = lerp(Math.sin(el) * R0 * 0.25 + 8, v.y + (H(i, 97) - 0.5) * 8 * (1 - e * 0.6), e);
    const x = v.x + Math.cos(spin) * r, z = v.z + Math.sin(spin) * r * 0.7; setAnt(im, i, x, yy, z, -spin - Math.PI / 2, 0.9 * (0.8 + H(i, 98) * 0.5), Math.sin(t * 4 + i) * 0.3); }
  im.instanceMatrix.needsUpdate = true; fx.core.scale.setScalar(0.5 + 7 * sm(17.0, 18.8, t)); fx.core.rotation.set(t, t * 1.3, 0); }
function updateC(t) {
  const swarmOn = t >= 16.0 && t < 18.95; ants.sky.visible = fx.core.visible = swarmOn; if (swarmOn) updateSwarm(t);
  city.tapped.visible = t < 30;
  giant.g.visible = t >= 18.9; if (giant.g.visible) poseGiant(t);
  { const im = city.cars; for (let i = 0; i < im.count; i++) { const alongX = i % 2 === 0, lane = Math.floor(H(i, 1) * 33) - 16, dir = H(i, 2) > 0.5 ? 1 : -1; const L = 340; let u = ((H(i, 3) * L + t * (1.2 + H(i, 4) * 0.8) * dir) % L + L) % L - L / 2;
    const road = lane * 10, off = dir * 0.2; if (alongX) { if (Math.abs(road - 38) < 9) u = 999; setAnt(im, i, u, 0, road + off, dir > 0 ? 0 : Math.PI, 1); } else { if (u > RIV[0] - 1 && u < RIV[1] + 1 && Math.abs(road) % 60 !== 0) u = 999; setAnt(im, i, road + off, 0, u, dir > 0 ? -Math.PI / 2 : Math.PI / 2, 1); } } im.instanceMatrix.needsUpdate = true; }
  fx.ripples.forEach((r, i) => { r.position.x = -160 + ((H(i, 2) * 320 + t * (2 + H(i, 4) * 2)) % 320); r.material.opacity = 0.35 + 0.3 * Math.sin(t * 2 + i); });
  const fall = sm(41.7, 42.2, t); for (const m of city.crush) m.scale.y = lerp(1, 0.12, fall);
  // rooftop man
  const rm = roofMan, br = Math.sin(t * 2.2) * 0.012; let p;
  if (t < 30) { p = { ...POSE.stand, lean: -0.25, aL: [0.6 + Math.sin(t * 2) * 0.05, 0.4], aR: [-0.2, 0.3], x: 0, y: 0.9 + br, face: t < 25.2 ? 'o' : t < 26.2 ? 'scream' : 'worry', look: [0, 1], yaw: city.manYaw ?? Math.PI, sweat: t > 25.2, f: 1 };
    if (t > 25.0) { const j = Math.max(0, Math.sin(t * 5.5 - 0.6)) ** 8; p.y += j * 0.12; p.aL = [2.4 * j + 0.6 * (1 - j), 0.4]; p.aR = [2.2 * j - 0.2 * (1 - j), 0.3]; } }
  else { const pinch = sm(46.5, 46.85, t); p = { ...POSE.stand, lean: 0.12, aR: [lerp(-0.2, 2.25, pinch), lerp(0.3, 2.7, pinch)], aL: [0.9 + Math.sin(t * 14) * 0.5 * pinch, 1.6], x: 0, y: 0.9 + br, face: t < 46.6 ? 'worry' : 'disgust', look: [0, -0.2], yaw: 0.15, sweat: true, f: 1, wind: [-1, 0.1, 0], flutter: 0.8 }; }
  city.roofMan.rotation.y = t < 30 ? (city.manYaw ?? Math.PI) : 0.44; p.yaw = t < 30 ? 0 : 0.0;
  p.wind = p.wind ?? [-1, 0.2, 0.1]; p.flutter = p.flutter ?? 0.5; rm.pose(p, t);
  // collapse dust: low rolling cartoon puffs that settle into a haze
  const bt = t - 41.7; const sp = V2.set(AX - C, 0, AZ);
  fx.dust.forEach((d, i) => { const u = d.userData; d.visible = bt > 0 && t < 46.3; if (!d.visible) return; const e = 1 - Math.exp(-bt * 1.1); const R = 10 + e * 52 * u.r;
    d.position.set(sp.x + Math.cos(u.a) * R * 1.35, 1.5 + u.h * 6 * e + (i % 4) * 0.7, sp.z + Math.sin(u.a) * R * 0.85); d.scale.setScalar(u.s * (0.5 + e * 1.1)); d.material.rotation = u.rot + bt * 0.2; d.material.opacity = 0.95 * (1 - sm(43.2, 46.0, t) * 0.85); });
  fx.debris.forEach((d) => { const u = d.userData; d.visible = bt > 0 && bt < 2.6; if (!d.visible) return; d.position.set(sp.x + u.x0 + u.v.x * bt, 2 + u.v.y * bt - 9.8 * bt * bt, sp.z + u.v.z * bt); d.rotation.set(bt * 5, bt * 4, 0); });
  fx.ring.visible = bt > 0 && bt < 2.5; if (fx.ring.visible) { const s = 6 + bt * 45; fx.ring.scale.set(s * 1.35, 1, s * 0.9); fx.ring.material.opacity = 0.8 * (1 - sm(0.6, 2.5, bt)); }
  // vinegar cloud rolling over the roof
  const vk = sm(46.0, 48.6, t); fx.vin.forEach((v, i) => { const u = v.userData; v.visible = t > 46.0 && t < 49.0; if (!v.visible) return;
    v.position.set(RF[0] - C - 2.6 + vk * 1.7 + u.o.x * 0.35, RF[2] + 0.1 + u.o.y * 0.3, RF[1] - 1.6 + vk * 1.0 + u.o.z * 0.3); v.scale.setScalar(u.s * 0.75 * (0.5 + 0.5 * vk) * (0.85 + 0.08 * Math.sin(t * 3 + i))); v.material.rotation = t * 0.2 + i; });
  fx.stink.forEach((s, i) => { s.visible = t > 46.6 && t < 49.0; const ph = (t * 1.2 + i / 3) % 1; s.position.set(RF[0] - C + (i - 1) * 0.03, RF[2] + 0.26 + ph * 0.05, RF[1] + 0.02); s.material.opacity = Math.sin(ph * Math.PI); });
}
function cityShake(t, cam) { let a = 0; if (t > 41.65 && t < 44.1) a = 0.9 * Math.exp(-(t - 41.7) * 1.6); else if (t > 40.3 && t < 41.65) a = 0.1;
  if (t > 25 && t < 27.5) a = Math.max(0, Math.sin(t * 5.5 - 0.6)) ** 8 * 0.012;
  if (a > 0) { cam.position.x += Math.sin(t * 83) * a; cam.position.y += Math.cos(t * 71) * a; cam.updateMatrixWorld(); } }

// ---------- Q: square-cube law blueprint ----------
function buildCube() {
  const G = sets.Q; G.add(new THREE.HemisphereLight('#bfe0ff', '#10204a', 1.6)); const d = new THREE.DirectionalLight('#ffffff', 1.4); d.position.set(3, 6, 5); G.add(d);
  const grid = new THREE.GridHelper(60, 60, '#3aa8ff', '#1d4f8a'); grid.material.transparent = true; grid.material.opacity = 0.55; G.add(grid);
  const wall = new THREE.GridHelper(60, 60, '#3aa8ff', '#1d4f8a'); wall.rotation.x = Math.PI / 2; wall.position.z = -5; wall.material.transparent = true; wall.material.opacity = 0.3; G.add(wall);
  const mkBox = (s, col) => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(s, s, s), new THREE.MeshToonMaterial({ color: col, transparent: true, opacity: 0.6 })); g.add(m);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(s, s, s)), new THREE.LineBasicMaterial({ color: '#e8f6ff' })); g.add(e); g.userData.m = m; return g; };
  cube.small = mkBox(1, '#5ad1ff'); cube.small.position.set(-1.6, 0.5, 0); G.add(cube.small);
  cube.parts = []; for (let i = 0; i < 8; i++) { const b = mkBox(0.98, '#5ad1ff'); const x = (i & 1) - 0.5, y = ((i >> 1) & 1), z = ((i >> 2) & 1) - 0.5; b.userData.home = new THREE.Vector3(1.4 + x, y + 0.5, z); G.add(b); cube.parts.push(b); }
  cube.face = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ color: '#ffb02a', transparent: true, opacity: 0, side: THREE.DoubleSide })); cube.face.position.set(1.4, 1, 1.01); G.add(cube.face);
  cube.faceS = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#ffb02a', transparent: true, opacity: 0, side: THREE.DoubleSide })); cube.faceS.position.set(-1.6, 0.5, 0.51); G.add(cube.faceS);
  const fl = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(2, 2, 2, 2)), new THREE.LineBasicMaterial({ color: '#ffffff' })); fl.position.copy(cube.face.position); fl.position.z += 0.005; G.add(fl);
  // tiny glowing ant silhouettes on top for the link to ants
  const sa = makeAnt(THREE); sa.pose(31, { mand: 0.3 }); sa.g.scale.setScalar(0.55); sa.g.position.set(-1.75, 1.0 - sa.ground(), 0); G.add(sa.g); cube.sa = sa;
  const ba = makeAnt(THREE); ba.pose(31, { mand: 0.3 }); ba.g.scale.setScalar(1.1); ba.g.position.set(1.15, 2.0 - ba.ground(), 0); G.add(ba.g); cube.ba = ba;
}
function updateQ(t) { cube.small.position.y = 0.5;
  cube.parts.forEach((b, i) => { const k = sm(30.3 + i * 0.12, 30.6 + i * 0.12, t); const h = b.userData.home; b.position.set(h.x, h.y + (1 - k) * 4, h.z); b.scale.setScalar(Math.max(0.001, k)); b.rotation.y = (1 - k) * 2;
    const red = sm(32.0 + i * 0.07, 32.2 + i * 0.07, t); b.userData.m.material.color.set('#5ad1ff').lerp(new THREE.Color('#ff3d4d'), red); b.userData.m.material.opacity = 0.6 + red * 0.25; });
  const st = sm(31.2, 31.5, t) * (1 - sm(31.9, 32.1, t) * 0.6); cube.face.material.opacity = st * 0.85; cube.faceS.material.opacity = st * 0.85;
  cube.small.userData.m.material.color.set('#5ad1ff').lerp(new THREE.Color('#ff3d4d'), sm(32.0, 32.2, t));
  cube.sa.pose(t, { walk: 0.3, mand: 0.3 }); cube.sa.g.position.y = 1.0 - cube.sa.ground();
  const sq = sm(32.6, 33.4, t); cube.ba.pose(t, { splay: sq * 0.7, mand: 0.3 }); cube.ba.g.position.y = 2.0 - cube.ba.ground(); cube.ba.g.visible = t > 31.4; cube.ba.g.scale.setScalar(1.1 * sm(31.4, 31.7, t) + 0.001); }

// ---------- X: x-ray of the side: spiracles + tracheae ----------
const SPI = [[0.03, 0.215], [0.12, 0.24], [-0.16, 0.22], [-0.26, 0.21], [-0.35, 0.205], [-0.44, 0.205], [-0.52, 0.21]];
function buildXray() {
  const G = sets.X; lights(G, '#ffe2c0', 2.3, '#e0d8ff', '#5a3a50', 1.4, [2, 6, 6]);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(12, 64).rotateX(-Math.PI / 2), toon(THREE, '#6a5a7a')); G.add(fl);
  xa = makeAnt(THREE); xa.g.scale.setScalar(8); G.add(xa.g);
  xr.mats = []; const seen = new Map();
  xa.g.traverse((m) => { if (!m.isMesh) return; if (!seen.has(m.material)) { const o = m.material; const c2 = o.clone(); c2.onBeforeCompile = o.onBeforeCompile; c2.customProgramCacheKey = o.customProgramCacheKey; c2.transparent = true; c2.userData.c0 = o.color.clone(); c2.userData.ink = o.side === THREE.BackSide; seen.set(o, c2); xr.mats.push(c2); } m.material = seen.get(m.material); });
  xa.pose(36, { mand: 0.25 }); xa.g.position.set(-0.6, -xa.ground(), 0); xa.g.updateMatrixWorld(true);
  const body = xa.body; const surf = (x, y) => {
    if (x > -0.07) { const dx = (x - 0.06) / 0.13, dy = (y - 0.245) / 0.07; return Math.sqrt(Math.max(0.05, 1 - dx * dx - dy * dy)) * 0.072; }
    if (x > -0.2) return 0.045; const dx = (x + 0.37) / 0.215, dy = (y - 0.2) / 0.165; return Math.sqrt(Math.max(0.05, 1 - dx * dx - dy * dy)) * 0.165; };
  xr.spi = SPI.map(([x, y]) => { const z = surf(x, y) + 0.004; const g = new THREE.Group(); g.position.set(x, y, z); body.add(g); const s = x > -0.2 ? 0.011 : 0.015;
    const hole = new THREE.Mesh(new THREE.CircleGeometry(s, 20), new THREE.MeshBasicMaterial({ color: '#0a0503' })); g.add(hole); const rim = new THREE.Mesh(new THREE.RingGeometry(s, s * 1.6, 24), new THREE.MeshBasicMaterial({ color: '#ffb02a' })); rim.position.z = 0.0005; g.add(rim); return g; });
  const tm = new THREE.MeshBasicMaterial({ color: '#8fe8ff', transparent: true, opacity: 0, depthTest: false }); xr.tm = tm;
  const trunk = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(0.2, 0.26, 0.01), new THREE.Vector3(0.05, 0.23, 0.02), new THREE.Vector3(-0.15, 0.22, 0.02), new THREE.Vector3(-0.37, 0.2, 0.02), new THREE.Vector3(-0.53, 0.2, 0.01)]), 64, 0.007, 8), tm); trunk.renderOrder = 50; body.add(trunk);
  xr.paths = SPI.map(([x, y], i) => { const a = xr.spi[i].position; const cv = new THREE.CatmullRomCurve3([a.clone().add(new THREE.Vector3(0, 0, 0.14)), a.clone(), new THREE.Vector3(x + 0.01, y - 0.01, a.z * 0.45), new THREE.Vector3(x + 0.02, y, 0.02)]);
    const br = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cv.points.slice(1)), 24, 0.005, 6), tm); br.renderOrder = 50; body.add(br);
    for (let k = 0; k < 4; k++) { const st = cv.getPoint(0.5 + k * 0.1); const tw2 = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([st, st.clone().add(new THREE.Vector3((H(i, k) - 0.5) * 0.07, (H(k, i) - 0.5) * 0.07, -0.01)), st.clone().add(new THREE.Vector3((H(i, k) - 0.5) * 0.1, (H(k, i) - 0.5) * 0.1 - 0.02, -0.02))]), 8, 0.0025, 5), tm); tw2.renderOrder = 50; body.add(tw2); }
    return cv; });
  const om = new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,255,255,1)'], [0.35, 'rgba(140,220,255,0.9)'], [1, 'rgba(80,160,255,0)']]), transparent: true, depthTest: false, fog: false });
  xr.o2 = []; for (let i = 0; i < 84; i++) { const s = new THREE.Sprite(om.clone()); s.renderOrder = 60; s.scale.setScalar(0.024); s.userData = { p: i % SPI.length, o: H(i, 3) }; body.add(s); xr.o2.push(s); }
  xr.red = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,60,60,0.9)'], [0.5, 'rgba(255,40,40,0.35)'], [1, 'rgba(255,0,0,0)']]), transparent: true, depthTest: false, fog: false })); xr.red.renderOrder = 55; xr.red.position.set(-0.22, 0.21, 0.02); xr.red.scale.set(0.55, 0.24, 1); body.add(xr.red);
  xr.scan = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.6), new THREE.MeshBasicMaterial({ color: '#bff4ff', transparent: true, opacity: 0, depthTest: false, blending: THREE.AdditiveBlending })); xr.scan.renderOrder = 70; body.add(xr.scan);
}
const XRAY = new THREE.Color('#9fe6ff'), INKX = new THREE.Color('#2a6a9a');
function updateX(t) { xa.pose(t, { mand: 0.25 + Math.sin(t * 3) * 0.05, look: [0, -0.05], antTap: Math.sin(t * 2) * 0.2 }); xa.g.position.y = -xa.ground();
  const xk = sm(36.5, 37.4, t); for (const m of xr.mats) { m.color.copy(m.userData.c0).lerp(m.userData.ink ? INKX : XRAY, xk); m.opacity = 1 - xk * (m.userData.ink ? 0.5 : 0.7); m.depthWrite = xk < 0.5; } xr.tm.opacity = xk;
  const sc = sm(36.4, 37.5, t); xr.scan.material.opacity = Math.sin(sc * Math.PI) * 0.9; xr.scan.position.set(lerp(0.35, -0.65, sc), 0.22, 0.2);
  const flow = sm(35.9, 36.3, t), die = sm(38.4, 39.4, t);
  xr.o2.forEach((s) => { const u = s.userData, cv = xr.paths[u.p]; const f = (u.o + t * 0.35) % 1; const reach = 0.3 + 0.45 * (1 - die); s.visible = flow > 0.01 && f < reach; if (!s.visible) return;
    s.position.copy(cv.getPoint(Math.min(1, f / 0.75))); s.material.opacity = flow * (1 - sm(reach - 0.2, reach, f)); });
  xr.red.material.opacity = sm(38.4, 38.9, t) * (0.7 + 0.3 * Math.sin(t * 8)); xr.spi.forEach((g, i) => g.scale.setScalar(1 + 0.25 * Math.sin(t * 6 + i) * flow)); }

// ---------- per-frame ----------
function showSet(s) {
  const { scene } = ctx; for (const [k, g] of Object.entries(sets)) g.visible = k === s; scene.background = { L: leafBg, M: null, C: null, Q: bpBg, X: xBg }[s];
  const f = { L: ['#d6f0c0', 30, 90], M: ['#d4e8f8', 30, 125], C: ['#dce8f6', 170, 620], Q: ['#06142e', 1e4, 2e4], X: ['#7a6ab0', 1e4, 2e4] }[s]; scene.fog.color.set(f[0]); scene.fog.near = f[1]; scene.fog.far = f[2];
}
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1];
  const on = !!prev && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1 }; }
// slow floating drift on every shot (parallax, never static)
const DRIFT = { L: 0.012, M: 0.035, C: 0.25, Q: 0.04, X: 0.05 };
function drift(cam, set, t) { let a = DRIFT[set]; if (set === 'L' && t < 4.6) a *= grow(t); if (set === 'C' && t > 23.7 && t < 27.5 || t > 46.3 && t < 49) a = 0.004;
  cam.position.x += Math.sin(t * 0.63) * a; cam.position.y += Math.sin(t * 0.81 + 1.3) * a * 0.6; cam.position.z += Math.sin(t * 0.47 + 2.1) * a * 0.5; cam.updateMatrixWorld(); }
const UPD = { L: updateL, M: updateM, C: updateC, Q: updateQ, X: updateX };
export function update(t) {
  const tr = trans(t); const { camera } = ctx; meadow.update(t); fx.skyM.update(t); city.sky.update(t);
  if (tr.cur.set === 'L' && t < 4.6) { const s = grow(t), q = leafCam(s, t); camera.position.set(...q.pos); camera.lookAt(...q.look); }
  drift(camera, tr.cur.set, t);
  const act = new Set([tr.cur.set]); if (tr.on) act.add(tr.prev.set);
  for (const k of act) UPD[k](t);
  if (tr.cur.set === 'C') cityShake(t, camera);
  showSet(tr.cur.set); updateDiagrams(t);
  fx.flash.style.opacity = sm(18.75, 18.9, t) * (1 - sm(18.9, 19.6, t)) * 0.8;
}
function updateM(t) { updateTrails(t); heap.g.visible = t > 7.5 && t < 11.3; if (heap.g.visible) updateHeap(t); updateScale(t);
  const br = Math.sin(t * 2.2) * 0.012; let p;
  if (t < 7.7) p = { ...POSE.stand, aR: [-0.12 + 0.25 * Math.sin(t * 2), 0.2], x: 0, y: 0.9 + br, face: 'grin', yaw: 0.3, look: [0.3 * Math.sin(t * 0.8), 0.2] };
  else { const k = sm(7.7, 8.3, t); p = { ...POSE.stand, lean: 0.05, aL: [2.6 + Math.sin(t * 11) * 0.35, 0.4], aR: [2.4 + Math.sin(t * 10 + 1) * 0.35, 0.5], x: 0, y: 0.9 + br + Math.sin(t * 9) * 0.02, face: 'worry', look: [0, 0.3], yaw: 0.15, sweat: true }; p = mixPose({ ...POSE.stand, x: 0, y: 0.9 }, p, k); p.face = k < 0.3 ? 'o' : t < 9.5 ? 'scream' : 'worry'; p.sweat = true; }
  p.f = 1; p.wind = [-1, 0.2, 0.1]; p.flutter = 0.5; p.y += g0; man.pose(p, t); man.g.visible = t < 11.2; }

const WP = new THREE.Vector3();
function postFx(t, s, cam) {
  const o = { lens: [0, 0, 0, 0], lens2: [0, 0, 0, 0], shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.18, threshold: 0.9, vig: 0.24, sat: 1.1 };
  if (s === 'L') { o.vig = 0.3; if (t < 4.4) { for (const a of [0.85, 1.85, 2.85]) if (t > a && t < a + 0.6) { ants.L.body.getWorldPosition(WP); const q = screenOf(THREE, cam, WP, 1); o.shock = [q.x, q.y, (t - a) * 0.9, 0.035 * (1 - sm(a, a + 0.6, t))]; o.ca = 0.01 * (1 - sm(a, a + 0.5, t)); } } }
  else if (s === 'C') {
    if (t > 16.3 && t < 18.9) { o.blur = 0.03 * sm(16.6, 18.6, t); o.vig = 0.36; }
    if (t > 18.9 && t < 20.4) { fx.core.getWorldPosition(WP); const q = screenOf(THREE, cam, WP, 1); o.shock = [q.x, q.y, (t - 18.9) * 0.7, 0.05 * (1 - sm(19.0, 20.4, t))]; o.ca = 0.012 * (1 - sm(18.9, 19.8, t)); }
    if (t > 27.5 && t < 28.3) o.ca = 0.014 * (1 - sm(27.6, 28.3, t));
    const bt = t - 41.7; if (bt > 0 && bt < 2.4) { WP.set(AX, 1, AZ); const q = screenOf(THREE, cam, WP, 1); o.shock = [q.x, q.y, bt * 0.55, 0.02 * (1 - sm(0.2, 2.2, bt))]; o.ca = 0.006 * (1 - sm(0, 1.4, bt)); }
  } else if (s === 'Q') { o.bloom = 0.25; o.threshold = 0.85; o.vig = 0.4; }
  else if (s === 'X') { o.bloom = 0.22; o.threshold = 0.85; o.vig = 0.34; }
  return o;
}
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = '';
  const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  if (tr.on) { shotCamera(camB, [tr.prev], tr.prev.end - 1e-3); camB.far = 2400; camB.updateProjectionMatrix(); drift(camB, tr.prev.set, tr.prev.end); camB.updateMatrixWorld(); drawB = () => { showSet(tr.prev.set); renderer.render(scene, camB); }; }
  const fxA = postFx(t, tr.cur.set, camera);
  post.frame({ drawA: () => { showSet(tr.cur.set); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...fxA });
}

// ---------- blueprint diagrams ----------
const UNITS = ['', 'THOUSAND', 'MILLION', 'BILLION', 'TRILLION', 'QUADRILLION'];
function buildDiagrams() {
  D = makeDiagram(document.getElementById('stage'));
  dg.fused = D.panel({ label: 'ANTS FUSED', value: '1', unit: '', color: DC.amber, bar: true }); dg.fusedU = dg.fused.d.querySelector('.dg-unit');
  dg.count = D.panel({ label: 'ANTS ALIVE RIGHT NOW', value: '0', unit: 'QUADRILLION', sub: '20,000,000,000,000,000' });
  dg.per = D.panel({ label: 'FOR EVERY HUMAN', value: '0', unit: 'ANTS', color: DC.amber, sub: '8 BILLION HUMANS ON EARTH' });
  dg.antsT = D.tag('ALL ANTS', DC.amber); dg.antsL = D.leader(DC.amber); dg.wildT = D.tag('WILD BIRDS + MAMMALS', DC.cyan); dg.wildL = D.leader(DC.cyan);
  dg.bio = D.panel({ label: 'TOTAL WEIGHT (CARBON)', value: '12 > 9', unit: 'MEGATONS', sub: 'ANTS  vs  EVERY WILD BIRD + MAMMAL' });
  dg.fuse = D.panel({ label: 'FUSING ALL ANTS', value: '0%', color: DC.amber, bar: true });
  dg.len = D.dim(DC.cyan, '1.4 KM LONG');
  dg.towerH = D.dim(DC.white, '828 M'); dg.antH = D.dim(DC.amber, '1.1 KM'); dg.towerT = D.tag("WORLD'S TALLEST BUILDING", DC.white); dg.towerL = D.leader(DC.white);
  dg.antenna = D.panel({ label: 'ONE ANTENNA', value: '≈ 500', unit: 'M', sub: 'LONGER THAN A CITY BLOCK' }); dg.antTip = D.leader(DC.cyan);
  dg.twist = D.panel({ label: "BUT HERE'S", value: 'THE BIZARRE PART', color: DC.red }); dg.twist.d.querySelector('.dg-val').style.fontSize = '84px';
  dg.size = D.panel({ label: 'SQUARE-CUBE LAW', value: 'SIZE ×2', color: DC.white }); dg.size.d.querySelector('.dg-val').style.fontSize = '88px';
  dg.str = D.panel({ label: 'STRENGTH', value: '×4', unit: 'AREA', color: DC.amber, bar: true }); dg.wt = D.panel({ label: 'WEIGHT', value: '×8', unit: 'VOLUME', color: DC.red, bar: true });
  for (const p of [dg.str, dg.wt]) p.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.lungs = D.panel({ label: 'ANTS HAVE', value: 'NO LUNGS', color: DC.red, sub: 'JUST TINY HOLES IN THEIR SIDES' });
  dg.spiT = D.tag('SPIRACLES', DC.amber); dg.spiL1 = D.leader(DC.amber); dg.spiL2 = D.leader(DC.amber);
  dg.o2 = D.panel({ label: 'AIR REACHING THE MIDDLE', value: '100%', color: DC.cyan, bar: true });
  dg.timer = D.panel({ label: 'TIME LEFT', value: '10 S', sub: 'LEGS BUCKLE · NO OXYGEN', color: DC.red, bar: true });
  dg.pileW = D.dim(DC.amber, '≈ 1 KM PILE OF ANT');
  dg.smell = D.panel({ label: 'FORMIC ACID', value: 'VINEGAR', unit: 'SMELL', color: DC.lime }); dg.cloudL = D.leader(DC.lime);
}
function updateDiagrams(t) {
  const cam = ctx.camera; cam.updateMatrixWorld(); const W = (o) => o.getWorldPosition(new THREE.Vector3());
  const fd = (a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t)); const TOP = 290;
  // hook: ants fused counter, exponential
  let k = fd(0.5, 4.4); dg.fused.place(540, TOP - 40, k); { const e = sm(0.7, 3.6, t); const n = Math.pow(10, e * 16.3) * 1.0; const u = Math.min(5, Math.floor(Math.log10(Math.max(1, n)) / 3)); const v = n / Math.pow(1000, u);
    dg.fused.set(e >= 1 ? '20' : fmt(v)); const ut = e >= 1 ? 'QUADRILLION' : UNITS[u]; if (dg.fusedU.textContent !== ut) dg.fusedU.textContent = ut; dg.fused.bar(e); }
  k = fd(4.7, 7.7); dg.count.place(540, TOP - 40, k); dg.count.set(fmt(20 * sm(4.8, 7.0, t)));
  k = fd(7.9, 11.1); dg.per.place(540, TOP - 40, k); dg.per.set(fmt(2.5e6 * sm(8.0, 9.8, t)));
  k = fd(11.9, 16.3); dg.bio.place(540, TOP - 50, fd(13.4, 16.3));
  { const a = toPx(cam, W(scaleRig.pans[0]).add(new THREE.Vector3(0, -0.6, 0))); const b = [150, a[1] - 330]; dg.antsL.draw(a, b, k, t); dg.antsT.place(b[0], b[1], k, 'l'); }
  { const a = toPx(cam, W(scaleRig.pans[1]).add(new THREE.Vector3(0, -0.6, 0))); const b = [930, a[1] - 470]; dg.wildL.draw(a, b, k, t); dg.wildT.place(b[0], b[1], k, 'r'); }
  k = fd(16.4, 18.9, 0.2); dg.fuse.place(540, TOP - 40, k); { const e = sm(16.5, 18.7, t); dg.fuse.set(`${Math.round(e * 100)}%`); dg.fuse.bar(e); }
  k = fd(19.4, 21.3); { const a = toPx(cam, new THREE.Vector3(AX - 0.62 * AS, 0.5, AZ + 22)), b = toPx(cam, new THREE.Vector3(AX + 0.5 * AS, 0.5, AZ + 22)); dg.len.draw(a, b, k * 1.2, 50); }
  k = fd(22.3, 23.7); { const tb = toPx(cam, new THREE.Vector3(TW[0] + 6, 0, TW[1])), tt = toPx(cam, new THREE.Vector3(TW[0] + 6, 33, TW[1])); dg.towerH.draw(tb, tt, k * 1.2, 0);
    giant.head.getWorldPosition(V2); const hb = toPx(cam, new THREE.Vector3(V2.x - 14, 0, AZ)), ht = toPx(cam, new THREE.Vector3(V2.x - 14, V2.y + 4, AZ)); dg.antH.draw(hb, ht, k * 1.2 * sm(22.5, 22.9, t), 0);
    const a = toPx(cam, W(city.towerTop)); const b = [930, a[1] - 160]; dg.towerL.draw(a, b, fd(21.6, 23.7), t); dg.towerT.place(b[0], b[1], fd(21.6, 23.7), 'r'); }
  k = fd(24.0, 27.4); dg.antenna.place(540, TOP - 50, k); { const a = toPx(cam, W(giant.tipL)); const b = [Math.max(160, Math.min(920, a[0] + 60)), TOP + 120]; dg.antTip.draw(a, b, k * sm(24.3, 24.9, t), t); }
  k = fd(27.62, 29.8, 0.12); dg.twist.place(540 + (k > 0 ? Math.sin(t * 60) * 8 * (1 - sm(27.7, 28.4, t)) : 0), 520, k);
  k = fd(30.0, 34.0); dg.size.place(540, 220, k); dg.str.place(290, 470, fd(31.1, 34.0)); dg.wt.place(790, 470, fd(31.9, 34.0)); dg.str.bar(0.5 * sm(31.2, 31.8, t)); dg.wt.bar(sm(32.0, 32.8, t));
  dg.lungs.place(540, TOP - 30, fd(34.2, 36.4));
  k = fd(35.9, 40.0); { const p1 = toPx(cam, W(xr.spi[1])), p2 = toPx(cam, W(xr.spi[4])); const b = [540, 560]; dg.spiL1.draw(p1, b, k, t); dg.spiL2.draw(p2, b, k, t + 0.3); dg.spiT.place(b[0], b[1], k, 'c'); }
  k = fd(37.6, 40.0); dg.o2.place(540, TOP - 30, k); { const v = 1 - sm(38.4, 39.4, t); dg.o2.set(`${Math.round(v * 100)}%`); dg.o2.bar(v); }
  k = fd(40.3, 44.1); dg.timer.place(540, TOP - 40, k); { const v = 1 - sm(40.5, 42.2, t); dg.timer.set(`${Math.ceil(v * 10)} S`); dg.timer.bar(v); }
  k = fd(44.4, 46.3); { const a = toPx(cam, new THREE.Vector3(AX - 0.55 * AS, 0, AZ + 18)), b = toPx(cam, new THREE.Vector3(AX + 0.45 * AS, 0, AZ + 18)); dg.pileW.draw(a, b, k * 1.2, 60); }
  k = fd(46.6, 49.0); dg.smell.place(540, TOP - 40, k); { const a = toPx(cam, W(fx.vin[3])); const b = [880, Math.max(560, a[1] - 300)]; dg.cloudL.draw(a, b, 0, t); }
}
