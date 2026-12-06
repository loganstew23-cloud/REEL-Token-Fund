// What If You Got Swallowed by a Whale? — Stick Man L9 standard: toon cast in realistic sea/sky sets, POV-swallow hook,
// orbit/push cameras + drift, iris + whoosh on every cut, diagram stat panels, expressive faces, post bloom/grade/shock.
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { toon, outline } from '/engine/kit/toon.js';
import { buildUnderwater, waterGradient, makeWhale, SPERM, BLUE, HUMPBACK, makeSquid, buildStomach, buildSurface, buildMouth, addMask, makeLobster, sm, H } from '/engine/kit/sea.js';
import { shotCamera } from '/engine/camera.js';
import { makePost, screenOf } from '/engine/kit/post.js';
import { makeDiagram, toPx, fmt, C as DC } from '/engine/kit/diagram.js';

export const duration = 57.1;
export const vo = [];
const lerp = (a, b, k) => a + (b - a) * k;
const kf = (t, K) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const k = sm(K[i - 1][0], K[i][0], t); return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * k; } return K[K.length - 1][1]; };

// sets: U underwater (origin), S stomach (x +1000), O ocean surface (x -1000), M blue whale mouth (x +2000)
const SX = 1000, OX = -1000, MX = 2000;
const LB = 60, LS = -60, LD = -260, LH = 100;
const P = (x, y, z, lx, ly, lz = 0) => ({ pos: [x, y, z], look: [lx, ly, lz] });
export const shots = [
  { set: 'U', start: 0, end: 3.0, move: 'push', fov: 56, from: P(0, 0, 0, 0, 0, 0), track: 'hook' },
  { set: 'U', start: 3.0, end: 7.6, move: 'orbit', fov: 50, from: P(LB + 3.6, -0.5, 13.8, LB, 1.0, 0), to: P(LB + 0.6, -0.1, 11.3, LB, 1.3, 0) },
  { set: 'M', start: 7.6, end: 10.5, move: 'push', fov: 58, from: P(MX + 0.6, 0.75, 2.4, MX - 4.9, -0.3, 0), to: P(MX - 2.6, 0.4, 1.9, MX - 5.4, -0.4, 0) },
  { set: 'U', start: 10.5, end: 14.0, move: 'orbit', fov: 55, from: P(LS + 11.6, -2.1, 13.8, LS + 8.3, -3.3, 0), to: P(LS + 9.8, -2.6, 11.5, LS + 8.1, -3.3, 0) },
  { set: 'U', start: 14.0, end: 16.4, move: 'push', fov: 50, from: P(LS + 13.6, -1.5, 7.7, LS + 9, -2.6, 0.4), to: P(LS + 12.3, -1.9, 6.0, LS + 9, -2.7, 0.4) },
  { set: 'S', start: 16.4, end: 17.4, move: 'push', fov: 60, from: P(0, 0, 0, 0, 0, 0), track: 'slide' },
  { set: 'S', start: 17.4, end: 21.6, move: 'push', fov: 55, from: P(SX + 0.6, -1.5, 4.4, SX, -2.5, 0), to: P(SX + 0.3, -1.9, 3.3, SX, -2.4, 0) },
  { set: 'S', start: 21.6, end: 24.0, move: 'orbit', fov: 58, from: P(SX + 1.7, -1.3, 4.1, SX, -2.4, -0.5), to: P(SX - 1.1, -1.3, 4.3, SX, -2.4, -0.5) },
  { set: 'S', start: 24.0, end: 27.3, move: 'push', fov: 60, from: P(SX + 0.2, -1.2, 4.4, SX, -2.4, -0.5), to: P(SX + 0.1, -1.6, 3.5, SX, -2.5, -0.5) },
  { set: 'S', start: 27.3, end: 31.3, move: 'push', fov: 55, from: P(SX + 29.25, 0.5, 5.75, SX + 27.9, -0.35, 0.9), to: P(SX + 28.9, 0.4, 5.2, SX + 27.9, -0.25, 1.0) },
  { set: 'U', start: 31.3, end: 36.4, move: 'push', fov: 55, from: P(0, 0, 0, 0, 0, 0), track: 'dive' },
  { set: 'S', start: 36.4, end: 40.6, move: 'push', fov: 55, from: P(SX + 0.6, -2.0, 3.9, SX, -2.6, 0), to: P(SX + 0.35, -2.25, 2.95, SX, -2.6, 0) },
  { set: 'U', start: 40.6, end: 44.8, move: 'push', fov: 55, from: P(LH + 9, 9.3, 10.5, LH + 2.6, 15.6, 0), to: P(LH + 6.2, 10.5, 7.6, LH + 2.6, 16.4, 0) },
  { set: 'O', start: 44.8, end: 47.9, move: 'orbit', fov: 50, from: P(OX - 2.5, 3.6, 18.5, OX + 0.8, 2.4, 0), to: P(OX + 2.6, 1.6, 15, OX + 1.2, 2.6, 0) },
  { set: 'O', start: 47.9, end: 49.6, move: 'push', fov: 48, from: P(OX + 4.8, 1.3, 8.6, OX + 3.5, 0.4, 1.5), to: P(OX + 4.0, 0.95, 6.9, OX + 3.5, 0.35, 1.5) },
  { set: 'U', start: 49.6, end: 52.8, move: 'orbit', fov: 50, from: P(LH - 9.8, 5.8, 9.6, LH - 5.5, 4.8, 0), to: P(LH - 8.2, 5.3, 7.8, LH - 6.5, 4.8, 0) },
  { set: 'U', start: 52.8, end: 57.1, move: 'push', fov: 50, from: P(1.2, 1.8, 12.8, 0.3, 0.9, 0), to: P(0.8, 1.4, 10.0, 0.3, 0.6, 0) },
];
const shotAt = (t) => shots.find((s) => t >= s.start && t < s.end) ?? shots[shots.length - 1];

