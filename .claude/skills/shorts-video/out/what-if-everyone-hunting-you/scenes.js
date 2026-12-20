// The whole world is hunting you. Pick 3 items. (L9 stick man standard + Krakatoa polish kit)
// Hook twist = FREEZE-FRAME + INVENTORY: mid-leap freeze, WANTED stamp, then a 3-slot inventory bar that fills and cracks.
// Sets: C city street at sunset (x 0), O low Earth orbit (x 6000). Instanced crowd with phones, instanced clones,
// thermal-camera material swap, invisibility shimmer, clone machine, rocket liftoff, space station with the crew at the window.
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { toon, outline, toonRamp } from '/engine/kit/toon.js';
import { shotCamera } from '/engine/camera.js';
import { makePost } from '/engine/kit/post.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { smooth } from '/engine/kit/smooth.js';
import { addLooks, pickLook, applyLook } from '/engine/kit/looks.js';
import { sm, lerp, H, kf, P, C3, angLerp, M4, M5, QQ, EE, V1, V2, V3, SV, ZERO, glowTex, canvasTex } from '/engine/kit/util.js';
import { buildCity, RH, ROOF_A, ROOF_B, SW, PAD, SUNDIR, gnd, faceTex } from '/engine/kit/city.js';
import { buildOrbit, ISS_Z } from './orbit.js';
import { buildHud, updateHud } from './hud.js';

export const duration = 48.3;
export const vo = [];
const OX = 6000;
// ---------- timing (voice word stamps) ----------
export const T = { freeze0: 0.85, freeze1: 1.95, stamp: 1.24, slots: 3.32, up: 6.9, phones: 8.36, cams: 10.2, item1: 12.19, cloak: 13.0, vanish: 13.8, drone: 16.18, thermal: 16.9, glow: 18.22, crack1: 19.33,
  item2: 20.33, button: 21.5, pop: 22.3, scan: 24.4, match: 26.55, turn2: 26.82, crack2: 27.3, run: 28.52, item3: 33.18, inside: 34.35, ignite: 34.83, lift: 35.3, space: 37.36, ten: 39.04, but: 40.16, issIn: 40.25, crew: 40.8, look: 41.7, crack3: 42.2, end: 43.32, respin: 44.1, stamp2: 46.8 };
// effective (frozen) time for the hook
const te = (t) => (t < T.freeze0 ? t : t < T.freeze1 ? T.freeze0 + (t - T.freeze0) * 0.025 : T.freeze0 + (T.freeze1 - T.freeze0) * 0.025 + (t - T.freeze1));
// key spots
const HS = [0.6, 30];               // hero in the street (cloak + thermal)
const MCH = [1.9, 45], HM = [-0.4, 44.2]; // clone machine, hero beside it
const RAMP0 = [0, 86.3], HATCH = [0, 4.85, 93.4];

// ---------- shots ----------
const hk = (x, y, z, lx, ly, lz) => P(x, y, z, lx, ly, lz);
export const shots = [
  { set: 'C', start: 0, end: 2.75, move: 'drone', fov: 44, bank: 0.05, follow: 'hook', from: hk(17.5, RH + 2.2, -9.5, 13, RH + 1.4, -4), via: [hk(18.2, RH + 1.4, -2.0, 13, RH + 2.5, -0.6), hk(15.5, RH + 1.8, 3.4, 13, RH + 2.4, -0.4), hk(10.4, RH + 2.4, 3.6, 13, RH + 1.8, 1.8)], to: hk(13.6, RH + 3.2, 9.5, 13, RH + 1.0, 4.0) },
  { set: 'C', start: 2.75, end: 6.68, move: 'drone', fov: 46, bank: 0.04, cont: true, from: hk(13.6, RH + 3.3, 9.6, 13, RH + 1.0, 4.0), via: [hk(16.5, RH + 2.4, 8.6, 12.6, RH + 1.9, 3.6), hk(17.8, RH + 4.8, 7.2, 11.5, RH + 3.0, 2.2)], to: hk(17.5, RH + 7.5, 7.5, 5, RH - 4, 1.5) },
  { set: 'C', start: 6.68, end: 10.1, move: 'drone', fov: 48, bank: 0.05, from: hk(14.5, RH + 3.4, 6.8, 7, RH - 3, 3), via: [hk(8.4, RH + 2.2, 6.2, 0, 3, 5), hk(2.5, 7.5, 7.5, -2, 2, 10)], to: hk(-1.6, 2.7, 9.2, 8.9, RH + 1.4, 4.2) },
  { set: 'C', start: 10.1, end: 12.19, move: 'drone', fov: 44, bank: 0.04, cont: true, from: hk(-1.4, 3.6, 10.4, -7.6, 7.2, 14.8), via: [hk(-3.8, 7.4, 16.6, -7.9, 7.2, 13.6)], to: hk(-3.6, 8.2, 13.2, 8.9, RH + 1.4, 4.2) },
  { set: 'C', start: 12.19, end: 16.18, move: 'drone', fov: 44, bank: 0.04, from: hk(4.6, 2.4, 35.6, 0.6, 1.3, 30), via: [hk(5.4, 2.0, 30.5, 0.6, 1.3, 30), hk(3.6, 1.9, 26.0, 0.6, 1.2, 30)], to: hk(-0.4, 2.2, 25.0, 0.6, 1.1, 30) },
  { set: 'C', start: 16.18, end: 16.9, move: 'drone', fov: 40, bank: 0.03, cont: true, from: hk(4.8, 7.6, 30.8, 2.6, 7.0, 27.4), to: hk(4.0, 7.9, 30.2, 2.6, 7.0, 27.4) },
  { set: 'C', start: 16.9, end: 20.33, move: 'drone', fov: 52, bank: 0.0, cont: true, thermal: true, from: hk(2.5, 7.4, 26.6, 0.6, 0.6, 30.4), to: hk(2.0, 6.2, 27.3, 0.6, 0.8, 30.2) },
  { set: 'C', start: 20.33, end: 22.25, move: 'drone', fov: 44, bank: 0.05, from: hk(-3.8, 2.6, 49.5, 0.7, 1.5, 44.6), via: [hk(-5.0, 2.2, 45.0, 0.6, 1.3, 44.4)], to: hk(-3.2, 1.9, 40.8, 0.4, 1.4, 44.4) },
  { set: 'C', start: 22.25, end: 24.23, move: 'drone', fov: 52, bank: 0.08, cont: true, from: hk(-3.0, 2.1, 40.6, 1.6, 2.6, 45.5), via: [hk(1.0, 4.2, 37.0, 1.8, 1.6, 47), hk(6.2, 5.4, 41.0, 0, 1.2, 50)], to: hk(6.6, 7.2, 47.0, -1, 0.8, 52) },
  { set: 'C', start: 24.23, end: 26.5, move: 'drone', fov: 50, bank: 0.04, cont: true, from: hk(6.4, 7.6, 47.6, -1, 0.8, 52), to: hk(4.2, 9.6, 52.6, 0, 0.6, 48) },
  { set: 'C', start: 26.5, end: 28.52, move: 'drone', fov: 40, bank: 0.06, cont: true, from: hk(3.4, 6.0, 49.4, HM[0], 1.7, HM[1]), via: [hk(1.4, 2.6, 46.5, HM[0], 1.85, HM[1])], to: hk(0.9, 1.95, 45.6, HM[0], 1.88, HM[1]) },
  { set: 'C', start: 28.52, end: 31.0, move: 'drone', fov: 52, follow: 'chase', from: hk(3, 1, 45, 0, 1, 50), to: hk(3, 1, 55, 0, 1, 60) },
  { set: 'C', start: 31.0, end: 33.18, move: 'drone', fov: 50, follow: 'crane', cont: true, from: hk(3, 1, 55, 0, 1, 60), to: hk(3, 20, 60, 0, 0, 30) },
  { set: 'C', start: 33.18, end: 34.75, move: 'drone', fov: 50, bank: 0.05, follow: 'ramp', from: hk(-13, 2.2, 74, 0, 3.0, 86), via: [hk(-17, 3.6, 80, 0, 4, 90)], to: hk(-20, 5.0, 86, 0, 6.5, 93) },
  { set: 'C', start: 34.75, end: 37.36, move: 'drone', fov: 52, follow: 'rocket', from: hk(-12, 5.6, 90, 0, 6, 95), to: hk(-12, 50, 90, 0, 60, 96) },
  { set: 'O', start: 37.36, end: 40.16, move: 'drone', fov: 46, bank: 0.04, from: hk(OX - 2.4, 1.2, -5.8, OX, 0.2, 0), via: [hk(OX - 0.3, 0.7, -5.0, OX, 0.2, 0)], to: hk(OX + 2.0, 1.0, -5.0, OX, 0.3, 0) },
  { set: 'O', start: 40.16, end: 43.32, move: 'drone', fov: 50, bank: 0.02, from: hk(OX + 0.32, 1.0, 1.7, OX - 0.2, 0.6, -9), to: hk(OX + 0.22, 0.95, 1.25, OX + 0.1, 0.65, -9) },
  { set: 'O', start: 43.32, end: 48.3, move: 'drone', fov: 40, bank: 0.02, from: hk(OX + 0.3, 0.55, -2.1, OX, 0.45, 0.4), to: hk(OX + 0.06, 0.5, -1.2, OX, 0.47, 0.4) },
];

