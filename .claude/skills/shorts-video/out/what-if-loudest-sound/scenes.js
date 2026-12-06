// What if you heard the loudest sound in history? (Krakatoa, 1883). L9 standard + L10 camera layer.
// Hook twist = SILENCE + CRACKED SCREEN: flash, a shock dome races at the lens, audio drops to a ring, gauge slams to 172 dB.
// Sets: O ocean world (steamship at origin, Krakatoa island at K, beach at BP), G globe (pressure wave laps), B blueprint (dB ladder + waveform).
import * as THREE from 'three';
import { makeStickMan, POSE } from '/engine/kit/stickman.js';
import { toon, outline, skyGradient, toonRamp } from '/engine/kit/toon.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { shotCamera } from '/engine/camera.js';
import { makePost } from '/engine/kit/post.js';
import { makeDiagram, toPx, C as DC } from '/engine/kit/diagram.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { makeSkyDome, makeRidges, forest } from '/engine/kit/nature.js';

export const duration = 55.0;
export const vo = [
  { t: 0.2, text: 'This was the loudest sound in human history.' }, { t: 2.9, text: 'What if you heard it?' },
  { t: 4.5, text: 'August 27th, 1883. Krakatoa explodes.' },
  { t: 8.2, text: 'Sixty-four kilometers away, the crew saw the flash…' }, { t: 10.9, text: 'then waited three minutes for the sound.' },
  { t: 13.3, text: 'When it hit, the captain wrote:' }, { t: 15.2, text: "half my crew's eardrums have burst." },
  { t: 18.2, text: 'Pain starts at 120 decibels.' }, { t: 20.2, text: 'This was 172… measured 160 kilometers away.' },
  { t: 23.2, text: 'People heard it almost five thousand kilometers away.' }, { t: 25.9, text: "That's across the whole United States." },
  { t: 28.3, text: 'The pressure wave circled the planet seven times.' }, { t: 31.2, text: 'For five days.' },
  { t: 33.2, text: 'But what if you were standing right next to it?' },
  { t: 36.3, text: "Above 194 decibels, sound can't get any louder." }, { t: 39.0, text: 'It turns into a shock wave.' },
  { t: 41.2, text: "You wouldn't hear it. You'd feel it:" }, { t: 43.6, text: 'a wall of air hitting like a truck.' },
  { t: 47.6, text: "Lucky you're a cartoon." },
  { t: 51.2, text: 'So if you ever see the flash…' }, { t: 53.0, text: "you've got three minutes. What do you do?" },
];
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vn = (x, z) => { const xi = Math.floor(x), zi = Math.floor(z), fx = x - xi, fz = z - zi, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz); const a = H(xi, zi), b = H(xi + 1, zi), c = H(xi, zi + 1), d = H(xi + 1, zi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
const fbm2 = (x, z, o = 4) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * vn(x * f, z * f); a *= 0.5; f *= 2.03; } return s; };
const P = (x, y, z, lx, ly, lz) => ({ pos: [x, y, z], look: [lx, ly, lz] });
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const C3 = (a) => new THREE.Color(a);

// ---------- layout (1 unit ≈ 0.85 m; stick man ≈ 2 units) ----------
const GX = -4000, BX = 4000;                                   // globe / blueprint set offsets
const K = V3(-140, 0, -700), R0 = 300, PEAK = 125;            // Krakatoa island centre, shore radius, peak height
const CRATER = V3(K.x, 100, K.z);
const DIR = V3(-K.x, 0, -K.z).normalize();                    // island -> ship
const PERP = V3(DIR.z, 0, -DIR.x);
const BP = K.clone().addScaledVector(DIR, 288);               // beach spot where the hero stands
const SUNDIR = V3(0.5, 0.42, -0.76).normalize();
const DECK = 3.2, HERO_S = V3(8, DECK, -2.55);               // hero on the ship (ship-local)
// eruption events: [boom time, shot window end, dome speed]
const EVENTS = [[1.55, 4.2, 430], [8.6, 18.0, 162], [42.0, 47.0, 404], [52.4, 55.0, 162]];
const T_HIT = 13.0, T_FLING = 42.8, T_SPLASH = 44.55;

// ---------- shots ----------
const bpos = (d, s, u) => BP.clone().addScaledVector(DIR, d).addScaledVector(PERP, s).setY(u);
const pa = (v) => v.toArray();
const SH = (set, start, end, move, fov, from, to, extra = {}) => ({ set, start, end, move, fov, from, to, ...extra });
export const shots = [
  SH('O', 0, 4.2, 'push', 34, P(-650, 9, 60, -140, 150, -700), P(-615, 8, 25, -140, 145, -700), { cam: 'hook' }),
  SH('O', 4.2, 8.0, 'orbit', 42, P(34, 13, 40, 0, 6, 0), P(-14, 11, 46, 0, 6, 0)),
  SH('O', 8.0, 10.4, 'push', 46, P(8.9, 5.9, 2.4, -40, 9, -300), P(8.6, 5.7, 1.3, -40, 9, -300)),
  SH('O', 10.4, 13.0, 'push', 40, P(6.4, 5.0, -8.6, 8, 4.95, -2.55), P(7.0, 5.0, -6.6, 8, 4.95, -2.55)),
  SH('O', 13.0, 15.0, 'orbit', 50, P(-3, 8.5, 19, 3, 9, 0), P(-6, 9, 18, 3, 9, 0)),
  SH('O', 15.0, 18.0, 'push', 40, P(6.6, 5.3, -7.4, 8, 4.95, -2.55), P(7.3, 5.1, -5.9, 8, 4.95, -2.55)),
  SH('B', 18.0, 23.0, 'push', 44, P(BX - 1, 7, 38, BX, 8.5, 0), P(BX + 1.5, 10, 33, BX + 0.5, 9.5, 0)),
  SH('G', 23.0, 28.0, 'push', 36, P(GX, 0, 42, GX, 0, 0), P(GX, 0, 37, GX, 0, 0)),
  SH('G', 28.0, 33.0, 'orbit', 40, P(GX + 14, 9, 44, GX, 0, 0), P(GX - 12, 7, 46, GX, 0, 0)),
  SH('O', 33.0, 36.0, 'push', 46, P(...pa(bpos(15, 3, 1.9)), ...pa(bpos(-40, 0, 12))), P(...pa(bpos(12, 2.4, 1.8)), ...pa(bpos(-40, 0, 12)))),
  SH('B', 36.0, 41.0, 'push', 42, P(BX + 60, 6, 33, BX + 60, 4.6, 0), P(BX + 62.5, 5.8, 29, BX + 61, 4.6, 0)),
  SH('O', 41.0, 42.8, 'push', 40, P(...pa(bpos(13, 2.2, 2.4)), ...pa(bpos(-40, 0, 15))), P(...pa(bpos(11, 1.8, 2.25)), ...pa(bpos(-40, 0, 15)))),
  SH('O', 42.8, 47.0, 'push', 50, P(...pa(bpos(7, 15, 1.6)), ...pa(bpos(2, 0, 6))), P(...pa(bpos(14, 15, 2.2)), ...pa(bpos(26, 0, 3))), { cam: 'fling' }),
  SH('O', 47.0, 51.0, 'push', 40, P(...pa(bpos(42, -2, 1.2)), ...pa(bpos(34, 0, 1.1))), P(...pa(bpos(39, -1, 1.15)), ...pa(bpos(34, 0, 1.2)))),
  SH('O', 51.0, 55.0, 'push', 46, P(8.9, 5.9, 2.4, -40, 9, -300), P(8.6, 5.7, 1.3, -40, 9, -300)),
];

// ---------- state ----------
let ctx, sets = {}, sky, sun, hemi, post, camB, D, dg = {}, fx = {}, ship, heroS, heroI, sailors = [], globe = {}, bp = {}, wave = {};
const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), SV = new THREE.Vector3();
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function canvasTex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); t.anisotropy = 16; return t; }
const glowSprite = (stops, s, op = 1) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(stops), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: op, fog: false })); m.scale.setScalar(s); return m; };
function boom(t) { for (const [t0, t1, v] of EVENTS) if (t >= t0 && t < t1) return { age: t - t0, v, t0 }; return null; }

export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c; toonRamp(THREE, [0.36, 0.58, 0.82, 1.0]);
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  camera.far = 3000; camera.updateProjectionMatrix(); scene.fog = new THREE.Fog('#dfe8f0', 300, 2200);
  for (const [k, x] of [['O', 0], ['G', GX], ['B', BX]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  buildOcean(); buildIsland(); buildEruption(); ship = buildShip(); buildCast(); buildGlobe(); buildBlueprint(); buildOverlays(); buildDiagrams();
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 0.9, pr: 1.25 });
  fx.grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, amt: { value: 0.1 }, grain: { value: 0.03 }, warm: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uT, amt, grain, warm; varying vec2 vUv;
      float rnd(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + uT * 61.7) * 43758.5453); }
      void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb; float l = dot(c, vec3(.299, .587, .114));
        c = mix(c, c * vec3(1.06, 1.0, 0.92), smoothstep(.45, 1., l) * amt * 3.); c = mix(c, c * vec3(0.9, 0.98, 1.08), (1. - smoothstep(0., .45, l)) * amt * 3.);
        c = mix(c, c * vec3(1.12, 0.92, 0.78), warm); c = c + (c - .5) * .07 * (1. - abs(c - .5) * 2.); c += (rnd(vUv * 1000.) - .5) * grain; gl_FragColor = vec4(clamp(c, 0., 1.), 1.); }` });
  post.composer.insertPass(fx.grade, post.composer.passes.length - 1); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 3000);
  const sfx = shots.slice(1).map((s) => s.start); let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = sfx; } });
}

// ---------- O: ocean, sky, far coast ----------
function buildOcean() {
  const G = sets.O; fx.u = { uTime: { value: 0 } };
  sun = new THREE.DirectionalLight('#fff2dc', 2.2); G.add(sun); G.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.05; sun.shadow.radius = 3; Object.assign(sun.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 20, far: 400 });
  hemi = new THREE.HemisphereLight('#d8e8ff', '#5a7088', 1.35); G.add(hemi); fx.fill = new THREE.DirectionalLight('#cfe0ff', 0.7); fx.fill.position.set(-30, 25, 60); G.add(fx.fill);
  sky = makeSkyDome(THREE, { r: 2600, sun: SUNDIR.toArray(), zenith: '#3f78d4', horizon: '#e4edf4', warm: '#ffe0b8', cover: 0.42 }); G.add(sky);
  fx.glare = glowSprite([[0, 'rgba(255,250,232,1)'], [0.08, 'rgba(255,238,200,0.8)'], [0.3, 'rgba(255,214,160,0.22)'], [1, 'rgba(255,190,120,0)']], 760); fx.glare.position.copy(SUNDIR).multiplyScalar(2300); fx.glare.renderOrder = -5; G.add(fx.glare);
  // far Sumatra / Java coastline
  G.add(makeRidges(THREE, { cx: 0, cz: 0, r0: 1300, r1: 1750, h: 120, haze: '#e4edf4', grass: '#4f7f3f', seed: 11, na: 300, nr: 30, freq: 0.004, arc: [-0.97 * Math.PI, -0.08 * Math.PI] }));
  // ocean shader: waves, sky fresnel, sun glitter, shallow turquoise around the island, horizon fade
  fx.sea = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uZen: { value: C3('#3f78d4') }, uHor: { value: C3('#e4edf4') }, uSun: { value: SUNDIR.clone() }, uSunC: { value: C3('#fff0d0') }, uK: { value: new THREE.Vector2(K.x, K.z) }, uDark: { value: 0 } },
    vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float uT, uDark; uniform vec3 uZen, uHor, uSun, uSunC; uniform vec2 uK; varying vec3 vW;
      float hs(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hs(i), hs(i+vec2(1,0)), f.x), mix(hs(i+vec2(0,1)), hs(i+vec2(1,1)), f.x), f.y); }
      float hgt(vec2 p){ float t = uT; return 0.5*sin(p.x*0.11 + t*0.9) + 0.35*sin(p.y*0.17 - p.x*0.05 + t*1.3) + 0.5*vn(p*0.35 + vec2(t*0.25, t*0.1)) + 0.25*vn(p*1.3 - vec2(t*0.4, 0.)); }
      void main(){ vec2 p = vW.xz; float d = length(vW.xz - cameraPosition.xz); float e = 0.15; float sc = mix(0.55, 0.1, smoothstep(40., 600., d));
        vec3 n = normalize(vec3(-(hgt(p+vec2(e,0.))-hgt(p-vec2(e,0.)))*sc/(2.*e), 1., -(hgt(p+vec2(0.,e))-hgt(p-vec2(0.,e)))*sc/(2.*e)));
        vec3 v = normalize(cameraPosition - vW); vec3 r = reflect(-v, n); float f = 0.06 + 0.94 * pow(1. - max(dot(n, v), 0.), 5.);
        vec3 sky = mix(uHor, uZen, clamp(r.y * 2.2, 0., 1.)); float isl = 1. - smoothstep(300., 360., length(p - uK));
        vec3 deep = mix(vec3(0.02, 0.15, 0.27), vec3(0.06, 0.52, 0.55), isl);
        vec3 col = mix(deep, sky, f * (1. - 0.5 * isl)); float g = pow(max(dot(r, uSun), 0.), 350.) * 6. + pow(max(dot(r, uSun), 0.), 40.) * 0.25; col += uSunC * g;
        float foam = smoothstep(0.82, 0.98, vn(p*0.6 + vec2(uT*0.3, 0.))) * 0.3 * (1. - smoothstep(60., 300., d)); col = mix(col, vec3(0.95), foam * 0.5);
        float sh = smoothstep(296., 300., length(p - uK)) * (1. - smoothstep(300., 312., length(p - uK))); col = mix(col, vec3(0.97), sh * (0.55 + 0.45 * sin(length(p - uK) * 0.8 - uT * 2.)));
        col = mix(col, uHor, smoothstep(300., 2400., d)); col *= 1. - uDark * 0.5; gl_FragColor = vec4(col, 1.); }` });
  { const o = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000, 1, 1).rotateX(-Math.PI / 2), fx.sea); o.position.set(0, 0, -800); o.receiveShadow = true; G.add(o); }
}