let m0 = null, Mo, ringM, ctx, sets = {}, U, S, O, grad, wS, wB, wH, wH2, squid, man = {}, ring, lob, lobO, torch, torchT, torchBody, fillS, hemiS, bruise;
let post, camB, D, dg = {}, CAM, lastT = -1, black, keyS;

// keep kelp out of every underwater camera path (no blades filling the lens)
const segD = (x, z, a, b) => { const dx = b[0] - a[0], dz = b[2] - a[2], L = dx * dx + dz * dz || 1; const k = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[2]) * dz) / L)); return Math.hypot(x - a[0] - dx * k, z - a[2] - dz * k); };
const kelpClear = (x, z) => z > 5.5 || segD(x, z, [22, 0, 11], [11, 0, 2.4]) < 4 || shots.some((s) => s.set === 'U' && !s.track && segD(x, z, s.from.pos, (s.to ?? s.from).pos) < 7);
export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  camera.far = 2400; camera.updateProjectionMatrix(); CAM = camera;
  scene.fog = new THREE.Fog('#2fb0f0', 8, 60);
  for (const k of ['U', 'S', 'O', 'M']) { sets[k] = new THREE.Group(); scene.add(sets[k]); }
  sets.S.position.x = SX; sets.O.position.x = OX; sets.M.position.x = MX;
  grad = waterGradient(THREE);
  U = buildUnderwater(THREE, sets.U, { spots: [[0, 0], [LB, 0], [LS, 0], [LH, 0]], radius: 30, kelpClear });
  { const f = new THREE.DirectionalLight('#bff3ff', 0.6); f.position.set(-14, 2, 12); sets.U.add(f); }
  S = buildStomach(THREE, sets.S);
  Mo = buildMouth(THREE, sets.M);
  ringM = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.06, 10, 48), new THREE.MeshBasicMaterial({ color: '#ff2e3f', depthTest: false, fog: false })); ringM.renderOrder = 50; ringM.position.set(-6.75, -0.45, 0); ringM.rotation.y = Math.PI / 2; sets.M.add(ringM);
  O = buildSurface(THREE, sets.O, scene, { bursts: [{ t0: 44.95, x: 1.6, z: -3, n: 110, speed: 3.5, up: 7, seed: 3, ring: true }, { t0: 47.75, x: 3.6, z: 1.5, n: 60, speed: 2.2, up: 5, seed: 9, ring: true }, { t0: 48.2, x: 0.5, z: -3, n: 70, speed: 3, up: 5, seed: 17 }] });
  hemiS = sets.S.children.find((o) => o.isHemisphereLight);
  // stomach key light (soft, shadowed) so the flesh reads in 3D
  keyS = new THREE.DirectionalLight('#ffd0dc', 0.0); keyS.position.set(3, 4, 5); sets.S.add(keyS, keyS.target);
  // whales + squid
  wS = makeWhale(THREE, SPERM); sets.U.add(wS.g);
  wB = makeWhale(THREE, BLUE); sets.U.add(wB.g);
  wH = makeWhale(THREE, HUMPBACK); sets.U.add(wH.g);
  wH2 = makeWhale(THREE, HUMPBACK); sets.O.add(wH2.g);
  squid = makeSquid(THREE); sets.U.add(squid.g);
  ring = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.05, 10, 40), new THREE.MeshBasicMaterial({ color: '#ff2e3f', depthTest: false, fog: false })); ring.renderOrder = 50; sets.U.add(ring);
  // stick men (seeded so blinks differ)
  man.U = makeStickMan(THREE, { seed: 1 }); addMask(THREE, man.U); sets.U.add(man.U.g);
  man.S = makeStickMan(THREE, { seed: 2 }); addMask(THREE, man.S); sets.S.add(man.S.g);
  man.M = makeStickMan(THREE, { seed: 3 }); addMask(THREE, man.M); sets.M.add(man.M.g);
  man.D = makeStickMan(THREE, { scarf: false, seed: 4 }); addMask(THREE, man.D, { frame: '#3b82ff', snorkel: '#ffd23f' }); sets.U.add(man.D.g);
  man.O = makeStickMan(THREE, { scarf: false, seed: 5 }); addMask(THREE, man.O, { frame: '#3b82ff', snorkel: '#ffd23f' }); sets.O.add(man.O.g);
  lob = makeLobster(THREE); man.D.g.add(lob); lobO = makeLobster(THREE); man.O.g.add(lobO);
  bruise = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshBasicMaterial({ color: '#8b3fd9' })); bruise.scale.z = 0.4; bruise.position.set(-0.13, 0.1, 0.18); man.O.head.add(bruise);
  // flashlight for the stomach scenes (casts soft shadows on the folds)
  torchBody = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.22, 10), toon(THREE, '#ffd23f')); outline(THREE, torchBody, 0.012); man.S.g.add(torchBody);
  torch = new THREE.SpotLight('#fff2c8', 0, 0, 0.55, 0.6, 1.2); torch.castShadow = true; torch.shadow.mapSize.set(2048, 2048); torch.shadow.bias = -0.0008; torch.shadow.camera.near = 0.2; torch.shadow.camera.far = 25;
  torchT = new THREE.Object3D(); man.S.g.add(torch, torchT); torch.target = torchT;
  fillS = new THREE.PointLight('#ff9fb6', 0, 0, 1.6); sets.S.add(fillS);
  for (const m of Object.values(man)) m.g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  // hook blackout: a black card that sits right in front of whichever camera draws
  black = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshBasicMaterial({ color: '#000', transparent: true, opacity: 0, depthTest: false, depthWrite: false, fog: false })); black.renderOrder = 999; black.frustumCulled = false; scene.add(black);
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 0.9 }); camB = new THREE.PerspectiveCamera(50, 1080 / 1920, 0.1, 2400);
  buildDiagrams();
  // whoosh on every cut (the camera moves are orbit/push, so declare the cuts here)
  const sfx = shots.slice(1).map((s) => s.start); let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = sfx; } });
}

