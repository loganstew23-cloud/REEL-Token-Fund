// What if everyone lost their sense of self except you? (L9 standard; hook twist = ERASE-WAVE pull-back:
// faces wipe blank person by person outward from you). Instanced crowd = one rig posed per template and stamped
// on hundreds of people, so the crowd copies you in perfect sync. Street set S (realistic sky/ridges/trees,
// storefronts, salon window with fake mirror reflection), x-ray brain blueprint B.
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { toon, outline, skyGradient, toonRamp } from '/engine/kit/toon.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { shotCamera } from '/engine/camera.js';
import { makePost, screenOf } from '/engine/kit/post.js';
import { makeDiagram, toPx, fmt, C as DC } from '/engine/kit/diagram.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { makeSkyDome, makeRidges, forest, treeGeo, grassClumps } from '/engine/kit/nature.js';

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
const SW = 0.15;
const SUNDIR = new THREE.Vector3(0.26, 0.3, -0.92).normalize();                         // sidewalk height
const gnd = (x) => (Math.abs(x) > 5 ? SW : 0);
const T_ERASE = 1.72, T_STOP = 6.45, T_TURN = 20.9, T_COPY = 24.47, T_END = 43.35;

// hook camera: low push on the face (crowd hidden below frame), then a fast pull-back reveals the erase wave
// hook keyframes: [t, pos, look, fov, ease-in-power]; 'F' = the face the camera crash-zooms into
const HOOK = [[0, [0.55, 1.78, -1.7], [0.35, 1.68, -9], 40], [1.27, [0.6, 1.76, -0.3], [0.35, 1.7, -8], 38], [1.72, 'F', 1.25, 27], [1.98, 'F', 1.0, 25], [3.1, [0.9, 4.9, 4.7], [0, 0.6, -16], 54], [3.42, [1.25, 2.05, 10.4], [0, 1.85, 6], 42], [4.04, [0.32, 1.9, 7.25], [0, 1.88, 6], 30]];
let hookFace = null; const QA = new THREE.Quaternion(), QB = new THREE.Quaternion(), HO = new THREE.PerspectiveCamera();
function hookKey(i, t) { const k = HOOK[i]; if (k[1] !== 'F') return { pos: new THREE.Vector3(...k[1]), look: new THREE.Vector3(...k[2]), fov: k[3] };
  if (!hookFace) { { const fr = people.filter((q) => q.z0 < 3 && q.z0 > -27 && q.dir > 0); const zm = Math.max(...fr.map((q) => q.z0)); hookFace = fr.filter((q) => q.z0 > zm - 0.6).sort((a, b) => Math.abs(a.x0 - 0.5) - Math.abs(b.x0 - 0.5))[0]; } } const f = personXform(hookFace, 1.9); const F = new THREE.Vector3(f.x, f.g + 1.8 * hookFace.s, f.z);
  return { pos: F.clone().add(new THREE.Vector3(0.12, 0.04, k[2])), look: F, fov: k[3] }; }
