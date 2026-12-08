// "Laser Eyes Guy Gets Mad at Everything… Then at Himself" — stick man HD + L12 laser/destruction kit.
// Dale (black, red scarf) has laser eyes. 4 triggers, each ends in a beam kill + splash blast with a real crater; the radius
// escalates (4 -> 8 -> 14 -> 40 m). Mirror -> guilt -> SUPERNOVA -> space -> Earth pops -> the fry survived (loops to the hook).
import * as THREE from 'three';
import { makeSky } from '/engine/kit/sky.js';
import { makeLand, valley, grass, flowers, rocks, forest, lake, fence, distPath, craterCut } from '/engine/kit/land.js';
import { makeHouse, makeApartment, makeStreet } from '/engine/kit/build.js';
import { makeStickManHD } from '/engine/kit/hero.js';
import { emoTrack, chatter } from '/engine/kit/emote.js';
import { ACT, HAND, moveAlong, springStep, wsum, plant } from '/engine/kit/anim.js';
import { addLooks, pickLook, applyLook } from '/engine/kit/looks.js';
import { loadModel, loadAnimated, repaint } from '/engine/kit/models.js';
import { makeFX } from '/engine/kit/laser.js';
import { makePost } from '/engine/kit/post.js';
import { spaceWorld } from '/engine/kit/space.js';
import { vendingMachine, bicycle, fry, friesCarton, handMirror, earth, planetBurst } from '/project/props.js';
import { makeHUD } from '/project/hud.js';

export const duration = 57.6;
export const fps = 30;
export const subframes = 2;
// ---------- beats (estimated voice pace; retimed to the real voice later) ----------
const CUT = [3.4, 11.0, 17.6, 23.6, 31.0, 45.6, 53.6];
const B1 = 8.95, B2 = 16.0, B3 = 21.55, B4 = 27.6, SN = 44.6, POP = 52.5;
export const vo = [
  { t: 0.25, text: 'This is Dale. Dale has laser eyes… and the patience of a toaster.' },
  { t: 5.45, text: 'A seagull steals his very last fry. Dale is… miffed.' },
  { t: 11.2, text: 'The vending machine eats his dollar. The chips hang… by one corner. Fuming.' },
  { t: 17.75, text: 'A slow walker on a narrow sidewalk… stops dead. Livid.' },
  { t: 23.9, text: 'Three a.m. A car alarm. Forty minutes. Apoplectic.', wps: 2.2 },
  { t: 31.5, text: 'Then… silence. In a broken mirror, he finally sees the most annoying thing in town.', wps: 2.5 },
  { t: 38.3, text: 'Him.', wps: 1.2 },
  { t: 39.7, text: 'The guilt hits… and Dale gets mad at Dale.' },
  { t: 43.4, text: 'Full… supernova.', wps: 1.4 },
  { t: 46.2, text: "He looks down at everything he's ruined… and lets it all out." },
  { t: 51.0, text: 'So Earth… went pop.', wps: 2 },
  { t: 54.2, text: 'And somehow… the fry survived.', wps: 2.2 },
];
const D = (a, b) => ({ start: a, end: b, move: 'drone', from: { pos: [0, 2, 3], look: [0, 1.6, 0] }, to: { pos: [0, 2.1, 3], look: [0, 1.6, 0] } });
const W = (c) => ({ start: c - 0.12, end: c + 0.12, move: 'swoosh', from: { pos: [0, 2, 3], look: [0, 1.6, 0] }, to: { pos: [0.1, 2, 3], look: [0, 1.6, 0] } });
export const shots = CUT.reduce((a, c, i) => [...a, D(i ? CUT[i - 1] + 0.12 : 0, c - 0.12), W(c)], []).concat([D(CUT.at(-1) + 0.12, duration)]);
// ---------- world layout (L11 valley/village/town) ----------
const PATH = [[-46, 16], [-26, 10], [-12, 5], [0, 2], [12, -2], [20, -9], [24, -16]];
const STREET_Z = -24, STREET_X0 = 4, SX = STREET_X0 + 3;   // SX: street centre x (extended east to the vending machine)
const LAKE = { x: 24, z: 20, r: 10, rx: 13, rz: 8.5, y: -1.15, depth: 2.4 };
const HOUSES = [[-30, 2.5, 0.25, { porch: true, seed: 3 }], [-17, -4.5, 0.15, { wall: 'brick', color: '#a05a44', roof: 'hip', roofTex: 'shingle', roofColor: '#4a4f58', floors: 1, seed: 6, w: 7 }],
  [-22, 19.5, Math.PI - 0.3, { color: '#d9e4ea', roofColor: '#5a3a2a', seed: 8, w: 7.5, shutterColor: '#8a3a3a' }], [-6, 13, Math.PI - 0.1, { wall: 'plaster', color: '#f0dcb4', roofColor: '#a3452e', seed: 11, floors: 2, porch: true }]];
// trigger sets
const D1 = [21, 9.0], TABLE = [26.5, 9.8];                                   // 1: lakeside, picnic table
const VM = [29, -30.9], D2a = [28.55, -29.75], D2b = [27.9, -29.0];          // 2: end of the street, vending machine
const WALK3 = [[-7.6, -29.4], [-8.3, -29.85], [-9.0, -29.35], [-9.7, -29.85], [-10.4, -29.55]], DALE3 = [[-6.2, -29.6], [-6.9, -29.15], [-7.6, -30.05], [-8.3, -29.3], [-9.2, -29.6]];
const CAR = [-9, 4.4], DOOR4 = [[-28.9, 6.8], [-27.6, 7.6], [-26.4, 8.0]], D4 = [-26.4, 8.0];   // 4: night street, Dale's porch
const SP = new THREE.Vector3(0, 0, 9000);                                     // space set, beyond the far plane from the world (its debris never in shot)
const base = valley({ flat: 34, hills: 2.2, mount: 120 });
let dollar, sky, L, fx, hero, walker, gull, car, vm, bag2, carton, fryM, mirror, post, hud, eyes, world, spaceG, planet, burst, street, trail;
const houses = [], apts = [], carLights = [], spaceLights = [];
const V = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3(), V4 = new THREE.Vector3(), Y0 = new THREE.Vector3();
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const win = (t, a, b, ea = 0.08, eb = 0.12) => sm(a, a + ea, t) * (1 - sm(b - eb, b, t));
const lerp = (a, b, k) => a + (b - a) * k;
// ground under (x, z): sidewalk top in town, terrain elsewhere; G adds every crater formed by t
const gy = (x, z) => { const dz = Math.abs(z - STREET_Z); if (x > SX - 33 && x < SX + 33 && dz < 7.42) return dz > 4.2 ? 0.15 : 0; return L.h(x, z); };
const G = (x, z, t) => gy(x, z) + fx.craterAt(x, z, t);
// head yaw that turns Dale's face toward a world point (HD rig: face along local +z, body along local +x)
const faceYaw = (px, pz, ry, tx, tz) => { const dx = tx - px, dz = tz - pz; return Math.atan2(dx * Math.cos(ry) - dz * Math.sin(ry), dx * Math.sin(ry) + dz * Math.cos(ry)); };
const aimRy = (px, pz, tx, tz, k = 0.75) => Math.atan2(tx - px, tz - pz) - k;     // body yaw that leaves the target 0.75 rad off the face axis (3/4 view)

