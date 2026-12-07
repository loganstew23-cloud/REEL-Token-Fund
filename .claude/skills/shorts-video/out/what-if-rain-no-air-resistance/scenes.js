// What if rain didn't slow down? L9 stick man standard + L10 drone camera layer + Sketchfab/Poly Haven models.
// Hook twist = BULLET-TIME FREEZE: a bun-shaped raindrop hangs frozen over a leaf with frozen rain all around, then time
// snaps and it punches straight through the leaf. Loop: the ending lands on the same frozen drop ("like this one").
// Sets: L macro leaf (600), M meadow + storm (0), Q blueprint (-300), C city street (300).
import * as THREE from 'three';
import { makeStickMan, POSE } from '/engine/kit/stickman.js';
import { buildMeadow, meadowHeight } from '/engine/kit/toonworld.js';
import { toon, outline, skyGradient } from '/engine/kit/toon.js';
import { shotCamera } from '/engine/camera.js';
import { makePost, screenOf } from '/engine/kit/post.js';
import { makeDiagram, toPx, fmt, C as DC } from '/engine/kit/diagram.js';
import { makeSkyDome, makeRidges, grassClumps, groundDetailTex, forest, treeGeo } from '/engine/kit/nature.js';
import { loadModel } from '/engine/kit/models.js';
import { smooth } from '/engine/kit/smooth.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const duration = 52.6;
export const vo = [];
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const P = (x, y, z, lx, ly, lz) => ({ pos: [x, y, z], look: [lx, ly, lz] });

// ---------- beats (voice.wav seconds) ----------
const BT = { snap: 2.1, off: 13.25, fast: 13.75, punch: 19.35, toss: 21.8, hits: 24.7, head: 26.05, strip: 27.2, flat: 28.85, car: 30.45, sand: 31.3, warn: 32.6,
  andthen: 35.2, hail: 36.12, bolt: 36.2, roof: 38.3, pistol: 40.0, on: 42.45, thank: 42.84, armor: 43.86, myth: 47.2, buns: 48.6, bun2: 50.1, end: 51.15 };
const L = 600, Q = -300, C = 300;
const gy = (x, z) => meadowHeight(x, z), g0 = gy(0, 0);
const LV = [1.08, -0.42];                         // lever switch, in front of the hero (hero faces +x)
const TREES = [[-3.4, -3.4], [-5.2, -0.6], [-2.2, -6.0], [3.4, -5.6]];
const FLD = [8.5, 3.5, 6.5, 5.5];                 // crop field: centre x, z, size x, z
const CAR = V3(C + 0.5, 0, 2.1);                  // your car (world)
const gF = gy(FLD[0], FLD[1]), gT = gy(-3.6, -3.0);

// rain: 0 = gentle (air on), 1 = bullet rain (air off); frozen in the hook / ending
const RK = (t) => (t < BT.off ? 0 : t < BT.on ? sm(BT.off, BT.fast, t) : 1 - sm(BT.on, BT.on + 0.4, t));
const FROZEN = (t) => t < BT.snap || t >= BT.end;
const vFall = (t) => lerp(6.5, 72, RK(t));
const DT = 0.01, DTAB = (() => { const n = Math.ceil(duration / DT) + 2, a = new Float32Array(n); for (let i = 1; i < n; i++) a[i] = a[i - 1] + vFall(i * DT) * DT; return a; })();
const fallD = (t) => { const i = Math.max(0, Math.min(DTAB.length - 2, Math.floor(t / DT))), k = t / DT - i; return lerp(DTAB[i], DTAB[i + 1], k); };

// ---------- shots: drone flights, the camera never parks ----------
const SH = (set, start, end, fov, keys, extra = {}) => ({ set, start, end, move: 'drone', fov, from: keys[0], via: keys.slice(1, -1), to: keys[keys.length - 1], ...extra, bank: Math.min(0.06, (extra.bank ?? 0.1) * 0.45) });
const L0 = P(L + 1.05, 1.32, 1.95, L + 0.1, 0.82, 0.15), L1 = P(L + 0.95, 1.32, 1.85, L + 0.12, 0.98, 0.2);
export const shots = [
  // hook: frozen bun drop over a leaf, slow orbit-push; at the snap it dives through the leaf and the drone drops with it
  SH('L', 0, 3.3, 40, [L0, L1, P(L + 0.85, 0.95, 1.6, L + 0.12, 0.35, 0.2), P(L + 1.0, 0.75, 1.9, L + 0.12, 0.0, 0.2)]),
  // 2 km: tilt up at the cloud base, then dive down with one drop to the meadow
  SH('M', 3.3, 6.2, 50, [P(9, 64, 20, 2, 80, -26), P(7, 58, 15, 1, 20, -2), P(4, 26, 9, 0, 0, 0), P(2.4, g0 + 4.2, 6.2, 0, g0 + 1.4, 0)], { bank: 0.12 }),
  // blueprint: gravity down, air drag up
  SH('Q', 6.2, 8.6, 44, [P(Q + 2.6, 3.7, 7.6, Q, 3.0, 0), P(Q + 0.2, 3.5, 7.2, Q, 3.0, 0), P(Q - 1.8, 3.3, 6.6, Q, 2.9, 0)]),
  // soft rain: drone circles the hero under his umbrella
  SH('M', 8.6, 11.6, 44, [P(2.5, g0 + 1.3, 3.5, 0.15, g0 + 1.45, 0), P(0.6, g0 + 1.15, 4.0, 0.15, g0 + 1.45, 0), P(-1.3, g0 + 1.05, 3.5, 0.2, g0 + 1.5, 0)]),
  // switch the air off: wide to the lever and his grin
  SH('M', 11.6, 14.4, 42, [P(-1.4, g0 + 1.7, 4.6, 0.4, g0 + 1.25, 0), P(0.6, g0 + 1.45, 3.4, 0.6, g0 + 1.2, -0.2), P(1.7, g0 + 1.35, 2.3, 0.65, g0 + 1.15, -0.3)]),
  // 700 km/h: rush in on his face as the rain turns to bullets
  SH('M', 14.4, 17.0, 46, [P(2.8, g0 + 1.4, 2.6, 0.1, g0 + 1.6, 0), P(1.7, g0 + 1.65, 1.8, 0.05, g0 + 1.7, 0), P(1.05, g0 + 1.8, 1.3, 0.0, g0 + 1.75, 0)]),
  // F1 race on the blueprint track (camera chases the pair)
  SH('Q', 17.0, 19.3, 46, [P(Q + 30, 2.2, 7.5, Q + 34, 0.7, 0), P(Q + 42, 2.4, 8.0, Q + 46, 0.7, 0), P(Q + 54, 2.8, 8.6, Q + 58, 0.7, 0)], { cam: 'race' }),
  // x500: under the umbrella looking up as the holes punch through
  SH('M', 19.3, 21.7, 56, [P(0.42, g0 + 1.25, 1.0, 0.15, g0 + 2.45, -0.05), P(0.75, g0 + 1.15, 1.35, 0.1, g0 + 2.3, 0), P(1.25, g0 + 1.2, 1.9, 0.1, g0 + 2.0, 0)]),
  // airsoft: circle him while he dances in the hail of drops
  SH('M', 21.7, 24.6, 46, [P(2.6, g0 + 1.5, 2.8, 0, g0 + 1.2, 0), P(0.4, g0 + 1.7, 3.6, 0, g0 + 1.25, 0), P(-2.3, g0 + 1.4, 2.7, 0, g0 + 1.2, 0)], { bank: 0.12 }),
  // a hundred a second, on your head: drop in on the top of his head
  SH('M', 24.6, 27.15, 44, [P(2.6, g0 + 2.4, 2.8, 0.0, g0 + 1.45, 0), P(1.9, g0 + 2.3, 2.2, 0.0, g0 + 1.55, 0), P(1.4, g0 + 2.2, 1.75, 0.0, g0 + 1.6, 0)]),
  // trees stripped: fly past the oaks
  SH('M', 27.15, 28.8, 48, [P(0.2, gT + 2.4, 2.6, -3.4, gT + 1.9, -3.4), P(-2.2, gT + 2.6, 2.8, -4.0, gT + 1.9, -2.8), P(-4.6, gT + 2.6, 3.4, -4.4, gT + 1.8, -1.6)], { bank: 0.14 }),
  // crops flattened: skim low over the field
  SH('M', 28.8, 30.4, 46, [P(4.6, gF + 2.6, 8.4, 8.2, gF + 0.3, 3.4), P(7.4, gF + 2.2, 8.6, 9.0, gF + 0.2, 3.0), P(10.6, gF + 2.1, 8.2, 9.8, gF + 0.2, 2.6)], { bank: 0.12 }),
  // your car? sandblasted
  SH('C', 30.4, 32.3, 44, [P(C + 9.5, 2.6, 11.5, C + 0.5, 0.8, 2.1), P(C + 7.4, 2.2, 10.2, C + 0.5, 0.8, 2.1), P(C + 5.8, 1.9, 9.0, C + 0.4, 0.8, 2.1)]),
  // cloudy sky = warning: rise and tilt up at the storm rolling over the street
  SH('C', 32.3, 34.9, 50, [P(C - 3.0, 1.6, 6.8, C + 0.5, 1.1, 1.0), P(C - 5.0, 2.6, 8.4, C + 3, 8, -12), P(C - 6.4, 3.4, 9.2, C + 6, 18, -32)], { bank: 0.1 }),
  // and then... there's hail: slow creep under the green cloud
  SH('C', 34.9, 37.6, 46, [P(C - 5.0, 2.0, 11.0, C + 2, 11, -30), P(C - 4.2, 1.8, 10.0, C + 1.5, 9, -24), P(C - 3.4, 1.7, 9.2, C + 1, 6, -18)]),
  // golf-ball hail through the roof
  SH('C', 37.6, 39.4, 40, [P(C + 6.2, 5.2, 9.4, C + 0.5, 1.0, 2.1), P(C + 5.0, 4.4, 8.4, C + 0.5, 1.0, 2.1), P(C + 4.2, 3.8, 7.6, C + 0.5, 1.0, 2.1)]),
  // hail vs pistol bullet bars
  SH('Q', 39.4, 41.3, 44, [P(Q + 80.8, 3.8, 10.6, Q + 80, 3.0, 0), P(Q + 80, 3.6, 10.0, Q + 80, 3.0, 0), P(Q + 79.2, 3.5, 9.6, Q + 80, 3.0, 0)]),
  // he flips the air back on
  SH('M', 41.3, 43.6, 44, [P(1.9, g0 + 1.0, 2.7, 0.6, g0 + 0.95, -0.3), P(2.5, g0 + 1.4, 3.2, 0.4, g0 + 1.0, -0.1), P(3.0, g0 + 1.9, 3.8, 0.2, g0 + 1.0, 0)]),
  // relief: crane up over him lying in the grass under his air shield
  SH('M', 43.6, 45.9, 46, [P(1.3, g0 + 1.6, 2.3, -0.2, g0 + 0.3, 0), P(0.9, g0 + 3.0, 3.0, -0.2, g0 + 0.4, 0), P(0.6, g0 + 4.6, 3.9, -0.2, g0 + 0.5, 0)]),
  // myth vs real: teardrop -> sphere -> bun
  SH('Q', 45.9, 51.15, 42, [P(Q + 118.6, 3.6, 7.4, Q + 120.3, 3.0, 0), P(Q + 120.4, 3.4, 7.0, Q + 120.6, 3.0, 0), P(Q + 121.4, 3.7, 9.8, Q + 121.3, 3.0, 0)]),
  // like this one: back to the frozen drop over the leaf -> loops into frame 1
  SH('L', 51.15, duration, 40, [P(L + 1.7, 1.5, 3.0, L + 0.05, 0.9, 0.1), P(L + 1.35, 1.4, 2.4, L + 0.08, 0.86, 0.12), L0]),
];

// ---------- helpers ----------
let ctx, sets = {}, city = {}, meadow, post, camB, D, dg = {}, fx = {}, hero, cityPeople = [], car = {}, Qo = {}, Lo = {}, umb = {}, lever = {}, rain = {}, hail = {};
const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), SV = new THREE.Vector3();
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function canvasTex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); t.anisotropy = 8; return t; }
function puffTex(top = '#ffffff', mid = '#f2ece2', bot = '#c9bfae', ink = '#1a1410') { // cartoon cloud puff: overlapping discs, shaded underside, ink edge
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const B = [[128, 140, 70], [80, 150, 50], [176, 150, 52], [105, 105, 50], [155, 108, 46], [128, 175, 52]];
  x.fillStyle = ink; for (const [a, b, r] of B) { x.beginPath(); x.arc(a, b, r + 4, 0, 7); x.fill(); }
  for (const [a, b, r] of B) { const g = x.createLinearGradient(0, b - r, 0, b + r); g.addColorStop(0, top); g.addColorStop(0.6, mid); g.addColorStop(1, bot); x.fillStyle = g; x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function lights(G, key = '#fff1d6', ki = 2.4, sky = '#d6ecff', grd = '#6f7b5c', hi = 1.25, at = [6, 10, 7]) {
  const d = new THREE.DirectionalLight(key, ki); d.position.set(...at); G.add(d); G.add(d.target);
  const h = new THREE.HemisphereLight(sky, grd, hi); G.add(h); const rim = new THREE.DirectionalLight('#cfe6ff', 1.1); rim.position.set(-4, 5, -8); G.add(rim); return { d, h, rim };
}
function arrow(col, len = 1.6, r = 0.07) { const g = new THREE.Group(); const m = toon(THREE, col, { emissive: col, emissiveIntensity: 0.35 });
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 16).translate(0, len / 2, 0), m); const hd = new THREE.Mesh(new THREE.ConeGeometry(r * 2.6, r * 5, 20).translate(0, len + r * 2.5, 0), m);
  [sh, hd].forEach((o) => { outline(THREE, o, 0.025); g.add(o); }); g.userData.len = len; return g; }
// stick men: hero = black with red scarf; everyone else plain white (notes.md)
let SKIN, INK, EYEW;
function bland(r) { SKIN ??= toon(THREE, '#f3f1ec'); INK ??= new THREE.MeshBasicMaterial({ color: '#1d1d22' }); const body = r.head.children[0].material;
  r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; }); EYEW ??= new THREE.MeshBasicMaterial({ color: '#ffffff' });
  r.eyes.forEach((e) => { const b = e.e.children[0]; b.material = EYEW; const ring = new THREE.Mesh(b.geometry, INK); ring.scale.set(b.scale.x * 1.2, b.scale.y * 1.17, b.scale.z * 0.8); ring.position.z = -0.008; e.e.add(ring); });
  r.lids.forEach((l) => (l.visible = false)); if (r.nose) r.nose.visible = false;
  const ink = (o) => o.traverse((x) => { if (x.isMesh && x.material.isMeshBasicMaterial && x.material.color.getHex() === 0xffffff) x.material = INK; });
  Object.values(r.mouths).forEach(ink); r.brows.forEach(ink); return r; }
const SM = (o) => { const r = makeStickMan(THREE, o); const f = r.pose.bind(r); r.pose = (p, t) => f({ ...p, yaw: Math.PI / 2 + (p.yaw ?? 0) }, t); return r; };
function wrap(rig, parent) { const w = new THREE.Group(); w.add(rig.g); parent.add(w); rig.w = w; return rig; }
function place(r, x, y, z, psi) { r.w.position.set(x, y, z); r.w.rotation.set(0, psi - Math.PI / 2, 0); }
// 2-link arm IK in the rig's profile plane: returns [a0, a1] so the hand reaches (dx, dy) from the shoulder (f = 1)
function ik(dx, dy, bend = 1) { const l1 = 0.31, l2 = 0.3, d = Math.min(l1 + l2 - 1e-3, Math.max(0.05, Math.hypot(dx, dy)));
  const base = Math.atan2(dx, -dy), c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), off = Math.acos(Math.max(-1, Math.min(1, c)));
  const a0 = base - bend * off, c2 = (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2); return [a0, bend * (Math.PI - Math.acos(Math.max(-1, Math.min(1, c2))))]; }
const handW = (r, side) => { r.w.updateMatrixWorld(true); const h = r.hands?.[side] ?? [0, 1, 0]; return r.g.localToWorld(V3(h[0], h[1], h[2])); };

// ---------- setup ----------
export async function setup(c) {
  ctx = c; window.__ctx = c; const { scene, renderer, camera } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  camera.far = 2400; camera.updateProjectionMatrix();
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; // glassy drops only (toon ignores it)
  meadow = buildMeadow(THREE, scene, { clear: [[0, 0, 0.9], [LV[0], LV[1], 0.5], [FLD[0], FLD[1], 4.6]] }); sets.M = meadow.group;
  for (const [k, x] of [['L', L], ['Q', Q], ['C', C]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  fx.bp = skyGradient(THREE, '#06142e', '#0b2350', '#123a74');
  buildMeadowPlus(); buildHeroTrees(); buildField(); buildLever(); buildUmbrella(); buildHero(); buildCloudDeck();
  buildLeaf(); buildBlueprint(); buildCity(); buildDiagrams(); buildOverlays();
  rain.M = makeRain(sets.M, 4200, 22, 16); rain.C = makeRain(sets.C, 4200, 24, 18); rain.L = makeRain(sets.L, 900, 9, 7);
  fx.splM = makeSplashes(sets.M, 70); fx.splC = makeSplashes(sets.C, 70); fx.hits = makeHits(sets.M, 22);
  await addModels();
  post = makePost(THREE, renderer, { bloom: 0.18, threshold: 0.9 }); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 2400);
  let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = []; } }); // SFX come from sfx.wav
}

