// What if everyone lost their sense of self except you? (L9 standard; hook twist = ERASE-WAVE pull-back:
// faces wipe blank person by person outward from you). Instanced crowd = one rig posed per template and stamped
// on hundreds of people, so the crowd copies you in perfect sync. Street set S (realistic sky/ridges/trees,
// storefronts, salon window with fake mirror reflection), x-ray brain blueprint B.
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { toon, outline, skyGradient } from '/engine/kit/toon.js';
import { shotCamera } from '/engine/camera.js';
import { makePost, screenOf } from '/engine/kit/post.js';
import { makeDiagram, toPx, fmt, C as DC } from '/engine/kit/diagram.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { makeSkyDome, makeRidges, forest } from '/engine/kit/nature.js';

export const duration = 48.0;
export const vo = [];
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const kf = (t, K) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const k = sm(K[i - 1][0], K[i][0], t); return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * k; } return K[K.length - 1][1]; };
const P = (x, y, z, lx, ly, lz = 0) => ({ pos: [x, y, z], look: [lx ?? x, ly ?? y, lz] });
const angLerp = (a, b, k) => { let d = ((b - a + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return a + d * k; };

// layout (1 unit ≈ 0.85 m; stick man ≈ 2 units tall)
const B = -400;                          // brain blueprint set offset (x)
const WX = 8.45, WZ = [-2.5, 3.5];       // salon window plane x and its z span
const WOM = [7.2, 0.6], HW = [7.25, 0.9];// woman / hero standing at the window
const CAR = [-4.0, 10.5];                // parked car the hero hides behind
const M1 = [0.1, 4.15];                  // the man the hero grabs
const SW = 0.15;                         // sidewalk height
const gnd = (x) => (Math.abs(x) > 5 ? SW : 0);
const T_ERASE = 2.0, T_STOP = 6.45, T_TURN = 20.9, T_COPY = 24.47, T_END = 43.35;

// hook camera: low push on the face (crowd hidden below frame), then a fast pull-back reveals the erase wave
const hookCam = (t) => { const k = sm(1.9, 2.65, t), d = sm(2.65, 4.04, t);
  return P(lerp(0, 0.6 + 0.4 * d, k), lerp(lerp(1.28, 1.4, sm(0, 1.9, t)), 3.4 + 0.2 * d, k), lerp(lerp(8.9, 7.75, 1 - (1 - Math.min(1, t / 1.9)) ** 3), 15.5 + 1.0 * d, k),
    0, lerp(1.85, 1.3, k), lerp(6, -6, k)); };
export const shots = [
  { set: 'S', start: 0, end: 4.04, move: 'push', fov: 34, from: hookCam(0), to: hookCam(4) },
  { set: 'S', start: 4.04, end: 7.63, move: 'orbit', fov: 48, from: P(6.4, 2.5, 13.6, 0, 1.3, -1), to: P(2.4, 3.3, 15.4, 0, 1.3, -1) },
  { set: 'B', start: 7.63, end: 12.05, move: 'push', fov: 40, from: P(B - 2.5, 2.1, 6.6, B, 1.6, 0), to: P(B + 2, 2, 6.2, B, 1.6, 0) },
  { set: 'S', start: 12.05, end: 16.49, move: 'orbit', fov: 44, from: P(3.4, 2.0, 5.6, 0.05, 1.6, 4.55), to: P(3.2, 1.9, 3.6, 0.05, 1.6, 4.55) },
  { set: 'S', start: 16.49, end: 20.88, move: 'orbit', fov: 46, from: P(4.3, 2.0, 5.4, 8.7, 1.8, -0.5), to: P(4.0, 1.95, 4.6, 8.7, 1.8, -0.2) },
  { set: 'S', start: 20.88, end: 22.87, move: 'push', fov: 46, from: P(1.7, 1.0, 9.2, 0.1, 1.85, -4), to: P(1.45, 1.1, 8.0, 0.1, 1.85, -4) },
  { set: 'S', start: 22.87, end: 27.36, move: 'push', fov: 46, from: P(1.4, 2.3, 11.5, -0.2, 1.7, 2), to: P(1.2, 2.1, 10.4, -0.2, 1.7, 2) },
  { set: 'S', start: 27.36, end: 30.12, move: 'push', fov: 50, from: P(-2.2, 3.6, 13.4, 0.5, 1.2, 3.5), to: P(-1.9, 3.3, 12.6, 0.5, 1.2, 3.5) },
  { set: 'S', start: 30.12, end: 34.69, move: 'orbit', fov: 50, from: P(0, 19, 23, 0, 0, 3), to: P(4, 26, 29, 0, 0, 1) },
  { set: 'S', start: 34.69, end: 38.22, move: 'push', fov: 46, from: P(-2.5, 2.35, 16.8, -4.1, 1.05, 10.0), to: P(-2.8, 2.2, 16.0, -4.1, 1.0, 10.0) },
  { set: 'S', start: 38.22, end: 41.6, move: 'dolly', fov: 30, from: P(4.6, 2.05, 2.4, 8.6, 1.9, 0.6), to: P(6.0, 2.0, 1.9, 8.6, 1.9, 0.6) },
  { set: 'S', start: 41.6, end: T_END, move: 'push', fov: 56, from: P(8.3, 1.98, 0.62, HW[0], 1.92, HW[1]), to: P(8.15, 1.97, 0.7, HW[0], 1.94, HW[1]) },
  { set: 'S', start: T_END, end: 48.0, move: 'push', fov: 34, from: P(1.0, 2.1, 10.8, 0, 1.7, 6), to: hookCam(0) },
];

// ---------- helpers ----------
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); }
const M4 = new THREE.Matrix4(), M5 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), SV = new THREE.Vector3(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
const C3 = (a) => new THREE.Color(a);
let ctx, sets = {}, sky, sun, hemi, fill, bpBg, post, camB, D, dg = {}, fx = {}, st = {}, hero, heroW, m1, m1W, wom, womW, rw, rwW, rh, rhW, crowd = [], people = [], far = {}, br = {};

export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  camera.far = 2400; camera.updateProjectionMatrix(); scene.fog = new THREE.Fog('#e8eef4', 60, 420);
  for (const [k, x] of [['S', 0], ['B', B]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  bpBg = skyGradient(THREE, '#030a1c', '#0a1d42', '#123a74');
  buildStreet(); buildSalon(); buildCast(); buildCrowd(); buildBrain(); buildDiagrams();
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 0.9 }); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 2400);
  const stg = document.getElementById('stage'); fx.flash = document.createElement('div'); fx.flash.style.cssText = 'position:absolute;inset:0;background:#000;opacity:0;pointer-events:none'; stg.insertBefore(fx.flash, document.getElementById('cap')); fx.white = document.createElement('div'); fx.white.style.cssText = 'position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none;mix-blend-mode:screen'; stg.insertBefore(fx.white, document.getElementById('cap'));
  const sfx = shots.slice(1).map((s) => s.start); let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = sfx; } });
}

// ---------- street ----------
function facadeTex(kind) { // 512px tile; plain pixel kept at (0,0) for roofs
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, 512, 512);
  const glass = (gx, gy, w, h, lit, seed) => { const g = x.createLinearGradient(gx, gy, gx + w * 0.6, gy + h); g.addColorStop(0, lit ? '#fff0b8' : '#cfe6ff'); g.addColorStop(0.45, lit ? '#ffd27a' : '#7fa8d8'); g.addColorStop(1, lit ? '#f0a848' : '#3d5f94'); x.fillStyle = g; x.fillRect(gx, gy, w, h);
    if (!lit) { x.fillStyle = 'rgba(255,255,255,0.35)'; x.beginPath(); x.moveTo(gx + w * 0.15, gy + h); x.lineTo(gx + w * 0.45, gy); x.lineTo(gx + w * 0.6, gy); x.lineTo(gx + w * 0.3, gy + h); x.fill(); }
    if (H(seed, 3) > 0.6) { x.fillStyle = 'rgba(240,235,220,0.85)'; x.fillRect(gx, gy, w, h * (0.2 + H(seed, 4) * 0.4)); } };
  if (kind === 0) { for (let r = 0; r < 4; r++) { x.fillStyle = '#e4e0d8'; x.fillRect(0, r * 128 + 112, 512, 10); for (let q = 0; q < 4; q++) { const gx = q * 128 + 22, gy = r * 128 + 18; x.fillStyle = '#8a867e'; x.fillRect(gx - 6, gy - 6, 96, 92); glass(gx, gy, 84, 80, H(r + 3, q * 7) > 0.85, r * 8 + q); x.fillStyle = '#8a867e'; x.fillRect(gx + 40, gy, 4, 80); x.fillStyle = '#d8d2c6'; x.fillRect(gx - 10, gy + 82, 104, 10); } } }
  else if (kind === 1) { for (let r = 0; r < 4; r++) { glass(0, r * 128 + 6, 512, 110, false, r); x.fillStyle = '#5a6f8a'; x.fillRect(0, r * 128 + 116, 512, 12); for (let q = 0; q <= 4; q++) { x.fillStyle = '#e6eef8'; x.fillRect(q * 128 - 3, r * 128, 6, 128); } for (let q = 0; q < 4; q++) if (H(q, r + 9) > 0.85) { x.fillStyle = 'rgba(255,220,140,0.75)'; x.fillRect(q * 128 + 6, r * 128 + 14, 116, 96); } } }
  else if (kind === 2) { for (let i = 0; i < 5200; i++) { x.fillStyle = `rgba(${120 + H(i, 7) * 50},${70 + H(i, 8) * 30},${55 + H(i, 9) * 20},${0.12 + H(i, 1) * 0.14})`; x.fillRect(H(i, 2) * 512, Math.floor(H(i, 3) * 64) * 8, 14, 6); }
    x.fillStyle = 'rgba(90,60,50,0.18)'; for (let y = 0; y < 512; y += 8) x.fillRect(0, y, 512, 1.5);
    for (let r = 0; r < 4; r++) for (let q = 0; q < 3; q++) { const gx = q * 170 + 40, gy = r * 128 + 22; x.fillStyle = '#efe6d8'; x.fillRect(gx - 8, gy - 12, 86, 104); x.fillStyle = '#5a4a42'; x.fillRect(gx - 4, gy - 4, 78, 88); glass(gx, gy, 70, 80, H(q, r + 30) > 0.85, r * 6 + q); x.fillStyle = '#efe6d8'; x.fillRect(gx + 33, gy, 4, 80); x.fillRect(gx - 10, gy + 86, 90, 9); } }
  else { x.fillStyle = '#3a3f4a'; x.fillRect(0, 0, 512, 512); for (let q = 0; q < 4; q++) { glass(q * 128 + 10, 150, 108, 330, H(q, 7) > 0.5, q); x.fillStyle = '#dfe4ea'; x.fillRect(q * 128 + 62, 150, 4, 330); x.fillStyle = '#26221e'; x.fillRect(q * 128 + 40, 330, 50, 150); }
    for (let q = 0; q < 4; q++) { const cols = ['#e8433a', '#2a9d8f', '#f4a261', '#3a6ea8', '#e9c46a', '#7a4ab0']; x.fillStyle = cols[Math.floor(H(q, 11) * 6)]; x.fillRect(q * 128, 70, 128, 70); x.fillStyle = 'rgba(255,255,255,0.85)'; for (let k = 0; k < 8; k += 2) x.fillRect(q * 128 + k * 16, 70, 16, 70);
      x.fillStyle = '#ffffff'; x.font = 'bold 34px sans-serif'; x.fillText(['CAFE', 'SHOP', 'BANK', 'DELI', 'BOOKS', 'PIZZA', 'FLORIST'][Math.floor(H(q, 12) * 7)], q * 128 + 12, 50); } }
  x.fillStyle = '#ffffff'; x.fillRect(0, 0, 4, 4);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; return t; }
