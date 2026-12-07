// What If You Got Swallowed by a Whale? — Stick Man toon preset (L5): 80% cartoon / 20% 3D
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { toon, outline } from '/engine/kit/toon.js';
import { buildUnderwater, waterGradient, makeWhale, SPERM, BLUE, HUMPBACK, makeSquid, buildStomach, buildSurface, buildMouth, addMask, makeLobster, sm, H } from '/engine/kit/sea.js';

export const duration = 57.1;
export const vo = [];
const lerp = (a, b, k) => a + (b - a) * k;
const fade = (t, a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t));

// sets: U underwater (world origin), S stomach (x +1000), O ocean surface (x -1000)
const SX = 1000, OX = -1000, MX = 2000;
const LB = 60, LS = -60, LD = -260, LH = 100;
const P = (x, y, z, lx, ly, lz = 0) => ({ pos: [x, y, z], look: [lx, ly, lz] });
export const shots = [
  { set: 'U', start: 0, end: 3.0, move: 'push', fov: 58, from: P(14.5, -1.8, 10.5, 5.4, -0.9, 1.2), to: P(12.8, -1.6, 8.4, 5.6, -1.0, 1.3) },
  { set: 'U', start: 3.0, end: 3.6, move: 'swoosh', fov: 50, from: P(LB + 8, 3, 16, LB + 2, 0.5, 0), to: P(LB + 1.2, -0.6, 13, LB, 1.2, 0) },
  { set: 'U', start: 3.6, end: 7.6, move: 'push', fov: 50, from: P(LB + 1.2, -0.6, 13, LB, 1.2, 0), to: P(LB + 1.0, -0.2, 11.2, LB, 1.3, 0) },
  { set: 'M', start: 7.6, end: 7.9, move: 'whip', fov: 58, from: P(MX + 4, 0.8, 2.8, MX + 1.5, 0.2, 0), to: P(MX - 1.6, 0.6, 2.0, MX - 4.9, -0.3, 0) },
  { set: 'M', start: 7.9, end: 10.5, move: 'push', fov: 58, from: P(MX - 1.6, 0.6, 2.0, MX - 4.9, -0.3, 0), to: P(MX - 2.6, 0.4, 1.9, MX - 5.4, -0.4, 0) },
  { set: 'U', start: 10.5, end: 10.8, move: 'whip', fov: 55, from: P(LS + 3, -1.5, 12, LS + 3, -2.3, 0), to: P(LS + 9.5, -1.5, 12, LS + 7.5, -2.3, 0) },
  { set: 'U', start: 10.8, end: 12.95, move: 'push', fov: 55, from: P(LS + 10.4, -2.5, 13, LS + 8.3, -3.3, 0), to: P(LS + 10.0, -2.6, 11.6, LS + 8.1, -3.3, 0) },
  { set: 'U', start: 12.95, end: 14.0, move: 'shake', amount: 0.14, fov: 55, from: P(LS + 10.0, -2.6, 11.6, LS + 8.1, -3.3, 0) },
  { set: 'U', start: 14.0, end: 15.5, move: 'push', fov: 50, from: P(LS + 13.5, -1.6, 7.5, LS + 9, -2.6, 0.4), to: P(LS + 12.5, -1.8, 6.2, LS + 9, -2.7, 0.4) },
  { set: 'U', start: 15.5, end: 16.55, move: 'shake', amount: 0.25, fov: 50, from: P(LS + 12.5, -1.8, 6.2, LS + 9, -2.7, 0.4) },
  { set: 'S', start: 16.55, end: 17.25, move: 'static', fov: 60, from: P(0, 0, 0, 0, 0, 0), track: 'slide' },
  { set: 'S', start: 17.25, end: 21.6, move: 'push', fov: 55, from: P(SX + 0.4, -1.6, 4.2, SX, -2.5, 0), to: P(SX + 0.3, -1.9, 3.3, SX, -2.4, 0) },
  { set: 'S', start: 21.6, end: 24.0, move: 'static', fov: 60, from: P(SX + 0.2, -1.2, 4.4, SX, -2.4, -0.5) },
  { set: 'S', start: 24.0, end: 27.3, move: 'shake', amount: 0.12, fov: 60, from: P(SX + 0.2, -1.2, 4.4, SX, -2.4, -0.5) },
  { set: 'S', start: 27.3, end: 27.8, move: 'swoosh', fov: 55, from: P(SX + 33, 1.5, 6, SX + 29.5, -1.3, 0.6), to: P(SX + 29.0, 0.5, 5.8, SX + 27.9, -0.7, 0.9) },
  { set: 'S', start: 27.8, end: 31.3, move: 'push', fov: 55, from: P(SX + 29.0, 0.5, 5.8, SX + 27.9, -0.7, 0.9), to: P(SX + 28.7, 0.3, 5.0, SX + 27.9, -0.6, 1.0) },
  { set: 'U', start: 31.3, end: 31.9, move: 'swoosh', fov: 55, from: P(0, 0, 0, 0, 0, 0), track: 'dive' },
  { set: 'U', start: 31.9, end: 36.4, move: 'static', fov: 55, from: P(0, 0, 0, 0, 0, 0), track: 'dive' },
  { set: 'S', start: 36.4, end: 40.6, move: 'push', fov: 55, from: P(SX + 0.5, -2.0, 3.6, SX, -2.6, 0), to: P(SX + 0.3, -2.3, 2.4, SX, -2.6, 0) },
  { set: 'U', start: 40.6, end: 40.9, move: 'whip', fov: 55, from: P(LH + 14, 9, 9, LH + 14, 15, 0), to: P(LH + 7, 9, 9, LH + 2.6, 14.5, 0) },
  { set: 'U', start: 40.9, end: 44.8, move: 'push', fov: 55, from: P(LH + 7, 9, 9, LH + 2.6, 14.5, 0), to: P(LH + 6.2, 10.5, 7.6, LH + 2.6, 15.5, 0) },
  { set: 'O', start: 44.8, end: 45.4, move: 'swoosh', fov: 50, from: P(OX - 6, 7, 20, OX, 2, 0), to: P(OX + 2.5, 1.6, 15, OX + 1.2, 2.6, 0) },
  { set: 'O', start: 45.4, end: 46.5, move: 'static', fov: 50, from: P(OX + 2.5, 1.6, 15, OX + 1.2, 2.6, 0) },
  { set: 'O', start: 46.5, end: 47.9, move: 'shake', amount: 0.12, fov: 50, from: P(OX + 2.5, 1.6, 15, OX + 1.2, 2.6, 0) },
  { set: 'O', start: 47.9, end: 49.6, move: 'push', fov: 50, from: P(OX + 2.5, 1.6, 15, OX + 1.2, 2.6, 0), to: P(OX + 3.6, 0.9, 7.5, OX + 3.4, 0.3, 1.5) },
  { set: 'U', start: 49.6, end: 52.8, move: 'push', fov: 50, from: P(LH - 9, 5.6, 9.5, LH - 5.5, 4.8, 0), to: P(LH - 9.2, 5.3, 7.8, LH - 6.5, 4.8, 0) },
  { set: 'U', start: 52.8, end: 57.1, move: 'push', fov: 50, from: P(1.0, 1.7, 12.5, 0.3, 0.9, 0), to: P(0.8, 1.4, 10.0, 0.3, 0.6, 0) },
];
const shotAt = (t) => shots.find((s) => t >= s.start && t < s.end) ?? shots[shots.length - 1];