// ---------- state ----------
let ctx, sets = {}, post, camB, fx = {}, orb = {}, hero, heroW, crowd = [], people = [], far = {}, hunters = [], clones = {}, crew = [], cloak, drone, mach = {}, heroMats, thermalOn = false;
const RIM = { value: new THREE.Color('#9fc8ff') };
function addRim(mat, k = 0.45) { if (mat.userData.rim) return mat; mat.userData.rim = true; mat.onBeforeCompile = (sh) => { sh.uniforms.rimC = RIM; sh.fragmentShader = 'uniform vec3 rimC;\n' + sh.fragmentShader.replace('#include <dithering_fragment>',
  `#include <dithering_fragment>\n float fr = pow(1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), 3.); gl_FragColor.rgb += rimC * fr * ${k.toFixed(2)};`); }; mat.customProgramCacheKey = () => 'rim' + k; mat.needsUpdate = true; return mat; }
let SKIN, INK, EYEW;
function bland(r) { SKIN ??= addRim(toon(THREE, '#f3f1ec'), 0.12); INK ??= new THREE.MeshBasicMaterial({ color: '#1d1d22' }); const body = r.head.children[0].material;
  r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; }); EYEW ??= new THREE.MeshBasicMaterial({ color: '#ffffff' });
  r.eyes.forEach((e) => { const b = e.e.children[0]; b.visible = true; b.material = EYEW; if (!b.userData.ring) { const ring = new THREE.Mesh(b.geometry, INK); ring.scale.set(b.scale.x * 1.2, b.scale.y * 1.17, b.scale.z * 0.8); ring.position.set(b.position.x, b.position.y, b.position.z - 0.008); e.e.add(ring); b.userData.ring = ring; } });
  r.lids.forEach((l) => (l.visible = false)); r.bags.forEach((b) => (b.visible = false)); if (r.nose) r.nose.visible = false;
  const ink = (o) => o.traverse((x) => { if (x.isMesh && x.material.isMeshBasicMaterial && x.material.color.getHex() === 0xffffff) x.material = INK; }); Object.values(r.mouths).forEach(ink); r.brows.forEach(ink); return r; }
function wrap(rig, G = sets.C) { const w = new THREE.Group(); w.add(rig.g); G.add(w); return w; }
function place(W, x, y, z, psi) { W.position.set(x, y, z); W.rotation.y = psi - Math.PI / 2; }
const QZ = new THREE.Quaternion(), AXZ = new THREE.Vector3(0, 0, 1);
function lookUp(rig, a) { if (!a) return; QZ.setFromAxisAngle(AXZ, a); rig.head.quaternion.premultiply(QZ); }

// ---------- poses ----------
const walkPose = (ph, a = 1) => { const s = Math.sin(ph), c = Math.cos(ph); const kn = (x) => 0.06 + 0.85 * Math.max(0, x) ** 1.4;
  return { ...POSE.stand, lean: 0.06 * a, tilt: 0.025 * Math.sin(ph * 2) * a, lL: [0.46 * s * a, kn(c) * a + 0.04], lR: [-0.46 * s * a, kn(-c) * a + 0.04],
    aL: [-0.4 * s * a + 0.04, 0.22 + 0.35 * Math.max(0, -s) * a], aR: [0.4 * s * a - 0.04, 0.22 + 0.35 * Math.max(0, s) * a], y: 0.905 - 0.04 * a * s * s }; };
const runPose = (ph, a = 1) => { const s = Math.sin(ph), c = Math.cos(ph); const kn = (x) => 0.15 + 1.5 * Math.max(0, x) ** 1.2;
  return { ...POSE.stand, lean: 0.24 * a, lL: [0.95 * s * a, kn(c) * a], lR: [-0.95 * s * a, kn(-c) * a], aL: [-0.95 * s * a + 0.2, 1.5], aR: [0.95 * s * a + 0.2, 1.5], y: 0.86 + 0.07 * a * Math.abs(c) }; };
const STAND = { ...POSE.stand, aL: [0.08, 0.12], aR: [-0.08, 0.12], lL: [0.05, 0.05], lR: [-0.05, 0.05], y: 0.9 };

// ---------- hero ----------
// returns { x, y, z, psi, mode, p (pose), up (head tilt up), look }
function heroState(t) {
  const br = Math.sin(t * 2.2) * 0.012; let p = { ...STAND, y: 0.9 + br, look: [0, 0], yaw: Math.PI / 2, face: 'worry', wind: [-1, 0.3, 0.2], flutter: 0.4 }; let s = { x: 13, y: RH, z: 4, psi: 0, mode: 'roof', up: 0 };
  if (t < 2.75) { const e = te(t); s.mode = 'hook';
    if (e < 0.55) { const ph = e * 13; s.z = -9 + e * 12.2; Object.assign(p, runPose(ph, 1)); p.face = 'scream'; p.wind = [-1, 0.2, 0.1]; p.flutter = 1.2; }
    else if (e < 1.2) { const u = (e - 0.55) / 0.65; s.z = lerp(-2.3, 3.4, u); s.y = RH + 2.6 * 4 * u * (1 - u) * 0.95; Object.assign(p, POSE.jump); p.lL = [1.25, 1.9]; p.lR = [-0.45, 0.6]; p.aL = [2.6, 0.2]; p.aR = [1.4, 0.4]; p.lean = 0.18; p.face = 'scream'; p.wind = [-1, -0.4, 0.2]; p.flutter = 1.4; }
    else { const u = Math.min(1, (e - 1.2) / 0.45); s.z = 3.4 + u * 1.2; Object.assign(p, POSE.crouch); p.rot = -u * Math.PI * 2; p.y = 0.45 + 0.25 * Math.sin(u * Math.PI); p.face = u < 1 ? 'scream' : 'worry'; p.lean = 0.5;
      if (e > 1.65) { const k = sm(1.65, 1.95, e); Object.assign(p, mixPose({ ...POSE.crouch, y: 0.45 }, STAND, k)); p.rot = 0; p.face = 'worry'; s.z = 4.6; } }
    s.x = 13; s.psi = 0; return { ...s, p }; }
  if (t < T.item1) { // roof B: get up, look back, look up at the slots, walk to the street edge and peek
    s.x = 13; s.z = 4.6; s.psi = 0; p.face = 'worry';
    if (t < 3.2) { const k = sm(2.75, 3.2, t); Object.assign(p, mixPose({ ...POSE.crouch, y: 0.5 }, STAND, k)); }
    const back = sm(2.9, 3.25, t) * (1 - sm(3.6, 3.9, t)); s.psi = Math.PI * 0.85 * back; p.face = back > 0.5 ? 'scream' : 'worry';
    s.up = 0.5 * sm(3.5, 3.9, t) * (1 - sm(5.0, 5.4, t)); if (t > 3.5 && t < 5.3) { p.face = 'o'; p.look = [0, 0.6]; }
    if (t > 5.2 && t < 6.68) { const r = Math.sin((t - 5.2) * 11) * sm(5.2, 5.4, t) * (1 - sm(6.2, 6.5, t)); p.aL = [1.2 + r * 0.1, 1.6]; p.aR = [1.25 - r * 0.1, 1.6]; p.face = 'grin'; p.lean = 0.08; }
    if (t >= 6.68) { const u = sm(6.68, 7.4, t); s.psi = angLerp(0, -Math.PI / 2, sm(6.68, 6.95, t)); s.x = lerp(13, 9.1, u); s.z = lerp(4.6, 4.2, u); if (u > 0 && u < 1) Object.assign(p, walkPose((t - 6.68) * 8, 0.9)); p.face = 'worry';
      if (t > 7.4) { Object.assign(p, { ...STAND, lean: 0.35 * sm(7.4, 7.7, t), aL: [0.5, 0.6], aR: [0.4, 0.5], y: 0.9 }); s.up = -0.35 * sm(7.4, 7.7, t); p.face = t < 8.4 ? 'o' : 'scream'; p.look = [0, -0.6]; p.sweat = t > 9; } }
    return { ...s, p }; }
  if (t < T.item2) { s.mode = 'street'; s.x = HS[0]; s.z = HS[1]; s.y = 0; s.psi = Math.PI * 0.15; p.face = 'worry';
    if (t < 13.0) { const k = sm(12.4, 12.9, t); p.aL = [lerp(0.08, 2.7, k), 0.3]; p.aR = [lerp(-0.08, 2.6, k), 0.3]; p.face = 'grin'; s.up = 0.3 * k; }
    else if (t < 14.3) { const k = sm(13.0, 13.6, t); p.aL = [lerp(2.7, 0.6, k), 0.4]; p.aR = [lerp(2.6, 0.5, k), 0.4]; p.face = 'grin'; }
    else if (t < 16.9) { p.face = 'smile'; s.psi = Math.PI * 0.15 + Math.sin((t - 14.3) * 1.8) * 0.5; p.look = [Math.sin((t - 14.3) * 2.4) * 0.7, 0]; const tip = Math.sin((t - 14.3) * 5.2) * 0.04; p.lean = 0.08 + tip; p.aL = [0.3, 0.5]; p.aR = [0.25, 0.6]; }
    else { p.face = t < T.glow ? 'smile' : 'scream'; s.psi = Math.PI * 0.15 + 0.4; s.up = t > T.glow ? 0.35 : 0; p.sweat = t > T.glow; if (t > T.glow) { p.aL = [1.6, 1.8]; p.aR = [1.7, 1.9]; p.lean = -0.1; } }
    return { ...s, p }; }
  if (t < T.run) { s.mode = 'machine'; s.x = HM[0]; s.z = HM[1]; s.y = 0; s.psi = angLerp(Math.PI * 0.4, Math.PI * 0.5, 0); p.face = 'grin';
    const press = sm(21.25, 21.5, t) * (1 - sm(21.75, 22.1, t)); p.aR = [lerp(1.4, 1.25, press), lerp(1.1, 0.2, press)]; p.lean = 0.12 + 0.18 * press; p.y = 0.9 - 0.05 * press; s.psi = 1.2;
    if (t < 21.2) { p.aR = [lerp(-0.08, 1.4, sm(20.5, 21.1, t)), lerp(0.12, 1.1, sm(20.5, 21.1, t))]; p.aL = [0.3, 0.4]; }
    if (t > 22.1 && t < T.turn2) { p.face = t < 23.6 ? 'grin' : 'smile'; s.psi = 1.2 + Math.sin((t - 22.1) * 2) * 0.6; p.look = [Math.sin(t * 3) * 0.8, 0.2]; s.up = 0.15 + 0.1 * Math.sin(t * 2); if (t < 23.6) { p.aL = [2.7, 0.2]; p.aR = [2.8, 0.2]; } }
    if (t >= T.turn2) { const k = sm(T.turn2, T.turn2 + 0.25, t); s.psi = angLerp(1.2, 0.7, k); p.face = 'scream'; p.sweat = true; p.aL = [1.7, 1.9]; p.aR = [1.75, 1.95]; p.lean = -0.12; p.look = [0, 0]; }
    return { ...s, p }; }
  if (t < T.inside) { s.mode = 'run'; const z = heroRunZ(t); s.x = 0.5 - 0.5 * sm(33.0, 33.6, t); s.z = z; s.y = rampY(z); s.psi = 0; Object.assign(p, runPose((t - T.run) * 12.5, 1)); p.face = t < 33 ? 'scream' : 'grin'; p.sweat = true; p.flutter = 1.3; p.wind = [-1, 0.25, 0.1];
    if (z > RAMP0[1] + 6.2) { const k = sm(34.05, 34.3, t); Object.assign(p, mixPose(p, { ...POSE.jump, lean: 0.6 }, k)); }
    return { ...s, p }; }
  if (t < T.space) { s.mode = 'gone'; return { ...s, p }; }
  // orbit: floating in the capsule
  s.mode = 'orbit'; s.x = OX; s.y = -0.25 + Math.sin(t * 0.9) * 0.08; s.z = 0.25; s.psi = Math.PI; p.f = 1;
  if (t < T.but) { p = { ...p, lean: -0.25, aL: [2.9, 2.5], aR: [2.95, 2.6], lL: [0.55, 0.1], lR: [0.25, 0.5], face: 'smile', y: 0.9 }; s.psi = Math.PI + 0.25 * Math.sin((t - 37.4) * 0.8); p.rot = -0.25 + 0.08 * Math.sin(t * 0.7); }
  else if (t < T.end) { p = { ...p, ...POSE.float, face: t < 40.5 ? 'smile' : t < T.look ? 'o' : 'scream', y: 0.9, lean: 0 }; s.psi = Math.PI; s.up = 0.05; p.look = [0, t < 40.5 ? 0 : 0.2]; p.sweat = t > T.look; if (t > T.look) { p.aL = [1.6, 1.8]; p.aR = [1.65, 1.9]; } }
  else { p = { ...p, ...POSE.float, face: t < 45.6 ? 'worry' : 'o', y: 0.9, lean: 0 }; s.psi = Math.PI + 0.12 * Math.sin(t * 0.9); p.look = [0, 0]; p.aL = [1.1, 1.2]; p.aR = [0.5 + 0.3 * Math.sin(t * 2), 0.6]; p.sweat = true; }
  return { ...s, p };
}
function heroRunZ(t) { const u = t - T.run; if (t < 33.18) return 46 + u * 6.0; const z0 = 46 + (33.18 - T.run) * 6.0; return z0 + (t - 33.18) * 11.5; }
function rampY(z) { const k = (z - RAMP0[1]) / 7.1; return z < RAMP0[1] ? 0.02 : Math.min(HATCH[1] - 1.25, 1.2 + k * 2.4 + 0.1) ; }
const sameHero = (a, b) => a.mode === b.mode;