// ---------- O: Krakatoa (volcano island with jungle, beach, palms) ----------
function islH(x, z) { const dx = x - K.x, dz = z - K.z, r = Math.hypot(dx, dz), a = Math.atan2(dz, dx);
  let h = PEAK * Math.pow(Math.max(0, 1 - r / R0), 1.3);
  h += (fbm2(dx * 0.02 + 3, dz * 0.02 - 1, 4) - 0.5) * 26 * Math.min(1, r / 60) * (1 - sm(R0 - 70, R0 - 25, r));
  h += Math.sin(a * 11 + r * 0.04) * 4 * sm(30, 120, r) * (1 - sm(200, 255, r));
  h -= 30 * Math.exp(-((r / 22) ** 2));
  const b = sm(R0 - 48, R0 - 16, r); h = h * (1 - b) + 1.4 * b - (r > R0 - 8 ? (r - (R0 - 8)) * 0.35 : 0); return h; }
function buildIsland() {
  const G = sets.O; const NR = 120, NA = 280, RM = 340; const pos = [], col = [], idx = []; const c = new THREE.Color();
  for (let j = 0; j <= NR; j++) for (let i = 0; i <= NA; i++) { const r = RM * (j / NR) ** 1.1, a = i / NA * Math.PI * 2; const x = K.x + Math.cos(a) * r, z = K.z + Math.sin(a) * r, y = islH(x, z); pos.push(x, y, z);
    const sl = Math.abs(islH(x + 1.5, z) - y) + Math.abs(islH(x, z + 1.5) - y); const nz = fbm2(x * 0.05, z * 0.05, 3);
    if (y < 0.2) c.set('#c8b183'); else if (r > R0 - 52 && y < 3) c.set('#ecd9a8').lerp(C3('#e0c690'), nz);
    else if (y < 72 && sl < 2.6) c.set('#2c6a2a').lerp(C3('#5c9a3c'), nz * 1.2).lerp(C3('#7a6a50'), Math.max(0, (y - 55) / 20));
    else c.set('#6b5e55').lerp(C3('#9a8c7c'), nz).lerp(C3('#4c4744'), (Math.sin(a * 23) * 0.5 + 0.5) * 0.35);
    if (r < 30) c.lerp(C3('#2e2622'), 0.8); c.offsetHSL(0, 0, (H(i, j) - 0.5) * 0.03); col.push(c.r, c.g, c.b); }
  for (let j = 0; j < NR; j++) for (let i = 0; i < NA; i++) { const a = j * (NA + 1) + i, b = a + NA + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
  const isl = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true })); isl.receiveShadow = true; G.add(isl);
  // crater lava pool
  fx.lava = new THREE.Mesh(new THREE.CircleGeometry(14, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ff7a2a' })); fx.lava.position.set(K.x, 96.5, K.z); G.add(fx.lava);
  // jungle (realistic instanced trees) on the lower slopes
  const items = []; for (let i = 0; i < 2600 && items.length < 1700; i++) { const a = H(i, 1) * Math.PI * 2, r = 60 + Math.sqrt(H(i, 2)) * 222; const x = K.x + Math.cos(a) * r, z = K.z + Math.sin(a) * r, y = islH(x, z); if (y < 2.4 || y > 70) continue;
    items.push({ x, z, y: y - 0.2, s: 5.5 + H(i, 3) * 3.5, kind: H(i, 4) > 0.8 ? 'pine' : 'oak' }); }
  G.add(forest(THREE, items, { shadow: false }));
  // palms: dense along the beach where the hero stands, sparse around the rest of the shore
  const pal = []; const ba = Math.atan2(DIR.z, DIR.x);
  for (let i = 0; i < 260; i++) { const near = i < 90; const a = near ? ba + (H(i, 11) - 0.5) * 0.42 : H(i, 12) * Math.PI * 2; const r = (near ? 262 : 258) + H(i, 13) * 22;
    const x = K.x + Math.cos(a) * r, z = K.z + Math.sin(a) * r; if (near && Math.abs((a - ba) * r) < 7 && r > 275) continue; pal.push({ x, z, y: islH(x, z) - 0.1, s: 1.05 + H(i, 14) * 0.35, ang: Math.atan2(z - K.z, x - K.x) }); }
  fx.palms = buildPalms(G, pal);
  // beach detail near the hero: rocks, driftwood, shells, crab, dune grass
  { const rg = []; for (let i = 0; i < 40; i++) { const p = bpos((H(i, 21) - 0.5) * 18, (H(i, 22) - 0.5) * 50, 0); const s = 0.2 + H(i, 23) * 0.8; const gg = new THREE.IcosahedronGeometry(s, 1); gg.scale(1, 0.6, 1.1); gg.translate(p.x, islH(p.x, p.z) + s * 0.2, p.z); rg.push(gg.toNonIndexed()); }
    const m = new THREE.Mesh(mergeGeometries(rg), toon(THREE, '#8a8276')); m.castShadow = m.receiveShadow = true; outline(THREE, m, 0.04); G.add(m); }
  { const p = bpos(-3, 6, 0); const dw = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.3, 5.5, 9).rotateZ(Math.PI / 2), toon(THREE, '#a89074')); dw.position.set(p.x, islH(p.x, p.z) + 0.2, p.z); dw.rotation.y = 0.6; dw.castShadow = true; outline(THREE, dw, 0.03); G.add(dw); }
  fx.beachY = islH(BP.x, BP.z);
}
function frondTex() { return canvasTex(512, 128, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = '#5a7a2a'; x.lineWidth = 5; x.beginPath(); x.moveTo(0, h / 2); x.lineTo(w, h / 2); x.stroke();
  for (let i = 0; i < 46; i++) { const u = i / 46, px = 10 + u * (w - 20), L = (1 - u * 0.75) * 58; for (const s of [-1, 1]) { const v = 0.75 + H(i, s + 2) * 0.4; x.strokeStyle = `rgb(${Math.round(60 * v)},${Math.round(140 * v)},${Math.round(45 * v)})`; x.lineWidth = 7 * (1 - u * 0.5); x.lineCap = 'round'; x.beginPath(); x.moveTo(px, h / 2); x.quadraticCurveTo(px + 14, h / 2 + s * L * 0.5, px + 26, h / 2 + s * L); x.stroke(); } } }); }
function buildPalms(G, items) { // curved ringed trunks + alpha-textured drooping fronds, 3 variants, instanced; returns per-variant handles for bending
  const tm = new THREE.MeshLambertMaterial({ vertexColors: true }); const fm = new THREE.MeshLambertMaterial({ map: frondTex(), alphaTest: 0.4, side: THREE.DoubleSide }); const out = [];
  for (let v = 0; v < 3; v++) { const list = items.filter((_, i) => i % 3 === v); if (!list.length) continue; const tr = [], fr = []; const Ht = 7 + v * 0.9, bend = 0.9 + v * 0.5; const top = new THREE.Vector3();
    for (let k = 0; k < 18; k++) { const u = k / 18, u2 = (k + 1) / 18; const a = V3(bend * u * u * 1.4, u * Ht, 0), b = V3(bend * u2 * u2 * 1.4, u2 * Ht, 0); const L = a.distanceTo(b); const g = new THREE.CylinderGeometry(0.2 - u2 * 0.07, 0.26 - u * 0.07, L * 1.02, 12, 2);
      const c = C3(k % 2 ? '#9a7a54' : '#86684a'); const col = []; const pa2 = g.attributes.position; for (let i = 0; i < pa2.count; i++) { const kk = pa2.getY(i) > 0 ? 0.8 : 1.05; col.push(c.r * kk, c.g * kk, c.b * kk); } g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), b.clone().sub(a).normalize())); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, 0); tr.push(g.toNonIndexed()); top.copy(b); }
    for (let k = 0; k < 3; k++) { const g = new THREE.SphereGeometry(0.17, 10, 8); const col = []; for (let i = 0; i < g.attributes.position.count; i++) col.push(0.36, 0.25, 0.12); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.translate(top.x + Math.cos(k * 2.1) * 0.2, top.y - 0.25, Math.sin(k * 2.1) * 0.2); tr.push(g.toNonIndexed()); }
    for (let k = 0; k < 13; k++) { const L = 3.4 + H(k, v) * 0.8; const g = new THREE.PlaneGeometry(L, 1.0, 14, 2); const pa2 = g.attributes.position; const droop = 0.75 + H(k, v + 5) * 0.5;
      for (let i = 0; i < pa2.count; i++) { const x = pa2.getX(i) + L / 2, y = pa2.getY(i); pa2.setXYZ(i, x, 0.55 * x - droop * x * x / L + Math.abs(y) * 0.28, y * (1 - x / (L * 1.15))); } g.computeVertexNormals();
      g.rotateZ(k < 4 ? 0.35 : 0); g.rotateY(k / 13 * Math.PI * 2 + H(k, 3) * 0.3); g.translate(top.x, top.y, top.z); fr.push(g); }
    const ti = new THREE.InstancedMesh(mergeGeometries(tr), tm, list.length), fi = new THREE.InstancedMesh(mergeGeometries(fr), fm, list.length); ti.castShadow = fi.castShadow = true; ti.receiveShadow = true;
    list.forEach((it, j) => { it.rot = H(j, v + 7) * 6.28; EE.set(0, it.rot, 0); QQ.setFromEuler(EE); M4.compose(V1.set(it.x, it.y, it.z), QQ, SV.setScalar(it.s)); ti.setMatrixAt(j, M4); fi.setMatrixAt(j, M4); }); G.add(ti, fi); out.push({ ti, fi, list }); }
  return out; }
function bendPalms(t) { // shock wall passes outward: palms whip flat away from the crater, then spring back a little
  const b = boom(t); const k = b && b.t0 === 42.0 ? b : null;
  for (const { ti, fi, list } of fx.palms) { list.forEach((it, j) => { let tilt = 0.03 * Math.sin(t * 1.3 + j);
      if (k) { const r = Math.hypot(it.x - CRATER.x, it.z - CRATER.z); const arr = Math.hypot(r, CRATER.y) / k.v; const a = k.age - arr; if (a > 0) tilt = 1.25 * (1 - Math.exp(-a * 9)) * (0.75 + 0.25 * Math.cos(a * 7) * Math.exp(-a * 2)); }
      const ax = V2.set(-Math.sin(it.ang), 0, Math.cos(it.ang)); QQ.setFromAxisAngle(ax, -tilt); EE.set(0, it.rot, 0); const q2 = new THREE.Quaternion().setFromEuler(EE); QQ.multiply(q2);
      M4.compose(V1.set(it.x, it.y, it.z), QQ, SV.setScalar(it.s)); ti.setMatrixAt(j, M4); fi.setMatrixAt(j, M4); }); ti.instanceMatrix.needsUpdate = fi.instanceMatrix.needsUpdate = true; } }

