// What If a Teaspoon of Neutron Star Hit Your Backyard? — Stick Man toon preset (L7)
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { buildMeadow, meadowHeight } from '/engine/kit/toonworld.js';
import { toon, outline, skyGradient } from '/engine/kit/toon.js';
import { buildEarthCutaway, updateEarth } from '/engine/kit/toonsets.js';
import { spaceWorld, spaceBgTex } from '/engine/kit/space.js';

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
  { set: 'M', start: 21.9, end: 24.2, move: 'push', fov: 40, from: P(MB[0] + 0.8, gm + 1.3, MB[1] + 1.3, MB[0], gm, MB[1]), to: P(MB[0] + 0.45, gm + 0.8, MB[1] + 0.7, MB[0], gm - 0.02, MB[1]) },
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
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: BLUEGLOW(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); glow.scale.setScalar(r * 9); g.add(glow);
  const rings = [1.8, 2.6, 3.6].map((k, i) => { const m = new THREE.Mesh(new THREE.RingGeometry(r * k, r * (k + 0.06), 64), new THREE.MeshBasicMaterial({ color: '#cfe8ff', transparent: true, opacity: 0.35 - i * 0.08, depthWrite: false, side: THREE.DoubleSide, fog: false })); g.add(m); return m; });
  const N = 40, sp = new Float32Array(N * 3); const pts = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(sp, 3)), new THREE.PointsMaterial({ color: '#ffffff', size: r * 0.5, transparent: true, depthWrite: false, fog: false })); g.add(pts);
  return { g, core, glow, rings, update(t, cam, swell = 0) {
    for (const [i, m] of rings.entries()) { m.quaternion.copy(cam.quaternion); m.scale.setScalar(1 + 0.08 * Math.sin(t * 3 + i)); }
    for (let i = 0; i < N; i++) { const a = H(i, 1) * 6.283 + t * (2 + H(i, 2) * 3), b = (H(i, 3) - 0.5) * 2.5, rr = r * (1.6 + H(i, 4) * 2.2 + swell * 6); sp.set([Math.cos(a) * rr * Math.cos(b), Math.sin(b) * rr, Math.sin(a) * rr * Math.cos(b)], i * 3); }
    pts.geometry.attributes.position.needsUpdate = true; glow.scale.setScalar(r * (9 + Math.sin(t * 7) * 0.6 + swell * 40));
  } };
}
function makeSpoon() {
  const g = new THREE.Group(); const silver = toon(THREE, '#e9eef7', { emissive: '#8a93a8', emissiveIntensity: 0.35 });
  const pts = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI / 2; pts.push(new THREE.Vector2(Math.sin(a) * 0.32, -Math.cos(a) * 0.09 + 0.09)); }
  const bowl = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), new THREE.MeshToonMaterial({ color: '#e9eef7', emissive: '#8a93a8', emissiveIntensity: 0.35, side: THREE.DoubleSide, gradientMap: silver.gradientMap })); bowl.scale.set(1, 1, 1.45); outline(THREE, bowl, 0.012); g.add(bowl);
  const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0.08, -0.44), new THREE.Vector3(0, 0.14, -0.75), new THREE.Vector3(0, 0.2, -1.2), new THREE.Vector3(0, 0.26, -1.65)]);
  const handle = new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.045, 12), silver); handle.scale.x = 1.8; outline(THREE, handle, 0.012); g.add(handle);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 12), silver); tip.position.set(0, 0.27, -1.68); tip.scale.set(1.3, 0.5, 1.4); outline(THREE, tip, 0.012); g.add(tip);
  const shine = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.012, 6, 32, 1.4), new THREE.MeshBasicMaterial({ color: '#ffffff' })); shine.rotation.set(-Math.PI / 2, 0, 2.2); shine.position.y = 0.06; g.add(shine);
  return g;
}