let m0 = null, Mo, ringM, ctx, sets = {}, U, S, O, grad, wS, wB, wH, wH2, squid, man = {}, ring, hud, lob, lobO, torch, torchT, torchBody, fillS, hemiS, bruise;

export async function setup(c) {
  ctx = c; const { scene, renderer } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  scene.fog = new THREE.Fog('#2fb0f0', 8, 60);
  for (const k of ['U', 'S', 'O', 'M']) { sets[k] = new THREE.Group(); scene.add(sets[k]); }
  sets.S.position.x = SX; sets.O.position.x = OX; sets.M.position.x = MX;
  grad = waterGradient(THREE);
  U = buildUnderwater(THREE, sets.U, { spots: [[0, 0], [LB, 0], [LS, 0], [LH, 0]], radius: 30 });
  S = buildStomach(THREE, sets.S);
  Mo = buildMouth(THREE, sets.M);
  ringM = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.06, 10, 48), new THREE.MeshBasicMaterial({ color: '#ff2e3f', depthTest: false, fog: false })); ringM.renderOrder = 50; ringM.position.set(-6.75, -0.45, 0); ringM.rotation.y = Math.PI / 2; sets.M.add(ringM);
  O = buildSurface(THREE, sets.O, scene, { bursts: [{ t0: 44.95, x: 1.6, z: -3, n: 110, speed: 3.5, up: 7, seed: 3, ring: true }, { t0: 47.75, x: 3.6, z: 1.5, n: 60, speed: 2.2, up: 5, seed: 9, ring: true }, { t0: 48.2, x: 0.5, z: -3, n: 70, speed: 3, up: 5, seed: 17 }] });
  hemiS = sets.S.children.find((o) => o.isHemisphereLight);
  // whales + squid
  wS = makeWhale(THREE, SPERM); sets.U.add(wS.g);
  wB = makeWhale(THREE, BLUE); sets.U.add(wB.g);
  wH = makeWhale(THREE, HUMPBACK); sets.U.add(wH.g);
  wH2 = makeWhale(THREE, HUMPBACK); sets.O.add(wH2.g);
  squid = makeSquid(THREE); sets.U.add(squid.g);
  ring = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.05, 10, 40), new THREE.MeshBasicMaterial({ color: '#ff2e3f', depthTest: false, fog: false })); ring.renderOrder = 50; sets.U.add(ring);
  // stick men
  man.U = makeStickMan(THREE); addMask(THREE, man.U); sets.U.add(man.U.g);
  man.S = makeStickMan(THREE); addMask(THREE, man.S); sets.S.add(man.S.g);
  man.M = makeStickMan(THREE); addMask(THREE, man.M); sets.M.add(man.M.g);
  man.D = makeStickMan(THREE, { scarf: false }); addMask(THREE, man.D, { frame: '#3b82ff', snorkel: '#ffd23f' }); sets.U.add(man.D.g);
  man.O = makeStickMan(THREE, { scarf: false }); addMask(THREE, man.O, { frame: '#3b82ff', snorkel: '#ffd23f' }); sets.O.add(man.O.g);
  lob = makeLobster(THREE); man.D.g.add(lob); lobO = makeLobster(THREE); man.O.g.add(lobO);
  bruise = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshBasicMaterial({ color: '#8b3fd9' })); bruise.scale.z = 0.4; bruise.position.set(-0.13, 0.1, 0.18); man.O.head.add(bruise);
  // flashlight for the stomach scenes
  torchBody = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.22, 10), toon(THREE, '#ffd23f')); outline(THREE, torchBody, 0.012); man.S.g.add(torchBody);
  torch = new THREE.SpotLight('#fff2c8', 0, 0, 0.55, 0.6, 1.2); torchT = new THREE.Object3D(); man.S.g.add(torch, torchT); torch.target = torchT;
  fillS = new THREE.PointLight('#ff9fb6', 0, 0, 1.6); sets.S.add(fillS);
  buildHud();
}