function hookCamQ(cam, t) { let i = 0; while (i < HOOK.length - 2 && t >= HOOK[i + 1][0]) i++; const a = hookKey(i, t), b = hookKey(i + 1, t); const u = Math.min(1, Math.max(0, (t - HOOK[i][0]) / (HOOK[i + 1][0] - HOOK[i][0])));
  const e = i === 1 ? u * u * u : i === 3 ? 1 - (1 - u) ** 3 : i === 4 ? (u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2) : i === 5 ? 0.35 * u + 0.65 * (1 - (1 - u) ** 4) : u * u * (3 - 2 * u);
  HO.position.copy(a.pos); HO.lookAt(a.look); QA.copy(HO.quaternion); HO.position.copy(b.pos); HO.lookAt(b.look); QB.copy(HO.quaternion);
  cam.position.lerpVectors(a.pos, b.pos, e); cam.quaternion.slerpQuaternions(QA, QB, e); cam.fov = lerp(a.fov, b.fov, e); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
const hookCam = (t) => { const k = sm(1.9, 2.65, t), d = sm(2.65, 4.04, t);
  return P(lerp(0, 0.6 + 0.4 * d, k), lerp(lerp(1.28, 1.4, sm(0, 1.9, t)), 3.4 + 0.2 * d, k), lerp(lerp(8.9, 7.75, 1 - (1 - Math.min(1, t / 1.9)) ** 3), 15.5 + 1.0 * d, k),
    0, lerp(1.85, 1.3, k), lerp(6, -6, k)); };
export const shots = [
  { set: 'S', start: 0, end: 4.04, move: 'push', fov: 34, from: hookCam(0), to: hookCam(4) },
  { set: 'S', start: 4.04, end: 7.63, move: 'orbit', fov: 48, from: P(6.4, 2.5, 13.6, 0, 1.3, -1), to: P(2.4, 3.3, 15.4, 0, 1.3, -1) },
  { set: 'B', start: 7.63, end: 12.05, move: 'push', fov: 40, from: P(B - 2.5, 2.1, 6.6, B, 1.6, 0), to: P(B + 2, 2, 6.2, B, 1.6, 0) },
  { set: 'S', start: 12.05, end: 16.49, move: 'orbit', fov: 44, from: P(3.4, 2.0, 5.6, 0.05, 1.6, 4.55), to: P(3.2, 1.9, 3.6, 0.05, 1.6, 4.55) },
  { set: 'S', start: 16.49, end: 17.76, move: 'push', fov: 40, from: P(6.05, 1.3, 3.35, 9.1, 0.55, 2.3), to: P(6.3, 1.25, 3.25, 9.1, 0.55, 2.3) },
  { set: 'S', start: 17.76, end: 19.09, move: 'push', fov: 50, from: P(5.9, 2.25, -2.35, 9.2, 1.1, -0.2), to: P(6.1, 2.2, -2.2, 9.2, 1.1, -0.2) },
  { set: 'S', start: 19.09, end: 20.88, move: 'orbit', fov: 46, from: P(4.3, 2.0, 5.4, 8.7, 1.8, -0.5), to: P(4.0, 1.95, 4.6, 8.7, 1.8, -0.2) },
  { set: 'S', start: 20.88, end: 22.87, move: 'push', fov: 46, from: P(1.7, 1.0, 9.2, 0.1, 1.85, -4), to: P(1.45, 1.1, 8.0, 0.1, 1.85, -4) },
  { set: 'S', start: 22.87, end: 27.36, move: 'push', fov: 46, from: P(1.4, 2.3, 11.5, -0.2, 1.7, 2), to: P(1.2, 2.1, 10.4, -0.2, 1.7, 2) },
  { set: 'S', start: 27.36, end: 30.12, move: 'push', fov: 50, from: P(-2.2, 3.6, 13.4, 0.5, 1.2, 3.5), to: P(-1.9, 3.3, 12.6, 0.5, 1.2, 3.5) },
  { set: 'S', start: 30.12, end: 34.69, move: 'orbit', fov: 50, from: P(0, 19, 23, 0, 0, 3), to: P(4, 26, 29, 0, 0, 1) },
  { set: 'S', start: 34.69, end: 38.22, move: 'push', fov: 46, from: P(-2.5, 2.35, 16.8, -4.1, 1.05, 10.0), to: P(-2.8, 2.2, 16.0, -4.1, 1.0, 10.0) },
  { set: 'S', start: 38.22, end: 41.6, move: 'dolly', fov: 30, from: P(4.6, 2.05, 2.4, 8.6, 1.9, 0.6), to: P(6.0, 2.0, 1.9, 8.6, 1.9, 0.6) },
  { set: 'S', start: 41.6, end: T_END, move: 'push', fov: 56, from: P(8.3, 1.98, 0.62, HW[0], 1.92, HW[1]), to: P(8.15, 1.97, 0.7, HW[0], 1.94, HW[1]) },
  { set: 'S', start: T_END, end: 48.0, move: 'push', fov: 40, from: P(1.0, 2.1, 10.8, 0, 1.7, 6), to: P(0.55, 1.78, 3.6, 0.35, 1.68, -6) },
];

// ---------- helpers ----------
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); }
const M4 = new THREE.Matrix4(), M5 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), SV = new THREE.Vector3(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
const C3 = (a) => new THREE.Color(a);
let tod, todW, chimp; let ctx, sets = {}, sky, sun, hemi, fill, bpBg, post, camB, D, dg = {}, fx = {}, st = {}, hero, heroW, m1, m1W, wom, womW, rw, rwW, rh, rhW, crowd = [], people = [], far = {}, br = {};

export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c; toonRamp(THREE, [0.34, 0.56, 0.8, 1.0]);
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  camera.far = 2400; camera.updateProjectionMatrix(); scene.fog = new THREE.Fog('#e8eef4', 60, 420);
  for (const [k, x] of [['S', 0], ['B', B]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  bpBg = skyGradient(THREE, '#030a1c', '#0a1d42', '#123a74');
  buildStreet(); buildSalon(); buildCast(); buildCrowd(); buildBrain(); buildDiagrams();
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 0.9, pr: 1.25 });
  fx.grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, sh: { value: new THREE.Color('#1c3340') }, hi: { value: new THREE.Color('#ffe2c0') }, amt: { value: 0.12 }, grain: { value: 0.035 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uT, amt, grain; uniform vec3 sh, hi; varying vec2 vUv;
      float rnd(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + uT * 61.7) * 43758.5453); }
      void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb; float l = dot(c, vec3(.299, .587, .114));
        c = mix(c, c * (1. + (hi - .5) * .4), smoothstep(.45, 1., l) * amt * 2.); c = mix(c, c + (sh - .1) * .35, (1. - smoothstep(0., .45, l)) * amt * 2.);
        c = c + (c - .5) * .08 * (1. - abs(c - .5) * 2.); c += (rnd(vUv * 1000.) - .5) * grain; gl_FragColor = vec4(clamp(c, 0., 1.), 1.); }` });
  post.composer.insertPass(fx.grade, post.composer.passes.length - 1); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 2400);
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

function buildStreet() { // seaside boardwalk: ocean + beach on the west (x<0), pastel shops + Hall of Mirrors on the east
  const G = sets.S; fx.u = { uTime: { value: 0 } };
  sun = new THREE.DirectionalLight('#fff0d8', 2.3); sun.position.copy(SUNDIR).multiplyScalar(130).add(new THREE.Vector3(0, 0, 2)); G.add(sun); G.add(sun.target); sun.target.position.set(0, 0, 2);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.05; sun.shadow.radius = 3; Object.assign(sun.shadow.camera, { left: -32, right: 32, top: 45, bottom: -45, near: 20, far: 300 });
  hemi = new THREE.HemisphereLight('#d6e6ff', '#b8a684', 1.25); G.add(hemi); fill = new THREE.DirectionalLight('#cfe0ff', 0.9); fill.position.set(-20, 25, 60); G.add(fill);
  sky = makeSkyDome(THREE, { r: 1600, sun: SUNDIR.toArray(), zenith: '#3a72d0', horizon: '#e8eef4', warm: '#ffd9b0', cover: 0.45 }); G.add(sky);
  { const gt = glowTex([[0, 'rgba(255,250,230,1)'], [0.08, 'rgba(255,236,190,0.85)'], [0.3, 'rgba(255,210,150,0.25)'], [1, 'rgba(255,190,120,0)']]); fx.glare = new THREE.Sprite(new THREE.SpriteMaterial({ map: gt, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }));
    fx.glare.position.copy(SUNDIR).multiplyScalar(1400); fx.glare.scale.setScalar(520); fx.glare.renderOrder = -5; G.add(fx.glare); }
  // coastal mountains: an arc behind the town and a headland curling out to sea ahead
  G.add(makeRidges(THREE, { cx: 0, cz: 0, r0: 380, r1: 1150, h: 240, haze: '#e8eef4', grass: '#6f9a5a', seed: 7, na: 260, nr: 36, freq: 0.006, arc: [-0.86 * Math.PI, 0.62 * Math.PI] }));
  // ocean: shader water (waves, sky fresnel, sun glitter, shallow turquoise near shore)
  fx.sea = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uZen: { value: new THREE.Color('#3a72d0') }, uHor: { value: new THREE.Color('#e8eef4') }, uSun: { value: SUNDIR.clone() }, uSunC: { value: new THREE.Color('#fff0d0') } },
    vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float uT; uniform vec3 uZen, uHor, uSun, uSunC; varying vec3 vW;
      float hs(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hs(i), hs(i+vec2(1,0)), f.x), mix(hs(i+vec2(0,1)), hs(i+vec2(1,1)), f.x), f.y); }
      float hgt(vec2 p){ float t = uT; return 0.5*sin(p.x*0.11 + t*0.9) + 0.35*sin(p.y*0.17 - p.x*0.05 + t*1.3) + 0.5*vn(p*0.35 + vec2(t*0.25, t*0.1)) + 0.25*vn(p*1.3 - vec2(t*0.4, 0.)); }
      void main(){ vec2 p = vW.xz; float d = length(vW.xz - cameraPosition.xz); float e = 0.15; float sc = mix(0.55, 0.12, smoothstep(40., 500., d));
        vec3 n = normalize(vec3(-(hgt(p+vec2(e,0.))-hgt(p-vec2(e,0.)))*sc/(2.*e), 1., -(hgt(p+vec2(0.,e))-hgt(p-vec2(0.,e)))*sc/(2.*e)));
        vec3 v = normalize(cameraPosition - vW); vec3 r = reflect(-v, n); float f = 0.06 + 0.94 * pow(1. - max(dot(n, v), 0.), 5.);
        vec3 sky = mix(uHor, uZen, clamp(r.y * 2.2, 0., 1.)); float shore = smoothstep(-95., -62., vW.x);
        vec3 deep = mix(vec3(0.02, 0.13, 0.22), vec3(0.03, 0.38, 0.45), shore) * (0.55 + 0.45 * uHor);
        vec3 col = mix(deep, sky, f); float g = pow(max(dot(r, uSun), 0.), 350.) * 6. + pow(max(dot(r, uSun), 0.), 40.) * 0.25; col += uSunC * g;
        float foam = smoothstep(0.82, 0.98, vn(p*0.6 + vec2(uT*0.3, 0.))) * 0.35 * (1. - smoothstep(60., 300., d)); col = mix(col, vec3(0.95), foam * 0.5);
        col = mix(col, uHor, smoothstep(250., 1500., d)); gl_FragColor = vec4(col, 1.); }` });
  { const o = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000).rotateX(-Math.PI / 2), fx.sea); o.position.set(-2060, -2.05, 0); G.add(o); }
  // beach: sand sloping from the boardwalk down to the water, wet band + foam lines
  { const g = new THREE.PlaneGeometry(64, 700, 64, 140).rotateX(-Math.PI / 2); g.translate(-8.6 - 32, 0, -120); const p = g.attributes.position, col = [], c = new THREE.Color();
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); const k = (-8.6 - x) / 64; const y = -1.55 - k * 0.55 + 0.12 * Math.sin(z * 0.08 + x * 0.3) * (1 - k) + (H(Math.round(x * 3), Math.round(z * 3)) - 0.5) * 0.03; p.setY(i, y);
      c.set('#ecd3a0').lerp(C3('#e0c088'), H(Math.round(x), Math.round(z * 0.5))); if (x < -60) c.lerp(C3('#a88c62'), Math.min(1, (-60 - x) / 6)); col.push(c.r, c.g, c.b); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); const sand = new THREE.Mesh(g, toon(THREE, '#ffffff', { vertexColors: true })); sand.receiveShadow = true; G.add(sand);
    fx.foam = [0, 1, 2].map((k) => { const f = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 700).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: canvasTex(64, 8, (x, w, h) => { const gg = x.createLinearGradient(0, 0, w, 0); gg.addColorStop(0, 'rgba(255,255,255,0)'); gg.addColorStop(0.7, 'rgba(255,255,255,0.85)'); gg.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gg; x.fillRect(0, 0, w, h); }), transparent: true, depthWrite: false }));
      f.position.set(-72 - k * 4, -2.0, -120); G.add(f); return f; }); }
  // boardwalk deck: planks across the walk, raised side decks, pilings + fascia on the beach side
  const plank = (dir) => canvasTex(512, 512, (x, w, h) => { const n = 8; for (let i = 0; i < n; i++) { const v = 0.85 + H(i, dir + 1) * 0.25; x.fillStyle = `rgb(${Math.round(176 * v)},${Math.round(138 * v)},${Math.round(98 * v)})`; dir ? x.fillRect(0, i * h / n, w, h / n) : x.fillRect(i * w / n, 0, w / n, h);
      for (let k = 0; k < 40; k++) { x.fillStyle = `rgba(${H(k, i) > 0.5 ? '90,64,40' : '220,190,150'},0.18)`; dir ? x.fillRect(H(k, i + 3) * w, i * h / n + H(i, k) * h / n, 30 + H(k, 9) * 120, 2) : x.fillRect(i * w / n + H(i, k) * w / n, H(k, i + 3) * h, 2, 30 + H(k, 9) * 120); }
      x.fillStyle = '#4a3624'; dir ? x.fillRect(0, i * h / n, w, 4) : x.fillRect(i * w / n, 0, 4, h); x.fillStyle = '#3a2a1c'; for (let s = 0; s < 4; s++) dir ? x.fillRect(s * w / 4 + 8, i * h / n + 10, 5, 5) : x.fillRect(i * w / n + 10, s * h / 4 + 8, 5, 5); } });
  { const t1 = plank(1); t1.repeat.set(2.5, 120); const deck = new THREE.Mesh(new THREE.PlaneGeometry(10, 400).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: t1 })); deck.position.set(0, 0, -80); deck.receiveShadow = true; G.add(deck);
    const t2 = plank(0); t2.repeat.set(1, 110); for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.BoxGeometry(3.5, SW, 400).translate(0, SW / 2, 0), toon(THREE, '#ffffff', { map: t2 })); sw.position.set(s * 6.75, 0, -80); sw.receiveShadow = true; G.add(sw);
      const lip = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 400), toon(THREE, '#7a5a3c')); lip.position.set(s * 5.05, 0.08, -80); lip.receiveShadow = true; G.add(lip); }
    const fas = new THREE.Mesh(new THREE.BoxGeometry(0.3, 2.2, 400), toon(THREE, '#6a4c32')); fas.position.set(-8.62, -1.0, -80); G.add(fas); const pil = []; for (let z = 118; z > -280; z -= 3) pil.push(new THREE.CylinderGeometry(0.17, 0.2, 2.4, 10).translate(-8.4, -1.2, z));
    const pm = new THREE.Mesh(mergeGeometries(pil), toon(THREE, '#5a4430')); pm.castShadow = true; G.add(pm); }
  // white railing along the beach edge
  { const rg = []; for (let z = 118; z > -280; z -= 2.2) { rg.push(bx(0.12, 1.1, 0.12, -8.45, SW, z)); for (let k = 0; k < 4; k++) rg.push(bx(0.04, 0.85, 0.04, -8.45, SW + 0.1, z - 0.44 - k * 0.44)); }
    rg.push(bx(0.16, 0.08, 400, -8.45, SW + 1.08, -80)); rg.push(bx(0.08, 0.06, 400, -8.45, SW + 0.12, -80)); const rm = new THREE.Mesh(mergeGeometries(rg.map((g) => g.toNonIndexed())), toon(THREE, '#f4f1ea')); rm.castShadow = true; outline(THREE, rm, 0.015); G.add(rm); }
  // pastel boardwalk shops (east side) with striped awnings and painted sign boards
  const kinds = [facadeTex(0), facadeTex(1), facadeTex(2), facadeTex(3)]; const cols = ['#f6d6c8', '#cfe8e0', '#f3e3b0', '#d6e2f2', '#f2c6d4', '#e2f0d0', '#fbe8d6', '#c8dff0'];
  const groups = new Map(); const add = (kind, col, geo) => { const key = kind + col; if (!groups.has(key)) groups.set(key, { kind, col, geos: [] }); groups.get(key).geos.push(geo); };
  const trimG = [], darkG = [], roofG = [], awn = [], signs = []; const NAMES = ['ARCADE', 'SALT WATER TAFFY', 'SURF SHOP', 'PIZZA', 'FRIES', 'SOUVENIRS', 'ICE CREAM', 'FUDGE', 'T-SHIRTS', 'LEMONADE'];
  { const s = 1; let z = 64, i = 0;
    while (z > -230) { const w = 7 + H(i, 4) * 8; const zc = z - w / 2; i++; z -= w + 0.05; if (zc - w / 2 < 10.5 && zc + w / 2 > -9.5) continue;
      const tall = H(i, 5) > 0.86; const h = tall ? 26 + H(i, 9) * 16 : 7 + H(i, 8) * 7; const kind = tall ? 1 : H(i, 11) > 0.5 ? 2 : 0; const col = cols[Math.floor(H(i, 13) * cols.length)];
      const d = 14, cx = s * (8.5 + d / 2), P0 = 4.4; const shaft = boxGeo(d, h - P0, w, 12, 12); shaft.translate(cx, P0, zc); add(kind, col, shaft); const pod = boxGeo(d + 0.1, P0, w + 0.02, 24, P0); pod.translate(cx, 0, zc); add(3, '#ffffff', pod);
      trimG.push(bx(0.5, 0.35, w + 0.1, 8.5, P0 - 0.1, zc)); trimG.push(bx(0.9, 0.55, w + 0.3, 8.55, h - 0.2, zc)); trimG.push(bx(0.3, 0.9, w, 8.4, h, zc)); roofG.push(bx(d - 0.4, 0.05, w - 0.4, cx, h, zc));
      for (let q = 0; q < Math.floor(w / 6); q++) awn.push({ x: 8.5, z: zc - w / 2 + 3 + q * 6, s, w: 5.4, col: H(i, q + 40) }); if (!tall && h > 8) signs.push({ z: zc, w: Math.min(w - 1, 7), y: P0 + 1.3, name: NAMES[i % NAMES.length], c: i }); } }
  for (const { kind, col, geos } of groups.values()) { const m = new THREE.Mesh(mergeGeometries(geos), toon(THREE, col, { map: kinds[kind] })); m.castShadow = m.receiveShadow = true; if (kind !== 3) outline(THREE, m, 0.05); G.add(m); }
  const addM = (gs, col, o = 0) => { const m = new THREE.Mesh(mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g))), toon(THREE, col)); m.castShadow = m.receiveShadow = true; if (o) outline(THREE, m, o); G.add(m); return m; };
  addM(trimG, '#ffffff', 0.03); addM(roofG, '#7d8189');
  const awT = ['#e63946', '#2a9d8f', '#3a6ea8', '#f4a261', '#ef6f9a'].map((c) => canvasTex(128, 32, (x, w, h) => { x.fillStyle = c; x.fillRect(0, 0, w, h); x.fillStyle = '#ffffff'; for (let k = 0; k < w; k += 32) x.fillRect(k, 0, 16, h); }));
  const awG = new Map(); for (const a of awn) { const ci = Math.floor(a.col * 5); const g2 = new THREE.PlaneGeometry(a.w, 1.6); g2.rotateX(-Math.PI / 2); g2.rotateY(Math.PI / 2); g2.rotateZ(a.s * 0.45); g2.translate(a.x - a.s * 0.75, 3.7, a.z);
    const uv = g2.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * a.w / 1.2); if (!awG.has(ci)) awG.set(ci, []); awG.get(ci).push(g2); }
  for (const [ci, gs] of awG) { const m = new THREE.Mesh(mergeGeometries(gs), toon(THREE, '#ffffff', { map: awT[ci], side: THREE.DoubleSide })); m.castShadow = true; G.add(m); }
  const SC = ['#e63946', '#2a6fdb', '#1f8a70', '#f08a24', '#8a3ab9']; fx.shopSigns = signs.map((s) => { const tx = canvasTex(512, 96, (x, w, h) => { x.fillStyle = '#fffaf0'; x.fillRect(0, 0, w, h); x.strokeStyle = SC[s.c % 5]; x.lineWidth = 10; x.strokeRect(5, 5, w - 10, h - 10); x.fillStyle = SC[s.c % 5]; x.font = 'bold 58px "Arial Black", Impact, sans-serif'; x.textAlign = 'center'; x.fillText(s.name, w / 2, 68, w - 40); });
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.1, s.w), [toon(THREE, '#ffffff'), toon(THREE, '#ffffff', { map: tx }), toon(THREE, '#ffffff'), toon(THREE, '#ffffff'), toon(THREE, '#ffffff'), toon(THREE, '#ffffff')]); m.material[1].map.rotation = 0; m.position.set(8.38, s.y, s.z); m.rotation.y = Math.PI; G.add(m); return m; });
  // hazy hillside town beyond the shops (keeps the name fx.skyline for the mood tint)
  { const parts = []; for (let i = 0; i < 260; i++) { const a = -0.45 * Math.PI + H(i, 31) * 0.95 * Math.PI, r = 230 + H(i, 32) * 120; const hh = 6 + H(i, 33) ** 2 * 26; const b = new THREE.BoxGeometry(10 + H(i, 34) * 10, hh, 10); b.translate(0, hh / 2 + Math.max(0, (r - 230) * 0.35), 0); b.rotateY(-a); b.translate(Math.cos(a) * r, 0, Math.sin(a) * r); parts.push(b); }
    G.add(new THREE.Mesh(mergeGeometries(parts), new THREE.MeshBasicMaterial({ color: '#b9c6d8', fog: false }))); fx.skyline = G.children[G.children.length - 1]; }
  const trees = []; for (let i = 0; i < 900; i++) { const a = -0.8 * Math.PI + H(i, 41) * 1.35 * Math.PI, r = 200 + H(i, 42) * 120; const x = Math.cos(a) * r; if (x < 30) continue; trees.push({ x, z: Math.sin(a) * r, y: Math.max(0, (r - 230) * 0.35), s: 4 + H(i, 43) * 3, kind: i % 3 ? 'oak' : 'pine' }); }
  G.add(forest(THREE, trees, { shadow: false }));
  // palms in planters along both edges + dune grass on the beach
  const st3 = []; for (const s of [-1, 1]) for (let z = 46; z > -200; z -= 11) if (!(s > 0 && z + 4 > -8 && z + 4 < 9)) st3.push({ x: s * 7.3, z: z + (s > 0 ? 4 : 0), y: SW, s: 0.95 + H(z, s) * 0.25 }); buildPalms(G, st3);
  { const pm = toon(THREE, '#8a7a66'); const pg = []; for (const t of st3) pg.push(new THREE.CylinderGeometry(0.62, 0.55, 0.5, 14).translate(t.x, SW + 0.25, t.z)); const m = new THREE.Mesh(mergeGeometries(pg), pm); m.castShadow = m.receiveShadow = true; outline(THREE, m, 0.02); G.add(m); }
  fx.trees = st3; buildPalms(G, Array.from({ length: 26 }, (_, i) => ({ x: -16 - H(i, 71) * 30, z: 40 - i * 14 + H(i, 72) * 6, y: -1.7 - H(i, 71) * 0.4, s: 1.1 + H(i, 73) * 0.3 })));
  { const pts = []; for (let i = 0; i < 2600; i++) { const x = -9.2 - H(i, 81) ** 1.8 * 18, z = 60 - H(i, 82) * 300; pts.push([x, -1.55 - (-8.6 - x) / 64 * 0.55, z]); } const gc = grassClumps(THREE, fx.u, pts, { h: 0.55, k: 1.4 }); G.add(gc); }
  // beach life: striped umbrellas, towels, a lifeguard tower
  { const uc = ['#e63946', '#2a9d8f', '#f4a261', '#3a6ea8', '#ef6f9a']; for (let i = 0; i < 22; i++) { const x = -22 - H(i, 91) * 30, z = 30 - i * 11 + H(i, 92) * 5, y = -1.55 - (-8.6 - x) / 64 * 0.55; const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.z = (H(i, 93) - 0.5) * 0.25; G.add(g);
      const st = canvasTex(256, 32, (c, w, h) => { for (let k = 0; k < 8; k++) { c.fillStyle = k % 2 ? '#ffffff' : uc[i % 5]; c.fillRect(k * 32, 0, 32, h); } }); const can = new THREE.Mesh(new THREE.ConeGeometry(1.4, 0.55, 16, 1, true), toon(THREE, '#ffffff', { map: st, side: THREE.DoubleSide })); can.position.y = 2.1; can.castShadow = true; outline(THREE, can, 0.03); g.add(can);
      const po = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 2.2, 8), toon(THREE, '#f2f2f2')); po.position.y = 1.05; g.add(po); const tw = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.8).rotateX(-Math.PI / 2), toon(THREE, uc[(i + 2) % 5])); tw.position.set(1.0, 0.03, 0.4); tw.rotation.y = H(i, 94); g.add(tw); }
    const lg = new THREE.Group(); lg.position.set(-34, -1.85, -6); G.add(lg); const wm = toon(THREE, '#f4f1ea'); for (const [a, b] of [[-0.7, -0.7], [0.7, -0.7], [-0.7, 0.7], [0.7, 0.7]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.14, 3, 0.14), wm); l.position.set(a, 1.5, b); lg.add(l); }
    const hut = new THREE.Mesh(new THREE.BoxGeometry(2, 1.5, 2), toon(THREE, '#e63946')); hut.position.y = 3.75; hut.castShadow = true; outline(THREE, hut, 0.03); lg.add(hut); const rf = new THREE.Mesh(new THREE.ConeGeometry(1.7, 0.8, 4), wm); rf.position.y = 4.9; rf.rotation.y = Math.PI / 4; outline(THREE, rf, 0.03); lg.add(rf); }
  // pier with a Ferris wheel out over the water, lighthouse on the headland, sailboats
  buildPier(G);
  { const lh = new THREE.Group(); lh.position.set(-260, -2, -520); G.add(lh); const rock = new THREE.Mesh(new THREE.IcosahedronGeometry(26, 2).scale(1.6, 0.5, 1.2), toon(THREE, '#6f6a62', { flatShading: true })); lh.add(rock);
    for (let k = 0; k < 6; k++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(3.2 - k * 0.25, 3.45 - k * 0.25, 5, 20), toon(THREE, k % 2 ? '#d83a2e' : '#f4f1ea')); b.position.y = 13 + 2.5 + k * 5; lh.add(b); }
    const room = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 3, 16), new THREE.MeshBasicMaterial({ color: '#fff4c0' })); room.position.y = 46; lh.add(room); const cap = new THREE.Mesh(new THREE.ConeGeometry(2.8, 2.6, 16), toon(THREE, '#2a2c30')); cap.position.y = 48.8; lh.add(cap);
    fx.beacon = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,250,220,1)'], [0.2, 'rgba(255,230,160,0.5)'], [1, 'rgba(255,220,150,0)']]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); fx.beacon.position.set(-260, 44, -520); fx.beacon.scale.setScalar(40); G.add(fx.beacon); }
  fx.boats = []; for (let i = 0; i < 7; i++) { const b = new THREE.Group(); b.position.set(-110 - H(i, 51) * 260, -2, -80 - H(i, 52) * 420); const hull = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.8, 5).translate(0, 0.2, 0), toon(THREE, '#f4f1ea')); b.add(hull);
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(0, 6); sh.lineTo(3, 0.3); const sail = new THREE.Mesh(new THREE.ShapeGeometry(sh), toon(THREE, '#ffffff', { side: THREE.DoubleSide })); sail.rotation.y = Math.PI / 2; sail.position.set(0, 0.7, 1.2); b.add(sail); b.scale.setScalar(1.6); b.userData.p = H(i, 53) * 6; G.add(b); fx.boats.push(b); }
  // vintage boardwalk lamps: green posts, frosted globes
  const poleM = toon(THREE, '#24463c'); fx.lampM = new THREE.MeshBasicMaterial({ color: '#fff1c8' }); const poles = [], heads = []; fx.lampPos = [];
  for (const s of [-1, 1]) for (let z = 40; z > -200; z -= 16) { const x = s * 8.0, zz = z + (s > 0 ? 8 : 0); if (s > 0 && zz > -9 && zz < 10) continue; poles.push(new THREE.CylinderGeometry(0.09, 0.12, 4.0, 10).translate(x, SW + 2.0, zz)); poles.push(new THREE.CylinderGeometry(0.22, 0.28, 0.6, 12).translate(x, SW + 0.3, zz)); poles.push(new THREE.CylinderGeometry(0.16, 0.11, 0.25, 12).translate(x, SW + 4.1, zz));
    const arm = new THREE.BoxGeometry(1.3, 0.07, 0.07); arm.translate(x, SW + 3.7, zz); poles.push(arm); for (const a of [-1, 1]) { heads.push(new THREE.SphereGeometry(0.26, 18, 12).translate(x + a * 0.65, SW + 4.0, zz)); poles.push(new THREE.CylinderGeometry(0.12, 0.08, 0.14, 10).translate(x + a * 0.65, SW + 3.72, zz)); fx.lampPos.push(new THREE.Vector3(x + a * 0.65, SW + 4.0, zz)); }
    heads.push(new THREE.SphereGeometry(0.3, 18, 12).translate(x, SW + 4.45, zz)); fx.lampPos.push(new THREE.Vector3(x, SW + 4.45, zz)); }
  { const m = new THREE.Mesh(mergeGeometries(poles.map((g) => g.toNonIndexed())), poleM); m.castShadow = true; outline(THREE, m, 0.02); G.add(m); G.add(new THREE.Mesh(mergeGeometries(heads), fx.lampM)); }
  const GL = glowTex([[0, 'rgba(255,220,160,0.9)'], [0.25, 'rgba(255,190,110,0.35)'], [1, 'rgba(255,170,90,0)']]); fx.glows = fx.lampPos.map((p) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GL, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.position.copy(p); s.scale.setScalar(3.2); G.add(s); return s; });
  { const CORE = glowTex([[0, 'rgba(255,250,230,1)'], [0.18, 'rgba(255,230,170,0.75)'], [0.5, 'rgba(255,200,120,0.15)'], [1, 'rgba(255,190,110,0)']]); fx.cores = fx.lampPos.map((p) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: CORE, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.position.copy(p); s.scale.setScalar(1.1); G.add(s); return s; });
    const cg = new THREE.CylinderGeometry(0.3, 2.2, 4.3, 24, 1, true); cg.translate(0, -2.15, 0); const cv = canvasTex(4, 128, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(255,215,150,0.9)'); g.addColorStop(1, 'rgba(255,200,130,0)'); x.fillStyle = g; x.fillRect(0, 0, w, h); });
    fx.cones = fx.lampPos.filter((p, i) => p.z > -90 && i % 3 === 2).map((p) => { const m = new THREE.Mesh(cg, new THREE.MeshBasicMaterial({ map: cv, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, opacity: 0 })); m.position.copy(p); G.add(m); return m; }); }
  const pool = glowTex([[0, 'rgba(255,200,130,0.55)'], [1, 'rgba(255,180,110,0)']]); fx.pools = fx.lampPos.filter((p, i) => p.z > -60 && i % 3 === 2).map((p) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(8, 8).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: pool, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); m.position.set(p.x, SW + 0.02, p.z); G.add(m); return m; });
  fx.lamps = [new THREE.PointLight('#ffb86a', 0, 16, 1.6), new THREE.PointLight('#ffb86a', 0, 16, 1.6)]; fx.lamps[0].position.set(-7.2, 4.5, 16); fx.lamps[1].position.set(7.2, 4.5, -8); fx.lamps.forEach((l) => G.add(l)); fx.tl = [];
  // ice-cream van (hero hides behind it) + food carts where the crowd leaves room
  fx.carGlow = []; fx.cars = [makeVan()]; fx.cars[0].position.set(CAR[0], 0, CAR[1]); G.add(fx.cars[0]);
  for (const [x, z, c] of [[-4.0, -16, '#e63946'], [4.0, -12, '#2a9d8f'], [4.0, 28, '#f4a261'], [-4.0, 31, '#3a6ea8']]) { const k = makeCart(c); k.position.set(x, 0, z); k.rotation.y = x < 0 ? 0 : Math.PI; G.add(k); }
  const prop = (geo, col, x, y, z, o = 0.02) => { const m = new THREE.Mesh(geo, toon(THREE, col)); m.position.set(x, y, z); m.castShadow = true; if (o) outline(THREE, m, o); G.add(m); return m; };
  prop(new THREE.CylinderGeometry(0.3, 0.27, 1.0, 16), '#2a6fdb', 5.6, SW + 0.5, 13.2); prop(new THREE.TorusGeometry(0.3, 0.035, 8, 20).rotateX(Math.PI / 2), '#f4f1ea', 5.6, SW + 1.0, 13.2, 0);
  { const v = new THREE.Group(); v.position.set(-5.7, SW, 4.2); G.add(v); const gm = toon(THREE, '#3a8a6a'); const p1 = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.09, 1.1, 10), gm); p1.position.y = 0.55; v.add(p1); const hd = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.3, 0.42), gm); hd.position.y = 1.25; v.add(hd); for (const a of [-0.08, 0.08]) { const e = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.12, 12).rotateX(Math.PI / 2), toon(THREE, '#1c1c20')); e.position.set(a, 1.28, 0.26); v.add(e); } [...v.children].forEach((o) => { o.castShadow = true; outline(THREE, o, 0.015); }); }
  prop(new THREE.CylinderGeometry(0.32, 0.28, 1.0, 16), '#3a4a3a', -5.7, SW + 0.5, 15.6); prop(new THREE.BoxGeometry(0.55, 1.0, 0.45), '#e8b420', 5.7, SW + 0.5, 16.5);
  { const b = new THREE.Group(); b.position.set(-7.7, SW, 18.5); G.add(b); const wood = toon(THREE, '#9a6a3a'); for (let k = 0; k < 3; k++) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.05, 2.2), wood); sl.position.set(-0.15 + k * 0.16, 0.5, 0); b.add(sl); } for (let k = 0; k < 2; k++) { const bk = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.12, 2.2), wood); bk.position.set(-0.3, 0.7 + k * 0.17, 0); b.add(bk); }
    for (const z of [-0.9, 0.9]) { const lg = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.06), toon(THREE, '#2a2c30')); lg.position.set(-0.05, 0.25, z); b.add(lg); } }
  fx.cup = prop(new THREE.CylinderGeometry(0.07, 0.055, 0.2, 14), '#f4efe6', 0, 0, 0, 0.01); { const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.03, 14), toon(THREE, '#3a2a22')); lid.position.y = 0.11; fx.cup.add(lid); const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.07, 0.07, 14, 1, true), toon(THREE, '#8a5a3a', { side: THREE.DoubleSide })); fx.cup.add(sl); }
  fx.spill = new THREE.Mesh(new THREE.CircleGeometry(1, 24).rotateX(-Math.PI / 2), toon(THREE, '#5a3418')); fx.spill.position.y = 0.012; G.add(fx.spill);
}
function frondTex() { return canvasTex(512, 128, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = '#5a7a2a'; x.lineWidth = 5; x.beginPath(); x.moveTo(0, h / 2); x.lineTo(w, h / 2); x.stroke();
  for (let i = 0; i < 46; i++) { const u = i / 46, px = 10 + u * (w - 20), L = (1 - u * 0.75) * 58; for (const s of [-1, 1]) { const v = 0.75 + H(i, s + 2) * 0.4; x.strokeStyle = `rgb(${Math.round(60 * v)},${Math.round(140 * v)},${Math.round(45 * v)})`; x.lineWidth = 7 * (1 - u * 0.5); x.lineCap = 'round'; x.beginPath(); x.moveTo(px, h / 2); x.quadraticCurveTo(px + 14, h / 2 + s * L * 0.5, px + 26, h / 2 + s * L); x.stroke(); } } }); }
