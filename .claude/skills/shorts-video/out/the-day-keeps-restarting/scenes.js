// The Day Keeps Restarting... And He Found Out Why. L9 stick man standard + L10 drone camera + real models.
// Hook twist = VHS REWIND: the whole city freezes mid-bite at 3:07 and rewinds like a tape (new; not growth, not bullet-time).
// Story: time loop -> detective -> clues -> tower climb -> the cause is a (real) pigeon on the minute hand -> 3:08 -> it lands
// on his alarm clock and the tape rewinds again (loops into frame 1).
// Sets: C city + clock tower + power plant (0), A apartment (300), T tower shaft (600), I lab + watch shop (-300).
import * as THREE from 'three';
import { makeStickMan, POSE } from '/engine/kit/stickman.js';
import { toon, outline } from '/engine/kit/toon.js';
import { shotCamera } from '/engine/camera.js';
import { makePost, screenOf } from '/engine/kit/post.js';
import { makeDiagram, toPx, fmt, C as DC } from '/engine/kit/diagram.js';
import { makeSkyDome, makeRidges } from '/engine/kit/nature.js';
import { loadModel, loadAnimated } from '/engine/kit/models.js';
import { smooth } from '/engine/kit/smooth.js';
import { makeClockTower, makeClockFace, makeTowerShaft } from '/engine/kit/clock.js';
import { makeRewind } from '/engine/kit/rewind.js';
import { gait, sitStand, climb, blendPose } from '/engine/kit/gait.js';
import { makeFxOverlay } from '/engine/kit/fxoverlay.js';
import { dress } from '/engine/kit/outfits.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// the animation is authored on the first voice take (DUR0); the final voice is mapped onto it per spoken line
const DUR0 = 54.4; export const duration = 56.27;
const WN = [0.0, 2.307, 2.979, 4.557, 5.492, 6.223, 6.495, 7.71, 8.165, 9.42, 9.956, 10.339, 10.798, 12.648, 13.292, 14.794, 15.014, 16.11, 16.854, 18.033, 18.466, 19.193, 19.531, 20.308, 20.705, 21.392, 21.755, 22.511, 22.946, 23.7, 24.124, 25.139, 25.877, 26.902, 27.155, 29.049, 29.458, 30.704, 31.092, 31.867, 32.288, 33.72, 34.797, 35.358, 35.583, 36.646, 36.856, 38.134, 38.535, 39.383, 40.04, 41.344, 41.802, 42.831, 43.841, 44.663, 45.741, 47.226, 47.482, 48.4, 48.619, 50.02, 50.756, 51.388, 51.633, 52.727, 53.183, 54.469, 56.224];
const WO = [0.0, 2.35, 2.7, 4.262, 5.062, 5.828, 6.09, 7.333, 7.683, 8.862, 9.212, 9.627, 9.977, 11.892, 12.392, 13.99, 14.218, 15.316, 16.016, 17.186, 17.536, 18.298, 18.583, 19.421, 19.771, 20.454, 20.804, 21.664, 22.014, 22.789, 23.139, 24.178, 24.828, 25.841, 26.105, 27.96, 28.31, 29.539, 29.889, 30.708, 31.058, 32.496, 33.296, 33.872, 34.121, 35.283, 35.523, 36.803, 37.153, 38.012, 38.612, 39.949, 40.299, 41.359, 42.159, 43.083, 44.083, 45.518, 45.754, 46.681, 46.897, 48.223, 48.923, 49.575, 49.814, 50.911, 51.261, 52.645, 54.4];
const pl = (x, A, B) => { if (x <= A[0]) return B[0] + x - A[0]; for (let i = 1; i < A.length; i++) if (x <= A[i]) return B[i - 1] + (B[i] - B[i - 1]) * (x - A[i - 1]) / (A[i] - A[i - 1]); return B[B.length - 1] + x - A[A.length - 1]; };
const W = (t) => pl(t, WN, WO), U = (t) => pl(t, WO, WN); // new voice time -> authored time, and back
export const vo = [];
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const P = (x, y, z, lx, ly, lz) => ({ pos: [x, y, z], look: [lx, ly, lz] });

// ---------- beats (voice.wav seconds) ----------
const BT = { bong: 2.0, rew: 2.6, wake: 5.06, write: 7.68, gone: 9.21, mem: 9.98, sand: 12.39, inv: 16.02, sci: 17.54, toast: 18.58, watch: 19.77, cuckoo: 20.8, plant: 22.01, tues: 23.14,
  chime: 26.1, feather: 28.31, sound: 29.89, before: 31.06, skip: 34.12, climb: 35.52, two: 37.15, sees: 38.61, cause: 40.3, pigeon: 42.16, crumbs: 44.08, eight: 45.75, first: 46.9, morning: 48.92, newday: 49.81, hears: 51.26, coo: 52.95 };
const OFF = { C: 0, A: 300, T: 600, I: -300 };
// clock tower (city-local): w 10, h 58 -> numbers from makeClockTower
const TW = V3(-14, 0, -44), FACE = V3(-14, 50.74, -38.34), FR = 3.8, LEDGE_Y = 45.72, LEDGE_Z = -37.15;
const CHAIR = V3(-0.15, 0.16, -5.2), TABLE = V3(0.55, 0.16, -5.2), STACK = V3(1.5, 0.16, -6.15), PLANT = V3(-200, 0, 40);
// apartment-local
const BED = V3(-1.75, 0, -1.35), NSTAND = V3(-2.62, 0, -2.12), DESKC = V3(2.55, 0, 0.3), BOARD = V3(2.97, 1.72, 0.15);

// tower clock: minutes past 3 PM (hands), driven by the story
function clk(t) {
  if (t < 2.0) return 6.93 + t * 0.035; if (t < 2.6) return 7; if (t < 4.6) return 7 - (t - 2.6) ** 2 * 90;
  if (t < 26.1) return 6.4; if (t < 28.3) return 6.4 - (t - 26.1) ** 1.6 * 70;
  if (t < 32.9) return 6 + sm(29.75, 32.6, t) * 0.97; if (t < 38.4) return 5.0 + (t - 32.9) * 0.06;
  if (t < 40.0) return 6.6 + (t - 38.4) * 0.22; if (t < 45.0) return lerp(6.95, 6.55, sm(40.0, 41.6, t)) + (t > 41.6 ? Math.sin(t * 2.6) * 0.04 : 0);
  if (t < BT.eight) return lerp(6.55, 7.0, sm(45.0, 45.55, t)); return 8 + Math.max(0, t - 46) * 0.01 - 0.12 * Math.exp(-(t - BT.eight) * 9) * Math.cos((t - BT.eight) * 40); }
// ambient world time: runs backwards in the rewinds (cars, walkers, clouds, people), pauses in the freeze
const RATE = (t) => (t > 2.05 && t < 2.6 ? 0 : t >= 2.6 && t < 4.6 ? -7 : t > 40.0 && t < 45.0 ? -2.2 * sm(40.0, 40.8, t) * (1 - sm(44.6, 45.0, t)) : t > 53.35 ? -7 : 1);
const ADT = 0.01, ATAB = (() => { const n = Math.ceil(DUR0 / ADT) + 2, a = new Float32Array(n); for (let i = 1; i < n; i++) a[i] = a[i - 1] + RATE(i * ADT) * ADT; return a; })();
const amb = (t) => { const i = Math.max(0, Math.min(ATAB.length - 2, Math.floor(t / ADT))), k = t / ADT - i; return 40 + lerp(ATAB[i], ATAB[i + 1], k); };
const VHS = (t) => Math.max(sm(2.55, 2.75, t) * (1 - sm(4.35, 4.6, t)), sm(8.95, 9.05, t) * (1 - sm(9.3, 9.45, t)) * 0.9, sm(53.3, 53.8, t));

// ---------- shots (set-local keys; drone flights, the camera never parks) ----------
const SH = (set, start, end, fov, keys, extra = {}) => { const o = OFF[set]; const k = keys.map((q) => ({ pos: [q.pos[0] + o, q.pos[1], q.pos[2]], look: [q.look[0] + o, q.look[1], q.look[2]] }));
  return { set, start, end, move: 'drone', fov, from: k[0], via: k.slice(1, -1), to: k[k.length - 1], ...extra, bank: Math.min(0.06, (extra.bank ?? 0.1) * 0.45) }; };
const HAND4 = (() => { const a = -6.55 / 60 * Math.PI * 2, L = FR * 0.82 * 0.6; return V3(FACE.x - Math.sin(a) * L, FACE.y + Math.cos(a) * L, FACE.z + 0.63); })();
const SHOTS = [
  // hook: the clock face at 3:06, drone dives down over the rooftops to him at the café, mid-bite
  SH('C', 0, 1.05, 46, [P(-13.2, 51.2, -25.5, -14, 50.74, -38.34), P(-13.4, 51.0, -27.2, -14, 50.74, -38.34)]),
  SH('C', 1.05, 2.55, 46, [P(-13.4, 51.0, -27.2, -14, 50.74, -38.34), P(-10, 40, -18, -6, 18, -9), P(-3, 9, 1.5, 0, 1.5, -5.2), P(2.0, 1.5, -1.5, 0.3, 1.1, -5.2)], { noT: true }),
  // freeze + REWIND: the drone flies the dive backwards, up to the clock spinning back
  SH('C', 2.55, 4.6, 46, [P(2.0, 1.5, -1.5, 0.3, 1.1, -5.2), P(-2, 6.5, 3, 0, 2.2, -5.2), P(-9, 32, -12, -12, 42, -36), P(-13.4, 50.6, -29.5, -14, 50.7, -38.34)], { noT: true }),
  // wakes up at 7:00
  SH('A', 4.6, 7.5, 50, [P(1.3, 1.75, 2.2, -1.5, 0.95, -1.35), P(0.3, 1.5, 1.35, -1.7, 1.0, -1.35), P(-0.5, 1.4, 0.75, -1.9, 1.05, -1.35)]),
  // writes 3:07 on his hand... gone. Only his memory.
  SH('A', 7.5, 12.2, 44, [P(1.0, 1.6, -1.6, 2.1, 1.0, 0.3), P(1.4, 1.5, -1.75, 2.2, 1.05, 0.3), P(1.7, 1.55, -1.8, 2.1, 1.2, 0.3), P(1.5, 1.62, -1.7, 2.0, 1.3, 0.3)]),
  // 200 sandwiches: rise up the stack
  SH('C', 12.2, 15.9, 46, [P(3.4, 1.3, -1.3, 0.6, 1.1, -5.5), P(3.7, 5, -0.5, 1.3, 6, -6.1), P(3.1, 11.5, 0.7, 1.5, 12, -6.15), P(2.5, 17.5, 1.7, 1.5, 15.5, -6.15)]),
  // the detective board
  SH('C', 15.9, 17.45, 46, [P(3.6, 1.55, -1.6, 6.6, 1.2, -4.6), P(3.4, 1.5, -1.9, 5.9, 1.2, -4.6), P(3.1, 1.5, -2.2, 5.1, 1.25, -4.6)]),
  // suspect 1: the scientist (making toast)
  SH('I', 17.45, 19.6, 46, [P(1.7, 1.9, 2.0, 0.45, 1.4, -1.5), P(1.2, 1.78, 1.3, 0.45, 1.45, -1.6), P(0.8, 1.72, 0.8, 0.4, 1.5, -1.6)]),
  // suspect 2: the watch guy (cuckoo clocks)
  SH('I', 19.6, 21.85, 46, [P(2.4, 1.8, 44.2, 0, 1.7, 37.8), P(1.3, 1.78, 43.0, -0.2, 1.8, 37.6), P(0.4, 1.8, 42.0, -0.3, 1.9, 37.5)]),
  // suspect 3: the power plant (closed on Tuesdays)
  SH('C', 21.85, 24.6, 50, [P(-186, 4.5, 74, -200, 10, 40), P(-193, 3.0, 64, -200, 6, 45), P(-197.8, 2.4, 57.8, -200, 2.6, 48)]),
  // clue 1: the clock tower chimes backwards
  SH('C', 24.6, 28.1, 46, [P(-2, 49, -21, -14, 51, -38.34), P(-12, 53.5, -19.5, -14, 51.5, -38.34), P(-25, 50.5, -23, -14, 51, -38.34)]),
  // clue 2: a feather on his shoulder
  SH('A', 28.1, 29.75, 40, [P(0.7, 1.7, 1.3, -1.85, 1.25, -1.35), P(0.4, 1.65, 0.95, -1.8, 1.3, -1.35), P(0.1, 1.6, 0.65, -1.75, 1.35, -1.35)]),
  // clue 3: a sound, right before 3:07 -> tilt up to the belfry
  SH('C', 29.75, 32.9, 46, [P(2.2, 1.25, -2.4, 0.2, 1.3, -5.2), P(1.2, 2.3, -1.5, -0.8, 4.2, -6.5), P(-1.4, 5.5, 1.6, -14, 47, -40)]),
  // this time... he skips the sandwich and runs
  SH('C', 32.9, 35.45, 48, [P(1.8, 1.4, -2.0, -0.2, 1.0, -5.2), P(0.2, 1.5, -2.2, -1.8, 1.0, -5.0), P(-3.2, 1.7, -1.9, -5.4, 1.1, -5.0), P(-8.0, 2.4, -1.6, -11, 6, -14)]),
  // climbs the clock tower (two minutes left)
  SH('T', 35.45, 38.4, 52, [P(-1.6, 12.7, 2.4, 1.5, 13.9, -3.0), P(2.6, 15.0, 2.0, 1.6, 15.6, -3.0), P(3.1, 19.0, -0.3, 1.4, 16.6, -3.1)]),
  // out on the ledge: the pigeon lands on the minute hand and drags the day back
  SH('C', 38.4, 41.5, 48, [P(-8.5, 46.6, -30.5, -15.5, 46.6, -37.2), P(-9.0, 47.0, -30.2, -14.2, 47.4, -37.5), P(-12.0, 48.6, -30.6, -13.6, 50.5, -38), P(-14.6, 50.2, -31.6, -13.4, 51.8, -38)]),
  // ...was a pigeon
  SH('C', 41.5, 43.95, 40, [P(HAND4.x - 1.5, HAND4.y + 0.5, HAND4.z + 2.3, HAND4.x - 0.1, HAND4.y + 0.4, HAND4.z), P(HAND4.x - 1.1, HAND4.y + 0.5, HAND4.z + 2.0, HAND4.x - 0.1, HAND4.y + 0.42, HAND4.z), P(HAND4.x - 0.7, HAND4.y + 0.5, HAND4.z + 1.75, HAND4.x - 0.1, HAND4.y + 0.44, HAND4.z)]),
  // breadcrumb trail -> 3:08, pull back over the city moving forward again
  SH('C', 43.95, 48.6, 46, [P(-9.6, 47.3, -32.4, -12.6, 46.7, -37.3), P(-8, 49, -29, -12, 47.6, -37.6), P(-1, 54, -16, -12, 47.5, -38), P(13, 64, 6, -10, 41, -38)]),
  // next morning, a brand new day
  SH('A', 48.6, 51.15, 50, [P(1.4, 1.75, 2.1, -1.6, 1.0, -1.4), P(0.5, 1.55, 1.4, -1.8, 1.1, -1.5), P(-0.2, 1.45, 0.9, -1.9, 1.15, -1.6)]),
  // then he hears it: the pigeon on his alarm clock... rewind
  SH('A', 51.15, DUR0, 46, [P(-1.6, 1.45, 0.6, -2.2, 0.95, -1.9), P(-2.2, 1.25, -0.2, -2.55, 0.88, -2.05), P(-2.45, 1.12, -0.7, -2.6, 0.84, -2.12)]),
];
export const shots = SHOTS.map((s) => ({ ...s, start: U(s.start), end: U(s.end) }));

// ---------- helpers ----------
let fxo, ctx, sets = {}, post, camB, D, dg = {}, fx = {}, hero, city = {}, apt = {}, lab = {}, shop = {}, plant = {}, shaft, tower, pig = {}, vhs, walkers = [], cars = [];
const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), SV = new THREE.Vector3();
function canvasTex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); t.anisotropy = 8; return t; }
function lights(G, key = '#fff1d6', ki = 2.4, sky = '#d6ecff', grd = '#6f7b5c', hi = 1.25, at = [6, 10, 7]) {
  const d = new THREE.DirectionalLight(key, ki); d.position.set(...at); G.add(d); G.add(d.target); const h = new THREE.HemisphereLight(sky, grd, hi); G.add(h); return { d, h }; }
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
function ik(dx, dy, bend = 1) { const l1 = 0.31, l2 = 0.3, d = Math.min(l1 + l2 - 1e-3, Math.max(0.05, Math.hypot(dx, dy)));
  const base = Math.atan2(dx, -dy), c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), off = Math.acos(Math.max(-1, Math.min(1, c)));
  const a0 = base - bend * off, c2 = (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2); return [a0, bend * (Math.PI - Math.acos(Math.max(-1, Math.min(1, c2))))]; }