function boxGeo(w, h, d, tw = 4, th = 4) { const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv; const dims = [[d, h], [d, h], [0, 0], [0, 0], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; const [fw, fh] = dims[f]; if (!fw) uv.setXY(i, 0.004, 0.996); else uv.setXY(i, uv.getX(i) * fw / tw, uv.getY(i) * fh / th); }
  g.translate(0, h / 2, 0); return g; }
const bx = (w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y + h / 2, z); return g; };
function canvasTex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); t.anisotropy = 16; return t; }

function buildStreet() {
  const G = sets.S;
  sun = new THREE.DirectionalLight('#fff0d8', 2.3); sun.position.set(40, 70, -30); G.add(sun); G.add(sun.target); sun.target.position.set(0, 0, 2);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.05; sun.shadow.radius = 3; Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 10, far: 220 });
  hemi = new THREE.HemisphereLight('#d6e6ff', '#7a7468', 1.25); G.add(hemi); fill = new THREE.DirectionalLight('#cfe0ff', 0.9); fill.position.set(-20, 25, 60); G.add(fill);
  sky = makeSkyDome(THREE, { r: 1600, sun: [0.3, 0.2, -0.93], zenith: '#3a72d0', horizon: '#e8eef4', warm: '#ffd9b0', cover: 0.45 }); G.add(sky);
  G.add(makeRidges(THREE, { cx: 0, cz: 0, r0: 420, r1: 1200, h: 230, haze: '#e8eef4', grass: '#6f9a5a', seed: 7, na: 300, nr: 36, freq: 0.006 }));
  // ground: far grass, road, sidewalks, curbs, crosswalks
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000).rotateX(-Math.PI / 2), toon(THREE, '#7f9e5e')); grass.position.y = -0.05; grass.receiveShadow = true; G.add(grass);
  const asphalt = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#50535b'; x.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = 60 + H(i, 1) * 50; x.fillStyle = `rgba(${v},${v},${v + 4},0.5)`; x.fillRect(H(i, 2) * w, H(i, 3) * h, 2, 2); }
    x.fillStyle = '#f2c94c'; x.fillRect(w / 2 - 10, 0, 6, h); x.fillRect(w / 2 + 4, 0, 6, h); x.fillStyle = '#e8e8e8'; x.fillRect(14, 0, 6, h); x.fillRect(w - 20, 0, 6, h);
    x.strokeStyle = 'rgba(20,20,24,0.5)'; x.lineWidth = 2; for (let i = 0; i < 6; i++) { x.beginPath(); let px = H(i, 4) * w, py = H(i, 5) * h; x.moveTo(px, py); for (let k = 0; k < 8; k++) { px += (H(i, k) - 0.5) * 40; py += 12; x.lineTo(px, py); } x.stroke(); }
    x.fillStyle = 'rgba(30,30,34,0.25)'; for (let i = 0; i < 8; i++) { x.beginPath(); x.ellipse(H(i, 9) * w, H(i, 10) * h, 20 + H(i, 11) * 30, 8 + H(i, 12) * 14, 0, 0, 7); x.fill(); } }, [1, 40]);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(10, 400).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: asphalt })); road.position.set(0, 0, -80); road.receiveShadow = true; G.add(road);
  const cross = new THREE.Mesh(new THREE.PlaneGeometry(400, 12).rotateX(-Math.PI / 2), toon(THREE, '#5a5d65')); cross.position.set(0, 0.005, -28); cross.receiveShadow = true; G.add(cross);
  const slab = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#c9c6bf'; x.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { const v = 170 + H(i, 1) * 50; x.fillStyle = `rgba(${v},${v - 4},${v - 10},0.5)`; x.fillRect(H(i, 2) * w, H(i, 3) * h, 2, 2); } x.strokeStyle = '#9e9a92'; x.lineWidth = 3; x.strokeRect(0, 0, w, h); x.beginPath(); x.moveTo(w / 2, 0); x.lineTo(w / 2, h); x.stroke(); }, [2, 230]);
  for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.BoxGeometry(3.5, SW, 400).translate(0, SW / 2, 0), toon(THREE, '#ffffff', { map: slab })); sw.position.set(s * 6.75, 0, -80); sw.receiveShadow = true; G.add(sw);
    const curb = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.2, 400), toon(THREE, '#dedad2')); curb.position.set(s * 5.05, 0.08, -80); curb.receiveShadow = true; G.add(curb); }
  for (const z of [-21.5, -34.5]) for (let i = 0; i < 9; i++) { const st2 = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 2.4).rotateX(-Math.PI / 2), toon(THREE, '#f4f4f4')); st2.position.set(-4.2 + i * 1.05, 0.012, z); G.add(st2); }
  // buildings on both sides (front at |x| = 8.5), storefront podiums, cornices, fire escapes, rooftop tanks
  const kinds = [facadeTex(0), facadeTex(1), facadeTex(2), facadeTex(3)]; const cols = ['#f3efe6', '#e9d9c4', '#d9e2ea', '#c98a6a', '#b86a52', '#e6dcc8', '#a7b4c2', '#e8c9a8'];
  const groups = new Map(); const add = (kind, col, geo) => { const key = kind + col; if (!groups.has(key)) groups.set(key, { kind, col, geos: [] }); groups.get(key).geos.push(geo); };
  const trimG = [], darkG = [], tankG = [], roofG = [], awn = [];
  for (const s of [-1, 1]) { let z = 64; let i = 0;
    while (z > -230) { const w = 7 + H(i, s + 3) * 9; const zc = z - w / 2; i++; z -= w + 0.05;
      if (zc - w / 2 < -21 && zc + w / 2 > -35) continue; if (s === 1 && zc - w / 2 < 10.5 && zc + w / 2 > -9.5) continue;
      const tall = H(i, s * 5) > 0.82; const h = tall ? 34 + H(i, 9) * 26 : 11 + Math.pow(H(i, s + 7), 1.5) * 18; const kind = tall ? 1 : H(i, s + 11) > 0.45 ? 2 : 0; const col = kind === 2 ? cols[3 + Math.floor(H(i, 2) * 2)] : cols[Math.floor(H(i, s + 13) * cols.length)];
      const d = 14, cx = s * (8.5 + d / 2), P0 = 4.4;
      const shaft = boxGeo(d, h - P0, w, 12, 12); shaft.translate(cx, P0, zc); add(kind, col, shaft);
      const pod = boxGeo(d + 0.1, P0, w + 0.02, 24, P0); pod.translate(cx, 0, zc); add(3, '#ffffff', pod);
      trimG.push(bx(0.5, 0.35, w + 0.1, s * 8.5, P0 - 0.1, zc)); for (let y = P0 + 3; y < h - 1; y += 3) trimG.push(bx(0.22, 0.14, w, s * 8.5, y, zc));
      trimG.push(bx(0.9, 0.55, w + 0.3, s * 8.55, h - 0.2, zc)); trimG.push(bx(0.3, 0.9, w, s * 8.4, h, zc));
      for (let q = 0; q < Math.floor(w / 6); q++) { const az = zc - w / 2 + 3 + q * 6; awn.push({ x: s * 8.5, z: az, s, w: 5.4, col: H(i, q + 40) }); }
      if (kind === 2 && H(i, 21) > 0.4) { const fz = zc + (H(i, 22) - 0.5) * (w - 4); for (let y = P0 + 3; y < h - 2; y += 3) { darkG.push(bx(1.1, 0.07, 3.2, s * 9.05, y, fz)); darkG.push(bx(0.05, 0.9, 3.2, s * 9.6, y, fz)); const lad = new THREE.BoxGeometry(0.05, 3.1, 0.05); lad.rotateX(0.75); lad.translate(s * 9.1, y + 1.5, fz); darkG.push(lad); } }
      if (H(i, 23) > 0.45 && !tall) { const tx = cx + s * 2, tz = zc + (H(i, 24) - 0.5) * (w - 3); for (const [a, b] of [[-0.6, -0.6], [0.6, -0.6], [-0.6, 0.6], [0.6, 0.6]]) darkG.push(bx(0.1, 1.4, 0.1, tx + a, h, tz + b)); const tk = new THREE.CylinderGeometry(1.0, 1.0, 1.8, 16); tk.translate(tx, h + 2.3, tz); tankG.push(tk); const cn = new THREE.ConeGeometry(1.1, 0.8, 16); cn.translate(tx, h + 3.6, tz); tankG.push(cn); }
      roofG.push(bx(d - 0.4, 0.05, w - 0.4, cx, h, zc)); for (let k = 0; k < 3; k++) darkG.push(bx(1.2, 0.7, 0.9, cx + (H(k, i) - 0.5) * 8, h, zc + (H(i, k + 3) - 0.5) * (w - 2)));
    } }
  for (const { kind, col, geos } of groups.values()) { const m = new THREE.Mesh(mergeGeometries(geos), toon(THREE, col, { map: kinds[kind] })); m.castShadow = m.receiveShadow = true; if (kind !== 3) outline(THREE, m, 0.05); G.add(m); }
  const addM = (gs, col, o = 0) => { const m = new THREE.Mesh(mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g))), toon(THREE, col)); m.castShadow = m.receiveShadow = true; if (o) outline(THREE, m, o); G.add(m); return m; };
  addM(trimG, '#efe9dd', 0.03); addM(darkG, '#2e3036', 0.015); addM(tankG, '#8a5a3a', 0.03); addM(roofG, '#7d8189');
  // 3D striped awnings over shop doors
  const awT = ['#e63946', '#2a9d8f', '#3a6ea8', '#f4a261', '#2d6a4f'].map((c) => canvasTex(128, 32, (x, w, h) => { x.fillStyle = c; x.fillRect(0, 0, w, h); x.fillStyle = '#ffffff'; for (let k = 0; k < w; k += 32) x.fillRect(k, 0, 16, h); }));
  const awG = new Map(); for (const a of awn) { const ci = Math.floor(a.col * 5); const g2 = new THREE.PlaneGeometry(a.w, 1.6); g2.rotateX(-Math.PI / 2); g2.rotateY(Math.PI / 2); g2.rotateZ(a.s * 0.45); g2.translate(a.x - a.s * 0.75, 3.7, a.z);
    const uv = g2.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * a.w / 1.2); if (!awG.has(ci)) awG.set(ci, []); awG.get(ci).push(g2); }
  for (const [ci, gs] of awG) { const m = new THREE.Mesh(mergeGeometries(gs), toon(THREE, '#ffffff', { map: awT[ci], side: THREE.DoubleSide })); m.castShadow = true; G.add(m); }
  // skyline beyond the street end + forest band on the far hills
  { const parts = []; for (let i = 0; i < 160; i++) { const a = -Math.PI + i / 160 * Math.PI * 2, r = 330 + H(i, 31) * 60, h = 20 + H(i, 32) ** 2 * 90; const b = new THREE.BoxGeometry(18 + H(i, 33) * 14, h, 18); b.translate(0, h / 2, 0); b.rotateY(-a); b.translate(Math.cos(a) * r, 0, Math.sin(a) * r); parts.push(b); }
    G.add(new THREE.Mesh(mergeGeometries(parts), new THREE.MeshBasicMaterial({ color: '#b9c6d8', fog: false }))); fx.skyline = G.children[G.children.length - 1]; }
  const trees = []; for (let i = 0; i < 700; i++) { const a = H(i, 41) * Math.PI * 2, r = 250 + H(i, 42) * 60; trees.push({ x: Math.cos(a) * r, z: Math.sin(a) * r, s: 4 + H(i, 43) * 3, kind: i % 3 ? 'oak' : 'pine' }); }
  const ft = forest(THREE, trees, { shadow: false }); G.add(ft);
  // street trees in tree pits, streetlights, traffic lights, props
  const st3 = []; for (const s of [-1, 1]) for (let z = 46; z > -200; z -= 13) { if (z > -37 && z < -19) continue; st3.push({ x: s * 7.3, z, y: SW, s: 1.9 + H(z, s) * 0.4, kind: 'oak' }); }
  G.add(forest(THREE, st3, { seed: 2 })); for (const t of st3) { const pit = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.02, 1.3), toon(THREE, '#5a4434')); pit.position.set(t.x, SW + 0.01, t.z); G.add(pit); }
  fx.trees = st3;
  const poleM = toon(THREE, '#2c3a36'); fx.lampM = new THREE.MeshBasicMaterial({ color: '#d8d4c4' }); const poles = [], heads = []; fx.lampPos = [];
  for (const s of [-1, 1]) for (let z = 40; z > -200; z -= 24) { if (z > -37 && z < -19) continue; const x = s * 7.95; poles.push(bx(0.18, 6.6, 0.18, x, 0, z)); const arm = new THREE.BoxGeometry(1.9, 0.12, 0.12); arm.translate(x - s * 0.9, 6.5, z); poles.push(arm); poles.push(bx(0.36, 0.5, 0.36, x, 0, z));
    const hd = new THREE.BoxGeometry(0.7, 0.22, 0.4); hd.translate(x - s * 1.75, 6.35, z); poles.push(hd); const gl = new THREE.BoxGeometry(0.6, 0.06, 0.32); gl.translate(x - s * 1.75, 6.21, z); heads.push(gl); fx.lampPos.push(new THREE.Vector3(x - s * 1.75, 6.15, z)); }
  { const m = new THREE.Mesh(mergeGeometries(poles.map((g) => g.toNonIndexed())), poleM); m.castShadow = true; outline(THREE, m, 0.02); G.add(m); G.add(new THREE.Mesh(mergeGeometries(heads), fx.lampM)); }
  const GL = glowTex([[0, 'rgba(255,220,160,0.9)'], [0.25, 'rgba(255,190,110,0.35)'], [1, 'rgba(255,170,90,0)']]); fx.glows = fx.lampPos.map((p) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GL, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.position.copy(p); s.scale.setScalar(4); G.add(s); return s; });
  const pool = glowTex([[0, 'rgba(255,200,130,0.55)'], [1, 'rgba(255,180,110,0)']]); fx.pools = fx.lampPos.filter((p) => p.z > -60).map((p) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(9, 9).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: pool, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); m.position.set(p.x, 0.03, p.z); G.add(m); return m; });
  fx.lamps = [new THREE.PointLight('#ffb86a', 0, 16, 1.6), new THREE.PointLight('#ffb86a', 0, 16, 1.6)]; fx.lamps[0].position.set(-6.2, 6, 16); fx.lamps[1].position.set(6.2, 6, -8); fx.lamps.forEach((l) => G.add(l));
  // traffic lights at the cross street, still cycling while the city stands frozen
  fx.tl = []; for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 5.6, SW, -20.5); G.add(g); const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.1, 4.2, 10), poleM); pl.position.y = 2.1; g.add(pl); const box = new THREE.Mesh(new THREE.BoxGeometry(0.42, 1.2, 0.36), toon(THREE, '#2a2c30')); box.position.y = 4.6; outline(THREE, box, 0.02); g.add(box);
    const lm = ['#ff3b30', '#ffcc00', '#34c759'].map((c, k) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.12, 16), new THREE.MeshBasicMaterial({ color: c })); m.position.set(0, 4.98 - k * 0.37, 0.19); g.add(m); return m; }); fx.tl.push(lm); }
  // parked cars, hydrant, mailbox, bin, bench, newspaper box
  fx.cars = [[CAR[0], CAR[1], '#d64545'], [-4.0, -16, '#2f5fa8'], [-4.0, -46, '#e0b040'], [4.0, -12, '#f2f2f2'], [4.0, 28, '#3a8a6a'], [4.0, -48, '#5a5f6a'], [-4.0, 31, '#7a3fa0']].map(([x, z, c]) => { const car = makeCar(c); car.position.set(x, 0, z); car.rotation.y = x < 0 ? 0 : Math.PI; G.add(car); return car; });
  const prop = (geo, col, x, y, z, o = 0.02) => { const m = new THREE.Mesh(geo, toon(THREE, col)); m.position.set(x, y, z); m.castShadow = true; if (o) outline(THREE, m, o); G.add(m); return m; };
  prop(new THREE.CylinderGeometry(0.2, 0.24, 0.75, 14), '#d43a2a', 5.6, SW + 0.375, 13.2); prop(new THREE.SphereGeometry(0.2, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), '#d43a2a', 5.6, SW + 0.75, 13.2); prop(new THREE.CylinderGeometry(0.08, 0.08, 0.5, 8).rotateZ(Math.PI / 2), '#b8b8b8', 5.6, SW + 0.5, 13.2);
  prop(new THREE.BoxGeometry(0.6, 1.1, 0.5), '#2a4a9a', -5.7, SW + 0.55, 4.2); prop(new THREE.CylinderGeometry(0.3, 0.3, 0.25, 16, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).rotateY(Math.PI / 2), '#2a4a9a', -5.7, SW + 1.1, 4.2);
  prop(new THREE.CylinderGeometry(0.32, 0.28, 1.0, 16), '#3a4a3a', -5.7, SW + 0.5, 15.6); prop(new THREE.BoxGeometry(0.55, 1.0, 0.45), '#e8b420', 5.7, SW + 0.5, 16.5);
  { const b = new THREE.Group(); b.position.set(-7.7, SW, 18.5); G.add(b); const wood = toon(THREE, '#9a6a3a'); for (let k = 0; k < 3; k++) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.05, 2.2), wood); sl.position.set(-0.15 + k * 0.16, 0.5, 0); b.add(sl); } for (let k = 0; k < 2; k++) { const bk = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.12, 2.2), wood); bk.position.set(-0.3, 0.7 + k * 0.17, 0); b.add(bk); }
    for (const z of [-0.9, 0.9]) { const lg = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.06), toon(THREE, '#2a2c30')); lg.position.set(-0.05, 0.25, z); b.add(lg); } }
  // falling coffee cup + spill
  fx.cup = prop(new THREE.CylinderGeometry(0.07, 0.055, 0.2, 14), '#f4efe6', 0, 0, 0, 0.01); { const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.03, 14), toon(THREE, '#3a2a22')); lid.position.y = 0.11; fx.cup.add(lid); const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.07, 0.07, 14, 1, true), toon(THREE, '#8a5a3a', { side: THREE.DoubleSide })); fx.cup.add(sl); }
  fx.spill = new THREE.Mesh(new THREE.CircleGeometry(1, 24).rotateX(-Math.PI / 2), toon(THREE, '#5a3418')); fx.spill.position.y = 0.012; G.add(fx.spill);
}
function makeCar(col) {
  const g = new THREE.Group(); const sh = new THREE.Shape(); sh.moveTo(-2.1, 0.35); sh.lineTo(2.05, 0.35); sh.lineTo(2.15, 0.72); sh.quadraticCurveTo(2.12, 0.96, 1.6, 1.0); sh.lineTo(0.9, 1.06); sh.lineTo(0.38, 1.52); sh.lineTo(-1.15, 1.52); sh.lineTo(-1.65, 1.06); sh.lineTo(-2.05, 1.0); sh.quadraticCurveTo(-2.2, 0.8, -2.1, 0.35);
  const body = new THREE.ExtrudeGeometry(sh, { depth: 1.66, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 3, curveSegments: 10 }); body.translate(0, 0, -0.83); body.rotateY(-Math.PI / 2);
  const m = new THREE.Mesh(body, toon(THREE, col)); m.castShadow = m.receiveShadow = true; outline(THREE, m, 0.035); g.add(m);
  const gm = toon(THREE, '#22304a'); const w1 = new THREE.Shape(); w1.moveTo(0.78, 1.09); w1.lineTo(0.37, 1.47); w1.lineTo(-1.1, 1.47); w1.lineTo(-1.52, 1.09); w1.closePath();
  const side = new THREE.ExtrudeGeometry(w1, { depth: 1.84, bevelEnabled: false }); side.translate(0, 0, -0.92); side.rotateY(-Math.PI / 2); g.add(new THREE.Mesh(side, gm));
  const w2 = new THREE.Shape(); w2.moveTo(0.95, 1.08); w2.lineTo(0.41, 1.57); w2.lineTo(-1.18, 1.57); w2.lineTo(-1.7, 1.08); w2.closePath(); const ws = new THREE.ExtrudeGeometry(w2, { depth: 1.45, bevelEnabled: false }); ws.translate(0, 0, -0.725); ws.rotateY(-Math.PI / 2); g.add(new THREE.Mesh(ws, gm));
  const pil = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.42, 0.1), toon(THREE, col)); pil.position.set(0, 1.28, 0.42); g.add(pil);
  for (const [x, z] of [[0.84, 1.32], [-0.84, 1.32], [0.84, -1.38], [-0.84, -1.38]]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.26, 20).rotateZ(Math.PI / 2), toon(THREE, '#1c1c20')); wh.position.set(x, 0.36, z); outline(THREE, wh, 0.02); g.add(wh); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.27, 16).rotateZ(Math.PI / 2), toon(THREE, '#c4c8ce')); hub.position.copy(wh.position); g.add(hub); }
  for (const s of [-1, 1]) { const hl = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.14, 0.06), new THREE.MeshBasicMaterial({ color: '#fff6d0' })); hl.position.set(s * 0.58, 0.82, 2.16); g.add(hl); const tl = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.14, 0.06), new THREE.MeshBasicMaterial({ color: '#d02020' })); tl.position.set(s * 0.6, 0.86, -2.16); g.add(tl); }
  const bump = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.16, 0.12), toon(THREE, '#a8adb4')); bump.position.set(0, 0.45, 2.2); g.add(bump); const b2 = bump.clone(); b2.position.z = -2.2; g.add(b2);
  return g;
}