// ---------- M: realistic sky, ridges, forest, grass; storm palette driven per frame ----------
function buildMeadowPlus() {
  const G = sets.M; meadow.clouds.forEach((c) => (c.visible = false)); meadow.mounts.forEach((m) => (m.visible = false)); meadow.flutter.forEach((b) => (b.visible = false));
  G.traverse((o) => { if (o.isMesh && o.geometry.type === 'ConeGeometry' && o.geometry.parameters.radius > 3 && o.getWorldPosition(V1).z < -40) o.visible = false; });
  fx.skyM = makeSkyDome(THREE, { sun: [0.35, 0.28, -0.9], zenith: '#56739c', horizon: '#cbd6e2', warm: '#f2e2c8', cover: 0.7 }); G.add(fx.skyM);
  G.add(makeRidges(THREE, { cx: 0, cz: -10, r0: 95, r1: 330, h: 95, haze: '#c6d2de', seed: 2, na: 720, nr: 80 }));
  const near = (x, z) => TREES.some(([a, b]) => Math.hypot(x - a, z - b) < 2.2) || Math.hypot(x, z) < 2.4 || (Math.abs(x - FLD[0]) < FLD[2] / 2 + 1.2 && Math.abs(z - FLD[1]) < FLD[3] / 2 + 1.2);
  const items = []; meadow.trees.forEach((t) => { t.g.visible = false; if (!near(t.x, t.z)) items.push({ x: t.x, z: t.z, y: gy(t.x, t.z), s: t.kind === 'pine' ? t.s * 0.92 : t.s * 0.95, kind: t.kind }); });
  meadow.bushes.forEach((b) => { b.g.visible = false; if (!near(b.x, b.z)) items.push({ x: b.x, z: b.z, y: gy(b.x, b.z), s: b.s * 1.15, kind: 'bush' }); });
  G.add(forest(THREE, items));
  const far = []; for (let i = 0; i < 1400; i++) { const x = (H(i, 140) - 0.5) * 210, z = -16 - H(i, 141) ** 0.8 * 100; if (Math.hypot(x, z) < 15 || Math.abs(x - (2.6 + Math.sin(z * 0.18) * 1.6)) < 2.5) continue;
    far.push({ x, z, y: gy(x, z) - 0.1, s: 1.6 + H(i, 142) * 1.6, kind: H(i, 143) > 0.45 ? 'pine' : 'oak' }); }
  G.add(forest(THREE, far, { shadow: false, seed: 3 }));
  const det = groundDetailTex(THREE); det.repeat.set(90, 90); const gm = meadow.ground.material; gm.map = det; gm.needsUpdate = true;
  const s = meadow.sun; s.intensity = 2.5; s.position.set(7, 11, 9); s.shadow.mapSize.set(4096, 4096); s.shadow.radius = 4;
  Object.assign(s.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 60 }); s.target.position.set(1, 0, -1); s.shadow.camera.updateProjectionMatrix();
  G.traverse((o) => { if (o.isHemisphereLight) fx.hemiM = o; });
  const pts = []; const spots = [[0, 0, 7, 11000], [-3.5, -3, 5, 5000], [3, 6, 5, 4000]];
  for (const [cx, cz, R, n] of spots) for (let i = 0; i < n; i++) { const r = Math.sqrt(H(i, cx * 3 + 1)) * R, a = H(i, cz * 5 + 2) * 6.283, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
    if (Math.hypot(x, z) < 0.55 || Math.hypot(x - LV[0], z - LV[1]) < 0.35 || (Math.abs(x - FLD[0]) < FLD[2] / 2 + 0.2 && Math.abs(z - FLD[1]) < FLD[3] / 2 + 0.2)) continue; pts.push([x, gy(x, z), z]); }
  fx.grass = grassClumps(THREE, meadow.u, pts, { h: 0.26 }); fx.grassPts = pts; G.add(fx.grass);
  // puddles with ripple rings around the hero
  fx.puddles = []; for (const [x, z, r] of [[1.6, 1.1, 0.42], [-1.2, 1.5, 0.55], [2.3, -1.4, 0.35], [-0.6, -1.9, 0.4]]) {
    const pg = new THREE.CircleGeometry(r, 40); const pp = pg.attributes.position; for (let i = 1; i < pp.count; i++) { const a = Math.atan2(pp.getY(i), pp.getX(i)); const k = 1 + 0.12 * Math.sin(a * 3 + x) + 0.08 * Math.sin(a * 5 + z); pp.setX(i, pp.getX(i) * k); pp.setY(i, pp.getY(i) * k * 0.8); }
    const pu = new THREE.Mesh(pg.rotateX(-Math.PI / 2), new THREE.MeshPhongMaterial({ color: '#8fb4d6', shininess: 120, specular: '#ffffff', transparent: true, opacity: 0.85 })); pu.position.set(x, gy(x, z) + 0.02, z); pu.receiveShadow = true; G.add(pu); fx.puddles.push({ x, z, r }); }
}

// ---------- M: hero oaks that get stripped (bare branch skeleton + separate leaf clusters) ----------
function buildHeroTrees() {
  const G = sets.M; fx.trees = []; const bark = new THREE.MeshLambertMaterial({ color: '#5b4331' }), leafM = new THREE.MeshLambertMaterial({ vertexColors: true });
  const cl = new THREE.IcosahedronGeometry(1, 2); { const p = cl.attributes.position, col = []; for (let i = 0; i < p.count; i++) { V1.fromBufferAttribute(p, i); const n = 1 + (H(Math.round(V1.x * 9), Math.round(V1.y * 9 + V1.z * 5)) - 0.5) * 0.3; V1.multiplyScalar(n); p.setXYZ(i, V1.x, V1.y, V1.z);
    const k = (V1.y + 1) / 2; const cc = new THREE.Color('#1d4a1a').lerp(new THREE.Color('#78b448'), k * 0.9 + H(i, 3) * 0.15); col.push(cc.r, cc.g, cc.b); } cl.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); cl.computeVertexNormals(); }
  TREES.forEach(([x, z], ti) => { const g = new THREE.Group(); g.position.set(x, gy(x, z) - 0.05, z); g.rotation.y = H(ti, 5) * 6.28; G.add(g); const s = 1.05 + H(ti, 2) * 0.3; g.scale.setScalar(s);
    const limbs = []; const limb = (a, b, r0, r1) => { const d = V2.subVectors(b, a); const geo = new THREE.CylinderGeometry(r1, r0, d.length(), 9, 1, true).translate(0, d.length() / 2, 0);
      geo.applyQuaternion(QQ.setFromUnitVectors(V3(0, 1, 0), d.clone().normalize())); geo.translate(a.x, a.y, a.z); limbs.push(geo); };
    const top = V3(0.05, 1.5, 0); limb(V3(0, 0, 0), top, 0.17, 0.09); const tips = [];
    for (let b = 0; b < 7; b++) { const a = b / 7 * 6.28 + H(b, ti) * 0.5, up = 0.5 + H(b, ti + 3) * 0.5, Ln = 0.75 + H(b, ti + 5) * 0.4; const st = V3(0.04, 1.0 + H(b, ti + 7) * 0.45, 0);
      const e = st.clone().add(V3(Math.cos(a) * Ln, up * Ln, Math.sin(a) * Ln)); limb(st, e, 0.07, 0.03); tips.push(e);
      const e2 = e.clone().add(V3(Math.cos(a + 0.7) * 0.35, 0.3, Math.sin(a + 0.7) * 0.35)); limb(e, e2, 0.03, 0.012); const e3 = e.clone().add(V3(Math.cos(a - 0.8) * 0.3, 0.35, Math.sin(a - 0.8) * 0.3)); limb(e, e3, 0.03, 0.012); }
    const trunk = new THREE.Mesh(mergeGeometries(limbs), bark); trunk.castShadow = true; g.add(trunk);
    const clusters = []; for (let k = 0; k < 24; k++) { const tp = tips[k % tips.length]; const r = 0.3 + H(k, ti + 9) * 0.22; const m = new THREE.Mesh(cl, leafM);
      m.position.copy(tp).add(V3((H(k, ti + 11) - 0.5) * 0.6, (H(k, ti + 13) - 0.2) * 0.45, (H(k, ti + 15) - 0.5) * 0.6)); m.position.y = Math.max(m.position.y, 1.35); m.scale.setScalar(r); m.castShadow = true; m.userData = { p0: m.position.clone(), r, d: H(k, ti + 17) };
      g.add(m); clusters.push(m); }
    fx.trees.push({ g, clusters, x, z, s }); });
  // leaf burst particles (instanced quads)
  const lg = new THREE.PlaneGeometry(0.09, 0.06); const lm = new THREE.MeshLambertMaterial({ color: '#5e9e38', side: THREE.DoubleSide });
  fx.leaves = new THREE.InstancedMesh(lg, lm, 900); fx.leaves.frustumCulled = false; G.add(fx.leaves);
  const cc = new THREE.Color(); for (let i = 0; i < 900; i++) fx.leaves.setColorAt(i, cc.set(['#4f8f2f', '#6aa23e', '#3d7a24', '#8cbf4a', '#a7a83a'][i % 5]));
}
function updateHeroTrees(t) {
  const k0 = BT.strip - 0.1; // crowns blast off on "stripped"
  fx.trees.forEach((tr, ti) => tr.clusters.forEach((m, k) => { const u = m.userData; const st = lerp(k0, BT.strip + 1.2, u.d) + ti * 0.06; const a = t - st;
    if (t < BT.off) { m.visible = true; m.position.copy(u.p0); m.scale.setScalar(u.r); return; }
    if (a < 0) { m.visible = true; m.position.copy(u.p0); m.scale.setScalar(u.r * (1 - 0.15 * sm(BT.off, BT.strip, t))); m.position.y += Math.sin(t * 40 + k) * 0.01; return; }
    const f = Math.min(1, a / 0.7); m.visible = f < 1; m.scale.setScalar(u.r * (1 - f) * 0.85); m.position.set(u.p0.x * (1 + f * 0.3), u.p0.y - f * f * 1.4, u.p0.z * (1 + f * 0.3)); }));
  // leaf storm: leaves torn off the crowns, spinning down and away
  const im = fx.leaves; const on = t > BT.off + 0.4 && t < BT.on + 1.2;
  for (let i = 0; i < im.count; i++) { const tr = fx.trees[i % fx.trees.length]; const per = 1.6 + H(i, 3) * 1.2; const ph = (t + H(i, 1) * per) / per; const cyc = Math.floor(ph), a = ph - cyc;
    const dens = sm(BT.off, BT.strip, t) * (1 - sm(BT.strip + 1.2, BT.on, t)) * 0.85 + 0.15 * sm(BT.off, BT.fast, t);
    if (!on || H(i, cyc + 7) > dens) { M4.makeScale(0, 0, 0); im.setMatrixAt(i, M4); continue; }
    const ang = H(i, cyc + 2) * 6.28, r0 = 0.3 + H(i, cyc + 4) * 0.9; const x0 = Math.cos(ang) * r0, z0 = Math.sin(ang) * r0, y0 = 1.4 + H(i, cyc + 5) * 1.2;
    const drift = a * (1.2 + H(i, 9) * 1.5); V1.set(x0 * (1 + a), y0 - a * a * 3.2 + Math.sin(a * 9 + i) * 0.08, z0 * (1 + a)).multiplyScalar(tr.s);
    V1.applyAxisAngle(V2.set(0, 1, 0), tr.g.rotation.y); V1.add(tr.g.position); V1.x += drift * 0.6; V1.z += drift * 0.3; if (V1.y < gy(V1.x, V1.z) + 0.02) V1.y = gy(V1.x, V1.z) + 0.02;
    EE.set(t * 7 + i, t * 5 + i * 0.3, t * 3); QQ.setFromEuler(EE); M4.compose(V1, QQ, SV.setScalar(1)); im.setMatrixAt(i, M4); }
  im.instanceMatrix.needsUpdate = true;
}

// ---------- M: wheat field that gets flattened ----------
function buildField() {
  const G = sets.M; const [cx, cz, sx, sz] = FLD;
  const soil = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#7a5634'; x.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? '#6a4628' : '#8a6440'; x.fillRect(0, i * 16, w, 9); } for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(40,25,10,${0.15 + H(i, 1) * 0.2})`; x.fillRect(H(i, 2) * w, H(i, 3) * h, 3, 2); } }, [3, 3]);
  const pg = new THREE.PlaneGeometry(sx + 0.6, sz + 0.6, 30, 30).rotateX(-Math.PI / 2); const pp = pg.attributes.position; for (let i = 0; i < pp.count; i++) pp.setY(i, gy(cx + pp.getX(i), cz + pp.getZ(i)) + 0.025); pg.computeVertexNormals();
  const ground = new THREE.Mesh(pg, toon(THREE, '#ffffff', { map: soil })); ground.position.set(cx, 0, cz); ground.receiveShadow = true; G.add(ground);
  // stalk: thin stem + seed head + two blades, pivot at the base
  const parts = []; const stem = new THREE.CylinderGeometry(0.008, 0.012, 0.85, 5).translate(0, 0.425, 0); parts.push(paintG(stem, '#a8b04a'));
  const ear = new THREE.CapsuleGeometry(0.022, 0.11, 3, 8).translate(0, 0.92, 0); parts.push(paintG(ear, '#e8c25a'));
  for (const s of [-1, 1]) { const b = new THREE.PlaneGeometry(0.025, 0.32, 1, 3).translate(0, 0.16, 0); const bp = b.attributes.position; for (let i = 0; i < bp.count; i++) bp.setZ(i, (bp.getY(i) / 0.32) ** 2 * 0.12 * s); b.rotateY(s * 0.7); b.translate(0, 0.25 + s * 0.05, 0); parts.push(paintG(b, '#8ea83a')); }
  const geo = mergeGeometries(parts.map((g) => g.toNonIndexed())); geo.computeVertexNormals();
  const n = 2600; fx.wheat = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), n); fx.wheat.castShadow = true; fx.wheat.receiveShadow = true; fx.wheat.frustumCulled = false;
  fx.wheatP = []; for (let i = 0; i < n; i++) { const row = i % 26, x = cx - sx / 2 + (Math.floor(i / 26) + H(i, 1) * 0.6) * sx / (n / 26), z = cz - sz / 2 + (row + 0.3 + H(i, 2) * 0.4) * sz / 26; fx.wheatP.push([x, gy(x, z) + 0.02, z, 0.85 + H(i, 3) * 0.35, H(i, 4) * 6.28]); }
  G.add(fx.wheat);
}
function paintG(g, col) { const n = g.attributes.position.count, c = new THREE.Color(col), a = []; for (let i = 0; i < n; i++) { const k = 0.82 + 0.3 * (g.attributes.position.getY(i)); a.push(c.r * k, c.g * k, c.b * k); } g.setAttribute('color', new THREE.Float32BufferAttribute(a, 3)); if (g.index) return g; return g; }
function updateField(t) { const im = fx.wheat; const [cx, , sx] = FLD;
  for (let i = 0; i < im.count; i++) { const [x, y, z, s, yaw] = fx.wheatP[i]; const front = BT.flat - 1.2 + (x - (cx - sx / 2)) / sx * 1.4; // flattening wave sweeps across the field
    let bend = 0.06 * Math.sin(t * 2.1 + x * 0.9 + z * 0.4) + 0.05 * sm(BT.off, BT.fast, t) * Math.sin(t * 13 + i);
    if (t > BT.off) bend += lerp(0, 0.35, sm(BT.off, BT.fast + 1, t)) + 1.15 * sm(front, front + 0.35, t) * (1 + 0.15 * H(i, 9));
    if (t > BT.on) bend = lerp(bend, 1.45, 1); // stays flat after the storm
    EE.set(0, yaw, 0); QQ.setFromEuler(EE); const qb = new THREE.Quaternion().setFromAxisAngle(V2.set(0.3, 0, 1).normalize(), -Math.min(1.5, bend)); QQ.premultiply(qb);
    M4.compose(V1.set(x, y, z), QQ, SV.set(s, s, s)); im.setMatrixAt(i, M4); }
  im.instanceMatrix.needsUpdate = true; }

