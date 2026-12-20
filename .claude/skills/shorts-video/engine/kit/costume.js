// Costume kit for the HD stick rig (hero.js makeStickManHD) in the doc-process DEFAULT look
// (reference/default-look-*.png): big round white head, dark thin stick limbs, flat-colour clothes, hats.
//   const r = makeStickManHD(THREE, { skin: '#f6f4ee', iris: '#15110d', iris2: '#2a2119', scarf: false });
//   costume(THREE, r, { shirt: '#f4f1ea', torso: '#3d6fb6', pants: '#3d6fb6', sleeves: 'short', hands: '#8a5a33', hat: 'straw' });
// Parts follow the rig (limb meshes are recoloured, hats ride the head group), so nothing floats. Pure: no per-frame work.
import { softToon } from './hero.js';
import { outline } from './toon.js';
import { addLooks, applyLook } from './looks.js';

const tex = (T, w, h, draw, rep) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; if (rep) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...rep); } return t; };
// flannel plaid (two-tone checks + dark stripes), denim (twill noise), straw (woven bands)
export const plaid = (T, a = '#c8262c', b = '#2a1a1a') => tex(T, 128, 128, (g, w) => { g.fillStyle = a; g.fillRect(0, 0, w, w); g.globalAlpha = 0.55; g.fillStyle = b;
  g.fillRect(0, 40, w, 48); g.fillRect(40, 0, 48, w); g.globalAlpha = 0.35; g.fillRect(0, 58, w, 12); g.fillRect(58, 0, 12, w); g.globalAlpha = 1; }, [3, 4]);
export const denim = (T, c = '#3d6fb6') => tex(T, 128, 128, (g, w) => { g.fillStyle = c; g.fillRect(0, 0, w, w);
  for (let i = -w; i < w; i += 4) { g.strokeStyle = 'rgba(255,255,255,0.07)'; g.beginPath(); g.moveTo(i, 0); g.lineTo(i + w, w); g.stroke(); } }, [2, 3]);
const straw = (T) => tex(T, 128, 64, (g, w, h) => { g.fillStyle = '#e2bf72'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 4) { g.fillStyle = y % 8 ? 'rgba(120,80,20,0.18)' : 'rgba(255,240,190,0.25)'; g.fillRect(0, y, w, 2); }
  for (let x = 0; x < w; x += 6) { g.fillStyle = 'rgba(120,80,20,0.12)'; g.fillRect(x, 0, 1, h); } }, [4, 1]);

export function costume(T, r, o = {}) {
  const body = r.limbs.torso.material;
  const M = (c, map) => softToon(T, map ? '#ffffff' : c, { rim: '#ffffff', rimK: 0.1, ...(map ? { map } : {}) });
  const shirtMap = o.flannel ? plaid(T, o.flannel, o.flannel2) : null;
  const shirt = M(o.shirt ?? '#f4f1ea', shirtMap), torso = o.torso ? M(o.torso, o.torsoDenim ? denim(T, o.torso) : null) : shirt;
  const pants = M(o.pants ?? '#5a4636', o.denim ? denim(T, o.pants) : null), limb = M(o.limb ?? '#1d1d22'), hands = M(o.hands ?? o.limb ?? '#1d1d22');
  const longS = o.sleeves !== 'short';
  const set = (m, mat) => { if (m) m.material = mat; };
  set(r.limbs.torso, torso); set(r.limbs.neck, limb);
  for (const s of ['L', 'R']) {
    set(r.limbs['ua' + s], shirt); set(r.limbs['fa' + s], longS ? shirt : limb); set(r.limbs['th' + s], pants); set(r.limbs['sh' + s], pants);
    set(r.joints['sh' + s], shirt); set(r.joints['el' + s], longS ? shirt : limb); set(r.joints['hp' + s], pants); set(r.joints['kn' + s], pants); set(r.joints['an' + s], pants);
    r.handRigs[s].g.traverse((m) => { if (m.isMesh && m.material === body) m.material = hands; });
  }
  set(r.joints.pelvis, pants); set(r.joints.chest, torso);
  // shirt collar peeking out of a bib/overall (torso colour differs from the shirt)
  if (o.torso && o.collar !== false) { const c = new T.Mesh(new T.TorusGeometry(0.045, 0.016, 8, 20), shirt); c.rotation.x = Math.PI / 2; c.position.y = 0.0; r.limbs.neck.add(c); }
  if (o.straps) for (const s of [-1, 1]) { const st = new T.Mesh(new T.BoxGeometry(0.012, 0.3, 0.03), M(o.straps)); st.position.set(0.055, 0.02, s * 0.045); r.bones.torso.add(st);
    const bt = new T.Mesh(new T.CylinderGeometry(0.012, 0.012, 0.006, 10), M('#d8b04a')); bt.rotation.z = Math.PI / 2; bt.position.set(0.064, -0.08, s * 0.045); r.bones.torso.add(bt); }
  const hat = o.hat && makeHat(T, o.hat, o.hatColor); if (hat) r.head.add(hat);
  if (o.stache || o.hair) { const L = addLooks(T, r, { ink: o.hairColor ?? '#1d1d22' }); const s = new Set(); if (o.stache) s.add('stache'); if (o.hair) s.add(o.hair); applyLook(L, { set: s }); }
  return { hat, mats: { shirt, torso, pants, limb, hands } };
}

