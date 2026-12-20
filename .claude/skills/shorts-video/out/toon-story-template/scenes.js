// TOON STORY TEMPLATE @ L13 (all levels in one): three.js `webgl_materials_toon` look (MeshToonMaterial + banded gradientMap +
// OutlineEffect ink) on the story props, inside the L11 world (sky dome + sun, terrain, bending grass, forest, lake) with
// the L11 HD hero + a white extra with a look, an L10 real animated animal, L11 post (bloom, cut blur, grade) and the
// L13 impact kit (hit-stop, flash, shake, ground rings) + pacing check. 3 beats: HOOK (0-3) -> TRY/FAIL (3-8) -> PAYOFF (8-15).
// Copy this folder, swap buildWorld's props, the story object (apple) and the beat keys. Story here: "The last apple".
import * as THREE from 'three';
import { toonMat, makeOutline, noOutline } from '/engine/kit/toonfx.js';
import { makeSky } from '/engine/kit/sky.js';
import { makeLand, valley, grass, flowers, rocks, forest, lake, distPath } from '/engine/kit/land.js';
import { makeStickManHD } from '/engine/kit/hero.js';
import { emoTrack, chatter } from '/engine/kit/emote.js';
import { ACT, moveAlong, poseTrack, springStep } from '/engine/kit/anim.js';
import { addLooks, pickLook, applyLook } from '/engine/kit/looks.js';
import { loadAnimated } from '/engine/kit/models.js';
import { makePost } from '/engine/kit/post.js';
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
let palXZ = [0, 0], hero, pal, bird, apple, stem, fx, flash, post, sky, L, rings = [];
const STEM_TOP = 3.08;
const BIRD_YAW = 0;   // model forward-axis offset
const V = new THREE.Vector3(), V2 = new THREE.Vector3(), APPLE0 = new THREE.Vector3();

// ---------- set: L11 world (sky dome + sun, terrain, 70k bending grass, flowers, rocks, forest, lake) + toon hero props ----------
const LAKE = { x: -5, z: -17, r: 9, rx: 12, rz: 6.5, y: -1.0, depth: 2.2 };
const PAL_IN = [-4.8, -4.0], PAL = [-1.3, -1.2], BIRD0 = [-0.25, 1.05], BIRD1 = [-4.5, 4.5];   // white extra + cat (licks a paw, bolts at the first landing)
const base = valley({ flat: 26, hills: 2.0, mount: 110 });
function buildWorld(scene, renderer) {
  sky = makeSky(THREE, scene, renderer, { preset: 'day', shadowSize: 12 }); noOutline(sky.dome);
  L = makeLand(THREE, { height: base, lakes: [LAKE], flats: [{ x: 0, z: 0, r: 8, y: 0, blend: 7 }] });
  const wg = new THREE.Group(); wg.add(L.terrain);
  const inLake = (x, z) => Math.hypot((x - LAKE.x) / LAKE.rx, (z - LAKE.z) / LAKE.rz) < 1.15;
  const open = (x, z) => !inLake(x, z) && Math.hypot(x - TREE[0], z - TREE[1]) > 0.45;
  const lawn = (x, z) => distPath(x, z, [[-0.6, 0.6], [-0.6, 7]]) < 2.4 || distPath(x, z, [BIRD0, BIRD1]) < 0.6;   // cleared patch: feet + cat stay visible
  wg.add(grass(THREE, L, { n: 70000, area: [-22, 22, -24, 16], keep: (x, z) => open(x, z) && !lawn(x, z) }).mesh);
  wg.add(flowers(THREE, L, { n: 1800, area: [-22, 22, -24, 16], keep: (x, z) => open(x, z) && !lawn(x, z) }));
  wg.add(rocks(THREE, L, { n: 45, area: [-30, 30, -30, 30], keep: (x, z) => open(x, z) && Math.hypot(x, z) > 3 }));
  const trees = []; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 320; i++) { const a = r() * 6.28, d = 11 + r() * 110, x = Math.cos(a) * d, z = Math.sin(a) * d; if (inLake(x, z) || Math.hypot(x - 3, z - 5) < 9) continue;
    trees.push([x, z, d > 55 ? 'pine' : ['oak', 'birch', 'oak', 'bush', 'pine'][i % 5], 0.8 + r() * 0.5]); }
  wg.add(forest(THREE, L, trees)); wg.add(lake(THREE, L, sky, LAKE));
  scene.add(wg); noOutline(wg);                                     // realistic world: no OutlineEffect (instanced/shader meshes)
  // hero prop: toon apple tree (gradient-map toon + OutlineEffect ink) so the story object pops off the realistic world
  const M = (c, o) => toonMat(THREE, c, o), g = new THREE.Group(); g.position.set(TREE[0], 0, TREE[1]); const lift = 1.25;
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.26, 2.2 + lift, 12), M('#8a5a36')); tr.position.y = (2.2 + lift) / 2; tr.castShadow = true; g.add(tr);
  for (const [cx, cy, cz, rr] of [[0, 3.0, 0, 1.25], [-0.75, 2.6, 0.2, 0.85], [0.7, 2.7, -0.2, 0.9], [0.1, 3.7, 0.1, 0.8]]) {
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(rr, 2), M('#4fae3c')); b.position.set(cx, cy + lift, cz); b.castShadow = true; g.add(b); }
  scene.add(g);
}