// ---------- salon window: storefront with a hole, dark interior, fake mirror reflections behind the glass ----------
function buildSalon() {
  const G = sets.S, Hh = 16, z0 = -9, z1 = 10;
  const kind = facadeTex(2); const wall = toon(THREE, '#c98a6a', { map: kind });
  const add = (geo, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; G.add(o); return o; };
  add(boxGeo(0.6, Hh - 4.2, z1 - z0, 12, 12).translate(WX + 0.35, 4.2, (z0 + z1) / 2), wall);
  add(boxGeo(0.6, 4.2, WZ[0] - z0).translate(WX + 0.35, 0, (z0 + WZ[0]) / 2), toon(THREE, '#3a3f4a')); add(boxGeo(0.6, 4.2, z1 - WZ[1]).translate(WX + 0.35, 0, (WZ[1] + z1) / 2), toon(THREE, '#3a3f4a'));
  add(bx(0.6, 0.45, WZ[1] - WZ[0], WX + 0.35, 0, (WZ[0] + WZ[1]) / 2), toon(THREE, '#2a2c30')); add(bx(0.6, 0.8, WZ[1] - WZ[0], WX + 0.35, 3.4, (WZ[0] + WZ[1]) / 2), toon(THREE, '#2a2c30'));
  add(boxGeo(14, Hh, z1 - z0, 12, 12).translate(WX + 4.2 + 7, 0, (z0 + z1) / 2), wall);
  const trim = toon(THREE, '#efe9dd'); add(bx(0.9, 0.55, z1 - z0 + 0.3, WX + 0.1, Hh - 0.2, (z0 + z1) / 2), trim); add(bx(0.5, 0.35, z1 - z0, WX + 0.05, 4.1, (z0 + z1) / 2), trim);
  // sign
  const sgT = canvasTex(512, 96, (x, w, h) => { x.fillStyle = '#1c1a24'; x.fillRect(0, 0, w, h); x.strokeStyle = '#e8c070'; x.lineWidth = 6; x.strokeRect(6, 6, w - 12, h - 12); x.fillStyle = '#f2d48a'; x.font = 'bold 62px Georgia, serif'; x.textAlign = 'center'; x.fillText('MIRROR  SALON', w / 2, 70); });
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(6, 1.1), toon(THREE, '#ffffff', { map: sgT })); sign.rotation.y = -Math.PI / 2; sign.position.set(WX - 0.04, 4.7, 0.5); G.add(sign);
  // dark interior box (not casting shadows), dim shelves + mirror frames inside
  const inner = new THREE.MeshBasicMaterial({ color: '#141218' }); const room = new THREE.Mesh(new THREE.BoxGeometry(3.4, 3.4, WZ[1] - WZ[0] + 1.2), new THREE.MeshBasicMaterial({ color: '#8a7462', side: THREE.BackSide })); room.position.set(WX + 2.4, 1.7 + 0.45, (WZ[0] + WZ[1]) / 2); G.add(room);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(WZ[1] - WZ[0] + 1, 3.2), new THREE.MeshBasicMaterial({ map: canvasTex(512, 256, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#d8c4a8'); g.addColorStop(1, '#8a705a'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (let k = 0; k < 3; k++) { x.strokeStyle = '#6a5a3a'; x.lineWidth = 6; x.beginPath(); x.ellipse(90 + k * 165, 100, 50, 70, 0, 0, 7); x.stroke(); x.fillStyle = 'rgba(230,240,250,0.5)'; x.fill(); } x.fillStyle = '#5a4434'; x.fillRect(0, 190, w, 16); }) })); back.rotation.y = -Math.PI / 2; back.position.set(WX + 4.05, 1.85, (WZ[0] + WZ[1]) / 2); G.add(back);
  // glass: faint reflections of the street (streaks + gradient), on top of the mirrored rigs
  const glT = canvasTex(256, 256, (x, w, h) => { const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, 'rgba(220,235,255,0.55)'); g.addColorStop(0.5, 'rgba(160,190,220,0.12)'); g.addColorStop(1, 'rgba(220,235,255,0.4)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    x.fillStyle = 'rgba(255,255,255,0.35)'; for (let k = 0; k < 3; k++) { x.beginPath(); x.moveTo(30 + k * 70, h); x.lineTo(90 + k * 70, 0); x.lineTo(110 + k * 70, 0); x.lineTo(50 + k * 70, h); x.fill(); } });
  fx.glass = new THREE.Mesh(new THREE.PlaneGeometry(WZ[1] - WZ[0], 2.95), new THREE.MeshBasicMaterial({ map: glT, transparent: true, opacity: 0.32, depthWrite: false, color: '#cfe2f2' })); fx.glass.rotation.y = -Math.PI / 2; fx.glass.position.set(WX, 0.45 + 1.475, (WZ[0] + WZ[1]) / 2); fx.glass.renderOrder = 5; G.add(fx.glass);
  // mirror world: everything inside is reflected across x = WX
  fx.mirror = new THREE.Group(); fx.mirror.position.x = WX; fx.mirror.scale.x = -1; G.add(fx.mirror);
}

// ---------- cast: hero (scarf), grabbed man, woman, reflections ----------
function wrap(rig, G = sets.S) { const w = new THREE.Group(); w.add(rig.g); G.add(w); return w; }
function brows(rig) { return rig.head.children.filter((c) => c.geometry?.type === 'CapsuleGeometry' && c !== rig.mouths.flat); }
function buildCast() {
  hero = makeStickMan(THREE); heroW = wrap(hero); hero.brows = brows(hero);
  m1 = makeStickMan(THREE, { scarf: false, seed: 3 }); m1W = wrap(m1); m1.brows = brows(m1); bland(m1);
  wom = makeStickMan(THREE, { scarf: false, seed: 5 }); womW = wrap(wom); wom.brows = brows(wom); bland(wom);
  rw = makeStickMan(THREE, { scarf: false, seed: 5 }); rwW = wrap(rw, fx.mirror); rw.brows = brows(rw); bland(rw);
  rh = makeStickMan(THREE, { seed: 1 }); rhW = wrap(rh, fx.mirror); rh.brows = brows(rh);
}
let SKIN, INK; // everyone but the hero: plain white stick man, black outline, dot eyes (no eyeballs); erased = smooth blank head
function bland(r) { SKIN ??= toon(THREE, '#f3f1ec'); INK ??= new THREE.MeshBasicMaterial({ color: '#1d1d22' }); const body = r.head.children[0].material;
  r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; }); r.eyes.forEach((e) => (e.e.children[0].visible = false));
  const ink = (o) => o.traverse((x) => { if (x.isMesh && x.material.isMeshBasicMaterial && x.material.color.getHex() === 0xffffff) x.material = INK; });
  Object.values(r.mouths).forEach(ink); r.brows.forEach(ink); return r; }
function recolorHat(r, c1, c2) { r.hat.children.forEach((m, i) => { m.material = toon(THREE, i === 2 ? c2 : c1); }); }
function place(W, x, y, z, psi) { W.position.set(x, y, z); W.rotation.y = psi - Math.PI / 2; }
function blank(rig, on, mouth = 'none') { rig.eyes.forEach((e) => { e.pu.visible = !on; e.gl.visible = !on; }); if (!on) return; rig.brows.forEach((b) => (b.visible = false)); for (const [k, m] of Object.entries(rig.mouths)) m.visible = k === mouth; }
const walkPose = (ph, a = 1) => { const s = Math.sin(ph), c = Math.cos(ph); return { ...POSE.stand, lean: 0.05 * a, lL: [0.42 * s * a, 0.1 + 0.5 * Math.max(0, -c) * a], lR: [-0.42 * s * a, 0.1 + 0.5 * Math.max(0, c) * a], aL: [-0.32 * s * a + 0.05, 0.3], aR: [0.32 * s * a - 0.05, 0.3], y: 0.9 - 0.035 * Math.abs(c) * a }; };
const STILL = { ...POSE.stand, aL: [0.06, 0.05], aR: [-0.06, 0.05], lL: [0.05, 0.02], lR: [-0.05, 0.02] };

// hero: position / heading / pose over time
function heroAt(t) {
  if (t < 12.05 || t >= T_END) return { x: 0, z: 6, psi: 0, g: 0 };
  if (t < 16.49) return { x: 0, z: 5.0, psi: Math.PI, g: 0 };
  if (t < 27.36) return { x: 0, z: 6, psi: Math.PI, g: 0 };
  if (t < 30.12) return { x: 0, z: lerp(6, 7.2, sm(27.45, 28.5, t)), psi: Math.PI, g: 0 };
  if (t < 34.69) return { x: 0, z: 7.2, psi: Math.PI + 0.5 * Math.sin((t - 30.1) * 0.9), g: 0 };
  if (t < 38.22) return { x: CAR[0] + 0.1, z: CAR[1] + 2.75, psi: 0, g: 0 };
  return { x: HW[0], z: HW[1], psi: Math.PI / 2, g: SW };
}
function heroPose(t) {
  const br = Math.sin(t * 2.2) * 0.012; let p = { ...POSE.stand, y: 0.9 + br, look: [0, 0], yaw: 0, face: 'smile', sweat: false, wind: [-1, 0.3, 0.2], flutter: 0.35 };
  if (t < 4.04 || t >= T_END) { const e = t >= T_END ? 0 : 1; p.face = t >= T_END ? (t < 46.2 ? 'smile' : t < 47.0 ? 'o' : 'smile') : t < T_ERASE ? 'smile' : t < 3.0 ? 'o' : 'worry';
    p.look = [e * (t > 2.2 ? Math.sin(t * 5) * 0.6 : 0), 0.1]; p.yaw = e * (t > 2.3 ? Math.sin((t - 2.3) * 3.2) * 0.35 : 0); p.aR = [-0.12 + 0.1 * Math.sin(t * 1.5), 0.2]; if (t > 2.1 && t < 4.04) { p.aL = [0.9, 1.6]; p.aR = [0.8, 1.5]; p.lean = -0.08; } }
  else if (t < 12.05) { p.face = t < 6.45 ? 'worry' : 'o'; p.yaw = Math.sin((t - 4) * 1.6) * 0.7; p.look = [Math.sin((t - 4) * 1.6 + 0.6) * 0.8, 0]; p.sweat = t > 6.5; p.aL = [0.5, 1.2]; p.aR = [0.4, 1.1]; }
  else if (t < 16.49) { const sh = Math.sin(t * 15) * 0.1 * (t > 12.6 && t < 15.1 ? 1 : 0.2); p.lean = 0.12; p.aL = [1.28 + sh, 0.55]; p.aR = [1.35 - sh, 0.5]; p.face = t < 14.0 ? 'worry' : t < 15.1 ? 'scream' : 'o'; p.sweat = true; p.look = [0, 0.05]; }
  else if (t < 22.87) { p.face = 'worry'; p.sweat = true; p.yaw = Math.sin(t * 1.3) * 0.2; p.aL = [0.3, 1.0]; p.aR = [0.25, 0.9]; }
  else if (t < 27.36) { const up = sm(23.3, 23.85, t) * (1 - sm(26.55, 27.25, t)); p.aR = [lerp(-0.12, 2.35, up), lerp(0.2, 0.05, up)]; p.face = t < 24.6 ? 'flat' : t < 26.3 ? 'o' : 'worry'; p.tilt = 0.18 * sm(26.3, 26.7, t); p.sweat = t > 24.6; }
  else if (t < 30.12) { const k = sm(27.45, 28.5, t), w = k > 0 && k < 1; Object.assign(p, w ? walkPose(-(t - 27.45) * 7, 0.9) : {}); p.y = (w ? p.y : 0.9) + br; p.face = 'scream'; p.sweat = true; p.yaw = 0.7 * sm(28.7, 29.2, t); p.look = [0.6 * sm(28.7, 29.2, t), 0]; p.lean = -0.1; }
  else if (t < 34.69) { p.face = 'worry'; p.sweat = true; p.look = [Math.sin(t * 1.7) * 0.6, 0.3]; p.yaw = Math.sin(t * 0.9) * 0.4; }
  else if (t < 38.22) { const ph = Math.sin(t * 7.5); p = { ...p, ...POSE.crouch, lean: 0.15, aL: [0.4, 1.9], aR: [0.5, 2.0], lL: [1.7, 2.6], lR: [1.55, 2.5] }; p.y = 0.42 + ph * 0.015; p.face = t < 36.6 ? 'scream' : 'worry'; p.sweat = true; p.yaw = 0.35 + 0.25 * sm(36.5, 37.2, t); p.look = [0.5, -0.1]; p.lean = 0.12 + ph * 0.03; }
  else { const k = sm(39.6, 40.1, t); p.aR = [lerp(-0.12, 2.2, k), lerp(0.2, 1.45, k)]; p.aL = [lerp(0.18, 1.9, k * 0.6), lerp(0.25, 1.6, k * 0.6)]; p.face = t < 39.6 ? 'o' : t < 41.6 ? 'worry' : 'o'; p.sweat = t > 40.5; p.look = [0, 0]; p.tilt = Math.sin(t * 2) * 0.04; }
  return p;
}
// what the crowd's mouth does: copy the hero
function heroMouth(t) { return heroPose(t).face; }

// ---------- instanced crowd: one rig posed per template, stamped onto every person ----------
const LOW = new Map();
function lowGeo(g) { if (LOW.has(g)) return LOW.get(g); let n = g; const p = g.parameters ?? {};
  if (g.type === 'SphereGeometry' && p.radius === 1 && p.phiLength > 6) n = new THREE.SphereGeometry(1, 12, 9); else if (g.type === 'CylinderGeometry' && p.radiusTop === 1) n = new THREE.CylinderGeometry(1, 1, 1, 8, 1, true); LOW.set(g, n); return n; }
function makeCrowdTpl(opts, n, G) {
  const tpl = makeStickMan(THREE, { scarf: false, ...opts }); tpl.brows = brows(tpl); bland(tpl);
  const parts = []; const mouthOf = new Map(); for (const [k, m] of Object.entries(tpl.mouths)) m.traverse((o) => mouthOf.set(o, k));
  const alive = new Set([...tpl.eyes.flatMap((e) => [e.pu, e.gl]), ...tpl.brows]); const skip = new Set();
  [...tpl.sweat, tpl.helmet, tpl.tank].forEach((o) => o.traverse((x) => skip.add(x))); tpl.head.children.forEach((c) => { if (c.geometry?.type === 'CircleGeometry') skip.add(c); });
  for (const k of ['worry', 'grin', 'disgust']) tpl.mouths[k].traverse((x) => skip.add(x));
  tpl.g.traverse((o) => { if (!o.isMesh || skip.has(o) || (o.parent && skip.has(o.parent))) return; const src = o; const own = mouthOf.get(o) ?? mouthOf.get(o.parent);
    const im = new THREE.InstancedMesh(lowGeo(o.geometry), o.material, n); im.frustumCulled = false; im.castShadow = !!o.castShadow; im.receiveShadow = false; G.add(im);
    parts.push({ src, im, mouth: own, alive: alive.has(o) || alive.has(o.parent), thumb: false }); });
  return { tpl, parts, list: [] };
}
function effVisible(o, root) { for (let x = o; x && x !== root; x = x.parent) if (!x.visible) return false; return true; }
function buildCrowd() {
  const G = sets.S; crowd = [makeCrowdTpl({}, 260, G), makeCrowdTpl({ seed: 4 }, 260, G), makeCrowdTpl({ seed: 2 }, 260, G)];
  const ok = (x, z) => { for (const [cx, cz] of [[CAR[0], CAR[1]], [-4, -16], [4, -12], [4, 28], [-4, 31]]) if (Math.abs(x - cx) < 1.4 && Math.abs(z - cz) < 2.8) return false;
    if (x > 4.4 && z > -4.5 && z < 5.5) return false; if (Math.abs(x) > 6.6) for (const t of fx.trees) if (Math.abs(t.z - z) < 1.0 && Math.sign(t.x) === Math.sign(x)) return false;
    if (Math.abs(x + 5.7) < 0.7 && Math.abs(z - 4.2) < 0.7) return false; if (Math.abs(x + 5.7) < 0.7 && Math.abs(z - 15.6) < 0.7) return false; if (Math.abs(x - 5.6) < 0.6 && Math.abs(z - 13.2) < 0.6) return false; return true; };
  let id = 0; const blocks = [[2.6, -27], [33, 17.2]];
  for (const [z0, z1] of blocks) for (let z = z0, r = 0; z >= z1; z -= 1.62, r++) for (let c = 0; c < 12; c++) {
    const x = -7.9 + c * 1.43 + (H(r, c) - 0.5) * 0.45 + (r % 2) * 0.3, zz = z + (H(c, r + 7) - 0.5) * 0.5; if (!ok(x, zz)) continue;
    const front = z0 > 10; const dir = front ? (zz < 23 ? -1 : c % 2 ? 1 : -1) : (zz > -8 ? 1 : c % 2 ? 1 : -1); const k = Math.floor(H(id, 3) * 3); const p = { x0: x, z0: zz, dir, s: 0.92 + H(id, 5) * 0.16, ph: H(id, 6) * 6.28, k, g: gnd(x), d: Math.hypot(x, zz - 6) };
    if (crowd[k].list.length < 260) { crowd[k].list.push(p); people.push(p); } id++; }
  // far crowd: simple low-poly people with blank white eyes, filling the street to the horizon
  const body = mergeGeometries([new THREE.CapsuleGeometry(0.16, 0.95, 3, 8).translate(0, 0.95, 0), new THREE.SphereGeometry(0.24, 10, 8).translate(0, 1.85, 0), new THREE.CylinderGeometry(0.06, 0.06, 0.5, 6).rotateX(0.5).translate(0.22, 1.2, 0), new THREE.CylinderGeometry(0.06, 0.06, 0.5, 6).rotateX(-0.5).translate(-0.22, 1.2, 0)].map((g) => g.toNonIndexed()));
  const eyes = mergeGeometries([new THREE.SphereGeometry(0.07, 8, 6).scale(1, 1.25, 0.6).translate(-0.085, 1.89, 0.2), new THREE.SphereGeometry(0.07, 8, 6).scale(1, 1.25, 0.6).translate(0.085, 1.89, 0.2)]);
  const N = 1500; far.body = new THREE.InstancedMesh(body, toon(THREE, '#f3f1ec'), N); const ink = new THREE.MeshBasicMaterial({ color: '#111111', side: THREE.BackSide }); ink.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += normalize(normal) * 0.03;'); };
  far.eyes = new THREE.InstancedMesh(body, ink, N);
  far.list = []; for (let i = 0; i < N; i++) { const front = i < 300; const x = -7.9 + H(i, 1) * 15.8, z = front ? 34 + H(i, 2) * 40 : -28 - H(i, 2) * 165; if (Math.abs(x) > 6.6 && H(i, 9) < 0.3) continue; far.list.push({ x0: x, z0: z, dir: H(i, 3) > 0.5 ? 1 : -1, g: gnd(x), s: 0.9 + H(i, 4) * 0.2 }); }
  for (const m of [far.body, far.eyes]) { m.count = far.list.length; m.frustumCulled = false; m.castShadow = m === far.body; G.add(m); }
}
// per-person world transform at time t
const heroPos = new THREE.Vector3();
function personXform(p, t) {
  const walkT = Math.min(t, T_STOP); let x = p.x0, z = p.z0 - p.dir * 1.15 * (T_STOP - walkT); if (t >= T_END) z = p.z0 - p.dir * 1.15 * T_STOP + p.dir * 1.15 * (t - T_END);
  let psi = p.dir > 0 ? 0 : Math.PI; const late = t >= T_TURN && t < T_END;
  if (late) { const to = Math.atan2(heroPos.x - x, heroPos.z - z); const k = sm(T_TURN, T_TURN + 0.6 + p.d * 0.004, t); psi = angLerp(psi, to, k);
    const step = sm(27.45, 28.5, t); if (step > 0) { const dx = 0 - x, dz = 6 - z, L = Math.hypot(dx, dz) || 1; x += dx / L * 1.2 * step; z += dz / L * 1.2 * step; } }
  return { x, z, psi, g: p.g };
}
function crowdPose(k, t) {
  const ph0 = [0, 2.1, 4.2][k]; let p;
  if (t < T_STOP || t >= T_END) p = walkPose((t >= T_END ? t : t) * 6.2 + ph0, 1); else if (t < T_TURN) p = walkPose(T_STOP * 6.2 + ph0, 1);
  else { const s = sm(T_TURN, T_TURN + 0.7, t); p = mixPose(walkPose(T_STOP * 6.2 + ph0, 1), { ...STILL, y: 0.9 }, s); }
  p = { ...p, x: 0, z: 0, f: 1, blink: 0, face: 'smile', look: [0, 0], yaw: Math.PI / 2 };
  if (t >= T_TURN && t < T_END) { p.tilt = 0.06 * Math.sin(t * 0.7); p.yaw = Math.PI / 2 + sm(T_TURN, T_TURN + 0.7, t) * Math.PI / 2; // eerie sway in sync; body side-on, face to you
    if (t >= T_COPY) { const h = heroPose(t - 0.08); p.aR = h.aR; p.aL = h.aL; p.tilt = h.tilt ?? p.tilt; }
    if (t >= 27.36 && t < 30.12) { const s = sm(27.45, 28.5, t); p.y = 0.9 + Math.sin(s * Math.PI) * 0.05; p.yaw = Math.PI + 0.7 * sm(28.75, 29.25, t); } // glide, no steps
    if (t >= 30.12) p.yaw = Math.PI + 0.7 * (1 - sm(30.3, 31.0, t));
    if (t >= 34.69 && t < 38.22) { const ph = Math.sin(t * 7.5); p.lean = 0.04 + ph * 0.05; p.y = 0.9 + ph * 0.025; p.aL = [0.1 + ph * 0.06, 0.1]; p.aR = [-0.1 - ph * 0.06, 0.1]; }
    if (t >= 38.22) { p.aR = [-0.06, 0.05]; p.aL = [0.06, 0.05]; } }
  if (!(t >= T_TURN && t < T_END)) p.yaw = Math.PI / 2;
  return p;
}
function updateCrowd(t) {
  const shown = t >= 1.95; for (const C of crowd) for (const pt of C.parts) pt.im.visible = shown; far.body.visible = shown;
  const h = heroAt(t); heroPos.set(h.x, 0, h.z); const live = t >= T_ERASE && t < T_END;
  const mouthLive = t < T_END && t >= 12.05 && t < 16.49 ? (t > 15.25 && t < 16.3 ? 'scream' : 'none') : t >= T_COPY && t < 27.36 && heroMouth(t - 0.1) === 'o' ? 'o' : 'none';
  for (let k = 0; k < 3; k++) { const C = crowd[k]; const p = crowdPose(k, t); C.tpl.pose(p, t); C.tpl.g.updateMatrixWorld(true);
    const side = t >= T_TURN && t < T_END ? sm(T_TURN, T_TURN + 0.7, t) : 0; const xf = C.list.map((q) => { const f = personXform(q, t); EE.set(0, f.psi - Math.PI / 2 - side * Math.PI / 2, 0); QQ.setFromEuler(EE); return new THREE.Matrix4().compose(V1.set(f.x, f.g, f.z), QQ, SV.setScalar(q.s)); });
    const er = C.list.map((q) => live && t > T_ERASE + q.d * 0.045);
    for (const part of C.parts) { const vis = part.mouth ? true : effVisible(part.src, C.tpl.g); const im = part.im;
      for (let i = 0; i < C.list.length; i++) { let show = vis; if (part.mouth) show = er[i] ? part.mouth === mouthLive : part.mouth === 'smile'; else if (part.alive) show = vis && !er[i];
        if (show) { M5.multiplyMatrices(xf[i], part.src.matrixWorld); im.setMatrixAt(i, M5); } else im.setMatrixAt(i, ZERO); }
      im.count = C.list.length; im.instanceMatrix.needsUpdate = true; } }
  // far crowd
  far.list.forEach((q, i) => { const walkT = Math.min(t, T_STOP); const z = q.z0 - q.dir * 1.15 * (T_STOP - walkT); let psi = q.dir > 0 ? 0 : Math.PI;
    if (t >= T_TURN && t < T_END) psi = angLerp(psi, Math.atan2(heroPos.x - q.x0, heroPos.z - z), sm(T_TURN + 0.3, T_TURN + 1.2, t)); const bob = t < T_STOP || t >= T_END ? Math.abs(Math.sin(t * 6.2 + i)) * 0.04 : 0;
    EE.set(0, psi, 0); QQ.setFromEuler(EE); M4.compose(V1.set(q.x0, q.g + bob, z), QQ, SV.setScalar(q.s)); far.body.setMatrixAt(i, M4); far.eyes.setMatrixAt(i, M4); });
  far.body.instanceMatrix.needsUpdate = far.eyes.instanceMatrix.needsUpdate = true; far.eyes.visible = shown;
}

// ---------- B: x-ray head with the self network ----------
const NODES = [[0, 0.32, 0.72], [0, 0.42, -0.42], [-0.58, 0.18, -0.3], [0.58, 0.18, -0.3], [-0.42, -0.3, 0.12], [0.42, -0.3, 0.12]];
const EDGES = [[0, 1], [1, 2], [1, 3], [0, 4], [0, 5], [2, 4], [3, 5], [0, 2], [0, 3]];
function edgeMat() { return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 }, uOn: { value: 1 } },
  vertexShader: 'varying vec2 vUv;\nvoid main(){ vUv = uv; vec4 p = vec4(position, 1.);\n#ifdef USE_INSTANCING\n p = instanceMatrix * p;\n#endif\n gl_Position = projectionMatrix * modelViewMatrix * p; }',
  fragmentShader: 'uniform float uT, uOn; varying vec2 vUv; void main(){ float p = pow(fract(vUv.x * 3. - uT * 1.4), 6.); vec3 on = vec3(1., .72, .25) * (.45 + p * 1.6); vec3 off = vec3(.16, .22, .34) * .6; gl_FragColor = vec4(mix(off, on, uOn), 1.); }' }); }