// ---------- O: eruption (ash column, flash, shock dome, condensation ring, debris) ----------
const NP = 900;
function buildEruption() {
  const G = sets.O; const g = new THREE.IcosahedronGeometry(1, 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { V1.fromBufferAttribute(p, i); V1.multiplyScalar(1 + (H(Math.round(V1.x * 9), Math.round(V1.y * 7 + V1.z * 5)) - 0.5) * 0.25); p.setXYZ(i, V1.x, V1.y, V1.z); } g.computeVertexNormals();
  fx.puffs = new THREE.InstancedMesh(g, toon(THREE, '#ffffff'), NP); fx.puffs.frustumCulled = false; fx.puffs.castShadow = false; G.add(fx.puffs);
  for (let i = 0; i < NP; i++) fx.puffs.setColorAt(i, C3('#ffffff'));
  fx.flash = glowSprite([[0, 'rgba(255,255,245,1)'], [0.15, 'rgba(255,240,200,0.85)'], [0.45, 'rgba(255,190,120,0.25)'], [1, 'rgba(255,150,80,0)']], 600, 0); fx.flash.position.copy(CRATER).add(V3(0, 20, 0)); G.add(fx.flash);
  fx.glow = glowSprite([[0, 'rgba(255,150,60,0.9)'], [0.35, 'rgba(255,90,30,0.35)'], [1, 'rgba(255,60,20,0)']], 140, 0.6); fx.glow.position.copy(CRATER).add(V3(0, 10, 0)); G.add(fx.glow);
  fx.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 96, 48, 0, Math.PI * 2, 0, Math.PI * 0.55), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uOp: { value: 1 } },
    vertexShader: 'varying vec3 vN, vV; void main(){ vec4 w = modelMatrix * vec4(position,1.); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform float uOp; varying vec3 vN, vV; void main(){ float f = 1. - abs(dot(vN, vV)); float a = pow(f, 3.) * 0.85 + 0.05; gl_FragColor = vec4(vec3(1.), a * uOp); }' }));
  fx.dome.position.copy(CRATER); fx.dome.visible = false; fx.dome.renderOrder = 5; G.add(fx.dome);
  fx.ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.012, 6, 220), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, depthWrite: false })); fx.ring.rotation.x = Math.PI / 2; fx.ring.position.set(K.x, 1.5, K.z); fx.ring.visible = false; G.add(fx.ring);
  // sand sheet / spray particles for the beach blast
  const n = 1400, pp = new Float32Array(n * 3); const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3));
  fx.sand = new THREE.Points(pg, new THREE.PointsMaterial({ color: '#f3e2b8', map: glowTex([[0, '#fff'], [0.55, 'rgba(255,255,255,.9)'], [1, 'rgba(255,255,255,0)']]), size: 0.26, transparent: true, opacity: 0.9, depthWrite: false })); fx.sand.frustumCulled = false; fx.sand.visible = false; G.add(fx.sand);
  // splash where the hero lands
  const sg = new THREE.IcosahedronGeometry(1, 1); fx.splash = new THREE.InstancedMesh(sg, toon(THREE, '#eaf8ff'), 60); fx.splash.frustumCulled = false; G.add(fx.splash);
  fx.splashRing = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, depthWrite: false })); G.add(fx.splashRing);
  // funnel smoke (ship)
  fx.smoke = new THREE.InstancedMesh(g, toon(THREE, '#4a4a4e'), 40); fx.smoke.frustumCulled = false; G.add(fx.smoke);
}
const PC = new THREE.Color();
function updateEruption(t) {
  const b = boom(t); const age = b ? b.age : -1; const wind = V3(0.9, 0, 0.25);
  for (let i = 0; i < NP; i++) { const s1 = H(i, 1), s2 = H(i, 2), s3 = H(i, 3), s4 = H(i, 4); let x, y, z, sz, shade;
    if (i < 380 || age < 0 || i % 2 === 0) { // standing ash column, drifting downwind
      const ph = (t * 0.035 + s1) % 1; const hgt = ph * 330; const sp = 10 + ph * 70 + s3 * 12; const a = s2 * 6.283;
      x = CRATER.x + Math.cos(a) * sp * 0.5 + wind.x * ph * ph * 260; z = CRATER.z + Math.sin(a) * sp * 0.5 + wind.z * ph * ph * 260; y = CRATER.y + 4 + hgt; sz = 9 + ph * 30 + s4 * 8; shade = 0.35 + ph * 0.35 + s4 * 0.1;
    } else { // eruption burst: jet + mushroom + base surge rolling out over the sea
      const e = Math.min(1, age / 3.2); const kind = s4;
      if (kind < 0.55) { const hgt = Math.min(age * 260, 900) * (0.25 + s1 * 0.75); const top = Math.max(0, hgt - 500) / 400; const a = s2 * 6.283, sp = 18 + s3 * 50 + top * 260 * s3;
        x = CRATER.x + Math.cos(a) * sp; z = CRATER.z + Math.sin(a) * sp; y = CRATER.y + hgt; sz = 16 + e * 40 * s1 + top * 30; shade = 0.3 + s1 * 0.35; }
      else { const a = s2 * 6.283, r = 30 + Math.min(age * 140, b.t0 > 40 ? 170 : 520) * (0.4 + s3 * 0.6); x = CRATER.x + Math.cos(a) * r; z = CRATER.z + Math.sin(a) * r; y = Math.max(8, islH(x, z) + 6) + s1 * 26 * e; sz = 10 + e * 26 * s1; shade = 0.42 + s1 * 0.25; } }
    sz *= Math.min(1, (t * 0.035 + s1) % 1 * 8 + (age >= 0 ? 1 : 0));
    M4.compose(V1.set(x, y, z), QQ.identity(), SV.setScalar(sz)); fx.puffs.setMatrixAt(i, M4); PC.setRGB(shade * 0.95, shade * 0.92, shade * 0.9); fx.puffs.setColorAt(i, PC); }
  fx.puffs.instanceMatrix.needsUpdate = true; fx.puffs.instanceColor.needsUpdate = true;
  const fl = age >= 0 ? Math.exp(-age * 3.2) : 0; fx.flash.material.opacity = Math.min(1, fl * 1.6); fx.flash.scale.setScalar(600 + age * 400);
  fx.glow.material.opacity = 0.55 + 0.3 * Math.sin(t * 7) * 0.3 + fl; fx.lava.material.color.setRGB(1, 0.45 + 0.1 * Math.sin(t * 5), 0.16);
  if (age >= 0) { const r = age * b.v; fx.dome.visible = r > 2; fx.dome.scale.setScalar(r); fx.dome.material.uniforms.uOp.value = 1 - sm(0.75, 1.0, r / 1100); fx.ring.visible = true; const rr = Math.sqrt(Math.max(1, r * r - CRATER.y * CRATER.y)); fx.ring.scale.setScalar(rr); fx.ring.material.opacity = 0.75 * (1 - sm(500, 1100, rr)); }
  else { fx.dome.visible = false; fx.ring.visible = false; }
  hemi.intensity = 1.35 + fl * 1.8;
}

// ---------- O: steamship "Norham Castle" (iron hull, funnel, two masts with sails, rigging, crew) ----------
function halfBeam(x) { const u = x / 21; return u >= 0 ? 4.3 * Math.pow(Math.max(0, 1 - Math.pow(u, 2.1)), 0.75) : 4.3 * Math.pow(Math.max(0.0, 1 - Math.pow(-u, 4.5)), 0.5) * 0.98 + 0.02; }
function buildShip() {
  const S = new THREE.Group(); sets.O.add(S); const R = {};
  // hull: lofted stations with a round bilge, sheer stripe and boot top
  const NS = 70, NJ = 14, pos = [], col = [], idx = []; const c = new THREE.Color();
  const sec = (s) => (s < 0.4 ? Math.pow(Math.sin(s / 0.4 * Math.PI / 2), 0.75) : 1);
  for (let side of [1, -1]) { const base = pos.length / 3;
    for (let i = 0; i <= NS; i++) { const x = -20 + 41 * i / NS; const b = halfBeam(x);
      for (let j = 0; j <= NJ; j++) { const s = j / NJ; const y = -2.8 + s * (DECK + 2.8); const z = side * b * sec(s) * (1 + 0.03 * s); pos.push(x, y, z);
        if (y < 0.35) c.set('#9e2b25'); else if (y < 0.7) c.set('#f2f0ea'); else if (y > DECK - 0.42 && y < DECK - 0.22) c.set('#c9a24a'); else c.set('#1e2026'); col.push(c.r, c.g, c.b); } }
    for (let i = 0; i < NS; i++) for (let j = 0; j < NJ; j++) { const a = base + i * (NJ + 1) + j, bb = a + NJ + 1; if (side > 0) idx.push(a, bb, a + 1, bb, bb + 1, a + 1); else idx.push(a, a + 1, bb, bb, a + 1, bb + 1); } }
  { const base = pos.length / 3; for (let j = 0; j <= NJ; j++) { const s = j / NJ, y = -2.8 + s * (DECK + 2.8), b = halfBeam(-20) * sec(s); pos.push(-20, y, b, -20, y, -b); c.set(y < 0.35 ? '#9e2b25' : '#1e2026'); col.push(c.r, c.g, c.b, c.r, c.g, c.b); }
    for (let j = 0; j < NJ; j++) { const a = base + j * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } }
  const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); hg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); hg.setIndex(idx); hg.computeVertexNormals();
  const hull = new THREE.Mesh(hg, toon(THREE, '#ffffff', { vertexColors: true })); hull.castShadow = hull.receiveShadow = true; outline(THREE, hull, 0.06); S.add(hull);
  // deck (planks) + bulwark with a teak cap rail
  const outlinePts = []; for (let i = 0; i <= 60; i++) { const x = -20 + 41 * i / 60; outlinePts.push([x, halfBeam(x)]); }
  const shp = new THREE.Shape(); shp.moveTo(-20, -halfBeam(-20)); for (const [x, b] of outlinePts) shp.lineTo(x, b); for (let i = outlinePts.length - 1; i >= 0; i--) shp.lineTo(outlinePts[i][0], -outlinePts[i][1]);
  const dg2 = new THREE.ShapeGeometry(shp, 2); dg2.rotateX(Math.PI / 2); dg2.translate(0, DECK, 0); const uv = dg2.attributes.uv, pp = dg2.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, pp.getX(i) / 8, pp.getZ(i) / 8);
  const plank = canvasTex(512, 512, (x, w, h) => { for (let i = 0; i < 16; i++) { const v = 0.88 + H(i, 3) * 0.2; x.fillStyle = `rgb(${Math.round(214 * v)},${Math.round(180 * v)},${Math.round(132 * v)})`; x.fillRect(0, i * 32, w, 32); x.fillStyle = 'rgba(70,48,30,0.55)'; x.fillRect(0, i * 32, w, 2); for (let k = 0; k < 3; k++) x.fillRect(H(i, k) * w, i * 32, 2, 32); } });
  const deck = new THREE.Mesh(dg2, toon(THREE, '#ffffff', { map: plank, side: THREE.DoubleSide })); deck.receiveShadow = true; S.add(deck);
  const sheer = (x) => Math.max(0, x / 21) ** 2 * 0.9 + Math.max(0, -x / 20) ** 2 * 0.3;
  { const bw = []; for (const side of [1, -1]) { const p2 = [], ix = []; outlinePts.forEach(([x, b], i) => { p2.push(x, DECK, side * b, x, DECK + 0.95 + sheer(x), side * b); if (i) { const a = (i - 1) * 2; ix.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p2, 3)); g.setIndex(ix); g.computeVertexNormals(); bw.push(g); }
    const m = new THREE.Mesh(mergeGeometries(bw), toon(THREE, '#f4f1ea', { side: THREE.DoubleSide })); m.castShadow = true; S.add(m);
    for (const side of [1, -1]) { const cv = new THREE.CatmullRomCurve3(outlinePts.map(([x, b]) => V3(x, DECK + 0.97 + sheer(x), side * b))); const rail = new THREE.Mesh(new THREE.TubeGeometry(cv, 120, 0.1, 6), toon(THREE, '#8a5a32')); rail.castShadow = true; outline(THREE, rail, 0.02); S.add(rail); } }
  // deckhouse with portholes, bridge with windows + wings, lifeboats on davits
  const port = canvasTex(512, 128, (x, w, h) => { x.fillStyle = '#f6f3ec'; x.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { x.fillStyle = '#b8a06a'; x.beginPath(); x.arc(32 + i * 64, 60, 17, 0, 7); x.fill(); x.fillStyle = '#26323e'; x.beginPath(); x.arc(32 + i * 64, 60, 12, 0, 7); x.fill(); x.fillStyle = 'rgba(255,255,255,0.6)'; x.fillRect(26 + i * 64, 52, 4, 6); } x.fillStyle = '#d8d2c4'; x.fillRect(0, h - 10, w, 10); });
  const dh = new THREE.Mesh(new THREE.BoxGeometry(9, 2.4, 4.8).translate(-5.5, DECK + 1.2, 0), [toon(THREE, '#f6f3ec'), toon(THREE, '#f6f3ec'), toon(THREE, '#8a5a32'), toon(THREE, '#f6f3ec'), toon(THREE, '#ffffff', { map: port }), toon(THREE, '#ffffff', { map: port })]); dh.castShadow = dh.receiveShadow = true; outline(THREE, dh, 0.03); S.add(dh);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(9.6, 0.2, 5.4).translate(-5.5, DECK + 2.5, 0), toon(THREE, '#9a6a3e')); roof.castShadow = true; S.add(roof);
  const win = canvasTex(256, 64, (x, w, h) => { x.fillStyle = '#f6f3ec'; x.fillRect(0, 0, w, h); for (let i = 0; i < 6; i++) { x.fillStyle = '#2c3a48'; x.fillRect(8 + i * 41, 14, 32, 30); x.fillStyle = 'rgba(190,225,255,0.5)'; x.fillRect(10 + i * 41, 16, 10, 26); } });
  const br = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.6, 4.0).translate(-2.2, DECK + 3.4, 0), [toon(THREE, '#ffffff', { map: win }), toon(THREE, '#f6f3ec'), toon(THREE, '#8a5a32'), toon(THREE, '#f6f3ec'), toon(THREE, '#f6f3ec'), toon(THREE, '#f6f3ec')]); br.castShadow = true; outline(THREE, br, 0.03); S.add(br);
  const wing = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.15, 8.6).translate(-2.0, DECK + 2.62, 0), toon(THREE, '#9a6a3e')); wing.castShadow = true; S.add(wing);
  { const rr = []; for (let z = -4.2; z <= 4.21; z += 0.6) rr.push(new THREE.CylinderGeometry(0.03, 0.03, 0.8, 5).translate(-1.25, DECK + 3.05, z)); rr.push(new THREE.CylinderGeometry(0.05, 0.05, 8.6, 6).rotateX(Math.PI / 2).translate(-1.25, DECK + 3.45, 0)); const m = new THREE.Mesh(mergeGeometries(rr), toon(THREE, '#f4f1ea')); S.add(m); }
  for (const s of [1, -1]) { const lb = new THREE.Mesh(new THREE.CapsuleGeometry(0.55, 3.2, 4, 10).rotateZ(Math.PI / 2), toon(THREE, '#f4f1ea')); lb.scale.set(1, 0.7, 1); lb.position.set(-7, DECK + 3.1, s * 2.55); lb.castShadow = true; outline(THREE, lb, 0.03); S.add(lb);
    const cov = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.12, 0.9), toon(THREE, '#b9a47a')); cov.position.set(-7, DECK + 3.42, s * 2.55); S.add(cov);
    for (const dx of [-1.6, 1.6]) { const d = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.06, 6, 12, Math.PI), toon(THREE, '#e8e4dc')); d.position.set(-7 + dx, DECK + 3.3, s * 2.1); d.rotation.y = Math.PI / 2; S.add(d); } }
  // funnel: Castle Line red with black top, raked aft; steam whistle
  { const fg = new THREE.CylinderGeometry(1.0, 1.1, 6.2, 28, 6, false); const cc = []; const fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) { const y = fp.getY(i); const k = y > 1.7 ? C3('#1a1a1e') : y > 1.4 ? C3('#f2f0ea') : C3('#d23a2a'); cc.push(k.r, k.g, k.b); } fg.setAttribute('color', new THREE.Float32BufferAttribute(cc, 3));
    const fn = new THREE.Mesh(fg, toon(THREE, '#ffffff', { vertexColors: true })); fn.position.set(-6.2, DECK + 2.5 + 3.0, 0); fn.rotation.z = 0.09; fn.castShadow = true; outline(THREE, fn, 0.05); S.add(fn); R.funnelTop = V3(-6.5, DECK + 2.5 + 6.1, 0); }
  // masts, yards, sails (billowed canvas), rigging
  R.sails = []; R.ropes = [];
  const canvasMap = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#f3ead2'; x.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { x.fillStyle = 'rgba(150,130,95,0.35)'; x.fillRect(i * 32, 0, 2, h); } x.fillStyle = 'rgba(150,130,95,0.45)'; x.fillRect(0, 0, w, 6); x.fillRect(0, h - 6, w, 6); for (let i = 0; i < 26; i++) { x.fillStyle = 'rgba(120,100,70,0.2)'; x.fillRect(H(i, 1) * w, 10, 3, 6); } });
  const mastM = toon(THREE, '#a07848'), yardM = toon(THREE, '#8a6238'), ropeM = toon(THREE, '#3a2c20');
  const rope = (a, b, r = 0.035, live = false) => { const d = b.clone().sub(a); const g = new THREE.CylinderGeometry(r, r, d.length(), 5); g.translate(0, -d.length() / 2, 0); const m = new THREE.Mesh(g, ropeM); const piv = new THREE.Group(); piv.position.copy(a); piv.quaternion.setFromUnitVectors(V3(0, -1, 0), d.normalize()); piv.add(m); S.add(piv); if (live) R.ropes.push({ piv, q0: piv.quaternion.clone(), seed: R.ropes.length }); return piv; };
  for (const [mx, top, tiers] of [[11, 25, [[10.5, 6.2, 9.2], [16, 11.2, 7.6], [20.5, 16.3, 6.0]]], [-14, 23, [[10.5, 6.2, 8.4], [15.5, 11.0, 6.8]]]]) {
    const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.24, top - DECK, 12).translate(mx, (top + DECK) / 2, 0), mastM); mast.castShadow = true; outline(THREE, mast, 0.03); S.add(mast);
    const top2 = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.15, 12).translate(mx, top - 6, 0), yardM); S.add(top2);
    for (const [yy, bot, w] of tiers) { const yard = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, w + 0.6, 8).rotateX(Math.PI / 2).translate(mx + 0.25, yy, 0), yardM); yard.castShadow = true; outline(THREE, yard, 0.02); S.add(yard);
      const hgt = yy - bot - 0.2; const sg = new THREE.PlaneGeometry(w, hgt, 14, 10); sg.rotateY(Math.PI / 2); const p0 = sg.attributes.position.array.slice();
      const mat = toon(THREE, '#ffffff', { map: canvasMap, side: THREE.DoubleSide, alphaMap: null, alphaTest: 0.5 }); const sail = new THREE.Mesh(sg, mat); sail.position.set(mx + 0.35, (yy + bot) / 2 - 0.1, 0); sail.castShadow = true; S.add(sail);
      R.sails.push({ sail, p0, w, h: hgt, mat, seed: R.sails.length });
      for (const s of [1, -1]) rope(V3(mx + 0.25, yy, s * w / 2), V3(mx + 0.4, bot, s * (w / 2 - 0.3)), 0.025); }
    for (const s of [1, -1]) for (let k = 0; k < 4; k++) rope(V3(mx, top - 6 + 0.1, s * 0.3), V3(mx - 1.6 + k * 1.05, DECK + 1.0 + sheer(mx), s * (halfBeam(mx - 1.6 + k * 1.05) - 0.05)), 0.03);
    for (const s of [1, -1]) rope(V3(mx, top - 0.3, 0), V3(mx - 3, DECK + 1.0, s * (halfBeam(mx - 3) - 0.1)), 0.03, true); }
  rope(V3(11, 24.6, 0), V3(20.6, DECK + 1.9, 0), 0.045); rope(V3(11, 18, 0), V3(-14, 17.5, 0), 0.035, true); rope(V3(-14, 22.6, 0), V3(-19.6, DECK + 1.2, 0), 0.04, true);
  // anchor, name boards, hull portholes, ventilators, hatch, wheel, bell
  for (const s of [1, -1]) { const nm = canvasTex(512, 96, (x, w, h) => { x.clearRect(0, 0, w, h); x.fillStyle = '#e8d38a'; x.font = 'bold 64px Georgia, serif'; x.textAlign = 'center'; x.fillText('NORHAM CASTLE', w / 2, 70); });
    const nb = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 0.95), new THREE.MeshBasicMaterial({ map: nm, transparent: true, depthWrite: false })); const xb = 15.6; nb.position.set(xb, DECK - 0.9, s * (halfBeam(xb) + 0.03)); nb.rotation.y = s > 0 ? -Math.atan2(halfBeam(xb + 1) - halfBeam(xb - 1), 2) : Math.PI + Math.atan2(halfBeam(xb + 1) - halfBeam(xb - 1), 2); S.add(nb);
    const an = new THREE.Group(); const sh2 = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 1.6, 6), toon(THREE, '#2a2a2e')); const cr = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.1, 6, 16, Math.PI), toon(THREE, '#2a2a2e')); cr.rotation.z = Math.PI; cr.position.y = -0.7; an.add(sh2, cr); an.position.set(18.2, DECK - 0.6, s * (halfBeam(18.2) + 0.12)); an.rotation.y = s > 0 ? 0 : Math.PI; S.add(an);
    const ph = []; for (let x = -16; x <= 13; x += 1.7) { const b = halfBeam(x); const g = new THREE.CircleGeometry(0.17, 12); g.rotateY(s > 0 ? 0 : Math.PI); g.translate(x, 1.9, s * (b + 0.02)); ph.push(g); } S.add(new THREE.Mesh(mergeGeometries(ph), new THREE.MeshBasicMaterial({ color: '#c9b37a' }))); }
  for (const [x, z] of [[2, 1.6], [2, -1.6], [-12, 1.4]]) { const v = new THREE.Group(); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 1.4, 12), toon(THREE, '#f2f0ea')); p.position.y = 0.7; const h2 = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.2, 8, 16, Math.PI), toon(THREE, '#d23a2a')); h2.position.y = 1.4; h2.rotation.y = Math.PI / 2; v.add(p, h2); v.position.set(x, DECK, z); outline(THREE, p, 0.03); S.add(v); }
  { const hc = new THREE.Mesh(new THREE.BoxGeometry(3, 0.5, 2.6).translate(5.8, DECK + 0.25, 0), toon(THREE, '#8a5a32')); hc.castShadow = true; outline(THREE, hc, 0.03); S.add(hc); const tarp = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.1, 2.4).translate(5.8, DECK + 0.55, 0), toon(THREE, '#5a6a4a')); S.add(tarp); }
  { const w = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.05, 6, 20), toon(THREE, '#8a5a32')); w.position.set(-1.0, DECK + 3.4, 0); w.rotation.y = Math.PI / 2; S.add(w); }
  // waterline foam + bow wave
  { const fm = new THREE.MeshBasicMaterial({ map: canvasTex(256, 32, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.8)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { x.clearRect(H(i, 1) * w, H(i, 2) * h, 6, 3); } }), transparent: true, depthWrite: false });
    for (const s of [1, -1]) { const p2 = [], ix = [], u2 = []; outlinePts.forEach(([x, b], i) => { p2.push(x, 0.08, s * (b + 0.05), x, 0.08, s * (b + 1.1 + Math.max(0, x / 21) * 0.8)); u2.push(i / 10, 0, i / 10, 1); if (i) { const a = (i - 1) * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p2, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u2, 2)); g.setIndex(ix); const m = new THREE.Mesh(g, fm); m.material.side = THREE.DoubleSide; S.add(m); } }
  R.group = S; return R;
}
function updateShip(t) {
  const S = ship.group; S.position.set(0, 0.25 * Math.sin(t * 0.9) - 0.1, 0); S.rotation.set(0.018 * Math.sin(t * 0.7 + 1), 0, 0.01 * Math.sin(t * 0.55));
  const hit = t >= T_HIT && t < 18 ? t - T_HIT : -1; const torn = hit >= 0;
  for (const s of ship.sails) { const g = s.sail.geometry, p = g.attributes.position; const gust = torn ? Math.exp(-hit * 1.6) : 0;
    for (let i = 0; i < p.count; i++) { const y0 = s.p0[i * 3 + 1], z0 = s.p0[i * 3 + 2]; const v = y0 / s.h + 0.5, u = z0 / s.w + 0.5; const bil = Math.sin(v * Math.PI) * (0.7 + 0.3 * Math.sin(u * Math.PI)) * 1.1;
      const ripple = 0.06 * Math.sin(t * 3 + u * 6 + s.seed) + (torn ? (0.9 * Math.sin(t * 19 + u * 9 + v * 7 + s.seed) * (0.3 + gust) * v) : 0);
      p.setX(i, bil * (torn ? 1 - 0.5 * v : 1) - (torn ? gust * 2.4 * v : 0) + ripple); }
    p.needsUpdate = true; g.computeVertexNormals();
    const want = torn ? fx.tornA : null; if (s.mat.alphaMap !== want) { s.mat.alphaMap = want; s.mat.needsUpdate = true; } }
  ship.ropes.forEach((r) => { r.piv.quaternion.copy(r.q0); if (torn) { const a = Math.min(1.3, hit * 2.2) + 0.25 * Math.sin(hit * 6 + r.seed) * Math.exp(-hit); r.piv.rotateX(a * (r.seed % 2 ? 1 : -1)); } });
  // funnel smoke
  for (let i = 0; i < 40; i++) { const ph = (t * 0.25 + H(i, 3)) % 1; const p = ship.funnelTop; M4.compose(V1.set(p.x - ph * 14, p.y + ph * 7, p.z + (H(i, 4) - 0.5) * ph * 4), QQ.identity(), SV.setScalar(0.5 + ph * 1.8)); fx.smoke.setMatrixAt(i, M4); }
  fx.smoke.instanceMatrix.needsUpdate = true; fx.smoke.position.copy(S.position); fx.smoke.rotation.copy(S.rotation);
}