// ---------- diagram panels (L9) ----------
function buildDiagrams() {
  D = makeDiagram(document.getElementById('stage'));
  const big = (p, px) => { p.d.querySelector('.dg-val').style.fontSize = px + 'px'; return p; };
  dg.inc = D.panel({ label: 'WHALE INCOMING', value: '24', unit: 'M AWAY', color: DC.red, bar: true });
  dg.sw = big(D.panel({ label: 'YOU JUST GOT', value: 'SWALLOWED', color: DC.red }), 100);
  dg.good = D.tag('GOOD NEWS FIRST', DC.lime);
  dg.size = D.panel({ label: 'BLUE WHALE', value: '0', unit: 'M LONG', sub: 'BIGGEST ANIMAL EVER', color: DC.cyan });
  dg.cant = D.tag("✕  IT CAN'T SWALLOW YOU", DC.red);
  dg.narrow = big(D.panel({ label: 'BLUE WHALE THROAT', value: 'TOO NARROW', sub: 'BUILT FOR KRILL, NOT YOU', color: DC.red }), 92);
  dg.thrL = D.leader(DC.red); dg.thrT = D.tag('THROAT', DC.red);
  dg.diet = big(D.panel({ label: 'SPERM WHALE DIET', value: 'GIANT SQUID', sub: 'SWALLOWED WHOLE', color: DC.amber }), 92);
  dg.sqL = D.leader(DC.amber); dg.sqT = D.tag('GIANT SQUID', DC.amber);
  dg.fit = big(D.panel({ label: 'SPERM WHALE THROAT', value: "YOU'D FIT", sub: 'WIDE ENOUGH FOR A HUMAN', color: DC.lime }), 100);
  dg.gulp = D.tag('GULP!', DC.red); dg.gulp.d.style.fontSize = '96px';
  dg.temp = big(D.panel({ label: 'TEMPERATURE', value: '37', unit: '°C', color: DC.amber }), 96);
  dg.air = big(D.panel({ label: 'AIR', value: '0', unit: '%', color: DC.red, bar: true }), 96);
  dg.ch = D.panel({ label: 'STOMACH', value: '4', unit: 'CHAMBERS', color: DC.cyan, dots: 4 });
  dg.sq = big(D.panel({ label: 'CHAMBER 1', value: 'SQUEEZE', unit: '', sub: 'LIKE A GIANT FIST', color: DC.amber, bar: true }), 96);
  dg.acid = big(D.panel({ label: 'CHAMBERS 2 – 4', value: 'ACID', sub: 'SLOWLY DIGESTING YOU', color: DC.lime }), 110);
  dg.depth = D.panel({ label: 'DIVE DEPTH', value: '0', unit: 'M', sub: 'NO WAY TO SWIM OUT', color: DC.cyan, bar: true });
  dg.o2 = D.panel({ label: 'OXYGEN LEFT', value: '100%', sub: 'GONE IN MINUTES', color: DC.red, bar: true });
  dg.story = big(D.panel({ label: 'TRUE STORY · CAPE COD 2021', value: 'LOBSTER DIVER', sub: 'SCOOPED UP BY A HUMPBACK', color: DC.amber }), 84);
  dg.timer = D.panel({ label: 'INSIDE THE WHALE', value: '0', unit: 'SEC', color: DC.amber, bar: true });
  dg.br = big(D.panel({ label: 'INJURIES', value: 'JUST BRUISES', color: DC.lime }), 88);
  dg.menu = big(D.panel({ label: 'TURNS OUT', value: 'NOT ON THE MENU', sub: "WHALES DON'T WANT TO EAT YOU", color: DC.cyan }), 74);
  dg.next = big(D.panel({ label: 'COMMENT BELOW', value: 'WHICH ANIMAL NEXT?', color: DC.amber }), 70);
}
function updateDiagrams(t) {
  const cam = ctx.camera; cam.updateMatrixWorld(); const W = (o, v = new THREE.Vector3()) => o.localToWorld(v);
  const fd = (a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t)); const TOP = 290; let k;
  // hook: distance counts down as the whale charges; then the blackout card
  k = fd(0.15, 2.55, 0.2); dg.inc.place(540, TOP - 40, k); { const d = Math.max(0, hookDist(t)); dg.inc.set(fmt(d)); dg.inc.bar(1 - d / 24); }
  dg.sw.place(540 + Math.sin(t * 60) * 8 * (1 - sm(2.66, 2.9, t)), 860, fd(2.62, 3.0, 0.08));
  dg.good.place(540, TOP, fd(3.1, 4.4));
  k = fd(4.5, 7.6); dg.size.place(540, TOP - 40, k); dg.size.set(fmt(30 * sm(4.6, 5.7, t)));
    dg.cant.place(540, 560, fd(6.5, 7.6, 0.15));
  k = fd(7.95, 10.5); dg.narrow.place(540, TOP - 40, k);
  { const a = toPx(cam, W(sets.M, new THREE.Vector3(-6.85, 0.3, 0))); const b = [880, Math.max(560, a[1] - 330)]; dg.thrL.draw(a, b, fd(8.9, 10.5), t); dg.thrT.place(b[0], b[1], fd(8.9, 10.5), 'r'); }
  k = fd(10.95, 14.0); dg.diet.place(540, TOP - 40, k);
  { const sk = fd(11.0, 12.2, 0.2); if (squid.g.visible && sk > 0) { const a = toPx(cam, squid.g.getWorldPosition(new THREE.Vector3())); const b = [Math.min(900, a[0] + 120), a[1] - 260]; dg.sqL.draw(a, b, sk, t); dg.sqT.place(b[0], b[1], sk, 'l'); } else { dg.sqL.draw([0, 0], [0, 0], 0); dg.sqT.place(0, 0, 0); } }
  dg.fit.place(540, TOP - 40, fd(14.2, 15.5));
  dg.gulp.place(540 + Math.sin(t * 50) * 10 * (1 - sm(15.7, 16.0, t)), 560, fd(15.62, 16.4, 0.12));
  dg.temp.place(290, TOP, fd(18.3, 21.6)); dg.air.place(790, TOP, fd(19.85, 21.6)); dg.air.bar(0);
  k = fd(21.8, 24.0); dg.ch.place(540, TOP - 30, k); dg.ch.dots(t < 22.73 ? 0 : 1 + Math.floor(sm(22.73, 23.5, t) * 3.999));
  k = fd(24.1, 27.3); dg.sq.place(540, TOP - 30, k); dg.sq.bar(squeezeK(t));
  dg.acid.place(540, TOP - 30, fd(27.55, 31.3));
  k = fd(31.7, 36.4); dg.depth.place(540, TOP - 30, k); { const e = sm(33.6, 35.7, t); dg.depth.set(fmt(Math.round(e * 200) * 10)); dg.depth.bar(e); }
  k = fd(36.6, 40.6); dg.o2.place(540, TOP - 30, k); { const v = lerp(1, 0.06, sm(36.7, 40.2, t)); dg.o2.set(`${Math.round(v * 100)}%`); dg.o2.bar(v); dg.o2.d.style.filter = v < 0.2 && Math.sin(t * 18) < 0 ? 'brightness(0.6)' : ''; }
  dg.story.place(540, TOP - 30, fd(41.0, 44.8));
  k = fd(45.1, 47.9); dg.timer.place(540, TOP - 40, k); { const e = sm(45.1, 46.35, t); dg.timer.set(String(Math.round(e * 30))); dg.timer.bar(e); }
  dg.br.place(540, TOP - 30, fd(48.35, 49.6));
  dg.menu.place(540, TOP - 30, fd(50.0, 52.8));
  dg.next.place(540, TOP - 30, fd(53.3, 57.1));
}