// ---------- HUD ----------
function buildHud() {
  const st = document.getElementById('stage'); const css = document.createElement('style');
  css.textContent = `.hud{position:absolute;left:50%;transform:translateX(-50%);font-family:Montserrat,sans-serif;font-weight:900;color:#111;text-align:center;opacity:0;pointer-events:none;white-space:nowrap}
  .card{background:#fff;border:7px solid #111;border-radius:28px;box-shadow:10px 10px 0 #111;padding:16px 36px 12px}
  .big{font-size:84px;line-height:1}.small{font-size:34px;color:#ff2e3f;display:block}.red{color:#ff2e3f}.grn{color:#3fbf1a}
  .bar{width:520px;height:46px;border:7px solid #111;border-radius:23px;margin:10px auto 4px;overflow:hidden;background:#eee}.bar i{display:block;height:100%;background:#ff2e3f}
  .tag{position:absolute;font-family:Montserrat,sans-serif;font-weight:900;font-size:64px;background:#fff;border:7px solid #111;border-radius:22px;box-shadow:8px 8px 0 #111;padding:8px 28px;opacity:0;white-space:nowrap}
  #fader{position:absolute;inset:0;background:#000;opacity:0;pointer-events:none}`;
  document.head.appendChild(css);
  const mk = (id, html, top = '6%') => { const d = document.createElement('div'); d.id = id; d.className = 'hud card'; d.style.top = top; d.innerHTML = html; st.appendChild(d); return d; };
  const tag = (txt, side, top, cls = '') => { const d = document.createElement('div'); d.className = 'tag ' + cls; d.innerHTML = txt; d.style[side] = '50px'; d.style.top = top; st.appendChild(d); return d; };
  const fader = document.createElement('div'); fader.id = 'fader'; st.insertBefore(fader, document.getElementById('cap'));
  hud = {
    fader,
    size: mk('size', `<span class="small">BLUE WHALE</span><span class="big">UP TO <span class="red">30 M</span></span>`),
    narrow: mk('narrow', `<span class="big"><span class="red">✕</span> TOO NARROW</span>`),
    t37: tag('37°C', 'left', '15%', 'red'), air: tag('0% AIR', 'right', '24%'),
    chamber: mk('chamber', `<span class="small">STOMACH</span><span class="big">CHAMBER <span class="red" id="chn">1</span> OF 4</span>`),
    acid: tag('⚠ ACID', 'right', '22%', 'grn'),
    depth: mk('depth', `<span class="small">DEPTH</span><span class="big"><span id="dn">0</span> M</span><div class="bar" style="width:440px"><i id="db" style="background:#1d4ed8;width:0%"></i></div>`),
    o2: mk('o2', `<span class="big">O<sub style="font-size:46px">2</sub> <span id="on" class="red">40%</span></span><div class="bar"><i id="ob" style="width:40%"></i></div>`),
    timer: mk('timer', `<svg width="78" height="78" viewBox="0 0 70 70" style="vertical-align:-10px;margin-right:16px"><circle cx="35" cy="35" r="29" fill="#fff" stroke="#111" stroke-width="7"/><line id="th" x1="35" y1="35" x2="35" y2="14" stroke="#ff2e3f" stroke-width="6" stroke-linecap="round"/></svg><span class="big">30 SEC</span><span class="small">INSIDE THE WHALE</span>`),
  };
  for (const k of ['chn', 'dn', 'db', 'on', 'ob', 'th']) hud[k] = document.getElementById(k);
}
function updateHud(t) {
  const pop = (el, a, b) => { const o = fade(t, a, b, 0.2); el.style.opacity = o; el.style.transform = `translateX(-50%) scale(${0.7 + 0.3 * sm(a, a + 0.25, t)})`; };
  pop(hud.size, 4.4, 7.6); pop(hud.narrow, 8.1, 10.5); pop(hud.chamber, 22.6, 31.3); pop(hud.depth, 31.9, 36.4); pop(hud.o2, 36.6, 40.6); pop(hud.timer, 45.1, 49.5);
  hud.t37.style.opacity = fade(t, 18.3, 21.6, 0.2); hud.air.style.opacity = fade(t, 19.9, 21.6, 0.2); hud.acid.style.opacity = fade(t, 27.9, 31.3, 0.2);
  for (const [el, a] of [[hud.t37, 18.3], [hud.air, 19.9], [hud.acid, 27.9]]) el.style.transform = `scale(${0.6 + 0.4 * sm(a, a + 0.2, t)}) rotate(${el === hud.air ? 3 : -3}deg)`;
  hud.chn.textContent = t < 27.3 ? '1' : '2';
  const dk = sm(31.9, 35.7, t); hud.dn.textContent = (Math.round(dk * 2000 / 10) * 10).toLocaleString('en-US'); hud.db.style.width = `${dk * 100}%`;
  const ok = lerp(0.4, 0.04, sm(36.6, 40.2, t)); hud.on.textContent = `${Math.round(ok * 100)}%`; hud.ob.style.width = `${ok * 100}%`; hud.ob.style.opacity = ok < 0.15 ? (Math.sin(t * 18) > 0 ? 1 : 0.3) : 1;
  hud.th.setAttribute('transform', `rotate(${(t * 360) % 360} 35 35)`);
  hud.fader.style.opacity = Math.max(sm(15.9, 16.2, t) * (1 - sm(16.5, 16.65, t)), sm(16.9, 17.2, t) * (1 - sm(17.25, 17.35, t)));
}