function brainHalf(s) { const g = new THREE.IcosahedronGeometry(1, 5); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { V1.fromBufferAttribute(p, i); const n = Math.sin(V1.x * 9 + V1.y * 5) * Math.sin(V1.y * 11 - V1.z * 7) * Math.sin(V1.z * 8 + V1.x * 3); V1.multiplyScalar(1 + n * 0.07); p.setXYZ(i, V1.x, V1.y, V1.z); }
  g.computeVertexNormals(); g.scale(0.5, 0.55, 0.82); g.translate(s * 0.27, 0.05, 0); return g; }
function buildBrain() {
  const G = sets.B; G.add(new THREE.HemisphereLight('#bfe6ff', '#1a2a4a', 1.4)); const kl = new THREE.DirectionalLight('#ffffff', 1.4); kl.position.set(3, 5, 6); G.add(kl);
  const grid = new THREE.GridHelper(80, 80, '#2f7fc0', '#163a6a'); grid.position.y = -0.2; grid.material.transparent = true; grid.material.opacity = 0.5; G.add(grid);
  const head = new THREE.Group(); head.position.set(0, 1.6, 0); G.add(head); br.head = head;
  const shellG = new THREE.SphereGeometry(1.32, 48, 32); const shellM = new THREE.MeshBasicMaterial({ color: '#5ad1ff', transparent: true, opacity: 0.07, depthWrite: false }); head.add(new THREE.Mesh(shellG, shellM));
  const lines = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(1.34, 2)), new THREE.LineBasicMaterial({ color: '#5ad1ff', transparent: true, opacity: 0.35 })); head.add(lines);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.33, 0.012, 8, 96), new THREE.MeshBasicMaterial({ color: '#9fe6ff' })); head.add(rim); br.rim = rim;
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 1.4, 20, 1, true), shellM); neck.position.set(0, 0.3 - 1.6 + 0.2, 0); G.add(neck);
  const shoulder = new THREE.Mesh(new THREE.CapsuleGeometry(0.25, 3.2, 6, 16).rotateZ(Math.PI / 2), shellM); shoulder.position.set(0, -0.35, 0); G.add(shoulder);
  br.brainM = new THREE.MeshToonMaterial({ color: '#ff9bb8', transparent: true, opacity: 0.72, emissive: '#5a1030', depthWrite: false });
  br.bL = brainHalf(-1); br.bR = brainHalf(1); for (const g of [br.bL, br.bR]) head.add(new THREE.Mesh(g, br.brainM));
  const GL = glowTex([[0, 'rgba(255,230,160,1)'], [0.3, 'rgba(255,170,60,0.55)'], [1, 'rgba(255,140,40,0)']]); br.nodeG = new THREE.SphereGeometry(0.075, 16, 12);
  br.nodes = NODES.map((q) => { const m = new THREE.Mesh(br.nodeG, new THREE.MeshBasicMaterial({ color: '#ffd27a' })); m.position.set(...q); head.add(m); const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GL, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.scale.setScalar(0.75); m.add(s); return { m, s }; });
  br.edgeGeos = EDGES.map(([a, b]) => { const A = new THREE.Vector3(...NODES[a]), Bv = new THREE.Vector3(...NODES[b]); const mid = A.clone().add(Bv).multiplyScalar(0.5); mid.y += 0.28; mid.multiplyScalar(1.05); return new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(A, mid, Bv), 40, 0.02, 6); });
  br.edges = br.edgeGeos.map((g) => { const m = new THREE.Mesh(g, edgeMat()); head.add(m); return m; });
  // "in everyone": a field of x-ray heads, instanced
  const pos = []; for (let i = -4; i <= 4; i++) for (let j = 1; j <= 6; j++) { if (j === 1 && Math.abs(i) < 1) continue; pos.push([i * 3.4 + (j % 2) * 1.7, 1.6, -j * 3.6 + 2.6]); } for (let i = -2; i <= 2; i++) if (i) pos.push([i * 3.4, 1.6, 3.2]);
  const n = pos.length; br.many = []; const mk = (geo, mat) => { const im = new THREE.InstancedMesh(geo, mat, n); pos.forEach((q, i) => im.setMatrixAt(i, M4.makeTranslation(...q))); im.frustumCulled = false; G.add(im); br.many.push(im); return im; };
  mk(shellG, shellM); mk(br.bL, br.brainM); mk(br.bR, br.brainM); br.manyEdge = edgeMat(); mk(mergeGeometries(br.edgeGeos), br.manyEdge); br.manyNode = new THREE.MeshBasicMaterial({ color: '#ffd27a' });
  const nm = new THREE.InstancedMesh(br.nodeG, br.manyNode, n * NODES.length); pos.forEach((q, i) => NODES.forEach((o, k) => nm.setMatrixAt(i * NODES.length + k, M4.makeTranslation(q[0] + o[0], q[1] + o[1], q[2] + o[2])))); nm.frustumCulled = false; G.add(nm); br.many.push(nm);
  // drifting data specks
  const sp = new THREE.BufferGeometry(); const a = []; for (let i = 0; i < 600; i++) a.push((H(i, 1) - 0.5) * 40, H(i, 2) * 14 - 2, (H(i, 3) - 0.5) * 40 - 6); sp.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); br.specks = new THREE.Points(sp, new THREE.PointsMaterial({ color: '#7fd4ff', size: 0.06, transparent: true, opacity: 0.7 })); G.add(br.specks);
}
const NODE_OFF = (i) => 9.25 + i * 0.2;
function updateB(t) {
  br.head.rotation.y = Math.sin(t * 0.5) * 0.25 + 0.15; br.rim.rotation.x = Math.PI / 2 + Math.sin(t) * 0.05; br.specks.rotation.y = t * 0.02;
  br.nodes.forEach((n, i) => { const on = 1 - sm(NODE_OFF(i), NODE_OFF(i) + 0.25, t); const flick = t > NODE_OFF(i) - 0.3 && t < NODE_OFF(i) ? (Math.sin(t * 60 + i) > 0 ? 1 : 0.3) : 1; n.m.material.color.set(on > 0.5 ? '#ffd27a' : '#2a3650').multiplyScalar(on > 0.5 ? flick : 1); n.s.material.opacity = on * flick; });
  br.edges.forEach((e, k) => { const [a, b] = EDGES[k]; e.material.uniforms.uT.value = t; e.material.uniforms.uOn.value = 1 - sm(Math.min(NODE_OFF(a), NODE_OFF(b)), Math.min(NODE_OFF(a), NODE_OFF(b)) + 0.3, t); });
  const off = sm(9.3, 10.6, t); br.brainM.color.set('#ff9bb8').lerp(C3('#6a7ea8'), off); br.brainM.emissive.set('#5a1030').lerp(C3('#0a1020'), off);
  const many = sm(10.9, 11.3, t); br.many.forEach((m) => (m.visible = t > 10.7)); const mo = 1 - sm(11.25, 11.55, t); br.manyEdge.uniforms.uT.value = t; br.manyEdge.uniforms.uOn.value = mo; br.manyNode.color.set(mo > 0.5 ? '#ffd27a' : '#2a3650');
}
function brainCam(cam, t) { // slow orbit, then a fast pull back over the field of heads ("in everyone")
  const a = lerp(-0.36, 0.3, sm(7.63, 10.9, t)), r = lerp(lerp(6.6, 5.8, sm(7.63, 10.8, t)), 22, sm(10.85, 11.7, t)), y = lerp(2.1, 12, sm(10.85, 11.8, t));
  cam.position.set(B + Math.sin(a) * r, y, Math.cos(a) * r); cam.fov = 40; cam.updateProjectionMatrix(); cam.lookAt(B, lerp(1.6, 0.4, sm(10.85, 11.8, t)), lerp(0, -5, sm(10.85, 11.8, t))); }

