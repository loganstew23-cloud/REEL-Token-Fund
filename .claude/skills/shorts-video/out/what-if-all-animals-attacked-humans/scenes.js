// What if every animal on Earth attacked humans at once? (L9 stick man standard + Krakatoa polish + hunting kits)
// Hook twist = CUTE -> MENACE + EYE-OPEN WAVE: a purring cat's pupils slit, it hisses at the lens, then thousands of animal eyes open in the dark.
// Sets (x offsets): C city (0), E eye void, F farm, S savanna, Q weight-scale studio, M macro grass, B bunker.
// Every scripted action is a real animation: skeletal clips on the Sketchfab animals, procedural poses on the stick men.
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { toon, outline, toonRamp } from '/engine/kit/toon.js';
import { shotCamera } from '/engine/camera.js';
import { makePost } from '/engine/kit/post.js';
import { toPx } from '/engine/kit/diagram.js';
import { buildCity, SUNDIR, SW } from '/engine/kit/city.js';
import { makeCrowd, stampCrowd, stampCrowdSlots, bland } from '/engine/kit/crowd.js';
import * as MO from '/engine/kit/motion.js';
import { addLooks, pickLook, applyLook } from '/engine/kit/looks.js';
import { makeSwarmGeo } from '/engine/kit/ant.js';
import { sm, lerp, H, kf, P, angLerp, glowTex } from '/engine/kit/util.js';
import { U, buildEyes, updateEyes, buildFarm, FARM, buildSavanna, SAV, updateFar, buildStudio, buildMacro, buildBunker, buildCityExtras, LEDGE, POLE } from './worlds.js';
import { beast, bone, twist, CLIP, LION, makeMosquito, makeSwarm, STAND } from './cast.js';
import { buildHud, updateHud } from './hud.js';
import { makeRat } from '/engine/kit/critters.js';

export const duration = 51.0;
export const vo = [];
const OFF = { C: 0, E: -5000, F: 5000, S: 10000, Q: 15000, M: 20000, B: 25000 };
// timing from the voice word stamps
export const T = { slit: 1.91, hiss: 2.51, black: 3.15, d0: 4.8, turn: 7.7, bark: 7.95, snap: 8.2, f0: 8.7, burst: 9.39, hens: 10.31, bull: 10.9, crash: 12.25, dino: 13.15, s0: 14.2, reveal: 16.9, skid: 17.6, q0: 19.6, slamL: 20.5, slamR: 21.1, tip: 22.16, w0: 24.5, flex: 25.86, but: 27.17,
  m0: 29.7, ants: 31.68, k0: 33.7, kill: 36.44, r0: 38.55, gnaw: 38.7, cut: 39.62, h0: 40.1, sag: 40.55, fall: 41.15, n0: 41.6, dark: 41.85, b0: 43.1, slam: 43.3, z0: 46.1, land: 48.58, out: 49.35, e2: 49.8 };
const X = (s, x) => x + OFF[s];
const PP = (s, x, y, z, lx, ly, lz) => P(X(s, x), y, z, X(s, lx), ly, lz);
const L0 = LEDGE;
export const shots = [
  // 1 hook: the cat alone on its window ledge, purring -> pupils slit -> HISS at the lens
  { set: 'C', start: 0, end: T.black, move: 'drone', fov: 34, bank: 0.03, from: PP('C', 4.5, 6.95, -38.3, L0[0] - 0.05, 6.5, -40), via: [PP('C', 5.0, 6.75, -39.0, L0[0] - 0.05, 6.5, -40)], to: PP('C', 5.9, 6.62, -39.55, L0[0] - 0.05, 6.52, -40) },
  // 1b eye-open wave in the dark
  { set: 'E', start: T.black, end: T.d0, move: 'drone', fov: 50, bank: 0.04, from: PP('E', 0, 0.2, 1.2, 0, 0, -10), via: [PP('E', 0.4, 0.4, 4.5, 0, 0, -10)], to: PP('E', -0.6, 0.6, 10, 0, 0, -12) },
  // 2 pets: dog walkers on the west sidewalk, dogs turn on their owners, hero dives behind a bench
  { set: 'C', start: T.d0, end: T.f0, move: 'drone', fov: 42, bank: 0.04, from: PP('C', -3.4, 1.75, 4.6, -6.4, 1.7, -6), via: [PP('C', -3.8, 1.6, 3.4, -6.45, 1.55, -5.5)], to: PP('C', -4.1, 1.45, 2.6, -6.5, 1.4, -5) },
  // 3 farm: over the barn roof as the doors burst, dive into the chicken stampede, bull smashes the fence
  { set: 'F', start: T.f0, end: 11.3, move: 'drone', fov: 48, bank: 0.05, from: PP('F', 6, 3.4, 4, 0, 2.6, -9), via: [PP('F', 4.2, 2.6, 2.2, 0, 1.4, -7)], to: PP('F', 2.6, 1.7, 1.5, 0.5, 0.6, -4) },
  { set: 'F', start: 11.3, end: 12.95, move: 'drone', fov: 50, bank: 0.06, from: PP('F', 4.0, 1.5, 6.5, 9, 1.3, -4), to: PP('F', 5.6, 1.1, 5.2, 9, 1.1, -1) },
  { set: 'F', start: 12.95, end: T.s0, move: 'drone', fov: 46, bank: 0.04, follow: 'hen', from: PP('F', 0, 1, 6, 0, 0.5, 0), to: PP('F', 0, 1, 6, 0, 0.5, 0) },
  // 4 savanna: chase cam with the lions, crane up behind the hero to reveal the wall of people
  { set: 'S', start: T.s0, end: T.reveal, move: 'drone', fov: 48, bank: 0.04, from: PP('S', 1.3, 3.4, 12.8, -0.5, 0.4, -14), to: PP('S', 1.05, 3.0, 11.8, -0.5, 0.5, -12) },
  { set: 'S', start: T.reveal, end: T.q0, move: 'drone', fov: 52, bank: 0.03, from: PP('S', 2.6, 3.4, -4.2, 0, 1.2, 8), via: [PP('S', 3.8, 7.0, -6.0, 0, 1.5, 12)], to: PP('S', 5.5, 13.5, -9, 0, 0, 20) },
  // 5 the weight of all mammals on a balance
  { set: 'Q', start: T.q0, end: T.w0, move: 'drone', fov: 52, bank: 0.03, from: PP('Q', 13.5, 5.2, 12.5, 0, 5.6, 0), via: [PP('Q', 11.5, 4.9, 14.5, 0, 5.5, 0)], to: PP('Q', 9.0, 4.7, 16.5, 0, 5.4, 0) },
  // 6 we'd actually win (hero flexes, crowd cheers, lions slink off)
  { set: 'S', start: T.w0, end: T.but, move: 'drone', fov: 44, bank: 0.03, from: PP('S', 2.6, 2.7, 1.6, 0, 2.0, 6), via: [PP('S', 1.6, 2.5, 2.6, 0, 2.15, 6)], to: PP('S', 0.75, 2.45, 3.7, 0, 2.3, 6) },
  // 7 BUT… dive from his face down to his foot
  { set: 'S', start: T.but, end: T.m0, move: 'drone', fov: 44, bank: 0.02, cont: true, from: PP('S', 0.75, 2.45, 3.75, 0, 2.3, 6), via: [PP('S', 0.9, 1.6, 4.3, 0.05, 1.4, 6)], to: PP('S', 0.4, 1.02, 4.95, 0.08, 0.8, 5.9) },
  // 8 macro: the ant river floods out and climbs his shoe
  { set: 'M', start: T.m0, end: T.k0, move: 'drone', fov: 52, bank: 0.04, from: PP('M', -5.4, 1.5, 1.3, -4.6, 0, -2.6), via: [PP('M', -3.4, 1.3, 1.5, -2.4, 0.2, -1.9)], to: PP('M', -1.2, 1.6, 2.4, 0.4, 1.0, -1.2) },
  // 9 mosquito cloud rolls over the town
  { set: 'C', start: T.k0, end: T.r0, move: 'drone', fov: 52, bank: 0.05, from: PP('C', 1.5, 1.8, 20, 0, 3.5, 0), via: [PP('C', 0.5, 5, 12, 0, 8, -10)], to: PP('C', -0.5, 11, 4, 0, 15, -24) },
  // 10 rats chew the power lines / termites eat the house / the cities go dark
  { set: 'C', start: T.r0, end: T.h0, move: 'drone', fov: 42, bank: 0.04, from: PP('C', 4.7, 10.05, 33.2, 6.4, 10.42, 31.1), to: PP('C', 5.15, 10.15, 32.5, 6.4, 10.35, 31.15) },
  { set: 'F', start: T.h0, end: T.n0, move: 'drone', fov: 48, bank: 0.04, from: PP('F', -5.5, 3.2, 8, -16, 2.6, -6), to: PP('F', -8.0, 4.4, 5.8, -16, 2.3, -6) },
  { set: 'C', start: T.n0, end: T.b0, move: 'drone', fov: 50, bank: 0.02, from: PP('C', 0, 42, 78, 0, 8, -60), to: PP('C', 0, 36, 60, 0, 6, -70) },
  // 11 bunker: hatch slams, the bulb swings
  { set: 'B', start: T.b0, end: T.z0, move: 'drone', fov: 50, bank: 0.02, from: PP('B', 2.6, 2.6, 4.6, -0.2, 1.4, -0.8), via: [PP('B', 1.2, 2.2, 4.2, -0.3, 1.3, -0.6)], to: PP('B', 0.2, 1.9, 3.6, -0.4, 1.25, 0.2) },
  // 12 one tiny buzz: the mosquito lands on his arm, the bulb dies
  { set: 'B', start: T.z0, end: T.e2, move: 'drone', fov: 40, bank: 0.02, follow: 'buzz', from: PP('B', 0.2, 1.9, 3.6, -0.4, 1.2, 0.2), to: PP('B', -0.1, 1.45, 2.3, -0.5, 1.15, 0.6) },
  // loop: the cat's slit eyes open in the black
  { set: 'E', start: T.e2, end: duration, move: 'drone', fov: 40, bank: 0.0, end2: true, from: PP('E', 0, 0, 2.4, 0, 0, -10), to: PP('E', 0, 0, 1.6, 0, 0, -10) },
];