// ---------- poses ----------
const swim = (t, o = {}) => ({ ...POSE.float, aL: [1.7 + Math.sin(t * 2.2) * 0.45, 0.6 + Math.sin(t * 2.2 + 1) * 0.3], aR: [-1.7 + Math.sin(t * 2.2 + 0.5) * 0.45, -0.6], lL: [0.35 + Math.sin(t * 3) * 0.3, 0.45], lR: [-0.25 - Math.sin(t * 3) * 0.3, 0.35],
  rot: Math.sin(t * 0.8) * 0.08, face: 'smile', look: [0.3, 0], wind: [Math.sin(t * 0.7), 0.6, 0.2], flutter: 0.35, sag: -0.1, f: 1, yaw: 0.35, ...o });

// ---------- per frame ----------
export function update(t) {
  const sh = shotAt(t), s = sh.set, { scene, camera } = ctx;
  for (const [k, g] of Object.entries(sets)) g.visible = k === s;
  if (sh.track) trackCam(sh, t);
  if (s === 'U') updateU(t);
  else if (s === 'S') updateS(t);
  else if (s === 'M') updateM(t);
  else updateO(t);
  updateHud(t);
}
function trackCam(sh, t) {
  const cam = ctx.camera;
  if (sh.track === 'slide') { const k = sm(16.55, 17.25, t), d = new THREE.Vector3(-0.94, -0.34, 0), c = new THREE.Vector3(SX - 40, 0, 0).addScaledVector(d, lerp(-12, 4, k)); cam.position.copy(c).addScaledVector(d, -3.6).add(new THREE.Vector3(0, 0.7, 0.4)); cam.lookAt(c.clone().addScaledVector(d, 1.5)); }
  if (sh.track === 'dive') { const c = diveCenter(t); const k = sm(31.3, 31.9, t); cam.position.set(c.x + lerp(12, 6.5, k), c.y + lerp(8, 3.5, k), c.z + lerp(22, 15, k)); cam.lookAt(c.x + 1.5, c.y - 2.5, 0); }
}
const diveCenter = (t) => new THREE.Vector3(LD, -Math.max(0, t - 31.0) * 4.2, 0);