// hats sit on the skull (r = 0.23, face +z); a slight back tilt keeps the eyes visible under the brim
export function makeHat(T, kind, color) {
  const g = new T.Group(); const ink = (m, w = 0.008) => { outline(T, m, w); m.castShadow = true; return m; };
  if (kind === 'straw') {
    const m = M2(T, '#ffffff', straw(T)), band = M2(T, color ?? '#8a3b22');
    const crown = ink(new T.Mesh(new T.CylinderGeometry(0.175, 0.2, 0.15, 32), m)); crown.position.y = 0.235; g.add(crown);
    const top = ink(new T.Mesh(new T.SphereGeometry(0.175, 28, 10, 0, Math.PI * 2, 0, Math.PI / 2), m)); top.scale.y = 0.25; top.position.y = 0.31; g.add(top);
    const brim = ink(new T.Mesh(brimGeo(T, 0.43, 0.02, 0.025), m), 0.006); brim.position.y = 0.165; g.add(brim);
    const b = new T.Mesh(new T.CylinderGeometry(0.202, 0.205, 0.04, 32), band); b.position.y = 0.185; g.add(b);
    g.rotation.x = -0.16;
  } else if (kind === 'cowboy') {
    const m = M2(T, color ?? '#7a4a26'), band = M2(T, '#3a2414');
    const prof = [[0.2, 0.17], [0.185, 0.27], [0.16, 0.35], [0.12, 0.37], [0.06, 0.34], [0.001, 0.36]].map(([x, y]) => new T.Vector2(x, y));
    const crown = ink(new T.Mesh(new T.LatheGeometry(prof, 32), m)); crown.scale.set(1, 1, 1.15); g.add(crown);
    const brim = ink(new T.Mesh(brimGeo(T, 0.46, 0.02, 0.16), m), 0.006); brim.scale.set(1.15, 1, 1); brim.position.y = 0.16; g.add(brim);
    const b = new T.Mesh(new T.CylinderGeometry(0.198, 0.202, 0.035, 32), band); b.scale.set(1, 1, 1.15); b.position.y = 0.185; g.add(b);
    g.rotation.x = -0.14;
  } else if (kind === 'cap') {
    const m = M2(T, color ?? '#2f8a3a');
    const dome = ink(new T.Mesh(new T.SphereGeometry(0.245, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), m)); dome.position.y = 0.06; g.add(dome);
    const visor = ink(new T.Mesh(new T.CylinderGeometry(0.15, 0.15, 0.02, 24, 1, false, -Math.PI / 2, Math.PI), m), 0.006); visor.scale.set(1, 1, 0.9); visor.position.set(0, 0.09, 0.19); visor.rotation.x = 0.18; g.add(visor);
    const btn = new T.Mesh(new T.SphereGeometry(0.025, 10, 8), m); btn.position.y = 0.305; g.add(btn);
    g.rotation.x = -0.1;
  }
  return g;
}
const M2 = (T, c, map) => softToon(T, c, { rim: '#ffffff', rimK: 0.08, ...(map ? { map } : {}) });
// round brim, thick edge, sides curl up by `curl` at the rim (cowboy) — a disc of rings so it bends smoothly
function brimGeo(T, R, th, curl) {
  const rings = 10, seg = 48, pos = [], idx = [], uv = [];
  for (let i = 0; i <= rings; i++) for (let j = 0; j <= seg; j++) { const r = 0.17 + (R - 0.17) * i / rings, a = (j / seg) * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r;
    const side = Math.abs(Math.cos(a)), k = ((r - 0.17) / (R - 0.17)) ** 2; pos.push(x, curl * k * side * side, z); uv.push(j / seg * 4, i / rings); }
  for (let i = 0; i < rings; i++) for (let j = 0; j < seg; j++) { const a = i * (seg + 1) + j, b = a + seg + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const top = new T.BufferGeometry(); top.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); top.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); top.setIndex(idx); top.computeVertexNormals();
  const bot = top.clone(); bot.translate(0, -th, 0); const bi = bot.index.array; for (let i = 0; i < bi.length; i += 3) { const t = bi[i]; bi[i] = bi[i + 1]; bi[i + 1] = t; } bot.computeVertexNormals();
  const g = new T.BufferGeometry(); const P = new Float32Array([...top.attributes.position.array, ...bot.attributes.position.array]); const U = new Float32Array([...uv, ...uv]);
  const n = top.attributes.position.count; g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('uv', new T.BufferAttribute(U, 2));
  // rim wall between top and bottom outer rings
  const I = [...idx, ...Array.from(bi, (v) => v + n)]; const o0 = rings * (seg + 1); for (let j = 0; j < seg; j++) { const a = o0 + j, b = a + 1; I.push(a, b, a + n, b, b + n, a + n); }
  g.setIndex(I); g.computeVertexNormals(); return g;
}