// ---------- poses ----------
const swim = (t, o = {}) => ({ ...POSE.float, aL: [1.7 + Math.sin(t * 2.2) * 0.45, 0.6 + Math.sin(t * 2.2 + 1) * 0.3], aR: [-1.7 + Math.sin(t * 2.2 + 0.5) * 0.45, -0.6], lL: [0.35 + Math.sin(t * 3) * 0.3, 0.45], lR: [-0.25 - Math.sin(t * 3) * 0.3, 0.35],
  rot: Math.sin(t * 0.8) * 0.08, face: 'smile', look: [0.3, 0], wind: [Math.sin(t * 0.7), 0.6, 0.2], flutter: 0.35, sag: -0.1, f: 1, yaw: 0.35, ...o });
const squeezeK = (t) => t >= 24.0 && t < 27.3 ? sm(24.05, 24.5, t) * (1 - sm(26.6, 27.2, t)) * (0.85 + 0.15 * Math.sin(t * 6)) : 0;

// ---------- hook: POV — a sperm whale charges YOU, jaw drops, snaps shut, blackout ----------
const HK = [[0, 0], [0.85, 0.3], [1.65, 0.6], [2.55, 1]];             // three lunges (ease in/out each)
const hookWX = (t) => -4 + t * 2.2;                                     // whale swims at the camera (+x)
const hookP = (t) => { const e = kf(t, HK); return [new THREE.Vector3(26, 1.2, 11).lerp(new THREE.Vector3(9.4, -1.3, 2.4), e), new THREE.Vector3(5.5, -0.8, 0).lerp(new THREE.Vector3(3.6, -2.1, 0), e)]; };
const hookDist = (t) => { const [p] = hookP(t); return (p.x - 9.4) * 24 / 16.6; };
const hookJaw = (t) => 1.05 * sm(0.95, 1.55, t) * (1 - sm(2.42, 2.56, t));

// ---------- per frame ----------
export function update(t) {
  const sh = shotAt(t), { camera } = ctx;
  if (sh.track) trackCam(camera, sh, t);
  drift(camera, sh.set, t);
  stateAt(t, camera);
  updateDiagrams(t);
}
// put the world into its state at time t (sets, characters, water colour) as seen from cam
function stateAt(t, cam) { CAM = cam; lastT = t; const s = shotAt(t).set; for (const [k, g] of Object.entries(sets)) g.visible = k === s; black.visible = false;
  ({ U: updateU, S: updateS, M: updateM, O: updateO })[s](t);
  if (black.visible) { cam.updateMatrixWorld(); black.position.copy(cam.position).add(new THREE.Vector3(0, 0, -0.3).applyQuaternion(cam.quaternion)); black.quaternion.copy(cam.quaternion); } }
function trackCam(cam, sh, t) {
  if (sh.track === 'hook') { const [p, l] = hookP(t); const wx = hookWX(t); cam.position.set(p.x + wx, p.y, p.z); cam.lookAt(l.x + wx, l.y, l.z); }
  if (sh.track === 'slide') { const k = sm(16.4, 17.4, t), d = new THREE.Vector3(-0.94, -0.34, 0), c = new THREE.Vector3(SX - 40, 0, 0).addScaledVector(d, lerp(-12, 4, k)); cam.position.copy(c).addScaledVector(d, -3.6).add(new THREE.Vector3(0, 0.7, 0.4)); cam.lookAt(c.clone().addScaledVector(d, 1.5)); }
  if (sh.track === 'dive') { const c = diveCenter(t); const k = sm(31.3, 32.2, t), a = 0.35 * sm(31.3, 36.4, t); const r = lerp(25, 16.5, k); cam.position.set(c.x + Math.sin(0.42 + a) * r, c.y + lerp(8, 3.5, k), c.z + Math.cos(0.42 + a) * r); cam.lookAt(c.x + 1.5, c.y - 2.5, 0); }
}
// slow floating drift on every shot + event shakes (never static)
const DRIFT = { U: 0.05, M: 0.012, S: 0.018, O: 0.07 };
const SHAKES = [[2.48, 0.1, 0.4], [12.95, 0.1, 0.8], [15.72, 0.16, 0.7], [29.9, 0.04, 0.5], [44.95, 0.1, 0.9], [46.5, 0.1, 0.9]];
function drift(cam, set, t) { const a = DRIFT[set] * (t < 3 ? 0.4 : 1);
  cam.position.x += Math.sin(t * 0.63) * a; cam.position.y += Math.sin(t * 0.81 + 1.3) * a * 0.6; cam.position.z += Math.sin(t * 0.47 + 2.1) * a * 0.5;
  let s = 0; for (const [t0, amp, d] of SHAKES) if (t > t0 && t < t0 + d) s += amp * (1 - (t - t0) / d) ** 2; if (set === 'S') s += 0.035 * squeezeK(t);
  cam.position.x += Math.sin(t * 90) * s; cam.position.y += Math.cos(t * 73) * s; cam.updateMatrixWorld(); }