export async function setup({ scene, renderer, camera }) {
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  camera.near = 0.05; camera.far = 6000; camera.updateProjectionMatrix();
  buildWorld(scene, renderer);
  hero = makeStickManHD(THREE, { seed: 1 }); scene.add(hero.g); noOutline(hero.g);            // HD rig draws its own ink
  pal = makeStickManHD(THREE, { skin: '#f3f1ec', seed: 5, iris: '#3a5a2a', iris2: '#7a9a4a' }); const lk = pickLook(22); applyLook(addLooks(THREE, pal), lk); pal.h = lk.h; scene.add(pal.g); noOutline(pal.g);
  for (const c of [hero, pal]) c.g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  bird = await loadAnimated(THREE, 'cat_sphynx', { size: 0.62, edge: 0.005, fitClip: 'Cat_Idle' }); scene.add(bird.g); noOutline(bird.g);   // L10: real animated animal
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
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 1.0, radius: 0.5 });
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
  pose(ta); hero.g.updateMatrixWorld(true); palPose(ta); birdPose(ta); rings.forEach((r) => r.update(t)); flash.update(t, [GRAB]);
  // apple: hangs from the branch on a stem until grabbed, then rides the right hand (nothing floats)
  if (ta < GRAB) apple.position.copy(APPLE0); else { hero.handRigs.R.g.getWorldPosition(apple.position); apple.position.y += 0.1; }
  stem.visible = ta < GRAB; if (stem.visible) { const top = V2.set(APPLE0.x, STEM_TOP, APPLE0.z); V.copy(top).add(APPLE0).multiplyScalar(0.5); stem.position.copy(V); stem.scale.y = top.y - APPLE0.y - 0.1; }
  const A = APPLE0;
  if (t < B1) camKeys(camera, [[[A.x + 0.6, A.y - 0.3, A.z + 1.3], [A.x, A.y + 0.12, A.z]], [[A.x + 1.3, A.y - 0.8, A.z + 3.0], [A.x - 0.3, A.y - 0.6, A.z - 0.2]], [[HX + 1.0, 1.05, HZ + 5.0], [HX - 0.6, 1.5, HZ - 0.4]]], t / B1, 40);   // low angle up at the apple (extra stays out), ends with hero + extra side by side
  else if (t < B2) camKeys(camera, [[[HX - 0.4, 0.9, HZ + 5.4], [HX - 0.5, 1.35, HZ - 0.4]], [[HX - 1.3, 1.05, HZ + 4.8], [HX - 0.6, 1.5, HZ - 0.4]]], (t - B1) / (B2 - B1), 42);   // hero + laughing extra stacked in depth, pigeon in front
  else if (t < B3) camKeys(camera, [[[HX - 1.8, 0.6, HZ + 3.6], [HX + 0.4, 1.9, HZ]], [[HX - 0.8, 0.5, HZ + 3.0], [HX + 0.5, 2.3, HZ]], [[HX + 0.6, 0.9, HZ + 3.4], [HX + 0.3, 1.7, HZ]]], (t - B2) / (B3 - B2), 46);
  else { const u = (t - B3) / (duration - B3), a = 1.75 + u * 1.0, r = 4.6 + u * 6, lx = -0.65 * (1 - u), lz = -0.6 * (1 - u);   // payoff orbit from the side that separates hero + extra, then pull-back
    camKeys(camera, [[[HX + Math.cos(a) * r, 1.2 + u * 4, HZ + Math.sin(a) * r], [HX + lx, 1.3, HZ + lz]], [[HX + Math.cos(a) * r, 1.2 + u * 4, HZ + Math.sin(a) * r], [HX + lx, 1.3, HZ + lz]]], 0.5, 44); }
  shakeCam(t, camera);
  L.tick(t, [[HX, HZ, 0.6], [palXZ[0], palXZ[1], 0.55], [bird.g.position.x, bird.g.position.z, 0.25]]);
  sky.update(t, camera, V.set(HX, 0, HZ));
}