// ---------- cast ----------
let SKIN, INK, EYEW;
function bland(r) { SKIN ??= toon(THREE, '#f3f1ec'); INK ??= new THREE.MeshBasicMaterial({ color: '#1d1d22' }); const body = r.head.children[0].material;
  r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; }); EYEW ??= new THREE.MeshBasicMaterial({ color: '#ffffff' });
  r.eyes.forEach((e) => { const b = e.e.children[0]; b.material = EYEW; const ring = new THREE.Mesh(b.geometry, INK); ring.scale.set(b.scale.x * 1.2, b.scale.y * 1.17, b.scale.z * 0.8); ring.position.z = -0.008; e.e.add(ring); });
  r.lids.forEach((l) => (l.visible = false)); if (r.nose) r.nose.visible = false;
  const ink = (o) => o.traverse((x) => { if (x.isMesh && x.material.isMeshBasicMaterial && x.material.color.getHex() === 0xffffff) x.material = INK; });
  Object.values(r.mouths).forEach(ink); r.brows.forEach(ink); return r; }
const SM = (o) => { const r = makeStickMan(THREE, o); const f = r.pose.bind(r); r.pose = (p, t) => f({ ...p, yaw: Math.PI / 2 + (p.yaw ?? 0) }, t); return r; };
function wrap(rig, parent) { const w = new THREE.Group(); w.add(rig.g); parent.add(w); rig.w = w; return rig; }
const place = (r, x, y, z, psi) => { r.w.position.set(x, y, z); r.w.rotation.set(0, psi - Math.PI / 2, 0); };
const SAILORS = [[3.5, -2.5, Math.PI * 0.95], [6.5, 2.4, Math.PI * 0.75], [14.5, 1.6, Math.PI * 1.1], [-12.5, 1.6, Math.PI * 0.8], [-15.5, -1.8, Math.PI * 1.05], [1.0, 1.2, Math.PI * 0.6]];
function buildCast() {
  heroS = wrap(SM({ detail: true, seed: 1 }), ship.group); heroI = wrap(SM({ detail: true, seed: 1 }), sets.O);
  SAILORS.forEach(([x, z, psi], i) => { const r = wrap(bland(SM({ scarf: false, detail: true, seed: 3 + i, iris: '#2a2a30' })), ship.group); r.x = x; r.z = z; r.psi = psi; sailors.push(r); });
  fx.tornA = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#ffffff'; x.fillRect(0, 0, w, h); x.fillStyle = '#000'; for (let k = 0; k < 6; k++) { x.beginPath(); const cx = 30 + H(k, 9) * 200, cy = 60 + H(k, 8) * 170; x.moveTo(cx, cy); for (let j = 0; j < 16; j++) { const a = j / 16 * 6.283; const r = (12 + H(k, j) * 34) * (j % 2 ? 0.4 : 1); x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * 1.5); } x.fill(); } x.lineWidth = 6; x.strokeStyle = '#000'; for (let k = 0; k < 3; k++) { x.beginPath(); let px = 40 + H(k, 5) * 170, py = h; x.moveTo(px, py); for (let j = 0; j < 8; j++) { px += (H(k, j + 20) - 0.5) * 50; py -= h / 12; x.lineTo(px, py); } x.stroke(); } });
  fx.tornA.colorSpace = THREE.NoColorSpace;
  // dizzy stars for the pop-up
  fx.stars = []; const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + Math.PI / 2, r = i % 2 ? 0.07 : 0.17; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  for (let k = 0; k < 4; k++) { const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.05, bevelEnabled: false }), toon(THREE, '#ffd23f')); outline(THREE, m, 0.02); sets.O.add(m); fx.stars.push(m); }
}
const handsFace = { aL: [2.45, 1.95], aR: [2.4, 2.0] };
function heroPoseShip(t) { const br = Math.sin(t * 2.2) * 0.01; const p = { ...POSE.stand, f: 1, y: 0.9 + br, face: 'smile', look: [0, 0], yaw: 0, wind: [-1, 0.25, 0.3], flutter: 0.5 };
  if (t < 8.0) { p.face = 'smile'; p.yaw = 0.5 * Math.sin(t * 0.6); p.aR = [0.4, 1.3]; p.aL = [0.1, 0.3]; }
  else if (t < 10.4) { p.face = t < 8.65 ? 'smile' : 'o'; p.look = [0, 0.1]; p.aL = [0.6, 0.9]; p.aR = [0.5, 0.8]; p.yaw = 0; }
  else if (t < T_HIT) { p.face = t < 11.4 ? 'o' : 'worry'; p.sweat = t > 11.8; p.look = [Math.sin(t * 1.7) * 0.5, 0]; p.yaw = Math.sin(t * 1.1) * 0.25; p.aL = [0.7, 1.4]; p.aR = [0.6, 1.3]; p.lean = 0.05 * Math.sin(t * 7); }
  else if (t < 18) { const k = sm(T_HIT, T_HIT + 0.25, t); p.face = 'scream'; p.sweat = true; Object.assign(p, { aL: [lerp(0.7, handsFace.aL[0], k), lerp(1.4, handsFace.aL[1], k)], aR: [lerp(0.6, handsFace.aR[0], k), lerp(1.3, handsFace.aR[1], k)] }); p.lean = -0.25 * k * Math.exp(-(t - T_HIT) * 1.5) + 0.1 * k; p.y = 0.9 - 0.12 * k; p.lL = [0.3, 0.5]; p.lR = [-0.1, 0.4]; p.flutter = 2.2; p.wind = [-1, 0.1, 0]; p.tilt = 0.06 * Math.sin(t * 25) * Math.exp(-(t - T_HIT)); }
  else { p.face = t < 52.45 ? 'flat' : 'o'; p.look = [0, 0.1]; p.aL = [0.5, 0.8]; p.aR = [0.45, 0.7]; }
  return p; }