function camFor(cam, sh, t) { shotCamera(cam, [sh], t); cam.far = 2400; cam.updateProjectionMatrix(); if (sh.track) trackCam(cam, sh, t); drift(cam, sh.set, t); }
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1];
  const on = !!prev && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1 }; }
const WP = new THREE.Vector3();
function postFx(t, s, cam) {
  const o = { shock: [0, 0, 0, 0], ca: 0, bloom: 0.2, threshold: 0.9, vig: 0.26, sat: 1.08 };
  const shockAt = (obj, t0, dur, amp, sp = 0.8) => { obj.getWorldPosition(WP); const q = screenOf(THREE, cam, WP, 1); if (q.front) { o.shock = [q.x, q.y, (t - t0) * sp, amp * (1 - sm(t0, t0 + dur, t))]; o.ca = Math.max(o.ca, 0.006 * (1 - sm(t0, t0 + dur * 0.7, t))); } };
  if (s === 'U') { o.vig = 0.3;
    if (t < 3) { for (const a of [0.85, 1.65]) if (t > a - 0.3 && t < a + 0.3) o.ca = 0.004 * Math.sin(Math.PI * (t - a + 0.3) / 0.6); if (t > 2.45 && t < 2.95) o.shock = [0.5, 0.48, (t - 2.45) * 1.1, 0.03 * (1 - sm(2.45, 2.95, t))]; }
    if (t > 12.95 && t < 13.8) shockAt(wS.jaw, 12.95, 0.85, 0.02); if (t > 15.72 && t < 16.4) shockAt(wS.jaw, 15.72, 0.7, 0.025);
    if (t > 43.6 && t < 44.4) shockAt(wH.jaw, 43.6, 0.8, 0.02); }
  else if (s === 'S') { o.vig = 0.42; o.bloom = 0.24; o.threshold = 0.86; if (t > 27.3 && t < 31.3) o.sat = 1.15; }
  else if (s === 'M') { o.vig = 0.36; }
  else { o.sat = 1.12; o.vig = 0.22; if (t > 44.95 && t < 45.9) shockAt(wH2.g, 44.95, 0.95, 0.02, 0.6); if (t > 46.5 && t < 47.3) shockAt(wH2.jaw, 46.5, 0.8, 0.018); }
  return o;
}
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = '';
  const tr = trans(t); let drawB = null; camera.updateMatrixWorld();
  const fxA = postFx(t, tr.cur.set, camera);
  if (tr.on) { const tb = tr.prev.end - 1e-3; camFor(camB, tr.prev, tb); drawB = () => { stateAt(tb, camB); renderer.render(scene, camB); }; }
  post.frame({ drawA: () => { if (lastT !== t || CAM !== camera) stateAt(t, camera); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...fxA });
  lastT = -1;
}
const diveCenter = (t) => new THREE.Vector3(LD, -Math.max(0, t - 31.0) * 4.2, 0);

