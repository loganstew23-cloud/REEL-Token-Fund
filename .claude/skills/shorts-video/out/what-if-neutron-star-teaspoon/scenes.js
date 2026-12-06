// What If a Teaspoon of Neutron Star Hit Your Backyard? — Stick Man toon preset (L7)
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { buildMeadow, meadowHeight } from '/engine/kit/toonworld.js';
import { toon, outline, skyGradient } from '/engine/kit/toon.js';
import { buildEarthCutaway, updateEarth } from '/engine/kit/toonsets.js';
import { spaceWorld, spaceBgTex } from '/engine/kit/space.js';
import { shotCamera } from '/engine/camera.js';
import { makePost, screenOf } from '/engine/kit/post.js';
import { makeDiagram, toPx, fmt, C as DC } from '/engine/kit/diagram.js';

export const duration = 54.07;
export const vo = [];
const RED = '#ff2e3f';
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };

// sets: M meadow (0), T teaspoon (600), N neutron star (300), F Earth cut-away (-300)
const T = 600, N = 300, F = -300;
const gy = (x, z) => meadowHeight(x, z);
const MB = [1.0, 0.3];                    // where the marble lands in the yard
const SC = [14, -6];                      // balance scale spot
const P = (x, y, z, lx, ly, lz = 0) => ({ pos: [x, y, z], look: [lx ?? x, ly ?? y, lz] });
const g0 = gy(0, 0), gm = gy(...MB), gs = gy(...SC);
export const shots = [
  { set: 'T', start: 0, end: 4.4, move: 'push', fov: 40, from: P(T + 0.25, 0.55, 3.4, T, 0.12), to: P(T + 0.12, 0.36, 1.7, T, 0.12) },
  { set: 'N', start: 4.4, end: 5.0, move: 'swoosh', from: P(N - 12, 6, 14, N, 1), to: P(N, 1.5, 17, N, 1) },
  { set: 'N', start: 5.0, end: 7.8, move: 'push', from: P(N, 1.5, 17, N, 1), to: P(N, 1.2, 13, N, 1) },
  { set: 'N', start: 7.8, end: 11.1, move: 'push', from: P(N + 4, 0.5, 17, N, -1.5), to: P(N + 3, 0, 14, N, -1.8) },
  { set: 'M', start: 11.1, end: 11.7, move: 'swoosh', from: P(SC[0] + 8, gs + 5, SC[1] + 6, SC[0], gs + 1), to: P(SC[0] + 0.5, gs + 1.7, SC[1] + 9.0, SC[0], gs + 0.95, SC[1]) },
  { set: 'M', start: 11.7, end: 17.1, move: 'push', from: P(SC[0] + 0.5, gs + 1.7, SC[1] + 9.0, SC[0], gs + 0.95, SC[1]), to: P(SC[0] + 0.4, gs + 1.5, SC[1] + 7.4, SC[0], gs + 0.9, SC[1]) },
  { set: 'M', start: 17.1, end: 17.7, move: 'swoosh', from: P(5, g0 + 4, 5, 0, g0 + 1), to: P(0.9, g0 + 0.5, 3.8, 0.4, g0 + 1.7) },
  { set: 'M', start: 17.7, end: 20.7, move: 'static', from: P(0.9, g0 + 0.5, 3.8, 0.4, g0 + 1.7) },
  { set: 'M', start: 20.7, end: 21.9, move: 'shake', amount: 0.12, from: P(0.9, g0 + 1.1, 4.8, 0.6, g0 + 1.1) },
  { set: 'M', start: 21.9, end: 24.2, move: 'push', fov: 40, from: P(MB[0] + 0.3, gm + 1.7, MB[1] + 0.9, MB[0], gm, MB[1]), to: P(MB[0] + 0.15, gm + 1.05, MB[1] + 0.5, MB[0], gm - 0.02, MB[1]) },
  { set: 'F', start: 24.2, end: 24.7, move: 'swoosh', from: P(F + 14, 10, 26, F, 0), to: P(F, 0.4, 33, F, 0) },
  { set: 'F', start: 24.7, end: 28.9, move: 'static', from: P(F, 0.4, 33, F, 0) },
  { set: 'M', start: 28.9, end: 33.3, move: 'dolly', fov: 38, from: P(0.6, g0 + 1.1, 5.2, 0.55, g0 + 0.75, 0.15), to: P(0.6, g0 + 1.0, 3.4, 0.55, g0 + 0.75, 0.15) },
  { set: 'T', start: 33.3, end: 33.6, move: 'whip', fov: 40, from: P(T - 3, 0.6, 2, T - 1.5, 0.3), to: P(T + 0.1, 0.3, 1.15, T, 0.12) },
  { set: 'T', start: 33.6, end: 35.4, move: 'static', fov: 40, from: P(T + 0.1, 0.3, 1.15, T, 0.12) },
  { set: 'T', start: 35.4, end: 38.8, move: 'push', fov: 40, from: P(T + 0.1, 0.3, 1.15, T, 0.12), to: P(T + 0.25, 0.6, 2.6, T, 0.2) },
  { set: 'M', start: 38.8, end: 41.3, move: 'shake', amount: 0.25, fov: 55, from: P(-2, g0 + 2.6, 10, MB[0], g0 + 1.4) },
  { set: 'F', start: 41.3, end: 41.9, move: 'swoosh', from: P(F - 20, 8, -14, F, 0), to: P(F + 4, 3, -30, F, 0) },
  { set: 'F', start: 41.9, end: 46.1, move: 'push', from: P(F + 4, 3, -30, F, 0), to: P(F + 3, 2, -25, F, 0) },
  { set: 'M', start: 46.1, end: 46.7, move: 'swoosh', from: P(-5, g0 + 4, 5, 0, g0 + 1), to: P(0.5, g0 + 1.45, 4.6, 0, g0 + 1.15) },
  { set: 'M', start: 46.7, end: 50.7, move: 'push', from: P(0.5, g0 + 1.45, 4.6, 0, g0 + 1.15), to: P(0.35, g0 + 1.35, 3.6, 0, g0 + 1.15) },
  { set: 'T', start: 50.7, end: 54.07, move: 'push', fov: 40, from: P(T + 0.3, 0.6, 3.0, T, 0.12), to: P(T + 0.15, 0.4, 1.8, T, 0.12) },
];
const setAt = (t) => (shots.find((s) => t >= s.start && t < s.end) ?? shots[shots.length - 1]).set;