// reach a set-local target with an arm from a hero state {x, gy, z, psi, b}
function reach(s, tx, ty, tz, bend = -1) { const r = s.psi - Math.PI / 2, dx = tx - s.x, dz = tz - s.z; const lx = dx * Math.cos(r) - dz * Math.sin(r); return ik(lx, ty - (s.gy + s.b.y + 0.56), bend); }
const handW = (r, side) => { r.w.updateMatrixWorld(true); const h = r.hands?.[side] ?? [0, 1, 0]; return r.g.localToWorld(V3(h[0], h[1], h[2])); };
const toSet = (set, v) => v.sub(V3(OFF[set], 0, 0));
// sandwich: one merged vertex-coloured geometry (bread, crust, lettuce, cheese, ham, tomato) for the hero's and the stack
function sandwichGeo() { const parts = []; const col = (g, c) => { const n = g.attributes.position.count, cc = new THREE.Color(c), a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([cc.r, cc.g, cc.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); if (g.attributes.uv) g.deleteAttribute('uv'); return g; };
  const slice = (y) => { const s = new THREE.Shape(); s.moveTo(-0.09, -0.07); s.lineTo(0.09, -0.07); s.lineTo(0.09, 0.04); s.bezierCurveTo(0.09, 0.1, 0.0, 0.1, 0.0, 0.07); s.bezierCurveTo(0.0, 0.1, -0.09, 0.1, -0.09, 0.04); s.lineTo(-0.09, -0.07);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.022, bevelEnabled: true, bevelSize: 0.007, bevelThickness: 0.006, bevelSegments: 2, curveSegments: 8 }).rotateX(-Math.PI / 2).translate(0, y, 0); g.clearGroups(); parts.push(col(g.toNonIndexed(), '#f1c27a'));
    const cr = new THREE.ExtrudeGeometry(s, { depth: 0.024, bevelEnabled: false, curveSegments: 8 }).scale(1.06, 1.06, 1).rotateX(-Math.PI / 2).translate(0, y - 0.002, 0); cr.clearGroups(); parts.push(col(cr.toNonIndexed(), '#b8742e')); };
  slice(0); slice(0.072);
  const lt = new THREE.CylinderGeometry(0.115, 0.115, 0.012, 18).scale(1, 1, 0.82).translate(0, 0.036, 0); const p = lt.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)); p.setY(i, p.getY(i) + Math.sin(a * 9) * 0.006 * (Math.hypot(p.getX(i), p.getZ(i)) > 0.1 ? 1 : 0)); } parts.push(col(lt.toNonIndexed(), '#6cc24a'));
  parts.push(col(new THREE.BoxGeometry(0.2, 0.01, 0.17).rotateY(0.3).translate(0, 0.048, 0).toNonIndexed(), '#ffd23a'));
  parts.push(col(new THREE.CylinderGeometry(0.1, 0.1, 0.01, 16).scale(1, 1, 0.8).translate(-0.01, 0.058, 0).toNonIndexed(), '#f2a0a8'));
  parts.push(col(new THREE.CylinderGeometry(0.045, 0.045, 0.012, 14).translate(0.04, 0.066, 0.02).toNonIndexed(), '#e8433a'));
  parts.forEach((g) => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); });
  const g = mergeGeometries(parts); g.computeVertexNormals(); return g; }
const SANDN = (t) => Math.floor(200 * Math.min(1, Math.max(0, (t - 12.45) / 2.8)));
const SANDM = () => toon(THREE, '#ffffff', { vertexColors: true });

// ---------- setup ----------
export async function setup(c) {
  ctx = c; window.__ctx = c; const { scene, renderer, camera } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; camera.far = 2400; camera.updateProjectionMatrix();
  scene.fog = new THREE.Fog('#c9d6e4', 80, 520);
  for (const [k, x] of Object.entries(OFF)) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  fx.sandGeo = sandwichGeo();
  buildCity(); buildPlant(); buildApartment(); buildShaft(); buildLab(); buildShop(); buildHero(); buildDiagrams(); buildOverlays(); buildExtras();
  await addModels();
  post = makePost(THREE, renderer, { bloom: 0.16, threshold: 0.9 }); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 2400);
  let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = []; } }); // SFX come from sfx.wav
}

// ---------- C: city street, café, clock tower, aerial blocks ----------
function facadeTex(kind) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, 512, 512);
  const glass = (gx, gy2, w, h, lit, seed) => { const g = x.createLinearGradient(gx, gy2, gx + w * 0.6, gy2 + h); g.addColorStop(0, lit ? '#fff0b8' : '#cfe6ff'); g.addColorStop(0.45, lit ? '#ffd27a' : '#7fa8d8'); g.addColorStop(1, lit ? '#f0a848' : '#3d5f94'); x.fillStyle = g; x.fillRect(gx, gy2, w, h);
    if (!lit) { x.fillStyle = 'rgba(255,255,255,0.35)'; x.beginPath(); x.moveTo(gx + w * 0.15, gy2 + h); x.lineTo(gx + w * 0.45, gy2); x.lineTo(gx + w * 0.6, gy2); x.lineTo(gx + w * 0.3, gy2 + h); x.fill(); }
    if (H(seed, 3) > 0.6) { x.fillStyle = 'rgba(240,235,220,0.8)'; x.fillRect(gx, gy2, w, h * (0.2 + H(seed, 4) * 0.4)); } };
  if (kind === 0) { for (let r = 0; r < 8; r++) { x.fillStyle = '#e4e0d8'; x.fillRect(0, r * 64 + 52, 512, 6); for (let q = 0; q < 8; q++) { const gx = q * 64 + 12, gy2 = r * 64 + 10; x.fillStyle = '#9a968e'; x.fillRect(gx - 3, gy2 - 3, 46, 46); glass(gx, gy2, 40, 40, H(r + 3, q * 7) > 0.75, r * 8 + q); x.fillStyle = '#9a968e'; x.fillRect(gx + 19, gy2, 2, 40); x.fillStyle = '#cfcac0'; x.fillRect(gx - 5, gy2 + 42, 50, 5); } } }
  else if (kind === 1) { for (let i = 0; i < 2600; i++) { x.fillStyle = `rgba(150,110,90,${0.05 + H(i, 1) * 0.08})`; x.fillRect(H(i, 2) * 512, H(i, 3) * 512, 10, 4); }
    for (let r = 0; r < 8; r++) { for (let q = 0; q < 6; q++) { const gx = q * 85 + 16, gy2 = r * 64 + 14; x.fillStyle = '#6a5a52'; x.fillRect(gx - 4, gy2 - 4, 32, 42); glass(gx, gy2, 24, 34, H(q, r + 30) > 0.7, r * 6 + q); }
      x.fillStyle = 'rgba(80,70,64,0.85)'; for (let q = 0; q < 3; q++) if (H(q, r + 50) > 0.45) { const bx = q * 170 + 20; x.fillRect(bx, r * 64 + 50, 130, 6); for (let k = 0; k < 9; k++) x.fillRect(bx + k * 16, r * 64 + 38, 3, 12); } } }
  else { x.fillStyle = '#3a3f4a'; x.fillRect(0, 0, 512, 512); for (let q = 0; q < 4; q++) { glass(q * 128 + 10, 150, 108, 330, H(q, 7) > 0.4, q); x.fillStyle = '#dfe4ea'; x.fillRect(q * 128 + 62, 150, 4, 330); }
    for (let q = 0; q < 4; q++) { x.fillStyle = '#ffffff'; x.font = 'bold 34px sans-serif'; x.fillText(['BAKERY', 'SHOP', 'BANK', 'DELI', 'BOOKS', 'PIZZA'][Math.floor(H(q, 12) * 6)], q * 128 + 10, 50); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; return t; }
function boxGeo(w, h, d) { const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv; const dims = [[d, h], [d, h], [0, 0], [0, 0], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; const [fw, fh] = dims[f]; if (!fw) uv.setXY(i, 0.004, 0.996); else uv.setXY(i, uv.getX(i) * fw / 4, uv.getY(i) * fh / 4); } g.translate(0, h / 2, 0); return g; }
const ni = (g) => (g.index ? g.toNonIndexed() : g);
function buildCity() {
  const G = sets.C; const lt = lights(G, '#ffe4c0', 2.55, '#cfe2ff', '#8a7a64', 1.2, [40, 70, 35]); city.sun = lt; const s = lt.d; s.castShadow = true; s.shadow.mapSize.set(4096, 4096); s.shadow.bias = -0.0005; s.shadow.normalBias = 0.05; Object.assign(s.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 5, far: 220 });
  city.sky = makeSkyDome(THREE, { r: 1200, sun: [0.5, 0.35, -0.8], zenith: '#2f6cd2', horizon: '#cfe4f6', warm: '#ffd6a0', cover: 0.5 }); G.add(city.sky);
  G.add(makeRidges(THREE, { cx: 0, cz: -40, r0: 260, r1: 700, h: 120, haze: '#c6d2de', seed: 7, na: 300, nr: 36, freq: 0.006 }));
  const asph = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#4c525c'; x.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { x.fillStyle = `rgba(${H(i, 1) > 0.5 ? '255,255,255' : '0,0,0'},${0.04 + H(i, 2) * 0.06})`; x.fillRect(H(i, 3) * w, H(i, 4) * h, 2, 2); }
    x.fillStyle = '#f2d35a'; for (let i = 0; i < 4; i++) x.fillRect(i * 128 + 20, h / 2 - 5, 70, 10); x.fillStyle = '#e8ecf2'; x.fillRect(0, 26, w, 6); x.fillRect(0, h - 32, w, 6); }, [16, 1]);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(200, 8).rotateX(-Math.PI / 2), new THREE.MeshPhongMaterial({ map: asph, shininess: 30, specular: '#556070' })); road.position.y = 0.01; road.receiveShadow = true; G.add(road);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(8, 40).rotateX(-Math.PI / 2), toon(THREE, '#565c66')); side.position.set(-14, 0.012, -24); side.receiveShadow = true; G.add(side);
  const walkT = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#d2cfc8'; x.fillRect(0, 0, w, h); x.strokeStyle = '#a5a29a'; x.lineWidth = 4; for (let i = 0; i <= 4; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, h); x.stroke(); x.beginPath(); x.moveTo(0, i * 64); x.lineTo(w, i * 64); x.stroke(); } }, [66, 1]);
  for (const sz of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(200, 0.16, 3).translate(0, 0.08, 0), toon(THREE, '#ffffff', { map: walkT })); w.position.z = sz * 5.5; w.receiveShadow = true; G.add(w);
    const curb = new THREE.Mesh(new THREE.BoxGeometry(200, 0.18, 0.2).translate(0, 0.09, 0), toon(THREE, '#ebe7df')); curb.position.z = sz * 4.05; G.add(curb); }
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(900, 900).rotateX(-Math.PI / 2), toon(THREE, '#7d838c')); ground.position.y = -0.02; ground.receiveShadow = true; G.add(ground);
  const plz = new THREE.Mesh(new THREE.CircleGeometry(15, 48).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#d9cdb4'; x.fillRect(0, 0, w, h); x.strokeStyle = '#b8aa8e'; x.lineWidth = 3; for (let r = 30; r < 256; r += 26) { x.beginPath(); x.arc(256, 256, r, 0, 7); x.stroke(); } }) })); plz.position.set(TW.x, 0.015, TW.z); plz.receiveShadow = true; G.add(plz);
  // buildings: street rows (gaps for the café and the side street to the tower), near row, aerial fill blocks
  const kinds = [facadeTex(0), facadeTex(1), facadeTex(2)]; const cols = ['#ffffff', '#f3efe6', '#e9e2d4', '#dfe4ea', '#f2e0d2', '#e6efe8', '#f4d8c4', '#d8e4f2'];
  const groups = new Map(); const add = (k, col, geo) => { const key = k + col; if (!groups.has(key)) groups.set(key, { k, col, geos: [] }); groups.get(key).geos.push(geo); };
  const trim = [], aw = [], roofBits = [];
  const skip = (a, b, gaps) => gaps.find(([g0, g1]) => b > g0 && a < g1);
  for (const row of [0, 1, 2]) { let x = -95, i = 0; while (x < 95) { const w = 5 + H(i, row + 1) * 4, d = 6 + H(i, row + 3) * 3; const g = skip(x, x + w, row === 2 ? [] : row === 0 ? [[-18.5, -9.5], [-4.2, 4.2]] : [[-18.5, -9.5]]); if (g) { x = g[1] + 0.2; i++; continue; }
      const hgt = row === 1 ? 12 + H(i, 6) ** 1.5 * 14 : 6 + H(i, row + 5) ** 1.5 * 9; const z = row === 0 ? -7 - d / 2 : row === 1 ? -22 : 7 + d / 2; const col = cols[Math.floor(H(i, row + 7) * cols.length)];
      const pod = boxGeo(w, 3.2, d); pod.translate(x + w / 2, 0, z); add(2, col, pod); const up = boxGeo(w - 0.2, hgt - 3.2, d - 0.3); up.translate(x + w / 2, 3.2, z + (row === 2 ? 0.1 : -0.1)); add(H(i, row + 9) > 0.45 ? 0 : 1, col, up);
      const lip = new THREE.BoxGeometry(w + 0.25, 0.25, d + 0.25); lip.translate(x + w / 2, hgt, z); trim.push(lip); const cor = new THREE.BoxGeometry(w + 0.1, 0.18, 0.3); cor.translate(x + w / 2, 3.25, z + (row === 2 ? -d / 2 - 0.1 : d / 2 + 0.1)); trim.push(cor);
      if (row !== 1) { const a = new THREE.BoxGeometry(w * 0.8, 0.08, 1.4); a.rotateX(row === 2 ? -0.35 : 0.35); a.translate(x + w / 2, 2.95, z + (row === 2 ? -d / 2 - 0.6 : d / 2 + 0.6)); aw.push([a, Math.floor(H(i, 11) * 5)]); }
      if (H(i, 21 + row) > 0.5) { const ac = new THREE.BoxGeometry(1.2, 0.8, 1); ac.translate(x + w * 0.3, hgt + 0.5, z); roofBits.push(ac); }
      x += w + 0.15; i++; } }
  for (let gx = -170; gx <= 170; gx += 24) for (let gz = -180; gz <= 90; gz += 24) { if (gz > -30 && gz < 18 && Math.abs(gx) < 110) continue; if (Math.hypot(gx - TW.x, gz - TW.z) < 20) continue; if (gx < -150 && gz > 0) continue;
    for (let k = 0; k < 2; k++) { const w = 8 + H(gx + k, gz) * 5, d = 8 + H(gz, gx + k) * 6, hgt = 9 + H(gx * 3 + k, gz * 7) ** 2 * 40; const geo = boxGeo(w, hgt, d); geo.translate(gx + (k ? 5 : -5), 0, gz); add(H(gx, gz + k) > 0.5 ? 1 : 0, cols[Math.floor(H(gx + k, gz * 3) * cols.length)], geo);
      const lip = new THREE.BoxGeometry(w + 0.3, 0.3, d + 0.3); lip.translate(gx + (k ? 5 : -5), hgt, gz); trim.push(lip); if (H(gx, gz * 2 + k) > 0.4) { const tk = new THREE.CylinderGeometry(1, 1, 2, 12); tk.translate(gx + (k ? 5 : -5) + 1.5, hgt + 1.2, gz - 1); roofBits.push(tk); } } }
  for (const { k, col, geos } of groups.values()) { const m = new THREE.Mesh(mergeGeometries(geos), toon(THREE, col, { map: kinds[k] })); m.castShadow = true; m.receiveShadow = true; G.add(m); }
  const tm = new THREE.Mesh(mergeGeometries(trim), toon(THREE, '#d7d2c8')); tm.castShadow = true; G.add(tm);
  const rb = new THREE.Mesh(mergeGeometries(roofBits.map(ni)), toon(THREE, '#9aa0a8')); rb.castShadow = true; G.add(rb);
  const awc = ['#e8433a', '#2a9d8f', '#f4a261', '#3a6ea8', '#e9c46a']; for (let c2 = 0; c2 < 5; c2++) { const gs = aw.filter((a) => a[1] === c2).map((a) => a[0]); if (!gs.length) continue;
    const stripe = canvasTex(128, 32, (x, w, h) => { x.fillStyle = awc[c2]; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(255,255,255,0.9)'; for (let k = 0; k < 8; k += 2) x.fillRect(k * 16, 0, 16, h); }, [4, 1]);
    const m = new THREE.Mesh(mergeGeometries(gs), toon(THREE, '#ffffff', { map: stripe })); m.castShadow = true; outline(THREE, m, 0.03); G.add(m); }
  // café: storefront with warm interior, sign, awning, two tables
  const cafe = new THREE.Mesh(boxGeo(8, 8.5, 7), toon(THREE, '#f4e3c8', { map: kinds[0] })); cafe.position.set(0, 0, -10.5); cafe.castShadow = cafe.receiveShadow = true; G.add(cafe);
  const shopT = canvasTex(1024, 384, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#ffe2a8'); g.addColorStop(1, '#c98a4a'); x.fillStyle = g; x.fillRect(0, 0, w, h); for (let k = 0; k < 5; k++) { x.fillStyle = 'rgba(255,250,220,0.9)'; x.beginPath(); x.arc(110 + k * 200, 60, 26, 0, 7); x.fill(); }
    x.fillStyle = '#3a2a20'; x.fillRect(0, h - 120, w, 120); for (let k = 0; k < 9; k++) { x.fillStyle = ['#f4c27a', '#e0915a', '#fff0d0'][k % 3]; x.beginPath(); x.arc(80 + k * 50, h - 128, 18, Math.PI, 0); x.fill(); }
    x.fillStyle = '#2b2b2b'; x.fillRect(620, 90, 300, 150); x.fillStyle = '#fff'; x.font = '700 34px Georgia'; x.fillText('MENU', 700, 140); x.font = '26px Georgia'; x.fillText('Sandwich ....... 3.07', 640, 190);
    x.fillStyle = 'rgba(255,255,255,0.25)'; x.beginPath(); x.moveTo(60, h); x.lineTo(260, 0); x.lineTo(340, 0); x.lineTo(140, h); x.fill(); x.strokeStyle = '#1e2a24'; x.lineWidth = 18; x.strokeRect(0, 0, w, h); x.fillStyle = '#1e2a24'; x.fillRect(w / 2 - 9, 0, 18, h); });
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(6.5, 2.45), new THREE.MeshBasicMaterial({ map: shopT })); glass.position.set(0, 1.6, -6.98); G.add(glass);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(4, 0.8), toon(THREE, '#ffffff', { map: canvasTex(512, 102, (x, w) => { x.fillStyle = '#2b4a3a'; x.fillRect(0, 0, w, 102); x.fillStyle = '#ffe9b8'; x.font = '900 70px Georgia'; x.textAlign = 'center'; x.fillText('CAFÉ', w / 2, 76); }) })); sign.position.set(0, 3.65, -6.95); G.add(sign);
  const awn = new THREE.Mesh(new THREE.BoxGeometry(7, 0.08, 1.6).rotateX(0.35), toon(THREE, '#ffffff', { map: canvasTex(128, 32, (x, w, h) => { x.fillStyle = '#2b4a3a'; x.fillRect(0, 0, w, h); x.fillStyle = '#f6eedb'; for (let k = 0; k < 8; k += 2) x.fillRect(k * 16, 0, 16, h); }, [4, 1]) })); awn.position.set(0, 2.95, -6.3); outline(THREE, awn, 0.03); awn.castShadow = true; G.add(awn);
  const table = (p) => { const t = new THREE.Group(); t.position.copy(p); G.add(t); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.04, 32).translate(0, 0.74, 0), toon(THREE, '#f2f2ee')); outline(THREE, top, 0.012); top.castShadow = true; t.add(top);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.72, 10).translate(0, 0.36, 0), toon(THREE, '#2a2c30')); t.add(leg); const ft = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.03, 20), toon(THREE, '#2a2c30')); t.add(ft);
    const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.11, 0.015, 24).translate(0, 0.77, 0), toon(THREE, '#ffffff')); outline(THREE, plate, 0.006); t.add(plate);
    const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.032, 0.08, 16).translate(-0.2, 0.8, 0.15), toon(THREE, '#fafafa')); outline(THREE, cup, 0.005); t.add(cup); return t; };
  table(TABLE); table(V3(3.2, 0.16, -5.3));
  // hero's sandwich + the 200 stack (instanced, with an instanced ink hull)
  city.sand = new THREE.Mesh(fx.sandGeo, SANDM()); city.sand.castShadow = true; outline(THREE, city.sand, 0.004); G.add(city.sand);
  city.stack = new THREE.InstancedMesh(fx.sandGeo, SANDM(), 200); city.stack.castShadow = true; city.stack.frustumCulled = false; G.add(city.stack);
  const inkM = new THREE.MeshBasicMaterial({ color: '#111', side: THREE.BackSide }); inkM.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += normalize(normal) * 0.006;'); };
  city.stackInk = new THREE.InstancedMesh(fx.sandGeo, inkM, 200); city.stackInk.frustumCulled = false; G.add(city.stackInk);
  city.stackM = Array.from({ length: 200 }, (_, i) => { M4.compose(V1.set(STACK.x + (H(i, 1) - 0.5) * 0.05, STACK.y + 0.012 + i * 0.082, STACK.z + (H(i, 2) - 0.5) * 0.05), QQ.setFromEuler(EE.set(0, (H(i, 3) - 0.5) * 0.9, 0)), SV.set(1.6, 1.0, 1.6)); return M4.clone(); });
  // clock tower + bell ripples
  tower = makeClockTower(THREE, { w: 10, h: 58 }); tower.g.position.copy(TW); G.add(tower.g);
  city.rings = Array.from({ length: 4 }, () => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 8, 64), new THREE.MeshBasicMaterial({ color: '#fff4d0', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); G.add(m); return m; });
}
function buildPlant() {
  const G = sets.C; const g = new THREE.Group(); g.position.copy(PLANT); G.add(g); plant.g = g;
  const grass = new THREE.Mesh(new THREE.CircleGeometry(70, 48).rotateX(-Math.PI / 2), toon(THREE, '#7fae5a')); grass.position.y = 0.02; grass.receiveShadow = true; g.add(grass);
  const lot = new THREE.Mesh(new THREE.PlaneGeometry(50, 30).rotateX(-Math.PI / 2), toon(THREE, '#8e9298')); lot.position.set(0, 0.03, 26); lot.receiveShadow = true; g.add(lot);
  // cooling towers (hyperboloid lathe, red/white top band), turbine hall, stack
  const prof = []; for (let i = 0; i <= 20; i++) { const y = i / 20; prof.push(new THREE.Vector2(9 * (0.62 + 0.38 * Math.pow(Math.abs(y - 0.72) / 0.72, 1.6)), y * 30)); }
  const ctT = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#d6d3cc'; x.fillRect(0, 0, w, h); for (let i = 0; i < 1800; i++) { x.fillStyle = `rgba(90,90,90,${H(i, 4) * 0.08})`; x.fillRect(H(i, 1) * w, H(i, 2) * h, 2, 6); } x.fillStyle = '#d24a3a'; x.fillRect(0, 0, w, 22); x.fillStyle = '#f4f2ee'; x.fillRect(0, 22, w, 14); x.fillStyle = '#d24a3a'; x.fillRect(0, 36, w, 14); }, [4, 1]);
  for (const [x, z] of [[-11, -8], [11, -12]]) { const m = new THREE.Mesh(new THREE.LatheGeometry(prof, 48), toon(THREE, '#ffffff', { map: ctT, side: THREE.DoubleSide })); m.position.set(x, 0, z); m.castShadow = true; outline(THREE, m, 0.08); g.add(m); }
  const hall = new THREE.Mesh(boxGeo(22, 9, 10), toon(THREE, '#e8e2d6', { map: facadeTex(0) })); hall.position.set(2, 0, 4); hall.castShadow = true; g.add(hall);
  const stack = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.3, 26, 20).translate(0, 13, 0), toon(THREE, '#ffffff', { map: ctT })); stack.position.set(-1, 0, -2); outline(THREE, stack, 0.05); g.add(stack);
  // fence + gate + sign + padlock
  const fenceT = canvasTex(128, 128, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = '#9ba3ad'; x.lineWidth = 5; for (let i = -128; i < 256; i += 22) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + 128, 128); x.stroke(); x.beginPath(); x.moveTo(i + 128, 0); x.lineTo(i, 128); x.stroke(); } }, [12, 1.2]);
  for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.PlaneGeometry(26, 2.6), toon(THREE, '#ffffff', { map: fenceT, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide })); f.position.set(s * 16, 1.3, 12); g.add(f); }
  const post = (x) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 2.8, 8).translate(0, 1.4, 0), toon(THREE, '#6d747e')); p.position.set(x, 0, 12); outline(THREE, p, 0.02); g.add(p); }; for (let x = -29; x <= 29; x += 3) if (Math.abs(x) > 2.5) post(x); post(-3); post(3);
  const gateT = canvasTex(128, 128, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = '#8a929c'; x.lineWidth = 6; for (let i = 0; i <= 128; i += 16) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 128); x.stroke(); } x.lineWidth = 10; x.strokeRect(5, 5, 118, 118); });
  plant.gate = []; for (const s of [-1, 1]) { const gg = new THREE.Group(); gg.position.set(s * 3, 0, 12); g.add(gg); const pane = new THREE.Mesh(new THREE.PlaneGeometry(3, 2.4).translate(-s * 1.5, 1.25, 0), toon(THREE, '#ffffff', { map: gateT, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide })); gg.add(pane); plant.gate.push(gg); }
  const chain = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.03, 8, 16), toon(THREE, '#9aa0a8')); chain.position.set(0, 1.25, 12.05); g.add(chain); const lock = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.26, 0.1), toon(THREE, '#e0b23a')); lock.position.set(0, 1.0, 12.08); outline(THREE, lock, 0.01); g.add(lock); plant.lock = lock;
  const signT = canvasTex(512, 300, (x, w, h) => { x.fillStyle = '#f4f1ea'; x.fillRect(0, 0, w, h); x.fillStyle = '#d23a2a'; x.fillRect(0, 0, w, 70); x.fillStyle = '#fff'; x.font = '900 52px Montserrat, Arial Black'; x.textAlign = 'center'; x.fillText('POWER PLANT', w / 2, 54);
    x.fillStyle = '#1d1d22'; x.font = '900 64px Montserrat, Arial Black'; x.fillText('CLOSED', w / 2, 150); x.font = '900 44px Montserrat, Arial Black'; x.fillText('ON TUESDAYS', w / 2, 210); x.font = '700 26px Montserrat, Arial'; x.fillText('sorry.', w / 2, 262); x.strokeStyle = '#1d1d22'; x.lineWidth = 10; x.strokeRect(5, 5, w - 10, h - 10); });
  signT.wrapS = signT.wrapT = THREE.ClampToEdgeWrapping;
  plant.sign = new THREE.Group(); plant.sign.position.set(0, 2.6, 12.1); g.add(plant.sign); const dm = toon(THREE, '#ddd'); const sg = new THREE.Mesh(new THREE.BoxGeometry(3.0, 1.76, 0.05).translate(0, -0.88, 0), [dm, dm, dm, dm, toon(THREE, '#ffffff', { map: signT }), dm]); outline(THREE, sg, 0.015); plant.sign.add(sg);
  plant.tumble = new THREE.Mesh(new THREE.IcosahedronGeometry(0.45, 1), new THREE.MeshBasicMaterial({ color: '#8a6a3a', wireframe: true })); g.add(plant.tumble);
}