// ---------- M: the AIR switch (big knife lever on a post) ----------
function buildLever() {
  const G = sets.M; const g = new THREE.Group(); const y0 = gy(...LV); g.position.set(LV[0], y0, LV[1]); g.rotation.y = 0; G.add(g); lever.g = g;
  const metal = toon(THREE, '#5c6470'), yel = toon(THREE, '#ffc21a'), dark = toon(THREE, '#2a2d33');
  const post = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.8, 0.09).translate(0, 0.4, 0), metal); post.castShadow = true; outline(THREE, post, 0.012); g.add(post);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.2, 0.06, 20).translate(0, 0.03, 0), dark); outline(THREE, base, 0.012); g.add(base);
  const face = canvasTex(256, 320, (x, w, h) => { x.fillStyle = '#ffc21a'; x.fillRect(0, 0, w, h); for (let i = -4; i < 12; i++) { x.fillStyle = '#1b1b1f'; x.beginPath(); x.moveTo(i * 40, h); x.lineTo(i * 40 + 20, h); x.lineTo(i * 40 + 80, h - 60); x.lineTo(i * 40 + 60, h - 60); x.fill(); }
    x.fillStyle = '#f4f4f0'; x.fillRect(18, 16, w - 36, 190); x.strokeStyle = '#1b1b1f'; x.lineWidth = 8; x.strokeRect(18, 16, w - 36, 190);
    x.fillStyle = '#1b1b1f'; x.font = '900 92px Montserrat, Arial Black, sans-serif'; x.textAlign = 'center'; x.fillText('AIR', w / 2, 112);
    x.font = '900 40px Montserrat, Arial Black, sans-serif'; x.fillStyle = '#1aa84a'; x.fillText('ON', w * 0.3, 180); x.fillStyle = '#e8343c'; x.fillText('OFF', w * 0.7, 180); });
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.5, 0.2), [yel, yel, yel, yel, toon(THREE, '#ffffff', { map: face }), yel]); box.position.y = 1.02; box.castShadow = true; outline(THREE, box, 0.012); g.add(box);
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), metal); b.position.set(sx * 0.16, 1.02 + sy * 0.21, 0.102); g.add(b); }
  // lever: pivot on the hero's side (-x face), arm swings in the x-y plane; up = ON, down = OFF
  const piv = new THREE.Group(); piv.position.set(-0.21, 1.02, 0); g.add(piv); lever.piv = piv;
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.12, 16).rotateX(Math.PI / 2), metal); outline(THREE, hub, 0.01); piv.add(hub);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.4, 10).translate(0, 0.2, 0), toon(THREE, '#c8ccd2')); outline(THREE, arm, 0.01); piv.add(arm);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.055, 20, 14), toon(THREE, '#e8343c')); knob.position.y = 0.42; outline(THREE, knob, 0.012); piv.add(knob); lever.knob = knob;
  lever.lamp = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), new THREE.MeshBasicMaterial({ color: '#3cff6a' })); lever.lamp.position.set(0.12, 1.3, 0); outline(THREE, lever.lamp, 0.01); g.add(lever.lamp);
  lever.glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(255,255,255,0.35)'], [1, 'rgba(255,255,255,0)']]), color: '#3cff6a', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); lever.glow.scale.setScalar(0.35); lever.glow.position.copy(lever.lamp.position); g.add(lever.glow);
}
const leverA = (t) => { const on = 1.15, off = -1.05; if (t < BT.off - 0.25) return on; if (t < BT.on - 0.3) return lerp(on, off, sm(BT.off - 0.25, BT.off + 0.05, t)); return lerp(off, on, sm(BT.on - 0.3, BT.on, t)); };
function updateLever(t) { lever.piv.rotation.z = leverA(t); const isOn = t < BT.off || t >= BT.on; const c = isOn ? '#3cff6a' : '#ff3040'; lever.lamp.material.color.set(c); lever.glow.material.color.set(c);
  lever.glow.material.opacity = isOn ? 0.8 : 0.6 + 0.4 * Math.sin(t * 18); }
const knobW = (t) => { const a = leverA(t); return V3(LV[0] - 0.21 - Math.sin(a) * 0.42, gy(...LV) + 1.02 + Math.cos(a) * 0.42, LV[1]); };

// ---------- M: umbrella (red/white panels, holes punched through over time, tossed away) ----------
const HOLES = Array.from({ length: 95 }, (_, i) => ({ u: H(i, 41), v: 0.12 + H(i, 42) * 0.8, r: 3 + H(i, 43) * 9, rip: H(i, 44) > 0.75 }));
function buildUmbrella() {
  const G = sets.M; const g = new THREE.Group(); G.add(g); umb.g = g; const R = 0.82, th = 0.92;
  const geo = new THREE.SphereGeometry(R, 64, 14, 0, Math.PI * 2, 0, th).translate(0, -R, 0); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const phi = Math.atan2(z, x), k = (y + R) / (R - R * Math.cos(th)); // 0 apex .. 1 rim
    const sag = (0.5 - 0.5 * Math.cos(phi * 8)) * k; p.setXYZ(i, x * (1 - 0.025 * sag), y + 0.03 * sag * k, z * (1 - 0.025 * sag)); }
  geo.computeVertexNormals();
  const tex = canvasTex(512, 128, (x, w, h) => { for (let k = 0; k < 8; k++) { x.fillStyle = k % 2 ? '#f6f1e6' : '#e8343c'; x.fillRect(k * w / 8, 0, w / 8 + 1, h); } x.fillStyle = 'rgba(0,0,0,0.08)'; x.fillRect(0, h * 0.9, w, h * 0.1); });
  umb.ac = document.createElement('canvas'); umb.ac.width = 512; umb.ac.height = 256; umb.alpha = new THREE.CanvasTexture(umb.ac); umb.nh = -1; drawHoles(0, 0);
  const mat = toon(THREE, '#ffffff', { map: tex, alphaMap: umb.alpha, alphaTest: 0.5, side: THREE.DoubleSide }); umb.can = new THREE.Mesh(geo, mat); umb.can.castShadow = true; g.add(umb.can);
  const ink = new THREE.MeshBasicMaterial({ color: '#141414' }); const rimY = -R + R * Math.cos(th) * 1, rr = R * Math.sin(th);
  const rim = []; for (let i = 0; i <= 96; i++) { const a = i / 96 * Math.PI * 2, sag = 0.5 - 0.5 * Math.cos(a * 8); rim.push(V3(Math.cos(a) * rr * (1 - 0.025 * sag), rimY + 0.03 * sag, Math.sin(a) * rr * (1 - 0.025 * sag))); }
  umb.rim = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim, true), 192, 0.008, 6, true), ink); g.add(umb.rim);
  umb.ribs = []; for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2; const pts = []; for (let j = 0; j <= 10; j++) { const tt = j / 10 * th; pts.push(V3(Math.sin(tt) * R * Math.cos(a) * 0.985, -R + Math.cos(tt) * R - 0.006, Math.sin(tt) * R * Math.sin(a) * 0.985)); }
    const rb = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.009, 6), toon(THREE, '#3a3d44')); g.add(rb); umb.ribs.push(rb);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), toon(THREE, '#202226')); tip.position.copy(pts[10]); g.add(tip); }
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.03, 0.12, 10).translate(0, 0.05, 0), toon(THREE, '#202226')); outline(THREE, top, 0.01); g.add(top);
  umb.shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 1, 10).translate(0, -0.5, 0), toon(THREE, '#2e3036')); outline(THREE, umb.shaft, 0.008); g.add(umb.shaft);
  umb.handle = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.02, 10, 20, Math.PI), toon(THREE, '#7a3b1c')); outline(THREE, umb.handle, 0.01); g.add(umb.handle);
}
function drawHoles(n, rag) { if (n === umb.nh && !rag) return; umb.nh = n; const x = umb.ac.getContext('2d'), w = 512, h = 256; x.fillStyle = '#fff'; x.fillRect(0, 0, w, h); x.fillStyle = '#000';
  for (let i = 0; i < n; i++) { const o = HOLES[i]; x.beginPath(); if (o.rip) { x.moveTo(o.u * w, o.v * h); for (let k = 0; k < 7; k++) { const a = k / 7 * 6.28; x.lineTo(o.u * w + Math.cos(a) * o.r * (k % 2 ? 0.5 : 2.2), o.v * h + Math.sin(a) * o.r * (k % 2 ? 0.5 : 1.4)); } } else x.ellipse(o.u * w, o.v * h, o.r, o.r * 0.7, 0, 0, 7); x.fill();
    if (o.u * w < o.r * 2.2) { x.beginPath(); x.ellipse(o.u * w + w, o.v * h, o.r, o.r * 0.7, 0, 0, 7); x.fill(); } }
  if (rag > 0) for (let k = 0; k < 40; k++) { const u = k / 40 * w, d = (0.15 + H(k, 9) * 0.5) * rag * h; x.beginPath(); x.moveTo(u, h); x.lineTo(u + w / 80, h - d); x.lineTo(u + w / 40, h); x.fill(); }
  umb.alpha.needsUpdate = true; }
function updateUmbrella(t) { const g = umb.g; const held = t < BT.toss; g.visible = t < BT.toss + 1.6;
  if (!g.visible) return; const n = Math.floor(sm(BT.punch - 0.4, BT.toss - 0.1, t) * HOLES.length * 0.8 + sm(BT.fast, BT.punch - 0.4, t) * 12); drawHoles(n, sm(BT.punch + 1.2, BT.toss, t));
  if (held) { const hand = handW(hero, 'R'); const head = hero.g.localToWorld(V3(0.05, 1.0, 0)); const apex = hand.clone().add(V3(0, 0.92, 0)).lerp(V3(head.x, hand.y + 0.92, head.z), 0.55); apex.y += Math.sin(t * 2) * 0.01; if (t > BT.fast) apex.add(V2.set(Math.sin(t * 37) * 0.025, Math.sin(t * 29) * 0.02, Math.cos(t * 31) * 0.025));
    g.position.copy(apex); const d = V2.subVectors(hand, apex); const L2 = d.length(); g.quaternion.setFromUnitVectors(V3(0, -1, 0), d.normalize()); umb.shaft.scale.y = L2; umb.handle.position.set(0.06, -L2, 0); umb.handle.rotation.set(0, 0, Math.PI);
    umb.can.scale.setScalar(1); umb.ribs.forEach((r) => (r.rotation.y = 0)); }
  else { const a = t - BT.toss; const p0 = umb.p0 ?? (umb.p0 = g.position.clone()); g.position.set(p0.x - a * 2.2, p0.y + a * 3.2 - a * a * 2.5, p0.z - a * 1.6); g.rotation.set(a * 3.1, a * 4.2, a * 2.3); }
}

// ---------- hero ----------
function buildHero() { hero = wrap(SM({ detail: true, seed: 1 }), sets.M); }
const BASE = () => ({ ...POSE.stand, f: 1, y: 0.9, face: 'smile', look: [0, 0], yaw: 0, wind: [-0.45, -1, 0.35], flutter: 0.35, sag: 0.5 });
const UMB_R = [1.15, 1.5];                         // right hand holds the umbrella at chest height
function heroState(t) { const b = BASE(); let x = 0, z = 0, psi = Math.PI / 2, y = 0.9; const br = Math.sin(t * 2.3) * 0.012;
  if (t < 11.6) { // under the umbrella: palm out to catch the soft drops, foot tap, smiling at the camera
    Object.assign(b, { aR: UMB_R, aL: [1.35 + Math.sin(t * 1.7) * 0.08, -0.2], face: 'smile', yaw: -0.85, look: [0.1, 0.15], lR: [-0.1 + 0.08 * Math.max(0, Math.sin(t * 6)), 0.06 + 0.15 * Math.max(0, Math.sin(t * 6))] }); y += br; }
  else if (t < 14.4) { // step to the lever, mischievous grin, grab, pull it down
    x = 0.32 * sm(11.7, 12.3, t); const k = (t - 11.6); b.lL = [0.1 + 0.15 * Math.sin(Math.min(1, k / 0.7) * Math.PI), 0.1]; b.lR = [-0.1, 0.06];
    const kn = knobW(t), sh = hero.g.localToWorld(V3(0, 0.56, -0.09)); const reach = sm(12.2, 12.6, t); const ia = ik((kn.x - sh.x) / 1, kn.y - sh.y, -1);
    b.aL = [lerp(0.2, ia[0], reach), lerp(0.25, ia[1], reach)]; b.aR = UMB_R; b.lean = 0.08 * reach - 0.06 * sm(BT.off - 0.2, BT.off + 0.1, t);
    b.face = t < 12.3 ? 'smile' : t < BT.off + 0.25 ? 'grin' : 'o'; b.yaw = t < 12.3 ? -0.9 : t < BT.off ? -0.55 : -0.4; b.look = t < BT.off + 0.25 ? [0.2, 0.1] : [0, 0.6]; y += br; }
  else if (t < BT.toss) { // bullet rain: flinching under the umbrella, staring up at it
    x = 0.32; const fl = Math.max(0, Math.sin(t * 23)) ** 6 * 0.04; b.aR = UMB_R; b.aL = t < BT.punch ? [2.2 + Math.sin(t * 9) * 0.2, 1.2] : [2.6, 1.9];
    b.face = t < 15.0 ? 'o' : 'scream'; b.yaw = t < 15.0 ? -0.6 : -0.75; b.look = [0, 0.75]; b.lean = 0.12 * sm(BT.punch, BT.punch + 0.5, t) + fl; b.sweat = t > 15; b.lL = [0.2, 0.25]; b.lR = [-0.2, 0.3]; y = 0.88 - 0.05 * sm(BT.punch, BT.punch + 0.5, t); }
  else if (t < 31) { // pelted: hopping dance with both hands shielding his head
    x = 0.1 + Math.sin(t * 1.3) * 0.12; z = Math.sin(t * 0.9) * 0.1; const hop = Math.abs(Math.sin(t * 7.5)), side = Math.sin(t * 7.5) > 0;
    const shield = sm(BT.toss, BT.toss + 0.3, t); const clamp = sm(BT.head - 0.2, BT.head + 0.1, t);
    b.aL = [lerp(0.2, 2.75, shield), lerp(0.25, 2.0 + 0.25 * clamp, shield)]; b.aR = [lerp(0.2, 2.65, shield), lerp(0.2, 2.1 + 0.25 * clamp, shield)];
    b.lL = side ? [0.9 * hop, 1.4 * hop] : [0.1, 0.06]; b.lR = side ? [-0.1, 0.06] : [0.9 * hop, 1.4 * hop]; y = 0.88 + hop * 0.1 * (1 - clamp * 0.7) - 0.18 * clamp; b.lean = 0.1 + 0.25 * clamp;
    if (clamp > 0.5) { b.lL = [0.9, 1.6]; b.lR = [0.75, 1.5]; }
    b.face = ['scream', 'worry', 'scream', 'disgust'][Math.floor(t * 2.6) % 4]; b.yaw = -0.6 + Math.sin(t * 3) * 0.3; b.look = [Math.sin(t * 5) * 0.4, 0.4]; b.sweat = true; psi = Math.PI / 2 + Math.sin(t * 2.2) * 0.5; }
  else if (t < 43.3) { // battered on his knees by the lever, reaching up to push it back on
    x = 0.32; b.lean = 0.35; b.lL = [1.55, 2.6]; b.lR = [1.45, 2.5]; y = 0.48; const kn = knobW(t), sh = hero.g.localToWorld(V3(0, 0.56, -0.09)); const ia = ik(kn.x - sh.x, kn.y - sh.y, -1);
    const reach = sm(41.4, 42.0, t) * (1 - sm(42.75, 43.1, t)); b.aL = [lerp(0.6, ia[0], reach), lerp(0.3, ia[1], reach)]; b.aR = [0.5 + Math.sin(t * 4) * 0.05, 0.4];
    b.face = t < 42.2 ? 'worry' : t < BT.on + 0.3 ? 'grin' : 'smile'; b.yaw = -0.5; b.look = t < 42.6 ? [0.3, 0.5] : [-0.2, 0.6]; b.sweat = t < BT.on; }
  else { // relief: flops onto his back in the grass, arms wide, deep breaths
    const k = sm(43.3, 43.75, t); x = 0.32 - 0.5 * k; b.rot = Math.PI / 2 * k; y = lerp(0.48, 0.17, k); const br2 = Math.sin(t * 2.4);
    b.aL = [lerp(0.6, 2.3, k), 0.3]; b.aR = [lerp(0.5, 1.0, k), 0.3]; b.lL = [lerp(1.55, 0.35, k), lerp(2.6, 0.1, k)]; b.lR = [lerp(1.45, -0.2, k), lerp(2.5, 0.05, k)]; b.lean = lerp(0.35, -0.05 * br2, k);
    b.face = 'smile'; b.yaw = -1.2 * k; b.look = [0, 0.6]; b.blink = t > 44.2 && t < 45.0 ? 1 : undefined; b.wind = [-1, 0.3, 0]; b.flutter = 0.15; }
  return { b, x, z, y, psi }; }
function updateHero(t) { const s = smooth((tt) => heroState(Math.max(0, tt)), t, (a, c) => a.b.face === c.b.face || true);
  const raw = heroState(t); s.b.face = raw.b.face; s.b.sweat = raw.b.sweat; s.b.blink = raw.b.blink;
  place(hero, s.x, gy(s.x, s.z), s.z, s.psi); hero.pose({ ...s.b, y: s.y }, t); hero.w.updateMatrixWorld(true); }

// ---------- M: storm cloud deck for the 2 km dive ----------
function buildCloudDeck() { const G = sets.M; fx.deck = new THREE.Group(); G.add(fx.deck); const tex = puffTex('#d9dde4', '#9aa3b2', '#5d6677', '#2a2e38');
  for (let i = 0; i < 90; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, fog: false })); s.position.set((H(i, 1) - 0.5) * 140, 72 + H(i, 2) * 16, -10 + (H(i, 3) - 0.6) * 120); s.scale.setScalar(18 + H(i, 4) * 22); s.material.rotation = (H(i, 5) - 0.5) * 0.4; fx.deck.add(s); }
  fx.diveDrop = makeDrop(0.16); G.add(fx.diveDrop.mesh); }