function buildPalms(G, items) { // curved ringed trunks + alpha-textured drooping fronds, 3 variants, instanced
  const tm = new THREE.MeshLambertMaterial({ vertexColors: true }); fx.frondM ??= new THREE.MeshLambertMaterial({ map: frondTex(), alphaTest: 0.4, side: THREE.DoubleSide });
  for (let v = 0; v < 3; v++) { const list = items.filter((_, i) => i % 3 === v); if (!list.length) continue; const tr = [], fr = []; const Ht = 7 + v * 0.9, bend = 0.9 + v * 0.5; const top = new THREE.Vector3();
    for (let k = 0; k < 18; k++) { const u = k / 18, u2 = (k + 1) / 18; const a = new THREE.Vector3(bend * u * u * 1.4, u * Ht, 0), b = new THREE.Vector3(bend * u2 * u2 * 1.4, u2 * Ht, 0); const L = a.distanceTo(b); const g = new THREE.CylinderGeometry(0.2 - u2 * 0.07, 0.26 - u * 0.07, L * 1.02, 12, 2);
      const c = new THREE.Color(k % 2 ? '#9a7a54' : '#86684a'); const col = []; const pa = g.attributes.position; for (let i = 0; i < pa.count; i++) { const kk = pa.getY(i) > 0 ? 0.8 : 1.05; col.push(c.r * kk, c.g * kk, c.b * kk); } g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize())); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, 0); tr.push(g.toNonIndexed()); top.copy(b); }
    for (let k = 0; k < 3; k++) { const g = new THREE.SphereGeometry(0.17, 10, 8); const col = []; for (let i = 0; i < g.attributes.position.count; i++) col.push(0.36, 0.25, 0.12); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.translate(top.x + Math.cos(k * 2.1) * 0.2, top.y - 0.25, Math.sin(k * 2.1) * 0.2); tr.push(g.toNonIndexed()); }
    for (let k = 0; k < 13; k++) { const L = 3.4 + H(k, v) * 0.8; const g = new THREE.PlaneGeometry(L, 1.0, 14, 2); const pa = g.attributes.position; const droop = 0.75 + H(k, v + 5) * 0.5;
      for (let i = 0; i < pa.count; i++) { const x = pa.getX(i) + L / 2, y = pa.getY(i); pa.setXYZ(i, x, 0.55 * x - droop * x * x / L + Math.abs(y) * 0.28, y * (1 - x / (L * 1.15))); } g.computeVertexNormals();
      g.rotateZ(k < 4 ? 0.35 : 0); g.rotateY(k / 13 * Math.PI * 2 + H(k, 3) * 0.3); g.translate(top.x, top.y, top.z); fr.push(g); }
    const tg = mergeGeometries(tr), fg = mergeGeometries(fr); const ti = new THREE.InstancedMesh(tg, tm, list.length), fi = new THREE.InstancedMesh(fg, fx.frondM, list.length); ti.castShadow = fi.castShadow = true; ti.receiveShadow = true;
    list.forEach((it, j) => { EE.set(0, H(j, v + 7) * 6.28, 0); QQ.setFromEuler(EE); M4.compose(V1.set(it.x, it.y ?? 0, it.z), QQ, SV.setScalar(it.s)); ti.setMatrixAt(j, M4); fi.setMatrixAt(j, M4); }); G.add(ti); G.add(fi); } }