// ---------- A: apartment ----------
function buildApartment() {
  const G = sets.A; const W = 6, Dd = 5, Hh = 2.85;
  const wallT = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#e9dfcc'; x.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? 'rgba(200,170,130,0.18)' : 'rgba(255,255,255,0.12)'; x.fillRect(i * 32, 0, 32, h); } for (let i = 0; i < 40; i++) { x.fillStyle = 'rgba(190,150,110,0.25)'; x.beginPath(); x.arc((i % 8) * 64 + 32, Math.floor(i / 8) * 110 + 50, 6, 0, 7); x.fill(); } }, [3, 1.4]);
  const floorT = canvasTex(512, 512, (x) => { for (let r = 0; r < 8; r++) for (let c = 0; c < 4; c++) { const v = (H(r, c) - 0.5) * 30; const bx = c * 171 - (r % 2) * 85; x.fillStyle = `rgb(${172 + v},${120 + v * 0.8},${78 + v * 0.6})`; x.fillRect(bx, r * 64, 171, 62); x.fillStyle = 'rgba(70,40,20,0.35)'; x.fillRect(bx, r * 64 + 62, 171, 2); x.fillRect(bx, r * 64, 2, 64); } }, [2.5, 2.5]);
  const wm = toon(THREE, '#ffffff', { map: wallT }); const box = (w, h, d, x, y, z, m = wm) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.receiveShadow = true; b.castShadow = true; G.add(b); return b; };
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, Dd + 2).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: floorT })); floor.position.z = 0.5; floor.receiveShadow = true; G.add(floor);
  box(W, 0.1, Dd + 2, 0, Hh + 0.05, 0.5, toon(THREE, '#f4efe6')); box(0.1, Hh, Dd + 2, -W / 2 - 0.05, Hh / 2, 0.5); box(0.1, Hh, Dd + 2, W / 2 + 0.05, Hh / 2, 0.5);
  // back wall with a window hole at x 0.4 (1.5 x 1.2, sill 0.95)
  const wx = 0.4, ww = 1.5, wy0 = 0.95, wy1 = 2.15, z = -Dd / 2 - 0.05; box(wx - ww / 2 + W / 2, Hh, 0.1, (-W / 2 + wx - ww / 2) / 2, Hh / 2, z); box(W / 2 - (wx + ww / 2), Hh, 0.1, (W / 2 + wx + ww / 2) / 2, Hh / 2, z); box(ww, wy0, 0.1, wx, wy0 / 2, z); box(ww, Hh - wy1, 0.1, wx, (Hh + wy1) / 2, z);
  const trimM = toon(THREE, '#f7f3ea'); for (const [w, h, x, y] of [[ww + 0.16, 0.08, wx, wy0], [ww + 0.16, 0.08, wx, wy1], [0.08, wy1 - wy0, wx - ww / 2, (wy0 + wy1) / 2], [0.08, wy1 - wy0, wx + ww / 2, (wy0 + wy1) / 2], [0.05, wy1 - wy0, wx, (wy0 + wy1) / 2]]) { const b = box(w, h, 0.14, x, y, z + 0.02, trimM); outline(THREE, b, 0.01); }
  const sill = box(ww + 0.3, 0.05, 0.3, wx, wy0 - 0.02, z + 0.12, trimM); outline(THREE, sill, 0.01);
  for (const s of [-1, 1]) { const cu = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 1.7, 8, 1), toon(THREE, '#c84a3c', { side: THREE.DoubleSide })); const p = cu.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 22) * 0.04); cu.geometry.computeVertexNormals(); cu.position.set(wx + s * (ww / 2 + 0.22), 1.45, z + 0.12); G.add(cu); }
  // outside: painted morning city with the clock tower
  const view = canvasTex(1024, 768, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#5f9ae0'); g.addColorStop(0.7, '#cfe4f6'); g.addColorStop(1, '#f4e6cc'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 7; i++) { x.fillStyle = 'rgba(255,255,255,0.8)'; x.beginPath(); x.ellipse(H(i, 1) * w, 80 + H(i, 2) * 200, 90, 26, 0, 0, 7); x.fill(); }
    for (let i = 0; i < 26; i++) { const bw = 50 + H(i, 3) * 60, bh = 140 + H(i, 4) * 280, bx = i * 40 - 30; x.fillStyle = ['#c9d2de', '#b8c4d2', '#d6dde6'][i % 3]; x.fillRect(bx, h - bh, bw, bh); x.fillStyle = 'rgba(255,240,200,0.55)'; for (let r = 0; r < bh / 24 - 1; r++) for (let q = 0; q < bw / 16 - 1; q++) if (H(i * 31 + r, q) > 0.55) x.fillRect(bx + 6 + q * 16, h - bh + 8 + r * 24, 8, 12); }
    x.fillStyle = '#d9c9a8'; x.fillRect(560, 120, 110, 640); x.fillStyle = '#5fa08a'; x.beginPath(); x.moveTo(540, 120); x.lineTo(615, 0); x.lineTo(690, 120); x.fill(); x.fillStyle = '#f6eedb'; x.beginPath(); x.arc(615, 210, 40, 0, 7); x.fill(); x.strokeStyle = '#222'; x.lineWidth = 6; x.stroke(); x.beginPath(); x.moveTo(615, 210); x.lineTo(615, 180); x.moveTo(615, 210); x.lineTo(636, 214); x.stroke(); });
  view.wrapS = view.wrapT = THREE.ClampToEdgeWrapping;
  const vw = new THREE.Mesh(new THREE.PlaneGeometry(9, 6.75), new THREE.MeshBasicMaterial({ map: view, fog: false })); vw.position.set(wx, 1.6, -6.5); G.add(vw);
  // lights: sun through the window, warm room fill, ceiling lamp
  const sun = new THREE.DirectionalLight('#ffe6c0', 2.2); sun.position.set(wx + 2, 5, -8); sun.target.position.set(-1, 0, 0); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 20 }); sun.shadow.bias = -0.0008; G.add(sun); G.add(sun.target); apt.sun = sun;
  apt.hemi = new THREE.HemisphereLight('#fff2dc', '#8a6a4a', 1.35); G.add(apt.hemi); const fill = new THREE.PointLight('#ffd9a8', 6, 9, 1.6); fill.position.set(0.5, 2.4, 1.2); G.add(fill);
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.32, 0.22, 24, 1, true), toon(THREE, '#f4e2c0', { side: THREE.DoubleSide })); lamp.position.set(0, Hh - 0.35, 0); outline(THREE, lamp, 0.01); G.add(lamp); const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.25), toon(THREE, '#333')); cord.position.set(0, Hh - 0.12, 0); G.add(cord);
  apt.beams = []; const bm = new THREE.MeshBasicMaterial({ color: '#fff0c8', transparent: true, opacity: 0.1, depthWrite: false, blending: THREE.AdditiveBlending }); for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(ww * 0.9, 0.02, 3.2), bm); b.position.set(wx - 0.6 + i * 0.05, 1.5 - i * 0.12, z + 1.4); b.rotation.set(-0.42, 0, 0.18); G.add(b); apt.beams.push(b); }
  const rug = new THREE.Mesh(new THREE.CircleGeometry(1.2, 48).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: canvasTex(256, 256, (x) => { x.fillStyle = '#3a6ea8'; x.fillRect(0, 0, 256, 256); x.strokeStyle = '#f4d58a'; x.lineWidth = 10; for (const r of [40, 80, 115]) { x.beginPath(); x.arc(128, 128, r, 0, 7); x.stroke(); } }) })); rug.scale.set(1.3, 1, 1); rug.position.set(0.2, 0.005, 0.5); rug.receiveShadow = true; G.add(rug);
  // calendar (TUESDAY page flips up to WEDNESDAY)
  const cal = (day, n) => { const t = canvasTex(256, 320, (x, w, h) => { x.fillStyle = '#fffdf8'; x.fillRect(0, 0, w, h); x.fillStyle = '#d23a2a'; x.fillRect(0, 0, w, 70); x.fillStyle = '#fff'; x.font = `900 ${day.length > 7 ? 34 : 40}px Montserrat, Arial Black`; x.textAlign = 'center'; x.fillText(day, w / 2, 50); x.fillStyle = '#1d1d22'; x.font = '900 150px Montserrat, Arial Black'; x.fillText(n, w / 2, 230); x.font = '700 30px Montserrat'; x.fillText('MAY', w / 2, 290); }); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t; };
  apt.calG = new THREE.Group(); apt.calG.position.set(-1.0, 1.95, -Dd / 2 + 0.02); G.add(apt.calG); const back = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.52), toon(THREE, '#ffffff', { map: cal('WEDNESDAY', '8') })); back.position.set(0, -0.26, 0.005); apt.calG.add(back);
  apt.page = new THREE.Group(); apt.page.position.z = 0.012; apt.calG.add(apt.page); const pg = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.52).translate(0, -0.26, 0), toon(THREE, '#ffffff', { map: cal('TUESDAY', '7'), side: THREE.DoubleSide })); apt.page.add(pg);
  const ring = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.03, 0.03), toon(THREE, '#333')); apt.calG.add(ring);
  // right wall: a framed poster (no detective board: he just stumbles onto things)
  { const pt = canvasTex(256, 360, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#ffb347'); g.addColorStop(1, '#ff6a5a'); x.fillStyle = g; x.fillRect(0, 0, w, h); x.fillStyle = '#fff4d8'; x.beginPath(); x.arc(w / 2, 150, 70, 0, 7); x.fill(); x.fillStyle = '#2b4a3a'; x.fillRect(0, 230, w, 130); x.fillStyle = '#fff'; x.font = '900 34px Montserrat, Arial Black'; x.textAlign = 'center'; x.fillText('GOOD DAY', w / 2, 300); }); pt.wrapS = pt.wrapT = THREE.ClampToEdgeWrapping;
    const fr = new THREE.Mesh(new THREE.BoxGeometry(0.04, 1.0, 0.74), toon(THREE, '#3a2a20')); fr.position.copy(BOARD).add(V3(0.0, 0, 0)); outline(THREE, fr, 0.01); G.add(fr); const po = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.92), toon(THREE, '#ffffff', { map: pt })); po.rotation.y = -Math.PI / 2; po.position.copy(BOARD).add(V3(-0.025, 0, 0)); G.add(po); }
  // palm text (3:07 in pen) + pen + feather
  apt.inkC = document.createElement('canvas'); apt.inkC.width = 256; apt.inkC.height = 128; apt.inkT = new THREE.CanvasTexture(apt.inkC); apt.inkT.colorSpace = THREE.SRGBColorSpace;
  apt.ink = new THREE.Sprite(new THREE.SpriteMaterial({ map: apt.inkT, transparent: true, depthTest: false })); apt.ink.scale.set(0.13, 0.065, 1); apt.ink.renderOrder = 5; G.add(apt.ink); apt.inkN = -1;
  apt.pen = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.15, 8), toon(THREE, '#2a5bd8')); outline(THREE, apt.pen, 0.003); G.add(apt.pen);
  const fs = new THREE.Shape(); fs.moveTo(0, -0.07); fs.quadraticCurveTo(0.03, -0.02, 0.012, 0.07); fs.quadraticCurveTo(0, 0.08, -0.012, 0.07); fs.quadraticCurveTo(-0.03, -0.02, 0, -0.07);
  const fT = canvasTex(64, 128, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#5f6676'); g.addColorStop(1, '#c4cad6'); x.fillStyle = g; x.fillRect(0, 0, w, h); x.strokeStyle = '#eef'; x.lineWidth = 2; x.beginPath(); x.moveTo(w / 2, 0); x.lineTo(w / 2, h); x.stroke(); for (let i = 0; i < 12; i++) { x.strokeStyle = 'rgba(40,40,50,0.3)'; x.beginPath(); x.moveTo(w / 2, i * 10); x.lineTo(i % 2 ? 0 : w, i * 10 - 14); x.stroke(); } });
  apt.feather = new THREE.Mesh(new THREE.ShapeGeometry(fs, 10), toon(THREE, '#ffffff', { side: THREE.DoubleSide, map: fT }));
  { const uv = apt.feather.geometry.attributes.uv, p = apt.feather.geometry.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / 0.06 + 0.5, (p.getY(i) + 0.07) / 0.15); } apt.feather.scale.setScalar(2.2); outline(THREE, apt.feather, 0.003); G.add(apt.feather);
}