// ---------- crowd (instanced) ----------
const LOW = new Map();
function lowGeo(g) { if (LOW.has(g)) return LOW.get(g); let n = g; const p = g.parameters ?? {};
  if (g.type === 'SphereGeometry' && p.radius === 1 && p.phiLength > 6) n = new THREE.SphereGeometry(1, 16, 12); else if (g.type === 'CylinderGeometry' && p.radiusTop === 1) n = new THREE.CylinderGeometry(1, 1, 1, 8, 1, true); LOW.set(g, n); return n; }
function effVisible(o, root) { for (let x = o; x && x !== root; x = x.parent) if (!x.visible) return false; return true; }
let PHONE_G, PHONE_S, SCREEN_M;
function addPhone(rig) { PHONE_G ??= new THREE.BoxGeometry(0.06, 0.24, 0.13); PHONE_S ??= new THREE.PlaneGeometry(0.11, 0.21); SCREEN_M ??= new THREE.MeshBasicMaterial({ map: faceTex(), toneMapped: false });
  const ph = new THREE.Mesh(PHONE_G, toon(THREE, '#1c1d22')); const sc = new THREE.Mesh(PHONE_S, SCREEN_M); sc.rotation.y = -Math.PI / 2; sc.position.x = -0.032; ph.add(sc); rig.g.add(ph); rig.phone = ph; ph.userData.heat = 0; sc.userData.screen = true; return ph; }
function makeTpl(opts, n, G, { phone = true, hero = false } = {}) {
  const tpl = makeStickMan(THREE, hero ? { detail: true, ...opts } : { scarf: false, detail: true, iris: '#2a2a30', ...opts }); if (!hero) { bland(tpl); addLooks(THREE, tpl); } if (phone) addPhone(tpl);
  const parts = []; const skip = new Set(); [...tpl.sweat, tpl.helmet, tpl.tank].forEach((o) => o.traverse((x) => skip.add(x))); tpl.head.children.forEach((c) => { if (c.geometry?.type === 'CircleGeometry') skip.add(c); });
  const mouthOf = new Map(); for (const [k, m] of Object.entries(tpl.mouths)) m.traverse((o) => mouthOf.set(o, k));
  tpl.g.traverse((o) => { if (!o.isMesh || skip.has(o) || (o.parent && skip.has(o.parent))) return; const im = new THREE.InstancedMesh(lowGeo(o.geometry), o.material, n); im.frustumCulled = false; im.castShadow = !!o.castShadow; im.userData.heat = hero ? 2 : 1;
    if (o.userData.screen || o.parent?.userData?.screen) im.userData.heat = 0; G.add(im); parts.push({ src: o, im, mouth: mouthOf.get(o) ?? mouthOf.get(o.parent), look: o.userData.look }); });
  return { tpl, parts, list: [] };
}
function stamp(C, xf, face, looks) { // write per-instance matrices for every part of a template
  C.tpl.g.updateMatrixWorld(true);
  for (const part of C.parts) { const vis = part.mouth ? part.mouth === face : effVisible(part.src, C.tpl.g); const im = part.im;
    for (let i = 0; i < xf.length; i++) { if (vis && xf[i] && !(part.look && !(looks?.[i]?.set.has(part.look)))) { M5.multiplyMatrices(xf[i], part.src.matrixWorld); im.setMatrixAt(i, M5); } else im.setMatrixAt(i, ZERO); }
    im.count = xf.length; im.instanceMatrix.needsUpdate = true; } }