function buildPier(G) { // wooden pier out to sea with a Ferris wheel (freezes with everyone else) and bulb lights
  const pz = -64, deck = new THREE.Mesh(new THREE.BoxGeometry(80, 0.4, 9), toon(THREE, '#9a7652')); deck.position.set(-48, -0.2, pz); deck.receiveShadow = true; G.add(deck);
  const pl = []; for (let x = -10; x > -88; x -= 4) for (const dz of [-4, 4]) pl.push(new THREE.CylinderGeometry(0.22, 0.25, 4, 8).translate(x, -2.2, pz + dz)); for (let x = -10; x > -88; x -= 2) for (const dz of [-4.3, 4.3]) pl.push(bx(0.1, 1.0, 0.1, x, 0, pz + dz)); for (const dz of [-4.3, 4.3]) pl.push(bx(80, 0.08, 0.14, -48, 0.95, pz + dz));
  { const m = new THREE.Mesh(mergeGeometries(pl.map((g) => g.toNonIndexed())), toon(THREE, '#6a4c32')); m.castShadow = true; G.add(m); }
  const W = new THREE.Group(); W.position.set(-66, 17, pz); G.add(W); fx.wheel = new THREE.Group(); W.add(fx.wheel); const R = 15, steel = toon(THREE, '#f4f1ea');
  for (const dz of [-1.2, 1.2]) { const rim = new THREE.Mesh(new THREE.TorusGeometry(R, 0.22, 8, 96), steel); rim.position.z = dz; fx.wheel.add(rim); const r2 = new THREE.Mesh(new THREE.TorusGeometry(R * 0.55, 0.14, 8, 64), steel); r2.position.z = dz; fx.wheel.add(r2);
    for (let k = 0; k < 16; k++) { const a = k / 16 * Math.PI * 2; const s = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, R, 6), steel); s.position.set(Math.cos(a) * R / 2, Math.sin(a) * R / 2, dz); s.rotation.z = a - Math.PI / 2; fx.wheel.add(s); } }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 3, 16).rotateX(Math.PI / 2), toon(THREE, '#d83a2e')); fx.wheel.add(hub);
  for (const dx of [-1, 1]) for (const dz of [-2, 2]) { const L = Math.hypot(8, 17.2); const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.4, L, 8), toon(THREE, '#d8d4cc')); leg.position.set(dx * 4, -8.6, dz); leg.rotation.z = -dx * Math.atan2(8, 17.2); W.add(leg); }
  const gc = ['#e63946', '#f4a261', '#2a9d8f', '#3a6ea8', '#ef6f9a', '#e9c46a']; fx.gond = []; for (let k = 0; k < 16; k++) { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.1, 1.6, 12), toon(THREE, gc[k % 6])); outline(THREE, g, 0.03); W.add(g); fx.gond.push(g); }
  const bulbs = []; for (let k = 0; k < 96; k++) { const a = k / 96 * Math.PI * 2; bulbs.push(new THREE.SphereGeometry(0.16, 6, 4).translate(Math.cos(a) * R, Math.sin(a) * R, -1.45)); } for (let k = 0; k < 16; k++) for (let j = 1; j < 6; j++) { const a = k / 16 * Math.PI * 2; bulbs.push(new THREE.SphereGeometry(0.12, 6, 4).translate(Math.cos(a) * R * j / 6, Math.sin(a) * R * j / 6, -1.45)); }
  fx.bulbM = new THREE.MeshBasicMaterial({ color: '#fff0b0' }); fx.wheel.add(new THREE.Mesh(mergeGeometries(bulbs), fx.bulbM));
  const bp = []; for (let k = 0; k < 96; k += 2) { const a = k / 96 * Math.PI * 2; bp.push(Math.cos(a) * R, Math.sin(a) * R, -1.6); } const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(bp, 3));
  fx.bulbGlow = new THREE.Points(bg, new THREE.PointsMaterial({ map: glowTex([[0, 'rgba(255,240,190,1)'], [0.3, 'rgba(255,210,140,0.35)'], [1, 'rgba(255,200,120,0)']]), size: 3.2, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.5 })); fx.wheel.add(fx.bulbGlow); }
function makeVan() { // ice-cream van: rounded body, serving hatch, roof cone, chrome, wheel arches, glowing lights
  const g = new THREE.Group(); const body = toon(THREE, '#f7f2ea'), pink = toon(THREE, '#ef6f9a'), chrome = toon(THREE, '#c9ced6'), dark = toon(THREE, '#1c1c20'); const L = 4.6, Wd = 1.9;
  const sh = new THREE.Shape(); sh.moveTo(-L / 2, 0.42); sh.lineTo(L / 2, 0.42); sh.lineTo(L / 2 + 0.05, 1.05); sh.quadraticCurveTo(L / 2, 1.35, 1.5, 1.42); sh.lineTo(1.05, 2.35); sh.quadraticCurveTo(0.95, 2.6, 0.6, 2.6); sh.lineTo(-L / 2 + 0.2, 2.6); sh.quadraticCurveTo(-L / 2, 2.6, -L / 2, 2.35); sh.closePath();
  const bg = new THREE.ExtrudeGeometry(sh, { depth: Wd - 0.12, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 3, curveSegments: 12 }); bg.translate(0, 0, -(Wd - 0.12) / 2); bg.rotateY(-Math.PI / 2);
  const m = new THREE.Mesh(bg, body); m.castShadow = m.receiveShadow = true; outline(THREE, m, 0.04); g.add(m);
  for (const s of [-1, 1]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.32, L - 0.2), pink); st.position.set(s * (Wd / 2 + 0.005), 0.78, -0.05); g.add(st); const st2 = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.06, L - 0.2), toon(THREE, '#6ec6e8')); st2.position.set(s * (Wd / 2 + 0.006), 1.0, -0.05); g.add(st2);
    for (const z of [1.35, -1.45]) { const arch = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.04, 24, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).rotateX(-Math.PI / 2), dark); arch.position.set(s * (Wd / 2 + 0.01), 0.42, z); g.add(arch);
      const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.3, 24).rotateZ(Math.PI / 2), dark); wh.position.set(s * (Wd / 2 - 0.1), 0.4, z); outline(THREE, wh, 0.02); g.add(wh); const hb = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.32, 16).rotateZ(Math.PI / 2), chrome); hb.position.copy(wh.position); g.add(hb);
      for (let k = 0; k < 5; k++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.03, 0.05), toon(THREE, '#8a9098')); sp.position.set(wh.position.x + s * 0.165, 0.4, z); sp.rotation.x = k / 5 * Math.PI; g.add(sp); } }
    const mir = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.22, 0.14), dark); mir.position.set(s * (Wd / 2 + 0.16), 1.55, 1.3); g.add(mir); const ma = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.03, 0.03), dark); ma.position.set(s * (Wd / 2 + 0.06), 1.48, 1.3); g.add(ma); }
  const glass = new THREE.MeshBasicMaterial({ vertexColors: true }); const gq = (w, h, x, y, z, ry) => { const p = new THREE.PlaneGeometry(w, h); const c = []; const pa = p.attributes.position; for (let i = 0; i < pa.count; i++) { const k = pa.getY(i) > 0 ? 1 : 0; c.push(0.12 + 0.35 * k, 0.17 + 0.42 * k, 0.26 + 0.5 * k); } p.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const q = new THREE.Mesh(p, glass); q.position.set(x, y, z); q.rotation.y = ry; return q; };
  const ws = gq(1.6, 0.8, 0, 1.92, 1.33, 0); ws.rotation.x = -0.43; g.add(ws); for (const s of [-1, 1]) { g.add(gq(0.75, 0.7, s * (Wd / 2 + 0.01), 1.9, 0.75, s * Math.PI / 2)); const hatch = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.85), toon(THREE, '#3a2a3a')); hatch.position.set(s * (Wd / 2 + 0.012), 1.85, -0.75); hatch.rotation.y = s * Math.PI / 2; g.add(hatch);
    const aw = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.05, 1.9), pink); aw.position.set(s * (Wd / 2 + 0.22), 2.35, -0.75); aw.rotation.z = -s * 0.35; g.add(aw); const sill = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.06, 1.8), chrome); sill.position.set(s * (Wd / 2 + 0.12), 1.42, -0.75); g.add(sill); }
  const cone = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.8, 16), toon(THREE, '#d9a05a')); cone.rotation.x = Math.PI; cone.position.set(0, 3.05, -0.9); g.add(cone); const sc = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), pink); sc.position.set(0, 3.5, -0.9); outline(THREE, sc, 0.02); g.add(sc);
  const bm = new THREE.Mesh(new THREE.BoxGeometry(Wd + 0.1, 0.18, 0.14), chrome); bm.position.set(0, 0.5, L / 2 + 0.08); g.add(bm); const b2 = bm.clone(); b2.position.z = -L / 2 - 0.08; g.add(b2); const gr = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.3, 0.04), chrome); gr.position.set(0, 0.85, L / 2 + 0.07); g.add(gr);
  for (let k = 0; k < 5; k++) { const bar = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.025, 0.02), dark); bar.position.set(0, 0.74 + k * 0.055, L / 2 + 0.095); g.add(bar); }
  const plate = (z) => { const p = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.16, 0.02), toon(THREE, '#f4e9b0')); p.position.set(0, 0.62, z); g.add(p); }; plate(L / 2 + 0.16); plate(-L / 2 - 0.16);
  const HG = glowTex([[0, 'rgba(255,250,230,1)'], [0.25, 'rgba(255,240,200,0.4)'], [1, 'rgba(255,240,200,0)']]), TG = glowTex([[0, 'rgba(255,90,80,1)'], [0.3, 'rgba(255,40,40,0.4)'], [1, 'rgba(255,40,40,0)']]);
  for (const s of [-1, 1]) { const hl = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.06, 18).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#fff8e0' })); hl.position.set(s * 0.68, 1.05, L / 2 + 0.06); g.add(hl); const rr = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.025, 6, 18), chrome); rr.position.copy(hl.position); g.add(rr);
    const tl = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.3, 0.04), new THREE.MeshBasicMaterial({ color: '#e02a2a' })); tl.position.set(s * 0.8, 1.0, -L / 2 - 0.06); g.add(tl);
    for (const [map, pos, sc2, b] of [[HG, hl.position, 1.0, 0.7], [TG, tl.position, 0.8, 0.6]]) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); sp.position.copy(pos); sp.position.z += Math.sign(pos.z) * 0.08; sp.scale.setScalar(sc2); sp.userData.b = b; g.add(sp); fx.carGlow.push(sp); } }
  const sg = canvasTex(256, 64, (x, w, h) => { x.fillStyle = '#ef6f9a'; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; x.font = 'bold 40px "Arial Black", Impact, sans-serif'; x.textAlign = 'center'; x.fillText('ICE CREAM', w / 2, 47); });
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.4), toon(THREE, '#ffffff', { map: sg })); p.position.set(s * (Wd / 2 + 0.013), 2.45 - 0.3, -0.75 + 0.0); p.position.y = 1.2; p.rotation.y = s * Math.PI / 2; g.add(p); }
  return g; }
function makeCart(col) { // food cart with a striped umbrella
  const g = new THREE.Group(); const box = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.9, 2.0), toon(THREE, col)); box.position.y = 0.85; box.castShadow = true; outline(THREE, box, 0.025); g.add(box);
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.06, 2.1), toon(THREE, '#c9ced6')); top.position.y = 1.33; g.add(top);
  for (const z of [-0.7, 0.7]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.08, 18).rotateZ(Math.PI / 2), toon(THREE, '#2a2c30')); wh.position.set(0.6, 0.3, z); outline(THREE, wh, 0.015); g.add(wh); }
  const st = canvasTex(256, 32, (c, w, h) => { for (let k = 0; k < 8; k++) { c.fillStyle = k % 2 ? '#ffffff' : col; c.fillRect(k * 32, 0, 32, h); } }); const um = new THREE.Mesh(new THREE.ConeGeometry(1.3, 0.5, 16, 1, true), toon(THREE, '#ffffff', { map: st, side: THREE.DoubleSide })); um.position.y = 2.7; um.castShadow = true; outline(THREE, um, 0.025); g.add(um);
  const po = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.4, 8), toon(THREE, '#e8e8e8')); po.position.y = 2.0; g.add(po); return g; }
function leafTex() { return canvasTex(256, 256, (x, w, h) => { x.clearRect(0, 0, w, h); for (let i = 0; i < 70; i++) { const cx = 30 + H(i, 1) * 196, cy = 30 + H(i, 2) * 196, a = H(i, 3) * 6.28, l = 16 + H(i, 4) * 14; const v = 0.7 + H(i, 5) * 0.5;
    x.fillStyle = `rgb(${Math.round(70 * v)},${Math.round(130 * v)},${Math.round(50 * v)})`; x.save(); x.translate(cx, cy); x.rotate(a); x.beginPath(); x.ellipse(0, 0, l, l * 0.42, 0, 0, 7); x.fill(); x.strokeStyle = 'rgba(20,50,15,0.6)'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(-l, 0); x.lineTo(l, 0); x.stroke(); x.restore(); } }); }