let ctx, sets = {}, meadow, skyBg, fireBg, spaceBg, man, crowd = [], marbles = {}, spoonA, ns = {}, scaleRig = {}, earth = {}, fx = {}, hud;

export async function setup(c) {
  ctx = c; const { scene, renderer } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  meadow = buildMeadow(THREE, scene, {}); sets.M = meadow.group; skyBg = scene.background;
  fireBg = skyGradient(THREE, '#ff3a1a', '#ff9a3a', '#fff2b0'); spaceBg = spaceBgTex(THREE);
  for (const [k, x] of [['T', T], ['N', N], ['F', F]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  // T: teaspoon floating in space with the marble
  spaceWorld(THREE, sets.T);
  const wl = new THREE.DirectionalLight('#ffffff', 1.4); wl.position.set(1, 3, 2); sets.T.add(wl);
  spoonA = makeSpoon(); spoonA.rotation.set(0.25, 0.5, 0.05); sets.T.add(spoonA);
  marbles.T = makeMarble(0.07); marbles.T.g.position.set(0, 0.12, 0); sets.T.add(marbles.T.g);
  buildBlast();
  // N: dying star -> neutron star over a city for scale
  buildNeutron();
  // F: Earth cut-away (kit) + full star sphere for the back view + burning shell
  Object.assign(earth, buildEarthCutaway(THREE, sets.F)); spaceWorld(THREE, sets.F);
  marbles.F = makeMarble(0.18); sets.F.add(marbles.F.g);
  earth.trail = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1, 10), new THREE.MeshBasicMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.7, depthTest: false })); earth.trail.renderOrder = 59; sets.F.add(earth.trail);
  const bc = document.createElement('canvas'); bc.width = 512; bc.height = 256; const bx = bc.getContext('2d'); bx.fillStyle = 'rgba(70,14,4,0.82)'; bx.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 520; i++) { bx.strokeStyle = ['#ff6a1a', '#ffc23a', '#ff3a0a'][i % 3]; bx.lineWidth = 1 + H(i, 3) * 2.5; bx.beginPath(); let x = H(i, 1) * 512, y = H(i, 2) * 256; bx.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (H(i, k + 4) - 0.5) * 60; y += (H(i, k + 9) - 0.5) * 40; bx.lineTo(x, y); } bx.stroke(); }
  const btex = new THREE.CanvasTexture(bc); btex.colorSpace = THREE.SRGBColorSpace;
  earth.burn = new THREE.Mesh(new THREE.SphereGeometry(8.06, 96, 64), new THREE.MeshBasicMaterial({ map: btex, transparent: true, opacity: 0, depthWrite: false })); sets.F.add(earth.burn);
  earth.fire = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,200,90,0)'], [0.55, 'rgba(255,140,40,0)'], [0.62, 'rgba(255,120,40,0.9)'], [1, 'rgba(255,40,0,0)']]), transparent: true, depthWrite: false, opacity: 0 })); earth.fire.scale.setScalar(27); sets.F.add(earth.fire);
  // M: hero, marble in the yard, balance scale with the crowd
  man = makeStickMan(THREE); sets.M.add(man.g);
  marbles.M = makeMarble(0.08); sets.M.add(marbles.M.g);
  buildYard(); buildScale(); buildHud();
}