function updateU(t) {
  const { scene } = ctx, camera = CAM;
  // water colour: shallow → deep
  const depth = t >= 31.3 && t < 36.4 ? 0.15 + 0.8 * sm(31.3, 35.8, t) : t >= 10.5 && t < 16.6 ? 0.3 : t >= 40.6 && t < 44.8 ? 0 : 0.08;
  const mid = grad.set(depth); scene.background = grad.tex; scene.fog.color.copy(mid); scene.fog.near = 6; scene.fog.far = lerp(62, 34, depth);
  U.school = t < 3 ? [hookWX(t) - 4, 4, -9] : t < 10.5 ? [LB - 2, 4, -3] : t < 49.6 ? [LH - 6, 9, -6] : t < 52.8 ? [LH - 14, 6, -8] : [-3, 4, -7];
  U.bubSrc = (t >= 12.95 && t < 13.9) || (t >= 15.8 && t < 16.55) ? [[LS + 5.6, -3.4, 0.6], [LS + 6.2, -3.2, -0.4]] : t >= 31.3 && t < 36.4 ? [[diveCenter(t).x, diveCenter(t).y - 6, 0]] : [[-6, -14, -6], [8, -14, -10], [LB - 6, -14, -8], [LS + 8, -14, -6], [LH + 4, -14, -8]];
  U.update(t, camera);
  for (const W of [wS, wB, wH]) W.g.visible = false;
  squid.g.visible = false; ring.visible = false; man.U.g.visible = false; man.D.g.visible = false;
  // 1. hook: sperm whale alone, jaw opening
  if (t < 3.0) { place(wS, hookWX(t), 0, 0, 0.32, 0.05 * Math.sin(t * 2)); wS.update(t, { jaw: hookJaw(t), look: [0, -0.1], lid: 0.05, brow: -0.3, amp: 0.32, freq: 3.0 });
    black.visible = t > 2.5; black.material.opacity = sm(2.5, 2.64, t); }
  // 2. blue whale glides behind the snorkeller
  else if (t < 7.6) { place(wB, LB + 15 - (t - 3.0) * 5.2, -2.6, -10, Math.PI, 0); wB.update(t, { look: [-0.4, 0] });
    man.U.g.visible = true; const relief = sm(6.5, 6.9, t); man.U.pose(swim(t, { x: LB + 0.9, y: 1.0, z: 2.5, face: t < 4.4 ? 'grin' : relief > 0.5 ? 'grin' : t < 5.5 ? 'o' : 'worry', look: t < 6.5 ? [-0.8, -0.3] : [0.5, 0], yaw: t < 6.5 ? -0.3 : 0.5, thumb: t > 6.6, aR: t > 6.6 ? [2.0, 1.9] : undefined }), t); }
  // 4. sperm whale hunts a giant squid: approach, squid jets away, jaw snaps open, suction, snap shut, gulp bulge
  else if (t < 14.0) { const app = sm(10.5, 11.9, t), op = sm(11.75, 12.05, t), cl = sm(12.95, 13.08, t);
    place(wS, LS - 2.5 + app * 2.5, -2 + Math.sin(t * 1.5) * 0.08, 0, 0, 0.1 * op * (1 - cl));
    const bulge = t > 13.1 ? { u: lerp(0.3, 0.62, sm(13.1, 13.9, t)), k: 0.13 * (1 - sm(13.75, 14.0, t)) } : null;
    wS.update(t, { jaw: 1.05 * op * (1 - cl), look: t < 12.9 ? [0.9, -0.2] : [0.3, 0.1], lid: t > 13.15 ? 0.5 : 0.05, brow: t < 12.9 ? -0.2 : 0.1, amp: 0.2, bulge });
    wS.g.updateMatrixWorld(true); const entry = sets.U.worldToLocal(wS.g.localToWorld(new THREE.Vector3(6.3, -1.9, 0))), deep = sets.U.worldToLocal(wS.g.localToWorld(new THREE.Vector3(3.6, -1.55, 0)));
    const flee = sm(11.25, 12.0, t), suck = sm(12.0, 12.7, t), inn = sm(12.7, 12.98, t);
    const home = new THREE.Vector3(LS + 10.0 + flee * 0.8, -2.6 + Math.sin(t * 3) * 0.08, 0.3); const pos = home.lerp(entry, suck * suck).lerp(deep, inn);
    squid.g.visible = t < 12.98; squid.g.position.copy(pos); squid.g.rotation.set(0, Math.PI, Math.sin(t * 2) * 0.1 * (1 - suck) + suck * 0.25);
    squid.g.scale.set(1 + suck * 0.25, 1 - suck * 0.2, 1 - suck * 0.2).multiplyScalar(1 - inn * 0.85); squid.update(t * (1 + flee * 0.8), { curl: lerp(0.35, -0.25, flee), stretch: suck * 0.6 }); }
  // 5-6. "you'd fit" → suction → gulp
  else { const op = sm(14.0, 14.45, t), cl = sm(15.72, 15.85, t); place(wS, LS, -2 + Math.sin(t * 1.5) * 0.08, 0, 0, 0.08 * op * (1 - cl));
    const bulge = t > 15.88 ? { u: lerp(0.3, 0.6, sm(15.88, 16.5, t)), k: 0.15 } : null;
    wS.update(t, { jaw: 1.05 * op * (1 - cl), look: t < 15.4 ? [0.8, -0.4] : [0.2, -0.6], lid: t > 15.9 ? 0.5 : 0.05, amp: 0.12, bulge });
    wS.g.updateMatrixWorld(true); const entry = sets.U.worldToLocal(wS.g.localToWorld(new THREE.Vector3(6.4, -2.0, 0.3))), deep = sets.U.worldToLocal(wS.g.localToWorld(new THREE.Vector3(3.8, -1.6, 0)));
    const suck = sm(15.42, 15.66, t), inn = sm(15.66, 15.8, t); const pos = new THREE.Vector3(LS + 10.2, -2.5, 0.6).lerp(entry, suck * suck).lerp(deep, inn);
    man.U.g.visible = t < 15.8;
    const nerv = { face: t < 14.7 ? 'grin' : 'worry', look: t < 14.9 ? [0.4, 0] : [-0.8, -0.3], yaw: t < 14.9 ? 0.6 : -0.4, sweat: t > 14.9 };
    let pz = swim(t, { x: pos.x, y: pos.y, z: pos.z, f: 1, ...nerv });
    if (suck > 0) pz = { ...pz, rot: -1.45 * suck, face: 'scream', look: [0.6, 0.4], aL: [2.9 + Math.sin(t * 30) * 0.2, 0.1], aR: [2.75 + Math.sin(t * 26) * 0.2, 0.1], lL: [0.05, 0], lR: [-0.05, 0], wind: [-1, 0, 0], flutter: 1.6, sag: 0 };
    man.U.pose(pz, t); }
  // dive
  if (t >= 31.3 && t < 36.4) { const c = diveCenter(t); wS.g.visible = true; wS.g.position.copy(c); wS.g.rotation.set(0, 0.3, -1.2); wS.update(t, { amp: 0.35, freq: 3, look: [0.3, -0.5] }); }
  // humpback rises under the lobster diver
  if (t >= 40.6 && t < 44.8) { const cy = 11.4 - (43.6 - Math.min(t, 44.2)) * 6.2; wH.g.visible = true; wH.g.position.set(LH, cy, 0); wH.g.rotation.set(0, 0, 1.22); wH.update(t, { jaw: 0.95 * sm(41.3, 41.9, t) * (1 - sm(43.6, 44.0, t)), amp: 0.25, look: [0.6, 0.5] });
    man.D.g.visible = t < 43.68; man.D.pose(swim(t * 0.8, { x: LH + 2.6, y: 18.7, z: 0.4, rot: -1.3, f: 1, yaw: 0.2, face: t < 42.8 ? 'grin' : t < 43.2 ? 'o' : 'scream', look: [0.2, -0.8], lL: [0.6 + Math.sin(t * 5) * 0.3, 0.3], lR: [0.2 - Math.sin(t * 5) * 0.3, 0.3] }), t);
    lob.position.set(man.D.hands.R[0], man.D.hands.R[1], man.D.hands.R[2] + 0.05); }
  // humpback swims off, grossed out
  if (t >= 49.6 && t < 52.8) { wH.g.visible = true; wH.g.position.set(LH + 0.5 - (t - 49.6) * 1.2, 4.6, -4.5); wH.g.rotation.set(0, Math.PI + 0.55, 0); wH.update(t, { tongue: sm(49.8, 50.4, t), lid: 0.62, brow: -0.4, look: [0.5, -0.2], amp: 0.2 }); }
  // ending: nervous snorkeller, sperm whale looms behind
  if (t >= 52.8) { const z = lerp(-21, -12, sm(52.8, 57.1, t)); place(wS, -0.6, -0.6, z, -Math.PI / 2 + 0.45, 0); wS.update(t, { jaw: 0.8 * sm(55.3, 56.6, t), look: [0.2, 0.3], lid: 0.05 });
    man.U.g.visible = true; man.U.pose(swim(t, { x: 0.6, y: 1.2, z: 2.5, face: t < 54.2 ? 'worry' : t < 55.3 ? 'o' : 'scream', look: t < 54.2 ? [Math.sin(t * 3) * 0.9, 0.2] : [0.9, 0.3], yaw: t < 54.2 ? Math.sin(t * 2) * 0.6 : 0.9, sweat: true }), t); }
}
function place(W, x, y, z, yaw, roll) { W.g.visible = true; W.g.position.set(x, y, z); W.g.rotation.set(0, yaw, roll); }