function buildStreetTrees(G, items) { // realistic oaks + leaf-cluster cards scattered over the crown surface
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true }); const lt = leafTex(); const cardM = new THREE.MeshLambertMaterial({ map: lt, alphaTest: 0.45, side: THREE.DoubleSide }); const card = new THREE.PlaneGeometry(0.75, 0.75);
  for (let v = 0; v < 3; v++) { const list = items.filter((_, i) => i % 3 === v); if (!list.length) continue; const geo = treeGeo(THREE, 'oak', 11 + v); const im = new THREE.InstancedMesh(geo, mat, list.length); im.castShadow = im.receiveShadow = true;
    const pa = geo.attributes.position, ca = geo.attributes.color, na = geo.attributes.normal; const leaf = []; for (let i = 0; i < pa.count; i += 3) if (ca.getY(i) > ca.getX(i) * 1.25 && na.getY(i) > -0.6) leaf.push(i);
    const NC = 170, cards = new THREE.InstancedMesh(card, cardM, list.length * NC); cards.castShadow = true; const cc = new THREE.Color();
    list.forEach((it, j) => { const sc = it.s; EE.set(0, H(j, v + 7) * 6.28, 0); QQ.setFromEuler(EE); const T0 = new THREE.Matrix4().compose(V1.set(it.x, it.y ?? 0, it.z), QQ, SV.set(sc, sc, sc)); im.setMatrixAt(j, T0);
      for (let k = 0; k < NC; k++) { const vi = leaf[Math.floor(H(k + j * 31, v + 3) * leaf.length)]; V2.set(pa.getX(vi), pa.getY(vi), pa.getZ(vi)); const n = new THREE.Vector3(na.getX(vi), na.getY(vi), na.getZ(vi)); V2.addScaledVector(n, 0.06);
        EE.set(H(k, j) * 6.28, H(j, k) * 6.28, H(k + 1, j) * 6.28); QQ.setFromEuler(EE); M4.compose(V2, QQ, SV.setScalar(0.6 + H(k, j + 9) * 0.5)); M5.multiplyMatrices(T0, M4); cards.setMatrixAt(j * NC + k, M5); cards.setColorAt(j * NC + k, cc.setHSL(0.27 + H(k, j + 2) * 0.06, 0.55, 0.42 + H(j, k + 4) * 0.22)); } });
    G.add(im); G.add(cards); } }
// ---------- Hall of Mirrors: funhouse facade, real reflective mirror window (Reflector), bulb marquee ----------
function buildSalon() {
  const G = sets.S, Hh = 12, z0 = -9, z1 = 10, zc = (WZ[0] + WZ[1]) / 2;
  const stripe = canvasTex(256, 256, (x, w, h) => { for (let k = 0; k < 8; k++) { x.fillStyle = k % 2 ? '#f6efe0' : '#7a3fa0'; x.fillRect(k * 32, 0, 32, h); } }, [6, 1]);
  const add = (geo, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; G.add(o); return o; };
  const purple = toon(THREE, '#5a2a7a'), gold = toon(THREE, '#e8b84a'), cream = toon(THREE, '#f6efe0');
  add(boxGeo(0.6, Hh - 4.2, z1 - z0, 12, 12).translate(WX + 0.35, 4.2, (z0 + z1) / 2), toon(THREE, '#ffffff', { map: stripe }));
  add(boxGeo(0.6, 4.2, WZ[0] - z0).translate(WX + 0.35, 0, (z0 + WZ[0]) / 2), purple); add(boxGeo(0.6, 4.2, z1 - WZ[1]).translate(WX + 0.35, 0, (WZ[1] + z1) / 2), purple);
  add(bx(0.6, 0.45, WZ[1] - WZ[0], WX + 0.35, 0, zc), purple); add(bx(0.6, 0.8, WZ[1] - WZ[0], WX + 0.35, 3.4, zc), purple);
  add(boxGeo(14, Hh, z1 - z0, 12, 12).translate(WX + 4.2 + 7, 0, (z0 + z1) / 2), toon(THREE, '#e9d6f0', { map: facadeTex(0) }));
  { const m = add(bx(0.9, 0.55, z1 - z0 + 0.3, WX + 0.1, Hh - 0.2, (z0 + z1) / 2), gold); outline(THREE, m, 0.03); const m2 = add(bx(0.5, 0.35, z1 - z0, WX + 0.05, 4.1, (z0 + z1) / 2), gold); outline(THREE, m2, 0.03); }
  // arched pediment with a star
  { const sh = new THREE.Shape(); sh.moveTo(-5, 0); sh.lineTo(5, 0); sh.quadraticCurveTo(5, 3.2, 0, 3.6); sh.quadraticCurveTo(-5, 3.2, -5, 0); const pg = new THREE.ExtrudeGeometry(sh, { depth: 0.4, bevelEnabled: false }); const pd = new THREE.Mesh(pg, toon(THREE, '#7a3fa0')); pd.rotation.y = -Math.PI / 2; pd.position.set(WX + 0.1, Hh + 0.1, 0.5); outline(THREE, pd, 0.05); G.add(pd);
    const st = new THREE.Shape(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 0.45 : 1.1, a = Math.PI / 2 + k / 10 * Math.PI * 2; k ? st.lineTo(Math.cos(a) * r, Math.sin(a) * r) : st.moveTo(Math.cos(a) * r, Math.sin(a) * r); } const sm2 = new THREE.Mesh(new THREE.ExtrudeGeometry(st, { depth: 0.2, bevelEnabled: false }), gold); sm2.rotation.y = -Math.PI / 2; sm2.position.set(WX - 0.15, Hh + 1.7, 0.5); outline(THREE, sm2, 0.04); G.add(sm2); }
  // marquee sign with chasing bulbs
  const sgT = canvasTex(1024, 192, (x, w, h) => { x.fillStyle = '#2a123a'; x.fillRect(0, 0, w, h); x.strokeStyle = '#e8b84a'; x.lineWidth = 12; x.strokeRect(10, 10, w - 20, h - 20); x.fillStyle = '#ffe6a0'; x.shadowColor = '#ff9ad0'; x.shadowBlur = 24; x.font = 'bold 104px Georgia, serif'; x.textAlign = 'center'; x.fillText('HALL OF MIRRORS', w / 2, 132); });
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 1.35), new THREE.MeshBasicMaterial({ map: sgT })); sign.rotation.y = -Math.PI / 2; sign.position.set(WX - 0.06, 5.1, 0.5); G.add(sign);
  const bulbs = []; const bp = []; for (let k = 0; k < 40; k++) { const u = k / 40; let y, z; if (u < 0.5) { z = -3.1 + u * 2 * 7.2; y = k % 2 ? 5.86 : 5.86; } else { z = -3.1 + (u - 0.5) * 2 * 7.2; y = 4.34; } bulbs.push(new THREE.SphereGeometry(0.07, 8, 6).translate(WX - 0.12, y, z)); bp.push(WX - 0.18, y, z); }
  fx.marq = new THREE.InstancedMesh(new THREE.SphereGeometry(0.075, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff' }), bp.length / 3); for (let k = 0; k < bp.length / 3; k++) { M4.makeTranslation(bp[k * 3], bp[k * 3 + 1], bp[k * 3 + 2]); fx.marq.setMatrixAt(k, M4); fx.marq.setColorAt(k, C3('#fff0b0')); } G.add(fx.marq);
  { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(bp, 3)); fx.marqGlow = new THREE.Points(g, new THREE.PointsMaterial({ map: glowTex([[0, 'rgba(255,240,190,1)'], [0.3, 'rgba(255,210,140,0.35)'], [1, 'rgba(255,200,120,0)']]), size: 0.55, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); G.add(fx.marqGlow); }
  fx.signGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,150,210,0.7)'], [0.5, 'rgba(200,90,200,0.2)'], [1, 'rgba(160,60,200,0)']]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); fx.signGlow.position.set(WX - 0.4, 5.1, 0.5); fx.signGlow.scale.set(10, 3.2, 1); G.add(fx.signGlow);
  // the mirror: real planar reflection of the street, faint silvering tint
  const mw = WZ[1] - WZ[0], mh = 2.95; fx.mir = new Reflector(new THREE.PlaneGeometry(mw, mh), { clipBias: 0.003, textureWidth: 1400, textureHeight: Math.round(1400 * mh / mw), color: 0xd4dbe2 }); fx.mir.rotation.y = -Math.PI / 2; fx.mir.position.set(WX + 0.02, 0.45 + mh / 2, zc); G.add(fx.mir);
  const orig = fx.mir.onBeforeRender; fx.mir.onBeforeRender = function (...a) { swapRefl(true); orig.apply(this, a); swapRefl(false); };
  // ornate gold frame + faint smudges on the glass
  { const fr = []; const T2 = 0.16; fr.push(bx(0.16, T2, mw + 0.32, WX - 0.04, 0.45 - T2, zc), bx(0.16, T2, mw + 0.32, WX - 0.04, 0.45 + mh, zc), bx(0.16, mh + 2 * T2, T2, WX - 0.04, 0.45 - T2, WZ[0] - T2 / 2), bx(0.16, mh + 2 * T2, T2, WX - 0.04, 0.45 - T2, WZ[1] + T2 / 2));
    const m = new THREE.Mesh(mergeGeometries(fr.map((g) => g.toNonIndexed())), gold); outline(THREE, m, 0.02); G.add(m); }
  const glT = canvasTex(256, 256, (x, w, h) => { x.clearRect(0, 0, w, h); const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, 'rgba(255,255,255,0.22)'); g.addColorStop(0.5, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(255,255,255,0.12)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    x.fillStyle = 'rgba(255,255,255,0.18)'; for (let k = 0; k < 2; k++) { x.beginPath(); x.moveTo(40 + k * 90, h); x.lineTo(100 + k * 90, 0); x.lineTo(116 + k * 90, 0); x.lineTo(56 + k * 90, h); x.fill(); } for (let i = 0; i < 40; i++) { x.fillStyle = `rgba(255,255,255,${0.05 + H(i, 3) * 0.06})`; x.beginPath(); x.arc(H(i, 1) * w, H(i, 2) * h, 2 + H(i, 4) * 6, 0, 7); x.fill(); } });
  fx.glass = new THREE.Mesh(new THREE.PlaneGeometry(mw, mh), new THREE.MeshBasicMaterial({ map: glT, transparent: true, opacity: 0.35, depthWrite: false })); fx.glass.rotation.y = -Math.PI / 2; fx.glass.position.set(WX - 0.005, 0.45 + mh / 2, zc); fx.glass.renderOrder = 5; G.add(fx.glass);
  fx.mirror = G; fx.swap = { h: false, w: false };
}
// toddler outfit: diaper with tabs, bib with trim + duck, hair curl, rosy cheeks, red rouge-test dot on the nose
function dressToddler(r) { const kids = r.g.children.filter((c) => c.isMesh && c.geometry.type === 'SphereGeometry'); const pel = kids[0], ch = kids[1]; const inv = (m) => 1 / m.scale.x;
  const dia = new THREE.Group(); dia.scale.setScalar(inv(pel)); pel.add(dia); const dm = toon(THREE, '#f7f9fc'); const d = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 18), dm); d.scale.set(0.15, 0.12, 0.13); d.position.y = -0.04; d.castShadow = true; dia.add(d); outline(THREE, d, 0.05);
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.012, 8, 32), toon(THREE, '#9fd3f0')); band.rotation.x = Math.PI / 2; band.position.y = 0.03; dia.add(band);
  for (const s of [-1, 1]) { const tab = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.035, 0.01), toon(THREE, '#ffd23f')); tab.position.set(s * 0.1, 0.0, 0.1); tab.rotation.y = s * 0.6; dia.add(tab); }
  const bib = new THREE.Group(); bib.scale.setScalar(inv(ch)); ch.add(bib); const bs = new THREE.Shape(); bs.absarc(0, 0, 0.11, Math.PI * 0.05, Math.PI * 0.95, true); const bg = new THREE.ShapeGeometry(bs, 24); const bm = new THREE.Mesh(bg, toon(THREE, '#8fd0f2', { side: THREE.DoubleSide })); bm.position.set(0, -0.005, 0.07); bm.rotation.x = 0.12; bib.add(bm); outline(THREE, bm, 0.06);
  const tr = new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.008, 6, 32, Math.PI * 0.9), toon(THREE, '#ffffff')); tr.rotation.z = Math.PI * 1.05; tr.position.copy(bm.position); tr.position.z += 0.003; tr.rotation.x = 0.12; bib.add(tr);
  const duck = new THREE.Mesh(new THREE.CircleGeometry(0.025, 16), new THREE.MeshBasicMaterial({ color: '#ffd23f' })); duck.position.set(0, -0.055, 0.08); bib.add(duck); const bk = new THREE.Mesh(new THREE.CircleGeometry(0.008, 8), new THREE.MeshBasicMaterial({ color: '#f08a24' })); bk.position.set(0.024, -0.052, 0.081); bib.add(bk);
  const hm = toon(THREE, '#6a4428'); for (const [ax, az] of [[0, 0], [-0.35, 0.1], [0.35, 0.05], [-0.15, -0.3], [0.2, -0.25], [0.05, 0.35]]) { const n = new THREE.Vector3(Math.sin(ax), 1, Math.sin(az)).normalize(); const sp = new THREE.Mesh(new THREE.ConeGeometry(0.007, 0.032, 6), hm); sp.position.copy(n).multiplyScalar(0.236); sp.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); r.head.add(sp); }
  for (const s of [-1, 1]) { const ck = new THREE.Mesh(new THREE.CircleGeometry(0.03, 16), new THREE.MeshBasicMaterial({ color: '#ff9aa8', transparent: true, opacity: 0.65 })); ck.position.set(s * 0.13, -0.06, 0.18); ck.rotation.y = s * 0.6; r.head.add(ck); }
  const dot = new THREE.Mesh(new THREE.SphereGeometry(0.024, 14, 10), new THREE.MeshBasicMaterial({ color: '#e0242a' })); dot.position.set(0, -0.03, 0.228); r.head.add(dot); }