// ---------- per-frame ----------
const SKY = { m: { zen: '#3a72d0', hor: '#e8eef4', warm: '#ffd9b0', cover: 0.45, key: '#fff0d8', ki: 2.3, hs: '#d6e6ff', hg: '#7a7468', hi: 1.25 },
  s: { zen: '#36404f', hor: '#8e939c', warm: '#a89088', cover: 0.92, key: '#c4ccd8', ki: 1.15, hs: '#9aa6b8', hg: '#4a4a50', hi: 1.05 },
  d: { zen: '#141734', hor: '#c85a3c', warm: '#ff6a3a', cover: 0.62, key: '#ff9a6a', ki: 1.25, hs: '#6a6a9a', hg: '#3a2a2a', hi: 0.95 } };
const cA = new THREE.Color(), cB = new THREE.Color();
function mixC(a, b, c, k1, k2) { return cA.set(a).lerp(cB.set(b), k1).lerp(C3(c), k2).clone(); }
function mood(t) { const on = t < T_END; return [on ? sm(20.9, 22.0, t) : 0, on ? sm(29.6, 31.2, t) : 0]; }
function updateS(t) {
  const [k1, k2] = mood(t); const u = sky.material.uniforms; u.zen.value.copy(mixC(SKY.m.zen, SKY.s.zen, SKY.d.zen, k1, k2)); u.hor.value.copy(mixC(SKY.m.hor, SKY.s.hor, SKY.d.hor, k1, k2)); u.warm.value.copy(mixC(SKY.m.warm, SKY.s.warm, SKY.d.warm, k1, k2));
  u.cover.value = lerp(lerp(SKY.m.cover, SKY.s.cover, k1), SKY.d.cover, k2); u.sun.value.set(0.3, lerp(0.2, 0.06, k2), -0.93).normalize(); sky.update(t * (1 + k1 * 3));
  sun.color.copy(mixC(SKY.m.key, SKY.s.key, SKY.d.key, k1, k2)); sun.intensity = lerp(lerp(SKY.m.ki, SKY.s.ki, k1), SKY.d.ki, k2); hemi.color.copy(mixC(SKY.m.hs, SKY.s.hs, SKY.d.hs, k1, k2)); hemi.groundColor.copy(mixC(SKY.m.hg, SKY.s.hg, SKY.d.hg, k1, k2)); hemi.intensity = lerp(lerp(SKY.m.hi, SKY.s.hi, k1), SKY.d.hi, k2); fill.intensity = lerp(0.9, 0.55, Math.max(k1, k2));
  ctx.scene.fog.color.copy(u.hor.value); ctx.scene.fog.near = lerp(60, 30, k1); ctx.scene.fog.far = lerp(420, 260, k1); fx.skyline.material.color.copy(mixC('#b9c6d8', '#7e8590', '#5a4a5a', k1, k2));
  // streetlights: flicker on in the storm, full at dusk
  const lamp = Math.max(k2, k1 * 0.5 * (Math.sin(t * 37) > 0.2 ? 1 : 0.2)) * (t < T_END ? 1 : 0); fx.lampM.color.set('#d8d4c4').lerp(C3('#fff1c8'), lamp); fx.glows.forEach((g) => (g.material.opacity = lamp)); fx.pools.forEach((p) => (p.material.opacity = lamp * 0.8)); fx.lamps.forEach((l) => (l.intensity = lamp * 14));
  // traffic lights keep cycling
  const ph = Math.floor(t / 2.5) % 3; fx.tl.forEach((l) => l.forEach((m, k) => m.material.color.set(['#ff3b30', '#ffcc00', '#34c759'][k]).multiplyScalar(k === [2, 1, 0][ph] ? 1 : 0.18)));
  updateCrowd(t);
  // hero
  const h = heroAt(t); const p = heroPose(t); place(heroW, h.x, h.g, h.z, h.psi); p.x = 0; p.z = 0; p.f = 1; p.yaw = Math.PI / 2 + (p.yaw ?? 0); hero.pose(p, t);
  const lose = t >= 41.6 && t < T_END; hero.eyes[0].e.children[0].material.color.set(lose ? '#cfcfcf' : '#ffffff'); blank(hero, lose && (t > 42.55 || Math.sin(t * 47) > 0.3), 'flat');
  // the man he grabs (blank, repeats him)
  m1W.visible = t >= 12.0 && t < T_TURN; if (m1W.visible) { place(m1W, M1[0], 0, M1[1], 0); const q = { ...STILL, x: 0, y: 0.9, z: 0, f: 1, yaw: Math.PI / 2, blink: 0, face: 'flat', lean: -0.04 + Math.sin(t * 15) * 0.03 * (t > 12.6 && t < 15.1 ? 1 : 0), look: [0, 0] }; q.tilt = Math.sin(t * 15 + 1) * 0.08 * (t > 12.6 && t < 15.1 ? 1 : 0); m1.pose(q, t); blank(m1, true, t > 15.25 && t < 16.3 ? 'scream' : 'none'); }
  // woman at the mirror + her reflection
  womW.visible = rwW.visible = t >= 15 && t < 22; if (womW.visible) { const reach = sm(18.0, 18.6, t); const q = { ...STILL, x: 0, y: 0.9, z: 0, f: 1, yaw: Math.PI / 2 + Math.sin(t * 0.8) * 0.12, blink: 0, face: 'flat', look: [0, 0], tilt: Math.sin(t * 1.1) * 0.22, aR: [lerp(-0.06, 1.45, reach), lerp(0.05, 0.35, reach)] };
    place(womW, WOM[0], SW, WOM[1], Math.PI / 2); wom.pose(q, t); blank(wom, true); place(rwW, WOM[0] - WX, SW, WOM[1], Math.PI / 2); rw.pose(q, t); blank(rw, true); }
  // hero's reflection: blank face while his own still has one
  rhW.visible = t >= 38.0 && t < T_END; if (rhW.visible) { place(rhW, HW[0] - WX, SW, HW[1], Math.PI / 2); rh.pose(p, t); blank(rh, true, 'flat'); }
  // coffee cup slips at "stops"
  { const cp = people.reduce((a, q) => (Math.hypot(q.x0 - 2.6, q.z0 - 0.5) < Math.hypot(a.x0 - 2.6, a.z0 - 0.5) ? q : a)); const f = personXform(cp, T_STOP); const ft = t - T_STOP;
    fx.cup.visible = t > 4.0 && t < 12.05; const y = ft < 0 ? 1.15 : Math.max(0.08, 1.15 - 4.9 * ft * ft); fx.cup.position.set(f.x + 0.38, f.g + y, f.z + 0.25); fx.cup.rotation.set(ft > 0 ? Math.min(1.57, ft * 4) : 0, 0, ft > 0 ? Math.min(0.6, ft * 2) : 0);
    const sp = sm(T_STOP + 0.47, T_STOP + 1.3, t); fx.spill.visible = fx.cup.visible && sp > 0; fx.spill.position.set(f.x + 0.5, f.g + 0.012, f.z + 0.3); fx.spill.scale.set(0.5 * sp + 0.01, 1, 0.35 * sp + 0.01); }
}

