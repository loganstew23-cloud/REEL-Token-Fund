// Cast: Sketchfab animals (skeletal clips, toon + skinned ink), procedural mosquitoes, stick-man poses.
import * as THREE from 'three';
import { loadAnimated } from '/engine/kit/models.js';
import { POSE } from '/engine/kit/stickman.js';
import { toon, outline } from '/engine/kit/toon.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { H } from '/engine/kit/util.js';

// model forward axis -> +z (heading psi: facing (sin psi, 0, cos psi))
export const YAW = { cat_sphynx: 0, pitbull: 0, dog_tan: 0, chicken_a: 0, cow_anim: Math.PI, bull_real: -Math.PI / 2, lion_maned: -Math.PI / 2, trex_real: 0 };
export const CLIP = { cat: 'Cat_Idle', catHiss: 'Cat_Hiss_Defensive', pitRun: 'Armature.008|Run', pitBark: 'Armature.008|Bark', pitWalk: 'Armature.008|Walkl', pitIdle: 'Armature.008|IDdle', tanDog: 'Take 001',
  hen: 'Take 001', flap: 'Take 001', cowAtk: 'Armature|Attack1', cowIdle: 'Armature|idle1', bull: 'Bull_game_rig|Bull_game_Trot', bullIdle: 'Bull_game_rig|Bull_game_Idle', bullWalk: 'Bull_game_rig|Bull_game_walk', lionRun: 'RootNode_TempMotion', trex: '02_Walk', trexRoar: '04_Attack' };
// chicken_a 'Take 001' windows (clipsheet --loop): head-down run loop 3.2-4.8s, wing-flap hop 2.2-3.8s, peck/crouch ~0.7-1.1s
export const DOG = { walk: (t) => (((t % 1.333) + 1.333) % 1.333) };
export const HEN = { run: (t) => 3.2 + (((t % 1.6) + 1.6) % 1.6), flap: (t) => 2.2 + (((t % 1.6) + 1.6) % 1.6), peck: (t) => 0.9 + 0.2 * Math.sin(t * 3) };
export async function beast(name, { size = 1, clip, tint, edge = 0.012 } = {}) {
  const m = await loadAnimated(THREE, name, { size, toonify: true, fitClip: clip, edge, tint });
  const w = new THREE.Group(); m.g.rotation.y = YAW[name] ?? 0; w.add(m.g);
  const bones = {}; m.root.traverse((o) => { if (o.isBone) bones[o.name] = o; });
  return { ...m, w, bones, name, put(x, y, z, psi = 0) { w.position.set(x, y, z); w.rotation.y = psi; return this; }, anim(c, t, speed = 1) { m.play(c, t, { speed }); } };
}
export const bone = (b, prefix) => Object.values(b.bones).find((o) => o.name.startsWith(prefix));
const Q = new THREE.Quaternion(), E = new THREE.Euler();
export function twist(o, x = 0, y = 0, z = 0) { if (!o) return; Q.setFromEuler(E.set(x, y, z)); o.quaternion.multiply(Q); }

// ---------- mosquito (detailed single + instanced swarm) ----------
function mosquitoParts() { // body along +z, ~1 unit long
  const body = [], dark = [], legs = [];
  const add = (arr, g) => arr.push(g.index ? g.toNonIndexed() : g);
  const abd = new THREE.CapsuleGeometry(0.075, 0.42, 4, 10).rotateX(Math.PI / 2).translate(0, 0.02, -0.28); add(body, abd);
  for (let i = 0; i < 6; i++) add(dark, new THREE.TorusGeometry(0.077, 0.012, 4, 14).translate(0, 0.02, -0.12 - i * 0.065));
  add(body, new THREE.SphereGeometry(0.11, 12, 10).scale(1, 0.95, 1.2).translate(0, 0.05, 0.03)); add(dark, new THREE.SphereGeometry(0.07, 10, 8).translate(0, 0.03, 0.18));
  for (const s of [-1, 1]) add(dark, new THREE.SphereGeometry(0.04, 8, 6).translate(s * 0.045, 0.05, 0.21));
  add(dark, new THREE.CylinderGeometry(0.006, 0.012, 0.36, 5).rotateX(Math.PI / 2 + 0.45).translate(0, -0.05, 0.37));
  for (const s of [-1, 1]) add(dark, new THREE.CylinderGeometry(0.006, 0.006, 0.2, 4).rotateX(-0.9).rotateZ(s * 0.4).translate(s * 0.05, 0.12, 0.26));
  for (const [z, sp] of [[0.08, 0.7], [0.03, 0], [-0.02, -0.7]]) for (const s of [-1, 1]) { const a = new THREE.Vector3(s * 0.05, 0.0, z), k = new THREE.Vector3(s * 0.3, 0.14, z + sp * 0.2), f = new THREE.Vector3(s * 0.48, -0.32, z + sp * 0.42);
    for (const [p, q] of [[a, k], [k, f]]) { const d = new THREE.Vector3().subVectors(q, p); const g = new THREE.CylinderGeometry(0.006, 0.009, d.length(), 4); g.translate(0, d.length() / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); g.translate(p.x, p.y, p.z); add(legs, g); } }
  const wing = new THREE.Shape(); wing.moveTo(0, 0); wing.bezierCurveTo(0.12, 0.05, 0.42, 0.04, 0.5, -0.02); wing.bezierCurveTo(0.42, -0.08, 0.12, -0.08, 0, 0);
  const wg = new THREE.ShapeGeometry(wing, 8).rotateX(-Math.PI / 2); return { body: mergeGeometries(body), dark: mergeGeometries(dark), legs: mergeGeometries(legs), wing: wg };
}
let MP = null; const wingMat = () => new THREE.MeshBasicMaterial({ color: '#dfefff', transparent: true, opacity: 0.45, side: THREE.DoubleSide, depthWrite: false });
export function makeMosquito() { MP ??= mosquitoParts(); const g = new THREE.Group();
  const b = new THREE.Mesh(MP.body, toon(THREE, '#5a4a3e')); outline(THREE, b, 0.01); g.add(b); const d = new THREE.Mesh(MP.dark, toon(THREE, '#1e1a18')); g.add(d); const l = new THREE.Mesh(MP.legs, toon(THREE, '#2a2420')); g.add(l);
  const wings = [-1, 1].map((s) => { const p = new THREE.Group(); p.position.set(s * 0.06, 0.13, 0.04); g.add(p); const w = new THREE.Mesh(MP.wing, wingMat()); w.scale.x = s; w.rotation.y = s * 0.35; p.add(w); return { p, s }; });
  return { g, flap(t, k = 1) { wings.forEach(({ p, s }) => (p.rotation.z = s * (0.15 + Math.sin(t * 120) * 0.9 * k))); } }; }