function buildCrowd() {
  const G = sets.C; const N = 230; crowd = [makeTpl({}, N, G), makeTpl({ seed: 4 }, N, G), makeTpl({ seed: 2 }, N, G)];
  let id = 0; for (let z = 78, r = 0; z > -70; z -= 1.45, r++) for (let c = 0; c < 11; c++) { const x = -7.4 + c * 1.48 + (H(r, c) - 0.5) * 0.6 + (r % 2) * 0.35, zz = z + (H(c, r + 7) - 0.5) * 0.6;
    if (Math.abs(x - HS[0]) < 1.3 && Math.abs(zz - HS[1]) < 1.3) continue; if (Math.hypot(x - MCH[0], zz - MCH[1]) < 2.6 || Math.hypot(x - HM[0], zz - HM[1]) < 1.4) continue; if (zz > 64 && Math.abs(x) > 7.5) continue;
    let near = false; for (const car of fx.cars) if (Math.abs(car.position.x - x) < 1.4 && Math.abs(car.position.z - zz) < 2.8) near = true; if (near) continue;
    const k = Math.floor(H(id, 3) * 3); const p = { x0: x, z0: zz, s: 0.92 + H(id, 5) * 0.16, ph: H(id, 6) * 6.28, k, id, wd: H(id, 8) > 0.5 ? 1 : -1, d: 0, look: pickLook(id) };
    if (crowd[k].list.length < N) { crowd[k].list.push(p); people.push(p); } id++; }
  // far crowd: low-poly white people to the horizon (south) and on side streets
  const body = mergeGeometries([new THREE.CapsuleGeometry(0.16, 0.95, 3, 8).translate(0, 0.95, 0), new THREE.SphereGeometry(0.24, 10, 8).translate(0, 1.85, 0), new THREE.CylinderGeometry(0.06, 0.06, 0.5, 6).rotateX(0.5).translate(0.22, 1.2, 0), new THREE.CylinderGeometry(0.06, 0.06, 0.5, 6).rotateX(-0.5).translate(-0.22, 1.2, 0)].map((g) => g.toNonIndexed()));
  const NF = 2600; far.body = new THREE.InstancedMesh(body, toon(THREE, '#f3f1ec'), NF); far.body.userData.heat = 1; const ink = new THREE.MeshBasicMaterial({ color: '#111111', side: THREE.BackSide }); ink.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += normalize(normal) * 0.03;'); };
  far.ink = new THREE.InstancedMesh(body, ink, NF); far.list = [];
  for (let i = 0; i < NF; i++) { const x = -7.6 + H(i, 1) * 15.2, z = -72 - H(i, 2) * 200; far.list.push({ x0: x, z0: z, s: 0.9 + H(i, 4) * 0.2, ph: H(i, 5) * 6 }); }
  for (const m of [far.body, far.ink]) { m.count = far.list.length; m.frustumCulled = false; m.castShadow = m === far.body; G.add(m); }
  const bt = glowTex([[0, 'rgba(0,0,0,0.5)'], [0.55, 'rgba(0,0,0,0.22)'], [1, 'rgba(0,0,0,0)']]); far.blob = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.1, 1.1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: bt, transparent: true, depthWrite: false }), people.length + 1); far.blob.frustumCulled = false; far.blob.renderOrder = 1; G.add(far.blob);
}
// crowd behaviour: position + heading of one person at time t
const HERO_ROOF = new THREE.Vector3(9.1, RH, 4.2);
function personXform(q, t) {
  let x = q.x0, z = q.z0, psi = q.wd > 0 ? 0 : Math.PI, jog = 0, blown = 0;
  const wander = (t0, sp) => { const u = t - t0; z = q.z0 + q.wd * sp * u * 0.6; x = q.x0 + Math.sin(u * 0.7 + q.ph) * 0.4; psi = q.wd > 0 ? 0 : Math.PI; };
  if (t < T.up) { wander(0, 1.1); }
  else if (t < T.item1) { const f = { x: q.x0, z: q.z0 + q.wd * 1.1 * T.up * 0.6 }; x = f.x; z = f.z; const to = Math.atan2(HERO_ROOF.x - x, HERO_ROOF.z - z); psi = angLerp(q.wd > 0 ? 0 : Math.PI, to, sm(T.up, T.up + 0.25 + H(q.id, 9) * 0.25, t)); }
  else if (t < T.item2) { const u = t - T.item1; x = q.x0 + Math.sin(u * 0.5 + q.ph) * 0.8; z = q.z0 + Math.sin(u * 0.35 + q.ph * 2) * 1.2; psi = q.ph + u * 0.6 * (H(q.id, 2) - 0.5);
    if (t > T.glow) psi = angLerp(psi, Math.atan2(HS[0] - x, HS[1] - z), sm(T.glow, T.glow + 0.2 + H(q.id, 4) * 0.25, t)); }
  else if (t < T.run) { const u = t - T.item2; x = q.x0 + Math.sin(u * 0.5 + q.ph) * 0.8; z = q.z0 + Math.sin(u * 0.4 + q.ph) * 0.6; psi = Math.atan2(MCH[0] - x, MCH[1] - z);
    if (t > T.pop) { psi += Math.sin((t - T.pop) * (2 + H(q.id, 3) * 3) + q.ph) * 2.2; const d = Math.hypot(x - MCH[0], z - MCH[1]); if (d < 9) { const k = sm(T.pop, T.pop + 1.2, t) * (9 - d) * 0.15; x += (x - MCH[0]) / d * k; z += (z - MCH[1]) / d * k; } }
    if (t > T.turn2) psi = angLerp(psi, Math.atan2(HM[0] - x, HM[1] - z), sm(T.turn2, T.turn2 + 0.18 + H(q.id, 4) * 0.15, t)); }
  else { const lag = 2.6 + (78 - q.z0) * 0.55 + H(q.id, 12) * 1.5; z = Math.min(q.z0 + (t - T.run) * 6, heroRunZ(Math.min(t, 33.18)) - lag); x = q.x0; psi = 0; jog = 1; const zl = 79 - (H(q.id, 11) * 6); if (z > zl) { z = zl; jog = 0.4; }
    if (t > T.ignite) { const dx = x - PAD[0], dz = z - PAD[1], d = Math.hypot(dx, dz); const k = Math.max(0, 1 - d / 40) * sm(T.ignite, T.ignite + 0.6, t); x += dx / d * k * 6; z += dz / d * k * 6; blown = Math.min(1, k * 2.2); psi = Math.atan2(-dx, -dz); } }
  // keep clear of the hero
  const h = heroNow; if (h && h.y < 1) { const dx = x - h.x, dz = z - h.z, d = Math.hypot(dx, dz); const rr = h.mode === 'street' || h.mode === 'machine' ? 2.3 : 1.25; if (d < rr && d > 1e-3) { x = h.x + dx / d * rr; z = h.z + dz / d * rr; } }
  return { x, z, psi, jog, blown, g: gnd(x, z) };
}
function crowdPose(k, t) {
  const ph0 = [0, 2.1, 4.2][k]; let p, up = 0, face = 'smile';
  if (t < T.up) { p = walkPose(t * 4.6 + ph0, 1); }
  else if (t < T.item1) { const f = sm(T.up, T.up + 0.3, t); p = mixPose(walkPose(T.up * 4.6 + ph0, 1), STAND, f); up = 0.55 * f; face = 'o'; const ph = sm(T.phones + k * 0.12, T.phones + 0.4 + k * 0.12, t); p.aR = [lerp(-0.08, 1.35, ph), lerp(0.12, 0.8, ph)]; p.aL = [lerp(0.08, 0.9, ph * 0.6), lerp(0.12, 1.2, ph * 0.6)]; }
  else if (t < T.item2) { p = walkPose(t * 2.6 + ph0, 0.6); p.aR = [1.35, 0.8]; up = 0.1; face = t > T.glow ? 'scream' : 'flat'; p.yawOff = Math.sin(t * 1.6 + ph0) * 0.7; if (t > T.glow) { p.yawOff *= 1 - sm(T.glow, T.glow + 0.3, t); p.aR = [1.45, 0.6]; } }
  else if (t < T.run) { if (t < T.pop) { p = { ...STAND }; p.aR = [1.35, 0.8]; face = 'o'; } else { const g = Math.sin((t - T.pop) * 9 + ph0); p = runPose((t - T.pop) * 7 + ph0, 0.55); p.aL = [1.6 + g * 0.3, 0.2]; p.aR = [1.55 - g * 0.3, 0.25]; p.lean = 0.3; face = 'scream'; }
    if (t > T.turn2) { const f = sm(T.turn2, T.turn2 + 0.25, t); p = mixPose(p, { ...STAND, aL: [1.5, 0.3], aR: [1.55, 0.3] }, f); face = 'scream'; } }
  else { p = runPose((t - T.run) * 9 + ph0, 0.6); p.lean = 0.16; face = 'flat'; p.aL = [p.aL[0] * 0.7, 1.4]; p.aR = [p.aR[0] * 0.7, 1.4]; }
  return { p: { ...p, x: 0, z: 0, f: 1, blink: 0, face, look: [0, up > 0.3 ? 0.5 : 0], yaw: Math.PI / 2 + (p.yawOff ?? 0) }, up, face };
}
let heroNow = null;
function inCorridor(x, z) { const h = heroNow, c = ctx.camera.position; if (!h || h.y > 1) return false; const dx = h.x - c.x, dz = h.z - c.z, L2 = dx * dx + dz * dz; if (L2 < 1e-4) return false; const u = Math.max(0, Math.min(1, ((x - c.x) * dx + (z - c.z) * dz) / L2)); if (u > 0.92) return false; return Math.hypot(x - c.x - u * dx, z - c.z - u * dz) < 0.75; }
function updateCrowd(t) {
  const phonesOn = t > T.phones - 0.1 && t < T.run;
  for (let k = 0; k < 3; k++) { const C = crowd[k]; const { p, up, face } = crowdPose(k, t); C.tpl.pose(p, t); lookUp(C.tpl, up); const hr = C.tpl.hands.R; C.tpl.phone.visible = phonesOn && t >= T.phones + k * 0.12; C.tpl.phone.position.set(hr[0] + 0.03, hr[1] + 0.08, hr[2]); C.tpl.phone.rotation.set(0, 0, -0.25);
    const xf = C.list.map((q) => { const f = personXform(q, t); if (f.blown > 0.01) { EE.set(-f.blown * 1.2, f.psi - Math.PI / 2, 0); } else EE.set(0, f.psi - Math.PI / 2, 0); QQ.setFromEuler(EE); if (V1.set(f.x, f.g + 1.2, f.z).distanceTo(ctx.camera.position) < 1.6 || inCorridor(f.x, f.z)) return null; return new THREE.Matrix4().compose(V1.set(f.x, f.g - f.blown * 0.4, f.z), QQ, SV.set(q.s, q.s * q.look.h, q.s)); });
    stamp(C, xf, face, C.list.map((q) => q.look)); }
  people.forEach((q, i) => { const f = personXform(q, t); far.blob.setMatrixAt(i, M4.makeTranslation(f.x, f.g + 0.02, f.z)); }); far.blob.setMatrixAt(people.length, heroNow && heroNow.mode !== 'roof' && heroNow.mode !== 'hook' ? M4.makeTranslation(heroNow.x, 0.03, heroNow.z) : ZERO); far.blob.instanceMatrix.needsUpdate = true;
  const runK = t > T.run ? 1 : 0;
  far.list.forEach((q, i) => { let z = q.z0 + (t < T.run ? Math.sin(t * 0.3 + q.ph) * 0.5 : (t - T.run) * 4.6), x = q.x0; const bob = runK ? Math.abs(Math.sin(t * 9 + q.ph)) * 0.12 : Math.abs(Math.sin(t * 4.6 + q.ph)) * 0.04;
    EE.set(runK ? 0.18 : 0, 0, 0); QQ.setFromEuler(EE); M4.compose(V1.set(x, gnd(x, z) + bob, z), QQ, SV.setScalar(q.s)); far.body.setMatrixAt(i, M4); far.ink.setMatrixAt(i, M4); });
  far.body.instanceMatrix.needsUpdate = far.ink.instanceMatrix.needsUpdate = true;
}

