// L11 showcase (structure demo, no story): HD stick man faces + emotions, spring-smooth acting, path walking with
// grass bending round the feet, village of detailed houses, town street with storefronts, golden hour -> dusk lights.
import * as THREE from 'three';
import { makeSky } from '/engine/kit/sky.js';
import { makeLand, valley, grass, flowers, rocks, forest, lake, fence, distPath } from '/engine/kit/land.js';
import { makeHouse, makeApartment, makeStreet } from '/engine/kit/build.js';
import { makeStickManHD } from '/engine/kit/hero.js';
import { emoTrack, chatter } from '/engine/kit/emote.js';
import { ACT, HAND, moveAlong, poseTrack, secondary, springStep, track, wsum } from '/engine/kit/anim.js';
import { walk } from '/engine/kit/motion.js';
import { addLooks, pickLook, applyLook } from '/engine/kit/looks.js';
import { makePost } from '/engine/kit/post.js';

export const duration = 15;
export const fps = 30;
export const subframes = 2;           // motion blur (2 renders per frame, half-frame shutter)
export const vo = [];
const C1 = 3.4, C2 = 7.4, C3 = 11.0;  // cuts
const D = (a, b) => ({ start: a, end: b, move: 'drone', from: { pos: [0, 2, 3], look: [0, 1.6, 0] }, to: { pos: [0, 2.1, 3], look: [0, 1.6, 0] } });
const W = (c) => ({ start: c - 0.12, end: c + 0.12, move: 'swoosh', from: { pos: [0, 2, 3], look: [0, 1.6, 0] }, to: { pos: [0.1, 2, 3], look: [0, 1.6, 0] } }); // short whoosh + blur on each cut
export const shots = [D(0, C1 - 0.12), W(C1), D(C1 + 0.12, C2 - 0.12), W(C2), D(C2 + 0.12, C3 - 0.12), W(C3), D(C3 + 0.12, duration)];
// ---------- world layout ----------
const PATH = [[-46, 16], [-26, 10], [-12, 5], [0, 2], [12, -2], [20, -9], [24, -16]];
const STREET_Z = -24, STREET_X0 = 4;                     // street along x, centred (STREET_X0, STREET_Z)
const LAKE = { x: 24, z: 20, r: 10, rx: 13, rz: 8.5, y: -1.15, depth: 2.4 };
const HOUSES = [[-30, 2.5, 0.25, { porch: true, seed: 3 }], [-17, -4.5, 0.15, { wall: 'brick', color: '#a05a44', roof: 'hip', roofTex: 'shingle', roofColor: '#4a4f58', floors: 1, seed: 6, w: 7 }],
  [-22, 19.5, Math.PI - 0.3, { color: '#d9e4ea', roofColor: '#5a3a2a', seed: 8, w: 7.5, shutterColor: '#8a3a3a' }], [-6, 13, Math.PI - 0.1, { wall: 'plaster', color: '#f0dcb4', roofColor: '#a3452e', seed: 11, floors: 2, porch: true }]];
