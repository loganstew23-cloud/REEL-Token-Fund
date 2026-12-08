// TOON STORY TEMPLATE — three.js official `webgl_materials_toon` look (MeshToonMaterial + banded gradientMap +
// OutlineEffect ink) wrapped in a reusable 3-beat short: HOOK (0-3) -> TRY/FAIL (3-8) -> PAYOFF (8-15).
// Copy this folder, swap the set (buildIsland), the prop (apple) and the beat keys. Story here: "The last apple".
import * as THREE from 'three';
import { toonMat, makeOutline, noOutline, toonLights } from '/engine/kit/toonfx.js';
import { skyGradient } from '/engine/kit/toon.js';
import { makeStickManHD } from '/engine/kit/hero.js';
import { emoTrack } from '/engine/kit/emote.js';
import { ACT, springStep } from '/engine/kit/anim.js';
import { hitStop, shake, makeFlash, makeRing } from '/engine/kit/impact.js';

export const duration = 15;
export const fps = 30;
export const subframes = 2;
// Voice script (record with tags, captions use the text): [curious] [determined] [frustrated] [triumphant]
export const vo = [
  { t: 0.2, text: 'One apple left on the whole island.' },
  { t: 3.3, text: 'Bob jumps… not even close.' },
  { t: 7.9, text: 'Full send. Got it!' },
  { t: 11.6, text: 'Best apple ever.' },
];
const B1 = 3.0, J1 = 3.6, B2 = 8.0, J2 = 8.6, B3 = 11.2;   // beats + jump starts
const D = (a, b) => ({ start: a, end: b, move: 'drone', from: { pos: [0, 2, 3], look: [0, 1.6, 0] }, to: { pos: [0, 2.1, 3], look: [0, 1.6, 0] } });
const W = (c) => ({ start: c - 0.12, end: c + 0.12, move: 'swoosh', from: { pos: [0, 2, 3], look: [0, 1.6, 0] }, to: { pos: [0.1, 2, 3], look: [0, 1.6, 0] } });
export const shots = [D(0, B1 - 0.12), W(B1), D(B1 + 0.12, B2 - 0.12), W(B2), D(B2 + 0.12, B3 - 0.12), W(B3), D(B3 + 0.12, duration)];

const HX = 0, HZ = 0, FACE = Math.atan2(0.55, 1) - 0.75;   // hero spot + facing (rotation.y; face = ry + 0.75 -> 3/4 to camera)
const TREE = [1.15, -0.55];                      // apple tree trunk (x, z)
const GRAB = J2 + 0.28 + 0.55 * 0.5;            // apex of jump 2 (anticipation 0.28 + half the air time)
const LAND = [J1 + 0.83, J2 + 0.83];             // touch-downs (jump: 0.28 crouch + 0.55 air)
const FP = 5.5;                                   // shrug after the miss
export const beats = [J1, LAND[0], FP + 0.3, GRAB, B3 + 1.5]; // pacing check: payoffs inside long shots
let hero, apple, stem, fx, lights, flash, rings = [];
const STEM_TOP = 3.08;
const V = new THREE.Vector3(), V2 = new THREE.Vector3(), APPLE0 = new THREE.Vector3();