// ---------- T: inside the tower ----------
function buildShaft() { const G = sets.T; shaft = makeTowerShaft(THREE, { w: 8, h: 34 }); G.add(shaft.g); G.add(new THREE.HemisphereLight('#ffe6c0', '#5a4a3a', 0.9)); }

// ---------- I: the scientist's lab (z 0) and the watch shop (z 40) ----------
function room(G, cz, wallCol, floorCol, w = 7, d = 6, h = 3.2) { const m = toon(THREE, wallCol, { side: THREE.BackSide }); const r = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [m, m.clone(), toon(THREE, '#f2efe8', { side: THREE.BackSide }), toon(THREE, floorCol, { side: THREE.BackSide }), m.clone(), m.clone()]); r.position.set(0, h / 2, cz); r.receiveShadow = true; G.add(r); return r; }
function buildLab() {
  const G = sets.I; const tile = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#e6f0ee'; x.fillRect(0, 0, w, h); x.strokeStyle = '#b8c8c6'; x.lineWidth = 4; for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(i * 32, 0); x.lineTo(i * 32, h); x.stroke(); x.beginPath(); x.moveTo(0, i * 32); x.lineTo(w, i * 32); x.stroke(); } }, [4, 2]);
  const r = room(G, 0, '#d4dedc', '#5a6068'); [0, 1, 4, 5].forEach((k) => { r.material[k].map = tile; r.material[k].needsUpdate = true; });
  const l = lights(G, '#f4fff8', 1.15, '#e8fff4', '#556066', 0.8, [2, 6, 4]); l.d.castShadow = true; l.d.shadow.mapSize.set(2048, 2048); Object.assign(l.d.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 });
  // the "time machine": console with dials, big lever, tesla coils
  lab.m = new THREE.Group(); lab.m.position.set(0.3, 0, -2.1); G.add(lab.m);
  const panel = canvasTex(512, 256, (x, w, h) => { x.fillStyle = '#7a8896'; x.fillRect(0, 0, w, h); for (let k = 0; k < 4; k++) { x.fillStyle = '#1d2228'; x.beginPath(); x.arc(70 + k * 120, 80, 42, 0, 7); x.fill(); x.fillStyle = '#f6f2e0'; x.beginPath(); x.arc(70 + k * 120, 80, 34, 0, 7); x.fill(); x.strokeStyle = '#d23a2a'; x.lineWidth = 5; x.beginPath(); x.moveTo(70 + k * 120, 80); x.lineTo(70 + k * 120 + Math.cos(k * 1.7) * 28, 80 - Math.abs(Math.sin(k * 1.7)) * 28); x.stroke(); }
    for (let k = 0; k < 12; k++) { x.fillStyle = ['#ff3d4d', '#7dff7a', '#ffb02a', '#5ad1ff'][k % 4]; x.beginPath(); x.arc(40 + k * 38, 170, 11, 0, 7); x.fill(); } x.fillStyle = '#1d1d22'; x.font = '900 25px Montserrat, Arial Black'; x.fillText('DEFINITELY NOT A TIME MACHINE', 24, 236); });
  panel.wrapS = panel.wrapT = THREE.ClampToEdgeWrapping; const gm = toon(THREE, '#7a8896');
  const cons = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.4, 0.9).translate(0, 0.7, 0), [gm, gm, gm, gm, toon(THREE, '#ffffff', { map: panel }), gm]); cons.castShadow = true; outline(THREE, cons, 0.02); lab.m.add(cons);
  for (const s of [-1, 1]) { const coil = new THREE.Group(); coil.position.set(s * 1.65, 0, 0); lab.m.add(coil); const c1 = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 1.9, 16).translate(0, 0.95, 0), toon(THREE, '#b87333')); outline(THREE, c1, 0.015); coil.add(c1);
    for (let k = 0; k < 10; k++) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.02, 6, 20).rotateX(Math.PI / 2), toon(THREE, '#d4914a')); ring.position.y = 0.3 + k * 0.15; coil.add(ring); }
    const top = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.11, 12, 28).rotateX(Math.PI / 2), toon(THREE, '#c9ced6')); top.position.y = 2.0; outline(THREE, top, 0.015); coil.add(top); }
  lab.sparks = Array.from({ length: 6 }, () => { const l2 = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: '#d8f8ff' })); lab.m.add(l2); return l2; });
  lab.lever = new THREE.Group(); lab.lever.position.set(1.0, 1.15, 0.5); lab.m.add(lab.lever); const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 8).translate(0, 0.25, 0), toon(THREE, '#3a3d44')); lab.lever.add(arm); const knob = new THREE.Mesh(new THREE.SphereGeometry(0.06, 14, 10), toon(THREE, '#e8333a')); knob.position.y = 0.5; outline(THREE, knob, 0.01); lab.lever.add(knob);
  lab.glow = new THREE.PointLight('#9ff0ff', 0, 6, 1.5); lab.glow.position.set(0, 2.2, -1.6); G.add(lab.glow);
  // bench with the chemistry set (bubbling flasks), toast slices
  const bench = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.9, 0.7).translate(0, 0.45, 0), toon(THREE, '#f2efe8')); bench.position.set(-2.4, 0, -2.4); outline(THREE, bench, 0.015); G.add(bench);
  lab.flasks = [0, 1, 2].map((i) => { const f = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), toon(THREE, ['#7dff7a', '#5ad1ff', '#ff8af0'][i], { transparent: true, opacity: 0.85 })); f.position.set(-2.85 + i * 0.35, 1.02, -2.2); outline(THREE, f, 0.008); G.add(f); return f; });
  lab.bub = Array.from({ length: 18 }, () => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), new THREE.MeshBasicMaterial({ color: '#e8fff0', transparent: true, opacity: 0.8 })); G.add(b); return b; });
  const tm1 = toon(THREE, '#e8b066'), tm2 = toon(THREE, '#a8662a'); lab.toasts = [0, 1].map(() => { const tt = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.17, 0.15), [tm1, tm1, tm2, tm2, tm2, tm2]); outline(THREE, tt, 0.004); G.add(tt); return tt; });
  lab.sci = dress(THREE, wrap(bland(SM({ scarf: false, detail: true, seed: 21 })), G), 'scientist', { height: 1.04 });
}
function buildShop() {
  const G = sets.I; const wp = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#7a3a2a'; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(240,200,140,0.25)'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { x.beginPath(); x.arc(i * 32 + (j % 2) * 16, j * 32 + 16, 5, 0, 7); x.fill(); } }, [4, 2]);
  const r = room(G, 40, '#ffffff', '#6a4a32'); [0, 1, 4, 5].forEach((k) => { r.material[k].map = wp; r.material[k].needsUpdate = true; });
  const l = lights(G, '#ffe4b8', 1.2, '#ffe8cc', '#5a3a2a', 0.85, [2, 6, 44]); l.d.target.position.set(0, 0, 38); l.d.castShadow = true; Object.assign(l.d.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); l.d.shadow.mapSize.set(2048, 2048);
  const warm = new THREE.PointLight('#ffc070', 2.5, 9, 1.5); warm.position.set(1.0, 3.1, 41.6); G.add(warm);
  const counter = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.0, 0.8).translate(0, 0.5, 0), toon(THREE, '#8a5a36')); counter.position.set(-0.2, 0, 39.6); outline(THREE, counter, 0.02); counter.castShadow = true; G.add(counter);
  const glassTop = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.04, 0.8), toon(THREE, '#cfe8f4', { transparent: true, opacity: 0.5 })); glassTop.position.set(-0.2, 1.02, 39.6); G.add(glassTop);
  shop.keeper = dress(THREE, wrap(bland(SM({ scarf: false, detail: true, seed: 33 })), G), 'watchmaker', { height: 0.93 });
  shop.clocks = []; shop.birds = [];
}

// ---------- hero ----------
function buildHero() { hero = wrap(SM({ detail: true, seed: 1 }), sets.C); }
const BASE = () => ({ ...POSE.stand, f: 1, y: 0.9, face: 'smile', look: [0, 0], yaw: 0, wind: [-0.4, -1, 0.3], flutter: 0.3, sag: 0.5 });
const SIT = (seat) => ({ lean: 0.04, lL: [1.52, 1.52], lR: [1.42, 1.48], y: seat + 0.07 });
const RUNPATH = new THREE.CatmullRomCurve3([V3(CHAIR.x + 0.42, 0, CHAIR.z), V3(CHAIR.x + 0.1, 0, CHAIR.z + 0.55), V3(-1.5, 0, -4.5), V3(-10.3, 0, -4.45), V3(-13.6, 0, -6.8), V3(-14, 0, -12), V3(-14, 0, -30)], false, 'centripetal');
const walkLegs = (ph, a = 0.55) => { const c = Math.sin(ph); return { lL: [a * c, 0.3 + 0.6 * Math.max(0, c)], lR: [-a * c, 0.3 + 0.6 * Math.max(0, -c)], aL: [-0.5 * c, 0.35], aR: [0.5 * c, 0.35] }; };
// café: hero local time u (runs backwards in the hook rewind): walks in, sits, eats, bites at 3:07
const uHook = (t) => (t < 2.05 ? t : t < 2.6 ? 2.05 : 2.05 - (t - 2.6) * 3.2);
function cafeState(u, t, face) { const b = BASE(); let x = CHAIR.x, z = CHAIR.z; const y = CHAIR.y; let psi = Math.PI / 2;
  const STAND = CHAIR.x + 0.42;
  if (u < -1.0) { // walking in beside the chair (path curves in for the last metre), sandwich in hand
    const dist = Math.min(4, (-1.0 - u) * 1.25), kz = Math.min(1, dist / 1.1); x = STAND - dist; z = CHAIR.z - 0.6 * kz * kz * (3 - 2 * kz);
    const dz = 0.6 * 6 * kz * (1 - kz) / 1.1; psi = Math.atan2(1, dz); const w = Math.min(1, dist / 0.35);
    Object.assign(b, blendPose({ ...BASE(), lean: 0 }, gait(4 - dist), w), { face: 'smile', yaw: -0.4, look: [0.1, 0] }); return { set: 'C', ph: 'cafe', x, y, z, psi, b, sand: 'hand' }; }
  const ss2 = sitStand(sm(-1.0, -0.35, u), { seat: 0.46 }); x = CHAIR.x + ss2.dx; b.y = ss2.y; b.lL = ss2.lL; b.lR = ss2.lR; b.lean = ss2.lean;
  const bite = sm(1.35, 1.85, u), mouth = { x: x + 0.17, y: y + b.y + 0.82 }; const st = { x, gy: y, z, psi, b };
  const rest = [0.9, 1.45], up = reach(st, mouth.x + 0.05, mouth.y - 0.03, z, -1); b.aR = [lerp(rest[0], up[0], bite), lerp(rest[1], up[1], bite)]; b.aL = [0.75, 1.2];
  b.face = face ?? (u < 1.4 ? 'smile' : u < 2.02 ? 'grin' : 'o'); b.yaw = -0.55; b.look = [0.15, 0.05]; if (u > 2.02) { b.look = [0, 0.4]; b.yaw = -0.35; }
  return { set: 'C', ph: 'cafe', x, y, z, psi, b, sand: 'hand' }; }