function updateM(t) {
  const { scene } = ctx; scene.background = new THREE.Color('#3a0c1c'); scene.fog.color.set('#4a1426'); scene.fog.near = 7; scene.fog.far = 30; Mo.update(t);
  const go = sm(7.75, 8.75, t), stuck = t > 8.75; const tgt = new THREE.Vector3(-5.95, -0.45, 0), st = new THREE.Vector3(-2.6, 0.5, 0.7); const pos = st.lerp(tgt, go);
  let p = swim(t, { x: pos.x + (stuck ? Math.sin(t * 13) * 0.04 : 0), y: pos.y, z: pos.z, rot: lerp(0.3, Math.PI / 2, sm(7.75, 8.3, t)), f: 1, yaw: 0.6, face: stuck ? (t < 9.4 ? 'scream' : 'worry') : 'grin', look: [-0.9, 0] });
  if (stuck) p = { ...p, aL: [2.55 + Math.sin(t * 9) * 0.15, 0.5], aR: [2.35 + Math.sin(t * 9 + 1) * 0.15, 0.6], lL: [0.35 + Math.sin(t * 17) * 0.55, 0.4 + Math.sin(t * 17) * 0.3], lR: [-0.2 - Math.sin(t * 17) * 0.55, 0.4 - Math.sin(t * 17) * 0.3], sweat: true, wind: [1, 0.3, 0], flutter: 0.8 };
  man.M.pose(p, t); ringM.visible = t > 8.9; ringM.scale.setScalar(1 + 0.08 * Math.sin(t * 8));
}
function updateS(t) {
  const { scene } = ctx;
  const acid = t >= 27.3 && t < 31.3; S.poolL.visible = acid;
  scene.background = new THREE.Color(acid ? '#16210a' : '#1a0408'); scene.fog.color.set(acid ? '#1d2a0c' : '#2a0610'); scene.fog.near = 3; scene.fog.far = 22;
  const squeeze = t >= 24.0 && t < 27.3 ? sm(24.05, 24.5, t) * (1 - sm(26.6, 27.2, t)) * (0.85 + 0.15 * Math.sin(t * 6)) : 0;
  S.update(t, { squeeze });
  const m = man.S; m.g.scale.set(1, 1, 1); let p;
  const dark = t < 18.1 && t >= 17.4;
  hemiS.intensity = dark ? 0.0 : t >= 36.4 ? 0.26 : 0.42; keyS.intensity = dark ? 0 : t >= 36.4 ? 0.25 : 0.45;
  let torchOn = t >= 18.1 && !(t > 18.1 && t < 18.3 && Math.sin(t * 90) > 0);
  if (t >= 36.4) torchOn = Math.sin(t * 23) + Math.sin(t * 7) > -1.2; // dying torch flicker
  if (t < 17.4) { // throat slide
    const k = sm(16.4, 17.4, t), d = new THREE.Vector3(-0.94, -0.34, 0), c = new THREE.Vector3(-40, 0, 0).addScaledVector(d, lerp(-12, 4, k));
    p = { ...POSE.sit, x: c.x, y: c.y - 1.0, z: c.z, rot: -0.34, aL: [2.8 + Math.sin(t * 20) * 0.3, 0.3], aR: [2.6 + Math.sin(t * 17) * 0.3, 0.3], look: [0, 0.5], wind: [1, 0.5, 0], flutter: 1.4, f: 1, yaw: 0.6, face: 'scream' };
    fillS.position.set(c.x - 1, c.y + 0.6, 0.6); fillS.intensity = 14;
  } else if (t < 27.3 || t >= 36.4) { // chamber 1
    fillS.position.set(0, -1, 2); fillS.intensity = dark ? 0 : t >= 36.4 ? 3 : 5;
    if (t < 17.75) { const k = sm(17.4, 17.7, t); p = { ...mixPose(POSE.jump, POSE.crouch, k), x: 0, y: lerp(1.5, -2.95, k), z: 0, face: 'scream', look: [0, -0.4], f: 1, yaw: 0.3 }; }
    else if (t < 21.6) { const a = sm(17.75, 18.0, t); p = { ...mixPose(POSE.crouch, POSE.stand, a), x: 0, y: lerp(-2.95, -2.75, a), z: 0, f: 1, yaw: t < 18.1 ? 0.0 : 0.5, face: t < 18.1 ? 'o' : t < 19.0 ? 'worry' : t < 19.85 ? 'disgust' : 'o', look: t < 18.1 ? [Math.sin(t * 4) * 0.8, 0] : [0.6, 0.3], aR: t >= 18.0 ? [1.5, 0.15] : undefined, sweat: t > 18.4 }; }
    else if (t < 24.0) { p = { ...POSE.stand, x: 0, y: -2.75, z: 0, f: 1, yaw: 0.45, face: t < 22.7 ? 'worry' : 'o', look: [0.8, 0.4], aR: [1.5, 0.15], aL: [0.4, 0.3] }; }
    else if (t < 27.3) { const q = squeeze; p = { ...POSE.stand, x: 0, y: -2.75 - q * 0.25, z: 0, f: 1, yaw: 0.6, face: 'scream', look: [Math.sin(t * 9) * 0.8, 0.4], aL: [2.4 + q * 0.4, 1.0], aR: [-2.4 - q * 0.4, -1.0], lL: [0.3, 0.1], lR: [-0.3, 0.1], sweat: true }; m.g.scale.set(1 + q * 0.3, 1 - q * 0.28, 1 + q * 0.3); }
    else { const g = Math.sin(t * 7); p = { ...POSE.sit, x: 0, y: -3.05, z: 0, f: 1, yaw: 0.55, lean: -0.1 + g * 0.06, face: t < 38.4 ? 'o' : 'worry', look: [0.2, 0.5 + g * 0.1], aL: [0.6, 1.9], aR: [1.3, 0.2], sweat: true }; }
  } else { // chamber 2: acid
    fillS.intensity = 2; fillS.position.set(28, 0, 3);
    const dip = sm(29.4, 29.7, t) * (1 - sm(29.9, 30.2, t)), jump = sm(29.9, 30.1, t) * (1 - sm(30.5, 30.9, t));
    p = { ...POSE.stand, x: 27.4, y: -0.92 + jump * 0.5, z: 1.1, f: 1, yaw: 0.6, face: t < 28.6 ? 'disgust' : t < 29.9 ? 'worry' : 'scream', look: [0.8, -0.7], sweat: true, lR: [lerp(-0.1, 0.9, dip), lerp(0.06, 0.1, dip)], aL: jump > 0.1 ? [2.6, 0.2] : [0.5, 0.4], aR: jump > 0.1 ? [2.4, 0.2] : [1.5, 0.15] };
  }
  m.pose(p, t);
  // flashlight in the right hand
  const h = m.hands.R; torchBody.position.set(h[0] + 0.08, h[1] + 0.02, h[2] + 0.03); torchBody.rotation.set(0, 0, -Math.PI / 2); torchBody.visible = t >= 17.75;
  torch.position.set(h[0] + 0.18, h[1] + 0.02, h[2]); torchT.position.set(h[0] + 4, h[1] - 0.3, h[2] - 0.5);
  torch.intensity = torchOn && t >= 17.75 ? (t >= 36.4 ? 30 : 70) : 0;
}

