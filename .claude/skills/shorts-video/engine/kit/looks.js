// Crowd variety (hunting short): every extra stick man gets their own look so no two people match.
// Hair styles, glasses, moustache, beard, freckles, blush, lashes + body height/width. One merged mesh per look,
// added to the rig's head, so instanced crowds can switch looks per person (see stampLooks in the hunting scenes).
//   const L = addLooks(THREE, rig);            // rig = makeStickMan(...); L.meshes[key] = Mesh on rig.head
//   const look = pickLook(seed);               // { set: Set<key>, h }
//   applyLook(L, look);                        // single (non-instanced) rig: toggles visibility
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export const HAIR = ['spiky', 'part', 'bun', 'pony', 'curly', 'mohawk', 'strands', 'flat'];
export const EXTRA = ['glasses', 'stache', 'beard', 'freckles', 'blush', 'lashes'];
const R = 0.23; // skull radius
const hh = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
export function pickLook(seed) {
  const set = new Set(); const h = (k) => hh(seed + 0.37, k);
  const hair = Math.floor(h(1) * (HAIR.length + 1)); if (hair < HAIR.length) set.add(HAIR[hair]); // one slot = bald
  if (h(2) < 0.28) set.add('glasses'); if (h(3) < 0.2) set.add('stache'); if (h(4) < 0.13 && !set.has('stache')) set.add('beard');
  if (h(5) < 0.18) set.add('freckles'); if (h(6) < 0.22) set.add('blush'); if ((set.has('pony') || set.has('bun') || h(7) < 0.12) && !set.has('beard')) set.add('lashes');
  return { set, h: 0.9 + h(9) * 0.2 }; // height only: body shape and colour stay the same (user)
}
export function addLooks(T, rig, { ink = '#1d1d22', blush = '#ff8a9a' } = {}) {
  const inkM = new T.MeshToonMaterial({ color: ink }), blushM = new T.MeshBasicMaterial({ color: blush, transparent: true, opacity: 0.75 });
  const M4 = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), P = new T.Vector3(), S = new T.Vector3();
  const put = (g, [x, y, z] = [0, 0, 0], [rx, ry, rz] = [0, 0, 0], s = [1, 1, 1]) => { const c = (g.index ? g : g).clone(); c.applyMatrix4(M4.compose(P.set(x, y, z), Q.setFromEuler(E.set(rx, ry, rz)), S.set(...s))); return c; };
  const onHead = (th, ph, r = R) => [r * Math.sin(th) * Math.sin(ph), r * Math.cos(th), r * Math.sin(th) * Math.cos(ph)]; // th from top, ph from front (+z)
  const merge = (list) => mergeGeometries(list.map((g) => { const n = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(n.attributes)) if (!['position', 'normal', 'uv'].includes(k)) n.deleteAttribute(k); return n; }));
  const cap = (r, t1, back = 0, side = 0) => put(new T.SphereGeometry(r, 28, 12, 0, Math.PI * 2, 0, t1), [0, 0, 0], [-back, 0, side]);
  const geo = {};
  geo.spiky = merge([cap(0.245, Math.PI * 0.27, 0.25), ...Array.from({ length: 7 }, (_, i) => { const ph = (i / 7) * Math.PI * 2, th = 0.42; const p = onHead(th, ph, 0.2); return put(new T.ConeGeometry(0.05, 0.16, 8), p, [Math.cos(ph) * th * 1.6, 0, -Math.sin(ph) * th * 1.6]); }), put(new T.ConeGeometry(0.05, 0.17, 8), [0, 0.27, 0])]);
  geo.part = merge([cap(0.248, Math.PI * 0.36, 0.32, 0.12), put(new T.SphereGeometry(0.11, 16, 10), [0.07, 0.17, 0.13], [0, 0, 0.5], [1.2, 0.45, 0.7])]);
  geo.bun = merge([cap(0.246, Math.PI * 0.34, 0.3), put(new T.SphereGeometry(0.1, 16, 12), [0, 0.2, -0.17])]);
  geo.pony = merge([cap(0.246, Math.PI * 0.34, 0.3), put(new T.SphereGeometry(0.045, 10, 8), [0, 0.1, -0.235]), put(new T.CapsuleGeometry(0.055, 0.2, 4, 10), [0, -0.03, -0.29], [0.35, 0, 0])]);
  geo.curly = merge(Array.from({ length: 26 }, (_, i) => { const th = 0.12 + hh(i, 1) * 0.95, ph = hh(i, 2) * Math.PI * 2; if (Math.cos(ph) > 0.3 && th > 0.7) return put(new T.SphereGeometry(0.06, 10, 8), onHead(0.3, ph, 0.235)); return put(new T.SphereGeometry(0.06 + hh(i, 3) * 0.02, 10, 8), onHead(th, ph, 0.235)); }));
  geo.mohawk = merge(Array.from({ length: 6 }, (_, i) => { const th = -0.75 + i * 0.32; const p = onHead(Math.abs(th), th < 0 ? 0 : Math.PI, 0.21); return put(new T.ConeGeometry(0.055, 0.2, 4), p, [th * 1.05, 0, 0], [0.45, 1, 1.2]); }));
  geo.strands = merge([0, 1, 2].map((i) => { const pts = []; for (let j = 0; j <= 8; j++) { const u = j / 8; pts.push(new T.Vector3(...onHead(0.05 + u * 0.5, -0.5 + i * 0.5 + Math.sin(u * 4) * 0.08, 0.236))); } return new T.TubeGeometry(new T.CatmullRomCurve3(pts), 16, 0.009, 5); }));
  geo.flat = merge([cap(0.25, Math.PI * 0.3, 0.42), put(new T.BoxGeometry(0.34, 0.035, 0.08), [0, 0.2, 0.13], [0.5, 0, 0])]);
  const eyeY = 0.045, eyeX = 0.085;
  geo.glasses = merge([...[-1, 1].map((s) => put(new T.TorusGeometry(0.078, 0.013, 8, 28), [s * eyeX, eyeY, 0.235])), put(new T.CylinderGeometry(0.01, 0.01, 0.03, 6), [0, eyeY + 0.01, 0.236], [0, 0, Math.PI / 2]),
    ...[-1, 1].map((s) => put(new T.CylinderGeometry(0.009, 0.009, 0.16, 6), [s * 0.17, eyeY + 0.01, 0.15], [Math.PI / 2, 0, 0], [1, 1, 1]))]);
  geo.stache = merge([-1, 1].map((s) => put(new T.CapsuleGeometry(0.022, 0.07, 4, 8), [s * 0.045, -0.055, 0.222], [0, 0, s * 1.15])));
  geo.beard = put(new T.SphereGeometry(0.238, 28, 10, Math.PI / 2 - 1.25, 2.5, Math.PI * 0.72, Math.PI * 0.2));
  geo.freckles = merge(Array.from({ length: 10 }, (_, i) => { const s = i < 5 ? -1 : 1, k = i % 5; return put(new T.SphereGeometry(0.009, 6, 4), onHead(Math.PI * 0.56 + (k % 2) * 0.06, s * (0.42 + k * 0.05), 0.231)); }));
  geo.blush = merge([-1, 1].map((s) => { const p = onHead(Math.PI * 0.57, s * 0.55, 0.232); return put(new T.CircleGeometry(0.04, 18), p, [0, s * 0.55, 0], [1, 0.6, 1]); }));
  geo.lashes = merge([-1, 1].flatMap((s) => [0, 1, 2].map((k) => put(new T.CapsuleGeometry(0.006, 0.035, 2, 4), [s * (eyeX + 0.035 + k * 0.012), eyeY + 0.07 - k * 0.018, 0.205], [0, 0, -s * (0.6 + k * 0.35)]))));
  const meshes = {};
  for (const [k, g] of Object.entries(geo)) { const m = new T.Mesh(g, k === 'blush' ? blushM : inkM); m.userData.look = k; m.castShadow = k !== 'blush' && k !== 'freckles' && k !== 'lashes'; rig.head.add(m); meshes[k] = m; }
  return { meshes, keys: Object.keys(meshes) };
}
export function applyLook(L, look) { for (const [k, m] of Object.entries(L.meshes)) m.visible = look.set.has(k); }