// ---------- props ----------
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); }
const BLUEGLOW = () => glowTex([[0, 'rgba(255,255,255,1)'], [0.18, 'rgba(190,230,255,0.9)'], [0.45, 'rgba(90,160,255,0.3)'], [1, 'rgba(60,80,255,0)']]);
function makeMarble(r = 0.07) { // tiny white-blue ball, glow, lensing rings, sparkles
  const g = new THREE.Group();
  const core = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 24), new THREE.MeshBasicMaterial({ color: '#eef8ff' })); g.add(core);
  const shade = new THREE.Mesh(new THREE.SphereGeometry(r * 1.02, 32, 24), toon(THREE, '#9fd4ff', { transparent: true, opacity: 0.35 })); g.add(shade);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: BLUEGLOW(), transparent: true, opacity: 0.6, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); glow.scale.setScalar(r * 6); g.add(glow);
  const rings = [1.8, 2.6, 3.6].map((k, i) => { const m = new THREE.Mesh(new THREE.RingGeometry(r * k, r * (k + 0.06), 64), new THREE.MeshBasicMaterial({ color: '#cfe8ff', transparent: true, opacity: 0.35 - i * 0.08, depthWrite: false, side: THREE.DoubleSide, fog: false })); g.add(m); return m; });
  const N = 40, sp = new Float32Array(N * 3); const pts = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(sp, 3)), new THREE.PointsMaterial({ color: '#ffffff', size: r * 0.5, transparent: true, depthWrite: false, fog: false })); g.add(pts);
  return { g, core, glow, rings, update(t, cam, swell = 0) {
    for (const [i, m] of rings.entries()) { m.quaternion.copy(cam.quaternion); m.scale.setScalar(1 + 0.08 * Math.sin(t * 3 + i)); }
    for (let i = 0; i < N; i++) { const a = H(i, 1) * 6.283 + t * (2 + H(i, 2) * 3), b = (H(i, 3) - 0.5) * 2.5, rr = r * (1.6 + H(i, 4) * 2.2 + swell * 6); sp.set([Math.cos(a) * rr * Math.cos(b), Math.sin(b) * rr, Math.sin(a) * rr * Math.cos(b)], i * 3); }
    pts.geometry.attributes.position.needsUpdate = true; glow.scale.setScalar(r * (6 + Math.sin(t * 7) * 0.4 + swell * 18));
  } };
}
function makeSpoon() {
  const g = new THREE.Group(); const silver = toon(THREE, '#c6d3ea', { emissive: '#4a5a7a', emissiveIntensity: 0.3 });
  const pts = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI / 2; pts.push(new THREE.Vector2(Math.sin(a) * 0.32, -Math.cos(a) * 0.09 + 0.09)); }
  const bowl = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), new THREE.MeshToonMaterial({ color: '#c6d3ea', emissive: '#4a5a7a', emissiveIntensity: 0.3, side: THREE.DoubleSide, gradientMap: silver.gradientMap })); bowl.scale.set(1, 1, 1.45); outline(THREE, bowl, 0.012); g.add(bowl);
  const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0.08, -0.44), new THREE.Vector3(0, 0.14, -0.75), new THREE.Vector3(0, 0.2, -1.2), new THREE.Vector3(0, 0.26, -1.65)]);
  const handle = new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.045, 12), silver); handle.scale.x = 1.8; outline(THREE, handle, 0.012); g.add(handle);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 12), silver); tip.position.set(0, 0.27, -1.68); tip.scale.set(1.3, 0.5, 1.4); outline(THREE, tip, 0.012); g.add(tip);
  const shine = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.012, 6, 32, 1.4), new THREE.MeshBasicMaterial({ color: '#ffffff' })); shine.rotation.set(-Math.PI / 2, 0, 2.2); shine.position.y = 0.06; g.add(shine);
  return g;
}

let ctx, sets = {}, meadow, skyBg, fireBg, spaceBg, man, crowd = [], marbles = {}, spoonA, ns = {}, scaleRig = {}, earth = {}, fx = {}, hud, post, camB, D, dg = {};

export async function setup(c) {
  ctx = c; const { scene, renderer } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  meadow = buildMeadow(THREE, scene, {}); sets.M = meadow.group; skyBg = scene.background;
  fireBg = skyGradient(THREE, '#ff3a1a', '#ff9a3a', '#fff2b0'); spaceBg = spaceBgTex(THREE);
  for (const [k, x] of [['T', T], ['N', N], ['F', F]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  // T: teaspoon floating in space with the marble
  spaceWorld(THREE, sets.T);
  spoonA = makeSpoon(); spoonA.rotation.set(0.25, 0.5, 0.05); sets.T.add(spoonA);
  marbles.T = makeMarble(0.07); marbles.T.g.position.set(0, 0.12, 0); sets.T.add(marbles.T.g);
  buildBlast();
  // N: dying star -> neutron star over a city for scale
  buildNeutron();
  // F: Earth cut-away (kit) + full star sphere for the back view + burning shell
  Object.assign(earth, buildEarthCutaway(THREE, sets.F)); spaceWorld(THREE, sets.F);
  marbles.F = makeMarble(0.18); sets.F.add(marbles.F.g);
  earth.trail = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1, 10), new THREE.MeshBasicMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.7, depthTest: false })); earth.trail.renderOrder = 59; sets.F.add(earth.trail);
  earth.burnU = { uT: { value: 0 }, uK: { value: 0 } };
  earth.burn = new THREE.Mesh(new THREE.SphereGeometry(8.08, 128, 96), new THREE.ShaderMaterial({ uniforms: earth.burnU, transparent: true, depthWrite: false,
    vertexShader: `varying vec3 vP, vN, vV; void main(){ vP = position; vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uT, uK; varying vec3 vP, vN, vV;
      vec3 h3(vec3 p){ p = vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6))); return fract(sin(p) * 43758.5453); }
      vec2 worley(vec3 p){ vec3 i = floor(p), f = fract(p); float d1 = 8., d2 = 8.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { vec3 g = vec3(x, y, z); float d = length(g + h3(i + g) - f); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; } return vec2(d1, d2); }
      void main(){ vec3 n = normalize(vP); vec3 p = n * 3.4; vec2 w = worley(p); float e1 = 1. - smoothstep(0.02, 0.11, w.y - w.x); vec2 w2 = worley(p * 2.8 + 5.); float e2 = 1. - smoothstep(0.02, 0.07, w2.y - w2.x);
        float e = max(e1, e2 * 0.65); float fl = 0.85 + 0.15 * sin(uT * 5. + p.x * 3. + p.y * 2.);
        vec3 lava = mix(vec3(1., 0.32, 0.04), vec3(1., 0.92, 0.55), e * e) * fl * 1.35; vec3 c = mix(vec3(0.17, 0.05, 0.03), lava, e);
        float ang = acos(clamp(dot(n, normalize(vec3(0.13, 0.1, -1.))), -1., 1.)) / 3.14159; float R = uK * 1.15;
        float a = 1. - smoothstep(R - 0.08, R, ang); c += vec3(1., 0.75, 0.35) * exp(-pow((ang - R + 0.04) / 0.025, 2.)) * step(0.01, uK) * 1.5;
        float rim = pow(1. - max(dot(vN, vV), 0.), 2.); c += vec3(1., 0.45, 0.1) * rim * 0.7;
        gl_FragColor = vec4(c, a * 0.96); }` })); sets.F.add(earth.burn);
  earth.fire = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,200,90,0)'], [0.55, 'rgba(255,140,40,0)'], [0.62, 'rgba(255,120,40,0.9)'], [1, 'rgba(255,40,0,0)']]), transparent: true, depthWrite: false, opacity: 0 })); earth.fire.scale.setScalar(27); sets.F.add(earth.fire);
  // M: hero, marble in the yard, balance scale with the crowd
  man = makeStickMan(THREE); sets.M.add(man.g);
  marbles.M = makeMarble(0.08); sets.M.add(marbles.M.g);
  buildYard(); buildScale(); buildBackyard(); buildHud(); buildDiagrams();
  for (const [k, m] of Object.entries(marbles)) m.set = k === 'S' ? 'M' : k;
  post = makePost(THREE, renderer, { bloom: 0.5 }); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 500);
}