// ---------- glassy drop with shape morph: tear (pointed top) / sphere / bun (flat underside) ----------
function makeDrop(r, glint = true) {
  const geo = new THREE.SphereGeometry(r, 64, 40); const base = geo.attributes.position.array.slice();
  const mat = new THREE.MeshPhysicalMaterial({ color: '#d4f1ff', emissive: '#3a7ab0', emissiveIntensity: 0.22, roughness: 0.04, metalness: 0, transmission: 0.92, thickness: r * 1.6, ior: 1.33, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.4, attenuationColor: new THREE.Color('#8fd0ff'), attenuationDistance: r * 3 });
  const mesh = new THREE.Mesh(geo, mat); mesh.castShadow = false; outline(THREE, mesh, r * 0.035);
  if (glint) { const gm = new THREE.MeshBasicMaterial({ color: '#ffffff' }); const g1 = new THREE.Mesh(new THREE.SphereGeometry(r * 0.16, 14, 10), gm); g1.scale.set(1, 0.6, 0.4); g1.position.set(-r * 0.42, r * 0.5, r * 0.62); mesh.add(g1);
    const g2 = new THREE.Mesh(new THREE.SphereGeometry(r * 0.07, 10, 8), gm); g2.position.set(-r * 0.15, r * 0.72, r * 0.62); mesh.add(g2); }
  const shape = (tear = 0, bun = 0) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { let x = base[i * 3] / r, y = base[i * 3 + 1] / r, z = base[i * 3 + 2] / r;
      if (tear > 0) { const u = Math.max(0, y); const s = 1 - tear * Math.pow(u, 1.6) * 0.97; x *= s; z *= s; y = y + tear * u * u * 0.9; }
      if (bun > 0) { const w = 1 + 0.1 * bun; x *= w; z *= w; if (y < 0) { const rr = Math.min(1, Math.hypot(x, z) / w); y = y * (1 - 0.42 * bun) + bun * 0.08 * (1 - rr * rr); } else y *= 1 - 0.04 * bun; }
      p.setXYZ(i, x * r, y * r, z * r); }
    p.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere(); };
  shape(0, 1); return { mesh, shape }; }

// ---------- L: macro leaf, storm bokeh backdrop, frozen rain (hook + loop ending) ----------
const LTH = Math.PI / 2 - 0.15, LD = V3(0.12, 1.0, 0.22); // leaf yaw, drop rest position (set-local)
function leafUV(X, Z) { const px = X * Math.cos(LTH) - Z * Math.sin(LTH), py = -(X * Math.sin(LTH) + Z * Math.cos(LTH)); return [px / 4.2 + 0.5, (py + 3.2) / 6.5]; }
function buildLeaf() {
  const G = sets.L; const lt = lights(G, '#fff2dc', 2.2, '#e4f0ff', '#4a7a2a', 1.3, [3, 6, 5]); lt.d.castShadow = true; lt.d.shadow.mapSize.set(2048, 2048); Object.assign(lt.d.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 20 });
  const lc = document.createElement('canvas'); lc.width = 512; lc.height = 1024; const x = lc.getContext('2d');
  const gr = x.createLinearGradient(0, 0, 512, 0); gr.addColorStop(0, '#3a9426'); gr.addColorStop(0.5, '#73cf3c'); gr.addColorStop(1, '#3a9426'); x.fillStyle = gr; x.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 200; i++) { const r = 10 + H(i, 3) * 40; const g2 = x.createRadialGradient(H(i, 1) * 512, H(i, 2) * 1024, 0, H(i, 1) * 512, H(i, 2) * 1024, r); g2.addColorStop(0, `rgba(${H(i, 4) > 0.5 ? '200,255,140' : '20,80,10'},0.08)`); g2.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g2; x.fillRect(0, 0, 512, 1024); }
  x.strokeStyle = 'rgba(210,255,160,0.75)'; x.lineWidth = 9; x.beginPath(); x.moveTo(256, 1024); x.lineTo(256, 0); x.stroke();
  for (let i = 0; i < 12; i++) { const y = 980 - i * 80; for (const s of [-1, 1]) { x.lineWidth = 4; x.strokeStyle = 'rgba(200,255,150,0.45)'; x.beginPath(); x.moveTo(256, y); x.quadraticCurveTo(256 + s * 120, y - 60, 256 + s * 250, y - 150); x.stroke(); } }
  for (let i = 0; i < 26; i++) { const cx = H(i, 61) * 512, cy = H(i, 62) * 1024, r = 6 + H(i, 63) * 14; x.fillStyle = 'rgba(220,245,255,0.55)'; x.beginPath(); x.ellipse(cx, cy, r, r * 0.8, 0, 0, 7); x.fill(); x.fillStyle = 'rgba(255,255,255,0.9)'; x.beginPath(); x.arc(cx - r * 0.3, cy - r * 0.3, r * 0.25, 0, 7); x.fill(); } // tiny beads of water
  const tex = new THREE.CanvasTexture(lc); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  Lo.ac = document.createElement('canvas'); Lo.ac.width = 256; Lo.ac.height = 512; Lo.alpha = new THREE.CanvasTexture(Lo.ac); leafHole(0);
  const shape = new THREE.Shape(); shape.moveTo(0, -3.2); const N = 40;
  for (let i = 1; i <= N; i++) { const u = i / N, a = u * Math.PI; const w = Math.sin(a) ** 0.8 * 2.0 * (1 + (i % 2) * 0.04); shape.lineTo(w, -3.2 + u * 6.5); }
  for (let i = N - 1; i >= 0; i--) { const u = i / N, a = u * Math.PI; const w = Math.sin(a) ** 0.8 * 2.0 * (1 + (i % 2) * 0.04); shape.lineTo(-w, -3.2 + u * 6.5); }
  const lg2 = new THREE.ShapeGeometry(shape, 8).toNonIndexed(); const p2 = lg2.attributes.position, uv2 = lg2.attributes.uv;
  for (let i = 0; i < p2.count; i++) { const px = p2.getX(i), py = p2.getY(i); p2.setZ(i, -px * px * 0.09 - Math.abs(py) * 0.02 + Math.sin(py * 1.3) * 0.05); uv2.setXY(i, px / 4.2 + 0.5, (py + 3.2) / 6.5); }
  lg2.rotateX(-Math.PI / 2); lg2.rotateY(LTH); lg2.computeVertexNormals();
  Lo.leaf = new THREE.Mesh(lg2, toon(THREE, '#ffffff', { map: tex, alphaMap: Lo.alpha, alphaTest: 0.5, side: THREE.DoubleSide })); Lo.leaf.receiveShadow = true; Lo.leaf.position.y = -0.02; G.add(Lo.leaf);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 4, 12), toon(THREE, '#4a9a2a')); stem.rotation.z = Math.PI / 2 - 0.3; stem.position.set(-4.6, -0.5, 0.4); outline(THREE, stem, 0.01); G.add(stem);
  // stormy-but-bright out-of-focus backdrop: grey-blue sky with a bright gap, rain haze, ridges, treeline, meadow, bokeh
  const bc = document.createElement('canvas'); bc.width = 2048; bc.height = 1024; const bx = bc.getContext('2d'); const HZ = 560;
  const sg = bx.createLinearGradient(0, 0, 0, HZ); sg.addColorStop(0, '#5a7398'); sg.addColorStop(0.55, '#a9bdd4'); sg.addColorStop(1, '#dfe7ee'); bx.fillStyle = sg; bx.fillRect(0, 0, 2048, HZ);
  const gap = bx.createRadialGradient(1500, 230, 0, 1500, 230, 460); gap.addColorStop(0, 'rgba(255,248,225,0.95)'); gap.addColorStop(0.25, 'rgba(255,240,205,0.45)'); gap.addColorStop(1, 'rgba(255,235,200,0)'); bx.fillStyle = gap; bx.fillRect(0, 0, 2048, HZ + 80);
  bx.filter = 'blur(14px)'; for (let i = 0; i < 12; i++) { const cx = H(i, 21) * 2048, cy = 60 + H(i, 22) * 280; for (let k = 0; k < 8; k++) { bx.fillStyle = `rgba(${150 + k * 6},${160 + k * 6},${178 + k * 5},${0.55 + H(k, i) * 0.3})`; bx.beginPath(); bx.ellipse(cx + (k - 3.5) * 55, cy - Math.sin(k / 7 * Math.PI) * 40, 80 + H(k, i + 5) * 50, 40 + H(k, i + 6) * 24, 0, 0, 7); bx.fill(); } }
  bx.filter = 'blur(2px)'; bx.strokeStyle = 'rgba(235,242,250,0.18)'; bx.lineWidth = 2; for (let i = 0; i < 900; i++) { const x0 = H(i, 71) * 2048, y0 = H(i, 72) * 1000; bx.beginPath(); bx.moveTo(x0, y0); bx.lineTo(x0 - 6, y0 + 40 + H(i, 73) * 40); bx.stroke(); }
  const ridge = (base, amp, fr, col, seed) => { bx.fillStyle = col; bx.beginPath(); bx.moveTo(0, HZ + 40); for (let x = 0; x <= 2048; x += 8) { const n = Math.abs(Math.sin(x * fr + seed)) * 0.6 + Math.abs(Math.sin(x * fr * 2.3 + seed * 3)) * 0.3 + H(Math.floor(x / 8), seed) * 0.05; bx.lineTo(x, base - n * amp); } bx.lineTo(2048, HZ + 40); bx.fill(); };
  bx.filter = 'blur(6px)'; ridge(HZ - 10, 240, 0.004, '#8ea2b8', 1.3); ridge(HZ + 10, 140, 0.007, '#7a9596', 4.1);
  bx.filter = 'blur(7px)'; for (let i = 0; i < 260; i++) { const x = H(i, 31) * 2100 - 20, y = HZ + 30 + H(i, 32) * 30, pine = H(i, 33) > 0.5, h = 70 + H(i, 34) * 80; bx.fillStyle = ['#3a6040', '#466e46', '#325838', '#52764a'][i % 4];
    bx.beginPath(); if (pine) { bx.moveTo(x - h * 0.25, y); bx.lineTo(x, y - h * 1.2); bx.lineTo(x + h * 0.25, y); } else bx.ellipse(x, y - h * 0.55, h * 0.45, h * 0.6, 0, 0, 7); bx.fill(); }
  const gg = bx.createLinearGradient(0, HZ + 40, 0, 1024); gg.addColorStop(0, '#62a046'); gg.addColorStop(1, '#3a7428'); bx.fillStyle = gg; bx.filter = 'blur(4px)'; bx.fillRect(0, HZ + 40, 2048, 1024);
  bx.filter = 'blur(12px)'; for (let i = 0; i < 70; i++) { bx.fillStyle = ['#ffe36a', '#ffffff', '#ff8ab0', '#fff0a0', '#c9a0ff'][i % 5]; bx.globalAlpha = 0.7; bx.beginPath(); bx.arc(H(i, 5) * 2048, HZ + 120 + H(i, 6) * 360, 8 + H(i, 7) * 16, 0, 7); bx.fill(); } bx.globalAlpha = 1;
  bx.filter = 'blur(9px)'; for (let i = 0; i < 260; i++) { bx.strokeStyle = ['#3f8a2a', '#5aaa38', '#2f7a22', '#7cbf48'][i % 4]; bx.lineWidth = 8 + H(i, 8) * 12; bx.beginPath(); const x0 = H(i, 9) * 2048; bx.moveTo(x0, 1024); bx.quadraticCurveTo(x0 + (H(i, 10) - 0.5) * 90, 880, x0 + (H(i, 11) - 0.5) * 200, 640 + H(i, 12) * 260); bx.stroke(); }
  bx.filter = 'none'; const btex = new THREE.CanvasTexture(bc); btex.colorSpace = THREE.SRGBColorSpace;
  const back = new THREE.Mesh(new THREE.PlaneGeometry(300, 150), new THREE.MeshBasicMaterial({ map: btex, fog: false })); back.position.set(0, 6.5, -70); G.add(back);
  const bk = glowTex([[0, 'rgba(255,255,255,0.85)'], [0.72, 'rgba(255,255,255,0.7)'], [0.8, 'rgba(255,255,255,0.95)'], [0.86, 'rgba(255,255,255,0)'], [1, 'rgba(255,255,255,0)']]);
  for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: bk, color: ['#e8f4ff', '#c8ff9a', '#ffffff', '#bfe0ff', '#fff2c8'][i % 5], transparent: true, opacity: 0.16 + H(i, 3) * 0.2, depthWrite: false, fog: false }));
    s.position.set(-40 + H(i, 1) * 80, -4 + H(i, 2) * 30, -30 - H(i, 4) * 20); s.scale.setScalar(2 + H(i, 5) * 6); G.add(s); }
  // the hero drop + frozen rain around it (bullet time)
  Lo.drop = makeDrop(0.28); Lo.drop.mesh.position.copy(LD); G.add(Lo.drop.mesh);
  const fg = new THREE.SphereGeometry(1, 24, 16); Lo.frozen = new THREE.InstancedMesh(fg, Lo.drop.mesh.material, 80); Lo.frozen.frustumCulled = false; G.add(Lo.frozen);
  Lo.fp = Array.from({ length: 80 }, (_, i) => { return [(H(i, 81) - 0.5) * 7, 0.2 + H(i, 83) * 3.0, -0.6 - H(i, 84) * 5, 0.025 + H(i, 85) ** 2 * 0.08]; });
  Lo.crown = makeCrown(G); Lo.spray = Array.from({ length: 26 }, (_, i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 10), Lo.drop.mesh.material); m.userData = { a: H(i, 91) * 6.28, v: 0.8 + H(i, 92) * 1.6, up: 1.4 + H(i, 93) * 1.8, s: 0.012 + H(i, 94) * 0.022 }; G.add(m); return m; });
}
function leafHole(k) { const x = Lo.ac.getContext('2d'), w = 256, h = 512; x.fillStyle = '#fff'; x.fillRect(0, 0, w, h); if (k > 0) { const [u, v] = leafUV(LD.x, LD.z); x.fillStyle = '#000'; x.beginPath();
  for (let i = 0; i <= 18; i++) { const a = i / 18 * 6.28, r = (10 + 9 * H(i, 3)) * k * (i % 2 ? 0.75 : 1.25); x.lineTo(u * w + Math.cos(a) * r, v * h + Math.sin(a) * r * 0.75); } x.fill(); } Lo.alpha.needsUpdate = true; Lo.holeK = k; }
function makeCrown(G) { // splash crown: thin ring wall of droplets
  const g = new THREE.Group(); G.add(g); const m = new THREE.MeshPhysicalMaterial({ color: '#d8f2ff', transmission: 0.85, roughness: 0.05, thickness: 0.05, ior: 1.33, transparent: true, opacity: 0.45 });
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.7, 1, 40, 1, true), m); g.add(wall); g.userData.wall = wall;
  g.userData.tips = Array.from({ length: 16 }, (_, i) => { const d = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), m); g.add(d); return d; }); return g; }
function updateL(t) {
  const hit = BT.snap + 0.11, a = t - BT.snap; const live = !FROZEN(t);
  const dropY = live ? LD.y - Math.min(1, a / 0.11) * LD.y - Math.max(0, a - 0.11) * 9 : LD.y + Math.sin(t * 0.8) * 0.004;
  Lo.drop.mesh.position.set(LD.x, dropY, LD.z); Lo.drop.mesh.visible = !live || dropY > -1.5; Lo.drop.mesh.rotation.y = 0.3 + t * 0.05;
  leafHole(live && t > hit ? Math.min(1, (t - hit) / 0.05) : 0);
  Lo.leaf.position.y = -0.02 - (live && t > hit ? 0.12 * Math.exp(-(t - hit) * 4) * Math.cos((t - hit) * 18) : 0); Lo.leaf.rotation.z = live && t > hit ? 0.03 * Math.exp(-(t - hit) * 4) * Math.sin((t - hit) * 18) : 0;
  Lo.fp.forEach(([x, y, z, s], i) => { const yy = live ? y - a * 30 : y + Math.sin(t * 0.7 + i) * 0.003; M4.compose(V1.set(x, yy, z), QQ.identity(), SV.set(s * 1.05, live ? s * 1.6 : s * 0.86, s * 1.05)); Lo.frozen.setMatrixAt(i, M4); });
  Lo.frozen.instanceMatrix.needsUpdate = true;
  const ca = t - hit; const cr = Lo.crown; cr.visible = live && ca > 0 && ca < 0.7; if (cr.visible) { const k = ca / 0.7, R = 0.08 + k * 0.3, Hh = 0.16 * Math.sin(Math.min(1, k * 1.4) * Math.PI);
    cr.position.set(LD.x, 0.0, LD.z); cr.userData.wall.scale.set(R, Hh, R); cr.userData.wall.position.y = Hh / 2; cr.userData.tips.forEach((d, i) => { const an = i / 16 * 6.28; d.position.set(Math.cos(an) * R * 1.02, Hh + 0.03, Math.sin(an) * R * 1.02); d.scale.setScalar(0.022 * (1 - k * 0.6)); }); }
  Lo.spray.forEach((m) => { const u = m.userData; m.visible = live && ca > 0 && ca < 0.9; if (!m.visible) return; m.position.set(LD.x + Math.cos(u.a) * u.v * ca, u.up * ca - 4.9 * ca * ca, LD.z + Math.sin(u.a) * u.v * ca); m.scale.setScalar(u.s); });
}