function updateU(t) {
  const { scene, camera } = ctx;
  // water colour: shallow → deep
  const depth = t >= 31.3 && t < 36.4 ? 0.15 + 0.8 * sm(31.3, 35.8, t) : t >= 10.5 && t < 16.6 ? 0.3 : t >= 40.6 && t < 44.8 ? 0 : 0.08;
  const mid = grad.set(depth); scene.background = grad.tex; scene.fog.color.copy(mid); scene.fog.near = 6; scene.fog.far = lerp(62, 34, depth);
  U.school = t < 3 ? [2, 3.5, -7] : t < 10.5 ? [LB - 2, 4, -3] : t < 49.6 ? [LH - 6, 9, -6] : t < 52.8 ? [LH - 14, 6, -8] : [-3, 4, -7];
  U.bubSrc = (t >= 12.95 && t < 13.9) || (t >= 15.8 && t < 16.55) ? [[LS + 5.6, -3.4, 0.6], [LS + 6.2, -3.2, -0.4]] : t >= 31.3 && t < 36.4 ? [[diveCenter(t).x, diveCenter(t).y - 6, 0]] : [[-6, -14, -6], [8, -14, -10], [LB - 6, -14, -8], [LS + 8, -14, -6], [LH + 4, -14, -8]];
  U.update(t, camera);
  for (const W of [wS, wB, wH]) W.g.visible = false;
  squid.g.visible = false; ring.visible = false; man.U.g.visible = false; man.D.g.visible = false;
  // 1. hook: sperm whale alone, jaw opening
  if (t < 3.0) { place(wS, 0, 0, 0, -0.2, 0); wS.update(t, { jaw: 0.75 * sm(0.6, 2.2, t), look: [0.3, -0.2], lid: 0.1 }); }
  // 2. blue whale glides behind the snorkeller
  else if (t < 7.6) { place(wB, LB + 21 - (t - 3.6) * 6, -3.4, -10, Math.PI, 0); wB.update(t, { look: [-0.4, 0] });
    man.U.g.visible = true; const relief = sm(6.5, 6.9, t); man.U.pose(swim(t, { x: LB + 0.9, y: 1.0, z: 2.5, face: t < 4.4 ? 'smile' : relief > 0.5 ? 'smile' : 'o', look: t < 6.5 ? [-0.8, -0.3] : [0.5, 0], yaw: t < 6.5 ? -0.3 : 0.5, thumb: t > 6.6, aR: t > 6.6 ? [2.0, 1.9] : undefined }), t); }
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
    const nerv = { face: t < 14.7 ? 'smile' : 'worry', look: t < 14.9 ? [0.4, 0] : [-0.8, -0.3], yaw: t < 14.9 ? 0.6 : -0.4, sweat: t > 14.9 };
    let pz = swim(t, { x: pos.x, y: pos.y, z: pos.z, f: 1, ...nerv });
    if (suck > 0) pz = { ...pz, rot: -1.45 * suck, face: 'o', look: [0.6, 0.4], aL: [2.9 + Math.sin(t * 30) * 0.2, 0.1], aR: [2.75 + Math.sin(t * 26) * 0.2, 0.1], lL: [0.05, 0], lR: [-0.05, 0], wind: [-1, 0, 0], flutter: 1.6, sag: 0 };
    man.U.pose(pz, t); }
  // dive
  if (t >= 31.3 && t < 36.4) { const c = diveCenter(t); wS.g.visible = true; wS.g.position.copy(c); wS.g.rotation.set(0, 0.3, -1.2); wS.update(t, { amp: 0.35, freq: 3, look: [0.3, -0.5] }); }
  // humpback rises under the lobster diver
  if (t >= 40.6 && t < 44.8) { const cy = 11.4 - (43.6 - Math.min(t, 44.2)) * 6.2; wH.g.visible = true; wH.g.position.set(LH, cy, 0); wH.g.rotation.set(0, 0, 1.22); wH.update(t, { jaw: 0.95 * sm(41.3, 41.9, t) * (1 - sm(43.6, 44.0, t)), amp: 0.25, look: [0.6, 0.5] });
    man.D.g.visible = t < 43.68; man.D.pose(swim(t * 0.8, { x: LH + 2.6, y: 18.7, z: 0.4, rot: -1.3, f: 1, yaw: 0.2, face: t < 42.8 ? 'smile' : 'o', look: [0.2, -0.8], lL: [0.6 + Math.sin(t * 5) * 0.3, 0.3], lR: [0.2 - Math.sin(t * 5) * 0.3, 0.3] }), t);
    lob.position.set(man.D.hands.R[0], man.D.hands.R[1], man.D.hands.R[2] + 0.05); }
  // humpback swims off, grossed out
  if (t >= 49.6 && t < 52.8) { wH.g.visible = true; wH.g.position.set(LH + 0.5 - (t - 49.6) * 1.2, 4.6, -4.5); wH.g.rotation.set(0, Math.PI + 0.55, 0); wH.update(t, { tongue: sm(49.8, 50.4, t), lid: 0.62, brow: -0.4, look: [0.5, -0.2], amp: 0.2 }); }
  // ending: nervous snorkeller, sperm whale looms behind
  if (t >= 52.8) { const z = lerp(-21, -12, sm(52.8, 57.1, t)); place(wS, -0.6, -0.6, z, -Math.PI / 2 + 0.45, 0); wS.update(t, { jaw: 0.8 * sm(55.3, 56.6, t), look: [0.2, 0.3], lid: 0.05 });
    man.U.g.visible = true; man.U.pose(swim(t, { x: 0.6, y: 1.2, z: 2.5, face: t < 55.3 ? 'worry' : 'o', look: t < 54.2 ? [Math.sin(t * 3) * 0.9, 0.2] : [0.9, 0.3], yaw: t < 54.2 ? Math.sin(t * 2) * 0.6 : 0.9, sweat: true }), t); }
}
function place(W, x, y, z, yaw, roll) { W.g.visible = true; W.g.position.set(x, y, z); W.g.rotation.set(0, yaw, roll); }