// toon chimp for the mirror test: hips pivot, leaning upper body, crouched legs, long arms, open-able mouth
function makeChimp() {
  const g = new THREE.Group(), fur = toon(THREE, '#3e2c22'), fur2 = toon(THREE, '#4a3428'), skin = toon(THREE, '#c9a07a'), dark = new THREE.MeshBasicMaterial({ color: '#140e0a' }), wh = new THREE.MeshBasicMaterial({ color: '#ffffff' }), mouthM = new THREE.MeshBasicMaterial({ color: '#4a1a1a' });
  const OL = []; const S = (r, m, sx, sy, sz, x, y, z, par, ol = true) => { const o = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), m); o.scale.set(sx, sy, sz); o.position.set(x, y, z); o.castShadow = true; par.add(o); if (ol) OL.push(o); return o; };
  const hips = new THREE.Group(); hips.position.y = 0.5; g.add(hips); const up = new THREE.Group(); hips.add(up);
  const torso = S(1, fur, 0.29, 0.36, 0.25, 0, 0.3, 0, up); S(1, skin, 0.16, 0.2, 0.09, 0, 0.26, 0.17, up); S(1, fur2, 0.3, 0.14, 0.24, 0, 0.58, -0.02, up); S(0.13, fur, 1.1, 0.8, 1, 0, 0.02, -0.02, hips);
  const hd = new THREE.Group(); hd.position.set(0, 0.78, 0.06); up.add(hd);
  S(0.2, fur, 1, 0.95, 1, 0, 0, -0.01, hd); S(0.15, skin, 1, 1.05, 0.6, 0, -0.02, 0.12, hd); const muz = S(0.1, skin, 1.25, 0.8, 0.85, 0, -0.1, 0.17, hd);
  for (const s of [-1, 1]) { S(0.075, skin, 0.45, 1, 0.9, s * 0.205, 0.0, 0, hd); S(0.035, toon(THREE, '#a87a58'), 0.35, 0.7, 0.6, s * 0.21, 0.0, 0.015, hd, false);
    S(0.03, toon(THREE, '#5a3a1e'), 1, 1, 0.55, s * 0.056, 0.022, 0.198, hd, false); S(0.016, dark, 1, 1, 0.5, s * 0.056, 0.022, 0.212, hd, false); S(0.007, wh, 1, 1, 1, s * 0.056 + 0.01, 0.034, 0.222, hd, false); S(0.009, dark, 1.3, 0.8, 1, s * 0.022, -0.085, 0.255, hd, false); }
  const brow = new THREE.Mesh(new THREE.CapsuleGeometry(0.032, 0.15, 6, 10), fur); brow.rotation.z = Math.PI / 2; brow.position.set(0, 0.075, 0.15); hd.add(brow); OL.push(brow);
  const tuft = S(0.06, fur, 1.4, 0.7, 1, 0, 0.19, -0.02, hd);
  const mo = S(1, mouthM, 0.07, 0.012, 0.03, 0, -0.135, 0.235, hd, false); const teeth = S(1, wh, 0.05, 0.01, 0.02, 0, -0.123, 0.245, hd, false);
  const limb = (par, x, y, L1, L2, r, end) => { const sh = new THREE.Group(); sh.position.set(x, y, 0); par.add(sh); const a = new THREE.Mesh(new THREE.CapsuleGeometry(r, L1, 6, 10), fur); a.position.y = -L1 / 2; a.castShadow = true; sh.add(a); OL.push(a);
    const el = new THREE.Group(); el.position.y = -L1; sh.add(el); const b = new THREE.Mesh(new THREE.CapsuleGeometry(r * 0.88, L2, 6, 10), fur); b.position.y = -L2 / 2; b.castShadow = true; el.add(b); OL.push(b); const ex = end(el, -L2 - r); return { sh, el, ex }; };
  const hand = (el, y) => { const h = new THREE.Group(); h.position.y = y; el.add(h); S(1, skin, 0.055, 0.075, 0.04, 0, -0.02, 0, h); return h; };
  const foot = (el, y) => { const f = new THREE.Group(); f.position.y = y; el.add(f); S(1, skin, 0.06, 0.035, 0.11, 0, 0, 0.05, f); return f; };
  const U = g.userData; Object.assign(U, { hips, up, hd, torso, mo, teeth, muz, tuft,
    aL: limb(up, -0.31, 0.5, 0.4, 0.38, 0.062, hand), aR: limb(up, 0.31, 0.5, 0.4, 0.38, 0.062, hand), lL: limb(hips, -0.13, 0, 0.24, 0.24, 0.075, foot), lR: limb(hips, 0.13, 0, 0.24, 0.24, 0.075, foot) });
  OL.forEach((m) => outline(THREE, m, 0.025)); return g; }
function poseChimp(t) { const U = chimp.userData; const br = Math.sin(t * 2.6);
  const lean = 0.3 + 0.18 * sm(17.8, 18.15, t) - 0.08 * sm(18.6, 18.8, t); const touch = sm(18.12, 18.5, t) * (1 - sm(19.6, 20.0, t)); const hop = sm(18.55, 18.65, t) * (1 - sm(19.05, 19.2, t)); const hopY = Math.abs(Math.sin((t - 18.55) * 11)) * 0.07 * hop;
  const kneeBend = 0.95 + 0.25 * Math.max(0, Math.sin((t - 18.55) * 11 + Math.PI / 2)) * hop; // squash before each hop
  for (const [L, s] of [[U.lL, -1], [U.lR, 1]]) { L.sh.rotation.set(-0.55 - 0.1 * hop, 0, s * 0.08); L.el.rotation.x = kneeBend; L.ex.rotation.x = -(kneeBend - 0.55); }
  U.hips.position.y = 0.46 - 0.04 * (kneeBend - 0.95) + hopY; U.hips.rotation.z = Math.sin(t * 1.3) * 0.04; U.up.rotation.set(lean + 0.015 * br, 0, Math.sin(t * 1.3 + 0.5) * 0.05);
  U.torso.scale.set(0.29 + 0.006 * br, 0.36 + 0.008 * br, 0.25 + 0.006 * br);
  // left arm: hangs, knuckles low; pats chest while excited
  const pat = hop * (0.5 + 0.5 * Math.sin(t * 16)); U.aL.sh.rotation.set(-0.25 - lean * 0.6 - 1.1 * pat, 0, -0.12); U.aL.el.rotation.x = -0.35 - 1.2 * pat; U.aL.ex.rotation.x = 0.4;
  // right arm: rises to touch its own brow while watching the reflection
  U.aR.sh.rotation.set(-0.25 - lean * 0.6 - 2.15 * touch, 0, 0.12 + 0.25 * touch); U.aR.el.rotation.x = -0.35 - 1.55 * touch; U.aR.ex.rotation.set(0.4 - 0.4 * touch, 0, 0);
  // head: curious tilt + glance, mouth opens into a play face on recognition
  const look = Math.sin(t * 0.9) * 0.25 * (1 - sm(17.8, 18.1, t));
  U.hd.rotation.set(-lean * 0.75 - 0.05 + 0.08 * touch, look, 0.28 * sm(17.85, 18.2, t) * (1 - touch * 0.5) + 0.05 * Math.sin(t * 2)); const op = sm(18.2, 18.45, t) * (0.75 + 0.25 * Math.sin(t * 9));
  U.mo.scale.y = 0.012 + 0.045 * op; U.mo.position.y = -0.135 - 0.02 * op; U.teeth.visible = op > 0.15; U.teeth.position.y = -0.12 - 0.002 * op; U.muz.scale.y = 0.8 + 0.12 * op; }
// during the mirror pass only: show the blank-faced doubles instead of the real hero / woman
function swapRefl(on) { if (fx.swap.h) { heroW.visible = !on; rhW.visible = on; } if (fx.swap.w) { womW.visible = !on; rwW.visible = on; } }

// ---------- cast: hero (scarf), grabbed man, woman, reflections ----------
function wrap(rig, G = sets.S) { const w = new THREE.Group(); w.add(rig.g); G.add(w); return w; }
function brows(rig) { return rig.brows; }
function buildCast() {
  hero = makeStickMan(THREE, { detail: true }); addRim(hero.head.children[0].material, 0.3); heroW = wrap(hero); hero.brows = brows(hero);
  m1 = makeStickMan(THREE, { scarf: false, seed: 3, detail: true, iris: '#2a2a30' }); m1W = wrap(m1); m1.brows = brows(m1); bland(m1);
  wom = makeStickMan(THREE, { scarf: false, seed: 5, detail: true, iris: '#2a2a30' }); womW = wrap(wom); wom.brows = brows(wom); bland(wom);
  rw = makeStickMan(THREE, { scarf: false, seed: 5, detail: true, iris: '#2a2a30' }); rwW = wrap(rw); rwW.visible = false; rw.brows = brows(rw); bland(rw);
  tod = makeStickMan(THREE, { scarf: false, seed: 9, detail: true, iris: '#4a3020', lw: 0.072 }); todW = wrap(tod); tod.brows = brows(tod); bland(tod); todW.scale.setScalar(0.4); tod.head.scale.setScalar(1.5); dressToddler(tod);
  chimp = makeChimp(); chimp.position.set(7.75, SW, -0.6); chimp.rotation.y = Math.PI / 2; sets.S.add(chimp);
  rh = makeStickMan(THREE, { seed: 1, detail: true }); addRim(rh.head.children[0].material, 0.25); rhW = wrap(rh); rhW.visible = false; rh.brows = brows(rh);
}
const RIM = { value: new THREE.Color('#9fc8ff') };
function addRim(mat, k = 0.45) { if (mat.userData.rim) return mat; mat.userData.rim = true; mat.onBeforeCompile = (sh) => { sh.uniforms.rimC = RIM; sh.fragmentShader = 'uniform vec3 rimC;\n' + sh.fragmentShader.replace('#include <dithering_fragment>',
  `#include <dithering_fragment>\n float fr = pow(1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), 3.); gl_FragColor.rgb += rimC * fr * ${k.toFixed(2)};`); }; mat.customProgramCacheKey = () => 'rim' + k; mat.needsUpdate = true; return mat; }
let SKIN, INK, EYEW; // everyone but the hero: plain white stick man, black outline, dot eyes (no eyeballs); erased = smooth blank head
function bland(r) { SKIN ??= addRim(toon(THREE, "#f3f1ec"), 0.12); INK ??= new THREE.MeshBasicMaterial({ color: '#1d1d22' }); const body = r.head.children[0].material;
  r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; }); EYEW ??= new THREE.MeshBasicMaterial({ color: '#ffffff' }); r.eyes.forEach((e) => { const b = e.e.children[0]; b.visible = true; b.material = EYEW; if (!b.userData.ring) { const ring = new THREE.Mesh(b.geometry, INK); ring.scale.set(b.scale.x * 1.2, b.scale.y * 1.17, b.scale.z * 0.8); ring.position.set(b.position.x, b.position.y, b.position.z - 0.008); e.e.add(ring); b.userData.ring = ring; } }); r.lids.forEach((l) => (l.visible = false)); r.bags.forEach((b) => (b.visible = false)); if (r.nose) r.nose.visible = false;
  const ink = (o) => o.traverse((x) => { if (x.isMesh && x.material.isMeshBasicMaterial && x.material.color.getHex() === 0xffffff) x.material = INK; });
  Object.values(r.mouths).forEach(ink); r.brows.forEach(ink); return r; }
function recolorHat(r, c1, c2) { r.hat.children.forEach((m, i) => { m.material = toon(THREE, i === 2 ? c2 : c1); }); }
function place(W, x, y, z, psi) { W.position.set(x, y, z); W.rotation.y = psi - Math.PI / 2; }
function blank(rig, on, mouth = 'none') { rig.eyes.forEach((e) => { e.pu.visible = !on; e.gl.visible = !on; if (e.e.userData.g2) e.e.userData.g2.visible = !on; }); if (!on) return; rig.brows.forEach((b) => (b.visible = false)); for (const [k, m] of Object.entries(rig.mouths)) m.visible = k === mouth; }
const walkPose = (ph, a = 1) => { const s = Math.sin(ph), c = Math.cos(ph); const kn = (x) => 0.06 + 0.85 * Math.max(0, x) ** 1.4;
  return { ...POSE.stand, lean: 0.06 * a, tilt: 0.025 * Math.sin(ph * 2) * a, lL: [0.46 * s * a, kn(c) * a + 0.04], lR: [-0.46 * s * a, kn(-c) * a + 0.04],
    aL: [-0.4 * s * a + 0.04, 0.22 + 0.35 * Math.max(0, -s) * a], aR: [0.4 * s * a - 0.04, 0.22 + 0.35 * Math.max(0, s) * a], y: 0.905 - 0.04 * a * s * s }; };
const WALK_RATE = 4.6; // rad/s: matches 1.15 units/s so feet don't skate
const STILL = { ...POSE.stand, aL: [0.08, 0.12], aR: [-0.08, 0.12], lL: [0.05, 0.05], lR: [-0.05, 0.05] };