function sailorPose(i, t) { const p = { ...POSE.stand, f: 1, y: 0.9, face: 'smile', look: [0, 0], yaw: 0 }; const ph = i * 1.3;
  if (t < 8.6 || t >= 51) { p.yaw = 0.4 * Math.sin(t * 0.5 + ph); p.aR = [0.3 + 0.2 * Math.sin(t + ph), 0.6]; p.face = i % 2 ? 'smile' : 'flat'; }
  else if (t < T_HIT) { p.face = 'o'; p.yaw = 0; p.aR = i % 2 ? [2.4, 0.3] : [0.5, 0.9]; p.aL = [0.3, 0.6]; }
  else { const k = sm(T_HIT + 0.05 * i, T_HIT + 0.3 + 0.05 * i, t); p.face = i % 3 ? 'scream' : 'worry'; Object.assign(p, { aL: [lerp(0.3, 2.45, k), lerp(0.6, 1.95, k)], aR: [lerp(0.5, 2.4, k), lerp(0.9, 2.0, k)] }); p.lean = 0.35 * k; p.y = 0.9 - 0.3 * k; p.lL = [0.9 * k, 1.4 * k]; p.lR = [0.6 * k, 1.2 * k]; }
  return p; }
function heroIslePos(t) { // beach -> flung seaward -> splash -> floating
  if (t < T_FLING) return { p: V3(BP.x, fx.beachY, BP.z), spin: 0, air: false };
  if (t < T_SPLASH) { const u = (t - T_FLING) / (T_SPLASH - T_FLING); const d = u * 36; const y = fx.beachY + 1 + Math.sin(u * Math.PI) * 11 - u * 2; return { p: BP.clone().addScaledVector(DIR, d).setY(y), spin: u * 9.5, air: true }; }
  const L = BP.clone().addScaledVector(DIR, 36); const u = sm(T_SPLASH, T_SPLASH + 1.2, t); return { p: L.setY(lerp(-2.5, -1.0 + 0.12 * Math.sin(t * 2.4), sm(47.0, 47.6, t))), spin: 0, air: false, sea: true, u };
}
function updateCast(t) {
  const onShip = t < 18 || t >= 51; heroS.w.visible = onShip; sailors.forEach((r) => (r.w.visible = onShip)); heroI.w.visible = t >= 33 && t < 51;
  if (onShip) { place(heroS, HERO_S.x, HERO_S.y, HERO_S.z, t < 8 ? Math.PI * 0.85 : Math.PI); heroS.pose(heroPoseShip(t), t);
    sailors.forEach((r, i) => { let psi = r.psi; if (t >= 8.6 && t < 51) psi = Math.PI + (i - 2.5) * 0.08; place(r, r.x, DECK, r.z, psi); r.pose(sailorPose(i, t), t); }); }
  if (heroI.w.visible) { const s = heroIslePos(t); const p = { ...POSE.stand, f: 1, y: 0.9, face: 'worry', look: [0, 0.35], yaw: 0, wind: [-1, 0.2, 0.2], flutter: 0.5 };
    let psi = Math.atan2(DIR.x, DIR.z);
    if (t < T_FLING) { p.face = t < 41.9 ? 'worry' : 'o'; p.look = [Math.sin(t * 0.9) * 0.3, 0.45]; p.yaw = Math.PI * 0.0; p.aL = [0.4, 1.0]; p.aR = [0.35, 0.9]; p.sweat = t > 41; p.tilt = -0.1; }
    if (s.air) { p.face = 'scream'; p.aL = [2.6, 0.2]; p.aR = [-2.4, 0.3]; p.lL = [1.0, 0.6]; p.lR = [-0.8, 0.9]; p.flutter = 2.4; p.wind = [-0.2, 1, 0]; }
    if (s.sea) { p.face = 'grin'; p.aL = [2.7, 0.4]; p.aR = [2.5, 0.5]; const sp = (t - 47) * 5; p.look = [Math.cos(sp) * 0.9, Math.sin(sp) * 0.9]; p.blink = 0; p.tilt = 0.25 * Math.sin(t * 2.2); p.flutter = 0.2; p.sag = 0.6; }
    heroI.w.position.copy(s.p); heroI.w.rotation.set(0, psi - Math.PI / 2, 0); if (s.air) heroI.w.rotateZ(-s.spin); heroI.pose(p, t);
    fx.stars.forEach((m, k) => { m.visible = !!s.sea && t > 47.3; const a = t * 3 + k * Math.PI / 2; const hp = heroI.head.getWorldPosition(V1); m.position.set(hp.x + Math.cos(a) * 0.62, hp.y + 0.6 + 0.06 * Math.sin(a * 2), hp.z + Math.sin(a) * 0.62); m.rotation.y = a * 2; }); }
  else fx.stars.forEach((m) => (m.visible = false));
  // splash + sand sheet
  const sp = t - T_SPLASH; const L = BP.clone().addScaledVector(DIR, 36);
  for (let i = 0; i < 60; i++) { const live = sp > 0 && sp < 1.6; const a = H(i, 1) * 6.283, v = 3 + H(i, 2) * 5, up = 6 + H(i, 3) * 9; const x = L.x + Math.cos(a) * v * sp, z = L.z + Math.sin(a) * v * sp, y = up * sp - 9.8 * sp * sp;
    M4.compose(V1.set(x, Math.max(-1, y), z), QQ.identity(), SV.setScalar(live && y > -0.8 ? 0.18 + H(i, 4) * 0.25 : 0)); fx.splash.setMatrixAt(i, M4); }
  fx.splash.instanceMatrix.needsUpdate = true; fx.splashRing.position.set(L.x, 0.15, L.z); fx.splashRing.scale.setScalar(sp > 0 ? 1 + sp * 6 : 0.001); fx.splashRing.material.opacity = sp > 0 ? Math.max(0, 0.8 - sp * 0.4) : 0;
  const ws = t - T_FLING + 0.05; fx.sand.visible = ws > 0 && ws < 4.5;
  if (fx.sand.visible) { const a = fx.sand.geometry.attributes.position; for (let i = 0; i < a.count; i++) { const s0 = (H(i, 5) - 0.5) * 60, d0 = (H(i, 6) - 0.5) * 24 - 6; const sp2 = 18 + H(i, 7) * 26; const d = d0 + ws * sp2; const y = fx.beachY + 0.1 + Math.min(3.5, ws * (1 + H(i, 8) * 4)) * Math.exp(-Math.max(0, ws - 1.4) * 0.8) + Math.sin(i + ws * 9) * 0.1;
      const p = BP.clone().addScaledVector(DIR, d).addScaledVector(PERP, s0); a.setXYZ(i, p.x, y, p.z); } a.needsUpdate = true; fx.sand.material.opacity = 0.9 * (1 - sm(3.0, 4.5, ws)); }
}