// ---------- roof hunters (hook) ----------
function buildHunters() { for (let i = 0; i < 7; i++) { const r = bland(makeStickMan(THREE, { scarf: false, seed: 10 + i, detail: true, iris: '#2a2a30' })); const lk = pickLook(500 + i); applyLook(addLooks(THREE, r), lk); r.g.scale.y = lk.h; const w = wrap(r); hunters.push({ r, w, x: 10.6 + (i % 3) * 1.7 + H(i, 1) * 0.5, z0: -13.5 - Math.floor(i / 3) * 2.2 - H(i, 2) * 1.2, lead: i < 3 }); r.g.traverse((o) => { if (o.isMesh) o.userData.heat = 1; }); } }
function updateHunters(t) { const on = t < 6.68; for (const hu of hunters) { hu.w.visible = on; if (!on) continue; const e = te(t);
  let z = hu.z0 + Math.min(e, 1.15) * 9.5, p; const stop = -3.1 + (hu.lead ? 0 : -1.6 - H(hu.z0, 3) * 2); if (z > stop) z = stop;
  if (z < stop - 0.05 && e < 1.15) { p = runPose(e * 12 + hu.z0, 1); p.face = 'scream'; } else { const wob = Math.sin(e * 16 + hu.x) * (1 - sm(1.4, 2.6, e)); p = { ...STAND, lean: hu.lead ? 0.35 + wob * 0.15 : 0.05, aL: [1.6 + wob * 0.8, 0.2], aR: [1.5 - wob * 0.8, 0.3], face: 'scream' }; if (e > 2.6) { p = { ...STAND, aR: [1.45, 0.4], aL: [0.2, 0.3], face: 'o' }; } }
  if (hu.lead && e > 0.45 && e < 1.15) { const k = sm(0.45, 0.65, e); p = mixPose(p, { ...STAND, lean: 0.7, aL: [1.75, 0.05], aR: [1.65, 0.1], lL: [0.5, 0.3], lR: [-0.6, 0.1] }, k); p.face = 'scream'; }
  place(hu.w, hu.x, RH, z, 0); hu.r.pose({ ...p, x: 0, z: 0, f: 1, yaw: Math.PI / 2, look: [0, 0.1] }, t); } }

// ---------- clones (instanced copies of the hero) ----------
const NC = 50; const CL = [];
function buildClones() { const G = sets.C; clones.fly = makeTpl({ seed: 1 }, NC, G, { phone: false, hero: true }); clones.run = makeTpl({ seed: 1 }, NC, G, { phone: false, hero: true });
  for (let i = 0; i < NC; i++) { const a = i / NC * Math.PI * 2 + H(i, 1) * 0.4, r = 3.5 + H(i, 2) * 9; CL.push({ t0: T.pop + i * 0.024 + H(i, 3) * 0.05, a, r, x1: MCH[0] + Math.cos(a) * r, z1: MCH[1] + Math.sin(a) * r * 0.9, sp: 3.4 + H(i, 4) * 2.2, turn: (H(i, 5) - 0.5) * 1.4, ph: H(i, 6) * 6 }); } }
function cloneAt(c, t) { const u = t - c.t0; if (u < 0) return null; const top = [MCH[0], 3.6, MCH[1]]; if (u < 0.55) { const k = u / 0.55; return { x: lerp(top[0], c.x1, k), y: lerp(top[1], 0, k) + 3.2 * 4 * k * (1 - k), z: lerp(top[2], c.z1, k), psi: Math.atan2(c.x1 - top[0], c.z1 - top[2]), fly: true, sq: 1 }; }
  const w = u - 0.55; const a = c.a + c.turn * Math.sin(w * 0.9 + c.ph); const d = w * c.sp; const x = c.x1 + Math.sin(a) * d * 0.25 + Math.cos(a) * d, z = c.z1 + Math.sin(a) * d * 0.9; const sq = w < 0.12 ? 1 - 0.25 * Math.sin(w / 0.12 * Math.PI) : 1; return { x: Math.max(-7.5, Math.min(7.5, x)), y: gnd(x, z), z, psi: Math.atan2(Math.cos(a), Math.sin(a) * 0.9) + 0.0, fly: false, sq }; }
function updateClones(t) { const on = t > T.pop - 0.1 && t < T.run; for (const k of ['fly', 'run']) clones[k].parts.forEach((p) => (p.im.visible = on)); if (!on) return;
  const fp = { ...POSE.jump, lL: [0.9, 1.6], lR: [-0.3, 0.5], x: 0, z: 0, f: 1, yaw: Math.PI / 2, face: 'grin', wind: [-1, -0.5, 0], flutter: 1.2, y: 0.9 }; clones.fly.tpl.pose(fp, t);
  const rp = { ...runPose(t * 12, 1), x: 0, z: 0, f: 1, yaw: Math.PI / 2, face: t > T.turn2 ? 'o' : 'grin', wind: [-1, 0.25, 0], flutter: 1.2 }; clones.run.tpl.pose(rp, t);
  const xf = { fly: [], run: [] }; for (const c of CL) { const s = cloneAt(c, t); for (const k of ['fly', 'run']) { if (!s || (k === 'fly') !== s.fly) { xf[k].push(null); continue; } EE.set(0, s.psi - Math.PI / 2, 0); QQ.setFromEuler(EE); const born = sm(c.t0, c.t0 + 0.12, t); xf[k].push(new THREE.Matrix4().compose(V1.set(s.x, s.y, s.z), QQ, SV.set(born, born * s.sq, born))); } }
  stamp(clones.fly, xf.fly, 'grin'); stamp(clones.run, xf.run, t > T.turn2 ? 'o' : 'grin'); }