// white extra: watches, laughs at the miss, holds breath on the big jump, cheers the grab (spring-blended acting)
function palPose(t) {
  const p = poseTrack([[0, (tt) => ACT.idleHD(tt, { seed: 6 })], [LAND[0] - 0.1, (tt) => ACT.laugh(tt, { seed: 2 })], [FP + 1.4, (tt) => ACT.idleHD(tt, { seed: 6 })],
    [GRAB + 0.15, (tt) => ACT.celebrate(tt, { seed: 3 })]], t, { w: 12, z: 0.8 });
  const emo = emoTrack([[0, 'smile'], [LAND[0], 'laugh'], [FP + 1.4, 'worried'], [GRAB + 0.1, 'excited']], t);
  pal.pose({ ...p, x: 0, z: 0, emo, talk: t > LAND[0] && t < FP + 1.2 ? chatter(t, 5, 0.8) : 0, yaw: 0.3, gaze: [0.3, t < B3 ? 0.35 : 0] }, t);
  // walks in during the hook (off frame at first), then turns to watch
  const mm = moveAlong(t, [PAL_IN, PAL], { speed: 1.3, t0: 0, seed: 4 }), k = springStep(t - 3.3, 6, 1), w = 1 - k;
  const q = w > 0.01 ? { ...p, ...Object.fromEntries(['lL', 'lR', 'aL', 'aR', 'lean', 'hip', 'roll', 'y'].map((n) => [n, mm.pose[n] ?? p[n]])) } : p;
  if (w > 0.01) pal.pose({ ...q, x: 0, z: 0, emo, yaw: 0.3 * k, gaze: [0.3 * k, 0.2] }, t);
  pal.g.position.set(mm.x, (q.y ?? 0) * pal.h, mm.z); pal.g.rotation.y = (mm.yaw - Math.PI / 2) * w + 0.1 * k; pal.g.scale.multiplyScalar(pal.h); palXZ = [mm.x, mm.z];
}
// cat: licks a paw by his feet, startles at the first landing and gallops off (always on the ground)
function birdPose(t) {
  const m = moveAlong(t, [BIRD0, BIRD1], { speed: 3.2, t0: LAND[0] + 0.05, acc: 0.25 });
  bird.g.position.set(m.x, 0, m.z); bird.g.rotation.y = t < LAND[0] ? Math.atan2(HX - BIRD0[0], HZ - BIRD0[1]) + BIRD_YAW : Math.atan2(BIRD1[0] - BIRD0[0], BIRD1[1] - BIRD0[1]) + BIRD_YAW;
  if (t < LAND[0]) bird.play('Cat_Lick_Paw', t); else if (!m.done) bird.play('Cat_Gallop_Run', t, { speed: 1.2 }); else bird.play('Cat_Idle', t);
}

// low-frequency shake on touch-downs and the grab (after the camera is placed)
function shakeCam(t, camera) { shake(camera, t, [[LAND[0], 0.6], [LAND[1], 1], [GRAB, 0.5]], { amp: 0.04 }); }
export function render(ctx, t) {
  const cutB = [B1, B2, B3].reduce((b, c) => Math.max(b, Math.exp(-Math.abs(t - c) * 14) * 0.09), 0);   // zoom-blur through each cut
  post.frame({ drawA: () => fx.render(ctx.scene, ctx.camera), blur: cutB, vig: 0.28, sat: 1.1 });
}