const base = valley({ flat: 34, hills: 2.2, mount: 120 });
let sky, L, hero, pals = [], post, houses = [], street, apts = [], ctxR;
const V = new THREE.Vector3();
export function setup({ scene, renderer, camera }) {
  ctxR = renderer; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  camera.far = 6000; camera.updateProjectionMatrix();
  sky = makeSky(THREE, scene, renderer, { preset: 'golden', shadowSize: 22 });
  // building pads + a long flat strip for the street (circles chained along it), levelled so no foundation floats
  const flats = HOUSES.map(([x, z]) => ({ x, z, r: 6.5, y: base(x, z), blend: 6 }));
  for (let x = -14; x <= 24; x += 6) flats.push({ x, z: STREET_Z, r: 13, y: 0, blend: 8 });
  L = makeLand(THREE, { height: base, path: PATH, pathW: 1.4, lakes: [LAKE], flats });
  scene.add(L.terrain);
  const inTown = (x, z) => z < STREET_Z + 13 && z > STREET_Z - 16 && x > -16 && x < 26;
  const inHouse = (x, z) => HOUSES.some(([hx, hz]) => Math.hypot(x - hx, z - hz) < 6.2);
  const inLake = (x, z) => Math.hypot((x - LAKE.x) / LAKE.rx, (z - LAKE.z) / LAKE.rz) < 1.15;
  const open = (x, z) => !inTown(x, z) && !inHouse(x, z) && !inLake(x, z) && distPath(x, z, PATH) > 1.0;
  scene.add(grass(THREE, L, { n: 90000, area: [-40, 30, -10, 30], keep: open }).mesh);
  scene.add(flowers(THREE, L, { n: 2500, area: [-40, 30, -8, 30], keep: open }));
  scene.add(rocks(THREE, L, { n: 70, area: [-60, 60, -40, 60], keep: (x, z) => open(x, z) && distPath(x, z, PATH) > 2 }));
  const trees = []; let s = 9; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 420; i++) { const a = r() * 6.28, d = 16 + r() * 120; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (!open(x, z) || distPath(x, z, PATH) < 3.5 || Math.hypot(x, z - 4) < 14) continue;
    trees.push([x, z, d > 60 ? 'pine' : ['oak', 'birch', 'oak', 'bush', 'pine'][i % 5], 0.8 + r() * 0.5]); }
  scene.add(forest(THREE, L, trees));
  scene.add(lake(THREE, L, sky, LAKE));
  scene.add(fence(THREE, L, [[-36, 6.5], [-26, 6.2], [-24, 7.2]]), fence(THREE, L, [[-12, 9], [-2, 9.6], [2, 8.6]]));
  for (const [x, z, ry, o] of HOUSES) { const h = makeHouse(THREE, o); h.g.position.set(x, base(x, z), z); h.g.rotation.y = ry; scene.add(h.g); houses.push(h); }
  street = makeStreet(THREE, { len: 60, w: 8, lights: 3, cross: 8 }); street.g.position.set(STREET_X0, 0, STREET_Z); scene.add(street.g);
  const AP = [[-12, 'CAFE', 'brick', '#a65a42', 6, '#c8323c'], [3, 'BAKERY', 'plaster', '#e8d3a8', 5, '#2f6b4a'], [17, 'BOOKS', 'brick', '#7a4a3a', 7, '#2a4a8a']];
  for (const [x, shop, wall, color, floors, awnA] of AP) { const a = makeApartment(THREE, { w: 12.5, d: 10, floors, wall, color, shop, awnA, seed: x + 20 }); a.g.position.set(x, 0.15, STREET_Z - 12); scene.add(a.g); apts.push(a);
    const b = makeApartment(THREE, { w: 12, d: 10, floors: floors - 1, wall: wall === 'brick' ? 'plaster' : 'brick', color: wall === 'brick' ? '#d9c9a8' : '#94503c', seed: x + 40 }); b.g.position.set(x + 1, 0.15, STREET_Z + 12); b.g.rotation.y = Math.PI; scene.add(b.g); apts.push(b); }
  scene.add(forest(THREE, L, street.treeSpots.map(([x, z]) => [x + STREET_X0, z + STREET_Z, 'oak', 0.55])));
  // cast: hero (black, red scarf) + white extras, each with their own look (hair, glasses...) and height
  hero = makeStickManHD(THREE, { seed: 1 }); scene.add(hero.g);
  for (let i = 0; i < 3; i++) { const p = makeStickManHD(THREE, { skin: '#f3f1ec', seed: 3 + i * 2, iris: ['#2b3a4a', '#3a5a2a', '#4a2f1c'][i], iris2: ['#5a7a96', '#7a9a4a', '#a8743e'][i] });
    const lk = pickLook(17 + i * 5); applyLook(addLooks(THREE, p), lk); p.h = lk.h; scene.add(p.g); pals.push(p); }
  post = makePost(THREE, renderer, { bloom: 0.22, threshold: 1.0, radius: 0.5 }); // only lamps/sun glints bloom, not the white face lines
}
// ground height under (x, z): sidewalk top in town, terrain elsewhere
const gy = (x, z) => { const dz = Math.abs(z - STREET_Z); if (x > STREET_X0 - 30 && x < STREET_X0 + 30 && dz < 12) return dz > 4.2 ? 0.15 : 0; return L.h(x, z); };
// smooth camera: Catmull-Rom through keys with eased time, look target springs along
function camKeys(cam, keys, u, fov = 45) { const pts = keys.map((k) => new THREE.Vector3(...k[0])), lks = keys.map((k) => new THREE.Vector3(...k[1]));
  const e = 0.78 * u + 0.22 * u * u * (3 - 2 * u); const c = new THREE.CatmullRomCurve3(pts, false, 'centripetal').getPoint(e), l = new THREE.CatmullRomCurve3(lks, false, 'centripetal').getPoint(e);
  cam.position.copy(c); cam.lookAt(l); cam.fov = fov; cam.updateProjectionMatrix(); }