// ---------- rain: camera-wrapped billboard streaks, speed from RK(t) (instanced, deterministic) ----------
function makeRain(G, n, bx, by) {
  const geo = new THREE.InstancedBufferGeometry(); const q = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0); geo.index = q.index; geo.setAttribute('position', q.attributes.position);
  const off = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); off.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('off', off);
  const rnd = new Float32Array(n); for (let i = 0; i < n; i++) rnd[i] = H(i, 7); geo.setAttribute('rnd', new THREE.InstancedBufferAttribute(rnd, 1)); geo.instanceCount = n;
  const u = { len: { value: 0.3 }, wid: { value: 0.012 }, col: { value: new THREE.Color('#e6f4ff') }, op: { value: 0.55 } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, fog: false,
    vertexShader: `attribute vec3 off; attribute float rnd; uniform float len, wid; varying float vY; varying float vR;
      void main(){ vec3 w = (modelMatrix * vec4(off, 1.)).xyz; vec3 toC = normalize(cameraPosition - w); vec3 r = normalize(cross(vec3(0., 1., 0.), toC) + 1e-4);
        float L = len * (0.7 + 0.6 * rnd); vec3 p = w + r * position.x * wid + vec3(0., 1., 0.) * position.y * L; vY = position.y; vR = rnd; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
    fragmentShader: `uniform vec3 col; uniform float op; varying float vY; varying float vR; void main(){ float a = pow(1. - vY, 1.4) * op * (0.55 + 0.45 * vR); gl_FragColor = vec4(col, a); }` });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 5; G.add(mesh);
  const seeds = Array.from({ length: n }, (_, i) => [H(i, 11), H(i, 12), H(i, 13), 0.85 + H(i, 14) * 0.3]);
  const wrapv = (a, b) => a - b * Math.floor(a / b);
  return { mesh, u, update(Fl, d, k, scale = 1) { // Fl = focus (set-local), d = fall distance, k = fast 0..1
    const a = off.array; for (let i = 0; i < n; i++) { const [hx, hy, hz, sp] = seeds[i]; const x0 = Fl.x - bx / 2, z0 = Fl.z - bx / 2, y0 = Fl.y - by * 0.45;
      a[i * 3] = x0 + wrapv(hx * bx * 7 - x0, bx); a[i * 3 + 2] = z0 + wrapv(hz * bx * 7 - z0, bx); a[i * 3 + 1] = y0 + wrapv(hy * by * 5 - d * sp * scale - y0, by); }
    off.needsUpdate = true; u.len.value = lerp(0.5, 3.4, k) * scale; u.wid.value = lerp(0.016, 0.024, k) * scale; u.op.value = lerp(0.62, 0.8, k); } };
}
// ground splashes: crown rings when gentle, exploding mud/water puffs when fast
function makeSplashes(G, n) {
  const ring = glowTex([[0, 'rgba(255,255,255,0)'], [0.55, 'rgba(255,255,255,0)'], [0.7, 'rgba(240,250,255,0.9)'], [0.8, 'rgba(255,255,255,0.4)'], [1, 'rgba(255,255,255,0)']]);
  const puff = puffTex('#ffffff', '#e8eef4', '#b8c4d0', 'rgba(40,40,50,0.0)');
  const list = Array.from({ length: n }, (_, i) => { const r = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: ring, transparent: true, depthWrite: false }));
    const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: puff, transparent: true, depthWrite: false })); G.add(r, p); return { r, p }; });
  return { update(t, F, R, ground, k, on = true) { list.forEach((o, i) => { o.r.visible = o.p.visible = on; if (!on) return; const per = lerp(0.5, 0.22, k), ph = t / per + H(i, 1), cyc = Math.floor(ph), a = ph - cyc;
      const ang = H(i, cyc + 3) * 6.28, rr = Math.sqrt(H(i, cyc + 5)) * R, x = F.x + Math.cos(ang) * rr, z = F.z + Math.sin(ang) * rr, y = ground(x, z) + 0.02;
      o.r.position.set(x, y, z); const s = lerp(0.12, 0.35, k) * (0.3 + a); o.r.scale.setScalar(s); o.r.material.opacity = (1 - a) * lerp(0.9, 0.7, k);
      o.p.visible = k > 0.3; o.p.position.set(x, y + 0.05 + a * 0.25 * k, z); o.p.scale.setScalar(lerp(0.05, 0.42, k) * (0.4 + a)); o.p.material.opacity = (1 - a) * 0.85 * k; o.p.material.color.set(H(i, cyc) > 0.6 ? '#b89a78' : '#ffffff'); }); } };
}
// impact stars on the hero (each drop hits like an airsoft pellet)
function makeHits(G, n) { const tex = canvasTex(128, 128, (x, w, h) => { x.translate(64, 64); x.fillStyle = '#ffffff'; x.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.28, r = i % 2 ? 18 : 60; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); x.fillStyle = '#bfe8ff'; x.beginPath(); x.arc(0, 0, 16, 0, 7); x.fill(); });
  const list = Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, depthTest: false })); s.renderOrder = 20; G.add(s); return s; });
  return { update(t, pts, on) { list.forEach((s, i) => { s.visible = on && pts.length > 0; if (!s.visible) return; const per = 0.16 + H(i, 2) * 0.12, ph = t / per + H(i, 1), cyc = Math.floor(ph), a = ph - cyc; const p = pts[Math.floor(H(i, cyc + 4) * pts.length)];
      s.position.set(p.x + (H(i, cyc + 6) - 0.5) * 0.2, p.y + (H(i, cyc + 7) - 0.3) * 0.12, p.z + (H(i, cyc + 8) - 0.5) * 0.2); s.scale.setScalar(0.16 * (0.4 + a) * (1 - a * 0.5)); s.material.opacity = 1 - a; s.material.rotation = H(i, cyc) * 6; }); } }; }

// ---------- Q: blueprint lab (drag demo at x 0, F1 race at x 40, energy bars at x 80, drop shapes at x 120) ----------
function buildBlueprint() {
  const G = sets.Q; const lt = lights(G, '#ffffff', 2.0, '#bfe6ff', '#1a3a6a', 1.4, [4, 10, 8]);
  const grid = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#0a1f45'; x.fillRect(0, 0, w, h); x.strokeStyle = 'rgba(90,209,255,0.22)'; x.lineWidth = 2; for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, h); x.stroke(); x.beginPath(); x.moveTo(0, i * 64); x.lineTo(w, i * 64); x.stroke(); }
    x.strokeStyle = 'rgba(90,209,255,0.55)'; x.lineWidth = 4; x.strokeRect(0, 0, w, h); }, [80, 12]);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(320, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: grid, fog: true })); floor.position.set(60, 0, -8); G.add(floor);
  // A: drag demo
  Qo.drop = makeDrop(0.9); Qo.drop.mesh.position.set(0, 3, 0); G.add(Qo.drop.mesh);
  Qo.grav = arrow('#ff3d4d', 1.3, 0.08); Qo.grav.rotation.z = Math.PI; Qo.grav.position.set(0, 2.0, 0); G.add(Qo.grav);
  Qo.drag = arrow('#5ad1ff', 1.3, 0.08); Qo.drag.position.set(0, 0.35, 0); G.add(Qo.drag);
  Qo.mol = new THREE.InstancedMesh(new THREE.SphereGeometry(0.07, 14, 10), new THREE.MeshBasicMaterial({ color: '#8fe3ff' }), 220); Qo.mol.frustumCulled = false; G.add(Qo.mol);
  Qo.speed = new THREE.InstancedMesh(new THREE.BoxGeometry(0.02, 1, 0.02), new THREE.MeshBasicMaterial({ color: '#cfefff', transparent: true, opacity: 0.5 }), 50); Qo.speed.frustumCulled = false; G.add(Qo.speed);
  // B: race track (F1 added in addModels)
  const trk = canvasTex(512, 128, (x, w, h) => { x.fillStyle = '#1c2a44'; x.fillRect(0, 0, w, h); x.fillStyle = '#e8f2ff'; x.fillRect(0, 6, w, 6); x.fillRect(0, h - 12, w, 6); x.fillStyle = 'rgba(255,214,90,0.9)'; for (let i = 0; i < 4; i++) x.fillRect(i * 128 + 20, h / 2 - 3, 70, 6);
    for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? '#ff3d4d' : '#ffffff'; x.fillRect(i * 32, 0, 32, 6); x.fillRect(i * 32, h - 6, 32, 6); } }, [18, 1]);
  const track = new THREE.Mesh(new THREE.PlaneGeometry(100, 3.2).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: trk })); track.position.set(70, 0.01, 0); track.receiveShadow = true; G.add(track);
  Qo.raceDrop = makeDrop(0.42); G.add(Qo.raceDrop.mesh); Qo.raceDrop.shape(0, 0.5);
  Qo.trail = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.5), new THREE.MeshBasicMaterial({ map: canvasTex(256, 32, (x, w, h) => { const g = x.createLinearGradient(0, 0, w, 0); g.addColorStop(0, 'rgba(90,209,255,0)'); g.addColorStop(1, 'rgba(200,240,255,0.9)'); x.fillStyle = g; x.beginPath(); x.moveTo(0, h / 2 - 2); x.lineTo(w, 2); x.lineTo(w, h - 2); x.lineTo(0, h / 2 + 2); x.fill(); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide })); G.add(Qo.trail);
  Qo.lines = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.015, 0.015), new THREE.MeshBasicMaterial({ color: '#bfe8ff', transparent: true, opacity: 0.55 }), 60); Qo.lines.frustumCulled = false; G.add(Qo.lines);
  // C: hailstone vs pistol bullet
  Qo.hail = makeHailstone(0.62); Qo.hail.position.set(78.9, 3.2, 0); G.add(Qo.hail);
  Qo.bullet = makeBullet(); Qo.bullet.position.set(81.1, 3.2, 0); G.add(Qo.bullet);
  // D: shapes: teardrop myth -> sphere -> bun; a burger bun for scale
  Qo.shape = makeDrop(1.0); Qo.shape.mesh.position.set(120.2, 3, 0); G.add(Qo.shape.mesh);
  Qo.x = new THREE.Group(); for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.32, 2.9, 0.2), toon(THREE, '#ff3040', { emissive: '#ff3040', emissiveIntensity: 0.3 })); b.rotation.z = s * 0.78; outline(THREE, b, 0.03); Qo.x.add(b); } Qo.x.position.set(120.2, 3.1, 1.2); G.add(Qo.x);
  Qo.push = [-0.55, 0, 0.55].map((dx) => { const a = arrow('#5ad1ff', 0.8, 0.06); a.position.set(120.2 + dx, 1.05, 0.25); G.add(a); return a; });
  Qo.burger = makeBurger(); Qo.burger.position.set(122.4, 2.55, 0); G.add(Qo.burger);
}
function makeHailstone(r) { const g = new THREE.Group(); const geo = new THREE.IcosahedronGeometry(r, 4); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { V1.fromBufferAttribute(p, i).normalize(); const n = 1 + 0.07 * Math.sin(V1.x * 9 + V1.y * 4) + 0.05 * Math.sin(V1.z * 11 - V1.y * 7) + 0.05 * (H(Math.round(V1.x * 20), Math.round(V1.y * 20 + V1.z * 9)) - 0.5); V1.multiplyScalar(r * n); p.setXYZ(i, V1.x, V1.y, V1.z); } geo.computeVertexNormals();
  const shell = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: '#e8f6ff', roughness: 0.25, transmission: 0.6, thickness: r, ior: 1.31, clearcoat: 1 })); outline(THREE, shell, r * 0.04); g.add(shell);
  const core = new THREE.Mesh(new THREE.IcosahedronGeometry(r * 0.62, 2), toon(THREE, '#f4f8ff')); g.add(core);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(r * 0.8, r * 0.025, 6, 40), toon(THREE, '#ffffff', { transparent: true, opacity: 0.6 })); ring.rotation.x = 1.2; g.add(ring); return g; }
function makeBullet() { const g = new THREE.Group();
  const tip = new THREE.Mesh(new THREE.LatheGeometry([new THREE.Vector2(0.38, 0), new THREE.Vector2(0.37, 0.18), new THREE.Vector2(0.3, 0.4), new THREE.Vector2(0.18, 0.56), new THREE.Vector2(0.001, 0.62)], 32), toon(THREE, '#d0743a'));
  const caseM = new THREE.Mesh(new THREE.CylinderGeometry(0.39, 0.39, 0.95, 32).translate(0, -0.475, 0), toon(THREE, '#e2b04a')); const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.41, 0.41, 0.08, 32).translate(0, -0.99, 0), toon(THREE, '#c8952e'));
  [tip, caseM, rim].forEach((m) => { outline(THREE, m, 0.025); g.add(m); }); g.rotation.z = -Math.PI / 2; const w = new THREE.Group(); w.add(g); return w; }
function makeBurger() { const g = new THREE.Group(); const bunM = toon(THREE, '#e0913e'), bunB = toon(THREE, '#d68a3a');
  const top = new THREE.Mesh(new THREE.SphereGeometry(0.62, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), bunM); top.scale.y = 0.62; top.position.y = 0.3; outline(THREE, top, 0.03); g.add(top);
  const seedG = new THREE.SphereGeometry(0.035, 8, 6); for (let i = 0; i < 28; i++) { const a = H(i, 1) * 6.28, e = 0.25 + H(i, 2) * 1.0; const s = new THREE.Mesh(seedG, toon(THREE, '#fff4d6')); s.scale.set(1, 0.5, 0.7);
    s.position.set(Math.cos(a) * Math.sin(e) * 0.62, 0.3 + Math.cos(e) * 0.62 * 0.62, Math.sin(a) * Math.sin(e) * 0.62); s.lookAt(V1.set(s.position.x * 2, s.position.y * 3, s.position.z * 2)); g.add(s); }
  const lett = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.66, 0.06, 40), toon(THREE, '#6cc43a')); const lp = lett.geometry.attributes.position; for (let i = 0; i < lp.count; i++) { const a = Math.atan2(lp.getZ(i), lp.getX(i)); lp.setY(i, lp.getY(i) + 0.03 * Math.sin(a * 9)); } lett.position.y = 0.27; outline(THREE, lett, 0.02); g.add(lett);
  const patty = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.16, 40), toon(THREE, '#6a3a1e')); patty.position.y = 0.17; outline(THREE, patty, 0.02); g.add(patty);
  const bot = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.56, 0.2, 40), bunB); bot.position.y = 0.0; outline(THREE, bot, 0.02); g.add(bot); return g; }
function updateQ(t) {
  // A: drag demo (drop falls: world streams up around it)
  const kA = sm(BT.snap, 8.1, t); Qo.drop.mesh.position.y = 3 + Math.sin(t * 3) * 0.03; Qo.drop.mesh.rotation.y = t * 0.3; Qo.drop.shape(0, 0.55 + 0.1 * Math.sin(t * 5));
  const air = sm(7.9, 8.3, t); Qo.drag.scale.setScalar(Math.max(0.001, air)); Qo.drag.position.y = 0.4 + 0.08 * Math.sin(t * 6) * air;
  for (let i = 0; i < Qo.mol.count; i++) { const R = 0.9; const x0 = (H(i, 1) - 0.5) * 7, z0 = (H(i, 2) - 0.5) * 2.5; let y = ((H(i, 3) * 9 + t * 3.2) % 9) - 1.5; let x = x0, z = z0;
    const dx = x0, dy = y - 3, r2 = dx * dx + dy * dy; const push = 1 + 1.1 * R * R / (r2 + 0.25); x = x0 * Math.min(push, 3) * (r2 < 6 ? 1 : 1); if (Math.abs(x0) < R * 1.2 && dy < 0 && dy > -1.2) y -= 0.15 * Math.sin((dy + 1.2) / 1.2 * Math.PI);
    const s = air * (0.8 + H(i, 4) * 0.5); M4.compose(V1.set(x, y, z), QQ.identity(), SV.setScalar(Math.max(0.001, s))); Qo.mol.setMatrixAt(i, M4); } Qo.mol.instanceMatrix.needsUpdate = true;
  for (let i = 0; i < Qo.speed.count; i++) { const x = (H(i, 5) - 0.5) * 8, z = -1 - H(i, 6) * 3, y = ((H(i, 7) * 10 + t * 9) % 10) - 2; M4.compose(V1.set(x, y, z), QQ.identity(), SV.set(1, 0.6 + H(i, 8) * 1.2, 1)); Qo.speed.setMatrixAt(i, M4); } Qo.speed.instanceMatrix.needsUpdate = true;
  // B: race
  const u = t - 17.0; const carX = 22 + u * 13, dropX = 6 + u * 26; if (Qo.f1) { Qo.f1.position.set(carX, 0, -0.55); Qo.f1.children[0].position.y = Math.sin(t * 40) * 0.004; }
  Qo.raceDrop.mesh.position.set(dropX, 0.75, 0.75); Qo.raceDrop.mesh.rotation.set(0, 0, -Math.PI / 2); Qo.trail.scale.set(4.5, 0.55, 1); Qo.trail.position.set(dropX - 2.4, 0.75, 0.75);
  for (let i = 0; i < Qo.lines.count; i++) { const L2 = 1.5 + H(i, 1) * 3; const x = carX - 8 + (((H(i, 2) * 30) - u * 30) % 30 + 30) % 30; M4.compose(V1.set(x, 0.15 + H(i, 3) * 2.5, -2 + H(i, 4) * 3.5), QQ.identity(), SV.set(L2, 1, 1)); Qo.lines.setMatrixAt(i, M4); } Qo.lines.instanceMatrix.needsUpdate = true;
  Qo.carX = carX; Qo.dropX = dropX;
  // C: hail vs bullet
  Qo.hail.rotation.set(t * 0.4, t * 0.7, 0.2); Qo.hail.scale.setScalar(sm(39.4, 39.8, t)); Qo.bullet.rotation.x = t * 1.2; Qo.bullet.scale.setScalar(0.75 * sm(39.6, 40.0, t)); Qo.bullet.position.y = 3.2 + Math.sin(t * 2) * 0.05; Qo.hail.position.y = 3.2 + Math.sin(t * 2 + 1) * 0.05;
  // D: teardrop -> sphere -> bun
  const tear = 1 - sm(47.9, 48.6, t), bun = sm(BT.buns, 49.9, t); const wob = 1 + 0.05 * Math.sin(t * 14) * sm(BT.buns, 49.4, t) * (1 - sm(49.4, 50.6, t)); Qo.shape.shape(tear, bun); Qo.shape.mesh.scale.set(wob, 1 / wob, wob); Qo.shape.mesh.rotation.y = t * 0.25;
  Qo.shape.mesh.position.y = 3 - 0.12 * bun;
  const xk = sm(BT.myth, BT.myth + 0.15, t) * (1 - sm(47.8, 48.0, t)); Qo.x.visible = xk > 0.01; Qo.x.scale.setScalar(xk * (1 + 0.3 * Math.exp(-(t - BT.myth) * 9))); Qo.x.rotation.z = Math.sin(t * 30) * 0.05 * (1 - sm(BT.myth, BT.myth + 0.4, t));
  Qo.push.forEach((a, i) => { const k = sm(BT.buns + i * 0.1, BT.buns + 0.4 + i * 0.1, t) * (1 - sm(50.7, 51.1, t)); a.visible = k > 0.01; a.scale.setScalar(Math.max(0.001, k)); a.position.y = 1.05 + 0.1 * Math.sin(t * 8 + i); });
  const bk = sm(BT.bun2, BT.bun2 + 0.35, t); Qo.burger.visible = bk > 0.01; Qo.burger.scale.setScalar(Math.max(0.001, bk * (1 + 0.15 * Math.sin(Math.min(1, (t - BT.bun2) * 3) * Math.PI)))); Qo.burger.rotation.y = -0.4 + t * 0.3;
}

// ---------- C: city street in the storm ----------
function facadeTex(kind) { // 512px = 4x4 units of facade
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, 512, 512);
  const glass = (gx, gy2, w, h, lit, seed) => { const g = x.createLinearGradient(gx, gy2, gx + w * 0.6, gy2 + h); g.addColorStop(0, lit ? '#fff0b8' : '#cfe6ff'); g.addColorStop(0.45, lit ? '#ffd27a' : '#7fa8d8'); g.addColorStop(1, lit ? '#f0a848' : '#3d5f94'); x.fillStyle = g; x.fillRect(gx, gy2, w, h);
    if (!lit) { x.fillStyle = 'rgba(255,255,255,0.35)'; x.beginPath(); x.moveTo(gx + w * 0.15, gy2 + h); x.lineTo(gx + w * 0.45, gy2); x.lineTo(gx + w * 0.6, gy2); x.lineTo(gx + w * 0.3, gy2 + h); x.fill(); }
    if (H(seed, 3) > 0.6) { x.fillStyle = 'rgba(240,235,220,0.8)'; x.fillRect(gx, gy2, w, h * (0.2 + H(seed, 4) * 0.4)); } };
  if (kind === 0) { for (let r = 0; r < 8; r++) { x.fillStyle = '#e4e0d8'; x.fillRect(0, r * 64 + 52, 512, 6); for (let q = 0; q < 8; q++) { const gx = q * 64 + 12, gy2 = r * 64 + 10; x.fillStyle = '#9a968e'; x.fillRect(gx - 3, gy2 - 3, 46, 46); glass(gx, gy2, 40, 40, H(r + 3, q * 7) > 0.75, r * 8 + q); x.fillStyle = '#9a968e'; x.fillRect(gx + 19, gy2, 2, 40); x.fillStyle = '#cfcac0'; x.fillRect(gx - 5, gy2 + 42, 50, 5); } } }
  else if (kind === 2) { for (let i = 0; i < 2600; i++) { x.fillStyle = `rgba(150,110,90,${0.05 + H(i, 1) * 0.08})`; x.fillRect(H(i, 2) * 512, H(i, 3) * 512, 10, 4); }
    for (let r = 0; r < 8; r++) { for (let q = 0; q < 6; q++) { const gx = q * 85 + 16, gy2 = r * 64 + 14; x.fillStyle = '#6a5a52'; x.fillRect(gx - 4, gy2 - 4, 32, 42); glass(gx, gy2, 24, 34, H(q, r + 30) > 0.7, r * 6 + q); }
      x.fillStyle = 'rgba(80,70,64,0.85)'; for (let q = 0; q < 3; q++) if (H(q, r + 50) > 0.45) { const bx = q * 170 + 20; x.fillRect(bx, r * 64 + 50, 130, 6); for (let k = 0; k < 9; k++) x.fillRect(bx + k * 16, r * 64 + 38, 3, 12); } } }
  else { x.fillStyle = '#3a3f4a'; x.fillRect(0, 0, 512, 512); for (let q = 0; q < 4; q++) { glass(q * 128 + 10, 150, 108, 330, H(q, 7) > 0.4, q); x.fillStyle = '#dfe4ea'; x.fillRect(q * 128 + 62, 150, 4, 330); }
    for (let q = 0; q < 4; q++) { x.fillStyle = '#ffffff'; x.font = 'bold 34px sans-serif'; x.fillText(['CAFE', 'SHOP', 'BANK', 'DELI', 'BOOKS', 'PIZZA'][Math.floor(H(q, 12) * 6)], q * 128 + 14, 50); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; return t; }
function boxGeo(w, h, d) { const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv; const dims = [[d, h], [d, h], [0, 0], [0, 0], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; const [fw, fh] = dims[f]; if (!fw) uv.setXY(i, 0.004, 0.996); else uv.setXY(i, uv.getX(i) * fw / 4, uv.getY(i) * fh / 4); } g.translate(0, h / 2, 0); return g; }
function buildCity() {
  const G = sets.C; const lt = lights(G, '#ffe8c8', 2.3, '#c6d6ee', '#6a6a6a', 1.25, [30, 40, 25]); city.sun = lt; const s = lt.d; s.castShadow = true; s.shadow.mapSize.set(4096, 4096); s.shadow.bias = -0.0005; s.shadow.normalBias = 0.05; Object.assign(s.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 5, far: 150 }); s.target.position.set(0, 0, -2);
  city.sky = makeSkyDome(THREE, { r: 1200, sun: [0.4, 0.3, -0.85], zenith: '#56739c', horizon: '#cbd6e2', warm: '#f2e2c8', cover: 0.72 }); G.add(city.sky);
  G.add(makeRidges(THREE, { cx: 0, cz: -40, r0: 260, r1: 700, h: 120, haze: '#c6d2de', seed: 7, na: 300, nr: 36, freq: 0.006 }));
  const asph = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#4c525c'; x.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { x.fillStyle = `rgba(${H(i, 1) > 0.5 ? '255,255,255' : '0,0,0'},${0.04 + H(i, 2) * 0.06})`; x.fillRect(H(i, 3) * w, H(i, 4) * h, 2, 2); }
    x.fillStyle = '#f2d35a'; for (let i = 0; i < 4; i++) x.fillRect(i * 128 + 20, h / 2 - 5, 70, 10); x.fillStyle = '#e8ecf2'; x.fillRect(0, 26, w, 6); x.fillRect(0, h - 32, w, 6); }, [12, 1]);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(160, 8).rotateX(-Math.PI / 2), new THREE.MeshPhongMaterial({ map: asph, shininess: 60, specular: '#8aa0b8' })); road.receiveShadow = true; G.add(road);
  const walkT = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#c9c6bf'; x.fillRect(0, 0, w, h); x.strokeStyle = '#9d9a92'; x.lineWidth = 4; for (let i = 0; i <= 4; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, h); x.stroke(); x.beginPath(); x.moveTo(0, i * 64); x.lineTo(w, i * 64); x.stroke(); } }, [60, 1]);
  for (const sz of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(160, 0.16, 3).translate(0, 0.08, 0), toon(THREE, '#ffffff', { map: walkT })); w.position.z = sz * 5.5; w.receiveShadow = true; G.add(w);
    const curb = new THREE.Mesh(new THREE.BoxGeometry(160, 0.18, 0.2).translate(0, 0.09, 0), toon(THREE, '#e6e2da')); curb.position.z = sz * 4.05; G.add(curb); }
  const back = new THREE.Mesh(new THREE.PlaneGeometry(400, 300).rotateX(-Math.PI / 2), toon(THREE, '#8a8f96')); back.position.set(0, -0.02, -60); G.add(back);
  // buildings along the far side (facing +z), storefront podiums, awnings, doors, signs; second row behind for depth
  const kinds = [facadeTex(0), facadeTex(2), facadeTex(3)]; const cols = ['#ffffff', '#f3efe6', '#e9e2d4', '#dfe4ea', '#f2e0d2', '#e6efe8', '#f4d8c4', '#d8e4f2'];
  const groups = new Map(); const add = (k, col, geo) => { const key = k + col; if (!groups.has(key)) groups.set(key, { k, col, geos: [] }); groups.get(key).geos.push(geo); };
  const trim = [], aw = []; city.doors = [];
  for (const row of [0, 1]) { let x = -70; let i = 0; while (x < 70) { const w = 5 + H(i, row + 1) * 4, d = 6 + H(i, row + 3) * 3, hgt = (row ? 10 : 5) + H(i, row + 5) ** 1.5 * (row ? 12 : 7); const z = row ? -24 : -7 - d / 2; const col = cols[Math.floor(H(i, row + 7) * cols.length)];
      const pod = boxGeo(w, 3.2, d); pod.translate(x + w / 2, 0, z); add(2, col, pod); const up = boxGeo(w - 0.2, hgt - 3.2, d - 0.3); up.translate(x + w / 2, 3.2, z - 0.1); add(H(i, row + 9) > 0.45 ? 0 : 1, col, up);
      const lip = new THREE.BoxGeometry(w + 0.25, 0.25, d + 0.25); lip.translate(x + w / 2, hgt, z); trim.push(lip); const cor = new THREE.BoxGeometry(w + 0.1, 0.18, 0.3); cor.translate(x + w / 2, 3.25, z + d / 2 + 0.1); trim.push(cor);
      if (!row) { const a = new THREE.BoxGeometry(w * 0.8, 0.08, 1.4); a.rotateX(0.35); a.translate(x + w / 2, 2.95, z + d / 2 + 0.6); aw.push([a, Math.floor(H(i, 11) * 5)]); city.doors.push(V3(x + w / 2 + (H(i, 13) - 0.5) * w * 0.4, 0, z + d / 2)); }
      x += w + 0.15; i++; } }
  for (const { k, col, geos } of groups.values()) { const m = new THREE.Mesh(mergeGeometries(geos), toon(THREE, col, { map: kinds[k] })); m.castShadow = true; m.receiveShadow = true; G.add(m); }
  const tm = new THREE.Mesh(mergeGeometries(trim), toon(THREE, '#d7d2c8')); tm.castShadow = true; G.add(tm);
  const awc = ['#e8433a', '#2a9d8f', '#f4a261', '#3a6ea8', '#e9c46a']; for (let c2 = 0; c2 < 5; c2++) { const gs = aw.filter((a) => a[1] === c2).map((a) => a[0]); if (!gs.length) continue;
    const stripe = canvasTex(128, 32, (x, w, h) => { x.fillStyle = awc[c2]; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(255,255,255,0.9)'; for (let k = 0; k < 8; k += 2) x.fillRect(k * 16, 0, 16, h); }, [4, 1]);
    const m = new THREE.Mesh(mergeGeometries(gs), toon(THREE, '#ffffff', { map: stripe })); m.castShadow = true; outline(THREE, m, 0.03); G.add(m); }
  const doorM = toon(THREE, '#3a2a20'); city.doors.forEach((d) => { const m = new THREE.Mesh(new THREE.BoxGeometry(1.1, 2.2, 0.08).translate(0, 1.1, 0), doorM); m.position.copy(d).add(V3(0, 0.16, 0.03)); G.add(m); });
  // warning beacon on a pole + dark rolling storm clouds + lightning bolt
  city.beacon = new THREE.Group(); city.beacon.position.set(-6, 0, -4.6); G.add(city.beacon); { const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 4.2, 10).translate(0, 2.1, 0), toon(THREE, '#5a606a')); outline(THREE, pole, 0.01); city.beacon.add(pole);
    const sign = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.9, 0.06), [toon(THREE, '#ffc21a'), toon(THREE, '#ffc21a'), toon(THREE, '#ffc21a'), toon(THREE, '#ffc21a'), toon(THREE, '#ffffff', { map: canvasTex(256, 144, (x, w, h) => { x.fillStyle = '#ffc21a'; x.fillRect(0, 0, w, h); x.strokeStyle = '#111'; x.lineWidth = 10; x.strokeRect(6, 6, w - 12, h - 12); x.fillStyle = '#111'; x.font = '900 40px Montserrat, Arial Black'; x.textAlign = 'center'; x.fillText('⚠ CLOUDS', w / 2, 62); x.fillText('TAKE COVER', w / 2, 112); }) }), toon(THREE, '#ffc21a')]);
    sign.position.y = 3.3; outline(THREE, sign, 0.02); city.beacon.add(sign); city.lamp = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 12), new THREE.MeshBasicMaterial({ color: '#ff3020' })); city.lamp.position.y = 4.35; city.beacon.add(city.lamp);
    city.lampG = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(255,255,255,0.35)'], [1, 'rgba(255,255,255,0)']]), color: '#ff4020', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); city.lampG.position.y = 4.35; city.lampG.scale.setScalar(1.6); city.beacon.add(city.lampG); }
  city.storm = []; const st = puffTex('#9ea6b4', '#5a6273', '#2c3240', '#1a1d24'); for (let i = 0; i < 60; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: st, transparent: true, depthWrite: false, fog: false })); s.userData = { x: (H(i, 1) - 0.5) * 220, y: 30 + H(i, 2) * 30, z: -30 - H(i, 3) * 90, s: 30 + H(i, 4) * 40 }; G.add(s); city.storm.push(s); }
  { const pts = [V3(18, 60, -70)]; for (let i = 1; i < 12; i++) { const q = pts[i - 1]; pts.push(V3(q.x + (H(i, 41) - 0.6) * 5, q.y - 5.2, q.z + (H(i, 42) - 0.5) * 2)); } city.bolt = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.35, 6), new THREE.MeshBasicMaterial({ color: '#f4f0ff' }));
    const glow = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 1.4, 8), new THREE.MeshBasicMaterial({ color: '#b8c8ff', transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false })); city.bolt.add(glow); G.add(city.bolt); }
  // hail: instanced icy stones falling + bouncing
  hail.im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.05, 1), toon(THREE, '#eef8ff'), 700); hail.im.frustumCulled = false; G.add(hail.im);
  hail.hero = makeHailstone(0.09); G.add(hail.hero);
  // people: plain white stick men sprinting for the doors, coats over their heads
  for (let i = 0; i < 7; i++) { const r = wrap(bland(SM({ scarf: false, detail: true, seed: 11 + i, iris: '#2a2a30' })), G); r.d = city.doors[(i * 3 + 2) % city.doors.length]; r.x0 = -8 + i * 2.6 + H(i, 3) * 1.2; r.z0 = -5.0 - H(i, 7) * 0.6; r.ph = H(i, 5) * 6; cityPeople.push(r); }
  // impact flashes on the street
  city.spark = makeHits(G, 26);
}

// ---------- real models: F1 (Sketchfab), car pack + sedan (Sketchfab), street lamps + picnic table (Poly Haven) ----------
async function addModels() {
  const G = sets.C;
  try { const f1 = await loadModel(THREE, 'f1_car', { size: 3.4 }); f1.traverse((o) => { if (o.isMesh && o.material.isMeshToonMaterial) { const tyre = /Tyre/i.test(o.name); o.material = toon(THREE, tyre ? '#1c1c20' : '#e23a2a'); } });
    const b = new THREE.Box3().setFromObject(f1), sz = b.getSize(V1); if (sz.z > sz.x) f1.children[0].rotation.y = Math.PI / 2; Qo.f1 = new THREE.Group(); Qo.f1.add(f1); sets.Q.add(Qo.f1); } catch (e) { console.warn('f1', e); }
  try { const pack = await loadModel(THREE, 'car_pack_lowpoly'); pack.updateMatrixWorld(true); const names = []; pack.traverse((o) => { if (!o.isMesh && /^Car.*Low/.test(o.name) && !o.name.includes('_')) names.push(o); });
    const make = (src, len, body) => { const c = src.clone(true); src.matrixWorld.decompose(c.position, c.quaternion, c.scale); const m = new THREE.Group(); m.add(c); const wrapG = new THREE.Group(); wrapG.add(m); wrapG.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(wrapG), sz = b.getSize(V1); if (sz.z > sz.x) { m.rotation.y = Math.PI / 2; wrapG.updateMatrixWorld(true); b.setFromObject(wrapG); b.getSize(sz); }
      const k = len / sz.x; m.scale.setScalar(k); wrapG.updateMatrixWorld(true); b.setFromObject(wrapG); const ctr = b.getCenter(V2); m.position.set(-ctr.x, -b.min.y, -ctr.z);
      if (body) c.traverse((o) => { if (o.isMesh && o.material.isMeshToonMaterial && /CarSedan2|CarPickup|CarSedanPolice|Picup/.test(o.name)) o.material = toon(THREE, body); }); return wrapG; };
    const sedan = names.find((n) => /CarSedan\.Low/.test(n.name)) ?? names[0];
    car.g = new THREE.Group(); car.g.position.copy(CAR).sub(V3(C, 0, 0)); G.add(car.g); car.body = make(sedan, 4.3, '#e23038'); car.g.add(car.body);
    const parked = [[-9, -3.0, '#3a7bd5'], [-15, -3.0, null], [7.5, -3.0, '#f2c14e'], [14, -3.0, null], [-6, 2.1, '#5fbf6a'], [9, 2.1, null], [16, 2.1, '#9b5de5']];
    parked.forEach(([x, z, col], i) => { const c = make(names[(i + 1) % names.length], 4.1 + (i % 3) * 0.2, col); c.position.set(x, 0, z); c.rotation.y = z < 0 ? Math.PI : 0; G.add(c); });
    const taxi = await loadModel(THREE, 'car_sedan_toon', { size: 4.4 }); taxi.position.set(-21, 0, 2.1); G.add(taxi);
    carDecals(); } catch (e) { console.warn('cars', e); }
  try { for (let i = 0; i < 9; i++) { const l = await loadModel(THREE, 'street_lamp_01', { size: 4.4 }); l.position.set(-36 + i * 9, 0.16, -4.55); G.add(l); } } catch (e) { console.warn('lamp', e); }
  try { const pt = await loadModel(THREE, 'wooden_picnic_table', { size: 1.9 }); pt.position.set(-2.4, gy(-2.4, 1.9), 1.9); pt.rotation.y = 0.5; sets.M.add(pt); } catch (e) { console.warn('table', e); }
}
// paint pits, windshield cracks and the hail hole are projected decals on the real car mesh
async function carDecals() {
  const { DecalGeometry } = await import('three/addons/geometries/DecalGeometry.js'); car.g.updateMatrixWorld(true);
  const meshes = []; car.g.traverse((o) => { if (o.isMesh && o.material.isMeshToonMaterial) meshes.push(o); }); const rc = new THREE.Raycaster();
  const bb = new THREE.Box3().setFromObject(car.g), ctr = bb.getCenter(V3(0, 0, 0)), sz = bb.getSize(V3(0, 0, 0)); car.top = bb.max.y; car.ctr = ctr.clone();
  // pits: rays from above / the camera side, tiny dark chips oriented on the surface
  const pitG = new THREE.CircleGeometry(0.035, 8); const pm = new THREE.MeshBasicMaterial({ color: '#3a3438', side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2 }); car.pits = new THREE.InstancedMesh(pitG, pm, 520); car.pits.frustumCulled = false; car.pitM = [];
  for (let i = 0; car.pitM.length < 520 && i < 4000; i++) { const o = V3(ctr.x + (H(i, 1) - 0.5) * sz.x * 0.98, bb.max.y + 2, ctr.z + (H(i, 2) - 0.5) * sz.z * 0.98); const dir = V3((H(i, 3) - 0.5) * 0.3, -1, 0.35 + H(i, 4) * 0.4).normalize();
    rc.set(o, dir); const hit = rc.intersectObjects(meshes, false)[0]; if (!hit || !hit.face) continue; const n = hit.face.normal.clone().transformDirection(hit.object.matrixWorld);
    QQ.setFromUnitVectors(V3(0, 0, 1), n); const s = 0.4 + H(i, 5) * 1.0; M4.compose(car.g.worldToLocal(hit.point.clone().addScaledVector(n, 0.004)), QQ, SV.set(s, s * (0.6 + H(i, 6) * 0.4), 1)); car.pitM.push(M4.clone()); }
  car.g.add(car.pits);
  const crackTex = (hole) => canvasTex(256, 256, (x, w, h) => { x.clearRect(0, 0, w, h); x.translate(128, 128); if (hole) { x.fillStyle = '#0c0c10'; x.beginPath(); for (let i = 0; i <= 14; i++) { const a = i / 14 * 6.28, r = (i % 2 ? 26 : 40) + H(i, 7) * 10; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); x.strokeStyle = 'rgba(255,255,255,0.9)'; x.lineWidth = 4; x.stroke(); }
    x.strokeStyle = 'rgba(245,250,255,0.95)'; x.lineWidth = hole ? 3 : 2.5; for (let k = 0; k < 14; k++) { let a = k / 14 * 6.28 + H(k, 1) * 0.3, r = hole ? 40 : 4; x.beginPath(); x.moveTo(Math.cos(a) * r, Math.sin(a) * r); for (let j = 0; j < 6; j++) { a += (H(k, j + 2) - 0.5) * 0.5; r += 14 + H(k, j + 9) * 10; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.stroke(); }
    if (!hole) for (const R of [22, 48, 80]) { x.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * 6.28; x.lineTo(Math.cos(a) * R * (0.85 + H(i, R) * 0.3), Math.sin(a) * R * (0.85 + H(i, R + 1) * 0.3)); } x.stroke(); } });
  const decal = (from, dir, size, tex, test = () => true) => { rc.set(from, dir.normalize()); const hit = rc.intersectObjects(meshes, false).find((h) => test(h.object)); if (!hit) return null; const n = hit.face.normal.clone().transformDirection(hit.object.matrixWorld);
    const ori = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(V3(0, 0, 1), n)); const geo = new DecalGeometry(hit.object, hit.point, ori, V3(size, size, size));
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 })); m.applyMatrix4(car.g.matrixWorld.clone().invert()); car.g.add(m); return m; };
  const win = (o) => /Fnster|F.*nster|Window|Glass/i.test(o.name);
  car.crack1 = decal(V3(ctr.x + sz.x * 0.9, bb.max.y + 0.6, ctr.z + 0.1), V3(-1, -0.45, -0.05), 0.9, crackTex(false), win) ?? decal(V3(ctr.x + sz.x * 0.9, bb.max.y + 0.6, ctr.z + 0.1), V3(-1, -0.45, -0.05), 0.9, crackTex(false));
  car.crack2 = decal(V3(ctr.x - 0.2, bb.max.y - 0.25, ctr.z + 3), V3(0, -0.15, -1), 0.7, crackTex(false), win);
  car.hole = decal(V3(ctr.x + 0.2, bb.max.y + 2, ctr.z + 0.15), V3(0, -1, 0), 0.75, crackTex(true));
  car.roofHit = V3(ctr.x + 0.2, bb.max.y, ctr.z + 0.15); [car.crack1, car.crack2, car.hole].forEach((m) => m && (m.visible = false));
  car.shards = Array.from({ length: 40 }, (_, i) => { const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.04 + H(i, 1) * 0.05), new THREE.MeshBasicMaterial({ color: H(i, 2) > 0.4 ? '#dff4ff' : '#9fc8e8', transparent: true, opacity: 0.9 })); m.userData = { a: H(i, 3) * 6.28, v: 1.5 + H(i, 4) * 3, up: 2 + H(i, 5) * 3 }; G0().add(m); return m; });
}
const G0 = () => sets.C;

// ---------- overlays: flash, air shield ----------
function buildOverlays() {
  const st = document.getElementById('stage'); fx.flash = document.createElement('div'); fx.flash.style.cssText = 'position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none'; st.insertBefore(fx.flash, document.getElementById('cap'));
  const u = { uT: { value: 0 }, k: { value: 0 } };
  fx.shield = new THREE.Mesh(new THREE.SphereGeometry(1.25, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); vP = position; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform float uT, k; varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ float f = pow(1. - abs(dot(vN, vV)), 2.2); float hex = smoothstep(0.92, 1., abs(sin(vP.x * 14. + uT)) * abs(sin(vP.z * 14.)) ) * 0.25;
      float sweep = exp(-pow((vP.y - fract(uT * 0.5) * 1.3) / 0.08, 2.)) * 0.4; gl_FragColor = vec4(vec3(0.45, 0.85, 1.) * (f * 0.9 + hex + sweep) * k, 1.); }` }));
  fx.shield.position.set(-0.1, g0, 0); fx.shield.userData.u = u; sets.M.add(fx.shield);
}