// ---------- state ----------
let ctx, sets = {}, fx = {}, post, camB, hero, heroW, cat, catX = {}, dogs = [], owners = [], leash = [], hens = [], flappers = [], bull, cow, trex, lions = [], crowds = {}, qLoad = {}, mosq, swarm, rat, farmers = [];
for (const k of Object.keys(OFF)) fx[k] = {};
const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), SV = new THREE.Vector3(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
function wrap(rig, G) { const w = new THREE.Group(); w.add(rig.g); G.add(w); return w; }
function place(W, x, y, z, psi) { W.position.set(x, y, z); W.rotation.y = psi - Math.PI / 2; }
const facing = (psi) => QQ.setFromEuler(EE.set(0, psi - Math.PI / 2, 0));
const xform = (x, y, z, psi, s = 1, h = 1) => new THREE.Matrix4().compose(V1.set(x, y, z), facing(psi), SV.set(s, s * h, s));
const QZ = new THREE.Quaternion(), AXZ = new THREE.Vector3(0, 0, 1);
function lookUp(rig, a) { if (!a) return; QZ.setFromAxisAngle(AXZ, a); rig.head.quaternion.premultiply(QZ); }
const tryM = async (f) => { try { await f(); } catch (e) { console.error('model', e.message, (e.stack||'').split('\n').slice(0,6).join(' | ')); } };
function person(G, seed) { const r = bland(THREE, makeStickMan(THREE, { scarf: false, seed, detail: true, iris: '#2a2a30' })); const lk = pickLook(seed); applyLook(addLooks(THREE, r), lk); r.g.scale.y = lk.h; return { r, w: wrap(r, G), lk }; }

// ---------- setup ----------
export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c; toonRamp(THREE, [0.34, 0.56, 0.8, 1.0]);
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; camera.far = 5000; camera.updateProjectionMatrix();
  for (const [k, x] of Object.entries(OFF)) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  buildCity(sets.C, fx.C, { pad: false, cctv: false }); buildCityExtras(sets.C, fx.C);
  buildEyes(sets.E, fx.E); buildFarm(sets.F, fx.F); buildSavanna(sets.S, fx.S); buildStudio(sets.Q, fx.Q); buildMacro(sets.M, fx.M); buildBunker(sets.B, fx.B);
  hero = makeStickMan(THREE, { detail: true }); heroW = wrap(hero, sets.C);
  await buildCast(); await fx.C.propsReady;
  buildHud(document.getElementById('stage'));
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 0.9, pr: 1.0 }); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 5000);
  let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = []; } }); // SFX bed carries every hit
  window.__A = { sets, fx, get hero() { return hero; }, cat: () => cat, catX };
}
async function buildCast() {
  // hook cat on the ledge + slit pupils + hiss mouth
  await tryM(async () => { cat = await beast('cat_tuxedo', { size: 0.78, clip: CLIP.cat, edge: 0.006 }); cat.put(L0[0] - 0.12, L0[1], L0[2], -Math.PI / 2); sets.C.add(cat.w);
    catX.head = bone(cat, 'Head'); catX.eyes = [bone(cat, 'EyeL'), bone(cat, 'EyeR')]; catX.spine = ['spine004', 'spine007', 'spine008', 'spine009', 'spine010'].map((n) => bone(cat, n)); catX.ears = [bone(cat, 'EarL'), bone(cat, 'EarR')]; catX.tail = bone(cat, 'TailBase'); cat.root.traverse((o) => { if (o.isMesh && /^Eye/.test(o.name)) o.visible = false; }); // the model's eyes are skinned off the face: hidden, drawn by hand below
    const pm = new THREE.MeshBasicMaterial({ color: '#050505' }), im = new THREE.MeshBasicMaterial({ color: '#c6e03a' }), rm = new THREE.MeshBasicMaterial({ color: '#0d0d10' }), hm = new THREE.MeshBasicMaterial({ color: '#ffffff' });
    catX.body = []; cat.root.traverse((o) => { if (o.isSkinnedMesh && /^Cat_/.test(o.name)) catX.body.push(o); }); catX.ray = new THREE.Raycaster();
    // hand-built eyes (the model's own eyes are skinned off the face): dark rim, gradient-free lime iris, pupil, catch-light; sit ON the face surface found by raycast
    catX.pupils = [0, 1].map(() => { const g = new THREE.Group(); const sq = new THREE.Group(); g.add(sq); g.userData.sq = sq;
      const rim = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), rm); rim.scale.set(0.004, 0.0275, 0.0245); rim.position.x = 0.0015; sq.add(rim);
      const ir = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), im); ir.scale.set(0.004, 0.024, 0.021); sq.add(ir);
      const m = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), pm); m.position.x = -0.0025; sq.add(m); const hl = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), hm); hl.scale.set(0.002, 0.0045, 0.0045); hl.position.set(-0.004, 0.009, -0.006); sq.add(hl);
      g.userData.pupil = m; sets.C.add(g); return g; });
    const mouth = new THREE.Group(); sets.C.add(mouth); catX.mouth = mouth; const mm = new THREE.Mesh(new THREE.CircleGeometry(1, 24), new THREE.MeshBasicMaterial({ color: '#3a0610' })); mm.scale.set(0.024, 0.02, 1); mm.position.set(0, -0.004, 0.002); mouth.add(mm);
    const tg = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshBasicMaterial({ color: '#ff6a8a' })); tg.scale.set(0.014, 0.006, 0.005); tg.position.set(0, -0.016, 0.004); mouth.add(tg);
    for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.006, 0.02, 8), new THREE.MeshBasicMaterial({ color: '#ffffff' })); f.rotation.x = Math.PI; f.position.set(s * 0.017, 0.014, 0.006); mouth.add(f); const f2 = f.clone(); f2.rotation.x = 0; f2.position.set(s * 0.013, -0.017, 0.006); f2.scale.setScalar(0.7); mouth.add(f2); } });
  // dog walkers: owner (white stick man) + dog (shepherd / pitbull) pairs
  const DZ = [-5.6, -10.4, -15.2, -20.0];
  for (let i = 0; i < DZ.length; i++) { await tryM(async () => { const pit = i % 2 === 1; const d = await beast(pit ? 'pitbull' : 'dog_shepherd', { size: pit ? 1.05 : 1.2, clip: pit ? CLIP.pitWalk : CLIP.dogWalk, edge: 0.008 }); sets.C.add(d.w); dogs.push({ d, pit, z0: DZ[i], ph: H(i, 3) }); });
    owners.push({ ...person(sets.C, 40 + i), z0: DZ[i] - 1.9, ph: H(i, 2) * 6, m: MO.person(i + 11) });
    const lg = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()]); const ln = new THREE.Line(lg, new THREE.LineBasicMaterial({ color: '#d8352a' })); sets.C.add(ln); leash.push(ln); }
  // farm: hens pour out of the barn (white rig hens walking fast + brown flappers), bull, cow, T-rex hologram
  for (let i = 0; i < 34; i++) await tryM(async () => { const h = await beast('chicken_rig', { size: 0.85 + H(i, 1) * 0.15, clip: CLIP.henWalk, edge: 0.006 }); sets.F.add(h.w); const a = (H(i, 2) - 0.5) * 1.5; hens.push({ h, t0: T.burst + 0.1 + i * 0.045, a, v: 3.2 + H(i, 3) * 1.6, x0: (H(i, 4) - 0.5) * 3.8, ph: H(i, 5) }); });
  for (let i = 0; i < 6; i++) await tryM(async () => { const h = await beast('chicken_a', { size: 1.0, clip: CLIP.flap, edge: 0.006 }); sets.F.add(h.w); flappers.push({ h, t0: T.burst + 0.3 + i * 0.18, a: (H(i, 7) - 0.5) * 1.2, v: 3.6 + H(i, 8), x0: (H(i, 9) - 0.5) * 3 }); });
  await tryM(async () => { bull = await beast('bull_walk', { size: 3.0, clip: CLIP.bull, tint: '#4a3226', edge: 0.015 }); sets.F.add(bull.w); });
  await tryM(async () => { cow = await beast('cow_anim', { size: 2.7, clip: CLIP.cowAtk, edge: 0.014 }); sets.F.add(cow.w); cow.put(-7.5, 0, -5.2, 0.6); });
  await tryM(async () => { trex = await beast('trex_walk', { size: 2.2, clip: CLIP.trex, edge: 0 }); const ms = []; trex.root.traverse((o) => o.isMesh && ms.push(o)); ms.forEach((o) => { { o.material = new THREE.MeshBasicMaterial({ color: '#5ad1ff', transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending }); const w = new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ color: '#bff0ff', wireframe: true, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending })); o.add(w); } }); sets.F.add(trex.w); });
  for (let i = 0; i < 2; i++) farmers.push(person(sets.F, 70 + i));
  // savanna lions (lionesses, running clip) + crowds
  for (let i = 0; i < 5; i++) await tryM(async () => { const l = await beast('lion_maned', { size: 4.4, clip: CLIP.lionRun, tint: '#ffffff', edge: 0.012 }); centerBeast(l, LION.gallop(0)); sets.S.add(l.w); lions.push({ l, x: [-3.2, 3.0, -0.4, 6.0, -6.6][i], dz: [0, 1.6, -2.4, 3.6, 4.4][i], ph: H(i, 9) * 3 }); });
  crowds.S = [0, 1, 2].map((k) => ({ C: makeCrowd(THREE, sets.S, 420, { seed: k * 3 + 1 }), list: [], ph: k * 2.1 }));
  for (let i = 0, n = 0; n < 1200 && i < 4000; i++) { const x = (H(i, 81) - 0.5) * (8 + H(i, 82) * 34), z = 9.5 + H(i, 83) ** 0.9 * 22; if (Math.abs(x) < 3.2 && z < 11.8) continue; const k = i % 3; if (crowds.S[k].list.length >= 420) continue; crowds.S[k].list.push({ x, z, s: 0.92 + H(i, 84) * 0.16, look: pickLook(i + 200), ph: H(i, 85) * 6 }); n++; }
  // scale pans: mini people + cows + hens (left) vs a lion, rats, a deer-ish lioness pup (right)
  crowds.Q = [0, 1].map((k) => ({ C: makeCrowd(THREE, fx.Q.pans[0].load, 40, { seed: k + 7, shadow: true }), list: [] }));
  for (let i = 0; i < 70; i++) { const a = H(i, 91) * 6.283, r = Math.sqrt(H(i, 92)) * 1.9; crowds.Q[i % 2].list.push({ x: Math.cos(a) * r, z: Math.sin(a) * r, s: 0.44, look: pickLook(i + 400), ph: H(i, 93) * 6 }); }
  qLoad.L = []; qLoad.R = [];
  for (let i = 0; i < 3; i++) await tryM(async () => { const b = await beast('cow_anim', { size: 1.7, clip: CLIP.cowIdle, edge: 0.008 }); fx.Q.pans[0].load.add(b.w); b.put([-0.9, 0.8, 0.1][i], 0, [0.5, 0.3, -0.9][i], [0.4, -0.8, 2.4][i]); qLoad.L.push(b); });
  for (let i = 0; i < 4; i++) await tryM(async () => { const b = await beast('chicken_rig', { size: 0.4, clip: CLIP.henPeck, edge: 0.004 }); fx.Q.pans[0].load.add(b.w); b.put(Math.cos(i * 1.7) * 1.5, 0, Math.sin(i * 1.7) * 1.5, i); qLoad.L.push(b); });
  await tryM(async () => { const b = await beast('lion_maned', { size: 2.3, clip: CLIP.lionRun, tint: '#ffffff', edge: 0.008 }); centerBeast(b, LION.prowl(0)); fx.Q.pans[1].load.add(b.w); b.put(-0.3, 0, 0.2, 0.8); qLoad.R.push(b); });
  for (let i = 0; i < 2; i++) { const r = makeRat(THREE); r.g.scale.setScalar(1.6); r.g.position.set(0.9 - i * 1.6, 0, 0.8 - i * 0.3); r.g.rotation.y = i * 2 + 0.6; fx.Q.pans[1].load.add(r.g); qLoad.rats = (qLoad.rats ?? []).concat(r); }
  // street crowd for the mosquito cloud
  crowds.C = [0, 1, 2].map((k) => ({ C: makeCrowd(THREE, sets.C, 120, { seed: k * 5 + 2 }), list: [], ph: k * 2.3 }));
  const placed = []; for (let i = 0; i < 600 && placed.length < 170; i++) { const x = -4.6 + H(i, 101) * 9.2, z = -24 + H(i, 102) * 33; if (Math.hypot(x - 0.6, z - 6) < 2.0 || placed.some(([a, b]) => Math.hypot(a - x, b - z) < 1.15)) continue; placed.push([x, z]); crowds.C[i % 3].list.push({ x, z, s: 0.92 + H(i, 103) * 0.16, look: pickLook(i + 600), ph: H(i, 104) * 6, a: H(i, 105) * 6.283 }); }
  swarm = makeSwarm(sets.C, 4200); mosq = makeMosquito(); mosq.g.scale.setScalar(0.3); sets.B.add(mosq.g);
  fx.C.close = makeMosquito(); fx.C.close.g.scale.setScalar(0.5); sets.C.add(fx.C.close.g);
  rat = makeRat(THREE, { fur: '#5e534a' }); rat.g.scale.setScalar(1.15); fx.C.cables[1].halves[1].add(rat.g); // procedural rat (the rigged rats' clips are broken)
  // bunker people
  fx.B.people = [0, 1, 2].map((i) => person(sets.B, 90 + i)); fx.B.stools = [[-0.55, 0.55], [1.7, -0.2], [0.9, 0.55], [-0.2, -2.0]].map(([x, z]) => { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.3, 0.46, 16).translate(0, 0.23, 0), toon(THREE, '#5a4a3a')); outline(THREE, s, 0.01); s.position.set(x, 0, z); s.castShadow = true; sets.B.add(s); return s; });
  // macro: the giant hero foot (a second, huge hero rig) + one ant on the savanna shoe
  fx.M.giant = makeStickMan(THREE, { detail: true }); fx.M.giantW = wrap(fx.M.giant, sets.M); fx.M.giant.g.scale.setScalar(14);
  fx.S.ant = new THREE.Mesh(makeSwarmGeo(THREE), toon(THREE, '#3a1a10')); fx.S.ant.scale.setScalar(0.2); sets.S.add(fx.S.ant);
}