function buildNeutron() {
  const G = sets.N; spaceWorld(THREE, G);
  ns.dying = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), toon(THREE, '#ff7a2a', { emissive: '#ff3a0a', emissiveIntensity: 0.6 })); outline(THREE, ns.dying, 0.03); ns.dying.position.y = 1; G.add(ns.dying);
  ns.dglow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,200,120,0.9)'], [0.5, 'rgba(255,90,30,0.35)'], [1, 'rgba(255,40,0,0)']]), transparent: true, depthWrite: false, fog: false })); ns.dying.add(ns.dglow); ns.dglow.scale.setScalar(3.2);
  const star = new THREE.Group(); star.position.y = 1; G.add(star); ns.star = star;
  const nc = document.createElement('canvas'); nc.width = 512; nc.height = 256; const nx = nc.getContext('2d'); nx.fillStyle = '#a9d6ff'; nx.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 120; i++) { nx.fillStyle = ['#ffffff', '#7fbfff', '#dff1ff'][i % 3]; nx.beginPath(); nx.ellipse(H(i, 1) * 512, H(i, 2) * 256, 6 + H(i, 3) * 26, 4 + H(i, 4) * 12, H(i, 5) * 3, 0, 7); nx.fill(); }
  const ntex = new THREE.CanvasTexture(nc); ntex.colorSpace = THREE.SRGBColorSpace;
  ns.ballU = { uT: { value: 0 }, uAxis: { value: new THREE.Vector3(0, 1, 0) } };
  ns.ball = new THREE.Mesh(new THREE.SphereGeometry(1.6, 96, 64), new THREE.ShaderMaterial({ uniforms: ns.ballU,
    vertexShader: `varying vec3 vP, vN, vV; void main(){ vP = position; vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uT; uniform vec3 uAxis; varying vec3 vP, vN, vV;
      float h(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
      float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + 1.), f.x), f.y), f.z); }
      void main(){ vec3 n = normalize(vP); vec3 q = n * 2.6 + vec3(uT * 0.25, -uT * 0.15, uT * 0.2); float f = n3(q) * 0.55 + n3(q * 2.3 + 7.) * 0.3 + n3(q * 5.1 - 3.) * 0.15;
        float b = floor(f * 4.) / 4.; vec3 c = mix(vec3(0.36, 0.62, 1.), vec3(0.82, 0.93, 1.), b); c = mix(c, vec3(1.), smoothstep(0.62, 0.8, f));
        float pole = smoothstep(0.82, 0.97, abs(dot(n, normalize(uAxis)))); c = mix(c, vec3(1.), pole) + vec3(0.6, 0.85, 1.) * pole * 0.6;
        float rim = pow(1. - max(dot(vN, vV), 0.), 2.2); c += vec3(0.45, 0.75, 1.) * rim * 1.3; gl_FragColor = vec4(c, 1.); }` }));
  outline(THREE, ns.ball, 0.04); star.add(ns.ball);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: BLUEGLOW(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); glow.scale.setScalar(6.5); glow.material.opacity = 0.75; star.add(glow); ns.glow = glow;
  // pulsar beams + magnetic field loops on a tilted axis
  const axis = new THREE.Group(); axis.rotation.z = 0.45; star.add(axis); ns.axis = axis;
  const bc = document.createElement('canvas'); bc.width = 64; bc.height = 256; const bx = bc.getContext('2d'); const bg = bx.createLinearGradient(0, 256, 0, 0); bg.addColorStop(0, 'rgba(220,240,255,0.95)'); bg.addColorStop(1, 'rgba(120,170,255,0)'); bx.fillStyle = bg; bx.fillRect(0, 0, 64, 256);
  const btex = new THREE.CanvasTexture(bc);
  for (const s of [1, -1]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 0.1, 14, 32, 1, true), new THREE.MeshBasicMaterial({ map: btex, transparent: true, opacity: 0.45, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false })); b.position.y = s * 8.4; if (s < 0) b.rotation.x = Math.PI; axis.add(b); }
  ns.curves = []; const flm = new THREE.MeshBasicMaterial({ color: '#8fd4ff', transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  for (const L of [2.5, 3.6, 5.2]) for (let k = 0; k < 8; k++) { const ph = k / 8 * 6.283 + L; const th0 = Math.asin(Math.sqrt(1.62 / L)); const pts = [];
    for (let j = 0; j <= 48; j++) { const th = th0 + (Math.PI - 2 * th0) * j / 48, rr = L * Math.sin(th) ** 2; pts.push(new THREE.Vector3(rr * Math.sin(th) * Math.cos(ph), rr * Math.cos(th), rr * Math.sin(th) * Math.sin(ph))); }
    const cv = new THREE.CatmullRomCurve3(pts); ns.curves.push(cv); axis.add(new THREE.Mesh(new THREE.TubeGeometry(cv, 64, L > 5 ? 0.012 : 0.018, 6), flm)); }
  ns.sparks = []; const sparkMap = BLUEGLOW(); for (let i = 0; i < 48; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: sparkMap, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); sp.scale.setScalar(0.22); sp.material.opacity = 0.7; sp.userData = { c: ns.curves[i % ns.curves.length], o: H(i, 77), v: 0.25 + H(i, 78) * 0.3 }; axis.add(sp); ns.sparks.push(sp); }
  for (const s2 of [1, -1]) { const cap = new THREE.Sprite(new THREE.SpriteMaterial({ map: BLUEGLOW(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); cap.position.y = s2 * 1.62; cap.scale.setScalar(1.2); cap.material.opacity = 0.6; axis.add(cap); }
  // city for scale under the star
  const city = new THREE.Group(); city.position.y = -2.6; G.add(city); ns.city = city;
  const disk = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.3, 0.35, 64), toon(THREE, '#6c7a5a')); outline(THREE, disk, 0.03); city.add(disk);
  const wc = document.createElement('canvas'); wc.width = 32; wc.height = 64; const wx = wc.getContext('2d'); wx.fillStyle = '#5a6a8a'; wx.fillRect(0, 0, 32, 64); wx.fillStyle = '#ffe27a'; for (let y = 4; y < 60; y += 8) for (let x = 4; x < 30; x += 9) if (H(x, y) > 0.35) wx.fillRect(x, y, 5, 4);
  const wt = new THREE.CanvasTexture(wc); wt.colorSpace = THREE.SRGBColorSpace; wt.wrapS = wt.wrapT = THREE.RepeatWrapping;
  for (let i = 0; i < 70; i++) { const a = H(i, 11) * 6.283, r = Math.sqrt(H(i, 12)) * 1.8, h = 0.15 + H(i, 13) ** 2 * 1.2 * (1 - r / 2.2) + 0.1; const tx = wt.clone(); tx.repeat.set(1, h * 3); tx.needsUpdate = true;
    const b = new THREE.Mesh(new THREE.BoxGeometry(0.16 + H(i, 14) * 0.12, h, 0.16 + H(i, 15) * 0.12), toon(THREE, ['#ffffff', '#e6e9ff', '#ffe9d6'][i % 3], { map: tx })); b.position.set(Math.cos(a) * r, 0.18 + h / 2, Math.sin(a) * r); outline(THREE, b, 0.012); city.add(b); }
  ns.flash = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(255,240,200,0.8)'], [1, 'rgba(255,200,120,0)']]), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); ns.flash.position.y = 1; G.add(ns.flash);
}
function buildYard() {
  const G = sets.M;
  fx.hole = new THREE.Group(); fx.hole.position.set(MB[0], gm + 0.012, MB[1]); G.add(fx.hole);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.05, 24), new THREE.MeshBasicMaterial({ color: '#050505' })); hole.rotation.x = -Math.PI / 2; fx.hole.add(hole);
  const rim = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.075, 24), new THREE.MeshBasicMaterial({ color: '#7fc4ff', transparent: true, opacity: 0.8 })); rim.rotation.x = -Math.PI / 2; rim.position.y = 0.002; fx.hole.add(rim);
  for (let i = 0; i < 9; i++) { const cr = new THREE.Mesh(new THREE.PlaneGeometry(0.012, 0.12 + H(i, 3) * 0.12), new THREE.MeshBasicMaterial({ color: '#3a2a1a' })); const a = i / 9 * 6.283 + H(i, 4); cr.rotation.set(-Math.PI / 2, 0, a); cr.position.set(Math.cos(a + Math.PI / 2) * 0.12, 0.001, -Math.sin(a + Math.PI / 2) * 0.12); fx.hole.add(cr); }
  fx.dust = []; for (let i = 0; i < 14; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 8), toon(THREE, '#c9a77a', { transparent: true })); G.add(d); fx.dust.push(d); }
  fx.trail = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.01, 1, 10), new THREE.MeshBasicMaterial({ color: '#cfe8ff', transparent: true, opacity: 0.85, fog: false })); G.add(fx.trail);
  // loose stuff that slides toward the marble
  fx.bits = []; for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(i % 3 ? new THREE.DodecahedronGeometry(0.045) : new THREE.SphereGeometry(0.05, 12, 8), toon(THREE, i % 3 ? '#8d8d8d' : '#e8342a')); outline(THREE, m, 0.06); const a = H(i, 20) * 6.283, r = 0.5 + H(i, 21) * 0.8; m.userData = { x: MB[0] + Math.cos(a) * r, z: MB[1] + Math.sin(a) * r }; G.add(m); fx.bits.push(m); }
  // blast: fireball + shockwave ring + flash overlay
  fx.fire = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), toon(THREE, '#ffcf4a', { emissive: '#ff6a1a', emissiveIntensity: 0.7, transparent: true })); outline(THREE, fx.fire, 0.02); fx.fire.position.set(MB[0], gm, MB[1]); G.add(fx.fire);
  fx.puffs = []; for (let i = 0; i < 16; i++) { const pf = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), toon(THREE, ['#ff5a1a', '#ff8a2a', '#ffd04a', '#ffb02a'][i % 4], { emissive: '#ff4a10', emissiveIntensity: 0.4 })); outline(THREE, pf, 0.03); const a = H(i, 80) * 6.283, el = 0.15 + H(i, 81) * 1.2; pf.userData = { d: new THREE.Vector3(Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el)), s: 0.35 + H(i, 82) * 0.35 }; sets.M.add(pf); fx.puffs.push(pf); }
  fx.debris = []; for (let i = 0; i < 34; i++) { const d = new THREE.Mesh(new THREE.DodecahedronGeometry(0.07 + H(i, 90) * 0.12), toon(THREE, ['#6b4a2a', '#4f8a2a', '#8a6a4a', '#3a3a3a'][i % 4], { flatShading: true })); outline(THREE, d, 0.05); const a = H(i, 91) * 6.283, el = 0.3 + H(i, 92) * 1.0, sp = 4 + H(i, 93) * 6; d.userData = { v: new THREE.Vector3(Math.cos(a) * Math.cos(el) * sp, Math.sin(el) * sp, Math.sin(a) * Math.cos(el) * sp) }; sets.M.add(d); fx.debris.push(d); }
  fx.dustRing = new THREE.Mesh(new THREE.TorusGeometry(1, 0.35, 12, 64), toon(THREE, '#c9a070', { transparent: true })); fx.dustRing.rotation.x = -Math.PI / 2; fx.dustRing.position.set(MB[0], gm + 0.2, MB[1]); outline(THREE, fx.dustRing, 0.02); sets.M.add(fx.dustRing);
  fx.wave = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 10, 96), new THREE.MeshBasicMaterial({ color: '#fff3c4', transparent: true })); fx.wave.rotation.x = -Math.PI / 2; fx.wave.position.set(MB[0], gm + 0.1, MB[1]); G.add(fx.wave);
}
function buildBackyard() {
  const G = sets.M;
  const sc = document.createElement('canvas'); sc.width = sc.height = 256; const sx = sc.getContext('2d'); sx.fillStyle = '#f6dba4'; sx.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 21) { sx.fillStyle = '#d6b27a'; sx.fillRect(0, y, 256, 3); sx.fillStyle = '#fff0c8'; sx.fillRect(0, y + 3, 256, 2); }
  const siding = new THREE.CanvasTexture(sc); siding.colorSpace = THREE.SRGBColorSpace; siding.wrapS = siding.wrapT = THREE.RepeatWrapping; siding.repeat.set(2, 2);
  const house = new THREE.Group(); house.position.set(-4.6, gy(-4.6, -6.4), -6.4); house.rotation.y = 0.42; G.add(house);
  const add = (geo, mat, x, y, z, o = 0.02, par = house) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; if (o) outline(THREE, m, o); par.add(m); return m; };
  add(new THREE.BoxGeometry(3.4, 2.2, 2.6), toon(THREE, '#ffffff', { map: siding }), 0, 1.1, 0);
  add(new THREE.BoxGeometry(3.6, 0.18, 2.8), toon(THREE, '#e8e2d6'), 0, 0.09, 0);
  const roofShape = new THREE.Shape([new THREE.Vector2(-2.0, 0), new THREE.Vector2(2.0, 0), new THREE.Vector2(0, 1.45)]); const rg = new THREE.ExtrudeGeometry(roofShape, { depth: 3.0, bevelEnabled: false }); rg.translate(0, 0, -1.5);
  add(rg, toon(THREE, '#d2473b'), 0, 2.2, 0);
  for (let i = 0; i < 7; i++) { const y = 2.3 + i * 0.18; const w = 3.9 * (1 - (y - 2.2) / 1.45); add(new THREE.BoxGeometry(0.02, 0.02, 3.02), toon(THREE, '#a8352c'), -w / 2 + 0.01, y, 0, 0).visible = true; add(new THREE.BoxGeometry(0.02, 0.02, 3.02), toon(THREE, '#a8352c'), w / 2 - 0.01, y, 0, 0); }
  add(new THREE.CylinderGeometry(0.07, 0.07, 3.1, 12), toon(THREE, '#8e2b22'), 0, 3.65, 0).rotation.x = Math.PI / 2;
  add(new THREE.BoxGeometry(0.42, 1.1, 0.42), toon(THREE, '#a0522d'), -1.0, 3.0, -0.45); add(new THREE.BoxGeometry(0.5, 0.1, 0.5), toon(THREE, '#7a3d22'), -1.0, 3.58, -0.45);
  add(new THREE.BoxGeometry(0.66, 1.28, 0.08), toon(THREE, '#7a3f22'), 0.75, 0.74, 1.31); add(new THREE.SphereGeometry(0.045, 12, 8), toon(THREE, '#ffd24a'), 0.97, 0.74, 1.37, 0);
  add(new THREE.BoxGeometry(1.0, 0.14, 0.5), toon(THREE, '#9a9a9a'), 0.75, 0.07, 1.55);
  const win = (x, y, z, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; house.add(g);
    add(new THREE.BoxGeometry(0.86, 0.76, 0.06), toon(THREE, '#ffffff'), 0, 0, 0, 0.015, g); add(new THREE.BoxGeometry(0.7, 0.6, 0.07), toon(THREE, '#8fd3ff', { emissive: '#3a8acc', emissiveIntensity: 0.25 }), 0, 0, 0.01, 0, g);
    add(new THREE.BoxGeometry(0.04, 0.6, 0.08), toon(THREE, '#ffffff'), 0, 0, 0.02, 0, g); add(new THREE.BoxGeometry(0.7, 0.04, 0.08), toon(THREE, '#ffffff'), 0, 0, 0.02, 0, g);
    add(new THREE.BoxGeometry(0.95, 0.07, 0.16), toon(THREE, '#ffffff'), 0, -0.42, 0.05, 0.015, g); add(new THREE.BoxGeometry(0.9, 0.16, 0.2), toon(THREE, '#8a5a3a'), 0, -0.55, 0.1, 0.015, g);
    for (let i = 0; i < 5; i++) add(new THREE.SphereGeometry(0.06, 10, 8), toon(THREE, ['#ff4a8a', '#ffd23a', '#ff7a2a'][i % 3]), -0.32 + i * 0.16, -0.43, 0.14, 0, g); };
  win(-0.8, 1.25, 1.31); win(1.71, 1.25, 0, Math.PI / 2); win(-1.71, 1.25, 0.2, -Math.PI / 2);
  // flower bed
  add(new THREE.BoxGeometry(1.4, 0.16, 0.5), toon(THREE, '#8a5a3a'), -0.9, 0.08, 1.65); add(new THREE.BoxGeometry(1.3, 0.1, 0.42), toon(THREE, '#5a3a22'), -0.9, 0.13, 1.65, 0);
  for (let i = 0; i < 9; i++) { const x = -1.5 + i * 0.15, z = 1.6 + (i % 2) * 0.1; add(new THREE.CylinderGeometry(0.012, 0.012, 0.3, 6), toon(THREE, '#3a8a2a'), x, 0.3, z, 0); add(new THREE.SphereGeometry(0.07, 12, 8), toon(THREE, ['#ff3a6a', '#ffd23a', '#b04aff', '#ff8a2a'][i % 4]), x, 0.47, z, 0.01); }
  // picnic table with a juice glass
  const tb = new THREE.Group(); tb.position.set(2.9, gy(2.9, -2.4), -2.4); tb.rotation.y = 0.35; G.add(tb); const wood = toon(THREE, '#b5793f');
  for (let i = 0; i < 5; i++) add(new THREE.BoxGeometry(1.8, 0.06, 0.15), wood, 0, 0.76, -0.32 + i * 0.16, 0.012, tb);
  for (const z of [-0.68, 0.68]) add(new THREE.BoxGeometry(1.8, 0.06, 0.28), wood, 0, 0.45, z, 0.012, tb);
  for (const x of [-0.7, 0.7]) for (const s2 of [-1, 1]) { const l = add(new THREE.BoxGeometry(0.08, 1.0, 0.1), wood, x, 0.42, s2 * 0.35, 0.012, tb); l.rotation.x = s2 * 0.62; }
  const glass = add(new THREE.CylinderGeometry(0.06, 0.05, 0.16, 16), toon(THREE, '#ff9a2a', { transparent: true, opacity: 0.85 }), 0.3, 0.87, 0.05, 0.008, tb); add(new THREE.CylinderGeometry(0.01, 0.01, 0.22, 6), toon(THREE, RED), 0.33, 0.95, 0.05, 0, tb).rotation.z = 0.3;
  // kettle grill
  const bbq = new THREE.Group(); bbq.position.set(4.3, gy(4.3, -3.6), -3.6); G.add(bbq);
  add(new THREE.SphereGeometry(0.34, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), toon(THREE, '#222228', { side: THREE.DoubleSide }), 0, 0.85, 0, 0.012, bbq);
  add(new THREE.SphereGeometry(0.34, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), toon(THREE, '#2a2a32'), 0, 0.88, 0, 0.012, bbq); add(new THREE.SphereGeometry(0.05, 10, 8), toon(THREE, '#9a9aa8'), 0, 1.24, 0, 0, bbq);
  for (let i = 0; i < 3; i++) { const a = i * 2.094; const l = add(new THREE.CylinderGeometry(0.02, 0.02, 0.8, 8), toon(THREE, '#9a9aa8'), Math.cos(a) * 0.2, 0.42, Math.sin(a) * 0.2, 0.008, bbq); l.rotation.set(Math.sin(a) * 0.25, 0, -Math.cos(a) * 0.25); }
  // birdbath + garden gnome
  const bb = new THREE.Mesh(new THREE.LatheGeometry([[0.12, 0], [0.07, 0.1], [0.05, 0.6], [0.08, 0.65], [0.34, 0.72], [0.36, 0.8], [0.3, 0.78], [0, 0.76]].map(([x, y]) => new THREE.Vector2(x, y)), 32), toon(THREE, '#bfc4cc'));
  bb.position.set(-1.9, gy(-1.9, -3.0), -3.0); outline(THREE, bb, 0.012); bb.castShadow = true; G.add(bb); const water = new THREE.Mesh(new THREE.CircleGeometry(0.3, 24), toon(THREE, '#5ab8ff')); water.rotation.x = -Math.PI / 2; water.position.y = 0.78; bb.add(water);
  const gn = new THREE.Group(); gn.position.set(-2.7, gy(-2.7, -2.2), -2.2); gn.rotation.y = 0.6; G.add(gn);
  add(new THREE.CylinderGeometry(0.12, 0.16, 0.3, 16), toon(THREE, '#3a6aff'), 0, 0.15, 0, 0.012, gn); add(new THREE.SphereGeometry(0.1, 16, 12), toon(THREE, '#ffcfa8'), 0, 0.38, 0, 0.012, gn);
  add(new THREE.ConeGeometry(0.11, 0.22, 16), toon(THREE, '#ffffff'), 0, 0.29, 0.06, 0.012, gn).rotation.x = Math.PI; add(new THREE.ConeGeometry(0.12, 0.3, 16), toon(THREE, RED), 0, 0.58, 0, 0.012, gn);
}
function buildScale() {
  const G = new THREE.Group(); G.position.set(SC[0], gs, SC[1]); sets.M.add(G); scaleRig.g = G;
  const brass = toon(THREE, '#e0b04a'), wood = toon(THREE, '#7a4a2a');
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.6, 0.12, 40), wood); base.position.y = 0.06; outline(THREE, base, 0.02); G.add(base);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.6, 20), brass); post.position.y = 0.9; outline(THREE, post, 0.02); G.add(post);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 12), brass); knob.position.y = 1.72; G.add(knob);
  const beam = new THREE.Group(); beam.position.y = 1.65; G.add(beam); scaleRig.beam = beam;
  const bar = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.06, 0.06), brass); outline(THREE, bar, 0.02); beam.add(bar);
  scaleRig.pans = [-1.25, 1.25].map((x) => {
    const hang = new THREE.Group(); hang.position.x = x; beam.add(hang);
    for (const a of [0, 2.094, 4.189]) { const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.9, 6), toon(THREE, '#9a8a6a')); ch.position.set(Math.cos(a) * 0.22, -0.45, Math.sin(a) * 0.22); ch.rotation.set(Math.sin(a) * 0.24, 0, -Math.cos(a) * 0.24); hang.add(ch); }
    const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.36, 0.08, 40), brass); pan.position.y = -0.92; outline(THREE, pan, 0.02); hang.add(pan);
    return hang; });
  const sp = makeSpoon(); sp.scale.setScalar(0.5); sp.position.set(0, -0.83, 0.15); sp.rotation.y = 0.6; scaleRig.pans[0].add(sp);
  marbles.S = makeMarble(0.035); marbles.S.g.position.set(0, -0.8, 0.15); scaleRig.pans[0].add(marbles.S.g);
  const poses = [POSE.sit, POSE.stand, POSE.jump, POSE.hang, POSE.float];
  for (let i = 0; i < 14; i++) { const m = makeStickMan(THREE, { scale: 0.22, lw: 0.07, scarf: i === 3 }); const a = H(i, 30) * 6.283, r = H(i, 31) * 0.28 * (i < 8 ? 1 : 0.6);
    const w = new THREE.Group(); w.position.set(Math.cos(a) * r, -0.88 + (i < 8 ? 0 : 0.16 + (i - 8) * 0.05), Math.sin(a) * r); w.rotation.set((H(i, 32) - 0.5) * 0.5, H(i, 33) * 6.28, (H(i, 34) - 0.5) * 0.6); w.add(m.g); scaleRig.pans[1].add(w);
    crowd.push({ m, base: poses[i % poses.length], ph: H(i, 35) * 6 }); }
}