function showSet(s) { const { scene } = ctx; for (const [k, g] of Object.entries(sets)) g.visible = k === s; scene.background = s === 'B' ? bpBg : null; }
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1]; const on = !!prev && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1, i }; }
const DRIFT = { S: 0.03, B: 0.04 };
function drift(cam, set, t) { let a = DRIFT[set]; if (t > 41.6 && t < T_END) a = 0.004; cam.position.x += Math.sin(t * 0.63) * a; cam.position.y += Math.sin(t * 0.81 + 1.3) * a * 0.6; cam.position.z += Math.sin(t * 0.47 + 2.1) * a * 0.5; cam.updateMatrixWorld(); }
function setCam(cam, set, t) { if (set === 'B') brainCam(cam, t); else if (t < 4.04) { const q = hookCam(t); cam.position.set(...q.pos); cam.fov = lerp(34, 50, sm(1.9, 2.65, t)); cam.updateProjectionMatrix(); cam.lookAt(...q.look); } drift(cam, set, t);
  if (t > 41.6 && t < T_END) { const a = 0.012 * sm(42.4, 42.6, t) * (1 - sm(43.0, 43.3, t)); cam.position.x += Math.sin(t * 83) * a; cam.position.y += Math.cos(t * 71) * a; cam.updateMatrixWorld(); } }