// ---------- hero ----------
function heroState(t) {
  let p = { ...MO.idle(t, { seed: 3, look: 0.4 }), look: [0, 0], face: 'worry', wind: [-1, 0.3, 0.2], flutter: 0.4 }; let s = { set: 'C', x: 0, y: 0, z: 0, psi: 0, up: 0, vis: true };

  if (t < T.s0) { s.vis = false; return { ...s, p }; }
  if (t < T.q0) { s.set = 'S'; s.x = SAV.hero[0]; s.z = SAV.hero[1]; s.y = fx.S.h(s.x, s.z); s.psi = Math.PI; p.face = 'scream'; p.sweat = true;
    if (t < T.reveal) { const u = t - T.s0; s.z = SAV.hero[1] + u * 0.35; const rc = MO.recoil(1, t); Object.assign(p, MO.walk(-u * 5.5, 0.62, { lean: -0.24 })); p.aL = rc.aL; p.aR = rc.aR; p.tilt = -0.2 + 0.04 * Math.sin(u * 11); p.twist = 0.08 * Math.sin(u * 5.5); p.face = 'scream'; }
    else { s.z = SAV.hero[1] + (T.reveal - T.s0) * 0.35; const back = sm(16.95, 17.25, t) * (1 - sm(17.7, 18.0, t)); s.psi = Math.PI - back * 2.4; p.face = back > 0.5 ? 'o' : t > 17.9 ? 'grin' : 'scream';
      if (t > 18.0) { const k = sm(18.0, 18.4, t); p.aR = [lerp(0.1, 1.55, k), 0.05, 0.1]; p.aL = [0.3, 0.6, 0.12]; p.lean = 0.1 * k; p.twist = -0.18 * k; p.roll = 0.05 * k; p.sweat = false; }
      if (back > 0.05 && back < 0.95) { const rc = MO.startle(t - 16.95, {}); p.aL = rc.aL; p.aR = rc.aR; p.lean = rc.lean; p.tilt = rc.tilt; } }
    return { ...s, p }; }
  if (t < T.w0) { s.vis = false; return { ...s, p }; }
  if (t < T.m0) { s.set = 'S'; s.x = SAV.hero[0]; s.z = SAV.hero[1]; s.y = fx.S.h(s.x, s.z); s.psi = Math.PI;
    if (t < T.but) { const k = sm(T.flex - 0.3, T.flex + 0.12, t); Object.assign(p, MO.blend(MO.idle(t, { seed: 3, look: 0.2 }), MO.flex(1, t), T.flex - 0.3, T.flex + 0.12, t)); p.face = 'grin'; p.look = [0, 0.1]; p.cock = 0.08 * k * Math.sin(t * 3); }
    else { Object.assign(p, MO.idle(t, { seed: 3, look: 0 })); p.face = t < 27.9 ? 'o' : 'worry'; p.lean = 0.12 * sm(27.7, 28.1, t); s.up = -0.45 * sm(27.7, 28.1, t); p.look = [0, -0.5 * sm(27.7, 28.1, t)]; const lift = sm(28.3, 28.5, t) * (1 - sm(29.3, 29.6, t)); p.lR = [-0.05 + lift * 0.5, 0.05 + lift * 0.9 + Math.sin(t * 40) * 0.12 * lift, 0.1]; p.lL[1] += 0.12 * lift; p.roll = -0.12 * lift; p.aL = [0.5 + 0.3 * lift, 0.6, 0.3 + 0.5 * lift]; p.aR = [0.6, 0.7, 0.2 + 0.4 * lift]; }
    return { ...s, p }; }
  if (t < T.k0) { s.vis = false; return { ...s, p }; }
  if (t < T.r0) { s.set = 'C'; s.x = 0.6; s.z = 6 + Math.max(0, t - 35.0) * 3.2; s.y = 0; s.psi = 0; s.up = 0.4 * (1 - sm(35.0, 35.3, t)); p.face = t < 34.6 ? 'o' : 'scream'; p.look = [0, 0.6 * (1 - sm(35, 35.3, t))];
    if (t > 34.4 && t < 35.0) { const rc = MO.recoil(sm(34.4, 34.7, t), t); p.aL = rc.aL; p.aR = rc.aR; p.lean = rc.lean; }
    if (t > 35.0) { Object.assign(p, MO.blend(MO.startle(t - 35), MO.panicRun((t - 35) * 12, 1, { seed: 2 }), 35.0, 35.25, t)); p.face = 'scream'; p.sweat = true; p.flutter = 1.3; }
    return { ...s, p }; }
  if (t < T.b0) { s.vis = false; return { ...s, p }; }
  // bunker: sits on a stool, exhales; a buzz… the mosquito lands on his left forearm; lights out
  s.set = 'B'; s.x = -0.55; s.z = 0.55; s.y = 0; s.psi = 0.25 * Math.PI; Object.assign(p, { ...POSE.sit, y: 0.68, lean: -0.05, lL: [1.45, 1.5], lR: [1.4, 1.45], aL: [0.9, 1.6], aR: [0.5, 0.9] });
  const br = Math.sin(t * 1.6); p.y += br * 0.008; p.lean += 0.02 * br; p.twist = 0.04 * Math.sin(t * 0.7); p.turn = 0.12 * Math.sin(t * 0.45); p.face = t < 44.2 ? 'worry' : t < 47.0 ? 'smile' : 'o';
  if (t > T.slam && t < T.slam + 0.6) { const u = t - T.slam; p.lean -= 0.18 * Math.exp(-u * 6); p.aR = [0.5 + 0.9 * Math.exp(-u * 5), 0.9 + 0.6 * Math.exp(-u * 5), 0.2]; }
  if (t > 44.2 && t < 45.4) { p.lean = -0.05 + 0.08 * Math.sin((t - 44.2) * 2.6); p.roll = 0.05 * Math.sin((t - 44.2) * 2.6); }
  if (t > 47.0) { const k = sm(47.0, 47.4, t); p.look = [lerp(0, 0.6, k) * Math.sin(t * 2.4), 0.3 * k]; s.up = 0.25 * k; }
  if (t > T.land) { p.face = 'o'; p.look = [-0.55, -0.45]; s.up = -0.3; p.sweat = true; }
  return { ...s, p };
}
function updateHero(t, set) { const h = heroState(t); heroW.visible = h.vis && h.set === set; if (!heroW.visible) return h; if (heroW.parent !== sets[set]) sets[set].add(heroW);
  place(heroW, h.x, h.y, h.z, h.psi); hero.pose({ ...h.p, x: 0, z: 0, f: 1, yaw: Math.PI / 2 }, t); lookUp(hero, h.up); return h; }