// ---------- set: toon island (every mesh uses the example's gradient-map material) ----------
function hs(i, s = 0) { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); }
function buildIsland(scene) {
  const M = (c, o) => toonMat(THREE, c, o);
  const ground = new THREE.Mesh(new THREE.CylinderGeometry(14, 15.5, 1.2, 48), [M('#7cc95a'), M('#7cc95a'), M('#c9a36a')]);
  ground.position.y = -0.6; ground.receiveShadow = true; scene.add(ground);
  const sand = new THREE.Mesh(new THREE.CylinderGeometry(15.6, 16.4, 0.9, 48), M('#f0d79a', { outline: false })); sand.position.y = -0.75; sand.receiveShadow = true; scene.add(sand);
  const sea = new THREE.Mesh(new THREE.CircleGeometry(400, 64), M('#3fa9dd', { bands: 2, outline: false })); sea.rotation.x = -Math.PI / 2; sea.position.y = -0.95; scene.add(sea);
  const tree = (x, z, s, appleTree = false) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); const lift = appleTree ? 1.25 : 0;
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.24, 2.2 + lift, 10), M('#8a5a36')); tr.position.y = (2.2 + lift) / 2; tr.castShadow = true; g.add(tr);
    const crown = [[0, 3.0, 0, 1.25], [-0.75, 2.6, 0.2, 0.85], [0.7, 2.7, -0.2, 0.9], [0.1, 3.7, 0.1, 0.8]];
    for (const [cx, cy, cz, r] of crown) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), M(appleTree ? '#4fae3c' : '#5cb848')); b.position.set(cx, cy + lift, cz); b.castShadow = true; g.add(b); }
    scene.add(g); return g; };
  tree(TREE[0], TREE[1], 1, true);
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2 + 0.4, r = 7 + hs(i, 1) * 5; tree(Math.cos(a) * r, Math.sin(a) * r - 2, 0.8 + hs(i, 2) * 0.5); }
  for (let i = 0; i < 12; i++) { const a = hs(i, 5) * Math.PI * 2, r = 3 + hs(i, 6) * 9, s = 0.2 + hs(i, 7) * 0.45;
    const rk = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), M('#9aa3ad')); rk.position.set(Math.cos(a) * r, s * 0.55, Math.sin(a) * r); rk.rotation.set(hs(i, 8) * 3, hs(i, 9) * 3, 0); rk.castShadow = rk.receiveShadow = true; scene.add(rk); }
  for (let i = 0; i < 26; i++) { const a = hs(i, 11) * Math.PI * 2, r = 2 + hs(i, 12) * 11;   // flowers sit on the grass (stem + head)
    const f = new THREE.Group(); f.position.set(Math.cos(a) * r, 0, Math.sin(a) * r);
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.25, 5), M('#3e8a2e', { outline: false })); st.position.y = 0.125; f.add(st);
    const hd = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), M(['#ff6b8b', '#ffd34d', '#ffffff', '#b57cff'][i % 4])); hd.position.y = 0.27; f.add(hd); scene.add(f); }
  for (let i = 0; i < 5; i++) { const c = new THREE.Group(); c.position.set(-30 + i * 15, 18 + hs(i, 21) * 6, -45 - hs(i, 22) * 20);   // sky clouds (far, no outline)
    for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.SphereGeometry(2.2 + hs(k, i) * 1.4, 14, 10), M('#ffffff', { bands: 2, outline: false })); b.position.set(k * 2.6 - 4, hs(k, i + 3) * 1.2, 0); c.add(b); }
    scene.add(c); }
}

export function setup({ scene, renderer, camera }) {
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.NoToneMapping;
  scene.background = skyGradient(THREE, '#3d9cf0', '#9ad6ff', '#fff3d6');
  lights = toonLights(THREE, scene, { ambient: 1.1, key: 2.4, r: 10, h: 9, speed: 0.04, target: [HX, 1, HZ] });
  buildIsland(scene);
  hero = makeStickManHD(THREE); scene.add(hero.g); noOutline(hero.g);            // HD rig draws its own ink
  hero.g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  apple = new THREE.Group(); const ap = new THREE.Mesh(new THREE.SphereGeometry(0.13, 18, 14), toonMat(THREE, '#e5322d'));
  ap.scale.set(1, 0.92, 1); ap.castShadow = true; apple.add(ap);
  const lf = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), toonMat(THREE, '#4caf3a')); lf.scale.set(1, 0.3, 0.55); lf.position.set(0.05, 0.14, 0); apple.add(lf);
  scene.add(apple);
  // place the apple exactly where the hand peaks on jump 2 (pure: evaluate the pose once)
  pose(GRAB); hero.g.updateMatrixWorld(true); hero.handRigs.R.g.getWorldPosition(APPLE0); APPLE0.y += 0.12;
  stem = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 5), toonMat(THREE, '#6b4a2a')); scene.add(stem);
  // branch from the trunk out over the apple (the stem hangs from its tip)
  const b0 = new THREE.Vector3(TREE[0], 3.0, TREE[1]), b1 = new THREE.Vector3(APPLE0.x, STEM_TOP, APPLE0.z), bl = b0.distanceTo(b1) + 0.1;
  const br = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.07, bl, 7), toonMat(THREE, '#8a5a36')); br.position.copy(b0).add(b1).multiplyScalar(0.5);
  br.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b1.clone().sub(b0).normalize()); br.castShadow = true; scene.add(br);
  fx = makeOutline(renderer, { thickness: 0.0045 });
  scene.add(camera); flash = makeFlash(THREE, camera, { max: 0.35 });
  rings = LAND.map((tl) => makeRing(THREE, scene, HX, 0, HZ, tl, { r: 1.2 }));
  camera.near = 0.05; camera.far = 600;
}