function heroState(t) { const b = BASE(); let x = 0, y = 0, z = 0, psi = Math.PI / 2;
  if (t < 4.6) return cafeState(uHook(t), t);
  if (t < 7.5) { // wakes up: lying -> jolt up -> confused look around, scratches his head
    const k = sm(BT.wake - 0.06, BT.wake + 0.3, t); x = BED.x - 0.05; z = BED.z; y = apt.bedTop ?? 0.62; b.rot = Math.PI / 2 * (1 - k); b.y = lerp(0.17, 0.12, k); b.lL = [lerp(0.05, 1.5, k), 0.05]; b.lR = [lerp(-0.05, 1.42, k), 0.1];
    b.aL = [lerp(0.2, 0.8, k), lerp(0.2, 0.5, k)]; b.aR = [lerp(-0.1, 0.6, k), 0.4]; b.face = t < BT.wake ? 'smile' : t < 5.9 ? 'o' : 'worry'; b.blink = t < BT.wake ? 1 : undefined; b.yaw = t < 5.9 ? -0.4 : -0.4 + Math.sin(t * 2.4) * 0.6; b.look = [Math.sin(t * 2.4) * 0.5, 0.1];
    const st = { x, gy: y, z, psi, b }; if (t > 6.4) { const sc = sm(6.4, 6.7, t) * (1 - sm(7.25, 7.5, t)); const hd = reach(st, x + 0.02, y + b.y + 1.02 + Math.sin(t * 18) * 0.02, z, -1); b.aR = [lerp(0.6, hd[0], sc), lerp(0.4, hd[1], sc)]; }
    return { set: 'A', ph: 'bed', x, y, z, psi, b }; }
  if (t < 12.2) { // desk: writes 3:07 on his palm, glitch, gone, taps his temple
    x = DESKC.x - 0.72; z = DESKC.z; y = 0; Object.assign(b, SIT(0.47)); const st = { x, gy: y, z, psi, b };
    const palm = [x + 0.36, y + b.y + 0.42]; b.aL = reach(st, palm[0], palm[1], z, -1); const wr = t > BT.write && t < 8.9; const tap = sm(9.9, 10.2, t);
    const pen = reach(st, palm[0] + 0.02 + (wr ? Math.sin(t * 22) * 0.02 : 0), palm[1] + 0.06 + (wr ? Math.cos(t * 17) * 0.012 : 0), z, -1); const tmp = reach(st, x + 0.1, y + b.y + 0.98, z, -1);
    b.aR = [lerp(pen[0], tmp[0], tap), lerp(pen[1], tmp[1], tap)]; b.face = t < 8.9 ? 'smile' : t < 9.9 ? 'o' : 'grin'; b.yaw = t < 9.9 ? 0.15 : -0.5; b.look = t < 9.9 ? [0.3, -0.6] : [0.1, 0.1]; b.lean = t < 9.9 ? 0.18 : 0.04;
    if (t > 9.6 && t < 9.9) b.aL = [b.aL[0] + Math.sin(t * 30) * 0.08, b.aL[1]];
    return { set: 'A', ph: 'desk', x, y, z, psi, b }; }
  if (t < 15.9) { // eating, deadpan, 200th sandwich
    const s = cafeState(3, t, 'flat'); const chew = Math.max(0, Math.sin(t * 2.6)) ** 2; const st = { x: s.x, gy: s.y, z: s.z, psi, b: s.b }; const up = reach(st, s.x + 0.22, s.y + s.b.y + 0.8, s.z, -1); s.b.aR = [lerp(0.9, up[0], chew), lerp(1.45, up[1], chew)];
    s.b.yaw = -0.7; s.b.look = [0.2, 0.0]; s.b.blink = (t % 1.7) < 0.25 ? 1 : undefined; s.ph = 'eat'; return s; }
  if (t < 17.45) { // just wanders around town, curious, looking at everything
    const u = t - 15.9; x = 7.2 - u * 1.3; z = -4.6; y = 0.16; psi = -Math.PI / 2; Object.assign(b, gait(u * 1.3, { arms: 0.8 }), { face: 'smile' });
    b.yaw = Math.sin(u * 2.4) * 0.8; b.look = [Math.sin(u * 2.4) * 0.4, 0.15 + Math.sin(u * 1.7) * 0.15]; return { set: 'C', ph: 'wander', x, y, z, psi, b }; }
  if (t < 28.1) return { set: 'none', ph: 'off', x: 0, y: 0, z: 0, psi, b };
  if (t < 29.75) { // feather on his shoulder: sits in bed, picks it off, squints at it
    x = BED.x - 0.05; z = BED.z; y = apt.bedTop ?? 0.62; Object.assign(b, { y: 0.12, lL: [1.5, 0.05], lR: [1.42, 0.1], rot: 0 }); const st = { x, gy: y, z, psi, b };
    const pick = sm(28.9, 29.2, t); const sh = reach(st, x + 0.03, y + b.y + 0.58, z, -1), eye = reach(st, x + 0.32, y + b.y + 0.86, z, -1); b.aR = pick > 0 ? [lerp(sh[0], eye[0], pick), lerp(sh[1], eye[1], pick)] : [lerp(0.6, sh[0], sm(28.55, 28.85, t)), lerp(0.4, sh[1], sm(28.55, 28.85, t))];
    b.aL = [0.7, 0.5]; b.face = t < 28.6 ? 'o' : 'worry'; b.yaw = t < 28.6 ? -0.2 : 0.1; b.look = t < 28.6 ? [-0.6, -0.4] : [0.5, 0.0]; return { set: 'A', ph: 'feather', x, y, z, psi, b }; }
  if (t < 32.9) { // hears a sound: freezes, hand to ear, looks up
    const s = cafeState(1.0, t, 'o'); const st = { x: s.x, gy: s.y, z: s.z, psi, b: s.b }; const ear = sm(30.0, 30.3, t); const e = reach(st, s.x - 0.05, s.y + s.b.y + 0.88, s.z, -1); s.b.aL = [lerp(0.75, e[0], ear), lerp(1.2, e[1], ear)];
    s.b.yaw = -0.1; s.b.look = [-0.3, 0.6 + 0.3 * sm(31.0, 31.6, t)]; s.b.face = t < 31.0 ? 'o' : 'worry'; s.ph = 'listen'; return s; }
  if (t < 35.45) { // skips the sandwich: stands up, turns, sprints for the tower
    const s0 = cafeState(1.0, t, t < 33.0 ? 'worry' : 'grin'); s0.ph = 'skip'; s0.sand = t < 33.3 ? 'hand' : 'plate'; if (t < 33.0) return s0;
    const up = sitStand(1 - sm(33.0, 33.5, t), { seat: 0.46 }); const u = Math.max(0, t - 33.42), d = u < 0.45 ? 5.4 * u * u / 0.9 : 5.4 * (u - 0.225);
    const L = RUNPATH.getLength(), k = Math.min(1, d / L), p = RUNPATH.getPointAt(k), tg = RUNPATH.getTangentAt(k); x = p.x; z = p.z; y = CHAIR.y;
    if (u <= 0) { x = CHAIR.x + up.dx; z = CHAIR.z; }
    const head = Math.atan2(tg.x, tg.z), turn = sm(33.42, 33.8, t); psi = Math.PI / 2 + (((head - Math.PI / 2 + Math.PI * 3) % (Math.PI * 2)) - Math.PI) * turn;
    const standP = { ...s0.b, y: up.y, lL: up.lL, lR: up.lR, lean: up.lean, aL: [0.3, 0.4], aR: [0.25, 0.4] };
    const runP = gait(d, { run: Math.min(1, u / 0.5) }); Object.assign(b, blendPose(standP, runP, Math.min(1, u / 0.18)), { face: 'grin', yaw: 0.25, look: [0, 0.2], wind: [1, 0.2, 0], flutter: 0.4 + 0.6 * Math.min(1, u / 0.5) });
    return { set: 'C', ph: 'skip', x, y, z, psi, b, sand: 'plate' }; }
  if (t < 38.4) { // climbing the ladder inside the tower
    const u = (t - 35.45) / 2.95, c = climb(u * 4.6, { p0: 13.09, reach: 0.34 }); x = 1.6; z = -3.0; y = c.pelvis - 0.9; psi = Math.PI;
    Object.assign(b, { y: 0.9, lean: c.lean, aL: c.aL, aR: c.aR, lL: c.lL, lR: c.lR, face: 'grin', yaw: 0.55, look: [0, 0.7], wind: [0, -1, 0.3], flutter: 0.4 });
    return { set: 'T', ph: 'climb', x, y, z, psi, b }; }
  if (t < 41.5 || (t > 43.95 && t < 48.6)) { // the ledge: out of the hatch, looks up, crumbs, celebrates
    const LX = (tt) => lerp(-17.6, -15.0, sm(38.5, 40.0, tt)); x = LX(t); y = LEDGE_Y; z = LEDGE_Z; psi = Math.PI / 2; const v = (LX(t + 0.02) - LX(t)) / 0.02;
    if (t < 40.05) Object.assign(b, blendPose({ ...BASE() }, gait(x + 17.6, { run: Math.min(1, Math.max(0, (v - 1.2) / 1.6)) }), 1 - sm(39.75, 40.05, t)), { face: 'grin', yaw: -0.5, look: [0.2, 0.1] });
    else if (t < 41.5) Object.assign(b, { face: 'o', yaw: -0.3, look: [0.25, 0.95], lean: -0.12, aL: [0.35, 0.3], aR: [0.25, 0.4] });
    else { const throwK = sm(44.1, 44.35, t) * (1 - sm(44.55, 44.8, t)); b.aR = [lerp(0.6, 2.2, throwK), lerp(1.2, 0.2, throwK)]; b.aL = [0.5, 1.2]; b.face = t < 45.6 ? 'flat' : 'grin'; b.yaw = -0.4; b.look = t < 45.0 ? [0.5, 0.5] : [0.5, -0.2];
      if (t > 45.85) { const hop = Math.abs(Math.sin((t - 45.85) * 7)) * (1 - sm(47.8, 48.4, t)); b.aL = [2.8, 0.2 + hop * 0.3]; b.aR = [2.7, 0.2]; b.y = 0.9 + hop * 0.12; b.lL = [hop * 0.5, hop * 0.9]; b.lR = [hop * 0.3, hop * 0.7]; b.yaw = -0.6; b.look = [0, 0.3]; } }
    return { set: 'C', ph: 'ledge', x, y, z, psi, b }; }
  if (t < 48.6) return { set: 'none', ph: 'off', x: 0, y: 0, z: 0, psi, b };
  { // morning: sits up, stretches, smiles at the new day... then the pigeon on his clock
    x = BED.x - 0.05; z = BED.z; y = apt.bedTop ?? 0.62; Object.assign(b, { y: 0.12, lL: [1.5, 0.05], lR: [1.42, 0.1] }); const str = sm(48.8, 49.2, t) * (1 - sm(49.9, 50.4, t));
    b.aL = [lerp(0.6, 2.9, str), lerp(0.5, 0.15, str)]; b.aR = [lerp(0.5, 2.8, str), lerp(0.4, 0.15, str)]; b.face = t < 49.8 ? 'o' : t < 52.2 ? 'smile' : 'o'; b.blink = t > 48.9 && t < 49.6 ? 1 : undefined;
    b.yaw = t < 52.0 ? -0.5 : lerp(-0.5, 0.9, sm(52.0, 52.4, t)); b.look = t < 52.0 ? [0, 0.2] : [0.6, -0.2]; if (t > 53.35) { b.face = 'scream'; b.lean = -0.1; }
    return { set: 'A', ph: 'morning', x, y, z, psi, b }; } }
let heroCur = null;
function updateHero(t) { const s = smooth((tt) => heroState(Math.max(0, tt)), t, (a, c) => a.set === c.set && a.ph === c.ph); const raw = heroState(t);
  s.b.face = raw.b.face; s.b.blink = raw.b.blink; s.set = raw.set; s.ph = raw.ph; s.sand = raw.sand; heroCur = s; return s; }
function poseHeroIn(set, t) { const s = heroCur; if (!s || s.set !== set) { hero.w.visible = false; return; } hero.w.visible = true; if (hero.w.parent !== sets[set]) sets[set].add(hero.w);
  place(hero, s.x, s.y, s.z, s.psi); hero.pose(s.b, t); hero.w.updateMatrixWorld(true); }