function updateM(t) {
  const { scene } = ctx; scene.background = new THREE.Color('#3a0c1c'); scene.fog.color.set('#4a1426'); scene.fog.near = 7; scene.fog.far = 30; Mo.update(t);
  const go = sm(7.75, 8.75, t), stuck = t > 8.75; const tgt = new THREE.Vector3(-5.95, -0.45, 0), st = new THREE.Vector3(-2.6, 0.5, 0.7); const pos = st.lerp(tgt, go);
  let p = swim(t, { x: pos.x + (stuck ? Math.sin(t * 13) * 0.04 : 0), y: pos.y, z: pos.z, rot: lerp(0.3, Math.PI / 2, sm(7.75, 8.3, t)), f: 1, yaw: 0.6, face: stuck ? 'o' : 'smile', look: [-0.9, 0] });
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
  const dark = t < 18.1 && t >= 17.25;
  hemiS.intensity = dark ? 0.0 : t >= 36.4 ? 0.22 : 0.35;
  let torchOn = t >= 18.1 && !(t > 18.1 && t < 18.3 && Math.sin(t * 90) > 0);
  if (t >= 36.4) torchOn = Math.sin(t * 23) + Math.sin(t * 7) > -1.2; // dying torch flicker
  if (t < 17.25) { // throat slide
    const k = sm(16.55, 17.25, t), d = new THREE.Vector3(-0.94, -0.34, 0), c = new THREE.Vector3(-40, 0, 0).addScaledVector(d, lerp(-12, 4, k));
    p = { ...POSE.sit, x: c.x, y: c.y - 1.0, z: c.z, rot: -0.34, aL: [2.8 + Math.sin(t * 20) * 0.3, 0.3], aR: [2.6 + Math.sin(t * 17) * 0.3, 0.3], face: 'o', look: [0, 0.5], wind: [1, 0.5, 0], flutter: 1.4, f: 1, yaw: 0.6 };
    fillS.position.set(c.x - 1, c.y + 0.6, 0.6); fillS.intensity = 14;
  } else if (t < 27.3 || t >= 36.4) { // chamber 1
    fillS.position.set(0, -1, 2); fillS.intensity = dark ? 0 : t >= 36.4 ? 3 : 5;
    if (t < 17.6) { const k = sm(17.25, 17.55, t); p = { ...mixPose(POSE.jump, POSE.crouch, k), x: 0, y: lerp(1.5, -2.95, k), z: 0, face: 'o', look: [0, -0.4], f: 1, yaw: 0.3 }; }
    else if (t < 21.6) { const a = sm(17.6, 17.9, t); p = { ...mixPose(POSE.crouch, POSE.stand, a), x: 0, y: lerp(-2.95, -2.75, a), z: 0, f: 1, yaw: t < 18.1 ? 0.0 : 0.5, face: t < 18.1 ? 'o' : t < 19.9 ? 'worry' : 'o', look: t < 18.1 ? [Math.sin(t * 4) * 0.8, 0] : [0.6, 0.3], aR: t >= 18.0 ? [1.5, 0.15] : undefined, sweat: t > 18.4 }; }
    else if (t < 24.0) { p = { ...POSE.stand, x: 0, y: -2.75, z: 0, f: 1, yaw: 0.45, face: 'flat', look: [0.8, 0.4], aR: [1.5, 0.15], aL: [0.4, 0.3] }; }
    else if (t < 27.3) { const q = squeeze; p = { ...POSE.stand, x: 0, y: -2.75 - q * 0.25, z: 0, f: 1, yaw: 0.6, face: 'o', look: [Math.sin(t * 9) * 0.8, 0.4], aL: [2.4 + q * 0.4, 1.0], aR: [-2.4 - q * 0.4, -1.0], lL: [0.3, 0.1], lR: [-0.3, 0.1], sweat: true }; m.g.scale.set(1 + q * 0.3, 1 - q * 0.28, 1 + q * 0.3); }
    else { const g = Math.sin(t * 7); p = { ...POSE.sit, x: 0, y: -3.05, z: 0, f: 1, yaw: 0.55, lean: -0.1 + g * 0.06, face: 'o', look: [0.2, 0.5 + g * 0.1], aL: [0.6, 1.9], aR: [1.3, 0.2], sweat: true }; }
  } else { // chamber 2: acid
    fillS.intensity = 2; fillS.position.set(28, 0, 3);
    const dip = sm(29.4, 29.7, t) * (1 - sm(29.9, 30.2, t)), jump = sm(29.9, 30.1, t) * (1 - sm(30.5, 30.9, t));
    p = { ...POSE.stand, x: 27.4, y: -0.92 + jump * 0.5, z: 1.1, f: 1, yaw: 0.6, face: t < 29.9 ? 'worry' : 'o', look: [0.8, -0.7], sweat: true, lR: [lerp(-0.1, 0.9, dip), lerp(0.06, 0.1, dip)], aL: jump > 0.1 ? [2.6, 0.2] : [0.5, 0.4], aR: jump > 0.1 ? [2.4, 0.2] : [1.5, 0.15] };
  }
  m.pose(p, t);
  // flashlight in the right hand
  const h = m.hands.R; torchBody.position.set(h[0] + 0.08, h[1] + 0.02, h[2] + 0.03); torchBody.rotation.set(0, 0, -Math.PI / 2); torchBody.visible = t >= 17.6;
  torch.position.set(h[0] + 0.18, h[1] + 0.02, h[2]); torchT.position.set(h[0] + 4, h[1] - 0.3, h[2] - 0.5);
  torch.intensity = torchOn && t >= 17.6 ? (t >= 36.4 ? 30 : 70) : 0;
}