// ---------- per-set updates ----------
const CM = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), k);
function camFocus(cam, set, d = 5) { const f = V2.set(0, 0, -1).applyQuaternion(cam.quaternion); const p = cam.position.clone().addScaledVector(f, d); if (sets[set]) p.x -= sets[set].position.x; return p; }
function updateM(t, cam) {
  const k = RK(t), rel = sm(BT.on, BT.on + 1.4, t), storm = sm(BT.off, BT.fast + 0.5, t) * (1 - rel);
  const su = fx.skyM.material.uniforms; su.zen.value.copy(CM('#5f80ab', '#40577c', storm).lerp(new THREE.Color('#3a7ed8'), rel)); su.hor.value.copy(CM('#d0dae4', '#a4b2c2', storm).lerp(new THREE.Color('#d6e8f6'), rel)); su.cover.value = lerp(lerp(0.66, 0.86, storm), 0.42, rel);
  meadow.sun.intensity = lerp(2.4, 1.9, storm) + rel * 0.45; if (fx.hemiM) fx.hemiM.intensity = lerp(1.3, 1.12, storm) + rel * 0.1;
  meadow.update(t); fx.skyM.update(t);
  fx.deck.visible = t > 3.2 && t < 6.6; fx.deck.children.forEach((s, i) => { if (s.isSprite) s.material.rotation = (H(i, 5) - 0.5) * 0.4 + t * 0.01 * (i % 2 ? 1 : -1); });
  const dd = fx.diveDrop; dd.mesh.visible = t > 3.3 && t < 5.95; if (dd.mesh.visible) { const f = V1.set(0, 0, -1).applyQuaternion(cam.quaternion), r = V2.set(1, 0, 0).applyQuaternion(cam.quaternion); dd.mesh.position.copy(cam.position).addScaledVector(f, 1.6).addScaledVector(r, 0.18); dd.mesh.position.y -= 0.12 + 0.3 * sm(5.6, 5.95, t); dd.mesh.rotation.y = t; }
  updateHeroTrees(t); updateField(t); updateLever(t); updateHero(t); updateUmbrella(t);
  const F = camFocus(cam, 'M', 5); rain.M.update(F, fallD(t), k); const G = camFocus(cam, 'M', 4.5); G.y = gy(G.x, G.z); fx.splM.update(t, G, 4.5, (x, z) => gy(x, z), k);
  const pts = []; if (t > BT.fast && t < BT.toss) for (let i = 0; i < 10; i++) { const a = H(i, 3) * 6.28, e = 0.2 + H(i, 4) * 0.6; pts.push(umb.g.localToWorld(V3(Math.cos(a) * Math.sin(e) * 0.95, -0.95 + Math.cos(e) * 0.95 + 0.02, Math.sin(a) * Math.sin(e) * 0.95))); }
  else if (t >= BT.toss && t < 31) { const hd = hero.head.getWorldPosition(V3(0, 0, 0)); for (let i = 0; i < 6; i++) pts.push(hd.clone().add(V3((H(i, 1) - 0.5) * 0.3, 0.12 + H(i, 2) * 0.1, (H(i, 3) - 0.5) * 0.3))); pts.push(handW(hero, 'L'), handW(hero, 'R')); }
  fx.hits.update(t, pts, pts.length > 0 && (t < 27.15 || t > 41));
  const sk = sm(BT.armor - 0.3, BT.armor + 0.3, t); fx.shield.visible = sk > 0.01; fx.shield.userData.u.k.value = sk * (1 + 0.6 * Math.exp(-(t - BT.armor) * 3)); fx.shield.userData.u.uT.value = t; fx.shield.scale.setScalar(0.6 + 0.4 * sk);
}
function runPose(t, ph, cover = 1) { const c = Math.sin(t * 11 + ph); return { ...POSE.stand, f: 1, lean: 0.28, lL: [0.75 * c, 0.4 + 0.9 * Math.max(0, c)], lR: [-0.75 * c, 0.4 + 0.9 * Math.max(0, -c)],
  aL: cover ? [2.75, 1.9] : [-0.9 * c, 1.3], aR: cover ? [2.6, 2.0] : [0.9 * c, 1.3], face: 'scream', look: [0, 0.5], yaw: 0, y: 0.84 + 0.06 * Math.abs(c), sweat: true, wind: [-1, 0.2, 0], flutter: 0.5 }; }