// ---------- real models: furniture, cars, lamps, pigeons, cuckoo clocks ----------
async function addModels() {
  const A = sets.A, C = sets.C, I = sets.I; const tryM = async (f) => { try { await f(); } catch (e) { console.warn('model', e); } };
  await tryM(async () => { const bed = await loadModel(THREE, 'GothicBed_01', { size: 2.35 }); const b = new THREE.Box3().setFromObject(bed), sz = b.getSize(V1); if (sz.z > sz.x) bed.rotation.y = Math.PI / 2; bed.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(bed), c2 = b2.getCenter(V2);
    bed.position.set(BED.x - c2.x, -b2.min.y, BED.z - c2.z); A.add(bed); bed.updateMatrixWorld(true); const rc = new THREE.Raycaster(V3(BED.x + 0.1 + OFF.A, 3, BED.z), V3(0, -1, 0)); const hit = rc.intersectObject(bed, true)[0]; apt.bedTop = hit ? hit.point.y : 0.62; apt.bed = bed; });
  await tryM(async () => { const ns = await loadModel(THREE, 'ClassicNightstand_01', { size: 0.62 }); ns.position.copy(NSTAND); A.add(ns); ns.updateMatrixWorld(true); apt.nsTop = new THREE.Box3().setFromObject(ns).max.y;
    const al = await loadModel(THREE, 'alarm_clock_01', { size: 0.24 }); al.position.set(NSTAND.x + 0.05, apt.nsTop, NSTAND.z + 0.02); al.rotation.y = 0.55; A.add(al); al.updateMatrixWorld(true); const ab = new THREE.Box3().setFromObject(al); apt.alarm = al; apt.alarmTop = ab.max.y;
    const f = makeClockFace(THREE, { r: 0.075, frame: false }); const s = al.scale.x || 1; f.g.scale.setScalar(1 / s); f.g.position.set(0, (ab.max.y - ab.min.y) * 0.45 / s, 0.05 / s); al.add(f.g); apt.alarmFace = f; });
  await tryM(async () => { const desk = await loadModel(THREE, 'metal_office_desk', { size: 1.5 }); const b = new THREE.Box3().setFromObject(desk), sz = b.getSize(V1); if (sz.x > sz.z) desk.rotation.y = Math.PI / 2; desk.position.set(DESKC.x + 0.05, 0, DESKC.z); A.add(desk); desk.updateMatrixWorld(true); apt.deskTop = new THREE.Box3().setFromObject(desk).max.y;
    const lampM = await loadModel(THREE, 'desk_lamp_arm_01', { size: 0.55 }); lampM.position.set(DESKC.x + 0.15, apt.deskTop, DESKC.z - 0.5); lampM.rotation.y = -Math.PI / 2; A.add(lampM);
    const ch = await loadModel(THREE, 'WoodenChair_01', { size: 0.95 }); ch.position.set(DESKC.x - 0.78, 0, DESKC.z); ch.rotation.y = Math.PI / 2; A.add(ch);
    const sh = await loadModel(THREE, 'Shelf_01', { size: 1.9 }); sh.position.set(-2.75, 0, 1.4); sh.rotation.y = Math.PI / 2; A.add(sh); });
  await tryM(async () => { const ch = await loadModel(THREE, 'WoodenChair_01', { size: 0.95 }); ch.position.copy(CHAIR).add(V3(-0.05, 0, 0)); ch.rotation.y = Math.PI / 2; C.add(ch); const ch2 = await loadModel(THREE, 'WoodenChair_01', { size: 0.95 }); ch2.position.set(2.5, 0.16, -5.3); ch2.rotation.y = Math.PI / 2; C.add(ch2); });
  await tryM(async () => { const proto = await loadModel(THREE, 'street_lamp_01', { size: 4.4 }); for (let i = 0; i < 12; i++) { const x = -54 + i * 9; if ((x > -20 && x < -8) || Math.abs(x + 2) < 5) continue; const l = proto.clone(true); l.position.set(x + 2, 0.16, -4.5); C.add(l); } });
  // cars: the car pack parked + driving (driven by ambient time so they reverse in rewinds)
  await tryM(async () => { const pack = await loadModel(THREE, 'car_pack_lowpoly'); pack.updateMatrixWorld(true); const names = []; pack.traverse((o) => { if (!o.isMesh && /^Car.*Low/.test(o.name) && !o.name.includes('_')) names.push(o); }); if (!names.length) return;
    const make = (src, len, body) => { const c = src.clone(true); src.matrixWorld.decompose(c.position, c.quaternion, c.scale); const m = new THREE.Group(); m.add(c); const wrapG = new THREE.Group(); wrapG.add(m); wrapG.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(wrapG), sz = b.getSize(V1); if (sz.z > sz.x) { m.rotation.y = Math.PI / 2; wrapG.updateMatrixWorld(true); b.setFromObject(wrapG); b.getSize(sz); }
      const k = len / sz.x; m.scale.setScalar(k); wrapG.updateMatrixWorld(true); b.setFromObject(wrapG); const ctr = b.getCenter(V2); m.position.set(-ctr.x, -b.min.y, -ctr.z);
      if (body) c.traverse((o) => { if (o.isMesh && o.material.isMeshToonMaterial && /CarSedan2|CarPickup|CarSedanPolice|Picup/.test(o.name)) o.material = toon(THREE, body); }); return wrapG; };
    const cols = ['#3a7bd5', null, '#f2c14e', '#e23038', '#5fbf6a', null, '#9b5de5', '#f28a3a'];
    [[-26, 3.0], [-34, 3.0], [12, 3.0], [22, 3.0], [-24, -3.0], [9, -3.0], [30, -3.0]].forEach(([x, z], i) => { const c = make(names[i % names.length], 4.2, cols[i]); c.position.set(x, 0, z); c.rotation.y = z < 0 ? 0 : Math.PI; C.add(c); });
    for (let i = 0; i < 6; i++) { const c = make(names[(i + 3) % names.length], 4.3, cols[(i + 2) % cols.length]); C.add(c); cars.push({ g: c, lane: i % 2 ? 1.0 : -1.0, x0: -80 + i * 31, v: (i % 2 ? -1 : 1) * (9 + H(i, 3) * 4) }); } });
  // pigeons: real rigged models. perched (idle clip) + flying (flap clip) + a street pigeon
  await tryM(async () => { pig.sit = await loadAnimated(THREE, 'pigeon_kenchoo', { size: 0.95 }); pig.fly = await loadAnimated(THREE, 'pigeon_anim', { size: 1.0 }); pig.street = await loadAnimated(THREE, 'pigeon_kenchoo', { size: 0.42 }); C.add(pig.street.g); C.add(pig.sit.g); C.add(pig.fly.g); });
  // lab toaster + chemistry set, watch shop cuckoo clocks + mantel clocks
  await tryM(async () => { const ts = await loadModel(THREE, 'toaster_cute', { size: 0.42 }); ts.position.set(lab.m.position.x - 0.5, 1.4, lab.m.position.z + 0.05); I.add(ts); lab.toaster = ts;
    const ch = await loadModel(THREE, 'chemistry_set', { size: 1.3 }); ch.position.set(-2.4, 0.9, -2.45); I.add(ch); });
  await tryM(async () => { const proto = await loadModel(THREE, 'cuckoo_clock', { size: 0.62 }); for (let r = 0; r < 2; r++) for (let q = 0; q < 6; q++) { const c = proto.clone(true); c.position.set(-2.6 + q * 1.04, 1.25 + r * 0.95, 37.08); I.add(c); c.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(c);
      const bird = new THREE.Group(); const bd = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), toon(THREE, '#f2c14e')); bd.scale.set(1, 0.9, 1.3); outline(THREE, bd, 0.005); bird.add(bd); const bk = new THREE.Mesh(new THREE.ConeGeometry(0.015, 0.05, 8).rotateX(Math.PI / 2), toon(THREE, '#e8733a')); bk.position.z = 0.07; bird.add(bk);
      bird.position.set((bb.min.x + bb.max.x) / 2 - OFF.I, bb.min.y + (bb.max.y - bb.min.y) * 0.72, bb.max.z - 0.06); bird.userData.z0 = bird.position.z; bird.userData.ph = H(r, q) * 0.4; I.add(bird); shop.birds.push(bird); shop.clocks.push(c); }
    const cc = proto.clone(true); cc.scale.multiplyScalar(0.9); cc.position.set(0.3, 1.04, 39.6); cc.rotation.x = -0.3; I.add(cc);
    const mp = await loadModel(THREE, 'mantel_clock_01', { size: 0.4 }); for (let i = 0; i < 3; i++) { const mc = mp.clone(true); mc.position.set(-1.6 + i * 0.5, 1.04, 39.45); I.add(mc); } });
}

// ---------- per-set updates ----------
// perch point on the top edge of the front minute hand, in set-local coordinates
function perchPoint(set, f = 0.6) { const face = tower.front; face.g.updateMatrixWorld(true); const [px, py, pz] = face.perch(f); return toSet(set, face.g.localToWorld(V3(px, py, pz))); }
const FLYYAW = 0;
function updateC(t, cam) {
  const a = amb(t); city.sky.update?.(a * 2.5);
  // tower hands + bell + ripples
  const m = clk(t); tower.faces.forEach((f) => f.set(15, m)); const ring = t > 24.6 && t < 28.2 ? 1 : 0; if (tower.bell) { tower.bell.rotation.z = Math.sin(t * 4.4) * (0.08 + 0.3 * ring + 0.2 * (t < 2.6 && t > 1.9 ? 1 : 0)); tower.bell.rotation.x = Math.sin(t * 3.1) * 0.05 * ring; }
  const bellW = tower.bell ? toSet('C', tower.bell.getWorldPosition(V3(0, 0, 0))) : V3(TW.x, 63, TW.z);
  city.rings.forEach((r, i) => { let k = 0, s = 1; if (t > BT.chime && t < 28.2) { const ph = ((t - BT.chime) * 0.9 + i / 4) % 1; s = lerp(22, 2, ph); k = Math.sin(ph * Math.PI) * 0.7; } // backwards chime: rings contract into the bell
    else if (t > 29.9 && t < 32.9) { const ph = ((t - 29.9) * 0.7 + i / 4) % 1; s = lerp(2, 26, ph); k = (1 - ph) * 0.6 * sm(29.9, 30.2, t); } else if (t > 1.95 && t < 2.6) { const ph = ((t - 1.95) * 1.6 + i / 4) % 1; s = lerp(2, 30, ph); k = (1 - ph) * 0.5; }
    r.visible = k > 0.01; r.position.copy(bellW); r.scale.setScalar(s); r.material.opacity = k; r.lookAt(cam.position.clone().sub(V3(OFF.C, 0, 0))); });
  // cars + walkers on ambient time
  cars.forEach((c) => { let x = c.x0 + c.v * a; x = ((x + 110) % 220 + 220) % 220 - 110; c.g.position.set(x, 0, c.lane * 2.0); c.g.rotation.y = c.v > 0 ? 0 : Math.PI; });
  walkers.forEach((r, i) => { const v = r.v; let x = r.x0 + v * a; x = ((x + 60) % 120 + 120) % 120 - 60; if (Math.abs(x - TABLE.x) < 1.6 && r.z0 < -6) x += 3.2; place(r, x, 0.16, r.z0, v > 0 ? Math.PI / 2 : -Math.PI / 2);
    r.pose({ ...BASE(), ...gait(Math.abs(v) * a + r.ph), face: i % 3 ? 'smile' : 'flat', yaw: -0.3, look: [0, 0] }, t); });
  { const r = city.patron; const sip = Math.max(0, Math.sin(a * 0.9)) ** 4; place(r, 2.62, 0.16, -5.3, Math.PI / 2); r.pose({ ...BASE(), ...SIT(0.46), aR: [lerp(0.9, 2.0, sip), lerp(1.4, 2.3, sip)], aL: [0.8, 1.3], face: 'smile', yaw: -0.8, look: [0.2, 0] }, t); }
  // hero sandwich: in his hand, on the plate when skipped; the 200-stack grows beside the table
  poseHeroIn('C', t); const s = heroCur; city.sand.visible = !!s && s.set === 'C' && !!s.sand && t < 36;
  if (city.sand.visible) { if (s.sand === 'hand') { const hw = toSet('C', handW(hero, 'R')); city.sand.position.copy(hw).add(V3(0.05, -0.02, 0)); city.sand.rotation.set(0.2, 0, 1.0); } else { city.sand.position.set(TABLE.x, TABLE.y + 0.785, TABLE.z); city.sand.rotation.set(0, 0.4, 0); } }
  const n = t > 12.2 && t < 15.9 ? SANDN(t) : 0; city.stack.count = city.stackInk.count = n; for (let i = 0; i < n; i++) { const mm = city.stackM[i]; if (i === n - 1 && n < 200) { M4.copy(mm); M4.elements[13] += (1 - ((t * 9) % 1)) * 0.25; city.stack.setMatrixAt(i, M4); city.stackInk.setMatrixAt(i, M4); } else { city.stack.setMatrixAt(i, mm); city.stackInk.setMatrixAt(i, mm); } }
  city.stack.instanceMatrix.needsUpdate = city.stackInk.instanceMatrix.needsUpdate = true;
  // street pigeon (foreshadowing) pecks by the café
  if (pig.street) { pig.street.g.visible = t < 16 || (t > 29.7 && t < 35.5); pig.street.g.position.set(1.9 + Math.sin(a * 0.3) * 0.4, 0.16, -4.5); pig.street.g.rotation.y = Math.PI / 2 + Math.sin(a * 0.5) * 0.8; pig.street.play(0, a); }
  // the pigeon: flies in, perches on the minute hand (rides it back), hops down to the crumbs, pecks along the trail
  if (pig.sit && pig.fly) { const sit = pig.sit, fly = pig.fly; if (sit.g.parent !== sets.C) { sets.C.add(sit.g); sets.C.add(fly.g); }
    const onHand = t >= 40.0 && t < 45.05, onLedge = t >= 45.55 && t < 48.6, flyIn = t > 38.4 && t < 40.0, hopDown = t >= 45.05 && t < 45.55;
    sit.g.visible = onHand || onLedge; fly.g.visible = flyIn || hopDown;
    if (onHand) { const p = perchPoint('C', 0.6); sit.g.position.copy(p); sit.g.rotation.set(0, 0.25 + Math.sin(t * 0.8) * 0.25, 0); sit.g.scale.setScalar(1 + (t > 42.95 && t < 43.5 ? 0.06 * Math.sin((t - 42.95) * 11) : 0)); sit.play(0, t); }
    if (onLedge) { const k = sm(45.55, 48.4, t); const pk = Math.max(0, Math.sin(t * 5.2)) ** 6; sit.g.position.set(lerp(-13.9, -9.8, k), LEDGE_Y + Math.abs(Math.sin(t * 10.4)) * 0.025 * (1 - pk), LEDGE_Z + 0.35); sit.g.rotation.set(0, Math.PI / 2 - 0.2, 0); sit.g.rotateX(0.55 * pk); sit.g.scale.setScalar(1); sit.play(0, t * 1.4); }
    if (flyIn) { const k = sm(38.4, 40.0, t); const p1 = perchPoint('C', 0.6); const p0 = V3(-1, 57, -30); const pos = p0.clone().lerp(p1, k); pos.y += Math.sin(k * Math.PI) * 1.5; fly.g.position.copy(pos); fly.g.scale.setScalar(1); fly.g.rotation.set(0, Math.atan2(p1.x - p0.x, p1.z - p0.z) + FLYYAW, 0); fly.play(0, t); }
    if (hopDown) { const k = sm(45.05, 45.55, t); const p0 = perchPoint('C', 0.6), p1 = V3(-13.9, LEDGE_Y, LEDGE_Z + 0.35); const pos = p0.clone().lerp(p1, k); pos.y += Math.sin(k * Math.PI) * 0.6; fly.g.position.copy(pos); fly.g.scale.setScalar(1); fly.g.rotation.set(0, Math.atan2(p1.x - p0.x, p1.z - p0.z) + FLYYAW, 0); fly.play(0, t); } }
  // breadcrumbs: arc from his hand to a trail along the ledge, eaten as the pigeon passes
  city.crumbs.forEach((c, i) => { const t0 = 44.3 + i * 0.012, k = sm(t0, t0 + 0.45, t); const dst = V3(-14.1 + i * 0.19, LEDGE_Y + 0.02, LEDGE_Z + 0.32 + (H(i, 4) - 0.5) * 0.12); const src = V3(-14.7, LEDGE_Y + 1.2, LEDGE_Z);
    const eaten = t > 45.6 && lerp(-13.9, -9.8, sm(45.55, 48.4, t)) > dst.x + 0.05; c.visible = t > t0 && !eaten && t < 48.6; c.position.copy(src).lerp(dst, k); c.position.y += Math.sin(k * Math.PI) * 0.5; });
  updateExtrasC(t, a);
  // power plant: gate rattles in the wind, sign swings, tumbleweed rolls through
  plant.gate.forEach((g, i) => (g.rotation.y = (i ? -1 : 1) * (0.03 + Math.sin(t * 5 + i) * 0.02))); plant.sign.rotation.x = Math.sin(t * 3.2) * 0.12; plant.sign.rotation.z = Math.sin(t * 2.1) * 0.05; plant.lock.rotation.z = Math.sin(t * 3.2) * 0.3;
  { const u = (t - 21.85) / 2.75; plant.tumble.position.set(lerp(14, -10, u), 0.45 + Math.abs(Math.sin(u * 14)) * 0.5, 18); plant.tumble.rotation.set(0, 0, u * 18); }
}
function updateA(t) {
  updateExtrasA(t);
  const morning = t > 48.6 ? 1 : 0; apt.sun.intensity = morning ? 2.8 : 2.0; apt.hemi.intensity = morning ? 1.5 : 1.3; apt.beams.forEach((b) => (b.material.opacity = morning ? 0.16 : 0.09));
  poseHeroIn('A', t);
  // palm ink: "3:07" written stroke by stroke, gone after the glitch
  const n = t > BT.write && t < BT.gone ? Math.min(4, Math.floor((t - BT.write) / 0.28) + 1) : 0; if (n !== apt.inkN) { apt.inkN = n; const x = apt.inkC.getContext('2d'); x.clearRect(0, 0, 256, 128); x.fillStyle = '#1d3fa8'; x.font = '900 96px "Comic Sans MS", Montserrat'; x.textAlign = 'center'; x.fillText('3:07'.slice(0, n), 128, 100); apt.inkT.needsUpdate = true; }
  const desk = heroCur?.ph === 'desk'; apt.ink.visible = desk && n > 0; apt.pen.visible = desk && t < 9.9;
  if (desk) { const hl = toSet('A', handW(hero, 'L')), hr = toSet('A', handW(hero, 'R')); apt.ink.position.copy(hl).add(V3(0.01, 0.035, 0.05)); apt.pen.position.copy(hr).add(V3(0.02, -0.03, 0.02)); apt.pen.rotation.set(0, 0, 0.6); }
  // feather: on his shoulder, then between his fingers
  const fth = heroCur?.ph === 'feather'; apt.feather.visible = fth; if (fth) { const sh = toSet('A', hero.head.getWorldPosition(V3(0, 0, 0)).add(V3(0.1, -0.36, 0.2))), hr = toSet('A', handW(hero, 'R')); const k = sm(28.9, 29.2, t); apt.feather.position.copy(sh).lerp(hr.add(V3(0.03, 0.05, 0.03)), k); apt.feather.rotation.set(0.3, 0, -0.9 + k * 0.7 + Math.sin(t * 3) * 0.1); }
  // calendar flips TUESDAY -> WEDNESDAY on the new day
  apt.page.rotation.x = -Math.PI * 0.95 * sm(49.85, 50.25, t); apt.page.visible = apt.page.rotation.x > -2.9;
  // alarm clock: rings at 7:00, hands spin back in the final rewind; the pigeon lands on it
  if (apt.alarmFace) { const m = t > 53.25 ? -((t - 53.25) ** 2) * 400 : 0; apt.alarmFace.set(7, m); if (apt.alarm) { const ring = t > 4.6 && t < BT.wake + 0.35; apt.alarm.rotation.z = ring ? Math.sin(t * 70) * 0.06 : 0; apt.alarm.position.y = (apt.nsTop ?? 0.6) + (ring ? Math.abs(Math.sin(t * 70)) * 0.01 : 0); } }
  if (pig.sit && pig.fly) { const sit = pig.sit, fly = pig.fly; const onClock = t >= 51.95, flyIn = t > 51.15 && t < 51.95; if ((onClock || flyIn) && sit.g.parent !== sets.A) { sets.A.add(sit.g); sets.A.add(fly.g); }
    if (sit.g.parent === sets.A) { sit.g.visible = onClock; fly.g.visible = flyIn; const top = V3(NSTAND.x + 0.05, (apt.alarmTop ?? 0.85) - 0.02, NSTAND.z + 0.02);
      if (onClock) { sit.g.position.copy(top); sit.g.scale.setScalar(0.62 * (1 + (t > BT.coo && t < BT.coo + 0.5 ? 0.07 * Math.sin((t - BT.coo) * 12) : 0))); sit.g.rotation.set(0, 0.9, 0); sit.play(0, t); }
      if (flyIn) { const k = sm(51.15, 51.95, t); const p0 = V3(0.4, 1.7, -4.0); const pos = p0.clone().lerp(top, k); pos.y += Math.sin(k * Math.PI) * 0.4; fly.g.position.copy(pos); fly.g.scale.setScalar(0.8); fly.g.rotation.set(0, Math.atan2(top.x - p0.x, top.z - p0.z) + FLYYAW, 0); fly.play(0, t); } } }
}
function updateT(t) { shaft.update(t); poseHeroIn('T', t); }
function updateI(t) {
  // scientist pulls the lever, machine sparks and shakes... toast pops
  { const r = lab.sci; const pull = sm(17.65, 17.95, t); place(r, 0.6, 0, -1.15, Math.PI / 2); const st = { x: 0.6, gy: 0, z: -1.15, psi: Math.PI / 2, b: { y: 0.9 } };
    const kn = V3(lab.m.position.x + lab.lever.position.x - 0.1, lab.lever.position.y + Math.cos(lab.lever.rotation.z) * 0.5, lab.m.position.z + 0.5); const ar = reach(st, kn.x, kn.y, kn.z, -1);
    r.pose({ ...BASE(), aR: t < 18.4 ? [lerp(0.3, ar[0], pull), lerp(0.3, ar[1], pull)] : [0.6, 1.6], aL: t > BT.toast ? [2.6, 0.4] : [0.4, 0.5], face: t < 18.0 ? 'grin' : t < BT.toast ? 'o' : 'smile', yaw: -0.6, look: [0.4, t > BT.toast ? 0.4 : 0], lean: 0.05 }, t);
    lab.lever.rotation.z = -0.9 * pull; }
  const buzz = sm(17.9, 18.0, t) * (1 - sm(18.5, 18.6, t)); lab.m.position.x = 0.3 + Math.sin(t * 60) * 0.015 * buzz; lab.glow.intensity = buzz * 2.2 * (0.6 + 0.4 * Math.sin(t * 40));
  lab.sparks.forEach((l, i) => { l.visible = buzz > 0.1 && H(Math.floor(t * 20), i) > 0.3; if (!l.visible) return; const pts = []; const s = i % 2 ? 1 : -1; let p = V3(s * 1.65, 2.0, 0); for (let k = 0; k < 8; k++) { pts.push(p.clone()); p = p.clone().add(V3(-s * 0.21 + (H(i * 9 + k, Math.floor(t * 20)) - 0.5) * 0.15, (H(k, i + Math.floor(t * 20)) - 0.5) * 0.3, (H(i, k * 3) - 0.5) * 0.2)); } l.geometry.setFromPoints(pts); });
  lab.flasks.forEach((f, i) => f.scale.setScalar(1 + Math.sin(t * 8 + i) * 0.04)); lab.bub.forEach((b, i) => { const f = lab.flasks[i % 3]; const ph = (t * 0.9 + H(i, 1)) % 1; b.position.copy(f.position).add(V3((H(i, 2) - 0.5) * 0.06, 0.08 + ph * 0.35, (H(i, 3) - 0.5) * 0.06)); b.material.opacity = 0.8 * (1 - ph); });
  lab.toasts.forEach((tt, i) => { const u = t - BT.toast; const base = lab.toaster ? lab.toaster.position : V3(-0.2, 1.4, -2.05); const up = u > 0 ? Math.max(0, 3.2 * u - 4.9 * u * u) : 0; tt.position.set(base.x - 0.05 + i * 0.1, base.y + 0.3 + up, base.z); tt.rotation.set(0, 0, u > 0 ? u * (i ? 6 : -5) : 0); });
  if (lab.toaster) lab.toaster.scale.setScalar(1 + (t > BT.toast && t < BT.toast + 0.3 ? 0.08 * Math.sin((t - BT.toast) * 20) : 0));
  // watch shop: keeper leans over a cuckoo clock... every clock on the wall pops its bird
  { const r = shop.keeper; place(r, -0.4, 0, 39.05, Math.PI / 2); const tk = sm(BT.cuckoo, BT.cuckoo + 0.2, t); r.pose({ ...BASE(), lean: lerp(0.35, 0.0, tk), aR: [lerp(1.2, 2.7, tk), lerp(1.3, 0.3, tk)], aL: [lerp(1.0, 2.6, tk), 1.0 - 0.7 * tk], face: t < BT.cuckoo ? 'worry' : 'o', yaw: lerp(-0.2, -0.9, tk), look: [0, lerp(-0.5, 0.4, tk)] }, t); }
  shop.birds.forEach((b) => { const u = t - BT.cuckoo - b.userData.ph; const out = u > 0 ? Math.min(1, u * 6) * (1 - sm(0.7, 1.0, u)) : 0; b.position.z = b.userData.z0 + out * 0.16; b.rotation.x = Math.sin(t * 20) * 0.2 * out; b.visible = out > 0.02; });
}
function updateSet(set, t, cam) { if (set === 'C') updateC(t, cam); else if (set === 'A') updateA(t); else if (set === 'T') updateT(t); else if (set === 'I') updateI(t); }