// ---------- props: cloak, drone, clone machine ----------
function buildProps() {
  const G = sets.C;
  // cloak: draped cloth (open cylinder + hood) with a starry midnight print
  const ct = canvasTex(512, 512, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#2a2f6a'); g.addColorStop(1, '#141836'); x.fillStyle = g; x.fillRect(0, 0, w, h); for (let i = 0; i < 160; i++) { x.fillStyle = `rgba(220,230,255,${0.4 + H(i, 1) * 0.6})`; const r = 1 + H(i, 2) * 3; x.beginPath(); x.arc(H(i, 3) * w, H(i, 4) * h, r, 0, 7); x.fill(); } x.strokeStyle = '#d6b45a'; x.lineWidth = 10; x.strokeRect(0, h - 14, w, 10); }, [2, 1]);
  const cg = new THREE.CylinderGeometry(0.34, 0.75, 1.75, 40, 12, true); cloak = new THREE.Mesh(cg, toon(THREE, '#ffffff', { map: ct, side: THREE.DoubleSide, transparent: true })); cloak.userData.base = cg.attributes.position.array.slice(); outline(THREE, cloak, 0.015); G.add(cloak); cloak.visible = false;
  const hood = new THREE.Mesh(new THREE.SphereGeometry(0.33, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.62), cloak.material); hood.position.y = 0.95; cloak.add(hood); fx.hood = hood;
  fx.spark = []; const SP = glowTex([[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(180,220,255,0.6)'], [1, 'rgba(120,180,255,0)']]); for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SP, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.userData = { a: H(i, 1) * 6.28, y: H(i, 2) * 2, r: 0.3 + H(i, 3) * 0.5 }; G.add(s); fx.spark.push(s); }
  // police drone
  drone = new THREE.Group(); G.add(drone); const dk = toon(THREE, '#2a2d34'), wt = toon(THREE, '#eef0f4');
  const db = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.55, 6, 16).rotateZ(Math.PI / 2), wt); outline(THREE, db, 0.02); drone.add(db);
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.1, 0.58), toon(THREE, '#2a5ad8')); stripe.position.y = 0.06; drone.add(stripe);
  fx.rotors = []; for (const [x, z] of [[0.75, 0.75], [-0.75, 0.75], [0.75, -0.75], [-0.75, -0.75]]) { const arm = new THREE.Mesh(new THREE.BoxGeometry(Math.hypot(x, z), 0.07, 0.09), dk); arm.position.set(x / 2, 0.05, z / 2); arm.rotation.y = -Math.atan2(z, x); drone.add(arm);
    const mot = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.16, 12), dk); mot.position.set(x, 0.1, z); drone.add(mot); const disc = new THREE.Mesh(new THREE.CircleGeometry(0.42, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#cfd6e0', transparent: true, opacity: 0.22, depthWrite: false })); disc.position.set(x, 0.2, z); drone.add(disc);
    const bl = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.015, 0.06), dk); bl.position.set(x, 0.2, z); drone.add(bl); fx.rotors.push(bl); }
  const gim = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 12), dk); gim.position.set(0.15, -0.28, 0); drone.add(gim); const lens = new THREE.Mesh(new THREE.CircleGeometry(0.08, 16), new THREE.MeshBasicMaterial({ color: '#ff3040' })); lens.position.set(0.16, -0.3, -0.155); lens.rotation.y = Math.PI; drone.add(lens);
  fx.dl = ['#ff2a3a', '#2a6aff'].map((c, i) => { const l = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, c], [1, 'rgba(0,0,0,0)']]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); l.scale.setScalar(0.7); l.position.set(i ? -0.42 : 0.42, 0.1, 0); drone.add(l); return l; });
  drone.traverse((o) => { if (o.isMesh) o.userData.heat = 0.35; });
  // clone machine: riveted base, glass tube with swirling glow, dome, dials, big red button on a pedestal, cables
  const M = new THREE.Group(); M.position.set(MCH[0], 0, MCH[1]); G.add(M); mach.g = M; const teal = toon(THREE, '#2a7d8a'), brass = toon(THREE, '#d8a84a'), steel = toon(THREE, '#aab2bc');
  const base = new THREE.Mesh(new THREE.CylinderGeometry(1.35, 1.5, 1.0, 32), teal); base.position.y = 0.5; outline(THREE, base, 0.03); M.add(base); const band = new THREE.Mesh(new THREE.TorusGeometry(1.42, 0.07, 8, 40), brass); band.rotation.x = Math.PI / 2; band.position.y = 0.95; M.add(band);
  for (let i = 0; i < 16; i++) { const rv = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6), brass); const a = i / 16 * 6.283; rv.position.set(Math.cos(a) * 1.44, 0.75, Math.sin(a) * 1.44); M.add(rv); }
  const tubeM = new THREE.MeshBasicMaterial({ color: '#9ff4ff', transparent: true, opacity: 0.25, depthWrite: false }); const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 2.2, 40, 1, true), tubeM); tube.position.y = 2.1; M.add(tube); mach.tube = tube;
  const swirl = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#000'; x.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { x.strokeStyle = `rgba(120,255,240,${0.2 + H(i, 1) * 0.5})`; x.lineWidth = 3 + H(i, 2) * 6; x.beginPath(); const y = H(i, 3) * h; x.moveTo(0, y); x.bezierCurveTo(w * 0.3, y - 40, w * 0.6, y + 40, w, y); x.stroke(); } }, [2, 1]);
  const core = new THREE.Mesh(new THREE.CylinderGeometry(0.88, 0.88, 2.15, 40, 1, true), new THREE.MeshBasicMaterial({ map: swirl, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); core.position.y = 2.1; M.add(core); mach.core = core;
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.05, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), teal); dome.position.y = 3.2; outline(THREE, dome, 0.03); M.add(dome); const ring = new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.09, 8, 40), brass); ring.rotation.x = Math.PI / 2; ring.position.y = 3.2; M.add(ring);
  const ring2 = ring.clone(); ring2.position.y = 1.0; M.add(ring2); for (let i = 0; i < 4; i++) { const post = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 2.2, 8), brass); const a = i / 4 * 6.283 + 0.4; post.position.set(Math.cos(a) * 1.0, 2.1, Math.sin(a) * 1.0); M.add(post); }
  const antn = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.9, 6), steel); antn.position.y = 4.6; M.add(antn); mach.bulb = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 12), new THREE.MeshBasicMaterial({ color: '#ff5050' })); mach.bulb.position.y = 5.1; M.add(mach.bulb);
  mach.glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(160,255,240,0.9)'], [1, 'rgba(0,255,220,0)']]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); mach.glow.scale.set(4, 5, 1); mach.glow.position.y = 2.2; M.add(mach.glow);
  mach.light = new THREE.PointLight('#7ff4ff', 6, 14, 1.5); mach.light.position.y = 2.2; M.add(mach.light);
  // control pedestal with the big red button (faces the hero)
  const ped = new THREE.Group(); ped.position.set(HM[0] - MCH[0] + 0.85, 0, HM[1] - MCH[1] + 0.05); M.add(ped); const col = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 1.05, 16), steel); col.position.y = 0.52; outline(THREE, col, 0.02); ped.add(col);
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.1, 24), toon(THREE, '#f2c21a')); plate.position.y = 1.08; ped.add(plate); mach.btn = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.22, 0.14, 24), toon(THREE, '#e8202e')); mach.btn.position.y = 1.18; outline(THREE, mach.btn, 0.02); ped.add(mach.btn);
  const pan = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.7, 0.12), toon(THREE, '#1f4f58')); pan.position.set(-1.2, 0.75, 0.55); pan.rotation.y = -0.9; M.add(pan); for (let i = 0; i < 3; i++) { const dial = new THREE.Mesh(new THREE.CircleGeometry(0.11, 20), new THREE.MeshBasicMaterial({ color: '#f4f0d8' })); dial.position.set(-1.2 + Math.cos(-0.9) * (i - 1) * 0.32 + Math.sin(-0.9) * 0.07, 0.8, 0.55 - Math.sin(-0.9) * (i - 1) * 0.32 * -1 + 0.07 * Math.cos(-0.9)); dial.rotation.y = -0.9; M.add(dial); }
  for (let i = 0; i < 3; i++) { const pts = []; for (let j = 0; j <= 10; j++) { const k = j / 10; pts.push(new THREE.Vector3(1.3 + k * 2.5, 0.06 + Math.sin(k * Math.PI) * 0.12, -0.6 + i * 0.4 + Math.sin(k * 5 + i) * 0.3)); } const cab = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.06, 6), toon(THREE, ['#e84a3a', '#2a2a30', '#f2c21a'][i])); M.add(cab); }
  M.traverse((o) => { if (o.isMesh) o.userData.heat = 0.3; });
  fx.popPuffs = []; for (let i = 0; i < 24; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: fx.PUFF, transparent: true, depthWrite: false })); s.visible = false; G.add(s); fx.popPuffs.push(s); }
}

// ---------- crew at the space-station window ----------
function buildCrew() { for (let i = 0; i < 10; i++) { const r = bland(makeStickMan(THREE, { scarf: false, seed: 20 + i, detail: true, iris: '#2a2a30' })); const lk = pickLook(700 + i); applyLook(addLooks(THREE, r), lk); r.g.scale.y = lk.h; const w = new THREE.Group(); w.add(r.g); orb.wm.add(w); w.scale.setScalar(0.9); crew.push({ r, w, x: -7.6 + i * 1.7 + (H(i, 1) - 0.5) * 0.3, t0: T.crew + i * 0.08 + H(i, 2) * 0.12 }); } }
function updateCrew(t) { for (const c of crew) { const k = sm(c.t0, c.t0 + 0.45, t); c.w.visible = t > T.but; if (!c.w.visible) continue; const bob = Math.sin(t * 1.3 + c.x) * 0.06;
  c.w.position.set(c.x, -1.55 + bob, lerp(-0.6, 1.25, k)); c.w.rotation.set(0, -Math.PI / 2, 0);
  const point = sm(T.look - 0.1 + c.x * 0.01, T.look + 0.2, t); const p = { ...POSE.float, x: 0, y: 0.9, z: 0, f: 1, yaw: Math.PI / 2, face: point > 0.5 ? 'o' : 'smile', lean: 0.15 * k, aR: [lerp(0.6, 1.55, point), lerp(0.4, 0.05, point)], aL: [lerp(-0.4, 1.9, k), 1.2], lL: [0.4, 0.3], lR: [-0.2, 0.4], look: [0, 0] };
  c.r.pose(p, t); c.r.head.scale.set(1, 1, 1 - 0.12 * k * (1 - point * 0.5)); } }

// ---------- materials: invisibility shimmer, thermal swap ----------
function ghostMat(base) { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uA: { value: 0 }, uT: { value: 0 } },
  vertexShader: 'varying vec3 vN, vV; void main(){ vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.); vV = -mv.xyz; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform float uA, uT; varying vec3 vN, vV; void main(){ float f = pow(1. - abs(dot(normalize(vN), normalize(vV))), 2.2); float w = 0.6 + 0.4 * sin(uT * 9. + vV.y * 14.); gl_FragColor = vec4(mix(vec3(0.75, 0.9, 1.), vec3(1.), f), (0.04 + f * 0.55 * w) * uA); }' }); return m; }
function buildHero() { hero = makeStickMan(THREE, { detail: true }); addRim(hero.head.children[0].material, 0.3); heroW = wrap(hero);
  heroMats = []; hero.g.traverse((o) => { if (o.isMesh) { o.userData.heat = 2; heroMats.push({ o, m0: o.material, v0: o.visible, ink: o.material.isMeshBasicMaterial && o.material.side === THREE.BackSide }); } }); fx.ghost = ghostMat(); }
let heroLook = 'normal';
function setHeroLook(mode, a = 1) { if (mode === heroLook && mode !== 'ghost') return; heroLook = mode; for (const h of heroMats) { if (mode === 'ghost') { h.o.material = fx.ghost; if (h.ink) h.o.visible = false; } else { h.o.material = h.m0; if (h.ink) h.o.visible = true; } } }
const COLD = new THREE.MeshLambertMaterial({ color: '#232a78', emissive: '#0b0d36' }), WARM = new THREE.MeshBasicMaterial({ color: '#ff8a1e' }), HOT = new THREE.MeshBasicMaterial({ color: '#fff4c0' }), MID = new THREE.MeshBasicMaterial({ color: '#a8306a' }), SKYT = new THREE.MeshBasicMaterial({ color: '#05061c', side: THREE.BackSide, depthWrite: false, fog: false });
let thermalList = null;
function buildThermalList() { thermalList = []; sets.C.traverse((o) => { if (!(o.isMesh || o.isInstancedMesh || o.isSprite || o.isPoints)) return; const ink = o.material?.isMeshBasicMaterial && o.material.side === THREE.BackSide && o.material.color?.getHex() < 0x222222; thermalList.push({ o, m0: o.material, ink }); }); }
const mat = (o) => o.userData.m0 ?? o.material;
function setThermal(on) { if (on === thermalOn) return; thermalOn = on; const G = sets.C;
  for (const e of thermalList) { const o = e.o; o.userData.m0 = e.m0; if (!on) { o.material = e.m0; if (o.userData.thHide) { o.visible = o.userData.thVis; delete o.userData.thHide; } continue; }
    if (o.isSprite || o.isPoints || (e.m0.transparent && !e.m0.depthWrite && o.userData.heat === undefined)) { o.userData.thHide = true; o.userData.thVis = o.visible; o.visible = false; continue; } if (e.ink) continue;
    let h = o.userData.heat ?? (o.parent?.userData?.heat ?? -1); if (o === fx.sky) { o.material = SKYT; continue; }
    o.material = h >= 2 ? HOT : h >= 1 ? WARM : h > 0.2 ? MID : COLD; }
  ctx.scene.fog.color.set(on ? '#06071e' : '#f0b893'); }