export async function setup({ scene, renderer, camera }) {
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  camera.far = 6000; camera.updateProjectionMatrix();
  sky = makeSky(THREE, scene, renderer, { preset: 'golden', shadowSize: 24 });
  world = new THREE.Group(); scene.add(world);
  const flats = HOUSES.map(([x, z]) => ({ x, z, r: 6.5, y: base(x, z), blend: 6 }));
  for (let x = -14; x <= 30; x += 6) flats.push({ x, z: STREET_Z, r: 13, y: 0, blend: 8 });
  L = makeLand(THREE, { height: base, path: PATH, pathW: 1.4, lakes: [LAKE], flats }); world.add(L.terrain);
  fx = makeFX(THREE, scene, { ground: (x, z) => gy(x, z) });
  // ---- blasts (registered first: placement below keeps clutter out of the craters) ----
  const BL = [{ t0: B1, pos: [TABLE[0], 0, TABLE[1]], r: 4 }, { t0: B2, pos: [VM[0], 0.15, VM[1]], r: 8, spare: [D2b[0], D2b[1], 0.75] },
    { t0: B3, pos: [WALK3.at(-1)[0], 0.15, WALK3.at(-1)[1]], r: 14, spare: [DALE3.at(-1)[0], DALE3.at(-1)[1], 0.8] },
    { t0: B4, pos: [CAR[0], 0, CAR[1]], r: 40, power: 1.4, life: 3.4, spare: [D4[0], D4[1], 1.5] }];
  for (const b of BL) { b.pos[1] = gy(b.pos[0], b.pos[2]); fx.blast(b); }
  const inBlast = (x, z, pad = 2) => BL.some((b) => Math.hypot(x - b.pos[0], z - b.pos[2]) < b.r + pad);
  const inCrater = (x, z) => BL.some((b) => Math.hypot(x - b.pos[0], z - b.pos[2]) < b.r * 0.5 * 1.7);
  const inTown = (x, z) => z < STREET_Z + 13 && z > STREET_Z - 16 && x > -16 && x < 36;
  const inHouse = (x, z) => HOUSES.some(([hx, hz]) => Math.hypot(x - hx, z - hz) < 6.2);
  const inLake = (x, z) => Math.hypot((x - LAKE.x) / LAKE.rx, (z - LAKE.z) / LAKE.rz) < 1.15;
  const open = (x, z) => !inTown(x, z) && !inHouse(x, z) && !inLake(x, z) && distPath(x, z, PATH) > 1.0 && Math.hypot(x - TABLE[0], z - TABLE[1]) > 2.6 && Math.hypot(x - D1[0], z - D1[1]) > 0.8;
  world.add(grass(THREE, L, { n: 90000, area: [-40, 32, -10, 30], keep: open }).mesh);
  world.add(flowers(THREE, L, { n: 2500, area: [-40, 32, -8, 30], keep: open }));
  world.add(rocks(THREE, L, { n: 70, area: [-60, 60, -40, 60], keep: (x, z) => open(x, z) && distPath(x, z, PATH) > 2 && !inCrater(x, z) }));
  const trees = [], loose = []; let s = 9; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 420; i++) { const a = r() * 6.28, d = 16 + r() * 120; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (!open(x, z) || distPath(x, z, PATH) < 3.5 || Math.hypot(x, z - 4) < 14 || Math.hypot(x - 23, z - 8) < 13) continue;   // keep the lakeside set + its camera moves clear
    const it = [x, z, d > 60 ? 'pine' : ['oak', 'birch', 'oak', 'bush', 'pine'][i % 5], 0.8 + r() * 0.5]; (inBlast(x, z, 1) ? loose : trees).push(it); }
  world.add(forest(THREE, L, trees));
  for (const it of loose) { const tg = forest(THREE, L, [it]); world.add(tg); fx.prop(tg, { kind: 'plant', n: 26, mode: 'shatter' }); }   // trees in a blast radius splinter + burn
  world.add(lake(THREE, L, sky, LAKE));
  const fen = fence(THREE, L, [[-12, 9], [-2, 9.6], [2, 8.6]]); world.add(fen); fx.prop(fen, { kind: 'wood', n: 40 });
  for (const [x, z, ry, o] of HOUSES) { const h = makeHouse(THREE, o); h.g.position.set(x, base(x, z), z); h.g.rotation.y = ry; world.add(h.g); houses.push(h);
    fx.prop(h.g, { kind: o.wall === 'brick' ? 'brick' : 'wood', n: 230, colors: [o.color ?? '#e8dcc6', o.roofColor ?? '#9a4030', '#6e6258', '#3a2a1e'] }); }
  // town street: furniture zones cleared where blasts land (real props go there); every surface gets the crater cut
  street = makeStreet(THREE, { len: 66, w: 8, lights: 3, cross: 8, clear: [[VM[0] - SX, VM[1] - STREET_Z, 10], [WALK3.at(-1)[0] - SX, WALK3.at(-1)[1] - STREET_Z, 15.5]] });
  street.g.position.set(SX, 0, STREET_Z); world.add(street.g); Object.values(street.mats).forEach((m) => m?.isMaterial && craterCut(THREE, m, L.U));
  const AP = [[-12, 'CAFE', 'brick', '#a65a42', 6, '#c8323c'], [3, 'BAKERY', 'plaster', '#e8d3a8', 5, '#2f6b4a'], [17, 'BOOKS', 'brick', '#7a4a3a', 7, '#2a4a8a']];
  for (const [x, shop, wall, color, floors, awnA] of AP) { const a = makeApartment(THREE, { w: 12.5, d: 10, floors, wall, color, shop, awnA, seed: x + 20 }); a.g.position.set(x, 0.15, STREET_Z - 12); world.add(a.g); apts.push(a);
    fx.prop(a.g, { kind: wall === 'brick' ? 'brick' : 'stone', n: 260, colors: [color, '#5a5048', '#c9c2b4', '#2a2a2e'] });
    const b = makeApartment(THREE, { w: 12, d: 10, floors: floors - 1, wall: wall === 'brick' ? 'plaster' : 'brick', color: wall === 'brick' ? '#d9c9a8' : '#94503c', seed: x + 40 }); b.g.position.set(x + 1, 0.15, STREET_Z + 12); b.g.rotation.y = Math.PI; world.add(b.g); apts.push(b);
    fx.prop(b.g, { kind: 'brick', n: 240, colors: [wall === 'brick' ? '#d9c9a8' : '#94503c', '#5a5048', '#c9c2b4'] }); }
  world.add(forest(THREE, L, street.treeSpots.map(([x, z]) => [x + SX, z + STREET_Z, 'oak', 0.55])));
  // ---- props per set (auto-upgraded models; every one is a splash victim) ----
  const P = async (name, size, x, z, ry = 0, po = {}, o = {}) => { const m = await loadModel(THREE, name, { size, ...o }); m.position.set(x, gy(x, z), z); m.rotation.y = ry; world.add(m); fx.prop(m, po); return m; };
  const tbl = await P('wooden_picnic_table', 1.9, TABLE[0], TABLE[1], 0.3, { kind: 'wood', n: 40 });
  await P('painted_wooden_bench', 1.6, 25.2, 10.1, 0.2, { kind: 'wood', n: 30 }); await P('metal_trash_can', 0.95, 28.9, 10.0, 0, { kind: 'metal', n: 18 });
  await P('street_lamp_01', 4.2, 29.2, 7.0, 0, { kind: 'metal', mode: 'topple' });
  vm = vendingMachine(THREE, { flip: true }); vm.position.set(VM[0], 0.15, VM[1]); world.add(vm); fx.prop(vm, { kind: 'metal', n: 70, colors: ['#c4202a', '#1b1d22', '#ffcf2a', '#3a8bff', '#b9bec6'] });
  for (const [x, c] of [[32.4, '#2a7bd8'], [33.3, '#e8a21a']]) { const bk = bicycle(THREE, c); bk.position.set(x, 0.15, -31.0); bk.rotation.y = 1.2; world.add(bk); fx.prop(bk, { kind: 'metal', n: 16 }); }
  await P('painted_wooden_bench', 1.6, 25.4, -31.0, 0, { kind: 'wood', n: 30 }); await P('metal_trash_can', 0.95, 26.6, -28.6, 0, { kind: 'metal', n: 18 });
  await P('street_lamp_01', 4.6, 31.8, -28.5, 0, { kind: 'metal', mode: 'topple' }); await P('WoodenChair_01', 0.95, 34.0, -30.4, 0.6, { kind: 'wood', n: 14 });
  await P('fire_hydrant', 0.8, -7.4, -28.5, 0, { kind: 'red', mode: 'topple' }, { drop: /aged|rust/ }); await P('street_lamp_01', 4.6, -14.6, -28.5, 0, { kind: 'metal', mode: 'topple' });
  await P('modular_street_seating', 2.2, -12.0, -30.9, 0, { kind: 'wood', n: 30 }); await P('metal_trash_can', 0.95, -5.6, -28.6, 0, { kind: 'metal', n: 18 });
  for (const x of [-13.6, -11.2]) await P('WoodenChair_01', 0.95, x, -30.6, x, { kind: 'wood', n: 14 });
  const st3 = forest(THREE, L, [[-16.0, -28.6, 'oak', 0.6]]); st3.children.forEach((m) => m.position.y += 0.15); world.add(st3); fx.prop(st3, { kind: 'plant', mode: 'topple' });
  car = await loadModel(THREE, 'car_suv_mmc', { size: 4.6, edge: 0.012 }); repaint(THREE, car, 'body', { color: '#0e6e63' }); car.position.set(CAR[0], gy(...CAR), CAR[1]); car.rotation.y = Math.atan2(12, -3) - Math.PI / 2; world.add(car);
  fx.prop(car, { kind: 'metal', n: 90, colors: ['#0e6e63', '#1b1d22', '#c9cdd3', '#0a4a42'] });
  for (const s of [-1, 1]) { const l = new THREE.PointLight('#ff9a2a', 0, 14, 1.8); car.add(l); l.position.set(s * 0.9, 0.9, 0); carLights.push(l);
    for (const e of [-2.15, 2.15]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), new THREE.MeshBasicMaterial({ color: '#ffb040', toneMapped: false })); b.position.set(s * 0.82, 0.92, e); car.add(b); carLights.push(b); } }
  // ---- cast ----
  hero = makeStickManHD(THREE, { seed: 1 }); scene.add(hero.g); eyes = fx.eyeBeams(hero);
  walker = makeStickManHD(THREE, { skin: '#ffffff', seed: 5, iris: '#3a5a2a', iris2: '#7a9a4a' }); const lk = pickLook(23); applyLook(addLooks(THREE, walker), lk); walker.h = lk.h; world.add(walker.g);
  const phone = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.15, 0.075), new THREE.MeshStandardMaterial({ color: '#16181c', roughness: 0.3, emissive: '#6fa8ff', emissiveIntensity: 0.15 })); phone.position.set(0, 0.09, 0.02); walker.handRigs.R.g.add(phone);
  fx.char(walker.g, { t: B3 - 0.2, center: [WALK3.at(-1)[0], 1.0, WALK3.at(-1)[1]], size: [0.5, 1.8, 0.5], crumble: 0.6, blowDir: [-1.2, 0.3, 0] });
  gull = await loadAnimated(THREE, 'seagull', { size: 0.9, edge: 0.01 }); world.add(gull.g);
  fx.char(gull.g, { t: B1 - 0.25, center: [TABLE[0], gy(...TABLE) + 1.6, TABLE[1]], size: [0.7, 0.4, 0.7], crumble: 0.45, ash: 80 });
  carton = friesCarton(THREE); hero.handRigs.L.g.add(carton); carton.position.set(0, 0.07, 0.03);
  fryM = fry(THREE); scene.add(fryM);
  dollar = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.065), new THREE.MeshStandardMaterial({ color: '#7fb07a', roughness: 0.8, side: THREE.DoubleSide })); dollar.position.set(0, 0.1, 0.03); dollar.rotation.set(0, Math.PI / 2, Math.PI / 2); hero.handRigs.R.g.add(dollar);
  bag2 = vm.userData.bagMesh.clone(); bag2.visible = false; world.add(bag2);
  mirror = handMirror(THREE, renderer); world.add(mirror);
  trail = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.6, 1, 16, 1, true).translate(0, 0.5, 0), new THREE.ShaderMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, uniforms: { uA: { value: 0 } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform float uA; varying vec2 vU; void main(){ float e = sin(vU.x * 3.1416); gl_FragColor = vec4(vec3(2.6, 0.35, 0.12) * e * e * vU.y * uA, 1.); }' })); trail.visible = false; scene.add(trail);
  fx.build(); L.burn(fx.burnZones());
  // ---- space set ----
  spaceG = new THREE.Group(); spaceG.position.copy(SP); spaceG.visible = false; scene.add(spaceG); spaceWorld(THREE, spaceG);
  planet = earth(THREE, 26); planet.position.set(0, -46, -26); spaceG.add(planet); burst = planetBurst(THREE, 26); burst.position.copy(planet.position); spaceG.add(burst);
  const key = new THREE.DirectionalLight('#fff4e8', 2.6); key.position.set(30, 20, 40); spaceG.add(key, key.target); const fill = new THREE.HemisphereLight('#6a7aff', '#ff6a3a', 0.5); spaceG.add(fill);
  const boom = new THREE.PointLight('#ff7a2a', 0, 400, 1.2); boom.position.copy(planet.position); spaceG.add(boom); spaceLights.push(key, fill, boom);
  hud = makeHUD(document.getElementById('stage'), { levels: [{ t: 0, v: 0.06 }, { t: B1, v: 0.25, name: 'MIFFED' }, { t: B2, v: 0.45, name: 'FUMING' }, { t: B3, v: 0.65, name: 'LIVID' }, { t: B4, v: 0.86, name: 'APOPLECTIC' },
    { t: 39.0, v: 0.5, name: 'GUILTY' }, { t: 42.2, v: 1.0, name: 'MAXIMUM' }], shatterT: 44.3, showFrom: CUT[0], showUntil: 47.5, lensHit: 2.45, lensOff: CUT[0],
    flashes: [{ t: 2.42, k: 0.22, red: true }, { t: B1, k: 0.45 }, { t: B2, k: 0.55 }, { t: B3, k: 0.65 }, { t: B4, k: 0.9, decay: 3.5 }, { t: SN, k: 0.7, decay: 4 }, { t: POP, k: 1, decay: 2.2 }] });
  post = makePost(THREE, renderer, { bloom: 0.3, threshold: 1.0, radius: 0.55 });
}
// ---------- camera: centripetal Catmull-Rom through timed keys [t, pos, look, fov]; the drone never stops ----------
const CV = new Map();
function camT(cam, keys, t, id) { let c = CV.get(id); if (!c) { c = { p: new THREE.CatmullRomCurve3(keys.map((k) => new THREE.Vector3(...k[1])), false, 'centripetal'), l: new THREE.CatmullRomCurve3(keys.map((k) => new THREE.Vector3(...k[2])), false, 'centripetal') }; CV.set(id, c); }
  let i = 0; while (i < keys.length - 2 && t >= keys[i + 1][0]) i++; const u = Math.min(1, Math.max(0, (t - keys[i][0]) / (keys[i + 1][0] - keys[i][0]))); const e = u * u * (3 - 2 * u) * 0.35 + u * 0.65;
  const pr = (i + e) / (keys.length - 1); cam.position.copy(c.p.getPoint(pr)); cam.lookAt(c.l.getPoint(pr)); cam.fov = lerp(keys[i][3] ?? 45, keys[i + 1][3] ?? 45, e); cam.updateProjectionMatrix(); }