let curSky = 'golden';
export function update(t, { camera }) {
  const want = t < C3 ? 'golden' : 'dusk'; if (curSky !== want) { sky.set(want); curSky = want; }
  const night = t < C3 ? 0 : Math.min(0.85, (t - C3 - 0.6) / 2.2); const nk = Math.max(0, night);
  houses.forEach((h) => h.setNight(nk)); apts.forEach((a) => a.setNight(nk)); street.setNight(nk, camera.position);
  pals.forEach((p) => (p.g.visible = false)); const push = [];
  if (t < C1) {                                                   // 1) face close-up in the meadow (lake, forest, mountains behind): emotion montage
    const x = -2, z = 3.5, y = gy(x, z); const emo = emoTrack([[0, 'neutral'], [0.35, 'surprise'], [0.95, 'happy'], [1.55, 'laugh'], [2.2, 'fear'], [2.8, 'determined']], t);
    const nod = track([[0, 0], [0.35, -0.12], [0.95, 0.05], [1.55, -0.1], [2.2, 0.12], [2.8, 0.04]], t);
    hero.pose({ ...ACT.idleHD(t, { seed: 1 }), x: 0, z: 0, emo, tilt: nod, yaw: 0.05 * Math.sin(t * 0.7), talk: t > 1.55 && t < 2.2 ? { open: 0.3 * Math.abs(Math.sin(t * 14)) } : 0 }, t);
    hero.g.position.set(x, y + hero.g.position.y, z); hero.g.rotation.y = 0; push.push([x, z, 0.6]);  // HD rig: body side-on (+x), face looks along local +z = toward camera
    const u = t / C1; camKeys(camera, [[[x - 0.9, y + 1.95, z + 1.3], [x, y + 1.78, z]], [[x - 0.45, y + 1.86, z + 1.0], [x, y + 1.8, z]], [[x - 0.1, y + 1.83, z + 1.02], [x, y + 1.77, z]]], u, 38);
  } else if (t < C2) {                                            // 2) walk the village path, neighbour waves over the fence, hero waves back
    const u = t - C1; const m = moveAlong(t, [[-31, 9.8], [-18, 7.2], [-8, 4.6]], { speed: 1.45, t0: C1 - 0.6, seed: 1 }); const gh = gy(m.x, m.z);
    let p = m.pose; const wv = springStep(u - 1.2, 8, 0.75) - springStep(u - 3.2, 8, 0.8); const Wv = ACT.wave(u - 1.0);
    p = { ...p, aR: wsum([p.aR, Wv.aR], [1 - wv, wv]), handR: wsum([HAND.relax, HAND.open], [1 - wv, wv]), palmR: 1.5 * wv, yaw: 0.35 + 0.5 * wv, emo: wv > 0.3 ? 'happy' : 'smile' };
    hero.pose({ ...p, x: 0, z: 0 }, t); hero.g.position.set(m.x, gh + p.y, m.z); hero.g.rotation.y = m.yaw - Math.PI / 2; push.push([m.x, m.z, 0.65]);
    const pal = pals[0]; pal.g.visible = true; const px = -25.2, pz = 5.0; const pw = ACT.wave(u - 0.7, { dur: 2.8 });
    pal.pose({ ...pw, emo: emoTrack([[0, 'neutral'], [0.6, 'excited'], [2.2, 'happy']], u), talk: chatter(u, 3, u > 0.8 && u < 2.4 ? 0.8 : 0), yaw: 0.2 }, t);
    pal.g.position.set(px, gy(px, pz) + pw.y * pal.h, pz); pal.g.rotation.y = -Math.PI / 2 + 0.5; pal.g.scale.multiplyScalar(pal.h);
    const k = u / (C2 - C1), lx = m.x + (px - m.x) * 0.3 * Math.min(1, wv + 0.3); camKeys(camera, [[[m.x - 2.2, gh + 1.5, m.z + 4.6], [lx, gh + 1.15, m.z - 0.8]], [[m.x + 1.6, gh + 1.7, m.z + 4.3], [lx, gh + 1.2, m.z - 0.8]]], k, 46);
  } else if (t < C3) {                                            // 3) town street: anticipation jump + celebrate, passers-by chat behind him
    const u = t - C2, x = STREET_X0 + 2, z = STREET_Z + 5.0, y = 0.15;
    const pose = poseTrack([[0, (tt) => ACT.idleHD(tt, { seed: 1 })], [0.5, (tt, uu) => ACT.jump(uu)], [1.75, (tt) => ACT.celebrate(tt, { seed: 1 })], [3.0, (tt) => ACT.idleHD(tt)]], u, { w: 14, z: 0.8 });
    const emo = emoTrack([[0, 'determined'], [0.6, 'excited'], [1.7, 'laugh'], [3.0, 'happy']], u);
    hero.pose({ ...pose, x: 0, z: 0, emo, yaw: 0.25 }, t); hero.g.position.set(x, y + (pose.y ?? 0.9), z); hero.g.rotation.y = Math.PI / 2;   // faces the road (-z)
    for (const [i, path, sp, t0] of [[1, [[x - 9, z + 1.4], [x + 9, z + 1.4]], 1.2, C2 - 1.2], [2, [[x + 10, z + 2.0], [x - 10, z + 2.0]], 1.05, C2 - 2.0]]) { const pp = pals[i]; pp.g.visible = true;
      const mm = moveAlong(t, path, { speed: sp, t0, seed: i }); pp.pose({ ...mm.pose, x: 0, z: 0, emo: 'smile', talk: chatter(t, i * 3, 0.7), yaw: -0.5, gaze: [-0.4, 0] }, t);
      pp.g.position.set(mm.x, 0.15 + mm.pose.y * pp.h, mm.z); pp.g.rotation.y = mm.yaw - Math.PI / 2; pp.g.scale.multiplyScalar(pp.h); }
    const k = u / (C3 - C2); camKeys(camera, [[[x + 2.4, 0.6, z - 3.6], [x, 1.35, z]], [[x + 0.8, 0.7, z - 3.9], [x, 1.55, z]], [[x - 1.8, 0.9, z - 3.6], [x - 0.3, 1.7, z + 2]]], k, 50);
  } else {                                                        // 4) dusk drone pull-back over the lake, town lights coming on
    const u = t - C3, x = -2, z = 3.5, y = gy(x, z); const pt = ACT.point(u - 0.3, { up: 0.35 });
    hero.pose({ ...pt, x: 0, z: 0, emo: emoTrack([[0, 'happy'], [0.8, 'excited']], u), yaw: 0.55 }, t); hero.g.position.set(x, y + pt.y, z); hero.g.rotation.y = Math.PI / 2 + 0.25; push.push([x, z, 0.6]);
    const k = u / (duration - C3); camKeys(camera, [[[x + 1.4, y + 1.5, z + 2.6], [x, y + 1.2, z]], [[x + 6, y + 5, z + 9], [x - 0.5, y + 0.8, z - 4]], [[x + 13, y + 15, z + 22], [x + 2, y, z - 26]]], k, 48);
  }
  L.tick(t, push); sky.update(t, camera, V.set(camera.position.x * 0.5 + hero.g.position.x * 0.5, 0, camera.position.z * 0.5 + hero.g.position.z * 0.5));
}
export function render({ renderer, scene, camera }, t) {
  const cutB = [C1, C2, C3].reduce((b, c) => Math.max(b, Math.exp(-Math.abs(t - c) * 14) * 0.09), 0);   // zoom-blur through each cut
  post.frame({ drawA: () => renderer.render(scene, camera), blur: cutB, vig: 0.3, sat: 1.1 });
}