// ---------- C: city (hook cat, dog walkers, mosquito cloud, power lines, dark city) ----------
const cityNight = (t) => sm(38.6, 41.9, t);
function updateC(t) { const F = fx.C; F.sky.update(t); (F.lampPoles ?? []).forEach((g) => (g.visible = !(t > T.d0 - 0.7 && t < T.f0 + 0.1 && g.position.x < 0 && Math.abs(g.position.z + 6) < 1)));
  const night = t > 40 ? 1 : 0; const nk = night ? 1 : 0; const dim = t > 33.9 && t < 38.6 ? sm(34.2, 36.2, t) * 0.55 : 0;
  F.sun.intensity = 2.5 * (1 - dim) * (1 - 0.97 * nk); F.hemi.intensity = 1.3 * (1 - dim * 0.6) * (1 - 0.8 * nk); F.fill.intensity = 0.75 * (1 - 0.8 * nk);
  const u = F.sky.material.uniforms; u.zen.value.set(nk ? '#010208' : '#3a5fb0').lerp(new THREE.Color('#2a2a2e'), dim); u.hor.value.set(nk ? '#0c1028' : '#ffd2a6').lerp(new THREE.Color('#6a5a50'), dim); u.warm.value.set(nk ? '#141030' : '#ff8a4a'); u.cover.value = nk ? 0.2 : 0.42;
  F.glare.material.opacity = nk ? 0 : 0.85 * (1 - dim); F.skyline.material.color.set(nk ? '#141a2e' : '#c99a8c'); if (ctx.scene.fog && ctx.scene.fog.isFog) ctx.scene.fog.color.set(nk ? '#0c1024' : '#f0b893');
  // windows lit at night, switched off in waves (far blocks first)
  F.facadeMats.forEach((m, i) => { const off = T.dark + (i % 7) * 0.12 + H(i, 3) * 0.1; m.emissiveIntensity = nk ? (t < off ? 0.9 : t < off + 0.08 ? 0.9 * (Math.sin(t * 90) > 0 ? 1 : 0.1) : 0) : 0; });
  const lamp = nk ? (t < T.dark + 0.5 ? 1 : 0) : 0.55; F.glows.forEach((g) => (g.material.opacity = lamp * 0.8)); F.pools.forEach((p) => (p.material.opacity = lamp * 0.7)); F.lampMat.color.set(lamp > 0.3 ? '#fff1c8' : '#3a3a40');
  updateCat(t); updateDogs(t); updateStreetCrowd(t); updateSwarm(t); updatePole(t); updateHero(t, 'C'); }
function updateCat(t) { if (!cat) return; cat.w.visible = t < 6; if (!cat.w.visible) return; const hiss = sm(T.hiss - 0.12, T.hiss + 0.08, t);
  cat.anim('IdleTailSwoosh', t * (t < T.slit ? 0.8 : 1.4));
  // hiss: arch the back, head thrusts forward and down, ears pin back, tail puffs up
  catX.spine.forEach((b, i) => twist(b, (i < 2 ? -0.1 : 0.05) * hiss, 0, 0)); twist(catX.head, 0.15 * hiss + Math.sin(t * 40) * 0.03 * hiss, 0, 0); catX.ears.forEach((e, i) => twist(e, -0.9 * hiss, 0, (i ? -0.5 : 0.5) * hiss)); twist(catX.tail, -0.6 * hiss, 0, 0);
  cat.w.position.y = L0[1] + 0.02 * hiss; cat.w.scale.setScalar(1 + 0.04 * hiss);
  cat.w.updateMatrixWorld(true); const slit = sm(T.slit - 0.05, T.slit + 0.12, t); const fwd = V2.set(-1, 0, 0);
  // face anchor = the skinned nose-tip vertex (bones sit off the visible face on this model)
  if (!catX.nose) { let best = 1e9; cat.root.traverse((o) => { if (!o.isSkinnedMesh) return; const n = o.geometry.attributes.position.count; for (let i = 0; i < n; i++) { o.getVertexPosition(i, V1); o.localToWorld(V1); if (V1.y > L0[1] + 0.3 && V1.x < best) { best = V1.x; catX.nose = { o, i }; } } }); }
  const N = catX.nose; N.o.getVertexPosition(N.i, V1); N.o.localToWorld(V1); sets.C.worldToLocal(V1); const nose = V1.clone();
  // eyes: squinting contentedly while it purrs, then snap wide and the pupils slit; each eye is raycast onto the face so it never floats off the silhouette
  const open = 0.42 + 0.58 * sm(T.slit - 0.25, T.slit - 0.05, t), blink = t > 0.9 && t < 1.05 ? 0.15 : 1;
  catX.pupils.forEach((g, i) => { const zs = (i ? 1 : -1) * 0.046; V2.set(nose.x - 0.4, nose.y + 0.068, nose.z + zs); sets.C.localToWorld(V2); catX.ray.set(V2, V1.set(1, 0, 0)); const hit = catX.ray.intersectObjects(catX.body, false)[0];
    if (hit) { V2.copy(hit.point); sets.C.worldToLocal(V2); g.position.copy(V2).add(V1.set(-0.0035, 0, 0)); } else g.position.set(nose.x + 0.05, nose.y + 0.068, nose.z + zs);
    g.rotation.set(0, (i ? -1 : 1) * 0.42, 0); g.userData.sq.scale.set(1, open * blink, 1); g.userData.pupil.scale.set(0.003, lerp(0.02, 0.023, slit), lerp(0.016, 0.0042, slit)); });
  const MO = [-0.014, -0.042]; catX.mouth.position.set(nose.x + MO[0], nose.y + MO[1], nose.z + 0.02); catX.mouth.rotation.set(0, -Math.PI / 2, 0); const o = sm(T.hiss - 0.08, T.hiss + 0.1, t) * 1.5; catX.mouth.scale.set(o, o * (1.2 + 0.12 * Math.sin(t * 50)), o); catX.mouth.visible = o > 0.01; }