export function update(t) {
  const tr = trans(t); const { camera } = ctx; setCam(camera, tr.cur.set, t);
  const act = new Set([tr.cur.set]); if (tr.on) act.add(tr.prev.set); if (act.has('S')) updateS(t); if (act.has('B')) updateB(t);
  showSet(tr.cur.set); updateDiagrams(t);
  // light flicker at "Then it gets worse"
  const fl = t > 20.88 && t < 21.7 ? (Math.sin(t * 41) > 0.35 ? 0.85 : 0) * (1 - sm(21.3, 21.7, t)) : 0; fx.flash.style.opacity = fl; fx.white.style.opacity = sm(1.84, 1.95, t) * (1 - sm(1.95, 2.25, t)) * 0.9;
}
const WP = new THREE.Vector3();
function postFx(t, s, cam) {
  const o = { lens: [0, 0, 0, 0], lens2: [0, 0, 0, 0], shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.11, threshold: 0.9, vig: 0.28, sat: 1.05 };
  const [k1, k2] = mood(t); o.sat = lerp(1.05, 0.72, Math.max(k1, 0)) + k2 * 0.15; o.vig = 0.28 + 0.2 * Math.max(k1, k2);
  if (s === 'S') {
    if (t > 1.85 && t < 2.15) o.ca = 0.02 * (1 - sm(1.95, 2.15, t)); if (t > T_ERASE && t < 3.6) { hero.head.getWorldPosition(WP); const q = screenOf(THREE, cam, WP, 1); o.shock = [q.x, q.y, (t - T_ERASE) * 0.85, 0.03 * (1 - sm(T_ERASE, 3.6, t))]; o.ca = 0.008 * (1 - sm(T_ERASE, 3.0, t)); }
    if (t > T_STOP && t < T_STOP + 0.6) o.ca = 0.008 * (1 - sm(T_STOP, T_STOP + 0.6, t));
    if (t > T_COPY && t < T_COPY + 0.5) o.ca = 0.008 * (1 - sm(T_COPY, T_COPY + 0.5, t));
    if (k2 > 0) { o.bloom = 0.2; o.threshold = 0.85; }
    if (t > 41.6 && t < T_END) { o.ca = 0.004 + 0.01 * sm(42.4, 42.6, t); o.vig = 0.55; o.sat = 0.6; o.bloom = 0.04; }
    if (t > 26.3 && t < 26.9) o.ca = 0.008 * (1 - sm(26.3, 26.9, t));
  } else { o.bloom = 0.32; o.threshold = 0.8; o.vig = 0.4; o.sat = 1.0; }
  return o;
}
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = ''; const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  if (tr.on) { shotCamera(camB, [tr.prev], tr.prev.end - 1e-3); camB.far = 2400; camB.updateProjectionMatrix(); setCam(camB, tr.prev.set, tr.prev.end - 1e-3); camB.updateMatrixWorld();
    drawB = () => { if (tr.prev.set === 'S') updateS(tr.prev.end - 1e-3); showSet(tr.prev.set); renderer.render(scene, camB); if (tr.prev.set === 'S') updateS(t); }; }
  const fxA = postFx(t, tr.cur.set, camera);
  post.frame({ drawA: () => { showSet(tr.cur.set); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...fxA });
}