// ---------- G: globe (hand-drawn continents, pressure wave laps) ----------
const LAND = [
  [[-168, 66], [-162, 70], [-141, 70], [-128, 70], [-115, 68], [-95, 72], [-80, 73], [-65, 62], [-60, 55], [-56, 52], [-66, 45], [-70, 42], [-75, 38], [-76, 35], [-81, 31], [-80, 26], [-82, 25], [-83, 29], [-89, 30], [-94, 29], [-97, 26], [-97, 22], [-95, 18], [-90, 16], [-88, 21], [-87, 16], [-83, 10], [-79, 9], [-77, 8], [-80, 8], [-85, 11], [-92, 14], [-98, 16], [-105, 20], [-110, 24], [-112, 29], [-115, 30], [-118, 34], [-122, 37], [-124, 40], [-124, 46], [-123, 49], [-130, 55], [-138, 59], [-146, 61], [-152, 59], [-158, 57], [-165, 55], [-160, 58], [-166, 61], [-165, 64]],
  [[-73, 78], [-60, 82], [-30, 83], [-20, 80], [-20, 70], [-42, 60], [-50, 62], [-55, 68], [-60, 76]],
  [[-80, 9], [-75, 11], [-71, 12], [-62, 11], [-52, 5], [-50, 0], [-44, -3], [-35, -6], [-35, -9], [-39, -15], [-41, -22], [-48, -26], [-53, -34], [-58, -38], [-63, -41], [-65, -46], [-68, -51], [-70, -55], [-74, -52], [-75, -46], [-73, -38], [-71, -30], [-70, -18], [-76, -13], [-81, -6], [-80, -1], [-78, 2]],
  [[-9, 37], [-9, 43], [-2, 44], [-1, 46], [-4, 48], [2, 51], [5, 53], [8, 54], [9, 57], [11, 58], [5, 62], [14, 67], [20, 70], [30, 70], [40, 67], [44, 68], [55, 69], [60, 70], [70, 73], [80, 73], [95, 77], [105, 78], [115, 73], [130, 72], [140, 72], [160, 70], [170, 70], [180, 68], [180, 65], [178, 64], [170, 60], [163, 58], [162, 55], [156, 51], [155, 57], [150, 59], [143, 59], [137, 54], [141, 49], [135, 43], [130, 42], [129, 35], [127, 35], [126, 38], [125, 40], [121, 41], [122, 37], [119, 35], [121, 31], [122, 29], [119, 25], [115, 22], [110, 21], [108, 21], [106, 18], [109, 12], [105, 9], [103, 10], [100, 13], [99, 9], [103, 1], [101, 3], [98, 8], [98, 16], [94, 16], [92, 22], [87, 21], [80, 15], [78, 8], [76, 10], [73, 16], [72, 21], [67, 24], [62, 25], [57, 25], [56, 27], [52, 27], [48, 30], [50, 26], [56, 24], [59, 22], [55, 17], [52, 16], [44, 13], [43, 16], [39, 21], [35, 28], [33, 30], [34, 32], [36, 36], [30, 36], [27, 37], [26, 40], [23, 40], [23, 37], [20, 40], [19, 42], [13, 45], [12, 44], [16, 41], [18, 40], [15, 38], [12, 42], [9, 44], [3, 43], [0, 39], [-2, 37], [-6, 36]],
  [[-17, 21], [-17, 15], [-15, 11], [-12, 7], [-8, 4], [-2, 5], [5, 4], [9, 4], [10, 1], [9, -2], [12, -6], [13, -12], [12, -18], [15, -27], [18, -34], [20, -35], [26, -34], [31, -30], [33, -26], [35, -24], [36, -19], [40, -15], [40, -10], [39, -5], [41, -1], [44, 2], [48, 5], [51, 11], [44, 11], [43, 12], [39, 16], [38, 19], [37, 22], [35, 25], [33, 29], [32, 31], [30, 31], [25, 32], [20, 31], [19, 30], [15, 32], [11, 33], [10, 37], [3, 37], [-2, 35], [-6, 36], [-10, 30], [-13, 27], [-17, 22]],
  [[44, -25], [47, -25], [50, -16], [49, -12], [44, -16]],
  [[114, -22], [114, -26], [115, -34], [118, -35], [124, -33], [129, -32], [135, -34], [138, -35], [140, -38], [147, -39], [150, -37], [153, -29], [153, -25], [149, -21], [146, -19], [145, -15], [142, -11], [141, -13], [139, -17], [136, -12], [132, -11], [130, -13], [127, -14], [123, -17], [121, -19]],
  [[95, 5], [98, 4], [104, -2], [106, -6], [104, -6], [100, -2], [97, 1]], [[105, -6], [110, -7], [114, -8], [108, -8], [105, -7]], [[109, 1], [111, 2], [117, 7], [119, 5], [118, 1], [116, -4], [111, -3], [109, -1]],
  [[119, -5], [120, 0], [125, 1], [121, -1], [122, -5]], [[131, -1], [138, -2], [147, -6], [150, -10], [142, -9], [138, -8], [134, -4]], [[120, 18], [122, 18], [126, 7], [122, 7], [120, 14]],
  [[130, 31], [135, 34], [140, 35], [142, 40], [141, 45], [143, 44], [141, 38], [136, 36], [132, 34]], [[-5, 50], [1, 51], [2, 53], [-2, 56], [-3, 58], [-6, 58], [-5, 55], [-3, 54], [-5, 52]], [[-10, 52], [-6, 52], [-6, 55], [-8, 55]],
  [[-24, 65], [-14, 66], [-14, 64], [-22, 63]], [[172, -35], [178, -38], [174, -41], [167, -46], [171, -44], [174, -39]], [[80, 6], [82, 7], [80, 10]], [[-85, 22], [-74, 20], [-77, 20], [-82, 23]],
];
const ll2v = (lat, lon) => { const la = lat * Math.PI / 180, ph = (lon + 180) / 360 * Math.PI * 2; return V3(-Math.cos(ph) * Math.cos(la), Math.sin(la), Math.sin(ph) * Math.cos(la)); };
const GR = 10;
function buildGlobe() {
  const G = sets.G; const W2 = 2048, H2 = 1024; const px = ([lon, lat]) => [(lon + 180) / 360 * W2, (90 - lat) / 180 * H2];
  const tex = canvasTex(W2, H2, (x, w, h) => { const og = x.createLinearGradient(0, 0, 0, h); og.addColorStop(0, '#2a6fb8'); og.addColorStop(0.5, '#1f86c8'); og.addColorStop(1, '#2a6fb8'); x.fillStyle = og; x.fillRect(0, 0, w, h);
    const path = () => { x.beginPath(); for (const poly of LAND) { poly.forEach((p, i) => { const [a, b] = px(p); i ? x.lineTo(a, b) : x.moveTo(a, b); }); x.closePath(); } };
    x.save(); x.shadowColor = 'rgba(120,220,240,0.9)'; x.shadowBlur = 26; path(); x.fillStyle = '#5aa84a'; x.fill(); x.restore();
    x.save(); path(); x.clip(); for (let i = 0; i < 9000; i++) { const xx = H(i, 1) * w, yy = H(i, 2) * h; x.fillStyle = H(i, 3) > 0.5 ? 'rgba(40,110,40,0.35)' : 'rgba(140,190,90,0.3)'; x.beginPath(); x.arc(xx, yy, 3 + H(i, 4) * 9, 0, 7); x.fill(); }
      const desert = (lon, lat, rx, ry) => { const [a, b] = px([lon, lat]); const g = x.createRadialGradient(a, b, 0, a, b, rx); g.addColorStop(0, 'rgba(226,200,130,0.95)'); g.addColorStop(1, 'rgba(226,200,130,0)'); x.fillStyle = g; x.save(); x.translate(a, b); x.scale(1, ry / rx); x.translate(-a, -b); x.beginPath(); x.arc(a, b, rx, 0, 7); x.fill(); x.restore(); };
      desert(10, 23, 230, 70); desert(45, 23, 110, 60); desert(133, -25, 120, 60); desert(100, 42, 130, 40); desert(-112, 33, 60, 40); desert(62, 35, 90, 40);
      x.fillStyle = 'rgba(245,250,255,0.95)'; x.fillRect(0, 0, w, px([0, 72])[1]); x.restore();
    x.lineWidth = 2.5; x.strokeStyle = '#2d5a2a'; path(); x.stroke();
    x.fillStyle = '#f4f8ff'; x.beginPath(); x.moveTo(0, h); for (let i = 0; i <= 64; i++) x.lineTo(i / 64 * w, px([0, -68 - 3 * Math.sin(i * 1.7)])[1]); x.lineTo(w, h); x.fill();
    x.strokeStyle = 'rgba(255,255,255,0.12)'; x.lineWidth = 1.5; for (let lo = -180; lo <= 180; lo += 30) { x.beginPath(); x.moveTo(px([lo, 0])[0], 0); x.lineTo(px([lo, 0])[0], h); x.stroke(); } for (let la = -60; la <= 60; la += 30) { x.beginPath(); x.moveTo(0, px([0, la])[1]); x.lineTo(w, px([0, la])[1]); x.stroke(); } });
  globe.g = new THREE.Group(); G.add(globe.g); globe.g.rotation.order = 'XYZ';
  const s = new THREE.Mesh(new THREE.SphereGeometry(GR, 128, 96), toon(THREE, '#ffffff', { map: tex })); outline(THREE, s, 0.12); globe.g.add(s);
  G.add(new THREE.HemisphereLight('#e8f0ff', '#202848', 1.3)); const kl = new THREE.DirectionalLight('#fff6e8', 1.6); kl.position.set(-20, 18, 30); G.add(kl);
  const halo = glowSprite([[0.62, 'rgba(120,190,255,0)'], [0.68, 'rgba(120,190,255,0.7)'], [0.8, 'rgba(90,150,255,0.25)'], [1, 'rgba(60,100,255,0)']], GR * 2.95, 0.9); halo.position.z = -2; G.add(halo);
  { const n = 3000, sp = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const u = H(i, 1) * 2 - 1, a = H(i, 2) * 6.283, r = 300 + H(i, 3) * 200; sp.set([Math.sqrt(1 - u * u) * Math.cos(a) * r, u * r, Math.sqrt(1 - u * u) * Math.sin(a) * r], i * 3); }
    G.add(new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(sp, 3)), new THREE.PointsMaterial({ color: '#ffffff', size: 1.3, sizeAttenuation: true, fog: false }))); }
  // pressure-wave fronts (great-circle rings around Krakatoa)
  globe.src = ll2v(-6.1, 105.4); globe.u = { uSrc: { value: globe.src }, uA: { value: new THREE.Vector4(-1, -1, -1, -1) }, uW: { value: new THREE.Vector4() }, uFill: { value: 0 } };
  const rm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: globe.u,
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `uniform vec3 uSrc; uniform vec4 uA, uW; uniform float uFill; varying vec3 vP;
      void main(){ float d = acos(clamp(dot(vP, uSrc), -1., 1.)); float c = 0.; for (int i = 0; i < 4; i++) { float a = uA[i]; if (a < 0.) continue; float x = (d - a) / 0.03; c += uW[i] * (exp(-x * x) + 0.35 * exp(-x * x * 0.08) * step(d, a)); }
        c += uFill * step(d, uA.x) * 0.08; gl_FragColor = vec4(vec3(1.0, 0.75, 0.35) * c + vec3(1.) * c * 0.4, clamp(c, 0., 1.)); }` });
  globe.g.add(new THREE.Mesh(new THREE.SphereGeometry(GR * 1.006, 128, 96), rm));
  // pins
  const pin = (lat, lon, col, h = 0.9) => { const p = new THREE.Group(); const st = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, h, 6).translate(0, h / 2, 0), toon(THREE, '#f4f4f4')); const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10).translate(0, h, 0), toon(THREE, col)); outline(THREE, b, 0.04); p.add(st, b);
    const v = ll2v(lat, lon); p.position.copy(v).multiplyScalar(GR); p.quaternion.setFromUnitVectors(V3(0, 1, 0), v); globe.g.add(p); p.userData.v = v; p.userData.ball = b; return p; };
  globe.kra = pin(-6.1, 105.4, '#ff8a2a', 1.1); globe.rod = pin(-19.7, 63.4, '#ff3d4d', 1.1);
  globe.cities = [[51.5, -0.1], [40.7, -74], [35.7, 139.7], [-33.9, 151.2], [-33.9, 18.4], [19.4, -99.1], [55.8, 37.6], [-23.5, -46.6]].map(([a, b]) => pin(a, b, '#ffffff', 0.7));
  // 4,800 km arc across the USA
  { const a = ll2v(37.8, -122.4), b = ll2v(40.7, -74.0); const ax = a.clone().cross(b).normalize(); const pts = []; const tot = 4800 / 6371; for (let i = 0; i <= 80; i++) pts.push(a.clone().applyAxisAngle(ax, tot * i / 80).multiplyScalar(GR * 1.02));
    globe.arc = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.09, 8), new THREE.MeshBasicMaterial({ color: '#ffd23f' })); globe.g.add(globe.arc); globe.arcEnds = [pts[0], pts[80], pts[40]]; }
}
const orientTo = (lat, lon) => { const v = ll2v(lat, lon); return [lat * Math.PI / 180, -Math.atan2(v.x, v.z)]; };
function updateGlobe(t) {
  const a1 = orientTo(-10, 88), a2 = orientTo(35, -95), a3 = orientTo(12, 60 - (t - 28) * 30);
  let r; if (t < 25.6) r = [a1[0], a1[1] + (t - 23) * 0.02]; else if (t < 28) { const k = sm(25.6, 26.8, t); r = [lerp(a1[0], a2[0], k), lerp(a1[1] + 0.052, a2[1], k)]; } else { const k = sm(28, 29, t); r = [lerp(a2[0], a3[0], k), a3[1] * k + a2[1] * (1 - k)]; }
  globe.g.rotation.set(r[0], r[1], 0);
  const A = globe.u.uA.value, Wt = globe.u.uW.value; A.set(-1, -1, -1, -1); Wt.set(0, 0, 0, 0); globe.u.uFill.value = 0;
  const rodAng = 4800 / 6371;
  if (t < 28) { const a = Math.min(Math.PI, (t - 23.25) * rodAng / 1.5); if (t > 23.25) { A.x = a; Wt.x = 1; globe.u.uFill.value = 1; } }
  else { const ph = (t - 28.2) * 2.3; for (let k = 0; k < 4; k++) { const p = ph - k * 0.9; if (p < 0) continue; const m = p % (2 * Math.PI); A.setComponent(k, m < Math.PI ? m : 2 * Math.PI - m); Wt.setComponent(k, 1 - k * 0.2); } }
  globe.laps = t < 28.2 ? 0 : Math.min(7, Math.floor((t - 28.2) * 2.3 / Math.PI) + 1);
  globe.rod.userData.ball.scale.setScalar(1 + (t > 24.75 && t < 28 ? 0.35 * Math.max(0, Math.sin((t - 24.75) * 8)) : 0));
  globe.cities.forEach((c) => { const d = Math.acos(Math.min(1, Math.max(-1, c.userData.v.dot(globe.src)))); let hit = 0; for (let k = 0; k < 4; k++) { const a = A.getComponent(k); if (a >= 0) hit = Math.max(hit, Math.exp(-(((d - a) / 0.08) ** 2))); } c.userData.ball.scale.setScalar(1 + hit * 0.9); c.userData.ball.material.color.set(hit > 0.3 ? '#ffd23f' : '#ffffff'); });
  const ak = sm(26.4, 27.6, t) * (t < 28.2 ? 1 : 1 - sm(28.2, 28.6, t)); globe.arc.visible = ak > 0.01; globe.arc.geometry.setDrawRange(0, Math.floor(160 * 8 * 6 * ak));
}