// ---------- setup ----------
export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c; toonRamp(THREE, [0.34, 0.56, 0.8, 1.0]);
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  camera.far = 4000; camera.updateProjectionMatrix(); scene.fog = new THREE.Fog('#f0b893', 90, 520);
  for (const [k, x] of [['C', 0], ['O', OX]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  buildCity(sets.C, fx); buildOrbit(sets.O, orb); buildHero(); buildHunters(); buildCrowd(); buildClones(); buildProps(); buildCrew();
  await fx.propsReady; window.__H = { get heroW() { return heroW; }, get hero() { return hero; }, sets, fx, get cam() { return ctx.camera; } };
  buildHud(document.getElementById('stage'), fx); buildThermalList();
  post = makePost(THREE, renderer, { bloom: 0.2, threshold: 0.9, pr: 1.0 }); camB = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 4000);
  // engine whooshes off: the SFX bed carries every hit
  let sh; Object.defineProperty(window, 'short', { configurable: true, get: () => sh, set: (v) => { sh = v; v.sfx = []; } });
}

// ---------- per-frame ----------
function heroCam(cam, t, sh) { // follow cams for the chase, crane and rocket shots
  if (sh.follow === 'hook') { const h = smooth(heroState, t, sameHero); const u = t / 2.75; const a = Math.PI - 0.5 - (Math.PI - 0.15) * (u < 0.45 ? u / 0.45 * 0.55 : 0.55 + (u - 0.45) / 0.55 * 0.45) ; const r = t < 1.24 ? lerp(4.6, 4.2, sm(0, 1.24, t)) : lerp(4.2, 5.0, sm(1.24, 2.75, t)); const cy = h.y;
    cam.position.set(h.x + Math.sin(a) * r, cy + lerp(1.5, 1.1, sm(0.5, 1.3, t)) + 0.5 * sm(1.9, 2.75, t), h.z + Math.cos(a) * r); cam.lookAt(h.x, cy + 0.75, h.z + 0.6); }
  else if (sh.follow === 'ramp') { const k = sm(33.18, 34.75, t); const hz = Math.min(heroRunZ(Math.min(t, T.inside)), HATCH[2]); cam.position.set(lerp(-6.5, -10, k), lerp(1.5, 4.0, k), hz - lerp(3.2, 2.0, k)); cam.lookAt(0, lerp(1.2, 3.8, k), hz + lerp(0.4, 1.2, k)); }
  else if (sh.follow === 'chase') { const z = heroRunZ(t); const k = sm(28.52, 31.0, t); cam.position.set(lerp(2.4, 1.6, k), 0.75 + 0.05 * Math.sin(t * 12.5), z + lerp(3.6, 2.8, k)); cam.lookAt(0.2, 1.35, z - 3); }
  else if (sh.follow === 'crane') { const z = heroRunZ(t); const k = sm(31.0, 33.18, t); const e = k * k * (3 - 2 * k) * 0.8 + 0.2 * k; cam.position.set(lerp(1.6, 6, e), lerp(0.75, 34, e), z + lerp(2.8, 14, e)); cam.lookAt(lerp(0.2, 0, e), lerp(1.35, 0, e), z + lerp(-3, -26, e)); }
  else if (sh.follow === 'rocket') { const y = rocketY(t); const k = sm(34.75, 37.36, t); const a = lerp(-2.3, -2.7, k); const rr = lerp(30, 40, k); cam.position.set(Math.cos(a) * rr, lerp(7, 14, sm(34.75, 35.6, t)) + y * 0.9, PAD[1] + Math.sin(a) * rr); cam.lookAt(0, lerp(11, 9, k) + y * 0.85, PAD[1]); }
  cam.fov = sh.fov ?? 45; cam.updateProjectionMatrix(); }