function pose(t) {
  let p;
  if (t < J1) p = ACT.idleHD(t, { seed: 2 });
  else if (t < J1 + 1.6) p = ACT.jump(t - J1, { h: 0.3 });
  else if (t < J2) p = t > FP ? ACT.shrug(t - FP, { seed: 2, dur: 1.5 }) : ACT.idleHD(t, { seed: 2 });   // miss -> big shrug at camera (fills the mid gap)
  else if (t < B3) p = ACT.jump(t - J2, { h: 0.75 });
  else p = ACT.celebrate(t - B3, { seed: 1 });
  const fr = springStep(t - (J1 + 1.0), 10, 0.7) - springStep(t - (J2 - 0.4), 10, 0.7);   // frustrated slump between jumps
  if (fr > 0.01) { const s = ACT.idleHD(t, { seed: 4 }); s.lean = 0.18; s.tilt = -0.12; p = { ...p, lean: (p.lean ?? 0) * (1 - fr) + s.lean * fr, tilt: (p.tilt ?? 0) * (1 - fr) + s.tilt * fr }; }
  const fw = springStep(t - FP, 9, 0.8) - springStep(t - (FP + 1.5), 9, 0.8);   // looks down to camera for the shrug
  const up = (t < B3 ? 0.65 : 0.1) * (1 - fw) - 0.3 * fw;
  p = { ...p, x: 0, z: 0, gaze: [0, up], cock: (t < B3 ? -0.25 : 0) * (1 - fw) + (p.cock ?? 0) * fw,
    emo: emoTrack([[0, 'thinking'], [J1 + 0.9, 'sad'], [J2 - 0.5, 'determined'], [GRAB + 0.1, 'happy'], [B3, 'excited']], t) };
  hero.pose(p, t); hero.g.position.set(HX, p.y ?? 0, HZ); hero.g.rotation.y = FACE;
}

function camKeys(cam, keys, u, fov = 45) { const pts = keys.map((k) => new THREE.Vector3(...k[0])), lks = keys.map((k) => new THREE.Vector3(...k[1]));
  const e = u * u * (3 - 2 * u); cam.position.copy(new THREE.CatmullRomCurve3(pts, false, 'centripetal').getPoint(e)); cam.lookAt(new THREE.CatmullRomCurve3(lks, false, 'centripetal').getPoint(e));
  cam.fov = fov; cam.updateProjectionMatrix(); }

export function update(t, { camera }) {
  const ta = hitStop(t, [GRAB], { hold: 0.09, catchUp: 0.3 });    // freeze on the grab, catch up (sync kept)
  lights.update(t); pose(ta); hero.g.updateMatrixWorld(true); rings.forEach((r) => r.update(t)); flash.update(t, [GRAB]);
  // apple: hangs from the branch on a stem until grabbed, then rides the right hand (nothing floats)
  if (ta < GRAB) apple.position.copy(APPLE0); else { hero.handRigs.R.g.getWorldPosition(apple.position); apple.position.y += 0.1; }
  stem.visible = ta < GRAB; if (stem.visible) { const top = V2.set(APPLE0.x, STEM_TOP, APPLE0.z); V.copy(top).add(APPLE0).multiplyScalar(0.5); stem.position.copy(V); stem.scale.y = top.y - APPLE0.y - 0.1; }
  const A = APPLE0;
  if (t < B1) camKeys(camera, [[[A.x + 0.5, A.y - 0.1, A.z + 1.4], [A.x, A.y, A.z]], [[A.x + 1.6, A.y - 0.9, A.z + 3.0], [A.x - 0.1, A.y - 0.7, A.z]], [[HX + 2.6, 1.3, HZ + 4.6], [HX + 0.3, 1.6, HZ]]], t / B1, 40);
  else if (t < B2) camKeys(camera, [[[HX + 3.4, 1.0, HZ + 4.2], [HX + 0.3, 1.5, HZ]], [[HX + 2.2, 0.9, HZ + 4.8], [HX + 0.3, 1.7, HZ]]], (t - B1) / (B2 - B1), 42);
  else if (t < B3) camKeys(camera, [[[HX - 1.8, 0.6, HZ + 3.6], [HX + 0.4, 1.9, HZ]], [[HX - 0.8, 0.5, HZ + 3.0], [HX + 0.5, 2.3, HZ]], [[HX + 0.6, 0.9, HZ + 3.4], [HX + 0.3, 1.7, HZ]]], (t - B2) / (B3 - B2), 46);
  else { const u = (t - B3) / (duration - B3), a = 0.9 + u * 1.3, r = 3.6 + u * 6;   // payoff orbit + pull-back to reveal the island
    camKeys(camera, [[[HX + Math.cos(a) * r, 1.2 + u * 4, HZ + Math.sin(a) * r], [HX, 1.3, HZ]], [[HX + Math.cos(a) * r, 1.2 + u * 4, HZ + Math.sin(a) * r], [HX, 1.3, HZ]]], 0.5, 44); }
  shakeCam(t, camera);
}

// low-frequency shake on touch-downs and the grab (after the camera is placed)
function shakeCam(t, camera) { shake(camera, t, [[LAND[0], 0.6], [LAND[1], 1], [GRAB, 0.5]], { amp: 0.04 }); }
export function render({ scene, camera, renderer }) { renderer.render(scene, camera); fx.renderOutline(scene, camera); }