// ---------- B: blueprint (decibel ladder + waveform) ----------
function buildBlueprint() {
  const G = sets.B; bp.bg = skyGradient(THREE, '#020817', '#08193a', '#0f2f5e');
  G.add(new THREE.HemisphereLight('#bfe6ff', '#1a2a4a', 1.4)); const kl = new THREE.DirectionalLight('#ffffff', 1.3); kl.position.set(4, 8, 10); G.add(kl);
  const grid = new THREE.GridHelper(240, 120, '#3a8ad8', '#173a6a'); grid.material.transparent = true; grid.material.opacity = 0.55; G.add(grid);
  // decibel columns: [x, dB, colour, label]
  bp.cols = [[-6.4, 30, '#5ad1ff'], [-2.1, 120, '#ffb02a'], [2.2, 150, '#ff7a3a'], [6.5, 172, '#ff3d4d']].map(([x, db, col], i) => {
    const h = db / 10; const g = new THREE.BoxGeometry(2.6, 1, 2.6).translate(0, 0.5, 0); const m = new THREE.ShaderMaterial({ transparent: true, uniforms: { c: { value: C3(col) } },
      vertexShader: 'varying vec3 vP; varying vec3 vN; void main(){ vP = position; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
      fragmentShader: 'uniform vec3 c; varying vec3 vP; varying vec3 vN; void main(){ float k = 0.35 + 0.65 * vP.y; float e = max(step(0.46, abs(vP.x)), step(0.46, abs(vP.z))); float top = step(0.99, vP.y); gl_FragColor = vec4(c * (0.45 + 0.6 * k) + e * 0.25 + top * 0.3, 0.82 + 0.18 * e); }' });
    const col3 = new THREE.Mesh(g, m); col3.position.set(x, 0, 0); G.add(col3); const ed = new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.7 })); col3.add(ed);
    const icon = new THREE.Group(); G.add(icon); return { m: col3, h, icon, x, db, t0: 18.25 + i * 0.75 }; });
  // icons: whisperer, speaker stack, jet engine, mini volcano
  { const r = bland(SM({ scarf: false, detail: true, seed: 21, iris: '#2a2a30' })); const w = new THREE.Group(); w.add(r.g); w.scale.setScalar(0.55); w.rotation.y = -0.3; bp.cols[0].icon.add(w); r.pose({ ...POSE.stand, f: 1, y: 0.9, face: 'o', aR: [1.9, 2.2] }, 0); bp.whisper = r; }
  { const g2 = new THREE.Group(); for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const b = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1.0, 0.8), toon(THREE, '#1c1c22')); b.position.set(-0.52 + i * 1.04, 0.5 + j * 1.02, 0); outline(THREE, b, 0.03); const cone = new THREE.Mesh(new THREE.CircleGeometry(0.34, 20), toon(THREE, '#55555e')); cone.position.set(0, 0, 0.41); const dot = new THREE.Mesh(new THREE.CircleGeometry(0.12, 14), toon(THREE, '#9a9aa6')); dot.position.z = 0.42; b.add(cone, dot); g2.add(b); } bp.cols[1].icon.add(g2); }
  { const g2 = new THREE.Group(); const nac = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.7, 2.6, 28, 1, true).rotateX(Math.PI / 2), toon(THREE, '#d8dce4', { side: THREE.DoubleSide })); outline(THREE, nac, 0.04); const fan = new THREE.Group(); for (let k = 0; k < 14; k++) { const bl = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.75, 0.04), toon(THREE, '#6a6e78')); bl.position.y = 0.4; const piv = new THREE.Group(); piv.rotation.z = k / 14 * Math.PI * 2; bl.rotation.y = 0.5; piv.add(bl); fan.add(piv); } fan.position.z = 1.1; const hub = new THREE.Mesh(new THREE.SphereGeometry(0.22, 14, 10), toon(THREE, '#3a3e48')); hub.position.z = 1.15; g2.add(nac, fan, hub); g2.position.y = 0.9; g2.rotation.y = 0.5; bp.fan = fan; bp.cols[2].icon.add(g2); }
  { const g2 = new THREE.Group(); const cone = new THREE.Mesh(new THREE.ConeGeometry(1.4, 1.4, 24, 1, true), toon(THREE, '#6b5e55')); cone.position.y = 0.7; outline(THREE, cone, 0.04); const lv = new THREE.Mesh(new THREE.CircleGeometry(0.3, 16).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ff7a2a' })); lv.position.y = 1.35; g2.add(cone, lv); bp.mini = []; for (let k = 0; k < 10; k++) { const p = new THREE.Mesh(new THREE.IcosahedronGeometry(0.3, 1), toon(THREE, '#8a8a90')); g2.add(p); bp.mini.push(p); } bp.cols[3].icon.add(g2); }
  // threshold planes: PAIN (120) and EARDRUMS (150)
  bp.lines = [[12, '#ffb02a'], [15, '#ff3d4d']].map(([y, c]) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(18, 0.12), new THREE.MeshBasicMaterial({ color: c, transparent: true })); m.position.set(0, y, 1.6); G.add(m); const f = new THREE.Mesh(new THREE.PlaneGeometry(18, 2.2), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.08, depthWrite: false })); f.position.set(0, y - 1.1, 1.55); G.add(f); return [m, f]; });
  // waveform rig at x+60
  wave.g = new THREE.Group(); wave.g.position.x = 60; G.add(wave.g);
  const lineM = (c, op = 1) => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: op });
  wave.atm = new THREE.Mesh(new THREE.BoxGeometry(30, 0.06, 0.06), lineM('#5ad1ff', 0.6)); wave.atm.position.y = 6; wave.g.add(wave.atm);
  wave.vac = new THREE.Mesh(new THREE.BoxGeometry(30, 0.14, 0.14), lineM('#ff3d4d')); wave.vac.position.y = 1.0; wave.g.add(wave.vac);
  wave.vacGlow = new THREE.Mesh(new THREE.PlaneGeometry(30, 1.6), new THREE.MeshBasicMaterial({ color: '#ff3d4d', transparent: true, opacity: 0.14, depthWrite: false })); wave.vacGlow.position.set(0, 0.2, -0.1); wave.g.add(wave.vacGlow);
  wave.mat = new THREE.MeshBasicMaterial({ color: '#ffd23f' }); wave.tube = null;
  wave.wall = new THREE.Mesh(new THREE.BoxGeometry(0.6, 12, 6), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uOp: { value: 0 } },
    vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: 'uniform float uOp; varying vec3 vP; void main(){ float k = 1. - abs(vP.x) / 0.3; gl_FragColor = vec4(vec3(1., 0.85, 0.6) * (0.6 + 0.4 * k), uOp * (0.35 + 0.5 * k)); }' }));
  wave.wall.position.set(0, 6.5, 0); wave.g.add(wave.wall);
  wave.icon = bland(SM({ scarf: false, detail: true, seed: 33, iris: '#2a2a30' })); { const w = new THREE.Group(); w.add(wave.icon.g); w.position.set(12.5, 1.15, 0.5); w.rotation.y = -Math.PI / 2 - 0.4; w.scale.setScalar(1.1); wave.g.add(w); wave.iconW = w; }
}
function waveAmp(t) { return lerp(1.2, 5.0, sm(36.3, 38.6, t)); }
function updateBlueprint(t) {
  for (const c of bp.cols) { const k = sm(c.t0, c.t0 + 0.7, t); const h = Math.max(0.001, c.h * k); c.m.scale.y = h; c.icon.position.set(c.x, h + 0.05, 0); c.icon.visible = k > 0.05; c.icon.scale.setScalar(sm(c.t0 + 0.4, c.t0 + 0.8, t) + 0.001); }
  bp.fan.rotation.z = t * 25; bp.mini.forEach((p, k) => { const ph = (t * 0.6 + k / 10) % 1; p.position.set(Math.sin(k * 2.3) * 0.3 * ph, 1.4 + ph * 2.2, Math.cos(k * 1.7) * 0.3 * ph); p.scale.setScalar(0.4 + ph * 1.2); });
  bp.whisper.pose({ ...POSE.stand, f: 1, y: 0.9, face: 'o', aR: [1.9, 2.2], look: [0.3, 0] }, t);
  bp.lines.forEach(([m, f], i) => { const k = sm(19.2 + i * 0.9, 19.8 + i * 0.9, t); m.scale.x = k + 0.001; m.material.opacity = k; f.material.opacity = 0.08 * k; });
  // waveform: amplitude grows; troughs clip at vacuum; past 194 dB the crest steepens into a travelling wall
  if (t > 35.5 && t < 41.5) { const A = waveAmp(t), shock = sm(38.6, 39.4, t), pts = []; const ph = t * 3.2;
    for (let i = 0; i <= 260; i++) { const x = -14 + 28 * i / 260; let s = Math.sin(x * 0.9 - ph); if (shock > 0) { const fr = ((x * 0.9 - ph) / (Math.PI * 2)) % 1; const saw = 1 - 2 * ((fr + 1) % 1); s = lerp(s, saw, shock); }
      let y = 6 + A * s; y = Math.max(1.0 + 0.07, y); pts.push(V3(x, y, 0)); }
    if (wave.tube) { wave.g.remove(wave.tube); wave.tube.geometry.dispose(); } wave.tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 520, 0.13, 6), wave.mat); wave.g.add(wave.tube);
    wave.mat.color.set(A > 4.8 ? '#ff6a3a' : '#ffd23f'); wave.vac.scale.y = 1 + (A > 4.8 ? 0.6 * Math.abs(Math.sin(t * 20)) : 0);
    const wk = sm(39.0, 39.5, t); wave.wall.material.uniforms.uOp.value = wk; wave.wall.position.x = lerp(-10, 11.5, sm(39.0, 40.6, t)); wave.iconW.visible = true;
    const hitK = sm(40.35, 40.6, t); wave.iconW.position.set(12.5 + hitK * 6, 1.15 + Math.sin(hitK * Math.PI) * 2, 0.5); wave.iconW.rotation.z = -hitK * 2.5;
    wave.icon.pose({ ...POSE.stand, f: 1, y: 0.9, face: t < 39.2 ? 'smile' : t < 40.35 ? 'o' : 'scream', look: [-0.6, 0], aL: hitK > 0 ? [2.6, 0.3] : [0.2, 0.3], aR: hitK > 0 ? [-2.4, 0.3] : [0.3, 0.4] }, t); }
}

// ---------- overlays: crack, gauge, flashes ----------
function buildOverlays() {
  const stg = document.getElementById('stage'), cap = document.getElementById('cap'); const NS = 'http://www.w3.org/2000/svg';
  fx.black = document.createElement('div'); fx.black.style.cssText = 'position:absolute;inset:0;background:#000;opacity:0;pointer-events:none'; stg.insertBefore(fx.black, cap);
  fx.white = document.createElement('div'); fx.white.style.cssText = 'position:absolute;inset:0;background:#fff8ea;opacity:0;pointer-events:none'; stg.insertBefore(fx.white, cap);
  // cracked screen: branching cracks + spider rings from an impact point (deterministic)
  const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('width', 1080); svg.setAttribute('height', 1920); svg.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;opacity:0'; stg.insertBefore(svg, cap); fx.crackSvg = svg;
  const O = [610, 820]; fx.cracks = []; const mk = (d, w) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', '#ffffff'); p.setAttribute('stroke-width', w); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round'); p.style.filter = 'drop-shadow(0 0 2px rgba(0,0,0,0.9)) drop-shadow(0 0 6px rgba(160,210,255,0.6))'; svg.appendChild(p); const L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L; fx.cracks.push({ p, L }); return p; };
  for (let i = 0; i < 13; i++) { let a = i / 13 * Math.PI * 2 + H(i, 1) * 0.4, x = O[0], y = O[1]; let d = `M${x},${y}`; const n = 7 + Math.floor(H(i, 2) * 6);
    for (let j = 0; j < n; j++) { const L = 60 + H(i, j + 3) * 140; a += (H(i, j + 30) - 0.5) * 0.7; x += Math.cos(a) * L; y += Math.sin(a) * L; d += ` L${x.toFixed(1)},${y.toFixed(1)}`;
      if (H(i, j + 60) > 0.6) { let bx = x, by = y, ba = a + (H(i, j + 90) > 0.5 ? 0.9 : -0.9); let bd = `M${bx.toFixed(1)},${by.toFixed(1)}`; for (let q = 0; q < 3; q++) { bx += Math.cos(ba) * (40 + H(q, i + j) * 70); by += Math.sin(ba) * (40 + H(q, i + j) * 70); ba += (H(q, j) - 0.5) * 0.6; bd += ` L${bx.toFixed(1)},${by.toFixed(1)}`; } mk(bd, 2.2); } }
    mk(d, 3.6 - H(i, 9) * 1.2); }
  for (const r of [70, 150, 260]) { let d = ''; for (let i = 0; i <= 13; i++) { const a = i / 13 * Math.PI * 2 + H(i, 1) * 0.4, rr = r * (0.85 + H(i, r) * 0.3); const x = O[0] + Math.cos(a) * rr, y = O[1] + Math.sin(a) * rr; d += (i ? ' L' : 'M') + x.toFixed(1) + ',' + y.toFixed(1); } mk(d, 2); }
  { const c = document.createElementNS(NS, 'circle'); c.setAttribute('cx', O[0]); c.setAttribute('cy', O[1]); c.setAttribute('r', 26); c.setAttribute('fill', 'rgba(255,255,255,0.55)'); c.style.filter = 'blur(6px)'; svg.appendChild(c); }
  // decibel gauge
  const g = document.createElementNS(NS, 'svg'); g.setAttribute('width', 560); g.setAttribute('height', 360); g.style.cssText = 'position:absolute;left:260px;top:170px;pointer-events:none;opacity:0;filter:drop-shadow(0 10px 24px rgba(0,0,0,.6))'; stg.insertBefore(g, cap); fx.gauge = g;
  const cx = 280, cy = 300, R = 230, A0 = Math.PI, A1 = 2 * Math.PI; const arcP = (r, a0, a1) => `M${cx + Math.cos(a0) * r},${cy + Math.sin(a0) * r} A${r},${r} 0 0 1 ${cx + Math.cos(a1) * r},${cy + Math.sin(a1) * r}`;
  g.innerHTML = `<defs><linearGradient id="gz" x1="0" x2="1"><stop offset="0" stop-color="#5ad1ff"/><stop offset="0.6" stop-color="#ffb02a"/><stop offset="1" stop-color="#ff3d4d"/></linearGradient></defs>
    <path d="M${cx - R - 26},${cy} A${R + 26},${R + 26} 0 0 1 ${cx + R + 26},${cy} L${cx + R - 70},${cy} A${R - 70},${R - 70} 0 0 0 ${cx - R + 70},${cy} Z" fill="rgba(8,12,30,0.88)" stroke="#ffffff" stroke-opacity="0.5" stroke-width="3"/>
    <path d="${arcP(R - 20, A0, A1)}" stroke="url(#gz)" stroke-width="26" fill="none" stroke-linecap="round"/>` +
    Array.from({ length: 21 }, (_, i) => { const a = A0 + (A1 - A0) * i / 20, r1 = R - 44, r2 = i % 5 ? R - 56 : R - 66; return `<line x1="${cx + Math.cos(a) * r1}" y1="${cy + Math.sin(a) * r1}" x2="${cx + Math.cos(a) * r2}" y2="${cy + Math.sin(a) * r2}" stroke="#fff" stroke-width="${i % 5 ? 3 : 5}"/>` + (i % 5 ? '' : `<text x="${cx + Math.cos(a) * (R - 92)}" y="${cy + Math.sin(a) * (R - 92) + 10}" fill="#cfe6ff" font-size="26" font-family="Montserrat" font-weight="900" text-anchor="middle">${i * 10}</text>`); }).join('') +
    `<g id="ndl"><path d="M${cx - 9},${cy} L${cx},${cy - R + 34} L${cx + 9},${cy} Z" fill="#ffffff"/><circle cx="${cx}" cy="${cy}" r="18" fill="#ff3d4d" stroke="#fff" stroke-width="4"/></g>
    <text id="dbv" x="${cx}" y="${cy - 48}" fill="#ffffff" font-size="64" font-family="Montserrat" font-weight="900" text-anchor="middle">0 dB</text>`;
  fx.ndl = g.querySelector('#ndl'); fx.dbv = g.querySelector('#dbv');
}
function updateOverlays(t) {
  // hook: impact at 2.55 -> silence + crack + gauge slam
  const ci = 2.55; const ck = sm(ci, ci + 0.22, t); fx.crackSvg.style.opacity = t < 4.2 && t >= ci ? 0.95 : 0; fx.cracks.forEach(({ p, L }, i) => { p.style.strokeDashoffset = L * (1 - sm(ci + (i % 7) * 0.012, ci + 0.2 + (i % 5) * 0.03, t)); });
  const gk = t >= 2.4 && t < 4.2 ? sm(2.4, 2.55, t) : 0; fx.gauge.style.opacity = gk; if (gk > 0) { const v = 172 * (1 - Math.exp(-Math.max(0, t - ci) * 9)) + (t > ci ? 6 * Math.sin((t - ci) * 40) * Math.exp(-(t - ci) * 4) : 0); fx.ndl.setAttribute('transform', `rotate(${-90 + v / 200 * 180} 280 300)`); fx.dbv.textContent = `${Math.round(Math.max(0, v))} dB`; fx.gauge.style.transform = `translate(${(t > ci ? Math.sin(t * 90) * 10 * Math.exp(-(t - ci) * 3) : 0)}px,0) scale(${1 + 0.06 * Math.exp(-Math.max(0, t - ci) * 6) * (t > ci ? 1 : 0)})`; }
  const w = (a, d) => (t >= a ? Math.exp(-(t - a) / d) : 0);
  fx.white.style.opacity = Math.min(1, w(1.55, 0.12) * 0.75 + w(ci, 0.08) * 0.9 + w(8.6, 0.1) * 0.35 + w(T_HIT, 0.08) * 0.6 + w(42.0, 0.12) * 0.7 + w(T_FLING, 0.06) * 0.5 + w(52.4, 0.1) * 0.35);
  fx.black.style.opacity = t >= 33.0 && t < 34.35 ? 0.72 * (1 - sm(34.0, 34.35, t)) : t > ci && t < 2.62 ? 0.4 : 0;
}