// ---------- HUD ----------
const CARDS = [];
function buildHud() {
  const st = document.getElementById('stage'); const css = document.createElement('style');
  css.textContent = `.nscard{position:absolute;left:50%;top:8%;transform:translateX(-50%);font-family:Montserrat,sans-serif;font-weight:900;font-size:70px;color:#111;background:#fff;border:7px solid #111;border-radius:28px;box-shadow:10px 10px 0 #111;padding:12px 34px 8px;white-space:nowrap;opacity:0;pointer-events:none}
  .nscard span{color:${RED}} #nsflash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}`;
  document.head.appendChild(css);
  hud = CARDS.map(([html, a, b]) => { const d = document.createElement('div'); d.className = 'nscard'; d.innerHTML = html; st.appendChild(d); return { d, a, b }; });
  hud.flash = document.createElement('div'); hud.flash.id = 'nsflash'; st.insertBefore(hud.flash, document.getElementById('cap'));
}
const fade = (t, a, b, f = 0.2) => sm(a, a + f, t) * (1 - sm(b - f, b, t));
function updateHud(t) {
  for (const c of hud) { const k = fade(t, c.a, c.b); c.d.style.opacity = k; c.d.style.transform = `translateX(-50%) scale(${0.7 + 0.3 * sm(c.a, c.a + 0.25, t)})`; }
  hud.flash.style.opacity = Math.max(sm(38.75, 38.9, t) * (1 - sm(38.95, 39.9, t)), sm(5.9, 6.0, t) * (1 - sm(6.0, 6.35, t)) * 0.3);
}