function updateC(t, cam) {
  const k = RK(t), dark = sm(32.3, 34.4, t), green = sm(BT.andthen, BT.hail + 0.3, t), bolt = (t > BT.bolt && t < BT.bolt + 0.12) || (t > BT.bolt + 0.25 && t < BT.bolt + 0.33);
  const su = city.sky.material.uniforms; su.zen.value.copy(CM('#5d7aa2', '#2e3b52', dark).lerp(new THREE.Color('#1f3d2c'), green)); su.hor.value.copy(CM('#cdd7e2', '#8d99a8', dark).lerp(new THREE.Color('#7f9a74'), green)); su.cover.value = lerp(0.72, 0.95, dark); city.sky.update(t);
  city.sun.d.intensity = (lerp(2.3, 1.5, dark) - 0.2 * green) * (bolt ? 1.8 : 1); city.sun.h.intensity = lerp(1.25, 1.0, dark) + (bolt ? 1.2 : 0); city.sun.h.color.copy(CM('#c6d6ee', '#a8c8a8', green));
  city.storm.forEach((s, i) => { const u = s.userData; const roll = sm(30.4, 34.6, t); s.position.set(u.x - 160 * (1 - roll) + (t - 30) * 1.5, u.y - 6 * dark, u.z); s.scale.setScalar(u.s * (0.8 + 0.4 * dark)); s.material.opacity = 0.35 + 0.6 * sm(31.0, 33.6, t); s.material.color.copy(CM('#ffffff', '#b8d8b0', green)); s.material.rotation = (H(i, 7) - 0.5) * 0.5; });
  city.bolt.visible = bolt; fx.flashC = bolt ? 0.55 : 0;
  const blink = t > BT.warn - 0.2 ? (Math.sin(t * 9) > 0 ? 1 : 0.25) : 0.15; city.lamp.material.color.set(blink > 0.5 ? '#ff3020' : '#5a1810'); city.lampG.material.opacity = blink * 0.9;
  cityPeople.forEach((r, i) => { const dir = i % 2 ? 1 : -1; const xr = r.x0 + (t - 30.4) * 1.7 * dir; let x = xr, z = r.z0, psi = dir > 0 ? Math.PI / 2 : -Math.PI / 2; const go = sm(32.5 + i * 0.12, 34.3 + i * 0.12, t);
    if (go > 0) { const x1 = r.x0 + (32.5 - 30.4) * 1.7 * dir; x = lerp(x1, r.d.x, go); z = lerp(r.z0, r.d.z + 0.3, go); psi = Math.atan2(r.d.x - x1, r.d.z - r.z0); }
    r.w.visible = go < 0.98 && t > 30.3 && t < 35.0; place(r, x, z > 4 || z < -4 ? 0.16 : 0, z, psi); r.pose(runPose(t, r.ph, 1), t); });
  // car: sandblasted chips, cracks, hail hole + bounce
  if (car.pits) { const n = Math.floor(sm(30.6, 32.25, t) * car.pitM.length); if (n !== car.np) { car.np = n; for (let i = 0; i < car.pitM.length; i++) car.pits.setMatrixAt(i, i < n ? car.pitM[i] : M4.makeScale(0, 0, 0)); car.pits.instanceMatrix.needsUpdate = true; } }
  if (car.crack1) { car.crack1.visible = t > 31.35; car.crack1.material.opacity = sm(31.35, 31.5, t); } if (car.crack2) { car.crack2.visible = t > 31.8; car.crack2.material.opacity = sm(31.8, 31.95, t); }
  if (car.hole) car.hole.visible = t > BT.roof; const ra = t - BT.roof;
  if (car.g) { car.g.position.y = (t > 30.5 && t < 34 ? Math.sin(t * 47) * 0.006 : 0) - (ra > 0 && ra < 1.2 ? 0.09 * Math.exp(-ra * 5) * Math.cos(ra * 22) : 0); car.g.rotation.x = ra > 0 && ra < 1.2 ? 0.02 * Math.exp(-ra * 5) * Math.sin(ra * 22) : 0; }
  if (car.roofHit) { const hs = hail.hero; const top = car.roofHit.clone().sub(sets.C.position); hs.visible = t > 37.6 && t < BT.roof; const a = sm(37.6, BT.roof, t); hs.position.set(top.x + 1.2 * (1 - a), top.y + 5.5 * (1 - a) + 0.06, top.z + 0.6 * (1 - a)); hs.rotation.set(t * 6, t * 4, 0); hs.scale.setScalar(1);
    car.shards.forEach((m) => { const u = m.userData; m.visible = ra > 0 && ra < 1.1; if (!m.visible) return; m.position.set(top.x + Math.cos(u.a) * u.v * ra, top.y + u.up * ra - 4.9 * ra * ra, top.z + Math.sin(u.a) * u.v * ra); m.rotation.set(ra * 9 + u.a, ra * 7, 0); }); }
  // hail storm
  const hk = sm(BT.hail - 0.1, BT.hail + 0.6, t) * (t < 41 ? 1 : 0); const F = camFocus(cam, 'C', 7);
  for (let i = 0; i < hail.im.count; i++) { if (H(i, 9) > hk) { hail.im.setMatrixAt(i, M4.makeScale(0, 0, 0)); continue; } const bx = 20; const x = F.x - bx / 2 + ((H(i, 1) * bx * 5 - (F.x - bx / 2)) % bx + bx) % bx, z = F.z - bx / 2 + ((H(i, 2) * bx * 5 - (F.z - bx / 2)) % bx + bx) % bx;
    const per = 0.9 + H(i, 3) * 0.4, ph = (t / per + H(i, 4)) % 1; const fallT = 0.72; let y; if (ph < fallT) y = 14 * (1 - ph / fallT); else { const b = (ph - fallT) / (1 - fallT); y = 0.6 * Math.sin(b * Math.PI) * (1 - b); }
    const s = 0.7 + H(i, 5) * 0.9; M4.compose(V1.set(x, y + 0.05, z), QQ.setFromEuler(EE.set(t * 5 + i, i, 0)), SV.setScalar(s)); hail.im.setMatrixAt(i, M4); } hail.im.instanceMatrix.needsUpdate = true;
  rain.C.update(camFocus(cam, 'C', 6), fallD(t), k); const G = camFocus(cam, 'C', 5); fx.splC.update(t, V3(G.x, 0, Math.max(-3.8, Math.min(3.8, G.z))), 5, (x, z) => (Math.abs(z) > 4.05 ? 0.16 : 0), k);
  const sp = []; if (car.pitM && t > 30.6 && t < 34.9) for (let i = 0; i < 6; i++) { const m = car.pitM[Math.floor(H(Math.floor(t * 7), i) * car.pitM.length)]; sp.push(V1.setFromMatrixPosition(m).clone().add(car.g.position)); } city.spark.update(t, sp, sp.length > 0);
}

