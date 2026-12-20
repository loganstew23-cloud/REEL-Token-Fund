// Instanced white stick-man crowds (from the hunting short, generalised). One posed template rig -> one InstancedMesh per part.
//   const C = makeCrowd(THREE, group, 400, { seed: 2 });   // white people, looks kit attached, 400 slots
//   per frame: C.tpl.pose(pose, t); stampCrowd(C, matrices /* Matrix4[] or null per slot */, face, looks /* pickLook()[] */);
// Faces: the template's mouth set `face` is shown; all instances share the pose (use 2-4 templates with phase offsets for variety).
import { makeStickMan } from './stickman.js';
import { toon } from './toon.js';
import { addLooks } from './looks.js';
const LOW = new Map(); let SKIN, INK, EYEW;
function lowGeo(T, g) { if (LOW.has(g)) return LOW.get(g); let n = g; const p = g.parameters ?? {};
  if (g.type === 'SphereGeometry' && p.radius === 1 && p.phiLength > 6) n = new T.SphereGeometry(1, 16, 12); else if (g.type === 'CylinderGeometry' && p.radiusTop === 1) n = new T.CylinderGeometry(1, 1, 1, 8, 1, true); LOW.set(g, n); return n; }
function effVisible(o, root) { for (let x = o; x && x !== root; x = x.parent) if (!x.visible) return false; return true; }
// plain white stick man: white body with a light rim, dot eyes in black rings, ink mouth/brows (user: everyone but the hero is white)
export function bland(T, r) { SKIN ??= toon(T, '#f3f1ec'); INK ??= new T.MeshBasicMaterial({ color: '#1d1d22' }); EYEW ??= new T.MeshBasicMaterial({ color: '#ffffff' }); const body = r.head.children[0].material;
  r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; });
  r.eyes.forEach((e) => { const b = e.e.children[0]; b.visible = true; b.material = EYEW; if (!b.userData.ring) { const ring = new T.Mesh(b.geometry, INK); ring.scale.set(b.scale.x * 1.2, b.scale.y * 1.17, b.scale.z * 0.8); ring.position.set(b.position.x, b.position.y, b.position.z - 0.008); e.e.add(ring); b.userData.ring = ring; } });
  r.lids.forEach((l) => (l.visible = false)); r.bags.forEach((b) => (b.visible = false)); if (r.nose) r.nose.visible = false;
  const ink = (o) => o.traverse((x) => { if (x.isMesh && x.material.isMeshBasicMaterial && x.material.color.getHex() === 0xffffff) x.material = INK; }); Object.values(r.mouths).forEach(ink); r.brows.forEach(ink); return r; }
export function makeCrowd(T, G, n, opts = {}) {
  const tpl = makeStickMan(T, { scarf: false, detail: true, iris: '#2a2a30', ...opts }); bland(T, tpl); addLooks(T, tpl);
  const parts = []; const skip = new Set(); [...tpl.sweat, tpl.helmet, tpl.tank].forEach((o) => o && o.traverse((x) => skip.add(x))); tpl.head.children.forEach((c) => { if (c.geometry?.type === 'CircleGeometry') skip.add(c); });
  const mouthOf = new Map(); for (const [k, m] of Object.entries(tpl.mouths)) m.traverse((o) => mouthOf.set(o, k));
  tpl.g.traverse((o) => { if (!o.isMesh || skip.has(o) || (o.parent && skip.has(o.parent))) return; const im = new T.InstancedMesh(lowGeo(T, o.geometry), o.material, n); im.frustumCulled = false; im.castShadow = opts.shadow ?? !!o.castShadow; im.count = 0;
    G.add(im); parts.push({ src: o, im, mouth: mouthOf.get(o) ?? mouthOf.get(o.parent), look: o.userData.look }); });
  return { tpl, parts, n, M: new T.Matrix4() };
}
export function stampCrowd(C, xf, face, looks) {
  C.tpl.g.updateMatrixWorld(true); const M = C.M;
  for (const part of C.parts) { const vis = part.mouth ? part.mouth === face : effVisible(part.src, C.tpl.g); const im = part.im; let k = 0;
    for (let i = 0; i < xf.length && k < C.n; i++) { if (!vis || !xf[i] || (part.look && !(looks?.[i]?.set.has(part.look)))) continue; M.multiplyMatrices(xf[i], part.src.matrixWorld); im.setMatrixAt(k++, M); }
    im.count = k; im.instanceMatrix.needsUpdate = true; } }
// Many motions from one template: each slot poses the template once and stamps its own members, so a crowd split into
// 6–10 slots (different gait phase / cheer style / reaction delay) never moves in lockstep. slots: [{pose, t, xf, looks, face}]
export function stampCrowdSlots(C, slots) {
  const ks = C.parts.map(() => 0), M = C.M;
  for (const s of slots) { if (!s.xf.length) continue; C.tpl.pose(s.pose, s.t ?? 0); s.after?.(C.tpl); C.tpl.g.updateMatrixWorld(true);
    C.parts.forEach((part, pi) => { const vis = part.mouth ? part.mouth === s.face : effVisible(part.src, C.tpl.g); if (!vis) return;
      for (let i = 0; i < s.xf.length && ks[pi] < C.n; i++) { if (!s.xf[i] || (part.look && !(s.looks?.[i]?.set.has(part.look)))) continue; M.multiplyMatrices(s.xf[i], part.src.matrixWorld); part.im.setMatrixAt(ks[pi]++, M); } }); }
  C.parts.forEach((part, pi) => { part.im.count = ks[pi]; part.im.instanceMatrix.needsUpdate = true; });
}