function dogZ(d, t) { const tw = Math.min(t, T.turn); let z = d.z0 + (tw - T.d0) * 1.15; if (t > T.snap + 0.15) z -= (t - T.snap - 0.15) ** 1.3 * 3.0; return z; }
function updateDogs(t) { const on = t > 4 && t < T.f0 + 0.1; dogs.forEach((o, i) => { o.d.w.visible = on; if (!on) return; const z = dogZ(o, t); const turn = sm(T.turn + i * 0.04, T.turn + 0.35 + i * 0.04, t); const psi = Math.PI * turn;
    let clip = o.pit ? CLIP.pitWalk : CLIP.dogWalk, ct = t * (1 - 0.4 * turn) + o.ph, y = SW;
    if (t > T.bark && t < T.snap + 0.15) { clip = o.pit ? CLIP.pitBark : CLIP.dogJump; ct = (t - T.bark) * (o.pit ? 1.4 : 1.2); }
    if (t > T.snap + 0.15) { clip = o.pit ? CLIP.pitRun : CLIP.dogRun; ct = t * 1.6; }
    o.d.put(-6.05, y, z, psi); o.d.anim(clip, ct); });
  owners.forEach((o, i) => { o.w.visible = on; if (!on) return; const dz = dogs[i] ? dogZ(dogs[i], t) : 0; let z = o.z0 + (Math.min(t, T.turn) - T.d0) * 1.15, psi = 0, p = MO.walk((t - T.d0) * 6.6 + o.ph, 0.85 * o.m.amp, o.m), face = 'smile', up = 0;
    if (t > T.turn) { const k = sm(T.turn, T.turn + 0.3, t); p = mixPose(p, { ...MO.idle(t, o.m), aR: [1.2, 0.4, 0.1], aL: [0.4, 0.5, 0.12], lean: -0.08, tilt: 0.1 }, k); face = 'o'; }
    if (t > T.bark) { const k = sm(T.bark, T.bark + 0.22, t); p = mixPose(p, MO.startle(t - T.bark - i * 0.05), k); face = 'scream'; z -= 0.4 * k; }
    if (t > T.snap) { const u = t - T.snap; psi = angLerp(0, Math.PI, sm(T.snap, T.snap + 0.2, t)); z = o.z0 + (T.turn - T.d0) * 1.15 - 0.4 - u * 4.2; p = MO.blend(MO.startle(t - T.bark), MO.panicRun(u * 13 + o.ph, 1, o.m), T.snap, T.snap + 0.2, t); face = 'scream'; }
    place(o.w, -6.95, SW, z, psi); o.r.pose({ ...p, x: 0, z: 0, f: 1, yaw: Math.PI / 2, face, look: [0, 0] }, t + o.ph); o.w.updateMatrixWorld(true);
    // leash from the owner's right hand to the dog's collar; snaps at T.snap
    const ln = leash[i]; ln.visible = t < T.snap; if (!ln.visible) return; const hr = o.r.hands.R; V1.set(hr[0], hr[1], hr[2]); o.r.g.localToWorld(V1); sets.C.worldToLocal(V1); const a = ln.geometry.attributes.position;
    V2.set(-6.05, SW + (dogs[i]?.pit ? 0.62 : 0.72), dz + (dogs[i] ? Math.cos(Math.PI * sm(T.turn, T.turn + 0.35, t)) * 0.38 : 0)); a.setXYZ(0, V1.x, V1.y, V1.z); a.setXYZ(2, V2.x, V2.y, V2.z); a.setXYZ(1, (V1.x + V2.x) / 2, Math.min(V1.y, V2.y) - 0.15 + 0.15 * sm(T.turn, T.bark, t), (V1.z + V2.z) / 2); a.needsUpdate = true; }); }
function updateStreetCrowd(t) { const on = t > T.k0 - 0.7 && t < T.r0 + 0.1; crowds.C.forEach((G, k) => { if (!on) { stampCrowd(G.C, [], 'smile', []); return; }
    const NS = 8, dl = (j) => ((j * 5 + k * 3) % NS) / NS; // per-slot reaction delay 0..0.9
    const slots = slotsOf(G, NS, (j, m) => { const t1 = 34.1 + dl(j) * 0.45, t2 = 35.0 + dl(j) * 0.35, look = MO.ease(t1, t1 + 0.25, t) * (1 - MO.ease(t2 - 0.1, t2 + 0.1, t));
      let p = MO.walk(t * 5.4 * m.rate + G.ph + j * 0.8, 0.7 * m.amp, m); if (t > t1) p = mixPose(p, MO.recoil(0.7, t + j), MO.ease(t1, t1 + 0.3, t));
      if (t > t2) p = MO.blend(MO.startle(t - t2, {}), MO.panicRun((t - t2) * 11 * m.rate + j, 1, m), t2, t2 + 0.25, t); const face = t > t1 + 0.2 ? 'scream' : 'smile';
      return { pose: { ...p, x: 0, z: 0, f: 1, yaw: Math.PI / 2, face, look: [0, 0.5 * look] }, t: t + G.ph + j, face, after: (tpl) => lookUp(tpl, 0.45 * look) }; },
      (q, j) => { const t2 = 35.0 + dl(j) * 0.35, u = Math.max(0, t - t2) * (0.9 + 0.2 * MO.person(j).rate);
        const x = q.x + Math.sin(q.a) * u * 3.6, z = q.z + Math.cos(q.a) * u * 3.6 + Math.min(t - T.k0, 34.35 - T.k0) * 0.8; const psi = angLerp(0, q.a, MO.ease(t2, t2 + 0.25, t)); if (Math.abs(x) > 7.6) return null; return xform(x, x < -5 || x > 5 ? SW : 0, z, psi, q.s, q.look.h); });
    stampCrowdSlots(G.C, slots); }); }
// split a crowd group into NS motion slots; each member keeps its own slot (index % NS) and person seed
function slotsOf(G, NS, poseFn, xfFn) { const out = []; for (let j = 0; j < NS; j++) { const m = MO.person(j * 13 + (G.ph | 0) * 7 + 3); const ps = poseFn(j, m); const xs = [], ls = [];
    G.list.forEach((q, i) => { if (i % NS !== j) return; xs.push(xfFn(q, j)); ls.push(q.look); }); out.push({ ...ps, xf: xs, looks: ls }); } return out; }
function updateSwarm(t) { const on = t > T.k0 - 0.7 && t < T.r0 + 0.1; const S = swarm; if (!on) { S.body.count = S.wings.count = 0; fx.C.close.g.visible = false; return; }
  const k = t - T.k0; S.body.count = S.wings.count = S.n;
  for (let i = 0; i < S.n; i++) { const a = H(i, 1) * 6.283, r = Math.sqrt(H(i, 2)) * 22, y0 = 4 + H(i, 3) * 26; const front = -70 + k * 16 + H(i, 4) * 26; // cloud rolls toward +z
    const x = Math.cos(a) * r + Math.sin(t * 2 + i) * 0.6, z = Math.min(front, 30 + H(i, 5) * 10) + Math.sin(a) * r * 0.6, y = y0 - Math.max(0, front - 10) * 0.25 * H(i, 6) + Math.sin(t * 3 + i * 0.7) * 0.4;
    const psi = Math.PI * 0.0 + Math.sin(t + i) * 0.8; const s = 0.42 + H(i, 7) * 0.2; EE.set(0.1, psi, 0); QQ.setFromEuler(EE); M4.compose(V1.set(x, y, z), QQ, SV.setScalar(s)); S.body.setMatrixAt(i, M4); S.wings.setMatrixAt(i, M4.compose(V1, QQ.multiply(new THREE.Quaternion().setFromEuler(EE.set(0, 0, Math.sin(t * 90 + i) * 0.5))), SV)); }
  S.body.instanceMatrix.needsUpdate = S.wings.instanceMatrix.needsUpdate = true;
  const c = fx.C.close; c.g.visible = t > 35.2 && t < 37.6; if (c.g.visible) { const u = (t - 35.2) / 2.4; const cam = ctx.camera.position; c.g.position.set(lerp(-3.5, 3.0, u) - OFF.C, lerp(6.5, 10.5, u), lerp(8.5, 3.5, u)); c.g.rotation.set(0.1, Math.PI / 2 - 0.4, 0); c.flap(t, 1); } }