// ---------- stat panels / tags ----------
function buildDiagrams() {
  D = makeDiagram(document.getElementById('stage'));
  dg.frozen = D.tag('⏸ TIME FROZEN', DC.cyan); dg.hook = D.panel({ label: 'FALL SPEED', value: '700', unit: 'KM/H', color: DC.red });
  dg.alt = D.panel({ label: 'ALTITUDE', value: '2,000', unit: 'M', color: DC.cyan, bar: true });
  dg.gravT = D.tag('GRAVITY ↓', DC.red); dg.gravL = D.leader(DC.red); dg.dragT = D.tag('AIR DRAG ↑', DC.cyan); dg.dragL = D.leader(DC.cyan);
  dg.soft = D.panel({ label: 'LANDING SPEED', value: '0', unit: 'KM/H', color: DC.lime, bar: true, sub: 'GENTLE · HARMLESS' });
  dg.off = D.panel({ label: 'SWITCH', value: 'AIR DRAG: OFF', color: DC.red }); dg.off.d.querySelector('.dg-val').style.fontSize = '84px';
  dg.speed = D.panel({ label: 'LANDING SPEED', value: '30', unit: 'KM/H', color: DC.red, bar: true });
  dg.f1T = D.tag('F1 CAR · 350 KM/H', DC.amber); dg.f1L = D.leader(DC.amber); dg.rainT = D.tag('RAINDROP · 700 KM/H', DC.cyan); dg.rainL = D.leader(DC.cyan);
  dg.punch = D.panel({ label: 'IMPACT ENERGY', value: '×500', color: DC.red, sub: 'EVERY SINGLE DROP' }); dg.punch.d.querySelector('.dg-val').style.fontSize = '140px';
  dg.pellet = D.panel({ label: 'EACH DROP HITS LIKE', value: 'AN AIRSOFT BB', color: DC.amber }); dg.pellet.d.querySelector('.dg-val').style.fontSize = '86px';
  dg.hits = D.panel({ label: 'HITS PER SECOND', value: '0', unit: '/ S', color: DC.red, bar: true, sub: 'ON YOUR HEAD' });
  dg.trees = D.tag('TREES: STRIPPED', DC.red); dg.crops = D.tag('CROPS: FLATTENED', DC.amber);
  dg.sand = D.panel({ label: 'YOUR CAR', value: 'SANDBLASTED', color: DC.red }); dg.sand.d.querySelector('.dg-val').style.fontSize = '92px';
  dg.warn = D.panel({ label: '⚠ FORECAST: CLOUDY', value: 'TAKE COVER', color: DC.amber }); dg.warn.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.hailT = D.tag('⚠ HAIL', DC.red); dg.hailT.d.style.fontSize = '64px';
  dg.golf = D.panel({ label: 'GOLF-BALL HAIL', value: '700', unit: 'KM/H', color: DC.amber, sub: 'NO AIR TO SLOW IT' });
  dg.e1 = D.panel({ label: 'HAILSTONE', value: '0', unit: 'J', color: DC.cyan, bar: true }); dg.e2 = D.panel({ label: 'PISTOL BULLET', value: '0', unit: 'J', color: DC.amber, bar: true });
  for (const p of [dg.e1, dg.e2]) p.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.armor = D.panel({ label: 'THE AIR', value: 'YOUR ARMOR', color: DC.lime }); dg.armor.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.myth = D.tag('✗ MYTH: TEARDROP', DC.red); dg.mythL = D.leader(DC.red); dg.real = D.tag('REAL RAINDROP', DC.cyan); dg.realL = D.leader(DC.cyan); dg.bun = D.tag('= BURGER BUN', DC.amber); dg.bunL = D.leader(DC.amber);
}
function updateDiagrams(t) {
  const cam = ctx.camera; cam.updateMatrixWorld(); const W = (o) => o.getWorldPosition(new THREE.Vector3()); const fd = (a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t)); const TOP = 290;
  dg.frozen.place(540, TOP - 60, fd(0.25, BT.snap, 0.15));
  { const k = fd(BT.snap + 0.05, 3.3, 0.12); const gl = t < BT.snap + 0.6 ? Math.sin(t * 70) * 14 : 0; dg.hook.place(540 + gl, TOP - 30, k); dg.hook.set(t < BT.snap + 0.45 ? ['7?0', '7_0', '700', '?00'][Math.floor(t * 24) % 4] : '700'); }
  { const k = fd(3.5, 6.2); const v = 2000 * (1 - sm(3.9, 6.0, t)); dg.alt.place(540, TOP - 30, k); dg.alt.set(fmt(v)); dg.alt.bar(v / 2000); }
  { const k = fd(6.5, 8.6); const a = toPx(cam, W(Qo.grav).add(V3(0, -0.8, 0))); dg.gravL.draw(a, [900, Math.min(1180, a[1] - 60)], k, t); dg.gravT.place(900, Math.min(1180, a[1] - 60), k, 'r');
    const k2 = fd(8.1, 8.6, 0.15) * (t < 8.6 ? 1 : 0); const b = toPx(cam, W(Qo.drag).add(V3(0, 0.9, 0))); dg.dragL.draw(b, [180, Math.min(1180, b[1] - 40)], k2, t); dg.dragT.place(180, Math.min(1180, b[1] - 40), k2, 'l'); }
  { const k = fd(9.7, 11.6); dg.soft.place(540, TOP - 30, k); const v = 30 * sm(9.8, 11.0, t); dg.soft.set(fmt(v)); dg.soft.bar(v / 700); }
  { const k = fd(BT.off, 14.4, 0.12); dg.off.place(540 + (k > 0 ? Math.sin(t * 60) * 10 * (1 - sm(BT.off, BT.off + 0.5, t)) : 0), TOP - 20, k); }
  { const k = fd(14.5, 17.0); const v = lerp(30, 700, sm(14.6, 15.8, t)); dg.speed.place(540 + (t < 16 ? Math.sin(t * 50) * 6 * sm(14.6, 15.2, t) * (1 - sm(15.6, 16, t)) : 0), TOP - 30, k); dg.speed.set(fmt(v)); dg.speed.bar(v / 700); }
  { const k = fd(17.25, 19.3); if (Qo.f1) { const a = toPx(cam, V3(Q + Qo.carX, 1.0, -0.55)); dg.f1L.draw(a, [Math.max(160, Math.min(920, a[0] - 120)), a[1] - 260], k, t); dg.f1T.place(Math.max(160, Math.min(920, a[0] - 120)), a[1] - 260, k); }
    const b = toPx(cam, V3(Q + Qo.dropX, 0.95, 0.75)); const k2 = k * (b[0] > -50 && b[0] < 1130 ? 1 : 0); dg.rainL.draw(b, [Math.max(160, Math.min(920, b[0])), b[1] - 470], k2, t); dg.rainT.place(Math.max(160, Math.min(920, b[0])), b[1] - 470, k2); }
  { const k = fd(BT.punch, 21.7, 0.12); dg.punch.place(540 + (k > 0 ? Math.sin(t * 60) * 12 * (1 - sm(BT.punch, BT.punch + 0.5, t)) : 0), TOP - 10, k); }
  dg.pellet.place(540, TOP - 30, fd(21.9, 24.6));
  { const k = fd(24.7, 27.15); const v = 100 * sm(24.75, 25.7, t); dg.hits.place(540, TOP - 20, k); dg.hits.set(fmt(v)); dg.hits.bar(v / 100); }
  dg.trees.place(540, TOP - 40, fd(27.35, 28.8)); dg.crops.place(540, TOP - 40, fd(28.95, 30.4));
  dg.sand.place(540 + (t < 31.8 ? Math.sin(t * 55) * 8 * sm(31.3, 31.4, t) : 0), TOP - 20, fd(BT.sand, 32.3, 0.12));
  dg.warn.place(540, TOP - 20, fd(32.7, 34.9));
  dg.hailT.place(540 + Math.sin(t * 40) * 6 * (1 - sm(BT.hail, BT.hail + 0.6, t)), TOP - 40, fd(BT.hail, 37.6, 0.12));
  dg.golf.place(540, TOP - 30, fd(37.75, 39.4));
  { const k1 = fd(39.6, 41.3), k2 = fd(39.9, 41.3); const v1 = 730 * sm(39.7, 40.5, t), v2 = 500 * sm(40.0, 40.7, t); dg.e1.place(540, TOP - 50, k1); dg.e1.set(fmt(v1)); dg.e1.bar(v1 / 730); dg.e2.place(540, TOP + 210, k2); dg.e2.set(fmt(v2)); dg.e2.bar(v2 / 730); }
  dg.armor.place(540, TOP - 20, fd(BT.armor, 45.9));
  { const k = fd(46.1, 47.9); const a = toPx(cam, W(Qo.shape.mesh).add(V3(0.2, 1.4, 0))); dg.mythL.draw(a, [820, a[1] - 260], k, t); dg.myth.place(820, a[1] - 260, k, 'r');
    const k2 = fd(48.7, 51.15); const b = toPx(cam, W(Qo.shape.mesh).add(V3(-0.3, 0.6, 0))); dg.realL.draw(b, [260, b[1] - 380], k2, t); dg.real.place(260, b[1] - 380, k2, 'l');
    const k3 = fd(BT.bun2 + 0.2, 51.15); const c = toPx(cam, W(Qo.burger).add(V3(0, 0.75, 0))); dg.bunL.draw(c, [840, c[1] - 220], k3, t); dg.bun.place(840, c[1] - 220, k3, 'r'); }
}

// ---------- camera: drone path + race follow + handheld drift, punches and shakes ----------
const nz = (t, s) => Math.sin(t * 0.53 + s) * 0.5 + Math.sin(t * 1.37 + s * 2.1) * 0.3 + Math.sin(t * 3.1 + s * 3.7) * 0.14 + Math.sin(t * 7.3 + s * 1.3) * 0.06;
const PUNCH = [[BT.snap + 0.1, 2.4], [BT.off, 1.4], [14.5, 2.0], [BT.punch, 2.2], [24.7, 1.0], [BT.head, 1.4], [BT.sand, 1.2], [BT.bolt, 1.6], [BT.roof, 3.0], [39.7, 1.0], [BT.on, 1.2], [BT.armor, 1.0], [BT.myth, 1.2], [BT.bun2, 0.8]];
const SHAKE = [[BT.snap + 0.1, 0.7, 0.9], [BT.off, 0.25, 0.5], [14.5, 0.6, 2.4], [BT.punch, 0.5, 1.2], [22, 0.35, 5], [BT.sand, 0.3, 0.8], [BT.bolt, 0.5, 0.9], [BT.roof, 1.0, 1.0], [BT.hail, 0.2, 1.4]];
function setCam(cam, s, t) {
  if (s.cam === 'race') { const u = t - 17.0, carX = Q + 22 + u * 13; cam.position.set(carX + 3.4, 1.9, 6.2); cam.lookAt(carX + 0.4, 0.6, 0); }
  const a = s.set === 'Q' ? 0.015 : 0.02; cam.position.x += nz(t, 0) * a; cam.position.y += nz(t, 4) * a * 0.6; cam.position.z += nz(t, 9) * a * 0.5; cam.updateMatrixWorld();
  const r = a * 0.35; cam.rotateY(nz(t, 13) * r * 0.25); cam.rotateX(nz(t, 17) * r * 0.2); cam.rotateZ(nz(t, 21) * r * 0.5);
  for (const [t0, m, d] of SHAKE) if (t > t0 && t < t0 + d) { const e = 0.55 * m * (d > 2 ? 0.5 : Math.exp(-(t - t0) * 4.5)); cam.rotateZ(Math.sin(t * 31) * 0.016 * e); cam.rotateX(Math.cos(t * 23) * 0.012 * e); cam.position.y += Math.sin(t * 37) * 0.05 * e; }
  const punch = PUNCH.reduce((acc, [t0, m]) => acc + (t > t0 && t < t0 + 0.5 ? 0.5 * m * Math.exp(-(t - t0) * 6) * Math.sin(Math.min(1, (t - t0) * 14) * Math.PI / 2) : 0), 0);
  cam.fov = cam.fov * (1 + 0.012 * Math.sin(t * 0.37)) - punch; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }

// ---------- update / render ----------
const FOG = { M: ['#c6d2de', 40, 260], L: ['#d6e4ee', 30, 90], Q: ['#06142e', 1e4, 2e4], C: ['#c4ceda', 60, 420] };
function showSet(s, t = 0) { const { scene } = ctx; for (const [k, g] of Object.entries(sets)) g.visible = k === s; scene.background = s === 'Q' ? fx.bp : null;
  const f = FOG[s]; let col = new THREE.Color(f[0]); if (s === 'M') col = CM('#ccd6e0', '#a6b3c2', sm(BT.off, BT.fast + 0.5, t) * (1 - sm(BT.on, BT.on + 1.4, t))); if (s === 'C') col = CM('#c4ceda', '#7f8b98', sm(32.3, 34.4, t)).lerp(new THREE.Color('#6f8868'), sm(BT.andthen, BT.hail + 0.3, t));
  scene.fog.color.copy(col); scene.fog.near = f[1]; scene.fog.far = s === 'M' ? lerp(f[2], 120, sm(BT.off, BT.fast + 0.5, t) * (1 - sm(BT.on, BT.on + 1.4, t))) : f[2]; }
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1]; const on = !!prev && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1, i }; }
function updateSet(set, t, cam) { if (set === 'M') updateM(t, cam); else if (set === 'C') updateC(t, cam); else if (set === 'Q') updateQ(t); else if (set === 'L') { updateL(t); rain.L.mesh.visible = !FROZEN(t); rain.L.update(camFocus(cam, 'L', 3), fallD(t) * 0.25, 1, 0.35); } }
export function update(t) { const tr = trans(t); const { camera } = ctx; setCam(camera, tr.cur, t); updateSet(tr.cur.set, t, camera); showSet(tr.cur.set, t); updateDiagrams(t);
  fx.flash.style.opacity = Math.max(fx.flashC && tr.cur.set === 'C' ? fx.flashC : 0, sm(BT.snap + 0.08, BT.snap + 0.12, t) * (1 - sm(BT.snap + 0.12, BT.snap + 0.45, t)) * 0.5, (t > BT.roof && t < BT.roof + 0.25 ? 0.45 * (1 - (t - BT.roof) / 0.25) : 0)); }
function postFx(t, s, cam) {
  const o = { shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.16, threshold: 0.9, vig: 0.26, sat: 1.1 };
  const hit = (t0, d, amp, ca, at) => { if (t > t0 && t < t0 + d) { const u = (t - t0) / d; const q = at ? screenOf(THREE, cam, at, 1) : { x: 0.5, y: 0.5 }; o.shock = [q.x, q.y, u * 1.1, amp * (1 - u)]; o.ca = Math.max(o.ca, ca * (1 - u)); } };
  if (s === 'L') { hit(BT.snap + 0.11, 0.7, 0.05, 0.016, V3(L + LD.x, 0, LD.z)); o.vig = 0.3; }
  else if (s === 'M') { hit(BT.off, 0.6, 0.025, 0.008); hit(14.5, 0.7, 0.03, 0.012); hit(BT.punch, 0.6, 0.03, 0.01); if (t > 14.4 && t < 31) { o.sat = 1.0; o.vig = 0.34; } if (t > BT.on) { o.sat = 1.14; o.bloom = 0.22; } }
  else if (s === 'C') { o.vig = lerp(0.28, 0.44, sm(32.3, 34.4, t)); hit(BT.roof, 0.8, 0.045, 0.02, car.roofHit ?? null); if (t > BT.bolt && t < BT.bolt + 0.4) { o.bloom = 0.4; o.threshold = 0.7; } }
  else { o.bloom = 0.26; o.threshold = 0.8; o.vig = 0.36; }
  return o; }
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = ''; const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  if (tr.on) { const tp = tr.prev.end - 1e-3; shotCamera(camB, [tr.prev], tp); camB.far = 2400; camB.updateProjectionMatrix(); setCam(camB, tr.prev, tp); camB.updateMatrixWorld();
    drawB = () => { updateSet(tr.prev.set, tp, camB); showSet(tr.prev.set, tp); renderer.render(scene, camB); updateSet(tr.cur.set, t, camera); }; }
  const o = postFx(t, tr.cur.set, camera);
  post.frame({ drawA: () => { showSet(tr.cur.set, t); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...o });
}