function buildNeutron() {
  const G = sets.N; spaceWorld(THREE, G);
  ns.dying = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), toon(THREE, '#ff7a2a', { emissive: '#ff3a0a', emissiveIntensity: 0.6 })); outline(THREE, ns.dying, 0.03); ns.dying.position.y = 1; G.add(ns.dying);
  ns.dglow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,200,120,0.9)'], [0.5, 'rgba(255,90,30,0.35)'], [1, 'rgba(255,40,0,0)']]), transparent: true, depthWrite: false, fog: false })); ns.dying.add(ns.dglow); ns.dglow.scale.setScalar(3.2);
  const star = new THREE.Group(); star.position.y = 1; G.add(star); ns.star = star;
  const nc = document.createElement('canvas'); nc.width = 512; nc.height = 256; const nx = nc.getContext('2d'); nx.fillStyle = '#a9d6ff'; nx.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 120; i++) { nx.fillStyle = ['#ffffff', '#7fbfff', '#dff1ff'][i % 3]; nx.beginPath(); nx.ellipse(H(i, 1) * 512, H(i, 2) * 256, 6 + H(i, 3) * 26, 4 + H(i, 4) * 12, H(i, 5) * 3, 0, 7); nx.fill(); }
  const ntex = new THREE.CanvasTexture(nc); ntex.colorSpace = THREE.SRGBColorSpace;
  ns.ball = new THREE.Mesh(new THREE.SphereGeometry(1.6, 64, 48), toon(THREE, '#ffffff', { map: ntex, emissive: '#5aa8ff', emissiveIntensity: 0.6 })); outline(THREE, ns.ball, 0.04); star.add(ns.ball);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: BLUEGLOW(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); glow.scale.setScalar(9); star.add(glow); ns.glow = glow;
  // pulsar beams + magnetic field loops on a tilted axis
  const axis = new THREE.Group(); axis.rotation.z = 0.45; star.add(axis); ns.axis = axis;
  const bc = document.createElement('canvas'); bc.width = 64; bc.height = 256; const bx = bc.getContext('2d'); const bg = bx.createLinearGradient(0, 256, 0, 0); bg.addColorStop(0, 'rgba(220,240,255,0.95)'); bg.addColorStop(1, 'rgba(120,170,255,0)'); bx.fillStyle = bg; bx.fillRect(0, 0, 64, 256);
  const btex = new THREE.CanvasTexture(bc);
  for (const s of [1, -1]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 0.1, 14, 32, 1, true), new THREE.MeshBasicMaterial({ map: btex, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false })); b.position.y = s * 8.4; if (s < 0) b.rotation.x = Math.PI; axis.add(b); }
  for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.TorusGeometry(2.4 + (i % 3) * 0.6, 0.025, 6, 64, Math.PI * 1.25), new THREE.MeshBasicMaterial({ color: '#8fc8ff', transparent: true, opacity: 0.55, fog: false })); l.rotation.set(0, i / 6 * Math.PI, Math.PI / 2 + 0.95); l.position.y = 0; axis.add(l); }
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
  fx.wave = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 10, 96), new THREE.MeshBasicMaterial({ color: '#fff3c4', transparent: true })); fx.wave.rotation.x = -Math.PI / 2; fx.wave.position.set(MB[0], gm + 0.1, MB[1]); G.add(fx.wave);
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
const CARDS = [['SIZE OF A <span>CITY</span>', 8.2, 11.1], ['<span>500 MILLION</span> TONS', 11.9, 17.1], ['<span>3×</span> GRAVITY', 29.4, 33.3], ['BUT<span>…</span>', 33.5, 35.4],
  ['<span>1,000×</span> DINO ASTEROID', 42.1, 46.1], ['NEAREST: <span>400</span> LIGHT-YEARS', 47.1, 50.7]];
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
  hud.flash.style.opacity = Math.max(sm(38.75, 38.9, t) * (1 - sm(38.95, 39.9, t)), sm(5.9, 6.0, t) * (1 - sm(6.0, 6.5, t)) * 0.45);
}