// ---------- stat panels / tags ----------
function buildDiagrams() {
  D = makeDiagram(document.getElementById('stage'));
  dg.time = D.panel({ label: 'TUESDAY', value: '3:06 PM', color: DC.amber }); dg.wake = D.panel({ label: 'TUESDAY', value: '7:00 AM', color: DC.cyan });
  dg.mem = D.tag('🧠 MEMORY: KEPT', DC.lime); dg.sand = D.panel({ label: 'SANDWICHES EATEN', value: '0', color: DC.amber, bar: true, sub: 'SAME ONE. EVERY TIME.' });
  dg.s = ['MAYBE HIM?', 'MAYBE HIM?', 'MAYBE... THAT?'].map((s) => D.tag(s, DC.amber)); dg.x = [0, 1, 2].map(() => D.tag('✗ NOPE', DC.red)); dg.x.forEach((x) => (x.d.style.fontSize = '72px'));
  dg.c = ['HUH? · IT CHIMES BACKWARDS', 'HUH? · A FEATHER', 'HUH? · A SOUND'].map((s) => D.tag(s, DC.cyan));
  dg.clock = D.panel({ label: 'TUESDAY', value: '3:06:58', color: DC.red }); dg.skip = D.panel({ label: '3:05 PM', value: 'SANDWICH: SKIPPED', color: DC.lime }); dg.skip.d.querySelector('.dg-val').style.fontSize = '78px';
  dg.left = D.panel({ label: 'TIME LEFT', value: '2:00', color: DC.red, bar: true }); dg.cause = D.tag('THE CAUSE', DC.red); dg.causeL = D.leader(DC.red); dg.cause.d.style.fontSize = '64px';
  dg.eight = D.panel({ label: 'FIRST TIME EVER', value: '3:08 PM', color: DC.lime }); dg.wed = D.panel({ label: 'A BRAND NEW DAY', value: 'WEDNESDAY', color: DC.lime }); dg.wed.d.querySelector('.dg-val').style.fontSize = '96px';
}
function updateDiagrams(t) {
  const cam = ctx.camera; cam.updateMatrixWorld(); const fd = (a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t)); const TOP = 300;
  { const k = fd(0.3, 2.5, 0.2); const m = clk(t), s = Math.floor((m % 1) * 60); dg.time.place(540 + (t > 2.0 ? Math.sin(t * 60) * 8 : 0), TOP - 30, k); dg.time.set(`3:0${Math.floor(m)}:${String(s).padStart(2, '0')}`); }
  dg.wake.place(540, TOP - 30, fd(5.1, 7.5));
  dg.mem.place(540, TOP - 50, fd(10.1, 12.2));
  { const k = fd(12.4, 15.9); const v = SANDN(t); dg.sand.place(540, TOP - 20, k); dg.sand.set(fmt(v)); dg.sand.bar(v / 200); }
  [[17.5, BT.toast, 19.6], [19.65, BT.cuckoo, 21.85], [21.9, BT.tues, 24.6]].forEach(([a, x, b], i) => { dg.s[i].place(540, TOP - 50, fd(a, b)); dg.x[i].place(540 + Math.sin(t * 50) * 10 * (1 - sm(x, x + 0.3, t)), TOP + 60, fd(x, b, 0.12)); });
  dg.c[0].place(540, TOP - 50, fd(26.0, 28.1)); dg.c[1].place(540, TOP - 50, fd(28.35, 29.75, 0.15)); dg.c[2].place(540, TOP - 50, fd(29.95, 32.9));
  { const k = fd(31.0, 32.9); const sec = 40 + Math.floor(sm(31.0, 32.7, t) * 18); dg.clock.place(540, TOP + 110, k); dg.clock.set(`3:06:${sec}`); }
  dg.skip.place(540, TOP - 30, fd(34.1, 35.45));
  { const k = fd(35.5, 38.4); const s = 120 - Math.floor((t - 35.5) * 1.4); dg.left.place(540, TOP - 30, k); dg.left.set(`${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`); dg.left.bar(s / 120); }
  { const k = fd(BT.pigeon - 0.05, 43.95, 0.15); const p = pig.sit?.g.visible ? toPx(cam, pig.sit.g.getWorldPosition(V1).add(V3(0, 0.45, 0))) : [540, 900]; dg.causeL.draw(p, [540, TOP + 10], k, t); dg.cause.place(540, TOP + 10, k); }
  dg.eight.place(540, TOP - 20, fd(BT.eight, 48.6, 0.15)); dg.wed.place(540, TOP - 20, fd(50.0, 51.15, 0.2));
}

// ---------- overlays: VHS rewind, flash; crowd ----------
function buildOverlays() { const st = document.getElementById('stage'); vhs = makeRewind(st); fx.flash = document.createElement('div'); fx.flash.style.cssText = 'position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none'; st.insertBefore(fx.flash, document.getElementById('cap'));
  city.crumbs = Array.from({ length: 24 }, (_, i) => { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(0.022 + H(i, 1) * 0.012, 0), toon(THREE, H(i, 2) > 0.5 ? '#e8b066' : '#c88a3e')); sets.C.add(c); return c; });
  walkers.length = 0; for (let i = 0; i < 9; i++) { const r = dress(THREE, wrap(bland(SM({ scarf: false, detail: true, seed: 11 + i })), sets.C), ['business', 'jogger', 'mail', 'tourist', 'chef', 'builder', 'painter', 'musician', 'balloons'][i], { height: [1.05, 0.98, 0.95, 1.0, 1.07, 1.03, 0.94, 0.99, 0.96][i] }); r.x0 = -50 + i * 11 + H(i, 2) * 5; r.z0 = i % 3 === 0 ? 5.6 : -6.35 + (H(i, 4) - 0.5) * 0.3; r.v = (i % 2 ? 1 : -1) * (1.1 + H(i, 5) * 0.4); r.ph = H(i, 6) * 6; walkers.push(r); }
  city.patron = dress(THREE, wrap(bland(SM({ scarf: false, detail: true, seed: 40 })), sets.C), 'cafe', { height: 0.97 }); }

// ---------- camera: drone path + handheld drift, punches and shakes ----------
const nz = (t, s) => Math.sin(t * 0.53 + s) * 0.5 + Math.sin(t * 1.37 + s * 2.1) * 0.3 + Math.sin(t * 3.1 + s * 3.7) * 0.14 + Math.sin(t * 7.3 + s * 1.3) * 0.06;
const PUNCH = [[BT.bong, 2.2], [BT.wake, 1.6], [BT.gone, 1.4], [BT.toast, 1.8], [BT.cuckoo, 1.4], [BT.tues, 1.2], [BT.chime, 1.2], [BT.skip, 1.0], [BT.pigeon, 2.6], [BT.eight, 2.0], [BT.coo, 2.2]];
const SHAKE = [[BT.bong, 0.5, 0.6], [BT.wake, 0.4, 0.5], [18.0, 0.35, 0.6], [BT.chime, 0.25, 2.0], [45.75, 0.3, 0.4], [53.3, 0.6, 1.1]];
function setCam(cam, s, t) {
  const a = 0.02; cam.position.x += nz(t, 0) * a; cam.position.y += nz(t, 4) * a * 0.6; cam.position.z += nz(t, 9) * a * 0.5; cam.updateMatrixWorld();
  const r = a * 0.35; cam.rotateY(nz(t, 13) * r * 0.25); cam.rotateX(nz(t, 17) * r * 0.2); cam.rotateZ(nz(t, 21) * r * 0.5);
  for (const [t0, m, d] of SHAKE) if (t > t0 && t < t0 + d) { const e = 0.55 * m * (d > 1.5 ? 0.5 : Math.exp(-(t - t0) * 4.5)); cam.rotateZ(Math.sin(t * 31) * 0.016 * e); cam.rotateX(Math.cos(t * 23) * 0.012 * e); cam.position.y += Math.sin(t * 37) * 0.04 * e; }
  const punch = PUNCH.reduce((acc, [t0, m]) => acc + (t > t0 && t < t0 + 0.5 ? 0.5 * m * Math.exp(-(t - t0) * 6) * Math.sin(Math.min(1, (t - t0) * 14) * Math.PI / 2) : 0), 0);
  cam.fov = cam.fov * (1 + 0.012 * Math.sin(t * 0.37)) - punch; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }

// ---------- update / render ----------
const FOG = { C: ['#cbd8e6', 90, 560], A: ['#e8dcc8', 30, 60], T: ['#3a3026', 12, 60], I: ['#d8d0c0', 30, 60] };
function showSet(s) { const { scene } = ctx; for (const [k, g] of Object.entries(sets)) g.visible = k === s; scene.background = s === 'T' ? new THREE.Color('#2a2420') : null; const f = FOG[s]; scene.fog.color.set(f[0]); scene.fog.near = f[1]; scene.fog.far = f[2]; }
const TD = 0.6;
function trans(t) { let i = SHOTS.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = SHOTS.length - 1; const cur = SHOTS[i], prev = SHOTS[i - 1]; const on = !!prev && !cur.noT && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1, i }; }
export function update(tn) { const t = W(tn); const tr = trans(t); const { camera } = ctx; setCam(camera, tr.cur, t); updateHero(t); updateSet(tr.cur.set, t, camera); showSet(tr.cur.set); updateDiagrams(t);
  fxo.update(t, (at) => { const v = typeof at === 'function' ? at() : at; if (!v) return null; camera.updateMatrixWorld(); const p = toPx(camera, v); return p; });
  const v = VHS(t); const mm = clk(t); vhs.update(t, v, { label: t > 8 && t < 10 ? '⏮ GLITCH' : '◀◀ REWIND', time: t < 5 ? `15:0${Math.max(0, Math.floor(mm) % 10)}:${String(Math.floor((((mm % 1) + 1) % 1) * 60)).padStart(2, '0')}` : t > 50 ? '07:00:00' : '' });
  fx.flash.style.opacity = Math.max(sm(BT.bong, BT.bong + 0.04, t) * (1 - sm(BT.bong + 0.04, BT.bong + 0.3, t)) * 0.45, sm(BT.toast, BT.toast + 0.03, t) * (1 - sm(BT.toast + 0.03, BT.toast + 0.25, t)) * 0.25, sm(BT.eight, BT.eight + 0.04, t) * (1 - sm(BT.eight + 0.04, BT.eight + 0.4, t)) * 0.35); }