// ---------- poses ----------
const fistUp = (p, k) => ({ ...p, handL: wsum([p.handL ?? HAND.relax, HAND.fist], [1 - k, k]), handR: wsum([p.handR ?? HAND.relax, HAND.fist], [1 - k, k]) });
function firePose(t, k, o = {}) { const p = ACT.idleHD(t, { seed: 1 }); const tr = Math.sin(t * 47) * 0.012 * k;
  return fistUp({ ...p, aL: wsum([p.aL, [-0.42, 0.55, 0.18]], [1 - k, k]), aR: wsum([p.aR, [-0.36, 0.5, 0.16]], [1 - k, k]), lL: wsum([p.lL, [0.2, 0.12, 0.06]], [1 - k, k]), lR: wsum([p.lR, [-0.2, 0.1, 0.06]], [1 - k, k]),
    lean: p.lean + 0.14 * k + tr, squash: -0.03 * k, ...o }, k); }
let curSky = '';
function setSky(name, scene) { if (curSky === name) return; curSky = name; if (name === 'space') { sky.sun.intensity = 0; sky.hemi.intensity = 0.05; return; } sky.set(name); if (name === 'night') { sky.hemi.intensity = 1.05; sky.sun.intensity = 1.0; } } // readable moonlit night
let fogRef = null;
export function update(t, { camera, scene }) {
  fogRef ??= scene.fog; const inSpace = t >= CUT[5]; world.visible = !inSpace; sky.dome.visible = !inSpace; spaceG.visible = inSpace; spaceLights.forEach((l) => (l.visible = inSpace)); scene.fog = inSpace ? null : fogRef; scene.background = inSpace ? new THREE.Color('#05040c') : null;
  setSky(inSpace ? 'space' : t < CUT[3] ? 'golden' : t < CUT[4] ? 'night' : 'dusk', scene);
  const night = t >= CUT[3] && t < CUT[4] ? 1 : 0; houses.forEach((h) => h.setNight(night)); apts.forEach((a) => a.setNight(night)); street.setNight(night, camera.position);
  walker.g.visible = t > CUT[2] - 1 && t < CUT[3]; gull.g.visible = t > 5 && t < CUT[1]; car.visible = true; carton.visible = t < B1 - 0.6; dollar.visible = t > CUT[1] - 0.2 && t < 12.0; fryM.visible = false; mirror.visible = false; bag2.visible = false; trail.visible = false;
  carLights.forEach((l) => { const on = night && t < B4 && Math.sin(t * Math.PI * 2 * 1.6) > 0 ? 1 : 0; if (l.isLight) l.intensity = on * 45; else l.material.color.set(on ? '#ffc060' : '#5a3a10'); });
  let eyeK = 0, eyeTgt = V2.set(0, 0, 0), eyeW = 1, push = [];
  // ===== HOOK (0 - 3.4): calm close-up, eye twitch, irises flare, twin beams straight into the lens =====
  if (t < CUT[0]) { const [x, z] = D1, R0 = 0.95;
    /* hook: frame 1 = extreme eye close-up, eyes already pulsing like a fuse; fast pull-back reveal; forced-calm fry bite; twitch; charge; beams into the lens */
    const pulse = 0.35 + 0.35 * Math.sin(t * 9) ** 2, glow = pulse * (1 - sm(1.7, 2.0, t)) + sm(1.7, 2.3, t) * 1.4; const tw = t > 1.25 && t < 1.65 ? Math.abs(Math.sin((t - 1.25) * 40)) * 0.55 : 0;
    const emo = emoTrack([[0, 'angry'], [0.35, 'smile'], [1.2, 'determined'], [1.7, 'angry'], [2.25, 'rage']], t);
    const sh = t > 1.25 && t < 2.3 ? Math.sin(t * 17) * 0.025 * sm(1.25, 1.5, t) : 0;
    const p0 = ACT.idleHD(t, { seed: 1 }); const p = { ...p0, emo, talk: t < 1.1 ? chatter(t, 2, 0.3) : 0, blink: tw, eyeGlow: glow, aL: [0.55, 1.35, 0.1], handR: HAND.grip, tilt: (p0.tilt ?? 0) + sh };
    camT(camera, [[0, [x + 0.3, 0, z - 0.95], [x, 0, z], 26], [0.85, [x + 0.62, 0, z - 1.75], [x, 0, z], 34], [1.6, [x + 0.5, 0, z - 1.48], [x, 0, z], 33], [2.4, [x + 0.42, 0, z - 1.3], [x, 0, z], 32], [3.4, [x + 0.38, 0, z - 1.18], [x, 0, z], 32]].map((k) => [k[0], [k[1][0], gy(x, z) + 1.83, k[1][2]], [k[2][0], gy(x, z) + 1.76, k[2][2]], k[3]]), t, 'hook');
    placeHero({ ...p, yaw: faceYaw(x, z, R0, camera.position.x, camera.position.z) }, x, z, R0, t); push.push([x, z, 0.6]);
    fryM.visible = true; hero.g.updateMatrixWorld(true); hero.handRigs.R.g.getWorldPosition(fryM.position); fryM.position.y += 0.06; fryM.rotation.set(0.2, 0, 0.15); fryM.scale.setScalar(1);
    if (t > 2.35) { eyeK = win(t, 2.35, CUT[0] + 0.2, 0.05, 0.01); camera.getWorldDirection(V); eyeTgt.copy(camera.position).addScaledVector(V, -1.2); eyeW = 0.3; }   // aimed past the lens: the beams come straight at the viewer
    fx.shakeCam(camera, t); if (t > 2.4) { const a = 0.025 * Math.exp(-(t - 2.4) * 2); camera.position.x += Math.sin(t * 83) * a; camera.position.y += Math.sin(t * 67) * a; }
  }
  // ===== 1: SEAGULL (3.4 - 11.0) =====
  else if (t < CUT[1]) { const [x, z] = D1, R0 = 0.95, g0 = gy(x, z), tg = gy(...TABLE);
    const tGrab = 6.6, tLand = 7.6; const k1 = win(t, 4.6, tGrab + 0.5, 0.5, 0.35), shock = springStep(t - tGrab, 14, 0.5);
    const emo = emoTrack([[0, 'happy'], [4.6, 'love'], [tGrab, 'shock'], [7.25, 'angry'], [7.9, 'rage'], [B1 + 0.6, 'smug'], [10.2, 'determined']], t);
    let p = ACT.idleHD(t, { seed: 1 }); const mo = sm(5.7, 6.35, t) * (1 - sm(tGrab, tGrab + 0.25, t)); /* about to eat it: fry up to the open mouth, head back a touch */
    p = { ...p, aL: [0.55, 1.35, 0.1], aR: wsum([p.aR, [1.2, 2.15, 0.3]], [1 - k1, k1]), handR: wsum([HAND.relax, HAND.grip], [1 - k1, k1]), talk: mo * 0.95, tilt: (p.tilt ?? 0) - 0.08 * mo };
    if (t > tGrab) p = { ...p, aR: wsum([p.aR, [1.6, 0.3, 0.2]], [1 - shock * 0.5, shock * 0.5]), handR: HAND.open, squash: 0.06 * Math.exp(-(t - tGrab) * 5) * Math.sin((t - tGrab) * 30) };
    const fk = sm(7.7, 8.2, t) * (1 - sm(B1 + 0.8, B1 + 1.6, t)); if (fk > 0) p = firePose(t, fk, {});
    const glow = sm(7.6, 8.3, t) * 1.6 * (1 - sm(B1 + 0.4, 10.4, t) * 0.85); const look = t < tGrab ? [x + 0.6, z - 1.6] : [TABLE[0], TABLE[1]];
    const ryE = Math.atan2(0.6, -1.6) - 0.75, ry = lerp(R0, ryE, mo * 0.85) + sm(7.4, 8.2, t) * (aimRy(x, z, ...TABLE) - R0); /* squares up to the fry while eating */ placeHero({ ...p, emo, eyeGlow: glow, yaw: t > 7.65 && t < 8.3 ? faceYaw(x, z, ry, 22.0, 7.2) * (1 - sm(8.15, 8.3, t)) + faceYaw(x, z, ry, ...look) * sm(8.15, 8.3, t) : faceYaw(x, z, ry, ...look) + (t < tGrab - 0.3 ? 0.15 * Math.sin(t * 0.8) * (1 - mo) : 0), /* glares at us, then turns to fire */ gaze: [0, t > tGrab && t < 7.6 ? 0.4 : 0] }, x, z, ry, t);
    push.push([x, z, 0.6]);
    // gull: glide in over the lake, snatch, hover over the table gloating (flapping), beams -> char
    hero.g.updateMatrixWorld(true); const FH = hero.handRigs.R.g.getWorldPosition(V3); gull.play(0, t * 1.15); const gp = [[5.2, [31, 6.5, 25]], [6.0, [24.5, 3.4, 14.5]], [tGrab, [FH.x, FH.y + 0.05, FH.z]], [7.1, [23.6, 3.0, 7.2]], [tLand, [TABLE[0], tg + 1.7, TABLE[1]]], [11, [TABLE[0] + 0.1, tg + 1.75, TABLE[1]]]];
    let i = 0; while (i < gp.length - 2 && t >= gp[i + 1][0]) i++; const u = sm(0, 1, (t - gp[i][0]) / (gp[i + 1][0] - gp[i][0])) * 0.4 + Math.min(1, Math.max(0, (t - gp[i][0]) / (gp[i + 1][0] - gp[i][0]))) * 0.6;
    const A = gp[i][1], Bp = gp[i + 1][1]; const hov = t > tLand ? Math.sin(t * 5) * 0.06 : 0; gull.g.position.set(lerp(A[0], Bp[0], u), lerp(A[1], Bp[1], u) + hov, lerp(A[2], Bp[2], u));
    const head = t < tLand ? Math.atan2(Bp[0] - A[0], Bp[2] - A[2]) : Math.atan2(x - TABLE[0], z - TABLE[1]); gull.g.rotation.set(t < tLand ? -0.15 : 0.1, head, t < tLand ? 0.25 * Math.sin(t * 2) : 0);
    // the last fry: in his hand -> in the beak -> blasted skyward (it comes back at the end)
    fryM.visible = true; fryM.scale.setScalar(1); hero.g.updateMatrixWorld(true); gull.g.updateMatrixWorld(true);
    if (t < tGrab) { hero.handRigs.R.g.getWorldPosition(fryM.position); fryM.position.y += 0.06; fryM.rotation.set(0.2, 0, 0.15); }
    else if (t < B1 - 0.25) { V.set(0, 0.1, 0.42).applyMatrix4(gull.g.matrixWorld); fryM.position.copy(V); fryM.rotation.set(Math.PI / 2, head, 0); }
    else { const a = t - (B1 - 0.25); fryM.position.set(TABLE[0] - 0.6 * a, tg + 1.8 + 11 * a - 4.9 * a * a, TABLE[1] + 1.4 * a); fryM.rotation.set(a * 9, a * 4, a * 7); }
    if (t > 8.45) { eyeK = win(t, 8.45, B1 + 0.12, 0.06, 0.08); eyeTgt.set(gull.g.position.x, gull.g.position.y + 0.15, gull.g.position.z).lerp(V.set(TABLE[0], tg + 0.4, TABLE[1]), sm(8.75, B1, t)); eyeW = 0.9; }
    camT(camera, [[CUT[0], [22.4, g0 + 1.55, 5.6], [x, g0 + 1.4, z], 40], [5.4, [22.6, g0 + 1.75, 6.0], [x, g0 + 1.5, z], 40], [6.3, [19.05, g0 + 2.0, 7.1], [x, g0 + 1.6, z], 46],
      [7.4, [18.0, g0 + 2.2, 7.35], [x, g0 + 1.6, z], 46], [8.1, [22.0, g0 + 1.8, 7.2], [x, g0 + 1.6, z], 36], [8.6, [18.6, g0 + 2.3, 7.6], [x, g0 + 1.4, z], 48], [9.4, [16.5, g0 + 4.5, 5.5], [x, g0, z], 52], [CUT[1], [14.0, g0 + 8.0, 2.0], [x, g0, z], 54]], t, 'c1');
    { // look target: Dale's head blended toward the gull (once it is near) / the table; from behind his shoulder both line up in depth
      const wg = sm(5.8, 6.4, t) * 0.5 - sm(6.6, 7.4, t) * 0.15 - sm(7.6, 8.05, t) * 0.35 + sm(8.2, 8.6, t) * 0.6 + sm(9.0, 9.6, t) * 0.15;
      const gNear = gull.g.position.distanceTo(V.set(x, g0 + 1.6, z)) < 9; const tgtB = t < 8.3 && gNear ? gull.g.position.clone() : V.set(TABLE[0], tg + 1.0, TABLE[1]).clone();
      camera.lookAt(lerp(x, tgtB.x, wg), lerp(g0 + 1.55, tgtB.y, wg), lerp(z, tgtB.z, wg)); }
    fx.shakeCam(camera, t);
  }
  // ===== 2: VENDING MACHINE (11.0 - 17.6) =====
  else if (t < CUT[2]) { const yb = 0.15, R1 = Math.PI / 2;
    const ins = win(t, 11.2, 12.4, 0.35, 0.3), shake = win(t, 13.7, 14.7, 0.12, 0.15), back = sm(14.7, 15.2, t);
    const x = lerp(D2a[0], D2b[0], back), z = lerp(D2a[1], D2b[1], back);
    const emo = emoTrack([[0, 'smile'], [12.4, 'happy'], [13.15, 'surprise'], [13.5, 'disgust'], [13.8, 'angry'], [14.7, 'rage'], [B2 + 0.7, 'smug']], t);
    let p = ACT.idleHD(t, { seed: 1 }); p = { ...p, aR: wsum([p.aR, [1.5, 0.25, 0.05]], [1 - Math.max(ins, shake), Math.max(ins, shake)]), aL: wsum([p.aL, [1.45, 0.2, 0.05]], [1 - shake, shake]), handR: ins > 0.5 ? HAND.grip : HAND.relax };
    if (shake > 0) p = { ...p, lean: p.lean + 0.1 * shake + Math.sin(t * 38) * 0.05 * shake, handL: HAND.open, handR: HAND.open };
    const fk = sm(15.0, 15.4, t) * (1 - sm(B2 + 0.6, B2 + 1.4, t)); if (fk > 0) p = firePose(t, fk);
    const ry = lerp(R1, aimRy(D2b[0], D2b[1], VM[0], VM[1]), sm(14.8, 15.3, t)); const glow = sm(14.6, 15.2, t) * 1.8 * (1 - 0.8 * sm(B2 + 0.4, 17.2, t));
    const bx = VM[0] + vm.userData.bagX; const look = t < 12.5 || (t > 13.6 && t < 14.7) ? [x + 2, z + 2] : t < 14.7 ? [bx, VM[1] + 0.5] : [VM[0], VM[1]];
    placeHero({ ...p, emo, eyeGlow: glow, yaw: faceYaw(x, z, ry, ...look), gaze: [0, t > 12.5 && t < 13.6 ? -0.15 : 0] }, x, z, ry, t);
    vm.rotation.set(Math.sin(t * 34) * 0.035 * shake, 0, Math.sin(t * 27 + 1) * 0.03 * shake); vm.userData.setBag(sm(12.5, 13.2, t), Math.sin(t * 9) * (shake + 0.3 * Math.exp(-Math.max(0, t - 13.2) * 2)) * (t > 13.2 ? 1 : 0));
    if (t > B2) { bag2.visible = true; const a = Math.min(t - B2, 0.9); const k = a / 0.9; bag2.position.set(lerp(bx, D2b[0] + 0.35, k), lerp(1.55, yb + 0.03, k) + 2.6 * Math.sin(k * Math.PI), lerp(VM[1] + 0.5, D2b[1] - 0.25, k));
      bag2.rotation.set(t - B2 < 0.9 ? (t - B2) * 11 : Math.PI / 2, 0.4, t - B2 < 0.9 ? (t - B2) * 7 : 0.2); bag2.scale.setScalar(1); }
    // dollar bill sliding into the slot
    if (t > 15.25) { eyeK = win(t, 15.25, B2 + 0.1, 0.06, 0.08); eyeTgt.set(VM[0] - 0.05, 1.2, VM[1] + 0.3); eyeW = 1.1; }
    const g0 = 0.15; camT(camera, [[CUT[1], [31.0, g0 + 1.45, -27.4], [28.9, g0 + 1.15, -30.0], 42], [12.4, [30.8, g0 + 1.55, -27.9], [28.9, g0 + 1.25, -30.2], 40], [13.3, [30.0, g0 + 1.85, -29.0], [bx + 0.02, g0 + 1.68, -30.5], 26],
      [14.2, [31.2, g0 + 1.55, -27.6], [28.9, g0 + 1.15, -30.1], 42], [15.1, [31.3, g0 + 1.7, -26.5], [28.25, g0 + 1.2, -29.5], 50], [15.95, [33.0, g0 + 2.6, -25.0], [29.0, g0 + 1.0, -29.8], 50], [CUT[2], [36.6, g0 + 6.4, -19.8], [29, 0.5, -30], 52]], t, 'c2');
    fx.shakeCam(camera, t);
  }
  // ===== 3: SLOW WALKER (17.6 - 23.6) =====
  else if (t < CUT[3]) {
    const m = moveAlong(t, WALK3, { speed: 0.85, t0: 16.2, seed: 5 }), d = moveAlong(t, DALE3, { speed: 1.0, t0: 16.2, seed: 1 });
    walker.pose({ ...m.pose, x: 0, z: 0, emo: emoTrack([[0, 'smile'], [19, 'neutral'], [20.7, 'smile']], t), aR: [1.25, 1.35, 0.15], handR: HAND.grip, gaze: [0.2, -0.6], tilt: 0.25, yaw: 0.6 }, t);
    walker.g.position.set(m.x, G(m.x, m.z, t) + m.pose.y * walker.h, m.z); walker.g.rotation.y = m.yaw - Math.PI / 2; walker.g.scale.multiplyScalar(walker.h);
    const stopT = 20.85, fk = sm(21.0, 21.3, t) * (1 - sm(B3 + 0.6, B3 + 1.4, t)); const bump = springStep(t - stopT, 16, 0.35);
    let p = { ...d.pose }; if (t > stopT) p = { ...p, squash: -0.05 * Math.exp(-(t - stopT) * 6) * Math.cos((t - stopT) * 25), lean: p.lean - 0.12 * Math.exp(-(t - stopT) * 4) };
    if (fk > 0) p = firePose(t, fk);
    const emo = emoTrack([[0, 'determined'], [18.6, 'worried'], [19.5, 'disgust'], [stopT, 'shock'], [21.0, 'rage'], [B3 + 0.7, 'smug']], t);
    const [fx0, fz0] = DALE3.at(-1), ry = lerp(d.yaw - Math.PI / 2, aimRy(fx0, fz0, m.x, m.z), sm(20.9, 21.25, t));
    placeHero({ ...p, emo, eyeGlow: sm(20.95, 21.3, t) * 2 * (1 - 0.8 * sm(B3 + 0.4, 23.2, t)), yaw: faceYaw(d.x, d.z, ry, m.x, m.z) * (t > stopT ? 1 : 0.5) }, d.x, d.z, ry, t);
    if (t > 21.25) { eyeK = win(t, 21.25, B3 + 0.1, 0.06, 0.08); eyeTgt.set(m.x, G(m.x, m.z, t) + 1.15, m.z); eyeW = 1.25; }
    camT(camera, [[CUT[2], [-3.6, 1.75, -28.9], [-8.4, 1.25, -29.6], 44], [19.4, [-4.8, 1.7, -28.5], [-9.4, 1.3, -29.6], 42], [20.4, [-8.0, 2.0, -26.0], [-9.8, 1.4, -29.6], 42],
      [21.1, [-11.4, 1.75, -27.3], [-9.5, 1.45, -29.6], 42], [21.8, [-13.5, 5.0, -19.5], [-10, 1.0, -30], 52], [CUT[3], [-16, 12, -10], [-10, 0, -32], 55]], t, 'c3');
    fx.shakeCam(camera, t);
  }
  // ===== 4: 3 A.M. CAR ALARM (23.6 - 31.0) =====
  else if (t < CUT[4]) { const m = moveAlong(t, DOOR4, { speed: 1.6, t0: 24.4, seed: 1 }), g0 = gy(...D4);
    let p = m.pose; const stomp = Math.abs(Math.sin(t * 7)) * 0.03 * (m.done ? 0 : 1); p = fistUp({ ...p, lean: p.lean + 0.1, squash: -stomp }, 0.8);
    const fk = sm(27.05, 27.35, t) * (1 - sm(B4 + 1.4, B4 + 2.4, t)); if (fk > 0) p = firePose(t, fk);
    const emo = emoTrack([[0, 'angry'], [26.7, 'rage'], [B4 + 1.2, 'determined']], t); const tw = t > 26.75 && t < 27.05 ? Math.abs(Math.sin((t - 26.75) * 45)) * 0.6 : 0;
    const ry = lerp(m.yaw - Math.PI / 2, aimRy(...D4, ...CAR), sm(26.7, 27.0, t));
    placeHero({ ...p, emo, blink: tw, eyeGlow: sm(26.8, 27.15, t) * 2.4 * (1 - 0.7 * sm(B4 + 1, 30, t)), yaw: faceYaw(m.x, m.z, ry, ...(t < 26.7 ? [m.x + 2, m.z + 3] : CAR)) }, m.x, m.z, ry, t);
    hero.g.visible = t > 24.35;
    if (t > 27.15) { eyeK = win(t, 27.15, B4 + 0.1, 0.06, 0.08); eyeTgt.set(CAR[0], gy(...CAR) + 0.9, CAR[1]); eyeW = 1.6; }
    camT(camera, [[CUT[3], [8, 9, 6.5], [-9, 0.6, 4.4], 46], [24.7, [-1.5, 3.4, 8.4], [-9, 0.8, 4.4], 44], [25.4, [-11, 16, 17], [-24, 1.5, 7.6], 48],
      [26.3, [-21.8, g0 + 2.1, 12.2], [-26.4, g0 + 1.6, 8.0], 36], [27.15, [-22.3, g0 + 1.95, 9.7], [-26.4, g0 + 1.65, 8.0], 36], [27.62, [-29.5, g0 + 2.6, 10.5], [-18, g0 + 1.2, 6], 50],
      [28.6, [-34, g0 + 12, 17], [-14, 0, 4], 54], [CUT[4], [-31, 46, 52], [-10, -2, 0], 56]], t, 'c4');
    fx.shakeCam(camera, t);
  }
  // ===== 5: DAWN. Silence, the mirror, guilt -> rage at himself -> SUPERNOVA launch (31.0 - 45.6) =====
  else if (t < CUT[5]) { const [x, z] = D4, g0 = gy(x, z), ry = 0;
    const bend = win(t, 33.5, 34.7, 0.45, 0.4), hold = sm(34.4, 35.3, t) * (1 - sm(40.4, 41.0, t)), rage = sm(41.2, 42.6, t);
    let p = ACT.idleHD(t, { seed: 1 }); const pant = Math.sin(t * 5.5) * 0.025 * (1 - sm(33, 35, t));
    p = { ...p, squash: pant, lean: p.lean + 0.08 * (1 - sm(33, 35, t)) };
    if (bend > 0) p = plant({ ...p, lean: p.lean + 0.75 * bend, aR: wsum([p.aR, [0.35, 0.1, 0.1]], [1 - bend, bend]), lL: wsum([p.lL, [0.55, 1.05, 0.05]], [1 - bend, bend]), lR: wsum([p.lR, [0.35, 0.9, 0.05]], [1 - bend, bend]) });
    if (hold > 0) p = { ...p, aR: wsum([p.aR, [1.55, 0.95, 0.1]], [1 - hold, hold]), handR: HAND.grip };
    if (t > 39.2 && t < 41.2) p = { ...ACT.cry(t, { seed: 1 }), aR: p.aR, handR: p.handR };
    if (rage > 0) { const sh = Math.sin(t * 61) * 0.02 * rage; p = fistUp({ ...p, aL: wsum([p.aL, [-0.5, 0.9, 0.35]], [1 - rage, rage]), aR: wsum([p.aR, [-0.5, 0.9, 0.35]], [1 - rage, rage]), lL: wsum([p.lL, [0.22, 0.15, 0.06]], [1 - rage, rage]), lR: wsum([p.lR, [-0.22, 0.15, 0.06]], [1 - rage, rage]), lean: p.lean - 0.12 * rage + sh, squash: -0.04 * rage }, rage); }
    const emo = emoTrack([[0, 'sad'], [32.6, 'worried'], [33.4, 'confused'], [36.4, 'worried'], [38.3, 'shock'], [38.9, 'sad'], [39.6, 'cry'], [41.2, 'pain'], [42.2, 'rage'], [43.5, 'scream']], t);
    const mirYaw = 1.35; const yaw = t > 34.8 && t < 39.2 ? mirYaw : t < 33.5 ? 0.25 + 0.3 * Math.sin(t * 0.5) : t < 34.8 ? 0.9 : 0.1 + 0.25 * Math.sin(t * 1.3) * (1 - rage);
    const glow = 1.0 * (1 - sm(31, 33.5, t)) + 0.15 + sm(41.5, 44.4, t) * 3.2; const lift = t > SN ? 3.2 * (t - SN) + 26 * (t - SN) ** 2 : 0;
    placeHero({ ...p, emo, eyeGlow: glow, yaw, tilt: (p.tilt ?? 0) + (t > 34.8 && t < 39.2 ? 0.12 : 0), tears: t > 39.4 && t < 42 ? 1 : 0, gaze: t > 33.4 && t < 34.6 ? [0.3, -0.7] : [0, 0] }, x, z, ry, t, lift);
    // the mirror: lying face-up at his feet -> in his hand -> dropped over the edge
    mirror.visible = t < 41.8; hero.g.updateMatrixWorld(true);
    if (t < 34.25) { mirror.position.set(x + 0.42, g0 + 0.035, z + 0.05); mirror.rotation.set(-Math.PI / 2, 0, 0.6); }
    else if (t < 40.9) { hero.handRigs.R.g.getWorldPosition(mirror.position); const hk = sm(34.25, 35.2, t); mirror.position.y += 0.16 * hk; hero.head.getWorldPosition(V);
      const q0 = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0.6)); mirror.lookAt(V); const q1 = mirror.quaternion.clone(); mirror.quaternion.copy(q0).slerp(q1, hk); }
    else { const a = t - 40.9; mirror.position.set(x + 0.45 + a * 0.6, g0 + 1.1 + a * 1.2 - 4.9 * a * a, z + 0.2); mirror.rotation.set(a * 7, a * 3, 0.6); }
    // rage aura: red light + ground trembling; launch trail
    if (t > SN) { trail.visible = true; trail.position.set(x, g0 + 0.2, z); trail.scale.set(1, Math.max(0.01, lift + 0.6), 1); trail.material.uniforms.uA.value = 1 - sm(SN + 0.6, CUT[5], t) * 0.4; }
    if (rage > 0) { eyeK = 0; }
    camT(camera, [[CUT[4], [-46, g0 + 13, 24], [x, g0 - 2.5, z], 50], [33.2, [-35.5, g0 + 5.5, 18.5], [x, g0 + 0.6, z], 46], [34.5, [-29.0, g0 + 1.4, 10.9], [x + 0.2, g0 + 0.7, z + 0.1], 40],
      [36.3, [x - 0.04, g0 + 1.72, z - 0.85], [x + 0.42, g0 + 1.62, z + 0.12], 30], [39.1, [x - 0.02, g0 + 1.72, z - 0.8], [x + 0.42, g0 + 1.62, z + 0.12], 26], [39.55, [x - 1.2, g0 + 2.1, z - 1.7], [x, g0 + 1.5, z], 36], [40.0, [x + 1.9, g0 + 1.95, z - 1.3], [x, g0 + 1.5, z], 36], [40.5, [x + 1.4, g0 + 1.75, z + 1.7], [x, g0 + 1.55, z], 36],
      [41.2, [x + 1.9, g0 + 1.25, z + 2.4], [x, g0 + 1.45, z], 40], [43.2, [x + 1.4, g0 + 0.7, z + 3.2], [x, g0 + 1.6, z], 46], [SN, [x + 2.2, g0 - 0.6, z + 4.4], [x, g0 + 2.6, z], 54], [CUT[5], [x + 2.6, g0 + 2.5, z + 4.6], [x, g0 + 26, z], 62]], t, 'c5');
    { const k = sm(34.9, 35.8, t) * (1 - sm(39.15, 39.5, t)); /* hold through 'Him.' */ if (k > 0) { hero.head.getWorldPosition(V); const d = V2.subVectors(V, mirror.position).setY(0).normalize(), sd = Y0.set(-d.z, 0, d.x);
      const cp = V3.copy(V).addScaledVector(d, 0.3).addScaledVector(sd, 0.72).add(V4.set(0, 0.14, 0)); camera.position.lerp(cp, k); /* over the shoulder, into the mirror */
      const lk = V4.copy(mirror.position).lerp(V, 0.15); const q0 = camera.quaternion.clone(); camera.lookAt(lk); const q1 = camera.quaternion.clone(); camera.quaternion.copy(q0).slerp(q1, k);
      mirror.lookAt(V4.copy(V).lerp(camera.position, 0.5 * k)); /* film cheat: angle the glass so the shoulder camera sees his face */ } }
    if (t > 41.2) { const a = (sm(41.2, 44.4, t) * 0.035 + (t > SN ? 0.08 * Math.exp(-(t - SN) * 2) : 0)); camera.position.x += Math.sin(t * 71) * a; camera.position.y += Math.sin(t * 53) * a; }
    fx.shakeCam(camera, t);
  }
  // ===== 6: SPACE. Earth below, the biggest beams yet, Earth pops (45.6 - 53.6) =====
  else if (t < CUT[6]) { const rise = Math.exp(-(t - CUT[5]) * 2.2) * 9; const x = SP.x, z = SP.z, y = SP.y - rise + Math.sin(t * 1.3) * 0.08;
    const pk = sm(POP, POP + 0.4, t); const emo = emoTrack([[0, 'scream'], [46.6, 'sad'], [47.8, 'cry'], [48.8, 'rage'], [POP, 'shock']], t);
    const p = { ...ACT.idleHD(t, { seed: 1 }), aL: [-0.6 - 0.2 * Math.sin(t), 0.6, 0.55], aR: [-0.5 - 0.2 * Math.sin(t + 1), 0.6, 0.55], lL: [0.25, 0.5, 0.1], lR: [-0.05, 0.65, 0.1], handL: HAND.fist, handR: HAND.fist, lean: 0.25, y: 0.9 };
    const glow = 2 + sm(47, 49.6, t) * 3 - pk * 3; const ePx = planet.position.x + SP.x, ePz = planet.position.z + SP.z; /* turns to face the planet, leans over it */
    const tk = sm(45.9, 46.9, t), ryF = aimRy(x, z, ePx, ePz), ry = lerp(-0.4, ryF, tk), yaw = lerp(0.35, faceYaw(x, z, ryF, ePx, ePz), tk);
    hero.pose({ ...p, emo, eyeGlow: glow, tears: t < 49 ? 1 : 0, yaw, gaze: [0, -0.8 * tk], tilt: 0.35 * (1 - tk) }, t); hero.g.position.set(x, y, z); hero.g.rotation.set(0, ry, 0);
    const fd = V3.set(ePx - x, 0, ePz - z).normalize(); hero.g.rotateOnWorldAxis(V4.set(-fd.z, 0, fd.x).normalize(), 0.7 * tk); /* pitch the face down toward Earth */
    const ep = V.copy(planet.position).add(SP); const hitN = Y0.subVectors(V2.set(x, y + 1.6, z), ep).normalize();
    const crack = sm(49.9, POP, t); planet.userData.U.uCrack.value = crack; planet.userData.U.uHit.value.copy(hitN); planet.userData.U.uTime.value = t; planet.visible = t < POP + 0.08;
    burst.userData.set(t - POP, t); spaceLights[2].intensity = (t > POP ? 4000 * Math.exp(-(t - POP) * 0.8) : crack * 400);
    if (t > 49.6 && t < POP + 0.05) { eyeK = win(t, 49.6, POP + 0.05, 0.1, 0.05); eyeTgt.copy(ep).addScaledVector(hitN, 26); eyeW = 2.6; }
    camT(camera, [[CUT[5], [x + 2.6, y + 1.2, z + 5.4], [x, SP.y + 0.6, z], 48], [46.6, [x + 2.4, SP.y + 0.9, z + 1.6], [x, SP.y + 0.7, z - 1], 46], [47.4, [x + 0.55, SP.y - 1.0, z - 1.75], [x, SP.y + 0.7, z - 0.65], 40],
      [48.7, [x + 0.45, SP.y - 0.75, z - 1.45], [x, SP.y + 0.72, z - 0.62], 36], [49.3, [x + 2.2, SP.y + 1.4, z + 0.4], [x, SP.y - 2, z - 2], 44], [50.0, [x + 0.35, SP.y + 2.6, z + 1.3], [x, SP.y - 22.5, z - 13.2], 50],
      [POP, [x + 1.4, SP.y + 4.2, z + 4.5], [x, SP.y - 22, z - 14], 56], [CUT[6], [x + 3.5, SP.y + 5.2, z + 8], [x, SP.y - 24, z - 18], 58]], t, 'c6');
    { const w = sm(46.3, 47.0, t) * (1 - sm(POP + 0.1, POP + 0.9, t)); if (w > 0) { hero.g.updateMatrixWorld(true); const H = hero.head.getWorldPosition(new THREE.Vector3()), E = planet.position.clone().add(SP);
      const dP = E.clone().sub(H).normalize(), sd = new THREE.Vector3().crossVectors(dP, new THREE.Vector3(0, 1, 0)).normalize(), hit = E.clone().addScaledVector(dP, -26);
      const fH = new THREE.Vector3(dP.x, 0, dP.z).normalize(), PA = H.clone().addScaledVector(fH, 1.7).add(new THREE.Vector3(0, -0.45, 0)).addScaledVector(sd, 0.35), PB = H.clone().addScaledVector(dP, -2.3).add(new THREE.Vector3(0, 0.6, 0)).addScaledVector(sd, 0.3);
      const u = sm(48.9, 49.9, t); const tgt = PA.lerp(PB, u).add(new THREE.Vector3(0, 1.6 * Math.sin(Math.PI * u), 0)), lk = H.clone().lerp(hit, u * u * u); /* over the top of his head, never through the body */ /* face from below while he looks down -> swing round the side -> over the shoulder as the beams go in */
      camera.position.lerp(tgt, w); const q0 = camera.quaternion.clone(); camera.lookAt(lk); const q1 = camera.quaternion.clone(); camera.quaternion.copy(q0).slerp(q1, w); camera.fov = lerp(camera.fov, lerp(38, 52, u), w); camera.updateProjectionMatrix(); } }
    const a = t > POP ? 0.3 * Math.exp(-(t - POP) * 1.8) : crack * 0.05; camera.position.x += Math.sin(t * 71) * a; camera.position.y += Math.sin(t * 57) * a;
  }
  // ===== 7: the fry survived (53.6 - end): debris drifts, the fry spins past, Dale's eye twitches (loops to the hook) =====
  else { const x = SP.x, z = SP.z, y = SP.y + Math.sin(t * 1.3) * 0.08; burst.userData.set(t - POP, t); planet.visible = false; spaceLights[2].intensity = 4000 * Math.exp(-(t - POP) * 0.8) + 30;
    const p = { ...ACT.idleHD(t, { seed: 1 }), aL: [-0.4, 0.5, 0.45], aR: [-0.35, 0.5, 0.45], lL: [0.2, 0.45, 0.1], lR: [-0.05, 0.6, 0.1], lean: 0.15, y: 0.9 };
    const tw = t > 56.55 && t < 57.1 ? Math.abs(Math.sin((t - 56.55) * 40)) * 0.55 : 0; const emo = emoTrack([[0, 'shock'], [54.4, 'confused'], [55.6, 'determined'], [56.5, 'angry']], t);
    hero.pose({ ...p, emo, blink: tw, eyeGlow: 0.3 + sm(56.5, 57.3, t) * 1.2, yaw: 0.2, gaze: t < 55.6 ? [0.5, 0.1] : [0.1, 0] }, t); hero.g.position.set(x, y, z); hero.g.rotation.y = -0.4;
    fryM.visible = true; const a = t - CUT[6]; fryM.position.set(x + 1.6 - a * 0.55, y + 1.00 + Math.sin(a * 0.9) * 0.08, z + 0.9 - a * 0.05); fryM.rotation.set(a * 1.3, a * 0.9, a * 0.7); fryM.scale.setScalar(1);
    const fl = fryM.position; camT(camera, [[CUT[6], [fl.x + 0.05, fl.y + 0.05, fl.z + 0.7], [fl.x - 0.3, fl.y, fl.z - 0.2], 40], [55.4, [x + 0.45, y + 1.01, z + 1.6], [x, y + 0.93, z], 34], [56.4, [x + 0.25, y + 0.99, z + 0.9], [x, y + 0.93, z], 32], [duration, [x + 0.2, y + 0.98, z + 0.72], [x, y + 0.92, z], 30]], t, 'c7');
    if (t < 56.5) { const k = sm(55.9, 56.5, t); /* fry in the foreground, Dale behind it, easing into his close-up */
      const hd = V.set(x, y + 0.93, z), dir = V2.subVectors(fl, hd).normalize(); /* depth stack: camera on the Dale->fry line, fry low in frame, his face behind */
      camera.position.copy(fl).addScaledVector(dir, 0.75).add(V4.set(0, 0.14, 0)).lerp(V3.set(x + 0.25, y + 0.99, z + 0.9), k);
      camera.lookAt(V4.copy(hd).lerp(fl, 0.12 * (1 - k))); camera.fov = 40 - 6 * k; camera.updateProjectionMatrix(); }
  }
  eyes.set(t, eyeTgt, eyeK, { w: eyeW, spread: 0.06 * eyeW });
  fx.update(t, camera); L.tick(t, push); sky.update(t, camera, V.set(camera.position.x * 0.5 + hero.g.position.x * 0.5, 0, camera.position.z * 0.5 + hero.g.position.z * 0.5));
  hud.update(t);
}
function placeHero(p, x, z, ry, t, lift = 0) { hero.pose({ ...p, x: 0, z: 0 }, t); hero.g.position.set(x, G(x, z, t) + hero.g.position.y + lift, z); hero.g.rotation.y = ry; hero.g.visible = true; }
export function render({ renderer, scene, camera }, t) {
  const cutB = CUT.reduce((b, c) => Math.max(b, Math.exp(-Math.abs(t - c) * 14) * 0.09), 0);
  const sh = [B1, B2, B3, B4, POP].reduce((s, b) => Math.max(s, t > b ? Math.exp(-(t - b) * 3) : 0), 0);
  post.frame({ drawA: () => renderer.render(scene, camera), blur: cutB, vig: 0.32, sat: 1.12, ca: sh * 0.004 });
}