function updatePole(t) { const F = fx.C; const on = t > T.r0 - 0.7 && t < T.h0 + 0.1;
  // the rat sits up on the cross-arm, gnawing the cable at its mouth (head bobs), then bolts along the arm when it snaps
  // crouched on the wire gnawing it (head + jaw chatter), then clinging, legs splayed, as the cut wire swings down
  rat.g.visible = on; if (on) { const gn = t < T.cut; rat.g.position.set(0, -0.072, 1.28); rat.g.rotation.set(0, Math.PI, gn ? 0 : 0.4 * Math.sin(t * 7)); rat.pose(t, { mode: gn ? 'gnaw' : 'cling' }); }
  // sparks at the bite, then the cut half of the cable whips down
  const sp = on && t > 39.0 ? 1 : 0; F.sparks.forEach((s, i) => { const ph = ((t * 3 + H(i, 1)) % 1); const v = sp * (t < T.cut + 0.5 ? 1 : Math.max(0, 1 - (t - T.cut - 0.5) * 2)); s.material.opacity = v * (1 - ph); s.position.set((H(i, 2) - 0.5) * ph * 1.2, 10.47 + (H(i, 3) - 0.2) * ph * 0.8 - ph * ph * 1.5, 0.98 + (H(i, 4) - 0.5) * ph * 1.2); s.scale.setScalar(0.05 + 0.08 * (1 - ph)); });
  F.sparkL.position.set(0, 10.5, 1.0); F.sparkL.intensity = sp * (1.5 + 1.5 * Math.sin(t * 70)) * (t < T.cut + 0.6 ? 1 : 0);
  const drop = on ? sm(T.cut, T.cut + 0.5, t) : 0; const wob = t > T.cut + 0.5 && on ? Math.sin((t - T.cut) * 9) * 0.06 * Math.exp(-(t - T.cut - 0.5) * 3) : 0; F.cables[1].halves[1].rotation.x = 1.35 * drop + wob; }

// ---------- E: eye void ----------
function updateE(t) { const E = fx.E.eyes; if (t < T.e2) { E.im.count = E.list.length; updateEyes(fx.E, t, T.black + 0.05); }
  else { E.im.count = 1; const o = sm(T.e2 + 0.25, T.e2 + 0.6, t); E.open[0] = o; E.mat.uniforms.uSlit.value = 0.08; M4.compose(V1.set(0, 0, -1.2), QQ.identity(), SV.setScalar(1.25)); E.im.setMatrixAt(0, M4); E.im.instanceMatrix.needsUpdate = true; E.im.geometry.attributes.aOpen.needsUpdate = true; } }

// ---------- F: farm ----------
function henPos(o, t, x0) { const u = Math.max(0, t - o.t0); const z = FARM.barn[1] + 5.6 + u * o.v; const x = FARM.barn[0] + x0 + Math.sin(o.a) * u * o.v * 0.55; return [x, z, u]; }
function updateF(t) { const F = fx.F; F.sky.update(t); U.uTime.value = t; const farm = t < T.h0 - 0.2;
  // barn doors burst open
  const op = sm(T.burst, T.burst + 0.25, t); F.doors.forEach(({ hinge, s }) => (hinge.rotation.y = s * (op * 2.1 + Math.sin(Math.max(0, t - T.burst - 0.25) * 9) * 0.12 * Math.exp(-(t - T.burst) * 2) * op)));
  hens.forEach((o, i) => { const vis = farm && t > o.t0 - 0.02; o.h.w.visible = vis; if (!vis) return; const [x, z, u] = henPos(o, t, o.x0); o.h.put(x, F.h(x, z) + Math.abs(Math.sin(t * 14 + i)) * 0.06, z, Math.sin(o.a) * 0.55); o.h.anim(CLIP.henWalk, t * 2.8 + o.ph); });
  flappers.forEach((o, i) => { const vis = farm && t > o.t0; o.h.w.visible = vis; if (!vis) return; const [x, z] = henPos(o, t, o.x0); o.h.put(x, F.h(x, z) + 0.15 + Math.abs(Math.sin(t * 6 + i)) * 0.35, z, Math.sin(o.a) * 0.5); o.h.anim(CLIP.flap, 2.2 + (t * 1.4) % 1.6); });
  // bull charges the fence and smashes through
  if (bull) { bull.w.visible = farm; const cz = t < T.bull ? -9 : -9 + (t - T.bull) ** 1.5 * 4.2; bull.put(FARM.bull[0], 0, Math.min(cz, 14), 0); bull.anim(CLIP.bull, t * (t < T.bull ? 0.6 : 2.4)); bull.w.rotation.x = t > T.bull ? -0.05 : 0; }
  F.rails.forEach((r) => { if (!r.userData.hit) return; const u = Math.max(0, t - T.crash); if (!farm || u <= 0) { r.position.copy(r.userData.p0); r.rotation.set(0, 0, 0); return; } const v = r.userData.v; r.position.set(r.userData.p0.x + v.x * u, Math.max(0.1, r.userData.p0.y + v.y * u - 4.9 * u * u), r.userData.p0.z + v.z * u); r.rotation.set(r.userData.w.x * u, r.userData.w.y * u, r.userData.w.z * u); });
  if (cow) { cow.w.visible = farm; cow.anim(CLIP.cowAtk, t * 1.1); }
  // farmers run from the stampede
  farmers.forEach((f, i) => { f.w.visible = farm; if (!farm) return; const u = Math.max(0, t - 9.9); place(f.w, [-1.6, 2.6][i], 0, 1.5 + i * 0.8 + u * 4.0, 0); const m = MO.person(70 + i); const p = MO.blend(MO.recoil(sm(T.burst - 0.1, T.burst + 0.2, t), t + i), MO.panicRun(u * 12 + i * 2.6, 1, m), 9.9, 10.15, t); f.r.pose({ ...p, x: 0, z: 0, f: 1, yaw: Math.PI / 2, face: 'scream', look: [0, 0] }, t + i); });
  // T-rex hologram walks inside the lead brown hen
  if (trex) { const on = t > T.dino && t < T.s0 && flappers[0]; trex.w.visible = !!on; if (on) { const f = flappers[0]; const [x, z] = henPos(f, t, f.x0); trex.put(x, F.h(x, z), z, Math.sin(f.a) * 0.5); trex.anim(CLIP.trex, t * 1.6); const k = sm(T.dino, T.dino + 0.35, t); trex.w.scale.setScalar(k * (1 + 0.04 * Math.sin(t * 20))); } }
  // dust puffs at the doors and the fence
  F.dust.forEach((s, i) => { const a = i < 20 ? T.burst : T.crash; const u = t - a - (i % 20) * 0.02; const vis = farm && u > 0 && u < 1.6; s.material.opacity = vis ? 0.6 * (1 - u / 1.6) : 0; if (!vis) return; const bx = i < 20 ? FARM.barn[0] + (H(i, 1) - 0.5) * 5 : FARM.bull[0] + (H(i, 1) - 0.5) * 3; const bz = i < 20 ? FARM.barn[1] + 6.2 : FARM.fenceZ; s.position.set(bx + (H(i, 2) - 0.5) * u * 3, 0.4 + u * 1.2, bz + u * 1.5); s.scale.setScalar(1.0 + u * 2.2); });
  // termites eat the farmhouse: swarm up the walls, it sags, then collapses
  const tm = F.termites; const tk = t > T.h0 - 0.1; tm.count = tk ? 1500 : 0; if (tk) { const k = t - T.h0; F.house.updateMatrixWorld(true);
    for (let i = 0; i < 1500; i++) { const face = i % 4, u = H(i, 1), v = Math.min(1, Math.max(0, k * (0.6 + H(i, 2) * 0.9) - H(i, 3) * 0.5)); const lx = face < 2 ? (u - 0.5) * 8 : (face === 2 ? 4.02 : -4.02), lz = face < 2 ? (face ? 3.02 : -3.02) : (u - 0.5) * 6; const ly = v * 4.0 + Math.sin(t * 9 + i) * 0.02;
      V1.set(lx, ly, lz); F.house.localToWorld(V1); sets.F.worldToLocal(V1); EE.set(face < 2 ? 0 : 0, face < 2 ? 0 : Math.PI / 2, Math.PI / 2 + Math.sin(t * 5 + i) * 0.3, 'YXZ'); QQ.setFromEuler(EE); QQ.premultiply(F.house.quaternion); M4.compose(V1, QQ, SV.setScalar(v > 0 ? 0.13 : 0)); tm.setMatrixAt(i, M4); } tm.instanceMatrix.needsUpdate = true; }
  const sag = sm(T.sag, T.fall, t), fall = sm(T.fall, T.n0, t); F.houseParts.forEach((m, i) => { const p0 = m.userData.p0, r0 = m.userData.r0; const hk = Math.max(0, p0.y) / 6; m.position.set(p0.x + sag * 0.35 * hk * 6 * 0.25 + fall * (H(i, 1) - 0.5) * 2.5, p0.y * (1 - sag * 0.12) - fall * p0.y * (0.6 + H(i, 2) * 0.35), p0.z + fall * (H(i, 3) - 0.3) * 1.5);
    m.rotation.set(r0.x + fall * (H(i, 4) - 0.5) * 0.9, r0.y, r0.z - sag * 0.1 * hk + fall * (H(i, 5) - 0.5) * 1.2); }); F.house.visible = true;
  updateHero(t, 'F'); }