function updateO(t) {
  const { scene } = ctx; scene.background = O.sky; scene.fog.color.set('#cdeeff'); scene.fog.near = 40; scene.fog.far = 170;
  O.update(t);
  // humpback breach: head out of the water, spits the diver
  const rise = sm(44.8, 45.6, t), sink = sm(47.2, 48.4, t); const cy = lerp(-9.5, -3.0, rise) - sink * 6;
  wH2.g.visible = t < 48.6; wH2.g.position.set(-1.5, cy, -3); wH2.g.rotation.set(0, -0.35, 1.32);
  wH2.update(t, { jaw: 0.6 * sm(46.25, 46.55, t) * (1 - sm(47.3, 47.7, t)), amp: 0.15, look: [0.5, 0.6], lid: t > 46.5 ? 0.45 : 0.1, tongue: sm(46.6, 46.9, t) * (1 - sm(47.4, 47.7, t)) });
  const m = man.O; let p;
  if (t < 46.55) m.g.visible = false;
  else if (t < 47.8) { m.g.visible = true; const k = (t - 46.55) / 1.25; if (!m0) { wH2.g.updateMatrixWorld(true); m0 = sets.O.worldToLocal(wH2.jaw.localToWorld(new THREE.Vector3(1.4, 0.9, 0))); O.bursts.push({ t0: 46.55, x: m0.x, y: m0.y, z: m0.z, n: 70, speed: 1.6, up: 6, seed: 23 }); } const x = lerp(m0.x, 3.6, k), z = lerp(m0.z, 1.5, k), y = lerp(m0.y, -0.3, k) + 4.2 * Math.sin(Math.PI * k);
    p = { ...POSE.jump, x, y, z, rot: -k * 6.0, f: 1, face: 'o', look: [0, 0.6], aL: [2.9 + Math.sin(t * 20) * 0.4, 0.4], aR: [2.6 + Math.sin(t * 18) * 0.4, 0.4], lL: [0.5 + Math.sin(t * 22) * 0.4, 0.5], lR: [-0.4, 0.4], yaw: 0.3 }; }
  else { m.g.visible = true; const wy = O.waveY(3.6, 1.5, t); p = { ...swim(t, {}), x: 3.6, y: wy - 0.55, z: 1.5, rot: 0, face: t < 48.35 ? 'flat' : 'smile', look: [0.3, 0.1], yaw: 0.5, thumb: t > 48.35, aR: t > 48.35 ? [2.4, 1.5] : [1.2, 0.5], aL: [-1.4, -0.4] }; }
  if (p) m.pose(p, t);
  bruise.visible = t > 47.8;
  lobO.position.set(m.hands?.L?.[0] ?? 0, m.hands?.L?.[1] ?? 0, (m.hands?.L?.[2] ?? 0) + 0.05);
}