function postFx(t, s, cam) {
  const o = { shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.2, threshold: 0.9, vig: 0.24, sat: 1.24 };
  const hit = (t0, d, amp, ca) => { if (t > t0 && t < t0 + d) { const u = (t - t0) / d; o.shock = [0.5, 0.5, u * 1.1, amp * (1 - u)]; o.ca = Math.max(o.ca, ca * (1 - u)); } };
  const v = VHS(t); o.ca = Math.max(o.ca, v * 0.012); o.blur = v * 0.25; o.sat = lerp(1.24, 0.75, v);
  if (s === 'C') { hit(BT.bong, 0.7, 0.04, 0.014); hit(BT.eight, 0.7, 0.035, 0.01); if (t > 2.05 && t < 2.6) o.sat = 0.6; }
  else if (s === 'A') { hit(BT.wake, 0.5, 0.025, 0.008); if (t > 48.6) { o.bloom = 0.24; o.sat = lerp(1.28, 0.75, v); } }
  else if (s === 'I') { hit(BT.toast, 0.5, 0.03, 0.01); o.sat = Math.min(o.sat, 1.12); o.threshold = 0.96; o.bloom = 0.14; if (t > 17.9 && t < 18.6) { o.bloom = 0.24; o.threshold = 0.92; } }
  else if (s === 'T') { o.vig = 0.4; o.bloom = 0.22; o.threshold = 0.8; }
  void cam; void screenOf; return o; }
export function render(c, tn) {
  const t = W(tn); const { renderer, scene, camera } = c; const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  if (tr.on) { const tp = tr.prev.end - 1e-3, pn = shots[tr.i - 1]; shotCamera(camB, [pn], pn.end - 1e-3); camB.far = 2400; camB.updateProjectionMatrix(); setCam(camB, tr.prev, tp); camB.updateMatrixWorld();
    drawB = () => { updateHero(tp); updateSet(tr.prev.set, tp, camB); showSet(tr.prev.set); renderer.render(scene, camB); updateHero(t); updateSet(tr.cur.set, t, camera); }; }
  const o = postFx(t, tr.cur.set, camera);
  post.frame({ drawA: () => { showSet(tr.cur.set); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...o });
}

// ---------- extras: colour, life and energy (bunting, planters, steam, flocks, confetti, feather puffs, dust, comic bursts) ----------
const RAINBOW = ['#ff3d4d', '#ffb02a', '#ffe14d', '#5fd068', '#3aa0ff', '#9b5de5', '#ff6fb5'];
function buildExtras() {
  const C = sets.C, A = sets.A; const col = new THREE.Color();
  // bunting strung across the street (catenary strings of little flags)
  const flagG = new THREE.BufferGeometry().setFromPoints([V3(-0.16, 0, 0), V3(0.16, 0, 0), V3(0, -0.34, 0)]); flagG.computeVertexNormals();
  const spans = [[-44, -6.9, -40, 6.9], [-27, -6.9, -24, 6.9], [-6.5, -6.9, -3.5, 6.9], [7, -6.9, 10, 6.9], [24, -6.9, 27, 6.9]]; const fl = [];
  const lineM = new THREE.MeshBasicMaterial({ color: '#333' });
  for (const [x0, z0, x1, z1] of spans) { const a = V3(x0, 5.6, z0), b = V3(x1, 5.6, z1), mid = a.clone().lerp(b, 0.5).add(V3(0, -1.0, 0)); const cv = new THREE.QuadraticBezierCurve3(a, mid, b);
    C.add(new THREE.Mesh(new THREE.TubeGeometry(cv, 24, 0.018, 4), lineM)); const n = Math.floor(cv.getLength() / 0.55); for (let i = 1; i < n; i++) fl.push({ p: cv.getPointAt(i / n), d: cv.getTangentAt(i / n), c: RAINBOW[(i + fl.length) % RAINBOW.length], ph: i * 0.7 }); }
  city.flags = new THREE.InstancedMesh(flagG, toon(THREE, '#ffffff', { side: THREE.DoubleSide }), fl.length); city.flagData = fl;
  fl.forEach((f, i) => city.flags.setColorAt(i, col.set(f.c))); city.flags.castShadow = true; C.add(city.flags);
  // café planters bursting with flowers + window boxes
  const box = toon(THREE, '#6a4a32'); const petals = [];
  for (const px of [-3.55, 3.55]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.45, 0.45).translate(0, 0.225, 0), box); b.position.set(px, 0.16, -6.65); outline(THREE, b, 0.015); b.castShadow = true; C.add(b);
    for (let k = 0; k < 26; k++) petals.push([px + (H(k, px) - 0.5) * 0.8, 0.16 + 0.48 + H(k, 3) * 0.22, -6.65 + (H(k, 5) - 0.5) * 0.36, RAINBOW[k % RAINBOW.length], 0.05 + H(k, 7) * 0.035]); }
  const pm = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), toon(THREE, '#ffffff'), petals.length); petals.forEach(([x, y, z, c, r], i) => { M4.compose(V1.set(x, y, z), QQ.identity(), SV.set(r, r * 0.8, r)); pm.setMatrixAt(i, M4); pm.setColorAt(i, col.set(c)); }); C.add(pm);
  const leaves = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), toon(THREE, '#4f9a3a')); for (const px of [-3.55, 3.55]) { const lv = leaves.clone(); lv.scale.set(0.42, 0.14, 0.2); lv.position.set(px, 0.66, -6.65); C.add(lv); }
  // coffee steam
  const steamT = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,0.8)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  fx.steamT = steamT; city.steam = Array.from({ length: 7 }, () => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: steamT, transparent: true, depthWrite: false, opacity: 0.5 })); C.add(sp); return sp; });
  // bird flocks: around the clock tower + over the street (they fly backwards in the rewinds)
  const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.25, -0.55, 0.12, -0.05, 0, 0, -0.1, 0, 0, 0.25, 0, 0, -0.1, 0.55, 0.12, -0.05, 0, 0, -0.1, -0.08, 0, -0.35, 0.08, 0, -0.35], 3)); bg.computeVertexNormals();
  city.flock = new THREE.InstancedMesh(bg, new THREE.MeshBasicMaterial({ color: '#2b2b33', side: THREE.DoubleSide }), 46); city.flock.frustumCulled = false; C.add(city.flock);
  // confetti for 3:08
  const cg = new THREE.PlaneGeometry(0.07, 0.11); city.conf = new THREE.InstancedMesh(cg, toon(THREE, '#ffffff', { side: THREE.DoubleSide }), 260); city.conf.frustumCulled = false; for (let i = 0; i < 260; i++) city.conf.setColorAt(i, col.set(RAINBOW[i % RAINBOW.length])); C.add(city.conf);
  // feather puffs when the pigeon lands (tower hand + alarm clock)
  const mkPuff = (G) => Array.from({ length: 7 }, () => { const f = new THREE.Mesh(apt.feather.geometry, apt.feather.material); f.scale.setScalar(1.6); f.visible = false; G.add(f); return f; });
  city.puff = mkPuff(C); apt.puff = mkPuff(A);
  // warm dust motes floating in the apartment sunbeams
  const n = 260, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) pos.set([-2.8 + H(i, 1) * 5.6, 0.3 + H(i, 2) * 2.4, -2.4 + H(i, 3) * 4.6], i * 3);
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); apt.motes0 = pos.slice();
  apt.motes = new THREE.Points(pg, new THREE.PointsMaterial({ map: steamT, color: '#ffe2a8', size: 0.035, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.9 })); A.add(apt.motes);
  // screen-space comic energy (authored on the scene clock)
  fxo = makeFxOverlay(document.getElementById('stage'));
  const headAt = (dy = 0.75) => () => (hero.w.visible ? hero.head.getWorldPosition(V3(0, 0, 0)).add(V3(0, dy * 0.7, 0)) : null);
  fxo.burst('BONG!', BT.bong, { y: 700, color: '#ffe14d', star: '#ff5a3d', rot: -7, size: 150, dur: 0.75 });
  fxo.burst('RIIING!', 4.66, { y: 760, color: '#ffffff', star: '#3a8bff', rot: 6, size: 120, dur: 0.6 });
  fxo.burst('POOF!', BT.gone + 0.02, { y: 820, color: '#ffffff', star: '#9b5de5', rot: -5, size: 130, dur: 0.7 });
  fxo.burst('NOM', 12.7, { x: 330, y: 980, color: '#ffe14d', star: '#ff6fb5', rot: -10, size: 90, dur: 0.6, points: 10 });
  fxo.burst('NOM', 13.35, { x: 380, y: 930, color: '#ffe14d', star: '#ff6fb5', rot: 8, size: 80, dur: 0.55, points: 10 });
  fxo.burst('POP!', BT.toast, { at: () => lab.toaster?.getWorldPosition(V3(0, 0, 0)).add(V3(0, 0.55, 0)), color: '#ffe14d', star: '#ff3d4d', rot: -8, size: 140, dur: 0.85 });
  fxo.burst('CUCKOO!', BT.cuckoo + 0.03, { x: 760, y: 700, color: '#ffe14d', star: '#2a9d8f', rot: 5, size: 100, dur: 0.9 });
  fxo.burst('WOMP WOMP', BT.tues + 0.15, { y: 1060, color: '#dfe6f0', star: '#56607a', rot: -4, size: 80, dur: 1.0, points: 12 });
  fxo.burst('!GNOB', BT.chime + 0.05, { y: 760, color: '#ffe14d', star: '#5ad1ff', rot: 8, size: 140, dur: 0.9 });
  fxo.burst('?!', 30.05, { at: headAt(), color: '#ffffff', star: '#3a8bff', rot: -6, size: 110, dur: 0.9, points: 10 });
  fxo.burst('ZOOM!', 33.5, { y: 760, color: '#ffffff', star: '#e23038', rot: -10, size: 140, dur: 0.7 });
  fxo.burst('!', BT.sees + 0.05, { at: headAt(), color: '#ffe14d', star: '#e23038', rot: 0, size: 130, dur: 0.9, points: 9 });
  fxo.burst('COO.', BT.pigeon + 0.2, { y: 640, color: '#ffffff', star: '#7a6a9a', rot: -5, size: 110, dur: 0.9 });
  fxo.burst('DING!', BT.eight, { y: 680, color: '#ffe14d', star: '#5fd068', rot: -6, size: 150, dur: 0.9 });
  fxo.burst('COO', BT.coo, { y: 720, color: '#ffffff', star: '#ff3d4d', rot: 5, size: 180, dur: 0.75, shake: 2 });
  fxo.speed(2.65, 4.5, { amt: 0.6 }); fxo.speed(33.55, 35.4, { amt: 1 }); fxo.speed(35.5, 38.35, { mode: 'up', amt: 0.8 }); fxo.speed(40.2, 41.45, { amt: 0.45 }); fxo.speed(53.35, 54.4, { amt: 0.7 });
  const hue = { C: 32, A: 18, I: 330, T: 40 }; SHOTS.forEach((sh, i) => { if (i && !sh.noT) fxo.leak(sh.start - 0.15, { dur: 0.75, hue: hue[sh.set] }); });
}
function updateExtrasC(t, a) {
  const col = new THREE.Color();
  // bunting flutters in the breeze
  city.flagData.forEach((f, i) => { const sw = Math.sin(t * 3.1 + f.ph) * 0.35; QQ.setFromEuler(EE.set(sw, Math.atan2(f.d.x, f.d.z) + Math.PI / 2, 0)); M4.compose(f.p, QQ, SV.set(1, 1, 1)); city.flags.setMatrixAt(i, M4); }); city.flags.instanceMatrix.needsUpdate = true;
  // steam curling up from the cup
  const cup = V3(TABLE.x - 0.2, TABLE.y + 0.86, TABLE.z + 0.15); city.steam.forEach((sp, i) => { const ph = (a * 0.45 + i / city.steam.length) % 1; sp.position.copy(cup).add(V3(Math.sin(ph * 6 + i) * 0.04, ph * 0.45, Math.cos(ph * 5 + i) * 0.03)); sp.scale.setScalar(0.05 + ph * 0.16); sp.material.opacity = 0.45 * Math.sin(Math.PI * ph); });
  // flocks (ambient time: they reverse in the rewinds)
  for (let i = 0; i < 46; i++) { const tower = i < 28, r = tower ? 14 + H(i, 1) * 14 : 18 + H(i, 2) * 14, w = (tower ? 0.22 : 0.3) * (H(i, 3) > 0.5 ? 1 : -1) * (0.8 + H(i, 4) * 0.4), ang = a * w + H(i, 5) * 6.28;
    const cx = tower ? TW.x : -2, cz = tower ? TW.z + 4 : 10, cy = tower ? 52 + H(i, 6) * 12 + Math.sin(a * 0.7 + i) * 1.2 : 24 + H(i, 7) * 6;
    V1.set(cx + Math.cos(ang) * r, cy, cz + Math.sin(ang) * r * 0.7); const head = Math.atan2(-Math.sin(ang) * Math.sign(w), Math.cos(ang) * 0.7 * Math.sign(w));
    const flap = 0.25 + 0.75 * Math.abs(Math.sin(t * 11 + i * 1.7)); QQ.setFromEuler(EE.set(0, head, Math.sin(ang) * 0.3 * Math.sign(w))); M4.compose(V1, QQ, SV.set(tower ? 1.1 : 0.7, flap * (tower ? 1.1 : 0.7), tower ? 1.1 : 0.7)); city.flock.setMatrixAt(i, M4); }
  city.flock.instanceMatrix.needsUpdate = true;
  // confetti at 3:08: bursts from the ledge, flutters down
  const cu = t - BT.eight; city.conf.visible = cu > 0 && cu < 3.4;
  if (city.conf.visible) { const o = V3(-14.6, LEDGE_Y + 1.6, LEDGE_Z + 0.4); for (let i = 0; i < 260; i++) { const vx = (H(i, 1) - 0.5) * 7, vy = 3 + H(i, 2) * 5, vz = (H(i, 3) - 0.2) * 5, d = (1 - Math.exp(-2.2 * cu)) / 2.2;
      V1.set(o.x + vx * d + Math.sin(cu * 3 + i) * 0.15 * cu, o.y + vy * d - 1.1 * cu * cu * 0.5 - 0.6 * cu, o.z + vz * d); QQ.setFromEuler(EE.set(cu * (5 + H(i, 4) * 8), cu * 3 + i, cu * (4 + H(i, 5) * 6))); M4.compose(V1, QQ, SV.set(1, 1, 1)); city.conf.setMatrixAt(i, M4); } city.conf.instanceMatrix.needsUpdate = true; }
  // feather puff where the pigeon lands on the minute hand
  puff(city.puff, t - 40.0, tower ? perchPoint('C', 0.6) : V3(0, 0, 0)); void col;
}
function puff(list, u, at) { list.forEach((f, i) => { f.visible = u > 0 && u < 2.2; if (!f.visible) return; const a = i / list.length * 6.28; f.position.copy(at).add(V3(Math.cos(a) * 0.5 * (1 - Math.exp(-u * 3)) + Math.sin(u * 3 + i) * 0.08, 0.15 + 0.35 * (1 - Math.exp(-u * 4)) - u * 0.32, Math.sin(a) * 0.3 * (1 - Math.exp(-u * 3))));
  f.rotation.set(Math.sin(u * 4 + i) * 0.8, u * 2 + i, Math.cos(u * 3 + i) * 0.9); f.material.opacity = 1; }); }
function updateExtrasA(t) {
  const p = apt.motes.geometry.attributes.position, o = apt.motes0; for (let i = 0; i < p.count; i++) p.setXYZ(i, o[i * 3] + Math.sin(t * 0.3 + i) * 0.12, o[i * 3 + 1] + ((t * 0.05 + H(i, 9)) % 1) * 0.3 - 0.15, o[i * 3 + 2] + Math.cos(t * 0.25 + i * 1.3) * 0.12); p.needsUpdate = true;
  puff(apt.puff, t - 51.95, V3(NSTAND.x + 0.05, (apt.alarmTop ?? 0.85) + 0.1, NSTAND.z + 0.02)); apt.puff.forEach((f) => f.scale.setScalar(0.9));
}