// hero: position / heading / pose over time
function heroAt(t) {
  if (t < 12.05 || t >= T_END) return { x: 0, z: 6, psi: 0, g: 0 };
  if (t < 16.49) return { x: 0, z: 5.0, psi: Math.PI, g: 0 };
  if (t < 27.36) return { x: 0, z: 6, psi: Math.PI, g: 0 };
  if (t < 30.12) { const u = Math.min(1, Math.max(0, (t - 27.45) / 1.05)); return { x: 0, z: 6 + 1.2 * (u - Math.sin(u * Math.PI * 2) / (Math.PI * 2)), psi: Math.PI, g: 0 }; }
  if (t < 34.69) return { x: 0, z: 7.2, psi: Math.PI + 0.5 * Math.sin((t - 30.1) * 0.9), g: 0 };
  if (t < 38.22) return { x: CAR[0] + 0.1, z: CAR[1] + 2.75, psi: 0, g: 0 };
  return { x: HW[0], z: HW[1], psi: Math.PI / 2, g: SW };
}
function heroPose(t) {
  const br = Math.sin(t * 2.2) * 0.012; let p = { ...POSE.stand, y: 0.9 + br, look: [0, 0], yaw: 0, face: 'smile', sweat: false, wind: [-1, 0.3, 0.2], flutter: 0.35 };
  if (t < 4.04 || t >= T_END) { const e = t >= T_END ? 0 : 1; p.face = t >= T_END ? (t < 46.2 ? 'smile' : t < 47.0 ? 'o' : 'smile') : t < T_ERASE ? 'smile' : t < 3.0 ? 'o' : 'worry';
    const st = 1 - sm(3.4, 3.55, t); p.look = [e * (t > 2.2 ? Math.sin(t * 5) * 0.6 * st : 0), 0.1]; p.yaw = e * (t > 2.3 ? Math.sin((t - 2.3) * 3.2) * 0.35 * st : 0); p.aR = [-0.12 + 0.1 * Math.sin(t * 1.5), 0.2]; if (t > 2.1 && t < 4.04) { p.aL = [0.9, 1.6]; p.aR = [0.8, 1.5]; p.lean = -0.08; } }
  else if (t < 12.05) { p.face = t < 6.45 ? 'worry' : 'o'; p.yaw = Math.sin((t - 4) * 1.6) * 0.7; p.look = [Math.sin((t - 4) * 1.6 + 0.6) * 0.8, 0]; p.sweat = t > 6.5; p.aL = [0.5, 1.2]; p.aR = [0.4, 1.1]; }
  else if (t < 16.49) { const sh = Math.sin(t * 15) * 0.1 * (t > 12.6 && t < 15.1 ? 1 : 0.2); p.lean = 0.12; p.aL = [1.28 + sh, 0.55]; p.aR = [1.35 - sh, 0.5]; p.face = t < 14.0 ? 'worry' : t < 15.1 ? 'scream' : 'o'; p.sweat = true; p.look = [0, 0.05]; }
  else if (t < 22.87) { p.face = 'worry'; p.sweat = true; p.yaw = Math.sin(t * 1.3) * 0.2; p.aL = [0.3, 1.0]; p.aR = [0.25, 0.9]; }
  else if (t < 27.36) { const up = sm(23.3, 23.85, t) * (1 - sm(26.55, 27.25, t)); p.aR = [lerp(-0.12, 2.35, up), lerp(0.2, 0.05, up)]; p.face = t < 24.6 ? 'flat' : t < 26.3 ? 'o' : 'worry'; p.tilt = 0.18 * sm(26.3, 26.7, t); p.sweat = t > 24.6; }
  else if (t < 30.12) { const w = t > 27.45 && t < 28.5; Object.assign(p, w ? walkPose(-(t - 27.45) / 1.05 * Math.PI * 2, 0.8) : {}); p.y = (w ? p.y : 0.9) + br; p.face = 'scream'; p.sweat = true; p.yaw = 0.7 * sm(28.7, 29.2, t); p.look = [0.6 * sm(28.7, 29.2, t), 0]; p.lean = -0.1; }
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
  if (g.type === 'SphereGeometry' && p.radius === 1 && p.phiLength > 6) n = new THREE.SphereGeometry(1, 18, 13); else if (g.type === 'CylinderGeometry' && p.radiusTop === 1) n = new THREE.CylinderGeometry(1, 1, 1, 8, 1, true); LOW.set(g, n); return n; }
function makeCrowdTpl(opts, n, G) {
  const tpl = makeStickMan(THREE, { scarf: false, detail: true, iris: '#2a2a30', ...opts }); tpl.brows = brows(tpl); bland(tpl);
  const parts = []; const mouthOf = new Map(); for (const [k, m] of Object.entries(tpl.mouths)) m.traverse((o) => mouthOf.set(o, k));
  const alive = new Set([...tpl.eyes.flatMap((e) => [e.pu, e.gl, e.e.userData.g2]), ...tpl.brows]); const skip = new Set();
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
  { const bt = glowTex([[0, 'rgba(0,0,0,0.55)'], [0.55, 'rgba(0,0,0,0.25)'], [1, 'rgba(0,0,0,0)']]); far.blob = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.1, 1.1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: bt, transparent: true, depthWrite: false }), people.length + 1); far.blob.frustumCulled = false; far.blob.renderOrder = 1; G.add(far.blob); }
  far.list = []; for (let i = 0; i < N; i++) { const front = i < 300; const x = -7.9 + H(i, 1) * 15.8, z = front ? 34 + H(i, 2) * 40 : -28 - H(i, 2) * 165; if (Math.abs(x) > 6.6 && H(i, 9) < 0.3) continue; far.list.push({ x0: x, z0: z, dir: H(i, 3) > 0.5 ? 1 : -1, g: gnd(x), s: 0.9 + H(i, 4) * 0.2 }); }
  for (const m of [far.body, far.eyes]) { m.count = far.list.length; m.frustumCulled = false; m.castShadow = m === far.body; G.add(m); }
}
// per-person world transform at time t
const heroPos = new THREE.Vector3();
function personXform(p, t) {
  const walkT = Math.min(t, T_STOP); let x = p.x0, z = p.z0 - p.dir * 1.15 * (T_STOP - walkT); if (t >= T_END) z = p.z0 - p.dir * 1.15 * T_STOP + p.dir * 1.15 * (t - T_END);
  let psi = p.dir > 0 ? 0 : Math.PI; const late = t >= T_TURN && t < T_END;
  if (late) { const to = Math.atan2(heroPos.x - x, heroPos.z - z); const k = sm(T_TURN, T_TURN + 0.6 + p.d * 0.004, t); psi = angLerp(psi, to, k);
    const su = Math.min(1, Math.max(0, (t - 27.45) / 1.05)); const step = su - Math.sin(su * Math.PI * 2) / (Math.PI * 2); if (step > 0) { const dx = 0 - x, dz = 6 - z, L = Math.hypot(dx, dz) || 1; x += dx / L * 1.2 * step; z += dz / L * 1.2 * step; } }
  return { x, z, psi, g: p.g };
}
function crowdPose(k, t) {
  const ph0 = [0, 2.1, 4.2][k]; let p;
  if (t < T_STOP || t >= T_END) p = walkPose(t * WALK_RATE + ph0, 1); else if (t < T_TURN) { const f = 1 - sm(T_STOP, T_STOP + 0.35, t); p = walkPose(T_STOP * WALK_RATE + ph0 + 0.25 * f, 1); p.lean += 0.05 * Math.sin((t - T_STOP) * 18) * Math.exp(-(t - T_STOP) * 6); }
  else { const s = sm(T_TURN, T_TURN + 0.7, t); p = mixPose(walkPose(T_STOP * WALK_RATE + ph0, 1), { ...STILL, y: 0.9 }, s); const sh = Math.sin(s * Math.PI * 2); if (s > 0 && s < 1) { p.lL = [p.lL[0], p.lL[1] + 0.5 * Math.max(0, sh)]; p.lR = [p.lR[0], p.lR[1] + 0.5 * Math.max(0, -sh)]; } }
  p.y = (p.y ?? 0.9) + (t >= T_STOP && t < T_END ? Math.sin(t * 1.6 + k) * 0.006 : 0); // breathing
  p = { ...p, x: 0, z: 0, f: 1, blink: 0, face: 'smile', look: [0, 0], yaw: Math.PI / 2 };
  if (t >= T_TURN && t < T_END) { p.tilt = 0.06 * Math.sin(t * 0.7); p.yaw = Math.PI / 2 + sm(T_TURN, T_TURN + 0.7, t) * (1 - sm(27.0, 27.45, t)) * Math.PI / 2; // eerie sway in sync; body side-on while copying, face to you
    if (t >= T_COPY) { const h = heroPose(t - 0.08); p.aR = h.aR; p.aL = h.aL; p.tilt = h.tilt ?? p.tilt; }
    if (t >= 27.36 && t < 30.12) { const u = (t - 27.45) / 1.05; if (u > 0 && u < 1) { const w = Math.sin(u * Math.PI); const wp = walkPose(u * Math.PI * 2, 0.75 * Math.min(1, w * 2.5)); Object.assign(p, { lL: wp.lL, lR: wp.lR, y: wp.y, lean: wp.lean }); } p.yaw = Math.PI / 2 + 0.7 * sm(28.75, 29.25, t); }
    if (t >= 30.12) p.yaw = Math.PI / 2 + 0.7 * (1 - sm(30.3, 31.0, t));
    if (t >= 34.69 && t < 38.22) { const ph = Math.sin(t * 7.5); p.lean = 0.04 + ph * 0.05; p.y = 0.9 + ph * 0.025; p.aL = [0.1 + ph * 0.06, 0.1]; p.aR = [-0.1 - ph * 0.06, 0.1]; }
    if (t >= 38.22) { p.aR = [-0.06, 0.05]; p.aL = [0.06, 0.05]; } }
  if (!(t >= T_TURN && t < T_END)) p.yaw = Math.PI / 2;
  return p;
}
function updateCrowd(t) {
  const shown = true; for (const C of crowd) for (const pt of C.parts) pt.im.visible = shown; far.body.visible = shown;
  const h = heroAt(t); heroPos.set(h.x, 0, h.z); const live = t >= T_ERASE && t < T_END;
  const mouthLive = t < T_END && t >= 12.05 && t < 16.49 ? (t > 15.25 && t < 16.3 ? 'scream' : 'none') : t >= T_COPY && t < 27.36 && heroMouth(t - 0.1) === 'o' ? 'o' : 'none';
  for (let k = 0; k < 3; k++) { const C = crowd[k]; const p = crowdPose(k, t); C.tpl.pose(p, t); C.tpl.g.updateMatrixWorld(true);
    const side = t >= T_TURN && t < T_END ? sm(T_TURN, T_TURN + 0.7, t) * (1 - sm(27.0, 27.45, t)) : 0; const xf = C.list.map((q) => { const f = personXform(q, t); EE.set(0, f.psi - Math.PI / 2 - side * Math.PI / 2, 0); QQ.setFromEuler(EE); return new THREE.Matrix4().compose(V1.set(f.x, f.g, f.z), QQ, SV.setScalar(q.s)); });
    const er = C.list.map((q) => live && t > T_ERASE + (q === hookFace ? 0.18 : Math.max(0, q.d - 3) * 0.03));
    for (const part of C.parts) { const vis = part.mouth ? true : effVisible(part.src, C.tpl.g); const im = part.im;
      for (let i = 0; i < C.list.length; i++) { let show = vis; if (part.mouth) show = er[i] ? part.mouth === mouthLive : part.mouth === 'smile'; else if (part.alive) show = vis && !er[i];
        if (show) { M5.multiplyMatrices(xf[i], part.src.matrixWorld); im.setMatrixAt(i, M5); } else im.setMatrixAt(i, ZERO); }
      im.count = C.list.length; im.instanceMatrix.needsUpdate = true; } }
  // contact shadows
  people.forEach((q, i) => { const f = personXform(q, t); far.blob.setMatrixAt(i, M4.makeTranslation(f.x, f.g + 0.02, f.z)); }); { const h2 = heroAt(t); far.blob.setMatrixAt(people.length, M4.makeTranslation(h2.x, h2.g + 0.02, h2.z)); } far.blob.instanceMatrix.needsUpdate = true; far.blob.visible = shown;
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
  u.cover.value = lerp(lerp(SKY.m.cover, SKY.s.cover, k1), SKY.d.cover, k2); u.sun.value.set(SUNDIR.x, lerp(SUNDIR.y, 0.06, k2), SUNDIR.z).normalize(); fx.glare.position.copy(u.sun.value).multiplyScalar(1400); fx.glare.material.opacity = (1 - k1) * (1 - k2 * 0.3); fx.glare.material.color.set('#ffffff').lerp(C3('#ff7a40'), k2);
  sun.position.copy(u.sun.value).multiplyScalar(130).add(sun.target.position); RIM.value.copy(mixC('#9fc8ff', '#8a9ab0', '#9a5a48', k1, k2)); sky.update(t * (1 + k1 * 3));
  sun.color.copy(mixC(SKY.m.key, SKY.s.key, SKY.d.key, k1, k2)); sun.intensity = lerp(lerp(SKY.m.ki, SKY.s.ki, k1), SKY.d.ki, k2); hemi.color.copy(mixC(SKY.m.hs, SKY.s.hs, SKY.d.hs, k1, k2)); hemi.groundColor.copy(mixC(SKY.m.hg, SKY.s.hg, SKY.d.hg, k1, k2)); hemi.intensity = lerp(lerp(SKY.m.hi, SKY.s.hi, k1), SKY.d.hi, k2); fill.intensity = lerp(0.9, 0.55, Math.max(k1, k2));
  const bolt = t < T_END ? Math.max(0, 1 - Math.abs(t - 21.15) * 9) + Math.max(0, 1 - Math.abs(t - 21.5) * 12) * 0.7 + Math.max(0, 1 - Math.abs(t - 25.8) * 10) * 0.5 : 0;
  if (bolt > 0) { u.zen.value.lerp(C3('#c8d4ff'), bolt * 0.7); u.hor.value.lerp(C3('#e8eeff'), bolt * 0.6); hemi.intensity += bolt * 1.2; }
  ctx.scene.fog.color.copy(u.hor.value); ctx.scene.fog.near = lerp(60, 30, k1); ctx.scene.fog.far = lerp(420, 260, k1); fx.skyline.material.color.copy(mixC('#b9c6d8', '#7e8590', '#5a4a5a', k1, k2));
  // streetlights: flicker on in the storm, full at dusk
  const lamp = Math.max(k2, k1 * 0.5 * (Math.sin(t * 37) > 0.2 ? 1 : 0.2)) * (t < T_END ? 1 : 0); const lit = Math.max(0.42, lamp); fx.lampM.color.set('#fff1c8').multiplyScalar(0.8 + 0.4 * lit); fx.glows.forEach((g) => (g.material.opacity = lit * 0.85)); fx.cores.forEach((g) => (g.material.opacity = lit)); fx.cones.forEach((c) => (c.material.opacity = 0.05 + 0.13 * lamp)); fx.pools.forEach((p) => (p.material.opacity = 0.18 + lamp * 0.7)); fx.carGlow.forEach((g) => (g.material.opacity = g.userData.b * (0.55 + 0.45 * Math.max(k1, k2)))); fx.signGlow.material.opacity = 0.35 + 0.5 * Math.max(k1, k2); fx.lamps.forEach((l) => (l.intensity = lamp * 14));
  // traffic lights keep cycling
  const ph = Math.floor(t / 2.5) % 3; fx.tl.forEach((l) => l.forEach((m, k) => { const on = k === [2, 1, 0][ph]; m.material.color.set(['#ff3b30', '#ffcc00', '#34c759'][k]).multiplyScalar(on ? 1.3 : 0.18); m.userData.glow.material.opacity = on ? 0.55 + 0.45 * Math.max(k1, k2) : 0; }));
  fx.u.uTime.value = t; const sea = fx.sea.uniforms; sea.uT.value = t; sea.uZen.value.copy(u.zen.value); sea.uHor.value.copy(u.hor.value); sea.uSun.value.copy(u.sun.value); sea.uSunC.value.copy(sun.color).multiplyScalar(1 - k1 * 0.9);
  fx.foam.forEach((f, i) => { const w = Math.sin(t * 0.7 + i * 2.1); f.position.x = -72 - i * 4 + w * 1.5; f.material.opacity = 0.55 + 0.45 * Math.sin(t * 0.7 + i * 2.1 + 1.2); });
  fx.boats.forEach((b) => { b.rotation.z = Math.sin(t * 1.1 + b.userData.p) * 0.06; b.position.y = -2 + Math.sin(t * 0.9 + b.userData.p) * 0.12; });
  { const wa = 0.12 * Math.min(t, T_STOP) + (t >= T_END ? 0.12 * (t - T_END) : 0); fx.wheel.rotation.z = wa; fx.gond.forEach((g, k) => { const a = k / 16 * Math.PI * 2 + wa; g.position.set(Math.cos(a) * 15, Math.sin(a) * 15 - 1.2, 0); }); }
  { const nite = Math.max(k1 * 0.6, k2); fx.bulbM.color.set('#fff0b0').multiplyScalar(0.75 + 0.5 * nite); fx.bulbGlow.material.opacity = 0.35 + 0.65 * nite; fx.beacon.material.opacity = (0.25 + 0.75 * nite) * (0.4 + 0.6 * Math.max(0, Math.cos(t * 1.6)) ** 6);
    const ch = Math.floor(t * 8); for (let k = 0; k < fx.marq.count; k++) fx.marq.setColorAt(k, (k + ch) % 3 === 0 ? C3('#fff6d0') : C3('#c89a50')); fx.marq.instanceColor.needsUpdate = true; fx.marqGlow.material.opacity = 0.5 + 0.5 * nite; }
  updateCrowd(t);
  // hero
  const h = heroAt(t); const p = heroPose(t); place(heroW, h.x, h.g, h.z, h.psi); p.x = 0; p.z = 0; p.f = 1; p.yaw = Math.PI / 2 + (p.yaw ?? 0); hero.pose(p, t);
  const lose = t >= 41.6 && t < T_END; hero.eyes[0].e.children[0].material.color.set(lose ? '#cfcfcf' : '#ffffff'); blank(hero, lose && (t > 42.55 || Math.sin(t * 47) > 0.3), 'flat');
  // the man he grabs (blank, repeats him)
  m1W.visible = t >= 12.0 && t < T_TURN; if (m1W.visible) { place(m1W, M1[0], 0, M1[1], 0); const q = { ...STILL, x: 0, y: 0.9, z: 0, f: 1, yaw: Math.PI / 2, blink: 0, face: 'flat', lean: -0.04 + Math.sin(t * 15) * 0.03 * (t > 12.6 && t < 15.1 ? 1 : 0), look: [0, 0] }; q.tilt = Math.sin(t * 15 + 1) * 0.08 * (t > 12.6 && t < 15.1 ? 1 : 0); m1.pose(q, t); blank(m1, true, t > 15.25 && t < 16.3 ? 'scream' : 'none'); }
  // woman at the mirror + her reflection
  womW.visible = t >= 15 && t < 22; rwW.visible = false; fx.swap.w = womW.visible; if (womW.visible) { const reach = sm(18.0, 18.6, t); const q = { ...STILL, x: 0, y: 0.9, z: 0, f: 1, yaw: Math.PI / 2 + Math.sin(t * 0.8) * 0.12, blink: 0, face: 'flat', look: [0, 0], tilt: Math.sin(t * 1.1) * 0.22, aR: [lerp(-0.06, 1.45, reach), lerp(0.05, 0.35, reach)] };
    place(womW, WOM[0], SW, WOM[1], Math.PI / 2); wom.pose(q, t); blank(wom, true); place(rwW, WOM[0], SW, WOM[1], Math.PI / 2); rw.pose(q, t); blank(rw, true); }
  // toddler + chimp pass the mirror test (they know themselves; the adults don't)
  todW.visible = chimp.visible = t >= 16.3 && t < 22; if (todW.visible) { const pat = sm(16.55, 16.75, t) * (1 - sm(17.05, 17.25, t)), tk = sm(17.2, 17.6, t), joy = sm(17.6, 17.8, t), bo = joy * Math.max(0, Math.sin(t * 13)); const q = { ...STILL, x: 0, y: 0.86 - 0.05 * bo, z: 0, f: 1, yaw: Math.PI / 2 + Math.sin(t * 1.1) * 0.08 * (1 - tk), blink: 0,
      face: t < 17.2 ? 'o' : 'grin', look: [0, 0.12], tilt: Math.sin(t * 2.4) * 0.09 * (1 - tk) + 0.12 * tk * (1 - joy * 0.5), lL: [0.1, 0.22 + 0.25 * bo], lR: [-0.06, 0.22 + 0.25 * bo],
      aR: [lerp(lerp(0.5, 1.45, pat), 2.6, tk), lerp(lerp(0.4, 0.15, pat) + 0.08 * Math.sin(t * 14) * pat, 2.45, tk)], aL: [lerp(0.45, 0.35, tk) + 0.5 * joy * Math.max(0, Math.sin(t * 13)), lerp(0.4, 0.3, tk) + 0.6 * bo], lean: 0.04 + Math.sin(t * 3.1) * 0.02 };
    place(todW, 7.85, SW, 2.45, Math.PI / 2); todW.position.y = SW; tod.pose(q, t); poseChimp(t); }
  // hero's reflection: blank face while his own still has one
  rhW.visible = false; heroW.visible = true; fx.swap.h = t >= 38.0 && t < T_END; if (fx.swap.h) { place(rhW, h.x, h.g, h.z, h.psi); rh.pose(p, t); blank(rh, true, 'flat'); }
  // coffee cup slips at "stops"
  { const cp = people.reduce((a, q) => (Math.hypot(q.x0 - 2.6, q.z0 - 0.5) < Math.hypot(a.x0 - 2.6, a.z0 - 0.5) ? q : a)); const f = personXform(cp, T_STOP); const ft = t - T_STOP;
    fx.cup.visible = t > 4.0 && t < 12.05; const y = ft < 0 ? 1.15 : Math.max(0.08, 1.15 - 4.9 * ft * ft); fx.cup.position.set(f.x + 0.38, f.g + y, f.z + 0.25); fx.cup.rotation.set(ft > 0 ? Math.min(1.57, ft * 4) : 0, 0, ft > 0 ? Math.min(0.6, ft * 2) : 0);
    const sp = sm(T_STOP + 0.47, T_STOP + 1.3, t); fx.spill.visible = fx.cup.visible && sp > 0; fx.spill.position.set(f.x + 0.5, f.g + 0.012, f.z + 0.3); fx.spill.scale.set(0.5 * sp + 0.01, 1, 0.35 * sp + 0.01); }
}