// ---------- overlays ----------
function buildDiagrams() {
  D = makeDiagram(document.getElementById('stage'));
  dg.self = D.panel({ label: 'PEOPLE WITH A SELF', value: '8,000,000,000', color: DC.amber, bar: true }); dg.self.d.querySelector('.dg-val').style.fontSize = '92px';
  dg.clock = D.panel({ label: 'MONDAY', value: '8:00', unit: 'AM', sub: 'THE WHOLE CITY STOPS', color: DC.cyan });
  dg.frozen = D.tag('FROZEN MID-STEP', DC.red);
  dg.net = D.panel({ label: "THE 'ME' NETWORK", value: 'ONLINE', sub: 'DEFAULT MODE NETWORK', color: DC.amber }); dg.netV = dg.net.d.querySelector('.dg-val');
  dg.who = D.tag('"WHO AM I?"', DC.amber); dg.whoL = D.leader(DC.amber); dg.past = D.tag('"MY PAST"', DC.amber); dg.pastL = D.leader(DC.amber);
  dg.every = D.panel({ label: 'SWITCHED OFF IN', value: '8,000,000,000', unit: 'BRAINS', color: DC.red }); dg.every.d.querySelector('.dg-val').style.fontSize = '92px';
  dg.q1 = D.tag("WHAT'S YOUR NAME?!", DC.white); dg.q1L = D.leader(DC.white); dg.q2 = D.tag("WHAT'S YOUR NAME?!", DC.red); dg.q2L = D.leader(DC.red);
  dg.mir = D.panel({ label: 'THE MIRROR TEST', value: 'THAT\'S ME?', color: DC.cyan }); dg.mir.d.querySelector('.dg-val').style.fontSize = '84px';
  dg.tod = D.tag('TODDLERS · 18 MONTHS ✓', DC.lime); dg.chimp = D.tag('CHIMPS ✓', DC.lime); dg.them = D.tag('THEM ✗', DC.red);
  dg.then = D.panel({ label: '', value: 'THEN…', color: DC.red }); dg.then.d.querySelector('.dg-val').style.fontSize = '130px';
  dg.copy = D.tag('COPYING YOU', DC.red);
  dg.copies = D.panel({ label: 'COPIES OF YOU', value: '0', sub: 'VS. 1 REAL YOU', color: DC.red, bar: true }); dg.copies.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.breath = D.panel({ label: 'BREATHING IN SYNC', value: 'IN', color: DC.cyan, bar: true });
  dg.last = D.tag('THE LAST ONE?', DC.cyan); dg.them2 = D.tag('ONE OF THEM?', DC.red);
}
function updateDiagrams(t) {
  const cam = ctx.camera; cam.updateMatrixWorld(); const W = (o) => o.getWorldPosition(new THREE.Vector3()); const fd = (a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t)); const TOP = 300;
  let k = fd(2.05, 4.04); dg.self.place(540, TOP - 40, k); { const e = sm(2.1, 3.85, t); const n = Math.max(1, Math.round(8e9 * Math.pow(1 - e, 3))); dg.self.set(fmt(n)); dg.self.bar(1 - e); }
  k = fd(4.25, 7.63); dg.clock.place(540, TOP - 40, k); dg.frozen.place(540, 980, fd(6.55, 7.63));
  k = fd(7.85, 10.85); dg.net.place(540, TOP - 50, k); { const off = t > 9.95; dg.net.set(off ? 'OFFLINE' : 'ONLINE'); dg.net.d.style.setProperty('--c', off ? DC.red : DC.amber); }
  { const kk = fd(8.3, 10.85); const a = toPx(cam, W(br.nodes[0].m)), b = toPx(cam, W(br.nodes[1].m)); dg.whoL.draw(a, [880, a[1] + 260], kk, t); dg.who.place(880, a[1] + 260, kk, 'r'); dg.pastL.draw(b, [190, b[1] + 380], kk * fd(8.6, 10.85), t); dg.past.place(190, b[1] + 380, kk * fd(8.6, 10.85), 'l'); }
  dg.every.place(540, TOP - 40, fd(10.95, 12.05));
  { const k1 = fd(14.0, 15.2, 0.15), k2 = fd(15.27, 16.49, 0.15); const a = toPx(cam, W(hero.head)), b = toPx(cam, W(m1.head)); dg.q1L.draw([a[0], a[1] - 70], [a[0] + 40, a[1] - 330], k1, t); dg.q1.place(a[0] + 40, a[1] - 330, k1); dg.q2L.draw([b[0], b[1] - 70], [b[0] - 30, b[1] - 420], k2, t); dg.q2.place(b[0] - 30, b[1] - 420, k2 * (1 + 0.05 * Math.sin(t * 30))); }
  k = fd(16.7, 20.88); dg.mir.place(540, TOP - 50, k); dg.tod.place(540, TOP + 190, fd(17.0, 20.88)); dg.chimp.place(540, TOP + 290, fd(17.5, 20.88)); dg.them.place(540, TOP + 400, fd(19.2, 20.88, 0.12));
  k = fd(21.0, 22.87, 0.1); dg.then.place(540 + (k > 0 ? Math.sin(t * 60) * 10 * (1 - sm(21.1, 21.8, t)) : 0), 560, k);
  dg.copy.place(540, TOP - 40, fd(24.55, 27.3, 0.12));
  k = fd(31.0, 34.69); dg.copies.place(540, TOP - 40, k); { const e = sm(32.5, 34.3, t); dg.copies.set(fmt(Math.round(8e9 * e * e))); dg.copies.bar(e); }
  k = fd(35.2, 38.22); dg.breath.place(540, TOP - 40, k); { const ph = Math.sin(t * 7.5); dg.breath.set(ph > 0 ? 'IN' : 'OUT'); dg.breath.bar(0.5 + ph * 0.5); }
  dg.last.place(300, TOP + 60, fd(43.6, 46.9)); dg.them2.place(780, TOP + 60, fd(44.9, 46.9));
}