// ---------- S: savanna ----------
// shift a beast's model so its posed bounding-box centre sits on the wrapper origin (some rigs pivot at the tail)
function centerBeast(b, ct) { b.anim(CLIP.lionRun, ct); b.w.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(b.g, true); const c = bx.getCenter(new THREE.Vector3()); b.w.worldToLocal(c); b.g.position.x -= c.x; b.g.position.z -= c.z; }
function lionZ(o, t) { if (t < T.skid) return -35 + o.dz + (t - T.s0) * 9.2; const z1 = -35 + o.dz + (T.skid - T.s0) * 9.2; if (t < 18.4) { const u = t - T.skid; return z1 + 9.2 * u - 5.6 * u * u; } const z2 = z1 + 9.2 * 0.8 - 5.6 * 0.64; return z2 - Math.max(0, t - 18.4) * (t < T.w0 ? 1.4 : 2.6); }
function updateS(t) { const F = fx.S; F.sky.update(t); U.uTime.value = t;
  lions.forEach((o, i) => { const z = lionZ(o, t); const x = o.x + Math.sin(t * 1.3 + o.ph) * 0.2; const skid = t > T.skid && t < 18.4; const back = t > 18.4; o.l.put(x, F.h(x, z), z, back ? (t < T.w0 ? 0 : Math.PI) : 0);
    o.l.anim(CLIP.lionRun, back ? (t < T.w0 ? LION.prowl(t + o.ph) : LION.gallop(t * 0.7 + o.ph)) : skid ? LION.roar((t - T.skid - i * 0.05) * 1.6) : LION.gallop(t * 1.25 + o.ph)); o.l.w.rotation.x = skid ? -0.12 * Math.sin(sm(T.skid, 18.4, t) * Math.PI) : 0; o.l.w.visible = t < T.m0; });
  F.dust.forEach((s, i) => { const o = lions[i % lions.length]; if (!o) return; const a = T.skid + (i % 12) * 0.05; const u = t - a; const vis = u > 0 && u < 1.6 && t < T.q0; s.material.opacity = vis ? 0.6 * (1 - u / 1.6) : 0; if (!vis) return; const z = lionZ(o, a); s.position.set(o.x + (H(i, 2) - 0.5) * 2, 0.3 + u * 0.8, z + 1.2 + u * 0.6); s.scale.setScalar(1 + u * 2.4); });
  updateFar(F, t, 1);
  crowds.S.forEach((G, k) => stampCrowdSlots(G.C, slotsOf(G, 8, (j, m) => { const d = 17.3 + (j % 4) * 0.08, c = MO.ease(d, d + 0.3, t); const p = MO.blend(MO.recoil(0.6, t + j), MO.cheer(t, j % 4, m), d, d + 0.3, t); const face = c > 0.5 ? 'grin' : 'worry';
    return { pose: { ...p, x: 0, z: 0, f: 1, yaw: Math.PI / 2, face, look: [0, 0] }, t: t + G.ph + j, face }; }, (q) => xform(q.x, F.h(q.x, q.z), q.z, Math.PI + (H(q.x, q.z) - 0.5) * 0.3, q.s, q.look.h))));
  // one ant on his shoe (BUT…)
  const a = F.ant; a.visible = t > T.but && t < T.m0; if (a.visible) { const u = t - T.but; a.position.set(SAV.hero[0] + 0.1 - u * 0.03, fx.S.h(SAV.hero[0], SAV.hero[1]) + 0.13, SAV.hero[1] - 0.14 + u * 0.04); a.rotation.set(0, Math.PI * 0.6 + Math.sin(t * 4) * 0.3, 0.15); }
  updateHero(t, 'S'); }

// ---------- Q: the scale ----------
function updateQ(t) { const F = fx.Q; const tip = sm(T.tip - 0.3, T.tip + 0.5, t); const bounce = (t > T.slamL ? Math.exp(-(t - T.slamL) * 4) * Math.sin((t - T.slamL) * 18) * 0.06 : 0) + (t > T.slamR ? Math.exp(-(t - T.slamR) * 4) * Math.sin((t - T.slamR) * 18) * 0.03 : 0);
  F.beam.rotation.z = 0.3 * tip + Math.sin(t * 1.3) * 0.02 * (1 - tip) + bounce + Math.sin(t * 6) * 0.01 * tip * (1 - sm(T.tip + 0.5, T.tip + 1.6, t)); F.pans.forEach((p) => (p.hang.rotation.z = -F.beam.rotation.z));
  const dl = sm(T.slamL - 0.45, T.slamL, t), dr = sm(T.slamR - 0.45, T.slamR, t); F.pans[0].load.position.y = -3.55 + (1 - dl) * (1 - dl) * 9; F.pans[1].load.position.y = -3.55 + (1 - dr) * (1 - dr) * 9; F.pans[0].load.visible = dl > 0; F.pans[1].load.visible = dr > 0;
  qLoad.L.forEach((b, i) => b.anim(b.name === 'cow_anim' ? CLIP.cowIdle : CLIP.henPeck, t * 1.2 + i)); qLoad.R.forEach((b, i) => b.anim(CLIP.lionRun, t > T.slamR && t < T.slamR + 0.9 ? LION.roar((t - T.slamR) * 1.4) : LION.prowl(t + i))); (qLoad.rats ?? []).forEach((r, i) => r.pose(t + i, { mode: 'gnaw' }));
  crowds.Q.forEach((G, k) => stampCrowdSlots(G.C, slotsOf(G, 6, (j, m) => ({ pose: { ...MO.cheer(t, (j + k) % 4, m), x: 0, z: 0, f: 1, yaw: Math.PI / 2, face: 'grin', look: [0, 0.3] }, t: t + k + j, face: 'grin' }), (q) => xform(q.x, 0.15, q.z, H(q.x, q.z) * 6, q.s, q.look.h)))); }

// ---------- M: macro ants ----------
const NEST = () => fx.M.nest; const SHOE = [0.6, -1.0];
function updateM(t) { const F = fx.M; const k = t - T.m0; const im = F.ants; const n = Math.min(3000, Math.floor(Math.max(0, k - 0.15) * 900)); im.count = 3000; const nest = NEST();
  for (let i = 0; i < 3000; i++) { if (i >= n) { im.setMatrixAt(i, ZERO); continue; } const ts = i / 900; const u = (k - 0.15 - ts) * (1.8 + H(i, 1) * 0.6); const spread = (H(i, 2) - 0.5) * (0.4 + u * 0.9) * (1 + k * 0.25); const L = Math.hypot(SHOE[0] - nest.x, SHOE[1] - nest.z);
    let x, y, z, yaw, pitch = 0; const dx = (SHOE[0] - nest.x) / L, dz = (SHOE[1] - nest.z) / L;
    if (u < L - 0.9 || H(i, 3) < 0.45) { const d = Math.min(u, L * (0.6 + H(i, 3) * 0.8)); x = nest.x + dx * d - dz * spread; z = nest.z + dz * d + dx * spread; y = 0.03; yaw = Math.atan2(-dz, dx) + Math.sin(t * 6 + i) * 0.25; if (u > L * (0.6 + H(i, 3) * 0.8)) { const w = u - L * (0.6 + H(i, 3) * 0.8); x += Math.cos(i) * w * 0.7; z += Math.sin(i) * w * 0.7; yaw = Math.atan2(-Math.sin(i), Math.cos(i)); } }
    else { const c = u - (L - 0.9); const a = H(i, 4) * 6.283; const r = 1.05; x = SHOE[0] + Math.cos(a) * r; z = SHOE[1] + Math.sin(a) * r * 0.75; y = Math.min(c * 0.9, 6.5); yaw = -a + Math.PI; pitch = y > 0.1 ? Math.PI / 2 : 0; if (y > 1.1) { x = SHOE[0] + Math.cos(a) * 0.55; z = SHOE[1] + Math.sin(a) * 0.5; } }
    EE.set(0, yaw, pitch, 'YXZ'); QQ.setFromEuler(EE); M4.compose(V1.set(x, y, z), QQ, SV.setScalar(0.24)); im.setMatrixAt(i, M4); }
  im.instanceMatrix.needsUpdate = true;
  // the giant hero foot: standing, then flinching (lifts the heel) as they climb
  const g = F.giant; F.giantW.position.set(SHOE[0] + 0.0, 0, SHOE[1] - 0.6); F.giantW.rotation.y = -Math.PI / 2 + 0.2; const fl = sm(32.4, 32.8, t); const gp = MO.idle(t, { seed: 5 }); g.pose({ ...gp, lR: [-0.05 + fl * 0.2, 0.05 + fl * 0.4 + Math.sin(t * 30) * 0.05 * fl, 0.05], roll: gp.roll - 0.08 * fl, x: 0, z: 0, f: 1, yaw: Math.PI / 2, face: 'worry' }, t); }