// ---------- per-frame ----------
export function update(t) {
  const s = setAt(t); const { scene, camera } = ctx;
  for (const [k, g] of Object.entries(sets)) g.visible = k === s;
  if (s === 'M') { const boom = t > 38.8 && t < 41.3 ? sm(38.9, 39.6, t) : 0; scene.background = boom > 0.05 ? fireBg : skyBg; scene.fog.color.set('#bfe6ff').lerp(new THREE.Color('#ff8a3a'), boom); scene.fog.near = lerp(28, 6, boom); scene.fog.far = lerp(120, 40, boom); }
  else if (s === 'F') { scene.background = spaceBg; scene.fog.near = 1e4; scene.fog.far = 2e4; }
  else { scene.background = spaceBg; scene.fog.near = 1e4; scene.fog.far = 2e4; }
  meadow.update(t);
  if (s === 'T') updateT(t); else if (s === 'N') updateN(t); else if (s === 'F') updateF(t); else updateM(t);
  for (const m of Object.values(marbles)) if (m.g.parent?.visible) m.update(t, camera, s === 'T' && t < 38.8 ? sm(35.6, 38.7, t) : 0);
  updateHud(t);
}

function updateT(t) {
  spoonA.position.y = Math.sin(t * 1.2) * 0.02; spoonA.rotation.z = 0.05 + Math.sin(t * 0.8) * 0.03; marbles.T.g.position.y = 0.12 + spoonA.position.y;
  const sw = t < 38.8 ? sm(35.6, 38.7, t) : 0; // swelling + cracking light before the blast
  marbles.T.core.scale.setScalar(1 + sw * 1.8 + (sw > 0.6 ? Math.sin(t * 40) * 0.08 * sw : 0));
  fx.burst.visible = sw > 0.02; fx.burst.scale.setScalar(sw * 1.4 * (1 + 0.1 * Math.sin(t * 30))); fx.burst.material.rotation = t * 0.6; fx.burst.material.opacity = sw;
  fx.rays.visible = sw > 0.15; fx.rays.rotation.z = t * 0.5; fx.rays.scale.setScalar(0.3 + sw * 1.2); fx.rays.children.forEach((r, i) => (r.material.opacity = sw * (0.55 + 0.45 * Math.sin(t * 14 + i))));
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
  ns.dying.visible = t < 6.0; ns.dying.scale.setScalar(lerp(5.5, 0.3, c * c) * (1 + 0.04 * Math.sin(t * 20) * c)); ns.dying.material.emissiveIntensity = 0.6 + c;
  ns.star.visible = t > 5.9; ns.star.scale.setScalar(sm(5.9, 6.4, t));
  ns.flash.visible = t > 5.7 && t < 7.2; ns.flash.scale.setScalar(lerp(2, 30, sm(5.9, 6.6, t))); ns.flash.material.opacity = 1 - sm(6.2, 7.1, t);
  ns.ball.rotation.y = t * 3; ns.axis.rotation.y = t * 2.2; ns.glow.scale.setScalar(9 + Math.sin(t * 13) * 0.4);
  ns.city.visible = t > 7.7; ns.city.rotation.y = t * 0.05; ns.city.position.y = lerp(-4.5, -2.6, sm(7.7, 8.4, t));
}
function updateF(t) {
  updateEarth(earth, t);
  if (t < 41) { // marble swings through the planet's core forever
    const w = Math.PI * 2 / 2.2, yy = (q) => 7.9 * Math.cos(w * Math.max(0, q - 24.6)); const y = yy(t), prev = yy(t - 0.3);
    marbles.F.g.visible = true; marbles.F.g.position.set(0, y, 0.45); const lo = Math.min(y, prev), hi = Math.max(y, prev); earth.trail.visible = hi - lo > 0.05; earth.trail.position.set(0, (lo + hi) / 2, 0.42); earth.trail.scale.y = Math.max(0.01, hi - lo);
    earth.burn.material.opacity = 0; earth.fire.material.opacity = 0; earth.labels?.forEach((l) => (l.visible = true));
  } else { // blast seen from space, back side of the globe
    marbles.F.g.visible = false; earth.trail.visible = false; earth.labels?.forEach((l) => (l.visible = false));
    const b = sm(41.6, 43.5, t); earth.burn.material.opacity = b * (0.85 + 0.15 * Math.sin(t * 6)); earth.burn.rotation.y = t * 0.05; earth.fire.material.opacity = b;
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