function showSet(s) { const { scene } = ctx; for (const [k, g] of Object.entries(sets)) g.visible = k === s; scene.background = s === 'B' ? bpBg : null; }
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1]; const on = !!prev && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1, i }; }
const DRIFT = { S: 0.045, B: 0.05 };
const nz = (t, s) => Math.sin(t * 0.53 + s) * 0.5 + Math.sin(t * 1.37 + s * 2.1) * 0.3 + Math.sin(t * 3.1 + s * 3.7) * 0.14 + Math.sin(t * 7.3 + s * 1.3) * 0.06;
function drift(cam, set, t) { const [k1] = mood(t); let a = DRIFT[set] * (1 + 0.9 * k1 + (t < 4.04 ? 0.8 : 0)); if (t > 41.6 && t < T_END) a = 0.006;
  cam.position.x += nz(t, 0) * a; cam.position.y += nz(t, 4) * a * 0.6; cam.position.z += nz(t, 9) * a * 0.5; cam.updateMatrixWorld();
  const r = a * 0.35; cam.rotateY(nz(t, 13) * r * 0.25); cam.rotateX(nz(t, 17) * r * 0.2); cam.rotateZ(nz(t, 21) * r * 0.5 + (k1 * 0.025 * Math.sin(t * 0.4)));
  const punch = [[1.9, 2.5], [3.56, 3.0], [21.15, 1.8], [24.47, 1.5], [28.75, 1.5], [38.22, 1.2], [42.55, 2.2]].reduce((s, [t0, m]) => s + (t > t0 && t < t0 + 0.5 ? m * Math.exp(-(t - t0) * 9) * Math.sin(Math.min(1, (t - t0) * 30) * Math.PI / 2) : 0), 0);
  cam.fov = cam.fov * (1 + 0.012 * Math.sin(t * 0.37)) - punch; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
function setCam(cam, set, t) { if (set === 'B') brainCam(cam, t); else if (t < 4.04) hookCamQ(cam, t); drift(cam, set, t);
  if (t > 41.6 && t < T_END) { const a = 0.012 * sm(42.4, 42.6, t) * (1 - sm(43.0, 43.3, t)); cam.position.x += Math.sin(t * 83) * a; cam.position.y += Math.cos(t * 71) * a; cam.updateMatrixWorld(); } }
export function update(t) {
  const tr = trans(t); const { camera } = ctx; setCam(camera, tr.cur.set, t);
  const act = new Set([tr.cur.set]); if (tr.on) act.add(tr.prev.set); if (act.has('S')) updateS(t); if (act.has('B')) updateB(t);
  showSet(tr.cur.set); updateDiagrams(t);
  // light flicker at "Then it gets worse"
  const fl = t > 20.88 && t < 21.7 ? (Math.sin(t * 41) > 0.35 ? 0.85 : 0) * (1 - sm(21.3, 21.7, t)) : 0; fx.flash.style.opacity = fl; fx.white.style.opacity = sm(1.86, 1.9, t) * (1 - sm(1.9, 2.12, t)) * 0.85;
}
const WP = new THREE.Vector3();
function postFx(t, s, cam) {
  const o = { lens: [0, 0, 0, 0], lens2: [0, 0, 0, 0], shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.11, threshold: 0.9, vig: 0.28, sat: 1.05 };
  const [k1, k2] = mood(t); o.sat = lerp(1.05, 0.72, Math.max(k1, 0)) + k2 * 0.15; o.vig = 0.28 + 0.2 * Math.max(k1, k2);
  if (s === 'S') {
    if (t > 1.88 && t < 3.6) { o.shock = [0.5, 0.52, (t - 1.88) * 0.9, 0.035 * (1 - sm(1.88, 3.6, t))]; o.ca = 0.022 * (1 - sm(1.88, 2.2, t)) + 0.006 * (1 - sm(2.2, 3.0, t)); } if (t > 3.1 && t < 3.42) { o.blur = 0.9 * Math.sin(Math.PI * (t - 3.1) / 0.32) ** 2; o.ca = Math.max(o.ca, 0.01); } if (t > 3.5 && t < 4.04) { o.vig = 0.5 + 0.15 * sm(3.5, 3.7, t); o.ca = Math.max(o.ca, 0.006 * Math.max(0, Math.sin((t - 3.56) * 14))); }
    if (t > T_STOP && t < T_STOP + 0.6) o.ca = 0.008 * (1 - sm(T_STOP, T_STOP + 0.6, t));
    if (t > T_COPY && t < T_COPY + 0.5) o.ca = 0.008 * (1 - sm(T_COPY, T_COPY + 0.5, t));
    if (k2 > 0) { o.bloom = 0.13; o.threshold = 0.9; }
    if (t > 41.6 && t < T_END) { o.ca = 0.004 + 0.01 * sm(42.4, 42.6, t); o.vig = 0.55; o.sat = 0.6; o.bloom = 0.04; }
    if (t > 26.3 && t < 26.9) o.ca = 0.008 * (1 - sm(26.3, 26.9, t));
  } else { o.bloom = 0.32; o.threshold = 0.8; o.vig = 0.4; o.sat = 1.0; }
  return o;
}
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = ''; const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  if (tr.on) { shotCamera(camB, [tr.prev], tr.prev.end - 1e-3); camB.far = 2400; camB.updateProjectionMatrix(); setCam(camB, tr.prev.set, tr.prev.end - 1e-3); camB.updateMatrixWorld();
    drawB = () => { if (tr.prev.set === 'S') updateS(tr.prev.end - 1e-3); showSet(tr.prev.set); renderer.render(scene, camB); if (tr.prev.set === 'S') updateS(t); }; }
  const fxA = postFx(t, tr.cur.set, camera); fx.grade.uniforms.uT.value = Math.floor(t * 30) / 30; { const [k1, k2] = mood(t); fx.grade.uniforms.amt.value = tr.cur.set === 'B' ? 0.05 : 0.1 + 0.08 * Math.max(k1, k2); fx.grade.uniforms.hi.value.set(k2 > 0.5 ? '#ffc8a0' : '#ffe6c8'); }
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
  k = fd(16.7, 20.88); dg.mir.place(540, TOP - 50, k); dg.tod.place(540, TOP + 190, fd(16.9, 17.76)); dg.chimp.place(540, TOP + 190, fd(17.95, 19.09)); dg.them.place(540, TOP + 190, fd(19.2, 20.88, 0.12));
  k = fd(21.0, 22.87, 0.1); dg.then.place(540 + (k > 0 ? Math.sin(t * 60) * 10 * (1 - sm(21.1, 21.8, t)) : 0), 560, k);
  dg.copy.place(540, TOP - 40, fd(24.55, 27.3, 0.12));
  k = fd(31.0, 34.69); dg.copies.place(540, TOP - 40, k); { const e = sm(32.5, 34.3, t); dg.copies.set(fmt(Math.round(8e9 * e * e))); dg.copies.bar(e); }
  k = fd(35.2, 38.22); dg.breath.place(540, TOP - 40, k); { const ph = Math.sin(t * 7.5); dg.breath.set(ph > 0 ? 'IN' : 'OUT'); dg.breath.bar(0.5 + ph * 0.5); }
  dg.last.place(300, TOP + 60, fd(43.6, 46.9)); dg.them2.place(780, TOP + 60, fd(44.9, 46.9));
}