export const rocketY = (t) => (t < T.lift ? 0 : 0.5 * 26 * (t - T.lift) ** 2 + 2 * (t - T.lift));
const nz = (t, s) => Math.sin(t * 0.53 + s) * 0.5 + Math.sin(t * 1.37 + s * 2.1) * 0.3 + Math.sin(t * 3.1 + s * 3.7) * 0.14;
function setCam(cam, sh, t) { if (sh.follow) heroCam(cam, t, sh); else { shotCamera(cam, [sh], t); }
  const a = sh.set === 'O' ? 0.012 : sh.thermal ? 0.02 : 0.015; cam.position.x += nz(t, 0) * a; cam.position.y += nz(t, 4) * a * 0.6; cam.position.z += nz(t, 9) * a * 0.5; cam.updateMatrixWorld();
  // impacts: soft shake + fov punch
  let e = 0; for (const [t0, m] of [[T.stamp, 0.6], [2.27, 0.5], [T.pop, 0.4], [T.match, 0.35], [T.ignite, 0.7], [T.lift, 0.5], [T.crack1, 0.3], [T.crack2, 0.3], [T.crack3, 0.3], [T.stamp2, 0.6]]) if (t > t0) e += m * Math.exp(-(t - t0) * 4.5);
  if (t > T.ignite && t < 37.36) e += 0.18;
  if (e > 0.002) { cam.rotateZ(Math.sin(t * 31) * 0.016 * e); cam.rotateX(Math.cos(t * 23) * 0.012 * e); cam.position.y += Math.sin(t * 37) * 0.05 * e; }
  const punch = [[T.stamp, 2.2], [T.slots, 1.2], [T.match, 1.4], [T.stamp2, 2.2]].reduce((s, [t0, m]) => s + (t > t0 && t < t0 + 0.6 ? 0.5 * m * Math.exp(-(t - t0) * 6) * Math.sin(Math.min(1, (t - t0) * 14) * Math.PI / 2) : 0), 0);
  cam.fov -= punch; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
const TD = 0.6;
function trans(t) { let i = shots.findIndex((x) => t >= x.start && t < x.end); if (i < 0) i = shots.length - 1; const cur = shots[i], prev = shots[i - 1]; const on = !!prev && !cur.cont && t - cur.start < TD; return { cur, prev, on, mix: on ? sm(0, TD, t - cur.start) : 1, i }; }
function showSet(s) { for (const [k, g] of Object.entries(sets)) g.visible = k === s; ctx.scene.background = s === 'O' ? new THREE.Color('#02030a') : null; ctx.scene.fog = s === 'O' ? null : fx.fogC ?? (fx.fogC = ctx.scene.fog); }

function updateC(t, thermal) {
  setThermal(!!thermal); fx.sky.update(t); mat(fx.glare).opacity = 0.85;
  // street lamps warm up as the sun sets
  const dusk = 0.55 + 0.25 * sm(0, 37, t); fx.glows.forEach((g) => (mat(g).opacity = dusk * 0.8)); fx.pools.forEach((p) => (mat(p).opacity = dusk * 0.7));
  const ph = Math.floor(t / 2.5) % 3; fx.tl.forEach((l) => l.forEach((m, k) => mat(m).color.set(['#ff3b30', '#ffcc00', '#34c759'][k]).multiplyScalar(k === [2, 1, 0][ph] ? 1.3 : 0.18)));
  // hero
  const h = smooth(heroState, t, sameHero); heroNow = h; heroW.visible = h.mode !== 'gone' && h.mode !== 'orbit';
  if (heroW.visible) { place(heroW, h.x, h.y, h.z, h.psi); hero.pose({ ...h.p, x: 0, z: 0, f: 1 }, t); lookUp(hero, h.up); }
  const ghost = t > T.vanish && t < T.item2 - 0.3; const ga = sm(T.vanish, T.vanish + 0.5, t); if (thermal) { heroMats.forEach((m) => { m.o.material = m.ink || m.m0.transparent ? m.m0 : HOT; if (m.ink) m.o.visible = true; }); heroLook = 'thermal'; } else if (ghost) { setHeroLook('ghost'); fx.ghost.uniforms.uA.value = 1 - 0.35 * ga; fx.ghost.uniforms.uT.value = t; } else setHeroLook('normal');
  if (thermal && t > T.glow) { const pulse = 1 + 0.25 * Math.max(0, Math.sin((t - T.glow) * 9)); HOT.color.setRGB(1, 0.96 * pulse, 0.78 * pulse); }
  // cloak: thrown up, drapes down over him, dissolves
  cloak.visible = t > 12.35 && t < T.vanish + 0.55 && !thermal; if (cloak.visible) { const up = sm(12.35, 12.9, t), drape = sm(13.0, 13.6, t), fade = sm(T.vanish - 0.05, T.vanish + 0.5, t); cloak.position.set(h.x, lerp(2.9, 0.05, drape) + (1 - up) * 0.8, h.z); cloak.rotation.y = t * 2.5 * (1 - drape) + h.psi;
    const pa = cloak.geometry.attributes.position, b0 = cloak.userData.base; for (let i = 0; i < pa.count; i++) { const x = b0[i * 3], y = b0[i * 3 + 1], z = b0[i * 3 + 2]; const a = Math.atan2(z, x), w = 1 + 0.12 * Math.sin(a * 5 + t * 9 + y * 3) * (1 - drape * 0.7) + 0.5 * (1 - drape) * (y + 0.9) * 0.5; pa.setXYZ(i, x * w, y + 0.88, z * w); }
    pa.needsUpdate = true; cloak.geometry.computeVertexNormals(); cloak.material.opacity = 1 - fade; cloak.scale.set(1, lerp(0.35, 1, drape) * up, 1); fx.hood.visible = drape > 0.6; }
  fx.spark.forEach((s, i) => { const k = sm(T.vanish - 0.2, T.vanish + 0.2, t) * (1 - sm(T.vanish + 0.4, T.vanish + 1.3, t)); s.visible = k > 0.01 && !thermal; if (!s.visible) return; const u = s.userData; const a = u.a + t * 3; s.position.set(h.x + Math.cos(a) * u.r * (1 + k), u.y * 1.1 + (t - T.vanish) * 0.6, h.z + Math.sin(a) * u.r * (1 + k)); s.scale.setScalar(0.25 * k * (0.6 + 0.4 * Math.sin(t * 20 + i))); });
  // drone hovers over the street
  drone.visible = t > 15.6 && t < T.item2; if (drone.visible) { drone.position.set(2.6 + Math.sin(t * 1.3) * 0.15, 7.0 + Math.sin(t * 2.1) * 0.12, 27.4); drone.rotation.set(Math.sin(t * 1.7) * 0.05, -2.3 + Math.sin(t * 0.8) * 0.1, Math.cos(t * 1.9) * 0.05); fx.rotors.forEach((r, i) => (r.rotation.y = t * 70 + i)); fx.dl.forEach((l, i) => (mat(l).opacity = (Math.sin(t * 9 + i * Math.PI) > 0 ? 1 : 0.15))); }
  // CCTV: idle scan, lock onto the hero once the cameras wake
  const tgt = h.mode === 'roof' ? HERO_ROOF : V2.set(h.x, 1.6, h.z); const lock = t > T.cams - 0.2 && t < T.item1 ? sm(T.cams - 0.2, T.cams + 0.6, t) : t > T.glow && t < T.item2 ? sm(T.glow, T.glow + 0.4, t) : t > T.turn2 && t < T.run ? 1 : 0;
  for (const c of fx.cams) { V3.copy(tgt).sub(c.g.position); const ya = Math.atan2(V3.x, V3.z) - 0, pa = -Math.atan2(V3.y, Math.hypot(V3.x, V3.z)); const idle = Math.sin(t * 0.6 + c.ph) * 0.7; c.yaw.rotation.y = angLerp(c.base + idle, ya, lock); c.pitch.rotation.x = lerp(0.25, pa, lock);
    const blink = Math.sin(t * (lock ? 14 : 3) + c.ph) > 0.2; mat(c.led).color.set(blink ? '#ff2030' : '#5a0a10'); mat(c.glow).opacity = blink ? (lock ? 1 : 0.5) : 0.05; }
  // clone machine
  { const charge = sm(T.button, T.button + 0.3, t) * (1 - sm(23.6, 24.4, t)); mat(mach.core).opacity = 0.35 + 0.65 * charge; mach.core.rotation.y = t * (1 + charge * 8); mat(mach.core).map.offset.y = t * 0.4; mat(mach.glow).opacity = 0.25 + 0.75 * charge; mach.light.intensity = 4 + 16 * charge;
    mat(mach.bulb).color.set(Math.sin(t * 12) > 0 && charge > 0.1 ? '#ff4040' : '#5a1010'); mach.btn.position.y = 1.18 - 0.07 * (sm(21.3, 21.45, t) * (1 - sm(21.7, 21.9, t))); mach.g.visible = t > 19 && t < T.run + 3; mach.tube.scale.set(1 + 0.04 * Math.sin(t * 30) * charge, 1, 1 + 0.04 * Math.sin(t * 30) * charge); }
  fx.popPuffs.forEach((s, i) => { const c = CL[i * 2]; const u = c ? t - c.t0 : -1; s.visible = u > 0 && u < 0.6; if (!s.visible) return; s.position.set(MCH[0] + Math.cos(i) * 0.4, 3.6 + u * 1.5, MCH[1] + Math.sin(i) * 0.4); s.scale.setScalar(0.6 + u * 3); mat(s).opacity = 1 - u / 0.6; });
  updateHunters(t); updateCrowd(t); updateClones(t);
  // rocket: hatch, ignition, liftoff
  { const R = fx.rocket; const y = rocketY(t); R.position.y = 1.25 + y; R.rotation.z = t > T.lift ? Math.sin(t * 40) * 0.002 : 0; fx.hatch.rotation.y = lerp(-1.6, 0, sm(T.inside + 0.05, T.inside + 0.35, t)); fx.gArm.position.x = -3.6 + 2.2 * sm(34.4, 34.9, t);
    const ig = sm(T.ignite, T.ignite + 0.25, t); fx.flame.forEach((f, i) => { f.visible = ig > 0.01; f.position.set(Math.sin(t * 50 + i) * 0.1, -1.2 - i * 1.3 * (0.6 + ig), 0); f.scale.set((2.6 - i * 0.22) * (0.8 + 0.2 * Math.sin(t * 60 + i * 2)) * ig, (3.2 + i * 0.4) * ig, 1); }); fx.flameL.intensity = 40 * ig;
    fx.smoke.forEach((s) => { const u = s.userData; const k = sm(T.ignite, T.ignite + 1.2 * u.d, t); s.visible = k > 0.01; if (!s.visible) return; const rr = 3 + u.r * 13 * k; s.position.set(Math.cos(u.a) * rr, 1.5 + u.h * 6 * k + (u.h > 0.7 ? Math.min(y, 40) * u.r : 0), Math.sin(u.a) * rr); s.scale.setScalar(u.s * (0.6 + k * 1.2)); mat(s).opacity = 0.95 * (1 - sm(36.6, 37.4, t) * 0.3); mat(s).rotation = u.rot + t * 0.3; }); }
}
function updateO(t) {
  orb.earth.rotation.y = 1.9 + t * 0.004; orb.clouds.rotation.y = 1.9 + t * 0.0055; orb.cap.rotation.set(0.05 * Math.sin(t * 0.3), Math.PI + 0.06 * Math.sin(t * 0.2), 0.04 * Math.sin(t * 0.4)); orb.cap.rotation.y = 0;
  const k = sm(T.issIn, 41.9, t); orb.iss.position.x = lerp(80, -3.6, 1 - (1 - k) * (1 - k)); orb.iss.visible = t > T.but - 0.1; orb.iss.position.z = -7.6; updateCrew(t);
  const h = smooth(heroState, t, sameHero); heroNow = null; if (h.mode === 'orbit') { if (heroW.parent !== orb.cap) orb.cap.add(heroW); heroW.visible = true; setHeroLook('normal'); heroW.scale.setScalar(0.92); place(heroW, 0, h.y - 0.9, h.z, h.psi); hero.pose({ ...h.p, x: 0, z: 0, f: 1 }, t); lookUp(hero, h.up); }
}
export function update(t) {
  const tr = trans(t); const { camera } = ctx; setCam(camera, tr.cur, t);
  if (tr.cur.set === 'C' && heroW.parent !== sets.C) { sets.C.add(heroW); heroW.scale.setScalar(1); }
  if (tr.cur.set === 'C') updateC(t, tr.cur.thermal); else updateO(t);
  showSet(tr.cur.set); updateHud(t, { camera, hero, heroW, T, thermal: !!tr.cur.thermal, set: tr.cur.set });
}
function postFx(t, s, thermal) {
  const o = { lens: [0, 0, 0, 0], lens2: [0, 0, 0, 0], shock: [0, 0, 0, 0], blur: 0, ca: 0, bloom: 0.14, threshold: 0.9, vig: 0.3, sat: 1.06 };
  if (t > T.freeze0 && t < T.freeze1) { const k = sm(T.freeze0, T.freeze0 + 0.08, t) * (1 - sm(T.freeze1 - 0.08, T.freeze1, t)); o.sat = lerp(1.06, 0.12, k); o.vig = 0.3 + 0.25 * k; o.ca = 0.004 * k; }
  if (t > T.stamp2) { const k = sm(T.stamp2, T.stamp2 + 0.08, t); o.sat = lerp(1.06, 0.12, k); o.vig = 0.55; }
  for (const [t0, a] of [[T.stamp, 0.03], [T.match, 0.02], [T.stamp2, 0.03]]) if (t > t0 && t < t0 + 0.8) o.shock = [0.5, 0.55, (t - t0) * 0.9, a * (1 - sm(t0, t0 + 0.8, t))];
  if (thermal) { o.bloom = 0.55; o.threshold = 0.6; o.sat = 1.15; o.vig = 0.5; o.ca = 0.004; }
  if (s === 'O') { o.bloom = 0.22; o.threshold = 0.92; o.vig = 0.36; }
  if (t > T.ignite && t < 36) o.bloom = 0.3;
  return o;
}
export function render(c, t) {
  const { renderer, scene, camera } = c; renderer.domElement.style.filter = ''; const tr = trans(t); let drawB = null;
  if (tr.on) { const tp = tr.prev.end - 1e-3; setCam(camB, tr.prev, tp); camB.far = 4000; camB.updateProjectionMatrix();
    drawB = () => { if (tr.prev.set === 'C') updateC(tp, tr.prev.thermal); else updateO(tp); showSet(tr.prev.set); renderer.render(scene, camB); if (tr.cur.set === 'C') updateC(t, tr.cur.thermal); else updateO(t); showSet(tr.cur.set); }; }
  post.frame({ drawA: () => { showSet(tr.cur.set); renderer.render(scene, camera); }, drawB, mix: tr.mix, ...postFx(t, tr.cur.set, tr.cur.thermal) });
}