export function makeSwarm(G, n) { MP ??= mosquitoParts(); const geo = mergeGeometries([MP.body.clone(), MP.dark.clone(), MP.legs.clone()].map((g) => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal'].includes(k)) g.deleteAttribute(k); return g; }));
  const body = new THREE.InstancedMesh(geo, toon(THREE, '#2e2622'), n); const wings = new THREE.InstancedMesh(mergeGeometries([MP.wing.clone().scale(1, 1, 1).translate(0.06, 0.13, 0.04), MP.wing.clone().scale(-1, 1, 1).translate(-0.06, 0.13, 0.04)]), wingMat(), n);
  for (const m of [body, wings]) { m.frustumCulled = false; m.count = 0; G.add(m); } return { body, wings, n }; }

// ---------- stick-man poses ----------
export const STAND = { ...POSE.stand, aL: [0.08, 0.12], aR: [-0.08, 0.12], lL: [0.05, 0.05], lR: [-0.05, 0.05], y: 0.9 };
export const walkPose = (ph, a = 1) => { const s = Math.sin(ph), c = Math.cos(ph); const kn = (x) => 0.06 + 0.85 * Math.max(0, x) ** 1.4;
  return { ...POSE.stand, lean: 0.06 * a, tilt: 0.025 * Math.sin(ph * 2) * a, lL: [0.46 * s * a, kn(c) * a + 0.04], lR: [-0.46 * s * a, kn(-c) * a + 0.04],
    aL: [-0.4 * s * a + 0.04, 0.22 + 0.35 * Math.max(0, -s) * a], aR: [0.4 * s * a - 0.04, 0.22 + 0.35 * Math.max(0, s) * a], y: 0.905 - 0.04 * a * s * s }; };
export const runPose = (ph, a = 1) => { const s = Math.sin(ph), c = Math.cos(ph); const kn = (x) => 0.15 + 1.5 * Math.max(0, x) ** 1.2;
  return { ...POSE.stand, lean: 0.24 * a, lL: [0.95 * s * a, kn(c) * a], lR: [-0.95 * s * a, kn(-c) * a], aL: [-0.95 * s * a + 0.2, 1.5], aR: [0.95 * s * a + 0.2, 1.5], y: 0.86 + 0.07 * a * Math.abs(c) }; };
export const cheerPose = (t, ph = 0) => { const b = Math.sin(t * 9 + ph); return { ...STAND, aL: [2.6 + b * 0.25, 0.3], aR: [2.7 - b * 0.25, 0.3], y: 0.9 + Math.max(0, b) * 0.12, lL: [0.1, 0.15 + Math.max(0, b) * 0.3], lR: [-0.1, 0.15 + Math.max(0, b) * 0.3] }; };
export const flexPose = (k) => ({ ...STAND, aL: [1.57 * k + 0.08 * (1 - k), 2.3 * k + 0.12], aR: [1.57 * k - 0.08 * (1 - k), 2.3 * k + 0.12], lL: [0.22 * k, 0.1], lR: [-0.22 * k, 0.1], lean: -0.08 * k });
export const sitPose = (b = 0) => ({ ...POSE.sit, y: 0.5 + b, lean: -0.1 });
// lion_maned: one 19.3 s merged clip. Gallop loops cleanly over [17.5, 18.5) (checked by frame diff); roar 14.3–15.6; prowl/idle 0.5–13
export const LION = { gallop: (t) => 17.5 + (((t % 1) + 1) % 1), roar: (u) => 14.3 + Math.min(1.25, Math.max(0, u)), prowl: (t) => 3 + (((t * 0.8) % 8) + 8) % 8 };