// ---------- B: bunker ----------
const LANDP = new THREE.Vector3();
function updateB(t) { const F = fx.B; const sl = sm(T.slam - 0.2, T.slam, t); F.hatch.rotation.x = -1.4 * (1 - sl) + (t > T.slam ? Math.exp(-(t - T.slam) * 8) * Math.sin((t - T.slam) * 40) * 0.04 : 0);
  const swing = Math.sin(t * 1.9) * (0.25 * Math.exp(-(t - T.slam) * 0.25)) + 0.04 * Math.sin(t * 3.1); F.bulbSw.rotation.set(swing * 0.4, 0, swing);
  const off = t > T.out ? (t < T.out + 0.35 ? (Math.sin(t * 60) > 0.2 ? 1 : 0) : 0) : 1; F.bulbL.intensity = 22 * off; F.bulbM.color.set(off ? '#fff2c0' : '#2a2620'); F.bulbG.material.opacity = off; F.hemi.intensity = 0.55 * off + 0.02;
  F.people.forEach((pp, i) => { const [x, z] = [[1.7, -0.2], [0.9, 0.55], [-0.2, -2.0]][i]; place(pp.w, x, 0, z, [-1.9, 2.8, 0.2][i]); const br = Math.sin(t * (1.4 + i * 0.17) + i * 2), fl = t > T.slam ? Math.exp(-(t - T.slam - i * 0.06) * 5) * (t > T.slam + i * 0.06 ? 1 : 0) : 0; const p = { ...POSE.sit, y: 0.68 + br * 0.007 + fl * 0.04, lL: [1.45, 1.5], lR: [1.4, 1.45], aL: [0.6 + br * 0.05 + fl * 1.2, 1.4 + fl * 0.4, 0.1 + fl * 0.3], aR: [0.5 + fl * 1.0, 1.3 + fl * 0.5, 0.1], lean: -0.05 + br * 0.03 - fl * 0.25, twist: 0.06 * Math.sin(t * 0.6 + i * 2), roll: 0.04 * Math.sin(t * 0.5 + i), turn: 0.25 * Math.sin(t * 0.37 + i * 1.7) + (t > T.land ? 0.3 : 0), tilt: fl * -0.2 };
    pp.r.pose({ ...p, x: 0, z: 0, f: 1, yaw: Math.PI / 2, face: t > T.land ? 'o' : t > 44.2 ? 'smile' : 'worry', look: [0, 0] }, t + i); });
  const h = updateHero(t, 'B'); heroW.updateMatrixWorld(true); const hl = hero.hands.L; LANDP.set(hl[0], hl[1] + 0.03, hl[2]); hero.g.localToWorld(LANDP); sets.B.worldToLocal(LANDP);
  // the mosquito: loops in from the hatch, circles, lands on his forearm
  const m = mosq; m.g.visible = t > 45.9 && t < T.e2; if (m.g.visible) { const u = sm(46.0, T.land, t); const st = new THREE.Vector3(0.2, 4.4, -3.0); const a = u * 7.5; const r = 1.4 * (1 - u);
    m.g.position.set(lerp(st.x, LANDP.x, u) + Math.cos(a) * r, lerp(st.y, LANDP.y + 0.03, u ** 0.8) + Math.sin(a * 1.3) * r * 0.4, lerp(st.z, LANDP.z, u) + Math.sin(a) * r); m.g.rotation.set(0.1, -a + Math.PI / 2, Math.sin(a) * 0.3 * (1 - u)); if (t > T.land) { m.g.position.copy(LANDP).add(V1.set(0, 0.03, 0)); m.g.rotation.set(-0.3, 0.6, 0); }
    m.flap(t, t > T.land ? 0.15 : 1); } }

// ---------- camera ----------
function followCam(cam, t, sh) {
  if (sh.follow === 'lions') { const lead = lions[2] ?? lions[0]; const z = lead ? lionZ(lead, t) : -20 + (t - T.s0) * 9; const k = sm(T.s0, T.reveal, t); cam.position.set(X('S', lerp(4.2, 2.4, k)), 1.25 + 0.04 * Math.sin(t * 13), z + lerp(-5.5, -4.2, k)); cam.lookAt(X('S', lerp(-0.5, 0, k)), lerp(1.1, 1.3, k), z + 6 + k * 8); }
  else if (sh.follow === 'hen') { const f = flappers[0]; if (f) { const [x, z] = henPos(f, t, f.x0); const y = fx.F.h(x, z); const k = sm(12.95, T.s0, t); cam.position.set(X('F', x + lerp(2.2, 1.5, k)), y + lerp(1.0, 0.7, k), z + lerp(3.0, 2.2, k)); cam.lookAt(X('F', x), y + 0.7 + k * 0.4, z); } }
  else if (sh.follow === 'buzz') { shotCamera(cam, [{ ...sh, follow: null }], t); if (mosq.g.visible && t < T.land) { mosq.g.getWorldPosition(V1); const k = 0.35; V2.set(X('B', -0.4), 1.2, 0.2).lerp(V1, k); cam.lookAt(V2); } else if (t >= T.land) { V2.copy(LANDP); V2.x += OFF.B; hero.head.getWorldPosition(V1); V2.lerp(V1, 0.45); const k = sm(T.land - 0.3, T.land + 0.5, t); cam.position.lerp(V1.copy(V2).add(SV.set(0.7, 0.15, 1.0)), k * 0.7); cam.lookAt(V2); } }
  cam.fov = sh.fov ?? 45; cam.updateProjectionMatrix(); }
const nz = (t, s) => Math.sin(t * 0.53 + s) * 0.5 + Math.sin(t * 1.37 + s * 2.1) * 0.3 + Math.sin(t * 3.1 + s * 3.7) * 0.14;
const HITS = [[T.hiss, 0.55], [T.bark, 0.3], [T.burst, 0.45], [T.crash, 0.55], [T.skid, 0.3], [T.slamL, 0.5], [T.slamR, 0.25], [T.tip, 0.3], [T.but, 0.4], [T.cut, 0.4], [T.fall, 0.55], [T.slam, 0.6], [T.land, 0.2]];
const PUNCH = [[T.hiss, 3.0], [T.black + 0.1, 1.2], [T.turn, 1.0], [T.burst, 1.2], [T.tip, 1.2], [T.but, 1.6], [T.land, 1.6], [T.e2 + 0.3, 1.5]];
function setCam(cam, sh, t) { if (sh.follow) followCam(cam, t, sh); else shotCamera(cam, [sh], t);
  const a = sh.set === 'M' ? 0.006 : sh.set === 'B' ? 0.008 : 0.014; cam.position.x += nz(t, 0) * a; cam.position.y += nz(t, 4) * a * 0.6; cam.position.z += nz(t, 9) * a * 0.5; cam.updateMatrixWorld();
  let e = 0; for (const [t0, m] of HITS) if (t > t0) e += m * Math.exp(-(t - t0) * 4.5); if (sh.set === 'S' && t < T.reveal) e += 0.1;
  if (e > 0.002) { cam.rotateZ(Math.sin(t * 31) * 0.016 * e); cam.rotateX(Math.cos(t * 23) * 0.012 * e); }
  const punch = PUNCH.reduce((s, [t0, m]) => s + (t > t0 && t < t0 + 0.6 ? 0.5 * m * Math.exp(-(t - t0) * 6) * Math.sin(Math.min(1, (t - t0) * 14) * Math.PI / 2) : 0), 0);
  cam.fov -= punch; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1]; const on = !!prev && !cur.cont && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1, i }; }
const FOG = { C: ['#f0b893', 90, 520], F: ['#d4e8f8', 60, 380], S: ['#f2d8b4', 50, 420], Q: ['#0a1430', 40, 160], M: ['#cfe8c8', 14, 60], B: ['#0a0a0c', 6, 30] };
let curT = 0;
function showSet(s) { for (const [k, g] of Object.entries(sets)) g.visible = k === s; const f = s === 'C' && curT > 40 ? ['#0c1024', 60, 420] : FOG[s]; ctx.scene.background = s === 'E' ? new THREE.Color('#000000') : s === 'B' ? new THREE.Color('#050506') : null;
  if (f) { if (!ctx.scene.fog) ctx.scene.fog = new THREE.Fog(f[0], f[1], f[2]); ctx.scene.fog.color.set(f[0]); ctx.scene.fog.near = f[1]; ctx.scene.fog.far = f[2]; } else ctx.scene.fog = null; }
const UPD = { C: updateC, E: updateE, F: updateF, S: updateS, Q: updateQ, M: updateM, B: updateB };
function updSet(s, t) { showSet(s); UPD[s](t); }
export function update(t) { curT = t; const tr = trans(t); setCam(ctx.camera, tr.cur, t); updSet(tr.cur.set, t);
  let dinoAt = null; if (trex && trex.w.visible) { trex.w.getWorldPosition(V1); V1.y += 1.0; dinoAt = toPx(ctx.camera, V1); }
  updateHud(t, { T, dinoAt }); }
function postFx(t, s) { const o = { lens: [0, 0, 0, 0], lens2: [0, 0, 0, 0], shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.14, threshold: 0.9, vig: 0.3, sat: 1.06 };
  for (const [t0, a] of [[T.hiss, 0.03], [T.burst, 0.015], [T.crash, 0.02], [T.slamL, 0.02], [T.but, 0.02], [T.fall, 0.02], [T.land, 0.015]]) if (t > t0 && t < t0 + 0.8) o.shock = [0.5, 0.55, (t - t0) * 0.9, a * (1 - sm(t0, t0 + 0.8, t))];
  if (s === 'E') { o.bloom = 0.35; o.threshold = 0.6; o.vig = 0.5; } if (s === 'B') { o.vig = 0.55; o.bloom = 0.22; } if (s === 'C' && t > 40) { o.vig = 0.45; o.bloom = 0.25; o.threshold = 0.7; }
  if (t > T.hiss && t < T.black) { o.ca = 0.005; o.sat = 1.15; }
  return o; }
export function render(c, t) { const { renderer, scene, camera } = c; const tr = trans(t); let drawB = null;
  if (tr.on) { const tp = tr.prev.end - 1e-3; setCam(camB, tr.prev, tp); camB.far = 5000; camB.updateProjectionMatrix(); drawB = () => { updSet(tr.prev.set, tp); renderer.render(scene, camB); updSet(tr.cur.set, t); }; }
  post.frame({ drawA: () => { showSet(tr.cur.set); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...postFx(t, tr.cur.set) }); }