// ---------- per-frame ----------
function showSet(s, t) {
  const { scene } = ctx; for (const [k, g] of Object.entries(sets)) g.visible = k === s;
  if (s === 'M') { const boom = t > 38.8 && t < 41.3 ? sm(38.9, 39.6, t) : 0; scene.background = boom > 0.05 ? fireBg : skyBg; scene.fog.color.set('#bfe6ff').lerp(new THREE.Color('#ff8a3a'), boom); scene.fog.near = lerp(28, 6, boom); scene.fog.far = lerp(120, 40, boom); }
  else { scene.background = spaceBg; scene.fog.near = 1e4; scene.fog.far = 2e4; }
}
const TD = 0.55;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1];
  const on = !!prev && prev.set !== cur.set && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1 }; }
const UPD = { T: (t) => updateT(t), N: (t) => updateN(t), F: (t) => updateF(t), M: (t) => updateM(t) };
export function update(t) {
  const tr = trans(t); const { camera } = ctx; meadow.update(t);
  const act = new Set([tr.cur.set]); if (tr.on) act.add(tr.prev.set);
  for (const k of act) UPD[k](t);
  for (const m of Object.values(marbles)) if (act.has(m.set)) m.update(t, camera, m.set === 'T' && t < 38.8 ? sm(35.6, 38.7, t) : 0);
  showSet(tr.cur.set, t); updateHud(t); updateDiagrams(t);
}
const WP = new THREE.Vector3();
function postFx(t, s, cam) {
  const o = { lens: [0, 0, 0, 0], lens2: [0, 0, 0, 0], shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.15, threshold: 0.92, vig: 0.24, sat: 1.1 };
  const lensOf = (m, r, mult, k) => { m.g.getWorldPosition(WP); const q = screenOf(THREE, cam, WP, r); return q.front ? [q.x, q.y, q.rs * mult, k] : [0, 0, 0, 0]; };
  if (s === 'T') { const sw = t < 38.8 ? sm(35.6, 38.7, t) : 0; o.lens = lensOf(marbles.T, 0.07 * (1 + sw * 1.8), 1.5, 0.25); o.bloom = 0.25 + sw * 0.2; o.threshold = 0.88; o.vig = 0.42; o.ca = sw * 0.012; }
  else if (s === 'N') { o.bloom = 0.25; o.threshold = 0.88; o.vig = 0.42;
    if (ns.star.visible) { ns.ball.getWorldPosition(WP); const q = screenOf(THREE, cam, WP, 1.6 * ns.star.scale.x); if (q.front) o.lens2 = [q.x, q.y, q.rs * 1.2, 0.15]; }
    if (t > 5.9 && t < 7.3) { ns.star.getWorldPosition(WP); const q = screenOf(THREE, cam, WP, 1); o.shock = [q.x, q.y, (t - 5.95) * 0.6, 0.045 * (1 - sm(6.2, 7.3, t))]; o.ca = 0.012 * (1 - sm(6.0, 6.9, t)); } }
  else if (s === 'F') { if (marbles.F.g.visible) o.lens = lensOf(marbles.F, 0.18, 1.8, 0.3); o.bloom = 0.22 + (t > 41 ? 0.1 * sm(41.6, 43.5, t) : 0); o.threshold = 0.88; o.vig = 0.4; }
  else {
    if (marbles.M.g.visible) o.lens = lensOf(marbles.M, 0.08, 1.9, 0.35);
    if (t > 11.1 && t < 17.1) o.lens2 = lensOf(marbles.S, 0.035, 1.8, 0.3);
    if (t > 20.8 && t < 21.6) o.ca = 0.012 * (1 - sm(20.9, 21.6, t));
    const bt = t - 38.85; if (bt > 0 && t < 41.3) { WP.set(MB[0], gm + 0.3, MB[1]); const q = screenOf(THREE, cam, WP, 1); o.shock = [q.x, q.y, bt * 0.5, 0.05 * (1 - sm(0.3, 2.2, bt))]; o.ca = 0.02 * (1 - sm(0, 1.5, bt)); o.bloom = 0.25; o.threshold = 0.9; }
  }
  return o;
}
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = '';
  const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  if (tr.on) { shotCamera(camB, [tr.prev], tr.prev.end - 1e-3); camB.updateMatrixWorld(); drawB = () => { showSet(tr.prev.set, t); renderer.render(scene, camB); }; }
  const fxA = postFx(t, tr.cur.set, camera);
  post.frame({ drawA: () => { showSet(tr.cur.set, t); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...fxA });
}