// ---------- diagrams ----------
function buildDiagrams() {
  D = makeDiagram(document.getElementById('stage'));
  dg.date = D.panel({ label: 'SUNDA STRAIT · 10:02 AM', value: '27 AUG 1883', color: DC.amber }); dg.date.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.kra = D.tag('KRAKATOA', DC.amber); dg.kraL = D.leader(DC.amber);
  dg.count = D.panel({ label: 'SOUND ARRIVES IN', value: '3:07', sub: '64 KM ÷ 343 M/S', color: DC.cyan, bar: true }); dg.count.d.querySelector('.dg-val').style.fontSize = '130px';
  dg.quote = D.panel({ label: "SHIP'S LOG · NORHAM CASTLE", value: '', sub: '— CAPT. SAMPSON, 27 AUG 1883', color: DC.red }); { const v = dg.quote.d.querySelector('.dg-val'); v.style.cssText += ';font-size:62px;white-space:normal;display:block;width:820px;line-height:1.12'; v.textContent = '"OVER HALF MY CREW\'S EARDRUMS HAVE BEEN SHATTERED."'; }
  dg.db = bp.cols.map((c, i) => D.tag(['WHISPER', 'ROCK CONCERT', 'JET ENGINE', 'KRAKATOA'][i] + ` · <span class="n">${c.db}</span> dB`, [DC.cyan, DC.amber, '#ff7a3a', DC.red][i]));
  dg.pain = D.tag('PAIN', DC.amber); dg.ear = D.tag('EARDRUMS BURST', DC.red);
  dg.at = D.panel({ label: 'MEASURED', value: '160 KM', sub: 'FROM THE VOLCANO', color: DC.red }); dg.at.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.kraG = D.tag('KRAKATOA', DC.amber); dg.kraGL = D.leader(DC.amber); dg.rod = D.tag('RODRIGUES ISLAND', DC.red); dg.rodL = D.leader(DC.red);
  dg.heard = D.panel({ label: 'HEARD', value: '4,800 KM', sub: '"LIKE DISTANT GUNS"', color: DC.red }); dg.heard.d.querySelector('.dg-val').style.fontSize = '100px';
  dg.usa = D.tag('4,800 KM ≈ COAST TO COAST', DC.amber);
  dg.laps = D.panel({ label: 'PRESSURE WAVE', value: 'LAP 0', sub: 'DAY 0', color: DC.cyan, dots: 7 }); dg.laps.d.querySelector('.dg-val').style.fontSize = '110px';
  dg.but = D.panel({ label: '', value: 'BUT…', color: DC.red }); dg.but.d.querySelector('.dg-val').style.fontSize = '140px';
  dg.you = D.tag('YOU · 300 M FROM THE CRATER', DC.red); dg.youL = D.leader(DC.red);
  dg.loud = D.panel({ label: 'LOUDNESS', value: '150 dB', color: DC.amber, bar: true }); dg.loud.d.querySelector('.dg-val').style.fontSize = '110px';
  dg.vac = D.tag('0 ATM · VACUUM', DC.red); dg.vacL = D.leader(DC.red); dg.atm = D.tag('NORMAL AIR', DC.cyan);
  dg.cnt2 = D.panel({ label: 'SOUND ARRIVES IN', value: '3:07', color: DC.cyan, bar: true }); dg.cnt2.d.querySelector('.dg-val').style.fontSize = '130px';
}
function updateDiagrams(t) {
  const cam = ctx.camera; cam.updateMatrixWorld(); const fd = (a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t)); const TOP = 300;
  const kp = toPx(cam, CRATER.clone().add(V3(0, 30, 0)));
  dg.date.place(540, TOP - 40, fd(4.5, 8.0)); { const k = fd(5.4, 8.0); dg.kraL.draw(kp, [760, kp[1] - 230], k, t); dg.kra.place(760, kp[1] - 230, k); }
  { const k = fd(10.5, 13.0); dg.count.place(540, TOP - 30, k); const rem = 187 * (1 - sm(10.5, 12.95, t)); dg.count.set(`${Math.floor(rem / 60)}:${String(Math.floor(rem % 60)).padStart(2, '0')}`); dg.count.bar(1 - rem / 187); }
  dg.quote.place(540, TOP + 20, fd(15.1, 18.0));
  bp.cols.forEach((c, i) => { const k = fd(c.t0 + 0.5, 23.0); const p = toPx(cam, V3(BX + c.x, c.h * sm(c.t0, c.t0 + 0.7, t) + 2.2 + (i === 3 ? 1.2 : 0), 0)); dg.db[i].place(p[0], p[1] - 40, k); const n = dg.db[i].d.querySelector('.n'); if (n) n.textContent = Math.round(c.db * sm(c.t0, c.t0 + 0.7, t)); });
  { const a = toPx(cam, V3(BX - 7.4, 12.6, 1.6)), b = toPx(cam, V3(BX - 7.4, 15.6, 1.6)); dg.pain.place(a[0], a[1], fd(19.5, 23.0), 'l'); dg.ear.place(b[0], b[1], fd(20.4, 23.0), 'l'); }
  dg.at.place(540, 1180, fd(21.4, 23.0));
  if (t > 22.8 && t < 33.2) { globe.g.updateMatrixWorld(true); const k1 = globe.kra.userData.ball.getWorldPosition(V1).clone(), r1 = globe.rod.userData.ball.getWorldPosition(V2).clone(); const a = toPx(cam, k1), b = toPx(cam, r1);
    const kk = fd(23.2, 26.0); dg.kraGL.draw(a, [a[0] + 160, a[1] - 260], kk, t); dg.kraG.place(a[0] + 160, a[1] - 260, kk); const rk = fd(24.8, 26.0); dg.rodL.draw(b, [b[0] - 120, b[1] + 260], rk, t); dg.rod.place(b[0] - 120, b[1] + 260, rk);
    const m = globe.arcEnds[2].clone().applyMatrix4(globe.g.matrixWorld); const mp = toPx(cam, m); dg.usa.place(mp[0], mp[1] - 120, fd(27.0, 28.2)); }
  else { dg.kraGL.draw([0, 0], [0, 0], 0); dg.rodL.draw([0, 0], [0, 0], 0); dg.kraG.place(0, 0, 0); dg.rod.place(0, 0, 0); dg.usa.place(0, 0, 0); }
  dg.heard.place(540, TOP - 40, fd(24.9, 28.0));
  { const k = fd(28.6, 33.0); dg.laps.place(540, TOP - 40, k); dg.laps.set(`LAP ${globe.laps ?? 0}`); dg.laps.dots(globe.laps ?? 0); dg.laps.d.querySelector('.dg-sub').textContent = `DAY ${Math.min(5, Math.floor(sm(28.2, 32.6, t) * 5 + 0.0001))}`; }
  { const k = fd(33.05, 34.35, 0.12); dg.but.place(540 + (k > 0 ? Math.sin(t * 60) * 10 * (1 - sm(33.1, 33.6, t)) : 0), 760, k); }
  { const k = fd(34.5, 36.0); const hp = heroI.head.getWorldPosition(V1).clone(); const a = toPx(cam, hp); dg.youL.draw([a[0], a[1] - 60], [a[0] + 60, a[1] - 380], k, t); dg.you.place(a[0] + 60, a[1] - 380, k); }
  { const k = fd(36.3, 41.0); dg.loud.place(540, TOP - 40, k); const A = waveAmp(t); const db = 150 + (A - 1.2) / 3.8 * 44; dg.loud.set(t > 39.1 ? 'SHOCK WAVE' : `${Math.round(db)} dB`); dg.loud.d.querySelector('.dg-val').style.fontSize = t > 39.1 ? '84px' : '110px'; dg.loud.bar(Math.min(1, (db - 100) / 94)); dg.loud.d.style.setProperty('--c', db > 193 ? DC.red : DC.amber);
    const v = toPx(cam, V3(BX + 60 - 8, 1.0, 0)); const kv = fd(37.4, 41.0); dg.vacL.draw(v, [v[0] + 40, v[1] + 120], kv, t); dg.vac.place(v[0] + 40, v[1] + 120, kv); const at = toPx(cam, V3(BX + 60 - 13, 6.6, 0)); dg.atm.place(at[0], at[1] - 50, fd(36.5, 38.8), 'l'); }
  { const k = fd(52.7, 55.0, 0.2); dg.cnt2.place(540, TOP - 30, k); const rem = Math.max(0, 187 - (t - 52.7) * 1); dg.cnt2.set(`${Math.floor(rem / 60)}:${String(Math.floor(rem % 60)).padStart(2, '0')}`); dg.cnt2.bar(0.02); }
}

// ---------- update / camera / render ----------
function showSet(s) { const { scene } = ctx; for (const [k, g] of Object.entries(sets)) g.visible = k === s; scene.background = s === 'B' ? bp.bg : s === 'G' ? bp.space ?? (bp.space = skyGradient(THREE, '#02030c', '#070d24', '#0d1a3c')) : null; scene.fog.near = s === 'O' ? 300 : 1e5; scene.fog.far = s === 'O' ? 2200 : 2e5; }
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1]; const on = !!prev && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1, i }; }
const nz = (t, s) => Math.sin(t * 0.53 + s) * 0.5 + Math.sin(t * 1.37 + s * 2.1) * 0.3 + Math.sin(t * 3.1 + s * 3.7) * 0.14 + Math.sin(t * 7.3 + s * 1.3) * 0.06;
const PUNCH = [[1.55, 1.5], [2.55, 4.0], [8.6, 1.5], [T_HIT, 3.5], [24.8, 1.2], [33.05, 2.0], [39.1, 2.0], [42.0, 2.0], [T_FLING, 3.0], [T_SPLASH, 1.5], [52.4, 1.5]];
const SHAKE = [[2.55, 1.0, 1.6], [T_HIT, 0.7, 1.8], [T_FLING, 0.6, 1.4], [42.0, 0.25, 1.2], [40.35, 0.3, 0.6]];
function setCam(cam, s, t) {
  if (s.cam === 'fling') { // follow the hero across the frame once he is thrown
    const hp = heroIslePos(Math.min(t, 46.9)).p; const k = sm(T_FLING, T_FLING + 0.5, t); const look = V1.set(lerp(BP.x, hp.x, k), lerp(fx.beachY + 6.5, hp.y + 1, k), lerp(BP.z, hp.z, k)); const lk = bpos(2, 0, 6.5); look.lerp(lk, 1 - k);
    cam.position.copy(bpos(lerp(7, 20, sm(42.6, 45.5, t)), 15, lerp(1.6, 2.4, sm(42.6, 45, t)))); cam.lookAt(look); }
  const a = s.set === 'O' ? 0.05 : 0.035; cam.position.x += nz(t, 0) * a; cam.position.y += nz(t, 4) * a * 0.6; cam.position.z += nz(t, 9) * a * 0.5; cam.updateMatrixWorld();
  const r = a * 0.35; cam.rotateY(nz(t, 13) * r * 0.25); cam.rotateX(nz(t, 17) * r * 0.2); cam.rotateZ(nz(t, 21) * r * 0.5);
  for (const [t0, m, d] of SHAKE) if (t > t0 && t < t0 + d) { const e = m * Math.exp(-(t - t0) * 3.5); cam.rotateZ(Math.sin(t * 61) * 0.02 * e); cam.rotateX(Math.cos(t * 47) * 0.015 * e); cam.position.y += Math.sin(t * 83) * 0.25 * e; }
  const punch = PUNCH.reduce((acc, [t0, m]) => acc + (t > t0 && t < t0 + 0.5 ? m * Math.exp(-(t - t0) * 9) * Math.sin(Math.min(1, (t - t0) * 30) * Math.PI / 2) : 0), 0);
  cam.fov = cam.fov * (1 + 0.012 * Math.sin(t * 0.37)) - punch; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
function updateSet(set, t) {
  if (set === 'O') { fx.u.uTime.value = t; fx.sea.uniforms.uT.value = t; sky.update(t); updateShip(t); updateEruption(t); updateCast(t); bendPalms(t);
    const beach = t >= 33 && t < 51; const ctr = beach ? BP : V3(0, 0, 0); sun.position.copy(ctr).addScaledVector(SUNDIR, 200); sun.target.position.copy(ctr); sun.target.updateMatrixWorld(); }
  if (set === 'G') updateGlobe(t); if (set === 'B') updateBlueprint(t); }
export function update(t) {
  const tr = trans(t); const { camera } = ctx; setCam(camera, tr.cur, t);
  updateSet(tr.cur.set, t); if (tr.on && tr.prev.set !== tr.cur.set) updateSet(tr.prev.set, t);
  showSet(tr.cur.set); updateOverlays(t); updateDiagrams(t);
}
function postFx(t, s) {
  const o = { shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.12, threshold: 0.9, vig: 0.26, sat: 1.08 };
  const hit = (t0, d, amp, ca) => { if (t > t0 && t < t0 + d) { const u = (t - t0) / d; o.shock = [0.5, 0.5, u * 1.1, amp * (1 - u)]; o.ca = Math.max(o.ca, ca * (1 - u)); } };
  if (s === 'O') { hit(2.55, 1.0, 0.05, 0.025); hit(T_HIT, 0.9, 0.04, 0.02); hit(T_FLING, 0.8, 0.04, 0.018); hit(42.0, 0.6, 0.02, 0.008);
    if (t > 2.55 && t < 4.2) { o.sat = 0.75; o.vig = 0.5; o.ca = Math.max(o.ca, 0.004); }
    const b = boom(t); if (b && b.age < 0.5) { o.bloom = 0.35; o.threshold = 0.7; } }
  else if (s === 'B') { o.bloom = 0.32; o.threshold = 0.78; o.vig = 0.4; o.sat = 1.0; hit(39.1, 0.7, 0.03, 0.01); }
  else { o.bloom = 0.25; o.threshold = 0.8; o.vig = 0.35; }
  return o; }
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = ''; const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  if (tr.on) { const tp = tr.prev.end - 1e-3; shotCamera(camB, [tr.prev], tp); camB.far = 3000; camB.updateProjectionMatrix(); setCam(camB, tr.prev, tp); camB.updateMatrixWorld();
    drawB = () => { updateSet(tr.prev.set, tp); showSet(tr.prev.set); renderer.render(scene, camB); updateSet(tr.cur.set, t); }; }
  const o = postFx(t, tr.cur.set); fx.grade.uniforms.uT.value = Math.floor(t * 30) / 30; fx.grade.uniforms.warm.value = 0;
  post.frame({ drawA: () => { showSet(tr.cur.set); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...o });
}