function updateO(t) {
  const { scene } = ctx; scene.background = O.sky; scene.fog.color.set('#cfe6ff'); scene.fog.near = 45; scene.fog.far = 260;
  O.update(t);
  // humpback breach: head out of the water, spits the diver
  const rise = sm(44.8, 45.6, t), sink = sm(47.2, 48.4, t); const cy = lerp(-9.5, -3.0, rise) - sink * 6;
  wH2.g.visible = t < 48.6; wH2.g.position.set(-1.5, cy, -3); wH2.g.rotation.set(0, -0.35, 1.32);
  wH2.update(t, { jaw: 0.6 * sm(46.25, 46.55, t) * (1 - sm(47.3, 47.7, t)), amp: 0.15, look: [0.5, 0.6], lid: t > 46.5 ? 0.45 : 0.1, tongue: sm(46.6, 46.9, t) * (1 - sm(47.4, 47.7, t)) });
  const m = man.O; let p;
  if (t < 46.55) m.g.visible = false;
  else if (t < 47.8) { m.g.visible = true; const k = (t - 46.55) / 1.25; if (!m0) { wH2.g.updateMatrixWorld(true); m0 = sets.O.worldToLocal(wH2.jaw.localToWorld(new THREE.Vector3(1.4, 0.9, 0))); O.bursts.push({ t0: 46.55, x: m0.x, y: m0.y, z: m0.z, n: 70, speed: 1.6, up: 6, seed: 23 }); } const x = lerp(m0.x, 3.6, k), z = lerp(m0.z, 1.5, k), y = lerp(m0.y, -0.3, k) + 4.2 * Math.sin(Math.PI * k);
    p = { ...POSE.jump, x, y, z, rot: -k * 6.0, f: 1, face: 'scream', look: [0, 0.6], aL: [2.9 + Math.sin(t * 20) * 0.4, 0.4], aR: [2.6 + Math.sin(t * 18) * 0.4, 0.4], lL: [0.5 + Math.sin(t * 22) * 0.4, 0.5], lR: [-0.4, 0.4], yaw: 0.3 }; }
  else { m.g.visible = true; const wy = O.waveY(3.6, 1.5, t); p = { ...swim(t, {}), x: 3.6, y: wy - 0.55, z: 1.5, rot: 0, face: t < 48.35 ? 'worry' : 'grin', look: [0.3, 0.1], yaw: 0.5, thumb: t > 48.35, aR: t > 48.35 ? [2.4, 1.5] : [1.2, 0.5], aL: [-1.4, -0.4] }; }
  if (p) m.pose(p, t);
  bruise.visible = t > 47.8;
  lobO.position.set(m.hands?.L?.[0] ?? 0, m.hands?.L?.[1] ?? 0, (m.hands?.L?.[2] ?? 0) + 0.05);
}