// ---------- blueprint diagrams ----------
function buildDiagrams() {
  D = makeDiagram(document.getElementById('stage'));
  dg.collapse = D.tag('CORE COLLAPSE', DC.amber); dg.collapseL = D.leader(DC.amber);
  dg.nsTag = D.tag('NEUTRON STAR', DC.cyan); dg.nsL = D.leader(DC.cyan);
  dg.dim20 = D.dim(DC.cyan, '≈ 20 KM WIDE');
  dg.mass = D.panel({ label: 'MASS OF A WHOLE SUN', value: '1.4', unit: 'SUNS', sub: 'SQUEEZED INTO ONE CITY' });
  dg.weight = D.panel({ label: 'ONE TEASPOON WEIGHS', value: '0', unit: 'TONS', sub: '= EVERY HUMAN ON EARTH' });
  dg.weight.d.querySelector('.dg-val').style.fontSize = '96px';
  dg.spoonTag = D.tag('1 TEASPOON', DC.cyan); dg.spoonL = D.leader(DC.cyan);
  dg.crowdTag = D.tag('8 BILLION PEOPLE', DC.amber); dg.crowdL = D.leader(DC.amber);
  dg.fallTag = D.tag('NEUTRON STAR STUFF', DC.cyan); dg.fallL = D.leader(DC.cyan);
  dg.holeTag = D.tag('HOLE ≈ 1 CM', DC.cyan); dg.holeL = D.leader(DC.cyan); dg.sink = D.arrow(DC.amber);
  dg.trip = D.panel({ label: 'ONE ROUND TRIP', value: '84', unit: 'MIN', sub: 'THROUGH THE WHOLE PLANET' }); dg.tripTag = D.tag('BACK & FORTH', DC.cyan); dg.tripL = D.leader(DC.cyan);
  dg.pull = D.panel({ label: 'PULL AT 1 METER', value: '3×', unit: "EARTH'S GRAVITY", color: DC.amber }); dg.dim1 = D.dim(DC.white, '1 M'); dg.pullArrow = D.arrow(DC.amber);
  dg.twist = D.panel({ label: 'BUT HERE IS', value: 'THE TWIST', color: DC.red });
  dg.press = D.panel({ label: 'STAR SQUEEZING IT', value: '100%', unit: 'PRESSURE', color: DC.amber, bar: true });
  dg.energy = D.panel({ label: 'BLAST ENERGY', value: '×0', unit: 'DINO ASTEROIDS', sub: 'EACH DOT = 10 ASTEROIDS', color: DC.red, dots: 100 });
  dg.dist = D.panel({ label: 'NEAREST NEUTRON STAR', value: '0', unit: 'LIGHT-YEARS', sub: 'EARTH  ━━━━━━━━━━━━━━━━  STAR', bar: true });
}
function updateDiagrams(t) {
  const cam = ctx.camera; cam.updateMatrixWorld(); const W = (o) => o.getWorldPosition(new THREE.Vector3());
  const fd = (a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t)); const TOP = 290;
  const clampX = (x) => Math.max(150, Math.min(930, x));
  // neutron star
  let k = fd(5.15, 6.0, 0.15); { const a = toPx(cam, W(ns.dying)); const b = [a[0] + 120, a[1] - 420]; dg.collapseL.draw(a, b, k, t); dg.collapse.place(b[0], b[1], k, 'c'); }
  k = fd(6.4, 7.8); { const a = toPx(cam, W(ns.ball)); const b = [a[0] - 160, a[1] - 470]; dg.nsL.draw([a[0] - 40, a[1] - 60], b, k, t); dg.nsTag.place(b[0], b[1], k, 'r'); }
  k = fd(8.0, 11.1, 0.35); { const c = W(ns.ball), rgt = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion).multiplyScalar(1.6); const a = toPx(cam, c.clone().sub(rgt)), b = toPx(cam, c.clone().add(rgt)); const cx = (a[0] + b[0]) / 2, cy = (a[1] + b[1]) / 2, rp = Math.abs(b[0] - a[0]) / 2; dg.dim20.draw([cx - rp, cy + 30], [cx + rp, cy + 30], k * 1.3, 0); }
  dg.mass.place(540, TOP - 40, fd(8.2, 11.1));
  // scale
  k = fd(11.9, 17.1); dg.weight.place(540, TOP - 40, k); dg.weight.set(fmt(500e6 * sm(12.0, 14.1, t)));
  k = fd(12.6, 17.1); { const a = toPx(cam, W(marbles.S.g)); const b = [110, a[1] - 260]; dg.spoonL.draw(a, b, k, t); dg.spoonTag.place(b[0], b[1], k, 'l'); }
  k = fd(14.6, 17.1); { const a = toPx(cam, W(scaleRig.pans[1]).add(new THREE.Vector3(0, -0.75, 0))); const b = [970, a[1] - 330]; dg.crowdL.draw(a, b, k, t); dg.crowdTag.place(b[0], b[1], k, 'r'); }
  // falling + hole
  k = fd(18.0, 20.7); { const a = toPx(cam, W(marbles.M.g)); const b = [a[0] > 540 ? a[0] - 200 : a[0] + 200, a[1] + 160]; dg.fallL.draw(a, b, k * (marbles.M.g.visible ? 1 : 0), t); dg.fallTag.place(b[0], b[1], k * (marbles.M.g.visible ? 1 : 0), a[0] > 540 ? 'r' : 'l'); }
  k = fd(22.1, 24.2); { const a = toPx(cam, W(fx.hole)); const b = [clampX(a[0] - 120), a[1] - 330]; dg.holeL.draw(a, b, k, t); dg.holeTag.place(b[0], b[1], k, 'r'); dg.sink.draw([a[0] + 60, a[1] - 40], [a[0] + 60, a[1] + 220], k * sm(22.5, 23.3, t), 18); }
  // through the Earth
  k = fd(24.9, 28.9); dg.trip.place(540, TOP - 50, k); { const a = toPx(cam, W(marbles.F.g)); const b = [880, a[1] - 40]; dg.tripL.draw(a, b, k, t); dg.tripTag.place(b[0], b[1], k, 'r'); }
  // 3x gravity at one metre
  k = fd(29.3, 33.3); dg.pull.place(540, TOP - 40, k);
  { const hx = W(man.head).x; const a = toPx(cam, new THREE.Vector3(hx, gm + 0.04, MB[1])), b = toPx(cam, new THREE.Vector3(MB[0], gm + 0.04, MB[1])); dg.dim1.draw(a, b, k * sm(29.6, 30.4, t) * 1.2, -60);
    const ch = toPx(cam, W(man.head).add(new THREE.Vector3(0, -0.5, 0))); const m2 = toPx(cam, W(marbles.M.g)); dg.pullArrow.draw(ch, [lerp(ch[0], m2[0], 0.8), lerp(ch[1], m2[1], 0.8)], k * sm(30.2, 31.0, t), 22); }
  // twist, pressure
  k = fd(33.45, 35.4, 0.15); dg.twist.place(540 + (k > 0 ? Math.sin(t * 60) * 7 * (1 - sm(33.5, 34.2, t)) : 0), 560, k);
  k = fd(35.6, 38.8); dg.press.place(540, TOP - 40, k); { const v = 1 - sm(35.9, 38.5, t); dg.press.set(`${Math.round(v * 100)}%`); dg.press.bar(v); }
  // blast energy, distance
  k = fd(42.0, 46.1); dg.energy.place(540, TOP + 20, k); { const e = sm(42.3, 44.6, t); dg.energy.set(`×${fmt(1000 * e)}`); dg.energy.dots(Math.round(100 * e)); }
  k = fd(47.0, 50.7); dg.dist.place(540, TOP - 30, k); { const e = sm(47.3, 49.2, t); dg.dist.set(fmt(400 * e)); dg.dist.bar(e); }
}

function updateT(t) {
  spoonA.position.y = Math.sin(t * 1.2) * 0.02; spoonA.rotation.z = 0.05 + Math.sin(t * 0.8) * 0.03; marbles.T.g.position.y = 0.12 + spoonA.position.y;
  const sw = t < 38.8 ? sm(35.6, 38.7, t) : 0; // swelling + cracking light before the blast
  marbles.T.core.scale.setScalar(1 + sw * 1.8 + (sw > 0.6 ? Math.sin(t * 40) * 0.08 * sw : 0));
  fx.burst.visible = sw > 0.02; fx.burst.scale.setScalar(sw * 0.9 * (1 + 0.1 * Math.sin(t * 30))); fx.burst.material.rotation = t * 0.6; fx.burst.material.opacity = sw * 0.7;
  fx.rays.visible = sw > 0.15; fx.rays.rotation.z = t * 0.5; fx.rays.scale.setScalar(0.3 + sw * 1.2); fx.rays.children.forEach((r, i) => (r.material.opacity = sw * (0.35 + 0.25 * Math.sin(t * 14 + i))));
  fx.rays.quaternion.copy(ctx.camera.quaternion); fx.rays.rotateZ(t * 0.5);
}
function buildBlast() {
  fx.burst = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,255,255,1)'], [0.25, 'rgba(210,235,255,0.9)'], [0.6, 'rgba(120,170,255,0.25)'], [1, 'rgba(80,100,255,0)']]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
  fx.burst.position.set(0, 0.12, 0); sets.T.add(fx.burst);
  fx.rays = new THREE.Group(); fx.rays.position.set(0, 0.12, 0); sets.T.add(fx.rays);
  for (let i = 0; i < 14; i++) { const r = new THREE.Mesh(new THREE.PlaneGeometry(0.03 + H(i, 5) * 0.03, 0.9 + H(i, 6) * 0.9), new THREE.MeshBasicMaterial({ color: i % 2 ? '#ffffff' : '#bfe0ff', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false })); const a = i / 14 * 6.283; r.geometry.translate(0, 0.5 + H(i, 6) * 0.45, 0); r.rotation.z = a; fx.rays.add(r); }
}
function updateN(t) {
  const c = sm(5.1, 5.95, t); // collapse
  ns.dying.visible = t < 6.0; ns.dying.scale.setScalar(lerp(3.2, 0.3, c * c) * (1 + 0.04 * Math.sin(t * 20) * c)); ns.dying.material.emissiveIntensity = 0.6 + c;
  ns.star.visible = t > 5.9; ns.star.scale.setScalar(sm(5.9, 6.4, t));
  ns.flash.visible = t > 5.7 && t < 7.2; ns.flash.scale.setScalar(lerp(2, 18, sm(5.9, 6.5, t))); ns.flash.material.opacity = 0.55 * (1 - sm(6.0, 6.8, t));
  ns.axis.rotation.y = t * 2.2; ns.ballU.uT.value = t; ns.ballU.uAxis.value.set(0, 1, 0).applyQuaternion(ns.axis.quaternion);
  for (const sp of ns.sparks) { const u = sp.userData; sp.position.copy(u.c.getPointAt((u.o + t * u.v) % 1)); } ns.glow.scale.setScalar(6.5 + Math.sin(t * 13) * 0.3);
  ns.city.visible = t > 7.7; ns.city.rotation.y = t * 0.05; ns.city.position.y = lerp(-4.5, -2.6, sm(7.7, 8.4, t));
}
function updateF(t) {
  updateEarth(earth, t);
  if (t < 41) { // marble swings through the planet's core forever
    const w = Math.PI * 2 / 2.2, yy = (q) => 7.9 * Math.cos(w * Math.max(0, q - 24.6)); const y = yy(t), prev = yy(t - 0.3);
    marbles.F.g.visible = true; marbles.F.g.position.set(0, y, 0.45); const lo = Math.min(y, prev), hi = Math.max(y, prev); earth.trail.visible = hi - lo > 0.05; earth.trail.position.set(0, (lo + hi) / 2, 0.42); earth.trail.scale.y = Math.max(0.01, hi - lo);
    earth.burnU.uK.value = 0; earth.fire.material.opacity = 0; earth.labels?.forEach((l) => (l.visible = true));
  } else { // blast seen from space, back side of the globe
    marbles.F.g.visible = false; earth.trail.visible = false; earth.labels?.forEach((l) => (l.visible = false));
    const b = sm(41.6, 43.5, t); earth.burnU.uT.value = t; earth.burnU.uK.value = sm(41.5, 44.6, t); earth.fire.material.opacity = b;
  }
}
function updateM(t) {
  const m = man; const br = Math.sin(t * 2.2) * 0.012;
  // balance scale: level, gently wobbling, crowd fidgets
  scaleRig.beam.rotation.z = Math.sin(t * 1.3) * 0.04; scaleRig.pans.forEach((p) => (p.rotation.z = -scaleRig.beam.rotation.z));
  crowd.forEach(({ m: c, base, ph }, i) => c.pose({ ...base, aL: [base.aL[0] + Math.sin(t * 2 + ph) * 0.3, base.aL[1]], x: 0, y: 0.2, f: i % 2 ? 1 : -1, face: i % 3 ? 'o' : 'worry', look: [0, 0.4], yaw: 0.3 }, t));
  // marble: falling streak (17.7-20.9), sitting on the grass (28.9-33.3), gone otherwise
  const land = 20.9; let mb = null;
  if (t > 17.7 && t < land) { const k = sm(17.7, land, t) ** 1.6; mb = [lerp(-1.5, MB[0], k), lerp(gm + 6, gm + 0.06, k), lerp(-8, MB[1], k)]; }
  else if (t >= land && t < 24.2) { mb = [MB[0], gm + 0.06 - sm(land, land + 0.25, t) * 0.3 - (t - land) * 0.5, MB[1]]; }
  else if (t > 28.9 && t < 33.3) mb = [MB[0], gm + 0.13, MB[1]];
  else if (t > 38.8 && t < 39.0) mb = [MB[0], gm + 0.06, MB[1]];
  marbles.M.g.visible = !!mb; if (mb) marbles.M.g.position.set(...mb);
  fx.trail.visible = t > 17.9 && t < land; if (fx.trail.visible) { const k = sm(17.7, land, t) ** 1.6, k0 = sm(17.7, land, t - 0.25) ** 1.6; const a = new THREE.Vector3(lerp(-1.5, MB[0], k0), lerp(gm + 6, gm, k0), lerp(-8, MB[1], k0)), b = new THREE.Vector3(...mb);
    fx.trail.position.copy(a).add(b).multiplyScalar(0.5); fx.trail.scale.set(1, a.distanceTo(b), 1); fx.trail.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.sub(b).normalize()); }
  fx.hole.visible = t > land && t < 24.2;
  fx.dust.forEach((d, i) => { const k = (t - land) / 1.2; d.visible = k > 0 && k < 1 && t < 24.2; if (!d.visible) return; const a = i / 14 * 6.283; d.position.set(MB[0] + Math.cos(a) * k * 0.5, gm + Math.sin(k * Math.PI) * 0.25 * (0.6 + H(i, 1)), MB[1] + Math.sin(a) * k * 0.5); d.scale.setScalar(0.4 + k * 1.2); d.material.opacity = 1 - k; });
  // loose bits creep toward the marble while it sits on the grass
  const pull = t > 28.9 && t < 33.3 ? sm(29.2, 33.0, t) : 0;
  fx.bits.forEach((b) => { const u = b.userData; b.visible = t > 28.9 && t < 33.3; const x = lerp(u.x, MB[0], pull * 0.85), z = lerp(u.z, MB[1], pull * 0.85); b.position.set(x, gy(x, z) + 0.04, z); b.rotation.set(t * 3, t * 2, 0); });
  // blast
  const bt = t - 38.85; fx.fire.visible = bt > 0 && t < 41.3; fx.wave.visible = fx.fire.visible;
  if (fx.fire.visible) { fx.fire.scale.setScalar(0.2 + bt * 3.2); fx.fire.material.opacity = 1 - sm(0.6, 2.4, bt) * 0.4; fx.wave.scale.setScalar(0.5 + bt * 14); fx.wave.material.opacity = 1 - sm(0.4, 2.3, bt); }
  fx.debris.forEach((d) => { d.visible = fx.fire.visible; if (!d.visible) return; const v = d.userData.v; d.position.set(MB[0] + v.x * bt, gm + 0.2 + v.y * bt - 4.9 * bt * bt, MB[1] + v.z * bt); d.rotation.set(bt * 7, bt * 5, 0); });
  fx.dustRing.visible = fx.fire.visible; if (fx.dustRing.visible) { fx.dustRing.scale.set(0.5 + bt * 9, 0.5 + bt * 9, 1 + bt * 2); fx.dustRing.material.opacity = 1 - sm(0.8, 2.4, bt); }
  fx.puffs.forEach((pf) => { pf.visible = fx.fire.visible; if (!pf.visible) return; const R = 0.2 + bt * 3.2, u = pf.userData; pf.position.set(MB[0] + u.d.x * R * 1.02, gm + u.d.y * R * 1.02, MB[1] + u.d.z * R * 1.02); pf.scale.setScalar(R * u.s * (1 + 0.1 * Math.sin(t * 9 + u.s * 20))); });
  // hero
  let p;
  if (t < 17.7) p = { ...POSE.stand, x: -2, y: 0.9 + br, face: 'smile' };
  else if (t < 20.7) { p = { ...POSE.stand, lean: -0.2, aL: [0.5, 0.3], aR: [-0.3, 0.3], x: 0, y: 0.9 + br, face: t < 19.2 ? 'smile' : 'o', look: [0.2, 1], yaw: 0.4 }; if (t > 19.0) p.aR = [lerp(-0.3, 2.6, sm(19.0, 19.5, t)), 0.3]; }
  else if (t < 24.2) { const j = sm(20.85, 21.1, t) * (1 - sm(21.3, 21.8, t)); p = mixPose({ ...POSE.stand, lean: -0.2, aR: [2.6, 0.3], aL: [0.5, 0.3], x: 0, y: 0.9 }, { ...POSE.jump, x: 0, y: 1.25 }, j); p.face = 'o'; p.look = [0.6, -0.8]; p.yaw = 0.6; }
  else if (t < 38.85) { // pulled toward the marble (+x): leans back, feet slide, arms flail
    const k = sm(29.0, 33.2, t), fl = 0.5 + 0.5 * k;
    p = { ...POSE.stand, lean: lerp(-0.25, -0.55, k), aL: [-0.9 + Math.sin(t * 9) * 0.5 * fl, 0.4], aR: [-1.3 + Math.sin(t * 8 + 1) * 0.5 * fl, 0.5], lL: [-0.35, 0.25], lR: [0.25, 0.1],
      x: lerp(-0.2, 0.25, k) + Math.sin(t * 17) * 0.006, y: 0.88, face: 'worry', look: [1, -0.4], yaw: 0.35, sweat: true, wind: [1, -0.3, 0], flutter: 1.4, f: -1 };
  } else if (t < 41.3) { const k = Math.max(0, t - 38.9); p = { ...POSE.jump, x: -0.3 - k * 3.5, y: 0.9 + k * 2.2 - k * k * 0.6, rot: k * 4, face: 'o', look: [0, 0], wind: [-1, 0.5, 0], flutter: 1.5, f: -1 }; }
  else { // calm again, fanning himself
    p = { ...POSE.stand, lean: -0.08, aR: [1.8 + Math.sin(t * 12) * 0.25, 2.2], aL: [0.4, 0.3], x: 0, y: 0.9 + br, face: t < 48.5 ? 'flat' : 'smile', look: [0.3, 0], yaw: 0.45, sweat: t < 48.5, wind: [-1, 0.2, 0.1], flutter: 0.5, f: 1 };
  }
  p.f = p.f ?? 1; p.wind = p.wind ?? [-1, 0.2, 0.1]; p.flutter = p.flutter ?? 0.5; p.y += g0 - 0; m.pose(p, t);
}
